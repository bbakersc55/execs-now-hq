"""P18 Requests, build step 4: the command (docs/p18_requests.md, "The
command"). Bryan switches Requests on and off for one client company in the
Railway shell; there is no switch in the app. On makes the calendar and the
type the first time and changes nothing that exists after that; off hides
everything and keeps every request; both go in the audit log."""

from __future__ import annotations

import uuid
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError

from apps.request_queue.models import BusinessCalendar, ClosedDay, LoggedRequest, RequestType
from apps.tenancy.models import AuditEvent

from . import registry_config  # noqa: F401
from .factories import ClientCompanyFactory, CompanyFactory, ScorecardFactory, \
    ScorecardPageFactory
from .requests_kit import (  # noqa: F401  (fixtures)
    call, logged, matt, member, person, skyrun, viewer,
)

pytestmark = pytest.mark.django_db


def run(company, *args) -> str:
    out = StringIO()
    call_command("request_queue", str(company.pk), *args, stdout=out)
    return out.getvalue()


def on(company, who, page="Reservations") -> str:
    return run(company, "on", "--type", "owner_rate_change", "--assignee", who.user.email,
               "--page", page)


@pytest.fixture
def reservations(seeded_tenant, skyrun):
    card = ScorecardFactory(tenant=seeded_tenant, company=skyrun)
    return ScorecardPageFactory(tenant=seeded_tenant, scorecard=card, name="Reservations")


def switched(company) -> list[bool]:
    return [p["enabled"] for p in AuditEvent.all_objects.filter(
        verb="requests.switched", target_id=company.pk).order_by("created_at")
        .values_list("payload", flat=True)]


def test_on_makes_the_calendar_and_the_type_once_and_says_so(skyrun, matt, reservations):
    assert "Requests are off for" in run(skyrun)
    out = on(skyrun, matt)
    assert "Requests are now on for" in out and "Made the calendar" in out
    skyrun.refresh_from_db()
    assert skyrun.requests_enabled
    cal = BusinessCalendar.all_objects.get(company=skyrun)
    assert (cal.time_zone, cal.weekdays) == ("America/Denver", [0, 1, 2, 3, 4])
    assert ClosedDay.all_objects.filter(company=skyrun).count() == 11
    rate = RequestType.all_objects.get(company=skyrun)
    assert (rate.key, rate.name, rate.deadline_days, rate.assignee_id) == (
        "owner_rate_change", "Owner rate change", 2, matt.user_id)
    # Run again: what exists stays as it is, a changed deadline included.
    rate.deadline_days = 3
    rate.save(update_fields=["deadline_days"])
    again = on(skyrun, matt)
    assert "was there already" in again
    assert RequestType.all_objects.get(company=skyrun).deadline_days == 3
    assert ClosedDay.all_objects.filter(company=skyrun).count() == 11
    status = run(skyrun)
    assert "Requests are on for" in status and "11 closed days" in status
    assert switched(skyrun) == [True, True]


def test_off_hides_everything_and_keeps_every_request(skyrun, matt, member, reservations):
    on(skyrun, matt)
    rate = RequestType.all_objects.get(company=skyrun)
    req = logged(member, skyrun, rate, arrived="2027-02-01")["id"]
    assert "Requests are now off" in run(skyrun, "off")
    skyrun.refresh_from_db()
    assert not skyrun.requests_enabled
    assert call(member, "get", f"/api/requests/{req}").status_code == 404
    assert LoggedRequest.all_objects.filter(company=skyrun).count() == 1
    assert "already off" in run(skyrun, "off")
    on(skyrun, matt)
    assert call(member, "get", f"/api/requests/{req}").status_code == 200
    assert switched(skyrun) == [True, False, True]


def test_on_refuses_with_its_reason_and_changes_nothing(seeded_tenant, skyrun, matt, viewer,
                                                        reservations):
    with pytest.raises(CommandError, match="--type must be one of: owner_rate_change"):
        run(skyrun, "on", "--type", "nope", "--assignee", matt.user.email,
            "--page", "Reservations")
    with pytest.raises(CommandError, match="more than a Viewer"):
        on(skyrun, viewer)
    elsewhere = person(seeded_tenant, ClientCompanyFactory(tenant=seeded_tenant))
    with pytest.raises(CommandError, match="isn't an active user of the company"):
        on(skyrun, elsewhere)
    with pytest.raises(CommandError, match='no page named "Bookings". Its pages: '
                                           '"Reservations"'):
        on(skyrun, matt, page="Bookings")
    with pytest.raises(CommandError, match="isn't a client company"):
        on(CompanyFactory(tenant=seeded_tenant), matt)
    with pytest.raises(CommandError, match="No company has that id"):
        call_command("request_queue", str(uuid.uuid4()), "on", stdout=StringIO())
    with pytest.raises(CommandError, match="isn't a company id"):
        call_command("request_queue", "skyrun", stdout=StringIO())
    skyrun.refresh_from_db()
    assert not skyrun.requests_enabled
    assert not BusinessCalendar.all_objects.filter(company=skyrun).exists()
    assert not RequestType.all_objects.filter(company=skyrun).exists()
    assert switched(skyrun) == []

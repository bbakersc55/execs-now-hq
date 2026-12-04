"""P18 Requests, build step 4: the "Requests: manage" tick on People and
permissions, and who sees Requests in their menu (docs/p18_requests.md,
"People").

- The column shows only while Requests are on for the company, and Requests
  alone open the screen.
- A Client team member's tick is stored, audited and makes them a manager.
  The Client owner always manages, so their box is fixed and nothing is
  stored; the practice owner's part in Requests is fixed, so their row has no
  tick at all.
- /api/me says `has_requests` to whoever sees a company's requests, and to
  nobody while they're off.

Every call runs on a pinned clock: nothing here reads the real date.
"""

from __future__ import annotations

import pytest

from apps.agreements.models import StaffAccess
from apps.tenancy.models import AuditEvent

from . import registry_config  # noqa: F401
from .conftest import _member
from .factories import ClientAssignmentFactory, ClientCompanyFactory
from .requests_kit import (  # noqa: F401  (fixtures)
    call, logged, matt, member, person, rate, skyrun, viewer,
)

pytestmark = pytest.mark.django_db


def screen(company) -> str:
    return f"/api/agreements/companies/{company.pk}/access"


def row_of(page: dict, who) -> dict:
    return next(r for r in page["rows"] if r["user_id"] == str(who.user_id))


def switch(company, **fields):
    for name, value in fields.items():
        setattr(company, name, value)
    company.save(update_fields=list(fields))


def test_the_column_shows_only_while_requests_are_on(skyrun, rate, matt, ff, fcc):
    page = call(ff, "get", screen(skyrun))
    assert page.status_code == 200, page.content         # Requests alone open the screen
    assert page.json()["columns"] == {"agreements": False, "signed_pdfs": False,
                                      "intake": False, "tax_numbers": False,
                                      "requests_manage": True}
    assert call(fcc, "get", screen(skyrun)).status_code == 200
    assert call(matt, "get", screen(skyrun)).status_code == 404     # not an editor
    switch(skyrun, requests_enabled=False)
    assert call(ff, "get", screen(skyrun)).status_code == 404       # nothing on: no screen
    switch(skyrun, intake_forms_enabled=True)
    page = call(ff, "get", screen(skyrun)).json()
    assert "requests_manage" not in page["columns"]
    assert all("requests_manage" not in r for r in page["rows"])
    # A tick sent while the column is off is never stored.
    r = call(ff, "put", screen(skyrun),
             {"rows": [{**row_of(page, matt), "requests_manage": True}]})
    assert r.status_code == 200, r.content
    assert not StaffAccess.all_objects.filter(company=skyrun, requests_manage=True).exists()


def test_a_team_members_tick_is_stored_and_audited_and_the_owners_never_are(
        skyrun, rate, matt, member, ff, fcc):
    page = call(ff, "get", screen(skyrun)).json()
    assert row_of(page, ff)["requests_manage"] is None            # the practice owner: no tick
    assert row_of(page, fcc)["requests_manage"] is True           # the Client owner: always
    assert row_of(page, fcc)["client_owner"] is True
    assert row_of(page, member)["requests_manage"] is False
    assert row_of(page, member)["client_owner"] is False
    rows = [{**row_of(page, member), "requests_manage": True},
            {**row_of(page, fcc), "requests_manage": False},
            {**row_of(page, ff), "requests_manage": True}]
    r = call(fcc, "put", screen(skyrun), {"rows": rows})
    assert r.status_code == 200, r.content
    after = r.json()
    assert row_of(after, member)["requests_manage"] is True
    assert row_of(after, fcc)["requests_manage"] is True          # fixed, whatever was sent
    assert row_of(after, ff)["requests_manage"] is None
    assert StaffAccess.all_objects.get(company=skyrun, user=member.user).requests_manage
    assert not StaffAccess.all_objects.filter(
        company=skyrun, user__in=[fcc.user, ff.user], requests_manage=True).exists()
    [event] = AuditEvent.all_objects.filter(verb="agreements.access_changed",
                                            target_id=skyrun.pk)
    assert [(c["from"], c["to"]) for c in event.payload["changed"]] == [
        ({"requests_manage": False}, {"requests_manage": True})]
    assert event.actor_id == fcc.user_id


def test_the_tick_makes_a_member_a_manager_and_taking_it_away_undoes_it(
        skyrun, rate, matt, member, ff):
    req = logged(matt, skyrun, rate)["id"]
    may = lambda: call(member, "get", f"/api/requests/{req}").json()["may"]  # noqa: E731
    assert (may()["reassign"], may()["edit"], may()["withdraw"]) == (False, False, False)
    page = call(ff, "get", screen(skyrun)).json()
    call(ff, "put", screen(skyrun), {"rows": [{**row_of(page, member), "requests_manage": True}]})
    assert (may()["reassign"], may()["edit"], may()["withdraw"]) == (True, True, True)
    call(ff, "put", screen(skyrun),
         {"rows": [{**row_of(page, member), "requests_manage": False}]})
    assert (may()["reassign"], may()["edit"], may()["withdraw"]) == (False, False, False)


def test_the_menu_says_requests_to_who_sees_them_and_to_nobody_while_they_are_off(
        seeded_tenant, tenant_b, skyrun, rate, matt, member, viewer, ff, cf, va, fcc):
    def has(who) -> bool:
        r = call(who, "get", "/api/me")
        assert r.status_code == 200, r.content
        return r.json()["has_requests"]

    other = person(seeded_tenant, ClientCompanyFactory(tenant=seeded_tenant))
    outsider = _member(tenant_b, "FF")
    assert [has(w) for w in (ff, fcc, matt, member, viewer)] == [True] * 5
    assert [has(w) for w in (cf, va, other, outsider)] == [False] * 4
    ClientAssignmentFactory(tenant=seeded_tenant, user=cf.user, company=skyrun)
    assert has(cf)                                        # an associate assigned to it
    switch(skyrun, requests_enabled=False)
    assert [has(w) for w in (ff, fcc, matt, member, viewer, cf, va, other, outsider)] == \
        [False] * 9

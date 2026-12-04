"""P18 Requests, build step 3: the notices (docs/p18_requests.md, "Notices"
and "Tests").

Logged for you and reassigned to you go at once to the assignee, unless
they did it themself. Due today
goes at 8:00 company time on the due day, passed at 8:00 on the first
business day after it, to the assignee, the managers and the client owner;
each once, at once when it already is. Every call and tick runs on a pinned
clock: nothing here reads the real date.
"""

from __future__ import annotations

from datetime import date

import pytest
from django.test import TestCase

from apps.crm.models import OutboxMessage
from apps.notify.models import Notice
from apps.request_queue.models import LoggedRequest
from apps.tenancy.demo.clock import at, moment

from . import registry_config  # noqa: F401
from .requests_kit import (  # noqa: F401  (fixtures)
    NOW, VALUES, act, call, log, logged, manager, matt, member, person, rate, skyrun,
    switch_on, viewer,
)

pytestmark = pytest.mark.django_db

WORDS = "Please set $289 a night for July 1-7, net to me."


def tick(tenant, when):
    """The every-minute `work.tick`, at `when`, with what it commits sent."""
    from apps.work.tasks import tick as work_tick

    with at(when), TestCase.captureOnCommitCallbacks(execute=True):
        return work_tick(str(tenant.pk), now=when)


def told(who) -> list[str]:
    """What this person was told about requests, oldest first."""
    return list(Notice.all_objects.filter(recipient=who.user, kind="requests")
                .order_by("created_at").values_list("source_type", flat=True))


def told_about(who, req_id) -> list[str]:
    return list(Notice.all_objects.filter(recipient=who.user, kind="requests",
                                          source_id=req_id)
                .order_by("created_at").values_list("source_type", flat=True))


def mail_to(who) -> list:
    return list(OutboxMessage.all_objects.filter(producer="request_notice",
                                                 to_address=who.user.email)
                .order_by("created_at"))


# ------------------------------------------------------------ at once

def test_logged_for_you_goes_at_once_to_the_assignee_alone(skyrun, rate, matt, member,
                                                          manager, fcc):
    logged(member, skyrun, rate, arrived="2027-02-03", words=WORDS)
    assert told(matt) == ["request_logged"]
    assert told(member) == told(manager) == told(fcc) == []
    [notice] = Notice.all_objects.filter(recipient=matt.user, kind="requests")
    assert notice.title == "R-1 logged for you"
    assert notice.text == ("R-1 · Owner rate change · Pat Owner, Silver Star 204. "
                           "Due by the end of Friday, February 5.")
    assert notice.url.endswith(f"/requests/{skyrun.pk}/r/"
                               f"{LoggedRequest.all_objects.get().pk}")
    [mail] = mail_to(matt)
    assert mail.subject == "R-1 logged for you"
    assert "Pat Owner" in mail.body_text and "Silver Star 204" in mail.body_text
    # The owner's words stay in the app.
    assert "$289" not in mail.body_text and "$289" not in mail.body_html


def test_reassigned_to_you_goes_at_once_to_the_new_assignee(skyrun, rate, matt, member,
                                                           manager):
    req = logged(member, skyrun, rate, arrived="2027-02-03")["id"]
    act(manager, req, "reassign", {"assignee": str(member.user.pk)})
    assert told(member) == ["request_reassigned"]
    assert told(matt) == ["request_logged"]
    act(manager, req, "reassign", {"assignee": str(matt.user.pk)})
    assert told(matt) == ["request_logged", "request_reassigned"]
    assert len(mail_to(matt)) == 2 and len(mail_to(member)) == 1


def test_no_logged_for_you_to_the_assignee_who_logged_it(seeded_tenant, skyrun, rate, matt):
    """Bryan, 2026-12-04: Matt logs his own request and isn't told he did.
    Due today and passed still reach him."""
    logged(matt, skyrun, rate, when=moment(date(2027, 2, 1), 9))     # due Wednesday the 3rd
    assert told(matt) == [] and mail_to(matt) == []
    tick(seeded_tenant, moment(date(2027, 2, 3), 8))
    assert told(matt) == ["request_due"]
    tick(seeded_tenant, moment(date(2027, 2, 4), 8))
    assert told(matt) == ["request_due", "request_passed"]
    assert [m.subject for m in mail_to(matt)] == ["R-1 is due today", "R-1 is past due"]


def test_no_reassigned_to_you_to_someone_who_reassigns_it_to_themself(
        seeded_tenant, skyrun, rate, matt, member, manager):
    """Bryan, 2026-12-04: a manager who takes a request isn't told they did.
    Due today and passed still reach them; given to someone else, they are
    told as before."""
    req = logged(member, skyrun, rate, when=moment(date(2027, 2, 1), 9))["id"]
    taken = act(manager, req, "reassign", {"assignee": str(manager.user.pk)},
                when=moment(date(2027, 2, 1), 10))
    assert taken.status_code == 200, taken.content
    assert LoggedRequest.all_objects.get(pk=req).assignee_id == manager.user.pk
    assert told(manager) == [] and mail_to(manager) == []
    tick(seeded_tenant, moment(date(2027, 2, 3), 8))
    assert told(manager) == ["request_due"]
    tick(seeded_tenant, moment(date(2027, 2, 4), 8))
    assert told(manager) == ["request_due", "request_passed"]
    back = act(manager, req, "reassign", {"assignee": str(matt.user.pk)},
               when=moment(date(2027, 2, 4), 9))
    assert back.status_code == 200, back.content
    assert told(matt) == ["request_logged", "request_reassigned"]
    assert told(manager) == ["request_due", "request_passed"]


# ------------------------------------------------------------ 8:00, company time

def test_due_today_goes_at_8_denver_on_the_due_day_to_each_person_once(
        seeded_tenant, skyrun, rate, matt, member, manager, fcc, viewer):
    # Monday's request is due by the end of Wednesday, February 3.
    logged(member, skyrun, rate, when=moment(date(2027, 2, 1), 9))
    tick(seeded_tenant, moment(date(2027, 2, 3), 7, 59))
    assert told(manager) == []
    tick(seeded_tenant, moment(date(2027, 2, 3), 8))
    assert told(matt) == ["request_logged", "request_due"]
    assert told(manager) == told(fcc) == ["request_due"]
    assert told(member) == told(viewer) == []
    tick(seeded_tenant, moment(date(2027, 2, 3), 8, 1))
    tick(seeded_tenant, moment(date(2027, 2, 3), 15))
    assert told(manager) == ["request_due"] and len(mail_to(manager)) == 1
    [notice] = Notice.all_objects.filter(recipient=fcc.user, source_type="request_due")
    assert notice.title == "R-1 is due today"


def test_someone_in_two_roles_is_told_once(seeded_tenant, skyrun, member):
    both = person(seeded_tenant, skyrun, ticked=True)        # a manager, and the assignee
    rate = switch_on(skyrun, both.user)
    logged(member, skyrun, rate, when=moment(date(2027, 2, 1), 9))
    tick(seeded_tenant, moment(date(2027, 2, 3), 8))
    assert told(both) == ["request_logged", "request_due"]


def test_passed_goes_at_8_on_the_first_business_day_after_christmas(seeded_tenant, skyrun,
                                                                    rate, matt, member,
                                                                    manager):
    # Arrived Monday, December 21, 2026: due by the end of Wednesday the 23rd.
    first = logged(member, skyrun, rate, arrived="2026-12-21",
                   when=moment(date(2026, 12, 21), 9))
    assert first["due_on"] == "2026-12-23"
    tick(seeded_tenant, moment(date(2026, 12, 23), 8))
    for day in (24, 25, 26, 27):                    # closed, closed, Saturday, Sunday
        tick(seeded_tenant, moment(date(2026, 12, day), 8))
    tick(seeded_tenant, moment(date(2026, 12, 28), 7, 59))
    assert told(manager) == ["request_due"]
    tick(seeded_tenant, moment(date(2026, 12, 28), 8))
    assert told(manager) == ["request_due", "request_passed"]
    assert told(matt) == ["request_logged", "request_due", "request_passed"]
    [notice] = Notice.all_objects.filter(recipient=manager.user, source_type="request_passed")
    assert notice.title == "R-1 is past due"
    assert notice.text.endswith("It was due by the end of Wednesday, December 23.")
    tick(seeded_tenant, moment(date(2026, 12, 29), 8))
    assert told(manager) == ["request_due", "request_passed"]


def test_already_late_when_logged_it_passes_at_once(skyrun, rate, matt, member, manager):
    logged(member, skyrun, rate, arrived="2027-01-27")       # due Friday, January 29
    assert told(manager) == ["request_passed"]
    assert told(matt) == ["request_logged", "request_passed"]


def test_logged_on_its_due_day_after_8_it_is_due_today_at_once(seeded_tenant, skyrun, rate,
                                                              matt, member, manager):
    first = logged(member, skyrun, rate, arrived="2027-02-01")["id"]   # due today, at 10:00
    assert told_about(manager, first) == ["request_due"]
    # Logged before 8:00 on its due day, it waits for the 8:00 tick.
    second = logged(member, skyrun, rate, arrived="2027-02-08",
                    when=moment(date(2027, 2, 10), 7))["id"]
    assert told_about(manager, second) == []
    tick(seeded_tenant, moment(date(2027, 2, 10), 8))
    assert told_about(manager, second) == ["request_due"]


def test_nothing_for_a_confirmed_or_withdrawn_request(seeded_tenant, skyrun, rate, matt,
                                                      member, manager):
    monday = moment(date(2027, 2, 1), 9)
    done = logged(member, skyrun, rate, when=monday)["id"]
    gone = logged(member, skyrun, rate, when=monday)["id"]
    act(matt, done, "step", {"step": "implemented", "line": "Done"}, when=monday)
    act(matt, done, "confirm", when=monday)
    act(manager, gone, "withdraw", {"reason": "A duplicate"}, when=monday)
    for when in (moment(date(2027, 2, 3), 8), moment(date(2027, 2, 4), 8)):
        tick(seeded_tenant, when)
    assert told(manager) == []
    assert told(matt) == ["request_logged", "request_logged"]


def test_confirmed_after_midnight_but_before_8_gets_no_passed_notice(seeded_tenant, skyrun,
                                                                    rate, matt, member,
                                                                    manager):
    req = logged(member, skyrun, rate, when=moment(date(2027, 2, 1), 9))["id"]
    tick(seeded_tenant, moment(date(2027, 2, 3), 8))
    act(matt, req, "step", {"step": "implemented", "line": "Done"},
        when=moment(date(2027, 2, 4), 6))
    late = act(matt, req, "confirm", when=moment(date(2027, 2, 4), 7))
    assert late.json()["standing"] == "1 business day late"
    tick(seeded_tenant, moment(date(2027, 2, 4), 8))
    assert told(manager) == ["request_due"]


def test_a_correction_that_moves_the_deadline_sends_nothing_again(seeded_tenant, skyrun,
                                                                 rate, member, manager,
                                                                 fcc):
    req = logged(member, skyrun, rate, when=moment(date(2027, 2, 1), 9))["id"]
    tick(seeded_tenant, moment(date(2027, 2, 3), 8))
    moved = act(manager, req, "correct", {"field": "deadline_days", "value": 3,
                                          "reason": "Agreed with the owner"},
                when=moment(date(2027, 2, 3), 9))
    assert moved.json()["due_on"] == "2027-02-04"
    tick(seeded_tenant, moment(date(2027, 2, 4), 8))
    tick(seeded_tenant, moment(date(2027, 2, 5), 8))
    assert told(fcc) == ["request_due", "request_passed"]


# ------------------------------------------------------------ the choice, and failures

def test_the_requests_choice_is_offered_only_where_requests_are_seen(
        seeded_tenant, skyrun, rate, member, viewer, fcc, ff, cf, va):
    from apps.notify.service import kinds_for

    from .factories import ClientAssignmentFactory

    for who in (member, viewer, fcc, ff):
        assert "requests" in kinds_for(who), who.role
    for who in (cf, va):
        assert "requests" not in kinds_for(who), who.role
    ClientAssignmentFactory(tenant=seeded_tenant, user=cf.user, company=skyrun)
    assert "requests" in kinds_for(cf)
    skyrun.requests_enabled = False
    skyrun.save(update_fields=["requests_enabled"])
    for who in (member, viewer, fcc, ff, cf):
        assert "requests" not in kinds_for(who), who.role


def test_the_send_log_shows_a_request_notice_only_to_who_sees_the_requests(
        seeded_tenant, skyrun, rate, matt, member, ff, cf, va):
    """The notice names a homeowner and a unit, so in the send log it goes as
    intake's team notices go: the practice owner sees it, an assistant never.
    An associate's send log holds only mail to contacts of their companies
    (matrix 5.1), so it isn't there either."""
    from types import SimpleNamespace

    from apps.crm import permissions as crm_perms

    from .factories import ClientAssignmentFactory

    logged(member, skyrun, rate, arrived="2027-02-03")
    [mail] = mail_to(matt)

    def producers(who) -> set:
        r = call(who, "get", "/api/outbox/")
        assert r.status_code == 200, r.content
        return {row["producer"] for row in r.json()}

    assert "request_notice" in producers(ff)
    assert "request_notice" not in producers(va)
    assert call(va, "get", f"/api/outbox/{mail.pk}/").status_code == 404
    ClientAssignmentFactory(tenant=seeded_tenant, user=cf.user, company=skyrun)
    assert "request_notice" not in producers(cf)

    def rule(who) -> set:
        """The rule itself, through the function every view uses."""
        return set(crm_perms.without_owner_mail(
            SimpleNamespace(membership=who, user=who.user),
            OutboxMessage.all_objects.filter(pk=mail.pk)).values_list("pk", flat=True))

    assert rule(member) == rule(cf) == {mail.pk}         # they see the company's requests
    assert rule(va) == set()



def test_an_email_that_fails_leaves_the_notice_and_undoes_nothing(skyrun, rate, matt, member,
                                                                 monkeypatch):
    from apps.crm.services import outbox

    def refuse(**kwargs):
        raise RuntimeError("Gmail said no")

    monkeypatch.setattr(outbox, "create_message", refuse)
    r = log(member, skyrun, rate, arrived="2027-02-03")
    assert r.status_code == 201
    assert told(matt) == ["request_logged"] and mail_to(matt) == []
    assert LoggedRequest.all_objects.count() == 1


def test_the_tick_goes_on_when_requests_fail(seeded_tenant, skyrun, rate, member,
                                             monkeypatch):
    from apps.request_queue import notices

    def broken(*args, **kwargs):
        raise RuntimeError("a bug")

    monkeypatch.setattr(notices, "scan", broken)
    result = tick(seeded_tenant, moment(date(2027, 2, 3), 8))
    assert result["request_notices"] == 0 and "sent" in result

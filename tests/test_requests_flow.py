"""P18 Requests, build step 2: requests, their history and the rules
(docs/p18_requests.md, "The flow", "Corrections, edits and withdrawals" and
"Tests").

Every call runs on a pinned clock (`apps.tenancy.demo.clock.at`): nothing
here reads the real date, so no day of the year can turn a result.
"""

from __future__ import annotations

import json
from datetime import date, datetime

import pytest
from django.test import Client

from apps.request_queue import access as A
from apps.request_queue.models import LoggedRequest, RequestEvent
from apps.tenancy.demo.clock import at, moment

from . import registry_config  # noqa: F401
from .requests_kit import (  # noqa: F401  (fixtures)
    NOW, VALUES, act, call, detail, log, logged, manager, manager2, matt, member, person,
    rate, skyrun, switch_on, viewer,
)


# ------------------------------------------------------------ logging

@pytest.mark.django_db
def test_a_request_is_numbered_assigned_and_due_by_its_clock(skyrun, rate, matt, member):
    first = logged(member, skyrun, rate)
    assert first["label"] == "R-1" and first["assignee"]["name"] == matt.user.full_name
    assert first["arrived_on"] == "2027-02-01" and first["due_on"] == "2027-02-03"
    assert first["standing"] == "due today" and first["logged_later"] == 2
    second = logged(member, skyrun, rate, arrived="2027-02-03")
    assert second["label"] == "R-2" and second["due_on"] == "2027-02-05"
    req = LoggedRequest.all_objects.get(pk=first["id"])
    assert req.logged_at == NOW and req.logged_by == member.user
    assert req.deadline_days == 2
    [event] = RequestEvent.all_objects.filter(request=req)
    assert (event.kind, event.field, event.new) == ("logged", "assignee", str(matt.user.pk))


@pytest.mark.django_db
def test_over_christmas_and_new_year(skyrun, rate, member):
    eve = logged(member, skyrun, rate, arrived="2026-12-24", when=moment(date(2026, 12, 28)))
    assert eve["due_on"] == "2026-12-29"
    year = logged(member, skyrun, rate, arrived="2026-12-30", when=moment(date(2026, 12, 30)))
    assert year["due_on"] == "2027-01-05"


@pytest.mark.django_db
def test_already_late_when_logged_is_intended(skyrun, rate, member):
    late = logged(member, skyrun, rate, arrived="2027-01-27")
    assert late["due_on"] == "2027-01-29" and late["past_due"]
    assert late["standing"] == "3 business days late"


@pytest.mark.django_db
def test_required_fields_and_no_future_day(skyrun, rate, member):
    assert log(member, skyrun, rate, values={**VALUES, "homeowner": " "}).status_code == 400
    assert log(member, skyrun, rate, values={**VALUES, "number_means": "Gross"}) \
        .status_code == 400
    assert log(member, skyrun, rate, words="").status_code == 400
    future = log(member, skyrun, rate, arrived="2027-02-04")
    assert future.status_code == 400 and "future" in detail(future)
    assert not LoggedRequest.all_objects.exists()


@pytest.mark.django_db
def test_today_is_the_companys_date_at_6_pm_in_denver(skyrun, rate, member):
    evening = moment(date(2027, 2, 3), 18)              # already February 4 in UTC
    assert log(member, skyrun, rate, arrived="2027-02-04", when=evening).status_code == 400
    assert log(member, skyrun, rate, arrived="2027-02-03", when=evening).status_code == 201
    form = call(member, "get", f"/api/requests/companies/{skyrun.pk}/form", when=evening)
    assert form.json()["today"] == "2027-02-03"


@pytest.mark.django_db
def test_a_type_from_another_company_is_refused(seeded_tenant, skyrun, rate, member):
    from .factories import ClientCompanyFactory

    other = ClientCompanyFactory(tenant=seeded_tenant)
    elsewhere = switch_on(other, person(seeded_tenant, other).user)
    r = log(member, skyrun, elsewhere)
    assert r.status_code == 400 and not LoggedRequest.all_objects.exists()


@pytest.mark.django_db
def test_the_form_previews_the_due_day_and_warns_when_already_late(skyrun, rate, member):
    url = f"/api/requests/companies/{skyrun.pk}/preview?type={rate.pk}"
    soon = call(member, "get", f"{url}&arrived=2027-02-03").json()
    assert soon == {"due_on": "2027-02-05", "late": False, "words": "due in 2 business days",
                    "future": False}
    late = call(member, "get", f"{url}&arrived=2027-01-20").json()
    assert late["late"] and late["due_on"] == "2027-01-22"


# ------------------------------------------------------------ the steps

@pytest.mark.django_db
def test_the_steps_go_in_order(skyrun, rate, matt, member):
    req = logged(member, skyrun, rate)["id"]
    early = act(matt, req, "confirm")
    assert early.status_code == 409 and "first" in detail(early)
    assert act(matt, req, "step", {"step": "implemented", "line": ""}).status_code == 400
    done = act(matt, req, "step", {"step": "implemented", "line": "$289 a night Jul 1-7"})
    assert done.status_code == 200 and done.json()["step_label"] == "Implemented"
    assert datetime.fromisoformat(done.json()["step_at"]) == NOW
    again = act(matt, req, "step", {"step": "declined", "line": "No"})
    assert again.status_code == 409
    confirmed = act(matt, req, "confirm", when=moment(date(2027, 2, 3), 15))
    assert confirmed.status_code == 200 and confirmed.json()["standing"] == "on time"
    assert act(matt, req, "confirm").status_code == 409


@pytest.mark.django_db
def test_who_records_the_steps(skyrun, rate, matt, member, manager, fcc, ff, cf, viewer):
    from .factories import ClientAssignmentFactory

    ClientAssignmentFactory(tenant=skyrun.tenant, user=cf.user, company=skyrun)
    req = logged(member, skyrun, rate)["id"]
    line = {"step": "implemented", "line": "Done"}
    for refused in (member, ff, cf, viewer):
        r = act(refused, req, "step", line)
        assert r.status_code == 403, (refused.role, r.content)
    assert act(manager, req, "step", line).status_code == 200      # any request
    second = logged(member, skyrun, rate)["id"]
    assert act(fcc, second, "step", line).status_code == 200       # the client owner too
    third = logged(member, skyrun, rate)["id"]
    assert act(matt, third, "step", line).status_code == 200       # the assignee


@pytest.mark.django_db
def test_a_withdrawn_request_takes_no_step(skyrun, rate, matt, member, manager):
    req = logged(member, skyrun, rate)["id"]
    assert act(manager, req, "withdraw", {"reason": "A duplicate of R-0"}).status_code == 200
    r = act(matt, req, "step", {"step": "implemented", "line": "Done"})
    assert r.status_code == 403


# ------------------------------------------------------------ Bryan's rule

@pytest.mark.django_db
def test_nobody_changes_a_request_that_is_or_was_assigned_to_them(seeded_tenant, skyrun,
                                                                 member, manager2, fcc):
    # The assignee is a manager themselves, and the client owner later takes it.
    boss = person(seeded_tenant, skyrun, ticked=True)
    rate = switch_on(skyrun, boss.user)
    req = logged(member, skyrun, rate)["id"]
    for action, body in (("edit", {"changes": {"unit": "Silver Star 205"}, "reason": "Typo"}),
                         ("withdraw", {"reason": "Duplicate"}),
                         ("correct", {"field": "arrived_on", "value": "2027-02-02",
                                      "reason": "It came on Tuesday"})):
        r = act(boss, req, action, body)
        assert r.status_code == 403 and detail(r) == A.ASSIGNED, action
    page = call(boss, "get", f"/api/requests/{req}").json()
    assert not page["may"]["edit"] and page["why"]["edit"] == A.ASSIGNED
    assert page["why"]["correct"]["arrived_on"] == A.ASSIGNED
    # Reassigned to the client owner: the rule still holds for both of them.
    assert act(manager2, req, "reassign", {"assignee": str(fcc.user.pk)}).status_code == 200
    for who in (boss, fcc):
        r = act(who, req, "withdraw", {"reason": "Duplicate"})
        assert r.status_code == 403 and detail(r) == A.ASSIGNED
    # Someone never assigned may.
    assert act(manager2, req, "edit", {"changes": {"unit": "Silver Star 205"},
                                       "reason": "Typo"}).status_code == 200


@pytest.mark.django_db
def test_nobody_corrects_a_step_they_recorded(skyrun, rate, member, manager, manager2):
    req = logged(member, skyrun, rate)["id"]
    act(manager, req, "step", {"step": "implemented", "line": "Done"})
    act(manager, req, "confirm", when=moment(date(2027, 2, 3), 11))
    for field in ("step_at", "confirmed_at"):
        r = act(manager, req, "correct", {"field": field, "value": "2027-02-03T09:30",
                                          "reason": "Done earlier"},
                when=moment(date(2027, 2, 3), 12))
        assert r.status_code == 403 and detail(r) == A.RECORDED, field
    ok = act(manager2, req, "correct", {"field": "step_at", "value": "2027-02-03T09:30",
                                        "reason": "Done earlier"},
             when=moment(date(2027, 2, 3), 12))
    assert ok.status_code == 200, ok.content


@pytest.mark.django_db
def test_the_practice_owner_corrects_within_the_rule_and_nothing_more(skyrun, rate, member,
                                                                      ff):
    req = logged(member, skyrun, rate)["id"]
    ok = act(ff, req, "correct", {"field": "arrived_on", "value": "2027-01-29",
                                  "reason": "It came on Friday"})
    assert ok.status_code == 200 and ok.json()["due_on"] == "2027-02-02"
    for action, body in (("edit", {"changes": {"unit": "X"}, "reason": "r"}),
                         ("withdraw", {"reason": "r"}), ("reassign", {"assignee": "x"})):
        assert act(ff, req, action, body).status_code == 403, action
    assert log(ff, skyrun, rate).status_code == 403


# ------------------------------------------------------------ corrections

@pytest.mark.django_db
def test_correcting_the_arrival_day_works_the_deadline_out_again(skyrun, rate, member,
                                                               manager):
    req = logged(member, skyrun, rate, arrived="2027-02-03")["id"]
    r = act(manager, req, "correct", {"field": "arrived_on", "value": "2027-02-01",
                                      "reason": "It came on Monday"})
    page = r.json()
    assert page["due_on"] == "2027-02-03" and page["corrected"]
    changes = [(h["field"], h["old"], h["new"], h["reason"]) for h in page["history"]
               if h["kind"] == "corrected"]
    assert changes == [
        ("arrived_on", "2027-02-03", "2027-02-01", "It came on Monday"),
        ("due_on", "2027-02-05", "2027-02-03",
         "The arrival day was corrected. The due day was worked out again."),
    ]


@pytest.mark.django_db
def test_a_corrected_deadline_moves_the_due_day(skyrun, rate, member, manager):
    req = logged(member, skyrun, rate, arrived="2027-02-03")["id"]
    r = act(manager, req, "correct", {"field": "deadline_days", "value": 0,
                                      "reason": "Same-day promise"})
    assert r.status_code == 200 and r.json()["due_on"] == "2027-02-03"


@pytest.mark.django_db
def test_times_keep_their_order_and_never_reach_the_future(skyrun, rate, matt, member,
                                                          manager):
    req = logged(member, skyrun, rate, arrived="2027-02-02")["id"]
    act(matt, req, "step", {"step": "declined", "line": "Below the floor"},
        when=moment(date(2027, 2, 3), 9))
    act(matt, req, "confirm", when=moment(date(2027, 2, 3), 9, 30))
    bad = [
        {"field": "step_at", "value": "2027-02-01T12:00", "reason": "r"},     # before arrival
        {"field": "step_at", "value": "2027-02-03T09:45", "reason": "r"},     # after confirm
        {"field": "confirmed_at", "value": "2027-02-03T08:00", "reason": "r"},  # before step
        {"field": "confirmed_at", "value": "2027-02-03T11:00", "reason": "r"},  # the future
        {"field": "arrived_on", "value": "2027-02-04", "reason": "r"},          # the future
        {"field": "step_at", "value": "2027-02-02T12:00", "reason": ""},        # no reason
    ]
    for body in bad:
        r = act(manager, req, "correct", body)
        assert r.status_code == 400, body
    good = act(manager, req, "correct", {"field": "confirmed_at", "value": "2027-02-03T09:15",
                                         "reason": "Called her at 9:15"})
    assert good.status_code == 200
    history = [h for h in good.json()["history"] if h["field"] == "confirmed_at"]
    assert history[0]["kind"] == "confirmed"
    assert datetime.fromisoformat(history[-1]["old"]) == moment(date(2027, 2, 3), 9, 30)


# ------------------------------------------------------------ edits and withdrawals

@pytest.mark.django_db
def test_managers_edit_fields_with_a_reason_and_the_type_never_changes(skyrun, rate, member,
                                                                      manager):
    req = logged(member, skyrun, rate)["id"]
    no_reason = act(manager, req, "edit", {"changes": {"unit": "Silver Star 205"},
                                           "reason": ""})
    assert no_reason.status_code == 400
    r = act(manager, req, "edit", {"changes": {"unit": "Silver Star 205",
                                               "arrived_by": "call"},
                                   "reason": "Checked the lease"})
    page = r.json()
    assert page["values"]["unit"] == "Silver Star 205" and page["arrived_by"] == "call"
    edits = {(h["field"], h["old"], h["new"]) for h in page["history"] if h["kind"] == "edited"}
    assert edits == {("unit", "Silver Star 204", "Silver Star 205"),
                     ("arrived_by", "Email", "Call")}
    assert page["corrected"]
    typed = act(manager, req, "edit", {"changes": {"type": "x"}, "reason": "r"})
    assert typed.status_code == 400 and "withdraw it and log it again" in detail(typed)
    assert act(member, req, "edit", {"changes": {"unit": "Y"}, "reason": "r"}).status_code \
        == 403


@pytest.mark.django_db
def test_a_withdrawal_has_a_reason_and_cannot_be_undone(skyrun, rate, member, manager):
    req = logged(member, skyrun, rate)["id"]
    assert act(manager, req, "withdraw", {"reason": ""}).status_code == 400
    r = act(manager, req, "withdraw", {"reason": "The owner changed their mind"})
    page = r.json()
    assert page["state"] == "withdrawn" and page["withdrawn_reason"] == \
        "The owner changed their mind" and page["corrected"]
    assert act(manager, req, "withdraw", {"reason": "again"}).status_code == 409
    assert act(manager, req, "reassign", {"assignee": str(manager.user.pk)}).status_code == 409


@pytest.mark.django_db
def test_a_withdrawn_request_offers_no_change_and_takes_none(skyrun, rate, member, manager):
    req = logged(member, skyrun, rate)["id"]
    gone = act(manager, req, "withdraw", {"reason": "A duplicate"})
    assert gone.status_code == 200, gone.content
    page = gone.json()
    assert page["may"] == {"step": False, "confirm": False, "reassign": False, "edit": False,
                           "withdraw": False, "correct": {}}
    assert page["why"] == {"edit": "", "withdraw": "", "correct": {}}
    for action, body in (("edit", {"changes": {"unit": "Silver Star 205"}, "reason": "r"}),
                         ("correct", {"field": "deadline_days", "value": 3, "reason": "r"})):
        r = act(manager, req, action, body)
        assert r.status_code == 409 and "nothing on it changes now" in detail(r), r.content


@pytest.mark.django_db
def test_the_history_says_what_happened_in_words(skyrun, rate, matt, member, manager):
    """Each entry carries its values' shape (a time, a day, business days or
    words) for the page to say in the company's words. A step reads as what
    was done, a "follows" link as the earlier request's number, and an edited
    field of the type by the type's own label. The stored values don't change."""
    first = logged(member, skyrun, rate)["id"]
    req = logged(member, skyrun, rate, arrived="2027-02-02")["id"]
    assert act(matt, req, "step", {"step": "implemented",
                                   "line": "$289 a night Jul 1-7"}).status_code == 200
    assert act(matt, req, "confirm", when=moment(date(2027, 2, 3), 15)).status_code == 200
    for minute, body in ((0, {"field": "confirmed_at", "value": "2027-02-03T14:30",
                              "reason": "Called at 2:30"}),
                         (10, {"field": "arrived_on", "value": "2027-02-01",
                               "reason": "It came on Monday"}),
                         (20, {"field": "deadline_days", "value": 3,
                               "reason": "Agreed with the owner"})):
        r = act(manager, req, "correct", body, when=moment(date(2027, 2, 3), 16, minute))
        assert r.status_code == 200, r.content
    r = act(manager, req, "edit", {"changes": {"follows": first, "unit": "Silver Star 205"},
                                   "reason": "The same owner"},
            when=moment(date(2027, 2, 3), 17))
    assert r.status_code == 200, r.content
    by = {}
    for h in r.json()["history"]:
        by.setdefault((h["kind"], h["field"]), []).append(h)
    step = by[("step", "step")][0]
    assert (step["kind_label"], step["field_label"], step["old"], step["new"],
            step["shape"]) == ("Implemented", "", "", "$289 a night Jul 1-7", "text")
    assert by[("confirmed", "confirmed_at")][0]["shape"] == "time"
    fixed = by[("corrected", "confirmed_at")][0]
    assert (fixed["field_label"], fixed["shape"]) == ("When it was confirmed", "time")
    assert datetime.fromisoformat(fixed["new"]) == moment(date(2027, 2, 3), 14, 30)
    arrived = by[("corrected", "arrived_on")][0]
    assert (arrived["field_label"], arrived["old"], arrived["new"], arrived["shape"]) == \
        ("The day it arrived", "2027-02-02", "2027-02-01", "day")
    assert {(h["field_label"], h["shape"]) for h in by[("corrected", "due_on")]} == \
        {("The due day", "day")}
    days = by[("corrected", "deadline_days")][0]
    assert (days["field_label"], days["old"], days["new"], days["shape"]) == \
        ("The deadline", "2", "3", "days")
    follows = by[("edited", "follows")][0]
    assert (follows["field_label"], follows["old"], follows["new"]) == ("Follows", "", "R-1")
    unit = by[("edited", "unit")][0]
    assert (unit["field_label"], unit["old"], unit["new"]) == \
        ("Unit", "Silver Star 204", "Silver Star 205")


@pytest.mark.django_db
def test_the_owner_came_back(skyrun, rate, member):
    first = logged(member, skyrun, rate)
    second = logged(member, skyrun, rate, follows=first["id"])
    assert second["follows"] == {"id": first["id"], "label": "R-1"}
    page = call(member, "get", f"/api/requests/{first['id']}").json()
    assert page["followed_by"] == [{"id": second["id"], "label": "R-2"}]
    rows = call(member, "get", f"/api/requests/companies/{skyrun.pk}?view=all").json()["rows"]
    assert {r["label"]: r["came_back"] for r in rows} == {"R-1": True, "R-2": False}


@pytest.mark.django_db
def test_reassigning_needs_someone_who_isnt_only_a_viewer(skyrun, rate, member, manager,
                                                          viewer):
    req = logged(member, skyrun, rate)["id"]
    r = act(manager, req, "reassign", {"assignee": str(viewer.user.pk)})
    assert r.status_code == 400
    ok = act(manager, req, "reassign", {"assignee": str(member.user.pk)})
    assert ok.status_code == 200 and ok.json()["assignee"]["id"] == str(member.user.pk)
    assert act(member, req, "reassign", {"assignee": str(manager.user.pk)}).status_code == 403


# ------------------------------------------------------------ the queue

@pytest.mark.django_db
def test_the_queue_puts_past_due_first_and_filters(skyrun, rate, matt, member, manager):
    late = logged(member, skyrun, rate, arrived="2027-01-27",
                  values={**VALUES, "homeowner": "Late Lee"})["id"]
    today = logged(member, skyrun, rate, arrived="2027-02-01",
                   values={**VALUES, "homeowner": "Today Tia", "unit": "Moose 3"})["id"]
    later = logged(member, skyrun, rate, arrived="2027-02-03")["id"]
    done = logged(member, skyrun, rate, arrived="2027-02-02")["id"]
    act(matt, done, "step", {"step": "implemented", "line": "Done"})
    act(matt, done, "confirm")
    gone = logged(member, skyrun, rate, arrived="2027-02-02")["id"]
    act(manager, gone, "withdraw", {"reason": "Duplicate"})
    base = f"/api/requests/companies/{skyrun.pk}"

    def ids(view, q=""):
        rows = call(member, "get", f"{base}?view={view}&q={q}").json()["rows"]
        return [r["id"] for r in rows]

    assert ids("open") == [late, today, later]
    assert ids("past_due") == [late] and ids("due_today") == [today]
    assert ids("confirmed") == [done] and ids("withdrawn") == [gone]
    assert set(ids("all")) == {late, today, later, done, gone}
    assert ids("all", "moose") == [today] and ids("all", "lee") == [late]
    queue = call(member, "get", base).json()
    assert queue["counts"] == {"open": 3, "due_today": 1, "past_due": 1}
    assert queue["may"] == {"log": True, "settings": False}


# ------------------------------------------------------------ acting as someone

@pytest.mark.django_db
def test_nothing_changes_while_acting_as_someone(skyrun, rate, member, ff):
    req = logged(member, skyrun, rate)["id"]
    with at(NOW):
        client = Client()
        client.force_login(ff.user)
        started = client.post("/api/act-as/", json.dumps({"membership": str(member.pk)}),
                              content_type="application/json")
        assert started.status_code in (200, 201), started.content
        seen = client.get(f"/api/requests/{req}")
        assert seen.status_code == 200
        r = client.post(f"/api/requests/companies/{skyrun.pk}",
                        json.dumps({"type": str(rate.pk), "arrived_on": "2027-02-03",
                                    "arrived_by": "email", "words": "w", "values": VALUES}),
                        content_type="application/json")
    assert r.status_code == 403 and "acting as" in detail(r)
    assert LoggedRequest.all_objects.count() == 1

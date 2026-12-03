"""P18 Requests, build step 2: practice isolation and role boundaries, the
two test families every module ships with (docs/p18_requests.md, "People"
and "Tests").

- Another practice, another company, an assistant and an unassigned
  associate get a 404 on every route.
- A company with Requests off is a 404 for everyone.
- A Viewer can't log; a member can't manage; the practice owner can't log or
  record steps; an associate is read only; a ticked Viewer stays a Viewer.

Every call runs on a pinned clock: nothing here reads the real date.
"""

from __future__ import annotations

import pytest

from apps.request_queue.models import LoggedRequest, RequestType
from apps.tenancy.models import AuditEvent

from . import registry_config  # noqa: F401
from .conftest import _member
from .factories import ClientAssignmentFactory, ClientCompanyFactory, MembershipFactory
from .requests_kit import (  # noqa: F401  (fixtures)
    NOW, VALUES, act, call, log, logged, manager, matt, member, person, rate, skyrun,
    switch_on, viewer,
)

pytestmark = pytest.mark.django_db

STEP = {"step": "implemented", "line": "$289 a night Jul 1-7, net to owner"}


def every_route(company, req_id, type_id):
    """Each route once, with a body that would pass for someone allowed."""
    c = f"/api/requests/companies/{company.pk}"
    r = f"/api/requests/{req_id}"
    return [
        ("get", c, None),
        ("post", c, {"type": str(type_id), "arrived_on": "2027-02-03", "arrived_by": "email",
                     "words": "Please", "values": VALUES}),
        ("get", f"{c}/form", None),
        ("get", f"{c}/preview?type={type_id}&arrived=2027-02-03", None),
        ("get", f"{c}/settings", None),
        ("put", f"{c}/settings", {"type": str(type_id), "deadline_days": 3}),
        ("get", r, None),
        ("post", f"{r}/step", STEP),
        ("post", f"{r}/confirm", {}),
        ("post", f"{r}/reassign", {"assignee": "00000000-0000-4000-8000-000000000000"}),
        ("post", f"{r}/edit", {"changes": {"unit": "X"}, "reason": "r"}),
        ("post", f"{r}/correct", {"field": "arrived_on", "value": "2027-01-29",
                                  "reason": "r"}),
        ("post", f"{r}/withdraw", {"reason": "r"}),
    ]


def all_404(who, company, req_id, type_id):
    for method, url, body in every_route(company, req_id, type_id):
        r = call(who, method, url, body)
        assert r.status_code == 404, (who.role, method, url, r.status_code)
    assert call(who, "get", "/api/requests/companies").json() == {"companies": []}


def unchanged(req_id):
    req = LoggedRequest.all_objects.get(pk=req_id)
    assert (req.step, req.confirmed_at, req.withdrawn_at, req.corrected) == ("", None, None,
                                                                             False)


# ------------------------------------------------------------ isolation

def test_another_practice_sees_nothing(skyrun, rate, member, tenant_b):
    req = logged(member, skyrun, rate)["id"]
    from apps.crm.seed import seed_tenant

    seed_tenant(tenant_b)
    for role in ("FF", "CF", "VA"):
        all_404(_member(tenant_b, role), skyrun, req, rate.pk)
    elsewhere = ClientCompanyFactory(tenant=tenant_b)
    all_404(_member(tenant_b, "FCC", company=elsewhere), skyrun, req, rate.pk)
    unchanged(req)
    assert LoggedRequest.all_objects.count() == 1


def test_another_company_of_the_same_practice_sees_nothing(seeded_tenant, skyrun, rate,
                                                          member):
    req = logged(member, skyrun, rate)["id"]
    other = ClientCompanyFactory(tenant=seeded_tenant)
    other_owner = _member(seeded_tenant, "FCC", company=other)
    other_member = _member(seeded_tenant, "ECC", company=other)
    for who in (other_owner, other_member):
        all_404(who, skyrun, req, rate.pk)
    # Its own company with Requests on doesn't open SkyRun's either.
    switch_on(other, other_owner.user)
    listed = call(other_owner, "get", "/api/requests/companies").json()["companies"]
    assert [c["id"] for c in listed] == [str(other.pk)]
    for who in (other_owner, other_member):
        assert call(who, "get", f"/api/requests/{req}").status_code == 404
        assert act(who, req, "withdraw", {"reason": "r"}).status_code == 404
    unchanged(req)


def test_an_assistant_and_an_unassigned_associate_see_nothing(seeded_tenant, skyrun, rate,
                                                              member, va, cf):
    req = logged(member, skyrun, rate)["id"]
    all_404(va, skyrun, req, rate.pk)
    all_404(cf, skyrun, req, rate.pk)
    # An assignment that was removed is no assignment.
    ClientAssignmentFactory(tenant=seeded_tenant, user=cf.user, company=skyrun,
                            removed_at=NOW)
    all_404(cf, skyrun, req, rate.pk)
    unchanged(req)


def test_a_company_with_requests_off_is_404_for_everyone(seeded_tenant, skyrun, rate, matt,
                                                         member, manager, fcc, ff, cf):
    ClientAssignmentFactory(tenant=seeded_tenant, user=cf.user, company=skyrun)
    req = logged(member, skyrun, rate)["id"]
    skyrun.requests_enabled = False
    skyrun.save(update_fields=["requests_enabled"])
    for who in (matt, member, manager, fcc, ff, cf):
        all_404(who, skyrun, req, rate.pk)
    unchanged(req)


def test_a_revoked_user_sees_nothing(skyrun, rate, member):
    req = logged(member, skyrun, rate)["id"]
    member.revoked_at = NOW
    member.save(update_fields=["revoked_at"])
    r = call(member, "get", f"/api/requests/{req}")
    assert r.status_code in (401, 403, 404)


# ------------------------------------------------------------ role boundaries

def test_a_viewer_sees_the_queue_and_changes_nothing(skyrun, rate, member, viewer):
    req = logged(member, skyrun, rate)["id"]
    assert call(viewer, "get", f"/api/requests/companies/{skyrun.pk}").status_code == 200
    page = call(viewer, "get", f"/api/requests/{req}").json()
    assert not any(v for k, v in page["may"].items() if k != "correct") \
        and page["may"]["correct"] == {}
    assert log(viewer, skyrun, rate).status_code == 403
    assert call(viewer, "get", f"/api/requests/companies/{skyrun.pk}/form").status_code == 403
    for action, body in (("step", STEP), ("confirm", {}), ("reassign", {"assignee": "x"}),
                         ("edit", {"changes": {"unit": "X"}, "reason": "r"}),
                         ("correct", {"field": "arrived_on", "value": "2027-01-29",
                                      "reason": "r"}),
                         ("withdraw", {"reason": "r"})):
        assert act(viewer, req, action, body).status_code == 403, action
    assert call(viewer, "get", f"/api/requests/companies/{skyrun.pk}/settings") \
        .status_code == 404
    unchanged(req)


def test_a_ticked_viewer_stays_a_viewer(seeded_tenant, skyrun, rate, member):
    ticked = person(seeded_tenant, skyrun, level="viewer", ticked=True)
    req = logged(member, skyrun, rate)["id"]
    assert log(ticked, skyrun, rate).status_code == 403
    for action, body in (("reassign", {"assignee": str(member.user.pk)}),
                         ("withdraw", {"reason": "r"}), ("step", STEP)):
        assert act(ticked, req, action, body).status_code == 403, action
    unchanged(req)


def test_a_member_logs_and_sees_everything_but_manages_nothing(skyrun, rate, matt, member):
    req = logged(member, skyrun, rate)["id"]
    other = logged(matt, skyrun, rate)["id"]
    rows = call(member, "get", f"/api/requests/companies/{skyrun.pk}?view=all").json()["rows"]
    assert {r["id"] for r in rows} == {req, other}
    for action, body in (("step", STEP), ("reassign", {"assignee": str(matt.user.pk)}),
                         ("edit", {"changes": {"unit": "X"}, "reason": "r"}),
                         ("correct", {"field": "arrived_on", "value": "2027-01-29",
                                      "reason": "r"}),
                         ("withdraw", {"reason": "r"})):
        assert act(member, req, action, body).status_code == 403, action
    assert call(member, "get", f"/api/requests/companies/{skyrun.pk}/settings") \
        .status_code == 404
    unchanged(req)


def test_a_client_user_on_no_team_logs_like_a_member(seeded_tenant, skyrun, rate):
    from apps.work.models import ClientTeamMember

    loner = _member(seeded_tenant, "ECC", company=skyrun)
    ClientTeamMember.all_objects.filter(membership=loner).delete()
    assert log(loner, skyrun, rate).status_code == 201


def test_the_practice_owner_sees_and_settles_but_never_logs_or_records_steps(skyrun, rate,
                                                                            member, ff):
    req = logged(member, skyrun, rate)["id"]
    assert call(ff, "get", "/api/requests/companies").json()["companies"] == [
        {"id": str(skyrun.pk), "name": skyrun.name}]
    assert call(ff, "get", f"/api/requests/{req}").status_code == 200
    assert log(ff, skyrun, rate).status_code == 403
    assert call(ff, "get", f"/api/requests/companies/{skyrun.pk}/form").status_code == 403
    assert act(ff, req, "step", STEP).status_code == 403
    assert call(ff, "get", f"/api/requests/companies/{skyrun.pk}/settings").status_code == 200
    unchanged(req)


def test_an_assigned_associate_reads_and_changes_nothing(seeded_tenant, skyrun, rate, member,
                                                         cf):
    ClientAssignmentFactory(tenant=seeded_tenant, user=cf.user, company=skyrun)
    req = logged(member, skyrun, rate)["id"]
    assert call(cf, "get", f"/api/requests/companies/{skyrun.pk}").status_code == 200
    page = call(cf, "get", f"/api/requests/{req}").json()
    assert not any(v for k, v in page["may"].items() if k != "correct") \
        and page["may"]["correct"] == {}
    assert log(cf, skyrun, rate).status_code == 403
    for action, body in (("step", STEP), ("confirm", {}), ("reassign", {"assignee": "x"}),
                         ("edit", {"changes": {"unit": "X"}, "reason": "r"}),
                         ("correct", {"field": "arrived_on", "value": "2027-01-29",
                                      "reason": "r"}),
                         ("withdraw", {"reason": "r"})):
        assert act(cf, req, action, body).status_code == 403, action
    assert call(cf, "get", f"/api/requests/companies/{skyrun.pk}/settings").status_code == 404
    unchanged(req)


# ------------------------------------------------------------ settings

def test_settings_are_the_practice_owners_and_the_client_owners(skyrun, rate, matt, member,
                                                                manager, fcc, ff):
    url = f"/api/requests/companies/{skyrun.pk}/settings"
    before = logged(member, skyrun, rate)
    for who in (manager, member, matt):
        assert call(who, "put", url, {"type": str(rate.pk), "deadline_days": 3}) \
            .status_code == 404
    r = call(fcc, "put", url, {"type": str(rate.pk), "deadline_days": 3,
                               "assignee": str(member.user.pk)})
    assert r.status_code == 200, r.content
    [shown] = r.json()["types"]
    assert (shown["deadline_days"], shown["assignee"]) == (3, str(member.user.pk))
    # Requests already logged keep their deadline; new ones take the new one.
    kept = call(member, "get", f"/api/requests/{before['id']}").json()
    assert (kept["deadline_days"], kept["due_on"]) == (2, before["due_on"])
    after = logged(member, skyrun, rate, arrived="2027-02-03")
    assert (after["deadline_days"], after["due_on"]) == (3, "2027-02-08")
    assert after["assignee"]["id"] == str(member.user.pk)
    audit = AuditEvent.all_objects.filter(verb="requests.settings_changed").get()
    assert audit.payload["deadline_days"] == {"from": 2, "to": 3}
    assert audit.actor_id == fcc.user_id
    calendar = call(ff, "put", url, {"weekdays": [0, 1, 2, 3, 4], "closed": [
        {"day": "2028-01-01", "name": "New Year's Day"}]})
    assert calendar.status_code == 200, calendar.content
    assert calendar.json()["calendar"]["closed"] == [
        {"day": "2028-01-01", "name": "New Year's Day"}]
    assert AuditEvent.all_objects.filter(verb="requests.settings_changed").count() == 2


def test_settings_refuse_what_cannot_be(skyrun, rate, viewer, fcc):
    url = f"/api/requests/companies/{skyrun.pk}/settings"
    for body in ({"type": str(rate.pk), "deadline_days": 31},
                 {"type": str(rate.pk), "deadline_days": -1},
                 {"type": str(rate.pk), "deadline_days": "two"},
                 {"type": str(rate.pk), "assignee": str(viewer.user.pk)},
                 {"time_zone": "Mars/Olympus"},
                 {"weekdays": []},
                 {"weekdays": [7]},
                 {"closed": [{"day": "2028-01-01", "name": "A"},
                             {"day": "2028-01-01", "name": "B"}]},
                 {"closed": [{"day": "someday", "name": "A"}]},
                 {"closed": [{"day": "2028-01-01", "name": ""}]}):
        r = call(fcc, "put", url, body)
        assert r.status_code == 400, (body, r.content)
    assert RequestType.all_objects.get(pk=rate.pk).deadline_days == 2
    assert not AuditEvent.all_objects.filter(verb="requests.settings_changed").exists()


def test_a_membership_of_another_practice_never_opens_a_request_by_its_id(skyrun, rate,
                                                                         member, tenant_b):
    req = logged(member, skyrun, rate)["id"]
    stranger = MembershipFactory(tenant=tenant_b, role="FF")
    assert call(stranger, "get", f"/api/requests/{req}").status_code == 404
    assert call(stranger, "get", "/api/requests/not-an-id").status_code == 404
    assert call(stranger, "get", "/api/requests/companies/2027-02-03").status_code == 404

"""P18 Requests, build step 5: the scorecard's two KPIs (docs/p18_requests.md,
"Scorecard"). Every call runs on a pinned clock: nothing here reads the real
date.

Weeks start on Monday. The command runs on Monday, January 4, 2027, and the
requests (two business days each) are:

| | Arrived | Due | What happened |
|---|---|---|---|
| R-1 | Mon Jan 4 | Wed Jan 6 | confirmed Tue Jan 5: on time |
| R-2 | Tue Jan 5 | Thu Jan 7 | confirmed Tue Jan 12: late, and past due at that week's end |
| R-3 | Wed Jan 6 | Fri Jan 8 | withdrawn Thu Jan 7: left out |
| R-4 | Mon Jan 18 | Wed Jan 20 | confirmed Wed Jan 20 at 5 PM: on time |

So the week of January 4 is 1 of 2 (50%), the week of January 11 has
nothing due, the week of January 18 is 1 of 1 (100%), and January is 2 of 3
(66.7%), not the 75% an average of the weeks would say.
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from io import StringIO
from types import SimpleNamespace

import pytest
from django.core.management import call_command

from apps.request_queue import feeds as request_feeds
from apps.request_queue.models import RequestType
from apps.scorecard import periods as P
from apps.scorecard import readings as scorecard_readings
from apps.scorecard.models import Kpi, KpiAppFeed, KpiReading, KpiReadingChange, KpiReminder
from apps.tenancy.demo.clock import at, moment

from . import registry_config  # noqa: F401
from .conftest import _member
from .factories import ClientCompanyFactory, KpiFactory, ScorecardFactory, \
    ScorecardPageFactory
from .requests_kit import (  # noqa: F401  (fixtures)
    act, call, logged, matt, member, person, skyrun,
)

pytestmark = pytest.mark.django_db

STEP = {"step": "implemented", "line": "$289 a night Jul 1-7, net to owner"}
#: Wednesday, February 3, 2027, 10:00 in Denver: every week above has closed.
NOW = moment(date(2027, 2, 3), 10)


def day(month, d, hour=10, minute=0):
    return moment(date(2027, month, d), hour, minute)


def settle(who, req_id, when):
    """Step 1 recorded at `when`, and confirmed a minute later."""
    r = act(who, req_id, "step", STEP, when=when)
    assert r.status_code == 200, r.content
    r = act(who, req_id, "confirm", when=when + timedelta(minutes=1))
    assert r.status_code == 200, r.content


def readings_of(kpi) -> dict:
    return {r.period_start: (r.value, r.counts) for r in
            KpiReading.all_objects.filter(kpi=kpi, membership__isnull=True)}


def board(who, company, *, when=NOW, **params) -> dict:
    query = "&".join(f"{k}={v}" for k, v in {"company": company.pk, **params}.items())
    r = call(who, "get", f"/api/scorecard/?{query}", when=when)
    assert r.status_code == 200, r.content
    return r.json()


def tile_of(page: dict, kpi) -> dict:
    return next(t for t in page["kpis"] if t["id"] == str(kpi.pk))


def the_list(who, kpi, first, last, *, when=NOW):
    return call(who, "get", f"/api/requests/kpis/{kpi.pk}/list?first={first}&last={last}",
                when=when)


def sweep_at(when, tenant_id):
    with at(when):
        return request_feeds.run_due(tenant_id)


@pytest.fixture
def reservations(seeded_tenant, skyrun):
    card = ScorecardFactory(tenant=seeded_tenant, company=skyrun)
    return ScorecardPageFactory(tenant=seeded_tenant, scorecard=card, name="Reservations")


@pytest.fixture
def switched(skyrun, matt, reservations):
    """Requests switched on by the command on Monday, January 4, 2027."""
    with at(day(1, 4, 9)):
        call_command("request_queue", str(skyrun.pk), "on", "--type", "owner_rate_change",
                     "--assignee", matt.user.email, "--page", "Reservations",
                     stdout=StringIO())
    feeds = {f.measure: f for f in KpiAppFeed.all_objects.filter(
        kpi__scorecard__company=skyrun).select_related("kpi")}
    return SimpleNamespace(rate=RequestType.all_objects.get(company=skyrun),
                           on_time=feeds["requests_on_time"].kpi,
                           past_due=feeds["requests_past_due"].kpi)


@pytest.fixture
def story(switched, skyrun, matt, member, fcc):
    rate = switched.rate
    r1 = logged(member, skyrun, rate, arrived="2027-01-04", when=day(1, 4))["id"]
    settle(matt, r1, day(1, 5))
    r2 = logged(member, skyrun, rate, arrived="2027-01-05", when=day(1, 5))["id"]
    r3 = logged(member, skyrun, rate, arrived="2027-01-06", when=day(1, 6))["id"]
    gone = act(fcc, r3, "withdraw", {"reason": "The owner sold the unit"}, when=day(1, 7))
    assert gone.status_code == 200, gone.content
    settle(matt, r2, day(1, 12))
    r4 = logged(member, skyrun, rate, arrived="2027-01-18", when=day(1, 18))["id"]
    settle(matt, r4, day(1, 20, 17))
    return SimpleNamespace(**vars(switched), r1=r1, r2=r2, r3=r3, r4=r4)


# ------------------------------------------------------------ the two KPIs

def test_the_command_makes_the_two_kpis_once_as_the_spec_sets_them(switched, skyrun, matt,
                                                                   reservations):
    on, late = switched.on_time, switched.past_due
    assert (on.name, on.kind, on.direction, on.target_value, on.behind_band_pct, on.cadence,
            on.rollup, on.tile, on.audience, on.feed) == (
        "Owner rate requests confirmed on time", "percent", "higher", 100, 10, "weekly",
        "average", "number_trend", "page", Kpi.Feed.APP)
    assert (late.name, late.kind, late.direction, late.target_value, late.cadence,
            late.rollup) == ("Owner rate requests past due", "count", "lower", 0, "weekly",
                             "last")
    for kpi in (on, late):
        assert (kpi.page_id, kpi.reading_owner_id) == (reservations.pk, matt.user_id)
        feed = kpi.app_feed
        assert (feed.param, feed.param_label, feed.active) == (
            str(switched.rate.pk), "Owner rate change", True)
    # Renamed and archived, then switched on again: found by their feed, never
    # made again.
    Kpi.all_objects.filter(pk=on.pk).update(name="Rate requests on time")
    with at(day(1, 6)):
        Kpi.all_objects.filter(pk=late.pk).update(archived_at=day(1, 6))
        out = StringIO()
        call_command("request_queue", str(skyrun.pk), "on", "--type", "owner_rate_change",
                     "--assignee", matt.user.email, "--page", "Reservations", stdout=out)
    assert 'The KPI "Rate requests on time" was there already (kept as it is).' in \
        out.getvalue()
    assert "(archived)" in out.getvalue()
    assert KpiAppFeed.all_objects.filter(kpi__scorecard__company=skyrun).count() == 2


def test_each_week_counts_the_requests_due_in_it(story, seeded_tenant):
    assert readings_of(story.on_time) == {
        date(2027, 1, 4): (Decimal("50"), {"n": 1, "of": 2}),
        date(2027, 1, 18): (Decimal("100"), {"n": 1, "of": 1}),
    }                                                   # nothing decided: no reading
    assert readings_of(story.past_due) == {
        date(2027, 1, 4): (Decimal("1"), None),         # R-2 was past due at that week's end
        date(2027, 1, 11): (Decimal("0"), None),        # 0 is a real reading
        date(2027, 1, 18): (Decimal("0"), None),
    }
    # The hourly pass reads the weeks since, and marks only the open one "so far".
    assert sweep_at(NOW, seeded_tenant.pk) == {"ran": 2, "failed": 0}
    marks = {r.period_start: r.provisional for r in
             KpiReading.all_objects.filter(kpi=story.past_due)}
    assert marks == {date(2027, 1, 4): False, date(2027, 1, 11): False,
                     date(2027, 1, 18): False, date(2027, 1, 25): False,
                     date(2027, 2, 1): True}
    assert set(readings_of(story.on_time)) == {date(2027, 1, 4), date(2027, 1, 18)}
    assert sweep_at(NOW + timedelta(hours=1), seeded_tenant.pk) == {"ran": 0, "failed": 0}
    sources = set(KpiReading.all_objects.filter(kpi__in=[story.on_time, story.past_due])
                  .values_list("source", flat=True))
    assert sources == {KpiReading.Source.APP}


def test_a_deadline_passing_at_the_companys_midnight_moves_the_numbers(
        switched, skyrun, matt, member, seeded_tenant):
    req = logged(member, skyrun, switched.rate, arrived="2027-01-04", when=day(1, 4))["id"]
    sweep_at(day(1, 6, 23), seeded_tenant.pk)           # due Wednesday: not late yet
    assert readings_of(switched.past_due)[date(2027, 1, 4)] == (Decimal("0"), None)
    assert date(2027, 1, 4) not in readings_of(switched.on_time)
    assert sweep_at(day(1, 7, 0, 30), seeded_tenant.pk)["ran"] == 2
    assert readings_of(switched.past_due)[date(2027, 1, 4)] == (Decimal("1"), None)
    assert readings_of(switched.on_time)[date(2027, 1, 4)] == (Decimal("0"), {"n": 0, "of": 1})
    settle(matt, req, day(1, 7, 11))                    # confirmed late: still late
    assert readings_of(switched.on_time)[date(2027, 1, 4)] == (Decimal("0"), {"n": 0, "of": 1})
    assert readings_of(switched.past_due)[date(2027, 1, 4)] == (Decimal("0"), None)



def test_the_workers_hourly_scorecard_task_rereads_them(switched, skyrun, member, seeded_tenant):
    """The worker reaches the Requests pass only through the hourly scorecard
    task (scorecard.read_feeds): a deadline that passes at the company's
    midnight shows on its next run, with nothing else called."""
    from apps.scorecard.tasks import read_feeds

    logged(member, skyrun, switched.rate, arrived="2027-01-04", when=day(1, 4))
    with at(day(1, 6, 23)):                             # due Wednesday: not late yet
        read_feeds(str(seeded_tenant.pk))
    assert readings_of(switched.past_due)[date(2027, 1, 4)] == (Decimal("0"), None)
    with at(day(1, 7, 0, 30)):
        done = read_feeds(str(seeded_tenant.pk))
    assert done["requests"] == {"ran": 2, "failed": 0}
    assert readings_of(switched.past_due)[date(2027, 1, 4)] == (Decimal("1"), None)
    assert readings_of(switched.on_time)[date(2027, 1, 4)] == (Decimal("0"), {"n": 0, "of": 1})
    with at(day(1, 7, 1, 30)):                          # once a company day
        assert read_feeds(str(seeded_tenant.pk))["requests"] == {"ran": 0, "failed": 0}


# ------------------------------------------------------------ the board

def test_a_month_combines_its_weeks_and_a_week_with_nothing_due_is_not_missing(
        story, skyrun, ff, va, seeded_tenant):
    sweep_at(NOW, seeded_tenant.pk)
    january = board(ff, skyrun, window="custom", **{"from": "2027-01-01", "to": "2027-01-31"})
    on = tile_of(january, story.on_time)
    assert on["summary"]["value"] == 66.7                # 2 of 3, not the weeks' 75
    assert on["summary"]["counts"] == {"n": 2, "of": 3}
    assert on["summary"]["status"] == P.OFF_TRACK and on["summary"]["missing"] is None
    weeks = {p["period_start"]: p for p in on["history"]}
    assert weeks["2027-01-11"]["nothing_due"] and not weeks["2027-01-11"]["missing"]
    assert weeks["2027-01-04"]["counts"] == {"n": 1, "of": 2}
    assert on["may_enter"] is False
    assert on["feed"]["text"] == ("From Requests: Owner rate change, confirmed on time, kept "
                                  "current as each request changes")
    assert on["requests"] == {"measure": "on_time", "type": str(story.rate.pk),
                              "type_name": "Owner rate change", "company": str(skyrun.pk),
                              "list": True, "history": True, "first": "2027-01-01",
                              "last": "2027-01-31"}
    late = tile_of(january, story.past_due)
    assert late["summary"]["value"] == 0                 # the window's latest week
    assert late["summary"]["status"] == P.ON_TRACK
    assert january["counts"]["in"] == january["counts"]["of"] == 2
    # This week nothing is due: no reading, nothing carried, not counted missing.
    week = board(ff, skyrun, window="this_week")
    on = tile_of(week, story.on_time)["summary"]
    assert (on["value"], on["nothing_due"], on["missing"], on["stale"]) == (
        None, True, None, False)
    assert (week["counts"]["in"], week["counts"]["of"]) == (1, 1)
    assert tile_of(week, story.past_due)["summary"]["so_far"] is True
    # A practice assistant sees the numbers and the counts, never the list.
    seen = tile_of(board(va, skyrun, window="custom",
                         **{"from": "2027-01-01", "to": "2027-01-31"}), story.on_time)
    assert seen["summary"]["counts"] == {"n": 2, "of": 3}
    assert seen["requests"]["list"] is False
    assert the_list(va, story.on_time, "2027-01-01", "2027-01-31").status_code == 404


def test_the_list_behind_each_number_matches_it(story, seeded_tenant, tenant_b, skyrun, matt,
                                                cf, reservations):
    r = the_list(matt, story.on_time, "2027-01-04", "2027-01-10")
    assert r.status_code == 200, r.content
    week = r.json()
    assert (week["n"], week["of"]) == (1, 2)             # the reading's counts
    assert [(x["label"], x["standing"]) for x in week["counted"]] == [
        ("R-1", "on time"), ("R-2", "3 business days late")]
    assert [(x["label"], x["reason"]) for x in week["left_out"]] == [
        ("R-3", "The owner sold the unit")]
    first = week["counted"][0]
    assert (first["homeowner"], first["unit"], first["due_on"], first["logged_later"]) == (
        "Pat Owner", "Silver Star 204", "2027-01-06", 0)
    january = the_list(matt, story.on_time, "2027-01-01", "2027-01-31").json()
    assert (january["n"], january["of"]) == (2, 3)
    late = the_list(matt, story.past_due, "2027-01-04", "2027-01-10").json()
    assert (late["count"], late["period"]) == (1, "2027-01-04")
    assert [(x["label"], x["standing"]) for x in late["rows"]] == [
        ("R-2", "1 business day late")]
    # Only who sees the company's requests; a 404 for everyone else.
    other = person(seeded_tenant, ClientCompanyFactory(tenant=seeded_tenant))
    for who in (cf, other, _member(tenant_b, "FF")):
        assert the_list(who, story.on_time, "2027-01-04", "2027-01-10").status_code == 404
    hand = KpiFactory(tenant=seeded_tenant, page=reservations)
    assert the_list(matt, hand, "2027-01-04", "2027-01-10").status_code == 404
    assert call(matt, "get", "/api/requests/kpis/nope/list").status_code == 404
    assert the_list(matt, story.on_time, "2027-01-10", "2027-01-04").status_code == 400
    assert call(matt, "get", f"/api/requests/kpis/{story.on_time.pk}/list").status_code == 400


def test_a_correction_rereads_a_closed_week_and_keeps_its_history(story, fcc):
    why = {"reason": "Confirmed by phone that afternoon"}
    assert act(fcc, story.r2, "correct", {"field": "step_at", "value": "2027-01-07T14:00",
                                          **why}).status_code == 200
    assert act(fcc, story.r2, "correct", {"field": "confirmed_at",
                                          "value": "2027-01-07T15:00", **why}).status_code == 200
    assert readings_of(story.on_time)[date(2027, 1, 4)] == (Decimal("100"), {"n": 2, "of": 2})
    assert readings_of(story.past_due)[date(2027, 1, 4)] == (Decimal("0"), None)
    reading = KpiReading.all_objects.get(kpi=story.on_time, period_start=date(2027, 1, 4))
    assert [(c.previous_value, c.value) for c in
            KpiReadingChange.all_objects.filter(reading=reading).order_by("created_at")] == [
        (None, Decimal("100")), (Decimal("100"), Decimal("50")),
        (Decimal("50"), Decimal("100"))]


# ------------------------------------------------------------ feed only

def test_nobody_types_a_reading_for_them_and_the_form_says_so(story, skyrun, matt, ff,
                                                             seeded_tenant, reservations):
    for who in (matt, ff):
        r = call(who, "post", "/api/scorecard/readings/", {
            "company": str(skyrun.pk),
            "readings": [{"kpi": str(story.on_time.pk), "period_start": "2027-02-01",
                          "value": "100"}]})
        assert r.status_code == 400
        assert list(r.json()["errors"].values()) == [
            "Filled from Requests: nobody types a reading for it."]
    # With only these two, Matt has nothing to type, so no form; with a typed KPI
    # besides, the form has that one and a line for each of these.
    entry = f"/api/scorecard/entry/?company={skyrun.pk}&day=2027-01-18"
    assert call(matt, "get", entry).status_code == 403
    KpiFactory(tenant=seeded_tenant, page=reservations, reading_owner=matt.user,
               cadence="weekly")
    form = call(matt, "get", entry)
    assert form.status_code == 200, form.content
    form = form.json()
    ids = {str(story.on_time.pk), str(story.past_due.pk)}
    assert not ids & {k["id"] for k in form["kpis"]}
    assert not ids & {p["id"] for p in form["progress"]}
    filled = {f["id"]: f for f in form["filled"]}
    assert set(filled) == ids
    assert filled[str(story.on_time.pk)]["text"] == "Filled from Requests"
    assert (filled[str(story.on_time.pk)]["value"], filled[str(story.on_time.pk)]["counts"]) \
        == (100, {"n": 1, "of": 1})
    # The reading's history stays one click away for its owner.
    reading = KpiReading.all_objects.get(kpi=story.on_time, period_start=date(2027, 1, 4))
    assert call(matt, "get", f"/api/scorecard/readings/{reading.pk}/history/"
                ).status_code == 200


def test_nobody_is_reminded_for_them(switched, story, seeded_tenant, reservations, matt):
    with at(day(1, 4, 9)):
        hand = KpiFactory(tenant=seeded_tenant, page=reservations, reading_owner=matt.user,
                          cadence="weekly")
    with at(day(1, 18, 9)):
        scorecard_readings.remind(seeded_tenant, date(2027, 1, 18))
    reminded = set(KpiReminder.all_objects.values_list("kpi_id", flat=True))
    assert reminded == {hand.pk}                         # the week of Jan 11: nothing due


def test_the_kpi_form_keeps_what_requests_decide(switched, skyrun, ff, seeded_tenant):
    url = f"/api/scorecard/kpis/{switched.on_time.pk}/"
    for change, words, field in (({"cadence": "monthly"}, "Entered", "cadence"),
                                 ({"kind": "number"}, "Kind", "kind"),
                                 ({"rollup": "last"}, "Over a window", "rollup"),
                                 ({"helper": True}, "Helper", "helper")):
        r = call(ff, "patch", url, change)
        assert r.status_code == 400, (change, r.content)
        assert r.json()["detail"] == f"Set by Requests: {words} stays as Requests set it."
        assert r.json()["field"] == field
    owners = ScorecardPageFactory(tenant=seeded_tenant, scorecard=switched.on_time.scorecard,
                                  name="Owners")
    r = call(ff, "patch", url, {"name": "Rate requests on time", "target_value": "95",
                                "page": str(owners.pk)})
    assert r.status_code == 200, r.content
    switched.on_time.refresh_from_db()
    assert (switched.on_time.name, switched.on_time.target_value,
            switched.on_time.page_id) == ("Rate requests on time", 95, owners.pk)
    setup = call(ff, "get", f"/api/scorecard/setup/?company={skyrun.pk}")
    assert setup.status_code == 200, setup.content
    kpi = next(k for k in setup.json()["kpis"] if k["id"] == str(switched.on_time.pk))
    assert kpi["requests"]["measure"] == "on_time"


def test_no_other_feed_replaces_theirs_and_theirs_is_never_stopped(switched, skyrun, ff):
    """Setting any feed on a KPI stops its other feeds, so "feed only" holds
    only if every feed's set and stop refuses a Requests KPI first, before
    anything is read or saved. Nothing about the KPI changes. ("From this
    app" is the practice's own scorecard only: it never finds a client
    company's KPI at all.)"""
    from apps.scorecard.models import (KpiApiFeed, KpiBestyFeed, KpiFeed, KpiHubSpotFeed,
                                       KpiMcpFeed, KpiReviewsFeed, KpiTrackFeed,
                                       KpiWebhookFeed)

    kept = "Filled from Requests: its feed stays as Requests set it."
    others = (KpiFeed, KpiTrackFeed, KpiHubSpotFeed, KpiBestyFeed, KpiReviewsFeed,
              KpiWebhookFeed, KpiMcpFeed, KpiApiFeed)
    for kpi in (switched.on_time, switched.past_due):
        body = {"company": str(skyrun.pk), "kpi": str(kpi.pk), "measure": "proposals_sent"}
        for method, url in (("put", "feeds/"), ("put", "track/feed/"),
                            ("put", "hubspot/feed/"), ("put", "besty/feed/"),
                            ("put", "reviews/feed/"),
                            ("put", "rails/webhook/"), ("put", "rails/mcp-feed/"),
                            ("post", "rails/mcp-feed/preview/"),
                            ("post", "rails/mcp-feed/propose/"), ("put", "rails/api-feed/"),
                            ("post", "rails/api-feed/preview/")):
            r = call(ff, method, f"/api/scorecard/{url}", body)
            assert r.status_code == 409, (method, url, r.status_code, r.content)
            assert r.json()["detail"] == kept
        for url in ("feeds/", "track/feed/", "hubspot/feed/", "besty/feed/", "reviews/feed/",
                    "rails/webhook/", "rails/mcp-feed/", "rails/api-feed/"):
            r = call(ff, "delete", f"/api/scorecard/{url}?company={skyrun.pk}&kpi={kpi.pk}")
            assert r.status_code == 409, ("delete", url, r.status_code, r.content)
            assert r.json()["detail"] == kept
        assert call(ff, "put", "/api/scorecard/app-feed/", body).status_code == 404
        assert call(ff, "delete", f"/api/scorecard/app-feed/?company={skyrun.pk}"
                                  f"&kpi={kpi.pk}").status_code == 404
        kpi.refresh_from_db()
        feed = KpiAppFeed.all_objects.get(kpi=kpi)
        assert (kpi.feed, feed.active) == (Kpi.Feed.APP, True)
        assert feed.measure in ("requests_on_time", "requests_past_due")
        assert not any(m.all_objects.filter(kpi=kpi).exists() for m in others)
    # A KPI typed by hand on the same scorecard is untouched by the rule.
    hand = KpiFactory(tenant=switched.on_time.tenant, scorecard=switched.on_time.scorecard,
                      page=switched.on_time.page)
    r = call(ff, "delete", f"/api/scorecard/track/feed/?company={skyrun.pk}&kpi={hand.pk}")
    assert r.status_code == 200, r.content

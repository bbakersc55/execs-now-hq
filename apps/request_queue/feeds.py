"""Requests on the scorecard (docs/p18_requests.md, "Scorecard"): two KPIs
fed "From this app", feed only, kept current as requests change.

- **Confirmed on time.** The requests of the type, not withdrawn, whose due
  day falls in the week: on time (confirmed before its deadline), late
  (confirmed after it, or still open once it has passed) or not decided yet.
  The reading is on time ÷ (on time + late), with its counts; a week with
  nothing decided has no reading at all.
- **Past due.** At the midnight that closes the week (now, for the open
  week): the requests not withdrawn whose deadline had passed and that
  weren't confirmed by then. 0 is a real reading.

A change to a request rereads, at once, the weeks it touches (`reread`, from
`hooks.py`). Time alone changes the numbers only at the company's midnight,
when a deadline passes, so the scorecard's hourly pass rereads once the
company's day has changed (`run_due`). Each reading keeps its history of
values, as readings do.
"""

from __future__ import annotations

import logging
from datetime import date
from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from . import clock

log = logging.getLogger(__name__)

ON_TIME = "requests_on_time"
PAST_DUE = "requests_past_due"
MEASURES = (ON_TIME, PAST_DUE)
#: How far back a list behind a number may reach, in periods.
MOST_WEEKS = 160


# ------------------------------------------------------------ the arithmetic

def _requests(type_id) -> list:
    from .models import LoggedRequest

    return list(LoggedRequest.all_objects.filter(type_id=type_id, withdrawn_at__isnull=True)
                .only("id", "due_on", "due_at", "confirmed_at"))


def on_time_counts(reqs, first: date, last: date, now) -> tuple[int, int]:
    """(on time, decided) for the requests due first..last."""
    n = of = 0
    for r in reqs:
        if not first <= r.due_on <= last:
            continue
        if r.confirmed_at is not None:
            of += 1
            n += int(r.confirmed_at < r.due_at)
        elif now >= r.due_at:
            of += 1
    return n, of


def past_due_count(reqs, at) -> int:
    """Past their deadline at `at` and not confirmed by then."""
    return sum(1 for r in reqs
               if r.due_at <= at and (r.confirmed_at is None or r.confirmed_at > at))


def percent(n: int, of: int):
    return (Decimal(n * 100) / of).quantize(Decimal("0.1")) if of else None


def _cal(company):
    from .services import clock_of

    return clock_of(company)


def _at(cal, start, cadence, today, now):
    """The instant a period's past-due count is taken: the midnight that
    closes it, or now while it is open."""
    from apps.scorecard import periods as P

    return now if not P.closed(start, cadence, today) else clock.end_of(
        cal, P.end_of(start, cadence))


def value_of(feed, start, *, reqs, cal, today, now):
    """(value, counts) for one period; value None means no reading."""
    from apps.scorecard import periods as P

    kpi = feed.kpi
    if feed.measure == ON_TIME:
        n, of = on_time_counts(reqs, start, P.end_of(start, kpi.cadence), now)
        return percent(n, of), ({"n": n, "of": of} if of else None)
    return Decimal(past_due_count(reqs, _at(cal, start, kpi.cadence, today, now))), None


# ------------------------------------------------------------ writing readings

def _write(kpi, start, value, counts, *, provisional, now) -> str:
    """One period's reading, as the requests say it is now: made, changed (its
    history kept), the same, or, for a week with nothing decided, gone."""
    from apps.scorecard.models import KpiReading, KpiReadingChange

    reading = (KpiReading.all_objects.select_for_update()
               .filter(kpi=kpi, period_start=start, membership__isnull=True).first())
    if value is None:
        if reading is None:
            return "none"
        reading.delete()
        return "deleted"
    if reading is None:
        reading = KpiReading.all_objects.create(
            tenant_id=kpi.tenant_id, kpi=kpi, period_start=start, value=value, counts=counts,
            source=KpiReading.Source.APP, entered_at=now, provisional=provisional)
        KpiReadingChange.all_objects.create(tenant_id=kpi.tenant_id, reading=reading,
                                            value=value)
        return "new"
    if (reading.value == value and reading.counts == counts
            and reading.provisional == provisional and reading.source == KpiReading.Source.APP):
        return "same"
    if reading.value != value:
        KpiReadingChange.all_objects.create(tenant_id=kpi.tenant_id, reading=reading,
                                            value=value, previous_value=reading.value)
    reading.value, reading.counts, reading.entered_at = value, counts, now
    reading.provisional, reading.source = provisional, KpiReading.Source.APP
    reading.save(update_fields=["value", "counts", "entered_at", "provisional", "source",
                                "updated_at"])
    return "update"


def _write_periods(feed, starts, *, now, swept=False) -> dict:
    from apps.scorecard import periods as P
    from apps.scorecard.board import today_for
    from apps.scorecard.models import KpiAppFeed

    kpi = feed.kpi
    company = kpi.scorecard.company
    cal = _cal(company)
    today = today_for(company.tenant)
    reqs = _requests(feed.param)
    counts = {"new": 0, "update": 0, "same": 0, "deleted": 0, "none": 0}
    with transaction.atomic():
        for start in starts:
            if start > today:
                continue
            value, made = value_of(feed, start, reqs=reqs, cal=cal, today=today, now=now)
            what = _write(kpi, start, value, made, now=now,
                          provisional=not P.closed(start, kpi.cadence, today))
            counts[what] += 1
        fields = {"last_success_at": now, "last_error": "", "error_since": None,
                  "last_counts": counts, "updated_at": now}
        if swept:
            fields["last_run_at"] = now
        KpiAppFeed.all_objects.filter(pk=feed.pk).update(**fields)
    return counts


def feeds_of(company, type_id=None) -> list:
    """The company's active Requests feeds (of one type, if given)."""
    from apps.scorecard.models import KpiAppFeed

    qs = KpiAppFeed.all_objects.filter(
        kpi__scorecard__company=company, active=True, measure__in=MEASURES,
        kpi__archived_at__isnull=True).select_related(
        "kpi", "kpi__scorecard", "kpi__scorecard__company",
        "kpi__scorecard__company__tenant")
    if type_id is not None:
        qs = qs.filter(param=str(type_id))
    return list(qs)


def reread(company, type_id, *, days=(), now=None) -> int:
    """At once after a change to a request: for confirmed on time, the weeks of
    the due days given (before and after a correction); for past due, from
    the earliest of them to the open week, every week the request may have
    been past due in."""
    from apps.scorecard import periods as P
    from apps.scorecard.board import today_for

    now = now or timezone.now()
    days = [d for d in days if d is not None]
    if not days:
        return 0
    written = 0
    for feed in feeds_of(company, type_id):
        kpi = feed.kpi
        week_start = kpi.scorecard.week_start
        if feed.measure == ON_TIME:
            starts = sorted({P.start_of(d, kpi.cadence, week_start) for d in days})
        else:
            starts = P.starts_between(min(days), today_for(company.tenant), kpi.cadence,
                                      week_start)
        made = _write_periods(feed, starts, now=now)
        written += made["new"] + made["update"] + made["deleted"]
    return written


def _floor(feed, cal) -> date:
    """The first period a new KPI is read from: the week it was made, or an
    earlier request's due week."""
    from .models import LoggedRequest

    made = clock.date_of(cal, feed.kpi.created_at)
    first = (LoggedRequest.all_objects.filter(type_id=feed.param, withdrawn_at__isnull=True)
             .order_by("due_on").values_list("due_on", flat=True).first())
    return min(made, first) if first else made


def sweep(feed, *, now=None) -> dict:
    """Every period from the last sweep's day to today, or, the first time,
    from the floor. What time alone changes: a deadline passing at midnight,
    and the open week becoming a closed one."""
    from apps.scorecard import periods as P
    from apps.scorecard.board import today_for

    now = now or timezone.now()
    kpi = feed.kpi
    company = kpi.scorecard.company
    cal = _cal(company)
    since = clock.date_of(cal, feed.last_run_at) if feed.last_run_at else _floor(feed, cal)
    starts = P.starts_between(since, today_for(company.tenant), kpi.cadence,
                              kpi.scorecard.week_start)
    return _write_periods(feed, starts, now=now, swept=True)


def run_due(tenant_id, *, now=None) -> dict:
    """On the scorecard's hourly pass: each Requests feed whose company's day
    has changed since its last sweep. A failure is noted on the feed and
    never stops the others."""
    from apps.scorecard.models import KpiAppFeed

    now = now or timezone.now()
    ran = failed = 0
    for feed in KpiAppFeed.all_objects.filter(
            tenant_id=tenant_id, active=True, measure__in=MEASURES,
            kpi__archived_at__isnull=True, kpi__scorecard__company__requests_enabled=True,
            kpi__scorecard__company__deleted_at__isnull=True).select_related(
            "kpi", "kpi__scorecard", "kpi__scorecard__company",
            "kpi__scorecard__company__tenant"):
        try:
            cal = _cal(feed.kpi.scorecard.company)
            if feed.last_run_at is not None and \
                    clock.date_of(cal, feed.last_run_at) >= clock.today(cal, now):
                continue
            sweep(feed, now=now)
            ran += 1
        except Exception:                               # noqa: BLE001
            log.exception("requests: the scorecard feed %s wasn't read", feed.pk)
            message = "Couldn't work out the requests just now. It is tried again each hour."
            KpiAppFeed.all_objects.filter(pk=feed.pk).update(
                last_run_at=now, last_error=message,
                error_since=feed.error_since or now, updated_at=now)
            failed += 1
    return {"ran": ran, "failed": failed}


# ------------------------------------------------------------ making the KPIs

def _kpi_fields(measure, type_, page, owner) -> dict:
    from . import presets

    names = presets.TYPES.get(type_.key, {}).get("kpi_names", {})
    if measure == ON_TIME:
        return {"name": names.get("on_time") or f"{type_.name}: confirmed on time",
                "kind": "percent", "direction": "higher", "rollup": "average",
                "target_value": "100", "behind_band_pct": "10",
                "note": "Of the requests due in the week and decided, the share confirmed "
                        "before the end of their due day. Filled from Requests.",
                "page": str(page.pk), "cadence": "weekly", "tile": "number_trend",
                "audience": "page", "reading_owner": str(owner.pk)}
    return {"name": names.get("past_due") or f"{type_.name}: past due",
            "kind": "count", "direction": "lower", "rollup": "last",
            "target_value": "0", "behind_band_pct": "10",
            "note": "Requests past their deadline and not confirmed at the end of the week "
                    "(now, for the open week). Filled from Requests.",
            "page": str(page.pk), "cadence": "weekly", "tile": "number_trend",
            "audience": "page", "reading_owner": str(owner.pk)}


def ensure_kpis(company, type_, page, owner) -> list[str]:
    """The two KPIs, made the first time with the assignee as their owner and
    read from the start. Found by their feed, never by name or page: a
    renamed, moved, archived or stopped one is left as it is."""
    from apps.scorecard import setup
    from apps.scorecard.models import Kpi, KpiAppFeed

    lines = []
    for measure in MEASURES:
        found = (KpiAppFeed.all_objects.filter(kpi__scorecard__company=company,
                                               measure=measure, param=str(type_.pk))
                 .select_related("kpi").first())
        if found is not None:
            state = "archived" if found.kpi.archived_at else (
                "its feed stopped" if not found.active else "kept as it is")
            lines.append(f'The KPI "{found.kpi.name}" was there already ({state}).')
            continue
        kpi = setup.create_kpi(page.scorecard, _kpi_fields(measure, type_, page, owner), None)
        feed = KpiAppFeed.all_objects.create(
            tenant_id=company.tenant_id, kpi=kpi, measure=measure, param=str(type_.pk),
            param_label=type_.name, read_open=True)
        Kpi.all_objects.filter(pk=kpi.pk).update(feed=Kpi.Feed.APP)
        kpi.feed = Kpi.Feed.APP
        feed.kpi = kpi
        sweep(feed)
        lines.append(f'Made the KPI "{kpi.name}" on the page "{page.name}", owned by '
                     f"{owner.full_name or owner.email}.")
    return lines


# ------------------------------------------------------------ the list behind a number

def _name(user) -> str:
    return ((getattr(user, "full_name", "") or "").strip() or user.email) if user else ""


def _row(req, cal, now, *, at=None, last_day=None) -> dict:
    values = req.values or {}
    if at is None:
        words = clock.standing(cal, req.due_on, due_at=req.due_at, now=now,
                               confirmed_at=req.confirmed_at).words
    else:
        days = clock.business_days_between(cal, req.due_on, last_day)
        words = f"{clock.plural(days, 'business day')} late" if days else "late"
    return {
        "id": str(req.pk), "label": req.label, "homeowner": values.get("homeowner", ""),
        "unit": values.get("unit", ""), "arrived_on": req.arrived_on.isoformat(),
        "logged_at": req.logged_at.isoformat(),
        "logged_later": clock.logged_later(cal, req.arrived_on,
                                           clock.date_of(cal, req.logged_at)),
        "due_on": req.due_on.isoformat(),
        "confirmed_at": req.confirmed_at.isoformat() if req.confirmed_at else None,
        "standing": words, "assignee": _name(req.assignee), "corrected": req.corrected,
    }


def list_for(feed, starts, *, now=None) -> dict:
    """What a number is made of, for the periods shown: on time, each request
    counted and then those left out; past due, the window's latest period."""
    from apps.scorecard import periods as P
    from apps.scorecard.board import today_for

    from .models import LoggedRequest

    now = now or timezone.now()
    kpi = feed.kpi
    company = kpi.scorecard.company
    cal = _cal(company)
    today = today_for(company.tenant)
    week_start = kpi.scorecard.week_start
    starts = sorted({s for s in starts if s <= today})
    base = LoggedRequest.all_objects.filter(type_id=feed.param).select_related("assignee")
    if feed.measure == ON_TIME:
        chosen = set(starts)
        rows = [r for r in base.order_by("due_on", "number")
                if P.start_of(r.due_on, kpi.cadence, week_start) in chosen]
        counted, left_out = [], []
        n = 0
        for r in rows:
            if r.withdrawn_at is not None:
                left_out.append({**_row(r, cal, now), "reason": r.withdrawn_reason})
                continue
            if r.confirmed_at is None and now < r.due_at:
                continue                                 # not decided yet
            counted.append(_row(r, cal, now))
            n += int(r.confirmed_at is not None and r.confirmed_at < r.due_at)
        return {"measure": "on_time", "n": n, "of": len(counted), "counted": counted,
                "left_out": left_out, "time_zone": cal.tz.key}
    if not starts:
        return {"measure": "past_due", "period": None, "label": "", "rows": [], "count": 0,
                "time_zone": cal.tz.key}
    start = starts[-1]
    at = _at(cal, start, kpi.cadence, today, now)
    last_day = min(P.end_of(start, kpi.cadence), today)
    rows = [_row(r, cal, now, at=at, last_day=last_day)
            for r in base.filter(withdrawn_at__isnull=True).order_by("due_on", "number")
            if r.due_at <= at and (r.confirmed_at is None or r.confirmed_at > at)]
    return {"measure": "past_due", "period": start.isoformat(),
            "label": P.long_label(start, kpi.cadence), "rows": rows, "count": len(rows),
            "open": not P.closed(start, kpi.cadence, today), "time_zone": cal.tz.key}

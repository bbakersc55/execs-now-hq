"""What a reader is sent for a scorecard page: the tiles, the grid and the
meeting view are three drawings of this one payload (spec, "The scorecard
page and the tiles").

Everything here has already been through `access.Reader`: a KPI the reader
may not see is never looked at, and a per-person KPI carries only the rows
the reader may see. A total is made from those rows alone, and none is made
for someone sent only their own.
"""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal

from . import periods as P
from .models import Kpi, KpiMonthTarget, KpiPerson, KpiReading, Scorecard, ScorecardPage
from .practice import REQUESTS_ON_TIME, requests_measure


def num(value):
    """A decimal as the JSON number the screens format."""
    if value is None:
        return None
    return float(round(Decimal(value), 4))


def name_of(user) -> str:
    if user is None:
        return ""
    return user.full_name or user.email


class Targets:
    """A KPI's target in a period: its month's, when it has one, else fixed;
    or, for a live target (`refs.py`), the latest value of what it is taken
    from on or before the period's last day. `live` is that series; left
    out, it is read here, unfiltered (the practice's own arithmetic)."""

    def __init__(self, kpi, months, live=None):
        from . import refs

        self.kpi = kpi
        self.months = months
        self.live = live if live is not None else refs.live_series(kpi)

    def of(self, start):
        if self.live is not None:
            from . import refs

            return refs.latest_on(self.live, P.end_of(start, self.kpi.cadence))
        return self.months.get(start.month, self.kpi.target_value)

    def current(self, today):
        return self.of(P.start_of(today, self.kpi.cadence, self.kpi.scorecard.week_start))

    @property
    def seasonal(self) -> bool:
        return bool(self.months) and self.live is None


def targets_for(kpi, months, reader=None) -> Targets:
    """The KPI's targets as this reader may see them: a live target taken
    from a KPI the reader can't see is no target for them."""
    from . import refs

    return Targets(kpi, months, live=refs.live_series(kpi, reader))


def _kpi_status(kpi, value, target):
    return P.status(value, target, kpi.direction, kpi.behind_band_pct,
                    low=kpi.range_low, high=kpi.range_high)


def _combined_target(targets, starts, rule):
    values = [targets.of(s) for s in starts]
    if any(v is None for v in values):
        return None
    if not values:
        return None
    return P.combine(values, rule)


class Series:
    """One line of readings: the KPI's own, one person's, or a total."""

    def __init__(self, kpi, targets, by_start, *, scale=1, so_far=frozenset()):
        self.kpi = kpi
        self.targets = targets
        self.by_start = by_start                   # start -> (value, reading or None)
        self.scale = scale                         # a summed total's target is per person × n
        self.so_far = so_far                       # starts whose value is a feed's "so far"
        # P18: "requests_on_time" or "requests_past_due" when Requests feed it.
        self.requests = requests_measure(kpi)

    def value(self, start):
        got = self.by_start.get(start)
        return got[0] if got else None

    def counts(self, start):
        """A Requests share's counts for one period: {"n": 3, "of": 4}."""
        got = self.by_start.get(start)
        reading = got[1] if got else None
        return getattr(reading, "counts", None) if reading is not None else None

    def counts_over(self, starts):
        """The counts of every period given that has a reading, added up;
        None unless each of those readings has its counts."""
        made = [self.counts(s) for s in starts if self.value(s) is not None]
        if not made or not all(made):
            return None
        return {"n": sum(c["n"] for c in made), "of": sum(c["of"] for c in made)}

    def target(self, start):
        t = self.targets.of(start)
        return None if t is None else t * self.scale

    def status(self, start):
        if self.kpi.direction == "range":
            return _kpi_status(self.kpi, self.value(start), None)
        return _kpi_status(self.kpi, self.value(start), self.target(start))

    def rolled(self, starts):
        have = [s for s in starts if self.value(s) is not None]
        counted = self.counts_over(have) if self.requests == REQUESTS_ON_TIME else None
        if counted and counted["of"]:
            # P18: a month, quarter or year combines its weeks as every on time
            # over every decided, never as an average of the weeks' shares.
            value = (Decimal(counted["n"] * 100) / counted["of"]).quantize(Decimal("0.1"))
        else:
            value = P.combine([self.value(s) for s in have], self.kpi.rollup)
        if self.kpi.direction == "range":
            target = None
        else:
            target = P.combine([self.target(s) for s in have], self.kpi.rollup) \
                if have and all(self.target(s) is not None for s in have) else None
        return value, target, have

    def last_before(self, day):
        known = sorted(s for s in self.by_start if s <= day and self.value(s) is not None)
        return known[-1] if known else None


def _point(series, start, cadence, today, *, people_names=None):
    value = series.value(start)
    got = series.by_start.get(start)
    reading = got[1] if got else None
    return {
        "period_start": start.isoformat(),
        "label": P.short_label(start, cadence),
        "value": num(value),
        "target": num(series.target(start)) if series.kpi.direction != "range" else None,
        "status": series.status(start),
        "missing": value is None and P.closed(start, cadence, today)
        and series.requests != REQUESTS_ON_TIME,
        # P18: a week with nothing decided has no reading, and says so.
        "nothing_due": value is None and series.requests == REQUESTS_ON_TIME,
        "counts": getattr(reading, "counts", None) if reading else None,
        "edited": bool(reading and reading.times_changed),
        "so_far": start in series.so_far and not P.closed(start, cadence, today),
        "reading": str(reading.pk) if reading else None,
        "entered_by": name_of(reading.entered_by) if reading else "",
        "entered_at": reading.entered_at.isoformat() if reading else None,
        "source": reading.source if reading else "",
    }


def _summary(series, kpi, win, today, week_start):
    """The window's value, target and status, and what a missing reading or
    an open period means for it."""
    cadence = kpi.cadence
    starts = P.periods_in(win, cadence, today, week_start)
    value, target, have = series.rolled(starts)
    closed_in = [s for s in starts if P.closed(s, cadence, today)]
    out = {"value": num(value), "target": num(target), "stale": False, "missing": None,
           "periods": len(starts), "periods_in": len(have),
           "so_far": any(s in series.so_far and not P.closed(s, cadence, today)
                         for s in have)}
    if kpi.direction == "range":
        out["status"] = _kpi_status(kpi, value, None)
    else:
        out["status"] = _kpi_status(kpi, value, target)
    # P18: on time's week with nothing decided is "Nothing due", never missing.
    nothing_due = series.requests == REQUESTS_ON_TIME
    if nothing_due:
        out["counts"] = series.counts_over(have)
    if closed_in and series.value(closed_in[-1]) is None and not nothing_due:
        out["missing"] = f"No reading for {P.long_label(closed_in[-1], cadence)}"
    # The full-window goal, for the Progress tile.
    every = P.starts_between(win.first, win.last, cadence, week_start)
    if kpi.rollup == P.SUM and kpi.direction != "range":
        full = [series.target(s) for s in every]
        out["full_target"] = num(sum(full, Decimal(0))) if every and None not in full else None
    else:
        out["full_target"] = out["target"]
    out["days_left"] = max(0, (win.last - today).days + 1) if today <= win.last else 0
    total_days = (win.last - win.first).days + 1
    out["elapsed"] = round(min(1.0, max(0.0, ((today - win.first).days + 1) / total_days)), 4)
    if value is None and nothing_due:
        # P18: nothing decided in the window: no reading and nothing carried.
        out["nothing_due"] = True
    elif value is None:
        # Nothing in the window: the last known value and the status it had,
        # never a false zero. While the window is only a period still open,
        # the one just closed is shown as it is ("this week's isn't in yet");
        # a period that closed without a value greys it.
        last = series.last_before(win.last)
        if last is not None:
            open_only = bool(starts) and not closed_in
            just_closed = open_only and last == P.previous_start(starts[0], cadence, week_start)
            out.update(value=num(series.value(last)), status=series.status(last),
                       target=num(series.target(last)) if kpi.direction != "range" else None,
                       stale=not just_closed, carried=just_closed,
                       stale_from=P.long_label(last, cadence), open_period=open_only)
            if just_closed:
                out["missing"] = f"This {P.noun(cadence)}'s reading isn't in yet"
                out.update(full_target=out["target"], days_left=0, elapsed=1.0)
            elif not out["missing"]:
                gap = P.previous_start(starts[0], cadence, week_start) if starts else None
                out["missing"] = (f"No reading for {P.long_label(gap, cadence)}"
                                  if open_only and gap else f"No reading for {win.label.lower()}")
    return out


def _delta(series, kpi, end_day):
    """The latest reading against the one before it, for the trend arrow."""
    known = sorted(s for s in series.by_start if s <= end_day and series.value(s) is not None)
    if len(known) < 2:
        return None
    now, before = series.value(known[-1]), series.value(known[-2])
    change = now - before
    if change == 0:
        better = None
    elif kpi.direction == "lower":
        better = change < 0
    elif kpi.direction == "range":
        better = None
    else:
        better = change > 0
    return {"change": num(change), "better": better}


def _drawn_to(series, kpi, win, today, week_start):
    """The last period a trend or the grid draws: the window's last, unless
    that is still open with nothing in it, when the one before (a Monday
    meeting looks at the week that has just closed)."""
    end = min(win.last, today)
    start = P.start_of(end, kpi.cadence, week_start)
    if series.value(start) is None and not P.closed(start, kpi.cadence, today):
        return P.previous_start(start, kpi.cadence, week_start)
    return end


def _spark(series, kpi, win, today, week_start):
    starts = P.periods_in(win, kpi.cadence, today, week_start)
    if len(starts) < 2:
        starts = P.last_n(_drawn_to(series, kpi, win, today, week_start), kpi.cadence,
                          P.HISTORY, week_start)
    starts = starts[-P.MOST_DRAWN:]
    return [_point(series, s, kpi.cadence, today) for s in starts]


def _history(series, kpi, win, today, week_start):
    """The grid's columns. A window of more than one of the KPI's periods (a
    quarter, the year so far, custom dates) is drawn as its own periods, weeks
    for a weekly KPI and months for a monthly one, so the grid follows the
    window as the tiles do (Bryan, 2026-10-22); a window of one period, the
    last thirteen up to it."""
    starts = P.periods_in(win, kpi.cadence, today, week_start)
    if len(starts) < 2:
        starts = P.last_n(_drawn_to(series, kpi, win, today, week_start), kpi.cadence,
                          P.HISTORY, week_start)
    return [_point(series, s, kpi.cadence, today) for s in starts[-P.MOST_DRAWN:]]


def unit_of(kpi) -> str:
    if kpi.kind == Kpi.Kind.DURATION:
        return kpi.duration_unit or "hours"
    if kpi.kind == Kpi.Kind.RATING:
        return f"of {kpi.rating_scale or 5}"
    return ""


def definition(kpi, *, reader=None) -> dict:
    """What every drawing of a KPI needs to know about it."""
    return {
        "id": str(kpi.pk), "name": kpi.name, "kind": kpi.kind,
        "direction": kpi.direction, "cadence": kpi.cadence, "rollup": kpi.rollup,
        "tile": kpi.tile, "unit": unit_of(kpi), "duration_unit": kpi.duration_unit,
        "rating_scale": kpi.rating_scale, "note": kpi.note,
        "component": kpi.strategy_component, "per_person": kpi.per_person,
        "leaderboard": kpi.leaderboard, "page": str(kpi.page_id), "helper": kpi.helper,
        "priority": kpi.priority,
        "range_low": num(kpi.range_low), "range_high": num(kpi.range_high),
        "fixed_target": num(kpi.target_value), "band": num(kpi.behind_band_pct),
        "owner": "" if kpi.is_computed else name_of(kpi.reading_owner),
        "owner_id": str(kpi.reading_owner_id) if kpi.reading_owner_id else None,
        "computed": formula_text(kpi),
        "may_enter": reader.may_enter(kpi) if reader else False,
        "feed": feed_of(kpi, reader),
        "requests": requests_of(kpi, reader),
    }


def requests_of(kpi, reader):
    """P18: what a Requests KPI counts, and whether this reader is offered
    the list behind its number (only who sees the company's requests)."""
    measure = requests_measure(kpi)
    if not measure:
        return None
    feed = kpi.app_feed
    company = kpi.scorecard.company
    lists = history = False
    if reader is not None and getattr(reader, "membership", None) is not None:
        from apps.request_queue.access import Access

        lists = Access(reader.membership, company).sees
        history = reader.would_enter(kpi)
    return {"measure": "on_time" if measure == REQUESTS_ON_TIME else "past_due",
            "type": feed.param, "type_name": feed.param_label,
            "company": str(company.pk), "list": bool(lists), "history": bool(history)}


def feed_of(kpi, reader):
    """Where a fed KPI's readings come from, for the tile's back. Why its
    last read failed only for the practice and the KPI's reading owner."""
    from django.core.exceptions import ObjectDoesNotExist

    from .feeds import (app_source_text, besty_source_text, hubspot_source_text,
                        reviews_source_text, source_text, track_source_text)

    told = reader is not None and (reader.sets_up or kpi.reading_owner_id == reader.user_id)
    # P13: the connector rails.
    for attr, kind, words in (("webhook_feed", "webhook", "From a webhook"),
                              ("mcp_feed", "mcp", "From an MCP server"),
                              ("api_feed", "api", "From an API")):
        try:
            rail = getattr(kpi, attr)
        except ObjectDoesNotExist:
            rail = None
        if rail is not None and rail.active:
            where = f" ({rail.connection.name})" if kind != "webhook" else ""
            return {"kind": kind, "text": f"{words}{where}, "
                    + ("as each post arrives" if kind == "webhook" else "read once a day"),
                    "error": rail.last_error if told else ""}
    try:
        reviews_feed = kpi.reviews_feed
    except ObjectDoesNotExist:
        reviews_feed = None
    if reviews_feed is not None and reviews_feed.active:
        return {"kind": "reviews", "text": reviews_source_text(reviews_feed),
                "error": reviews_feed.last_error if told else ""}
    try:
        besty_feed = kpi.besty_feed
    except ObjectDoesNotExist:
        besty_feed = None
    if besty_feed is not None and besty_feed.active:
        return {"kind": "besty", "text": besty_source_text(besty_feed),
                "error": besty_feed.last_error if told else ""}
    try:
        hubspot_feed = kpi.hubspot_feed
    except ObjectDoesNotExist:
        hubspot_feed = None
    if hubspot_feed is not None and hubspot_feed.active:
        return {"kind": "hubspot", "text": hubspot_source_text(hubspot_feed),
                "error": hubspot_feed.last_error if told else ""}
    try:
        app_feed = kpi.app_feed
    except ObjectDoesNotExist:
        app_feed = None
    if app_feed is not None and app_feed.active:
        return {"kind": "app", "text": app_source_text(app_feed),
                "error": app_feed.last_error if told else ""}
    try:
        track_feed = kpi.track_feed
    except ObjectDoesNotExist:
        track_feed = None
    if track_feed is not None and track_feed.active:
        return {"kind": "track", "text": track_source_text(track_feed),
                "error": track_feed.last_error if told else ""}
    try:
        feed = kpi.sheet_feed
    except ObjectDoesNotExist:
        return None
    if feed is None or not feed.active:
        return None
    told = reader is not None and (reader.sets_up or kpi.reading_owner_id == reader.user_id)
    return {"kind": "sheet", "text": source_text(feed), "mode": feed.mode,
            "error": feed.last_error if told else ""}


def so_far_of(readings) -> frozenset:
    """The periods whose reading is a feed's provisional "so far"."""
    return frozenset(r.period_start for r in readings if r.provisional)


def _person_series(kpi, targets, readings):
    per = defaultdict(dict)
    for r in readings:
        if r.membership_id is not None:
            per[r.membership_id][r.period_start] = (r.value, r)
    return per


def _person_so_far(per, member) -> frozenset:
    return so_far_of(r for _, r in per.get(member, {}).values())


def _total(kpi, targets, per, rows):
    """A total of the rows given, per period: summed or averaged. "So far"
    when any row's is."""
    by_start = {}
    starts = {s for m in rows for s in per.get(m, {})}
    for s in starts:
        values = [per[m][s][0] for m in rows if s in per.get(m, {})]
        by_start[s] = (P.combine(values, kpi.person_total), None)
    scale = len(rows) if kpi.person_total == "sum" else 1
    so_far = frozenset().union(*(_person_so_far(per, m) for m in rows))
    return Series(kpi, targets, by_start, scale=scale, so_far=so_far)


def operands(kpi, readings, months, reader=None) -> tuple:
    """A computed KPI's two operands, each {start: value}, and the periods
    where either is a "so far": each source's readings, its target, or a
    number its feed reads beside them (`refs.py`). A target is a value in
    every period, so it is taken where the other operand has one."""
    from . import refs

    sides, so_far = [], set()
    for source, ref in ((kpi.source_a, kpi.operand_a), (kpi.source_b, kpi.operand_b)):
        kind = refs.kind_of(ref) or "value"
        if kind == "value":
            own = [r for r in readings.get(source.pk, []) if r.membership_id is None]
            so_far |= so_far_of(own)
            sides.append({r.period_start: r.value for r in own})
        elif kind == "target":
            sides.append(targets_for(source, months.get(source.pk, {}), reader))
        else:
            key = refs.operand_key(source, ref)
            sides.append(refs.values_of([source.pk], [key]).get((source.pk, key), {}))
    starts = set().union(*(s for s in sides if isinstance(s, dict)))
    a, b = ({st: side.of(st) for st in starts} if isinstance(side, Targets) else side
            for side in sides)
    return ({k: v for k, v in a.items() if v is not None},
            {k: v for k, v in b.items() if v is not None}, frozenset(so_far))


def computed_values(kpi, a, b) -> dict:
    """A computed KPI's value in each period both its operands have one:
    start -> (value, None). A ratio over a zero has no value. A ratio of
    kind Percent is a percentage, as a typed percent is (93.4, not 0.934),
    so it is drawn, rolled up and judged against its target on that scale
    (Bryan, 2026-10-23)."""
    out = {}
    for start in a.keys() & b.keys():
        x, y = a[start], b[start]
        if kpi.formula == Kpi.Formula.SUM:
            value = x + y
        elif kpi.formula == Kpi.Formula.DIFFERENCE:
            value = x - y
        elif kpi.formula == Kpi.Formula.AVERAGE:
            value = (x + y) / 2
        else:
            value = (x / y) if y else None
            if value is not None and kpi.kind == Kpi.Kind.PERCENT:
                value *= 100
        if value is not None:
            out[start] = (value, None)
    return out


FORMULA_SIGN = {"sum": "+", "difference": "−", "ratio": "÷", "average": "and"}


def operand_text(source, ref) -> str:
    """"Contacts Completed", "Contacts Completed's target", "the sheet's
    Total Homeowners column"."""
    from . import refs

    kind = refs.kind_of(ref) or "value"
    if kind == "value":
        return source.name
    return refs.words(ref, source)


def formula_text(kpi) -> str:
    """"Revenue ÷ Bookings", "average of A and B", "Contacts ÷ Contacts's target"."""
    if not kpi.is_computed or kpi.source_a is None or kpi.source_b is None:
        return ""
    a, b = operand_text(kpi.source_a, kpi.operand_a), operand_text(kpi.source_b, kpi.operand_b)
    if kpi.formula == Kpi.Formula.AVERAGE:
        return f"average of {a} and {b}"
    return f"{a} {FORMULA_SIGN[kpi.formula]} {b}"


def tile(kpi, reader, targets, readings, people, win, today, week_start,
         sources=None) -> dict:
    """One KPI as the reader may see it. `sources` holds the readings of a
    computed KPI's two sources."""
    out = definition(kpi, reader=reader)
    out["target_live"] = _live_payload(kpi, targets, today)
    if not kpi.per_person:
        if kpi.is_computed:
            a, b, so_far = sources
            values = computed_values(kpi, a, b)
        else:
            own = [r for r in readings if r.membership_id is None]
            values = {r.period_start: (r.value, r) for r in own}
            so_far = so_far_of(own)
        series = Series(kpi, targets, values, so_far=so_far)
        out.update(shape=kpi.tile, summary=_summary(series, kpi, win, today, week_start),
                   delta=_delta(series, kpi, min(win.last, today)),
                   spark=_spark(series, kpi, win, today, week_start),
                   history=_history(series, kpi, win, today, week_start),
                   rows=[], total=True)
        if out.get("requests"):
            # The window the list behind the number covers.
            out["requests"].update(first=win.first.isoformat(),
                                   last=min(win.last, today).isoformat())
        return out

    tracked = [p.membership_id for p in people]
    rows = reader.rows_of(kpi, tracked)
    per = _person_series(kpi, targets, readings)
    names = {p.membership_id: name_of(p.membership.user) for p in people}
    you = reader.membership.pk
    only_own = reader.sees_only_own_row(kpi, tracked)
    row_out = []
    for m in sorted(rows, key=lambda m: names.get(m, "").lower()):
        s = Series(kpi, targets, per.get(m, {}), so_far=_person_so_far(per, m))
        summary = _summary(s, kpi, win, today, week_start)
        row_out.append({"membership": str(m), "name": names.get(m, ""), "you": m == you,
                        "value": summary["value"], "target": summary["target"],
                        "status": summary["status"], "stale": summary["stale"],
                        "summary": summary,
                        "delta": _delta(s, kpi, min(win.last, today)) if only_own else None,
                        "spark": _spark(s, kpi, win, today, week_start) if only_own else [],
                        "history": _history(s, kpi, win, today, week_start)})
    if only_own:
        mine = row_out[0] if row_out else None
        out.update(shape="my_row", rows=row_out, total=False,
                   summary=mine["summary"] if mine else None,
                   delta=mine["delta"] if mine else None,
                   spark=mine["spark"] if mine else [],
                   history=mine["history"] if mine else [])
        return out
    total = _total(kpi, targets, per, rows)
    if kpi.leaderboard or kpi.tile in (Kpi.Tile.LEADERBOARD, Kpi.Tile.MY_ROW):
        shape = Kpi.Tile.LEADERBOARD
        better_low = kpi.direction == "lower"
        ranked = sorted((r for r in row_out if r["value"] is not None),
                        key=lambda r: r["value"], reverse=not better_low)
        unranked = [r for r in row_out if r["value"] is None]
        row_out = ranked + unranked
        for i, r in enumerate(row_out):
            r["rank"] = i + 1 if r["value"] is not None else None
    else:
        shape = kpi.tile
    out.update(shape=shape, rows=row_out, total=True,
               total_label="team total" if rows == set(tracked) else "your team's total",
               summary=_summary(total, kpi, win, today, week_start),
               delta=_delta(total, kpi, min(win.last, today)),
               spark=_spark(total, kpi, win, today, week_start),
               history=_history(total, kpi, win, today, week_start))
    # The per-person target of the latest period, for "target 10 each".
    out["each_target"] = num(targets.of(P.start_of(min(win.last, today), kpi.cadence,
                                                   week_start)))
    return out


def _live_payload(kpi, targets, today):
    """A live target's words and its value now, for the tile and Details."""
    from . import refs

    if not refs.kind_of(kpi.target_live):
        return None
    return {"text": refs.words(kpi.target_live, kpi), "value": num(targets.current(today))}


def tiles_of(reader, kpis, win, today, week_start) -> list:
    """The tiles of these KPIs: helpers are never drawn, though they still
    feed the targets and formulas that name them."""
    shown = [k for k in kpis if not k.helper]
    sources = [s for k in shown if k.is_computed for s in (k.source_a, k.source_b)]
    readings, months, people = load(shown + sources,
                                    earliest_needed(win, shown, today, week_start))
    return shown, [tile(k, reader, targets_for(k, months[k.pk], reader), readings[k.pk],
                        people[k.pk], win, today, week_start,
                        sources=operands(k, readings, months, reader) if k.is_computed
                        else None) for k in shown]


def load(kpis, first_day):
    """Readings, month targets and tracked people of these KPIs, in three
    queries."""
    ids = [k.pk for k in kpis]
    readings = defaultdict(list)
    for r in (KpiReading.objects.filter(kpi_id__in=ids, period_start__gte=first_day)
              .select_related("entered_by").order_by("period_start")):
        readings[r.kpi_id].append(r)
    months = defaultdict(dict)
    for t in KpiMonthTarget.objects.filter(kpi_id__in=ids):
        months[t.kpi_id][t.month] = t.value
    people = defaultdict(list)
    for p in (KpiPerson.objects.filter(kpi_id__in=ids, membership__revoked_at__isnull=True)
              .select_related("membership__user")):
        people[p.kpi_id].append(p)
    return readings, months, people


def earliest_needed(win, kpis, today, week_start):
    """The first day any drawing of these KPIs reads from."""
    firsts = [win.first]
    for k in kpis:
        # One more than the trend draws: it ends a period early while the
        # current one is still empty (`_drawn_to`), and the arrow compares
        # with the reading before.
        firsts.append(P.last_n(min(win.last, today), k.cadence, P.HISTORY + 1, week_start)[0])
    return min(firsts)


def visible_pages(reader, scorecard):
    pages = list(ScorecardPage.objects.filter(scorecard=scorecard, archived_at__isnull=True)
                 .select_related("team"))
    kpis = list(Kpi.objects.filter(scorecard=scorecard, archived_at__isnull=True)
                .select_related("page", "page__team", "audience_team", "reading_owner",
                                "sheet_feed", "track_feed", "app_feed", "hubspot_feed",
                                "besty_feed", "reviews_feed", "webhook_feed",
                                "mcp_feed__connection", "api_feed__connection",
                                "source_a__page__team", "source_a__audience_team",
                                "source_b__page__team", "source_b__audience_team"))
    by_page = defaultdict(list)
    for k in kpis:
        by_page[k.page_id].append(k)
    shown = [(p, [k for k in by_page[p.pk] if reader.sees_kpi(k)]) for p in pages
             if reader.sees_page(p, by_page[p.pk])]
    return shown


def build(reader, scorecard, page_id, win, today, *, every=False) -> dict:
    """The page a reader asked for, or their first. `every` (the AI apps'
    scorecard_readings, 2026-11-18): every page they can see, in page order,
    each tile saying its page."""
    week_start = scorecard.week_start
    shown = visible_pages(reader, scorecard)
    chosen = next(((p, ks) for p, ks in shown if str(p.pk) == str(page_id)), None) \
        or (shown[0] if shown else None)
    out = {
        "company": {"id": str(scorecard.company_id), "name": scorecard.company.name},
        # "My practice": the practice's own scorecard.
        "practice": scorecard.company.is_practice,
        "week_start": week_start,
        "window": {"key": win.key, "label": win.label, "first": win.first.isoformat(),
                   "last": win.last.isoformat(), "text": window_text(win, today, week_start)},
        "pages": [{"id": str(p.pk), "name": p.name, "audience": p.audience}
                  for p, _ in shown],
        "page": str(chosen[0].pk) if chosen else None,
        "kpis": [],
        "may_set_up": reader.sets_up,
        "may_enter": False,
    }
    every_kpi = [k for _, ks in shown for k in ks]
    out["may_enter"] = any(reader.may_enter(k) for k in every_kpi)
    if not chosen:
        return out
    if every:
        out["page"] = None
        names = {str(p.pk): p.name for p, _ in shown}
        kpis, tiles = tiles_of(reader, [k for _, ks in shown for k in by_priority(ks)],
                               win, today, week_start)
        for t in tiles:
            t["page_name"] = names.get(t["page"], "")
    else:
        kpis, tiles = tiles_of(reader, by_priority(chosen[1]), win, today, week_start)
    for t, k in zip(tiles, kpis):
        # The grid draws this window's own periods, and its roll-up beside
        # them (the tile's value), when the window holds more than one.
        t["history_is_window"] = len(P.periods_in(win, k.cadence, today, week_start)) >= 2
    _task_ties(reader, kpis, tiles, today)
    out["kpis"] = tiles
    out["counts"] = counts(tiles)
    summaries = [t["summary"] for t in tiles if t.get("summary") and
                 t["summary"]["value"] is not None]
    if win.key == "this_week" and summaries and all(x.get("carried") for x in summaries):
        # Early in the week: what is shown is the week just closed.
        last = P.previous_start(win.first, P.WEEKLY, week_start)
        label = P.long_label(last, P.WEEKLY)
        out["window"]["text"] = f"{label[0].upper()}{label[1:]} · this week's readings " \
                                "aren't in yet"
    return out


def by_priority(kpis) -> list:
    """A page's KPIs, Top first, then Medium, then Low (2026-11-18); each
    group keeps the KPIs' own order. The sort is stable, so it only moves
    whole groups."""
    return sorted(kpis, key=lambda k: k.priority_rank)


def _task_ties(reader, kpis, tiles, today):
    """M5 ties: "Make a task" on a tile, offered unprompted after three
    periods Off track, and the open task already made from it, if this reader
    can see that task. A client company's scorecard only."""
    from .ties import OFF_TRACK_RUN, off_track_run, task_description, task_title

    may = _may_make_task(reader)
    open_tasks = _open_tasks(reader, kpis) if may else {}
    for t, k in zip(tiles, kpis):
        run = off_track_run(t, today)
        t["off_track_run"] = run
        t["may_make_task"] = may
        t["offer_task"] = may and run >= OFF_TRACK_RUN and k.pk not in open_tasks
        t["open_task"] = open_tasks.get(k.pk)
        if may:
            t["task_draft"] = {"title": task_title(k, t, today),
                               "description": task_description(k, t, today)}


def _may_make_task(reader) -> bool:
    from apps.work import permissions as work_perms

    if reader.on_practice or reader.only_looks:
        return False
    if reader.is_client:
        return work_perms.client_may_create(reader.request, "task")
    return True


def _open_tasks(reader, kpis) -> dict:
    from apps.crm.models import Task
    from apps.work import permissions as work_perms

    found = {}
    rows = work_perms.task_queryset_for(reader.request, Task.objects.filter(
        kpi_id__in=[k.pk for k in kpis], deleted_at__isnull=True).exclude(
        status__in=[Task.Status.DONE, Task.Status.CANCELLED])).order_by("-created_at")
    for task in rows:
        found.setdefault(task.kpi_id, {"id": str(task.pk), "title": task.title})
    return found


def counts(tiles) -> dict:
    """"7 of 8 readings in · 2 behind, 1 off track": over the tiles drawn."""
    status = defaultdict(int)
    in_, of = 0, 0
    for t in tiles:
        summary = t.get("summary") or {}
        if summary.get("nothing_due"):
            continue                       # P18: nothing decided isn't a missing reading
        of += 1
        if summary.get("value") is not None and not summary.get("stale"):
            in_ += 1
        if summary.get("status"):
            status[summary["status"]] += 1
    return {"in": in_, "of": of, "on_track": status[P.ON_TRACK],
            "behind": status[P.BEHIND], "off_track": status[P.OFF_TRACK]}


def window_text(win, today, week_start) -> str:
    if win.key == "this_week":
        return P.long_label(win.first, P.WEEKLY)[0].upper() + P.long_label(
            win.first, P.WEEKLY)[1:]
    if win.key == "this_month":
        return f"{P.MONTHS[win.first.month - 1]} {win.first.year}, to date"
    if win.key == "this_quarter":
        return f"{P.long_label(win.first, P.QUARTERLY)}, to date"
    if win.key == "year_to_date":
        return f"{win.first.year}, to date"
    if win.key == "last_year":
        return str(win.first.year)
    return win.label


def today_for(tenant):
    """Today in the practice's own time zone: a week closes at its midnight."""
    from zoneinfo import ZoneInfo

    from django.utils import timezone

    if tenant is None or not getattr(tenant, "timezone", ""):
        return timezone.localdate()
    return timezone.now().astimezone(ZoneInfo(tenant.timezone)).date()


def scorecard_for(company):
    return Scorecard.objects.filter(company=company).select_related("company").first()

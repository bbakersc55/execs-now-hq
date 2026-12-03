"""What the screens are sent: the queue, a request's page, the log form and
the settings. Times go out as ISO instants; the screens show them in the
company's time zone, which each payload names."""

from __future__ import annotations

from django.db.models import Q

from . import access as A
from . import clock
from .models import ArrivedBy, ClosedDay, LoggedRequest, RequestEvent, RequestType, Step
from .services import calendar_of

VIEWS = ("open", "due_today", "past_due", "confirmed", "withdrawn", "all")
MOST_ROWS = 500
#: The time zones the settings offer (the calendar's own is added if missing).
TIME_ZONES = ("America/New_York", "America/Chicago", "America/Denver", "America/Phoenix",
              "America/Los_Angeles", "America/Anchorage", "Pacific/Honolulu")
#: The history's words for each field. The corrected times use the Correct
#: form's own (RequestDetail.tsx, CORRECT_LABEL).
FIELD_LABELS = {"arrived_on": "The day it arrived", "step_at": "When it was implemented or declined",
                "confirmed_at": "When it was confirmed", "deadline_days": "The deadline",
                "due_on": "The due day", "assignee": "Assignee", "arrived_by": "How it arrived",
                "words": "The owner's words", "follows": "Follows",
                "withdrawn_at": "Withdrawn", "step": "Step 1"}

#: How the page says each field's values: a time and a day in the company's
#: time zone, a number of business days; anything else as it is.
SHAPES = {"step_at": "time", "confirmed_at": "time", "withdrawn_at": "time",
          "arrived_on": "day", "due_on": "day", "deadline_days": "days"}


def _name(user) -> str:
    if user is None:
        return ""
    return (getattr(user, "full_name", "") or "").strip() or user.email


def _iso(value):
    return value.isoformat() if value else None


def standing(req, cal, now) -> clock.Standing:
    if req.withdrawn_at is not None:
        return clock.Standing("withdrawn", 0, "withdrawn")
    return clock.standing(cal, req.due_on, due_at=req.due_at, now=now,
                          confirmed_at=req.confirmed_at)


def step_label(req) -> str:
    if req.withdrawn_at is not None:
        return "Withdrawn"
    if req.confirmed_at is not None:
        return "Confirmed to owner"
    if req.step:
        return Step(req.step).label
    return "Logged"


def row(req, cal, now, came_back: set) -> dict:
    s = standing(req, cal, now)
    return {
        "id": str(req.pk), "label": req.label, "number": req.number,
        "homeowner": (req.values or {}).get("homeowner", ""),
        "unit": (req.values or {}).get("unit", ""),
        "arrived_on": req.arrived_on.isoformat(),
        "logged_later": clock.logged_later(cal, req.arrived_on,
                                           clock.date_of(cal, req.logged_at)),
        "due_on": req.due_on.isoformat(), "state": s.state, "standing": s.words,
        "past_due": s.is_past_due,
        "assignee": _name(req.assignee), "step": step_label(req),
        "corrected": req.corrected, "came_back": req.pk in came_back,
        "follows": req.follows.label if req.follows_id else None,
    }


def _filtered(company, view, q, now, today):
    qs = LoggedRequest.all_objects.filter(company=company) \
        .select_related("assignee", "follows")
    open_ = Q(confirmed_at__isnull=True, withdrawn_at__isnull=True)
    if view == "open":
        qs = qs.filter(open_)
    elif view == "due_today":
        qs = qs.filter(open_, due_on=today, due_at__gt=now)
    elif view == "past_due":
        qs = qs.filter(open_, due_at__lte=now)
    elif view == "confirmed":
        qs = qs.filter(confirmed_at__isnull=False, withdrawn_at__isnull=True)
    elif view == "withdrawn":
        qs = qs.filter(withdrawn_at__isnull=False)
    if q:
        qs = qs.filter(Q(values__homeowner__icontains=q) | Q(values__unit__icontains=q))
    return qs


def queue(company, who: A.Access, *, view, q, now) -> dict:
    cal = calendar_of(company).as_clock()
    today = clock.today(cal, now)
    rows = list(_filtered(company, view, q, now, today))
    opened = sorted((r for r in rows if r.is_open), key=lambda r: (r.due_at, r.number))
    closed = sorted((r for r in rows if not r.is_open), key=lambda r: (r.due_at, r.number),
                    reverse=True)
    ordered = (opened + closed)[:MOST_ROWS]
    came_back = set(LoggedRequest.all_objects.filter(
        company=company, follows__in=[r.pk for r in ordered]).values_list("follows_id",
                                                                           flat=True))
    counts = {v: _filtered(company, v, "", now, today).count()
              for v in ("open", "due_today", "past_due")}
    return {
        "company": {"id": str(company.pk), "name": company.name},
        "time_zone": calendar_of(company).time_zone, "today": today.isoformat(),
        "view": view, "q": q, "counts": counts,
        "rows": [row(r, cal, now, came_back) for r in ordered],
        "more": len(rows) > MOST_ROWS,
        "may": {"log": who.logs, "settings": who.settles},
    }


def _show(field, value, names, labels=None) -> str:
    if value in (None, ""):
        return ""
    if field == "assignee":
        return names.get(str(value), "someone no longer at the company")
    if field == "follows":
        return (labels or {}).get(str(value), "a request no longer listed")
    if field == "step" and isinstance(value, dict):
        return f"{Step(value['step']).label}: {value.get('line', '')}"
    if field == "arrived_by":
        return ArrivedBy(value).label if value in ArrivedBy.values else str(value)
    return str(value)


def _history(req, names) -> list:
    events = []
    rows = RequestEvent.all_objects.filter(request=req).select_related("actor") \
        .order_by("at", "created_at")
    # A due day worked out again is written in the same instant as the
    # correction that moved it, so it is put after that correction even
    # where the two times can't be told apart (a clock pinned in a test).
    rows = sorted(rows, key=lambda e: (e.at, e.created_at, e.field == "due_on"))
    # A "follows" edit keeps request ids: shown as the requests' numbers.
    ids = {str(v) for e in rows if e.field == "follows" for v in (e.old, e.new) if v}
    labels = {str(r.pk): r.label for r in LoggedRequest.all_objects.filter(
        company_id=req.company_id, pk__in=ids)} if ids else {}
    type_labels = {f["key"]: f["label"] for f in (req.type.fields or [])}
    for e in rows:
        entry = {
            "kind": e.kind, "kind_label": RequestEvent.Kind(e.kind).label,
            "actor": _name(e.actor), "at": _iso(e.at), "field": e.field,
            "field_label": FIELD_LABELS.get(e.field) or type_labels.get(e.field)
            or e.field.replace("_", " ").capitalize(),
            "old": _show(e.field, e.old, names, labels),
            "new": _show(e.field, e.new, names, labels),
            "reason": e.reason, "shape": SHAPES.get(e.field, "text"),
        }
        if e.kind == RequestEvent.Kind.STEP and isinstance(e.new, dict) \
                and e.new.get("step") in Step.values:
            # A step reads as what was done: "Implemented: $289 a night Jul 1-7".
            entry.update(kind_label=Step(e.new["step"]).label, field_label="", old="",
                         new=e.new.get("line", ""))
        events.append(entry)
    return events


def request_page(req, who: A.Access, *, now) -> dict:
    from django.contrib.auth import get_user_model

    cal = calendar_of(req.company).as_clock()
    s = standing(req, cal, now)
    ids = set(A.ever_assigned(req))
    names = {str(u.pk): _name(u) for u in get_user_model().objects.filter(pk__in=ids)}
    followed_by = [{"id": str(r.pk), "label": r.label} for r in
                   LoggedRequest.all_objects.filter(follows=req).order_by("number")]
    rule = A.rule_refusal(req, who.user_id)
    may_correct, why_correct = {}, {}
    # A withdrawn request changes no more (services refuse it), so nothing
    # on it is offered, and no reason is given for what isn't.
    if who.corrects and req.withdrawn_at is None:
        for field, step in (("arrived_on", None), ("deadline_days", None),
                            ("step_at", "step"), ("confirmed_at", "confirmed")):
            if field == "step_at" and not req.step_at:
                continue
            if field == "confirmed_at" and not req.confirmed_at:
                continue
            refusal = A.rule_refusal(req, who.user_id, step=step)
            may_correct[field] = not refusal
            if refusal:
                why_correct[field] = refusal
    records = who.records_steps_on(req)
    return {
        "id": str(req.pk), "label": req.label, "number": req.number,
        "company": {"id": str(req.company_id), "name": req.company.name},
        "time_zone": calendar_of(req.company).time_zone,
        "type": {"id": str(req.type_id), "name": req.type.name,
                 "words_label": req.type.words_label, "fields": req.type.fields},
        "values": req.values, "words": req.words,
        "arrived_on": req.arrived_on.isoformat(), "arrived_by": req.arrived_by,
        "arrived_by_label": ArrivedBy(req.arrived_by).label,
        "logged_at": _iso(req.logged_at), "logged_by": _name(req.logged_by),
        "logged_later": clock.logged_later(cal, req.arrived_on,
                                           clock.date_of(cal, req.logged_at)),
        "deadline_days": req.deadline_days, "due_on": req.due_on.isoformat(),
        "state": s.state, "standing": s.words, "past_due": s.is_past_due,
        "assignee": {"id": str(req.assignee_id), "name": _name(req.assignee)}
        if req.assignee_id else None,
        "step": req.step, "step_label": Step(req.step).label if req.step else "",
        "step_line": req.step_line, "step_at": _iso(req.step_at), "step_by": _name(req.step_by),
        "confirmed_at": _iso(req.confirmed_at), "confirmed_by": _name(req.confirmed_by),
        "withdrawn_at": _iso(req.withdrawn_at), "withdrawn_by": _name(req.withdrawn_by),
        "withdrawn_reason": req.withdrawn_reason,
        "follows": {"id": str(req.follows_id), "label": req.follows.label}
        if req.follows_id else None,
        "followed_by": followed_by, "corrected": req.corrected,
        "history": _history(req, names),
        "may": {
            "step": bool(records and not req.step and req.withdrawn_at is None),
            "confirm": bool(records and req.step and req.confirmed_at is None
                            and req.withdrawn_at is None),
            "reassign": bool(who.manages and req.is_open),
            "edit": bool(who.manages and not rule and req.withdrawn_at is None),
            "withdraw": bool(who.manages and not rule and req.withdrawn_at is None),
            "correct": may_correct,
        },
        # Where Bryan's rule stops someone who could otherwise: the reason, shown.
        "why": {"edit": rule if who.manages and rule and req.withdrawn_at is None else "",
                "withdraw": rule if who.manages and rule and req.withdrawn_at is None else "",
                "correct": why_correct},
        "assignees": [{"id": str(u.pk), "name": _name(u)}
                      for u in A.users_who_may_be_assigned(req.company)]
        if who.manages and req.is_open else [],
    }


def form(company, *, now) -> dict:
    cal = calendar_of(company).as_clock()
    types = RequestType.all_objects.filter(company=company, archived_at__isnull=True) \
        .order_by("name")
    earlier = LoggedRequest.all_objects.filter(company=company).order_by("-number")[:200]
    return {
        "company": {"id": str(company.pk), "name": company.name},
        "today": clock.today(cal, now).isoformat(),
        "types": [{"id": str(t.pk), "name": t.name, "deadline_days": t.deadline_days,
                   "words_label": t.words_label, "fields": t.fields} for t in types],
        "arrived_by": [{"value": v, "label": label} for v, label in ArrivedBy.choices],
        "earlier": [{"id": str(r.pk), "label": r.label,
                     "homeowner": (r.values or {}).get("homeowner", ""),
                     "unit": (r.values or {}).get("unit", "")} for r in earlier],
    }


def settings(company) -> dict:
    cal = calendar_of(company)
    zones = list(TIME_ZONES)
    if cal.time_zone not in zones:
        zones.append(cal.time_zone)
    return {
        "company": {"id": str(company.pk), "name": company.name},
        "types": [{"id": str(t.pk), "name": t.name, "deadline_days": t.deadline_days,
                   "assignee": str(t.assignee_id) if t.assignee_id else None,
                   "assignee_name": _name(t.assignee)}
                  for t in RequestType.all_objects.filter(company=company,
                                                          archived_at__isnull=True)
                  .select_related("assignee").order_by("name")],
        "assignees": [{"id": str(u.pk), "name": _name(u)}
                      for u in A.users_who_may_be_assigned(company)],
        "most_deadline_days": clock.MOST_DEADLINE_DAYS,
        "calendar": {"time_zone": cal.time_zone, "weekdays": sorted(cal.weekdays),
                     "closed": [{"day": d.day.isoformat(), "name": d.name}
                                for d in ClosedDay.all_objects.filter(company=company)
                                .order_by("day")]},
        "time_zones": zones,
        "weekday_names": list(clock.WEEKDAY_NAMES),
    }

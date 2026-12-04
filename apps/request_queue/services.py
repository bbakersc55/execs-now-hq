"""What a request goes through (docs/p18_requests.md, "The flow" and
"Corrections, edits and withdrawals").

Every change is one transaction with the request's row locked. It writes the
request's history (`RequestEvent`, never changed afterwards) and, once
committed, tells the people it concerns and rereads the scorecard weeks it
touched (`after`). Nothing here runs while someone acts as another person.
"""

from __future__ import annotations

from datetime import date, datetime
from zoneinfo import ZoneInfo, available_timezones

from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from . import access as A
from . import clock
from .models import (
    ArrivedBy, BusinessCalendar, ClosedDay, LoggedRequest, RequestEvent, RequestType, Step,
)

MOST_WORDS = 5000
MOST_FIELD = 200
MOST_LINE = 300
MOST_REASON = 300
MOST_CLOSED_NAME = 80
#: What a correction may change, and what an edit may change besides the
#: type's own fields.
CORRECTABLE = ("arrived_on", "step_at", "confirmed_at", "deadline_days")
EDITABLE = ("arrived_by", "words", "follows")


class Refused(ValueError):
    """Something a request won't do, in words, with an HTTP status."""

    def __init__(self, text, status=400):
        super().__init__(text)
        self.status = status


def not_while_acting():
    from apps.tenancy.context import acting_refusal

    if (message := acting_refusal()):
        raise Refused(message, 403)


# ------------------------------------------------------------ the calendar

def calendar_of(company) -> BusinessCalendar:
    cal = BusinessCalendar.all_objects.filter(company=company).first()
    if cal is None:
        raise Refused("This company has no business calendar yet.", 409)
    return cal


def clock_of(company) -> clock.Calendar:
    return calendar_of(company).as_clock()


def company_today(company, now=None) -> date:
    return clock.today(clock_of(company), now or timezone.now())


# ------------------------------------------------------------ small checks

def _text(value, label, most, *, required=True) -> str:
    text = (value or "").strip() if isinstance(value, str) else ""
    if value is not None and not isinstance(value, str):
        raise Refused(f"{label} must be text.")
    if required and not text:
        raise Refused(f"{label} is required.")
    if len(text) > most:
        raise Refused(f"{label} is at most {most} characters.")
    return text


def _day(value, label) -> date:
    try:
        return date.fromisoformat(str(value))
    except (TypeError, ValueError):
        raise Refused(f"{label}: give a date (YYYY-MM-DD).") from None


def _moment(value, company, label) -> datetime:
    """A time the screen sends in company time ("2027-02-03T15:30"), or with
    its own offset."""
    try:
        when = datetime.fromisoformat(str(value))
    except (TypeError, ValueError):
        raise Refused(f"{label}: give a date and time.") from None
    if when.tzinfo is None:
        when = when.replace(tzinfo=ZoneInfo(calendar_of(company).time_zone))
    return when


def clean_values(type_, values) -> dict:
    """The type's own fields: required ones filled, choices from the list."""
    if values is not None and not isinstance(values, dict):
        raise Refused("The request's fields are missing.")
    values = values or {}
    clean = {}
    for field in type_.fields:
        key, label = field["key"], field["label"]
        raw = values.get(key)
        if field.get("kind") == "choice":
            if raw in (None, "") and not field.get("required"):
                continue
            if raw not in field.get("choices", []):
                raise Refused(f"{label}: choose one.")
            clean[key] = raw
        else:
            text = _text(raw, label, MOST_FIELD, required=bool(field.get("required")))
            if text:
                clean[key] = text
    return clean


def _follows(company, follows_id, *, not_req=None):
    if follows_id in (None, ""):
        return None
    if not A._uuid(follows_id):
        raise Refused("Choose the earlier request from the list.")
    earlier = LoggedRequest.all_objects.filter(pk=follows_id, company=company).first()
    if earlier is None or (not_req is not None and earlier.pk == not_req.pk):
        raise Refused("Choose the earlier request from the list.")
    return earlier


def _event(req, kind, actor, at, *, field="", old=None, new=None, reason=""):
    return RequestEvent.all_objects.create(
        tenant_id=req.tenant_id, request=req, kind=kind, actor=actor, at=at, field=field,
        old=old, new=new, reason=reason)


def _locked(req) -> LoggedRequest:
    return LoggedRequest.all_objects.select_for_update().get(pk=req.pk)


def after(req, *, weeks=(), told=None) -> None:
    """Once committed: notices and the scorecard. Filled in by later steps
    (notices.py, feeds.py); a failure there never undoes the change."""
    from . import hooks

    transaction.on_commit(lambda: hooks.changed(req.pk, weeks=tuple(weeks), told=told))


# ------------------------------------------------------------ logging

def preview(company, type_, arrived_on, now=None) -> dict:
    """What the form shows before saving: the due day, and whether it is
    already past its deadline."""
    now = now or timezone.now()
    cal = clock_of(company)
    due = clock.due_day(cal, arrived_on, type_.deadline_days)
    due_at = clock.end_of(cal, due)
    standing = clock.standing(cal, due, due_at=due_at, now=now)
    return {"due_on": due.isoformat(), "late": standing.is_past_due, "words": standing.words,
            "future": arrived_on > clock.today(cal, now)}


def log(company, who: A.Access, actor, *, type_id, arrived_on, arrived_by, words, values,
        follows_id=None, now=None) -> LoggedRequest:
    not_while_acting()
    if not who.logs:
        raise Refused("Only people at the company who aren't Viewers log requests.", 403)
    now = now or timezone.now()
    type_ = RequestType.all_objects.filter(pk=type_id, company=company,
                                           archived_at__isnull=True).first() \
        if A._uuid(type_id) else None
    if type_ is None:
        raise Refused("Choose a request type.")
    cal = clock_of(company)
    arrived = _day(arrived_on, "The day it arrived")
    if arrived > clock.today(cal, now):
        raise Refused("The day it arrived can't be in the future.")
    if arrived_by not in ArrivedBy.values:
        raise Refused("Choose how it arrived.")
    words = _text(words, type_.words_label, MOST_WORDS)
    clean = clean_values(type_, values)
    earlier = _follows(company, follows_id)
    due = clock.due_day(cal, arrived, type_.deadline_days)
    with transaction.atomic():
        from apps.crm.models import Company

        Company.all_objects.select_for_update().filter(pk=company.pk).first()
        number = (LoggedRequest.all_objects.filter(company=company)
                  .aggregate(n=Max("number"))["n"] or 0) + 1
        req = LoggedRequest.all_objects.create(
            tenant_id=company.tenant_id, company=company, type=type_, number=number,
            arrived_on=arrived, arrived_by=arrived_by, words=words, values=clean,
            assignee_id=type_.assignee_id, logged_at=now, logged_by=actor,
            deadline_days=type_.deadline_days, due_on=due, due_at=clock.end_of(cal, due),
            follows=earlier)
        _event(req, RequestEvent.Kind.LOGGED, actor, now, field="assignee",
               new=str(type_.assignee_id) if type_.assignee_id else None)
        after(req, weeks=[due], told="logged")
    return req


# ------------------------------------------------------------ the steps

def record_step(req, who: A.Access, actor, *, step, line, now=None) -> LoggedRequest:
    not_while_acting()
    if not who.records_steps_on(req):
        raise Refused("Only the assignee or a manager records this step.", 403)
    now = now or timezone.now()
    if step not in Step.values:
        raise Refused("Choose Implemented or Declined.")
    line = _text(line, "The line", MOST_LINE)
    with transaction.atomic():
        req = _locked(req)
        if req.withdrawn_at is not None:
            raise Refused("This request was withdrawn.", 409)
        if req.step:
            raise Refused("Implemented or Declined is already recorded.", 409)
        req.step, req.step_line, req.step_at, req.step_by = step, line, now, actor
        req.save(update_fields=["step", "step_line", "step_at", "step_by", "updated_at"])
        _event(req, RequestEvent.Kind.STEP, actor, now, field="step",
               new={"step": step, "line": line})
    return req


def confirm(req, who: A.Access, actor, *, now=None) -> LoggedRequest:
    not_while_acting()
    if not who.records_steps_on(req):
        raise Refused("Only the assignee or a manager records this step.", 403)
    now = now or timezone.now()
    with transaction.atomic():
        req = _locked(req)
        if req.withdrawn_at is not None:
            raise Refused("This request was withdrawn.", 409)
        if not req.step:
            raise Refused("Record Implemented or Declined first.", 409)
        if req.confirmed_at is not None:
            raise Refused("It's already confirmed to the owner.", 409)
        req.confirmed_at, req.confirmed_by = now, actor
        req.save(update_fields=["confirmed_at", "confirmed_by", "updated_at"])
        _event(req, RequestEvent.Kind.CONFIRMED, actor, now, field="confirmed_at",
               new=now.isoformat())
        after(req, weeks=[req.due_on])
    return req


# ------------------------------------------------------------ managers

def reassign(req, who: A.Access, actor, *, assignee_id, now=None) -> LoggedRequest:
    not_while_acting()
    if not who.manages:
        raise Refused("Only a manager or the client owner reassigns a request.", 403)
    now = now or timezone.now()
    if not A._uuid(assignee_id) or not A.may_be_assigned(req.company, assignee_id):
        raise Refused("Choose someone at the company who isn't only a Viewer.")
    with transaction.atomic():
        req = _locked(req)
        if not req.is_open:
            raise Refused("Only an open request can be reassigned.", 409)
        if str(req.assignee_id) == str(assignee_id):
            raise Refused("It's already assigned to them.", 409)
        old = str(req.assignee_id) if req.assignee_id else None
        req.assignee_id = assignee_id
        req.save(update_fields=["assignee", "updated_at"])
        event = _event(req, RequestEvent.Kind.REASSIGNED, actor, now, field="assignee",
                       old=old, new=str(assignee_id))
        after(req, told=f"reassigned:{event.pk}")
    return req


def _ruled(req, who: A.Access, *, step=None):
    refusal = A.rule_refusal(req, who.user_id, step=step)
    if refusal:
        raise Refused(refusal, 403)


def edit(req, who: A.Access, actor, *, changes, reason, now=None) -> LoggedRequest:
    not_while_acting()
    if not who.manages:
        raise Refused("Only a manager or the client owner edits a request.", 403)
    _ruled(req, who)
    now = now or timezone.now()
    reason = _text(reason, "The reason", MOST_REASON)
    if not isinstance(changes, dict) or not changes:
        raise Refused("Nothing changed.")
    with transaction.atomic():
        req = _locked(req)
        if req.withdrawn_at is not None:
            raise Refused("It was withdrawn: nothing on it changes now.", 409)
        type_keys = {f["key"] for f in req.type.fields}
        unknown = set(changes) - set(EDITABLE) - type_keys
        if unknown:
            raise Refused("Only the request's own fields can be edited. To change its type, "
                          "withdraw it and log it again.")
        made = []
        values = dict(req.values)
        if type_keys & set(changes):
            merged = {**values, **{k: v for k, v in changes.items() if k in type_keys}}
            clean = clean_values(req.type, merged)
            for key in sorted(type_keys & set(changes)):
                if clean.get(key) != values.get(key):
                    made.append((key, values.get(key), clean.get(key)))
            values = clean
        if "arrived_by" in changes:
            if changes["arrived_by"] not in ArrivedBy.values:
                raise Refused("Choose how it arrived.")
            if changes["arrived_by"] != req.arrived_by:
                made.append(("arrived_by", req.arrived_by, changes["arrived_by"]))
                req.arrived_by = changes["arrived_by"]
        if "words" in changes:
            words = _text(changes["words"], req.type.words_label, MOST_WORDS)
            if words != req.words:
                made.append(("words", req.words, words))
                req.words = words
        if "follows" in changes:
            earlier = _follows(req.company, changes["follows"], not_req=req)
            new = str(earlier.pk) if earlier else None
            old = str(req.follows_id) if req.follows_id else None
            if new != old:
                made.append(("follows", old, new))
                req.follows = earlier
        if not made:
            raise Refused("Nothing changed.")
        req.values = values
        req.corrected = True
        req.save()
        for field, old, new in made:
            _event(req, RequestEvent.Kind.EDITED, actor, now, field=field, old=old, new=new,
                   reason=reason)
        after(req, weeks=[req.due_on])
    return req


def correct(req, who: A.Access, actor, *, field, value, reason, now=None) -> LoggedRequest:
    """A time put right: the arrival day, step 1's time, the confirmation's
    time, or the deadline. The original stays in the history beside it."""
    not_while_acting()
    if not who.corrects:
        raise Refused("Only a manager, the client owner or the practice owner corrects a "
                      "time.", 403)
    if field not in CORRECTABLE:
        raise Refused("That can't be corrected.")
    _ruled(req, who, step={"step_at": "step", "confirmed_at": "confirmed"}.get(field))
    now = now or timezone.now()
    reason = _text(reason, "The reason", MOST_REASON)
    with transaction.atomic():
        req = _locked(req)
        if req.withdrawn_at is not None:
            raise Refused("It was withdrawn: nothing on it changes now.", 409)
        cal = clock_of(req.company)
        today = clock.today(cal, now)
        weeks = [req.due_on]
        if field == "arrived_on":
            new = _day(value, "The day it arrived")
            if new > today:
                raise Refused("The day it arrived can't be in the future.")
            if req.step_at and new > clock.date_of(cal, req.step_at):
                raise Refused("It can't have arrived after step 1 was recorded.")
            if req.confirmed_at and new > clock.date_of(cal, req.confirmed_at):
                raise Refused("It can't have arrived after it was confirmed.")
            if new == req.arrived_on:
                raise Refused("Nothing changed.")
            _event(req, RequestEvent.Kind.CORRECTED, actor, now, field="arrived_on",
                   old=req.arrived_on.isoformat(), new=new.isoformat(), reason=reason)
            req.arrived_on = new
            _due_again(req, cal, actor, now, "The arrival day was corrected.")
        elif field == "deadline_days":
            try:
                days = int(value)
            except (TypeError, ValueError):
                raise Refused("The deadline is a whole number of business days.") from None
            if not 0 <= days <= clock.MOST_DEADLINE_DAYS:
                raise Refused(f"The deadline is 0 to {clock.MOST_DEADLINE_DAYS} business days.")
            if days == req.deadline_days:
                raise Refused("Nothing changed.")
            _event(req, RequestEvent.Kind.CORRECTED, actor, now, field="deadline_days",
                   old=req.deadline_days, new=days, reason=reason)
            req.deadline_days = days
            _due_again(req, cal, actor, now, "The deadline was corrected.")
        elif field == "step_at":
            if not req.step_at:
                raise Refused("Step 1 isn't recorded yet.", 409)
            if value in (None, ""):
                # Decision E: a step recorded by mistake is cleared as a
                # correction. The confirmation can't stay without it.
                if req.confirmed_at:
                    raise Refused("Clear the confirmation first: it can't stay without "
                                  "step 1.", 409)
                _event(req, RequestEvent.Kind.CORRECTED, actor, now, field="step",
                       old={"step": req.step, "line": req.step_line,
                            "at": req.step_at.isoformat()}, new=None, reason=reason)
                req.step, req.step_line, req.step_at, req.step_by = "", "", None, None
            else:
                new = _moment(value, req.company, "Step 1's time")
                _check_time(cal, req, new, now, after_day=req.arrived_on,
                            before=req.confirmed_at, before_words="it was confirmed")
                _event(req, RequestEvent.Kind.CORRECTED, actor, now, field="step_at",
                       old=req.step_at.isoformat(), new=new.isoformat(), reason=reason)
                req.step_at = new
        else:
            if not req.confirmed_at:
                raise Refused("It isn't confirmed yet.", 409)
            if value in (None, ""):
                _event(req, RequestEvent.Kind.CORRECTED, actor, now, field="confirmed_at",
                       old=req.confirmed_at.isoformat(), new=None, reason=reason)
                req.confirmed_at, req.confirmed_by = None, None
            else:
                new = _moment(value, req.company, "The confirmation's time")
                _check_time(cal, req, new, now, after_day=req.arrived_on, after=req.step_at,
                            after_words="step 1")
                _event(req, RequestEvent.Kind.CORRECTED, actor, now, field="confirmed_at",
                       old=req.confirmed_at.isoformat(), new=new.isoformat(), reason=reason)
                req.confirmed_at = new
        req.corrected = True
        req.save()
        weeks.append(req.due_on)
        after(req, weeks=weeks)
    return req


def _check_time(cal, req, new, now, *, after_day, after=None, after_words="",
                before=None, before_words=""):
    if new > now:
        raise Refused("A time can't be in the future.")
    if clock.date_of(cal, new) < after_day:
        raise Refused("A step can't come before the day it arrived.")
    if after is not None and new < after:
        raise Refused(f"It can't come before {after_words}.")
    if before is not None and new > before:
        raise Refused(f"It can't come after {before_words}.")


def _due_again(req, cal, actor, now, why):
    """The deadline worked out again, with the calendar as it now stands; the
    history says so."""
    due = clock.due_day(cal, req.arrived_on, req.deadline_days)
    if due != req.due_on:
        _event(req, RequestEvent.Kind.CORRECTED, actor, now, field="due_on",
               old=req.due_on.isoformat(), new=due.isoformat(),
               reason=f"{why} The due day was worked out again.")
    req.due_on, req.due_at = due, clock.end_of(cal, due)


def withdraw(req, who: A.Access, actor, *, reason, now=None) -> LoggedRequest:
    not_while_acting()
    if not who.manages:
        raise Refused("Only a manager or the client owner withdraws a request.", 403)
    _ruled(req, who)
    now = now or timezone.now()
    reason = _text(reason, "The reason", MOST_REASON)
    with transaction.atomic():
        req = _locked(req)
        if req.withdrawn_at is not None:
            raise Refused("It's already withdrawn.", 409)
        req.withdrawn_at, req.withdrawn_by, req.withdrawn_reason = now, actor, reason
        req.corrected = True
        req.save(update_fields=["withdrawn_at", "withdrawn_by", "withdrawn_reason",
                                "corrected", "updated_at"])
        _event(req, RequestEvent.Kind.WITHDRAWN, actor, now, field="withdrawn_at",
               new=now.isoformat(), reason=reason)
        after(req, weeks=[req.due_on])
    return req


# ------------------------------------------------------------ settings

def save_settings(company, who: A.Access, actor, *, type_id=None, deadline_days=None,
                  assignee_id=None, time_zone=None, weekdays=None, closed=None) -> dict:
    """The type's deadline and assignee, and the calendar. Recorded in the
    audit log. Existing requests keep the deadline they were logged with."""
    from apps.tenancy.models import AuditEvent

    not_while_acting()
    if not who.settles:
        raise Refused("Only the practice owner and the client owner change these settings.",
                      403)
    changed = {}
    with transaction.atomic():
        if type_id is not None:
            type_ = RequestType.all_objects.select_for_update().filter(
                pk=type_id, company=company).first() if A._uuid(type_id) else None
            if type_ is None:
                raise Refused("Choose a request type.")
            if deadline_days is not None:
                try:
                    days = int(deadline_days)
                except (TypeError, ValueError):
                    raise Refused("The deadline is a whole number of business days.") from None
                if not 0 <= days <= clock.MOST_DEADLINE_DAYS:
                    raise Refused(
                        f"The deadline is 0 to {clock.MOST_DEADLINE_DAYS} business days.")
                if days != type_.deadline_days:
                    changed["deadline_days"] = {"from": type_.deadline_days, "to": days}
                    type_.deadline_days = days
            if assignee_id is not None:
                if not A._uuid(assignee_id) or not A.may_be_assigned(company, assignee_id):
                    raise Refused("Choose someone at the company who isn't only a Viewer.")
                if str(type_.assignee_id) != str(assignee_id):
                    changed["assignee"] = {"from": str(type_.assignee_id or ""),
                                           "to": str(assignee_id)}
                    type_.assignee_id = assignee_id
            type_.updated_by = actor
            type_.save()
        if time_zone is not None or weekdays is not None or closed is not None:
            cal = BusinessCalendar.all_objects.select_for_update().get(company=company)
            if time_zone is not None:
                if time_zone not in available_timezones():
                    raise Refused("Choose a time zone from the list.")
                if time_zone != cal.time_zone:
                    changed["time_zone"] = {"from": cal.time_zone, "to": time_zone}
                    cal.time_zone = time_zone
            if weekdays is not None:
                days = clean_weekdays(weekdays)
                if days != sorted(cal.weekdays):
                    changed["weekdays"] = {"from": sorted(cal.weekdays), "to": days}
                    cal.weekdays = days
            cal.updated_by = actor
            cal.save()
            if closed is not None:
                rows = clean_closed(closed)
                before = {d.day.isoformat(): d.name for d in
                          ClosedDay.all_objects.filter(company=company)}
                after_ = {day.isoformat(): name for day, name in rows}
                if before != after_:
                    ClosedDay.all_objects.filter(company=company).delete()
                    ClosedDay.all_objects.bulk_create([
                        ClosedDay(tenant_id=company.tenant_id, company=company, day=day,
                                  name=name) for day, name in rows])
                    changed["closed"] = {
                        "added": sorted(set(after_) - set(before)),
                        "removed": sorted(set(before) - set(after_)),
                        "renamed": sorted(d for d in set(before) & set(after_)
                                          if before[d] != after_[d])}
        if changed:
            AuditEvent.all_objects.create(tenant_id=company.tenant_id, actor=actor,
                                          verb="requests.settings_changed",
                                          target_type="company", target_id=company.pk,
                                          payload=changed)
    return changed


def clean_weekdays(weekdays) -> list:
    try:
        days = sorted({int(d) for d in weekdays})
    except (TypeError, ValueError):
        raise Refused("Choose the working weekdays.") from None
    if not days or any(d < 0 or d > 6 for d in days):
        raise Refused("Choose at least one working weekday.")
    return days


def clean_closed(closed) -> list:
    if not isinstance(closed, list):
        raise Refused("The closed days are missing.")
    rows, seen = [], set()
    for row in closed:
        if not isinstance(row, dict):
            raise Refused("Each closed day has a date and a name.")
        day = _day(row.get("day"), "A closed day")
        name = _text(row.get("name"), "A closed day's name", MOST_CLOSED_NAME)
        if day in seen:
            raise Refused(f"{day.isoformat()} is listed twice.")
        seen.add(day)
        rows.append((day, name))
    return sorted(rows)

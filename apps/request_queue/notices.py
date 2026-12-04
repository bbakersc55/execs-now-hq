"""Requests' notices (docs/p18_requests.md, "Notices"): in the Notices list
always, and by email through the outbox, as intake's team notices go.

| Notice | When | To |
|---|---|---|
| Logged for you | at once | the assignee, unless they logged it |
| Reassigned to you | at once | the new assignee, unless they reassigned it to themself |
| Due today | 8:00 company time on the due day if still open; at once if logged on its due day after 8:00 | the assignee, managers, the client owner |
| Passed | 8:00 on the first business day after the due day if still open; at once if already late when logged | the same |

Each goes once per request (`due_told_at`, `passed_told_at`, and the notice
list's own once-per-source rule), and someone in more than one of those roles
is told once. A correction that moves the deadline doesn't send one again.
The emails name the number, type, homeowner, unit and due day: never the
owner's words. An email that fails leaves the notice in the app and undoes
nothing.
"""

from __future__ import annotations

import logging

from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.html import escape

from . import access, clock

log = logging.getLogger(__name__)

AT_HOUR = 8


def request_path(req) -> str:
    return f"/requests/{req.company_id}/r/{req.pk}"


def _when(day) -> str:
    return f"{day:%A}, {day:%B} {day.day}"


def _about(req) -> str:
    values = req.values or {}
    who = values.get("homeowner") or "An owner"
    unit = values.get("unit")
    return f"{who}, {unit}" if unit else who


def _tell(req, users, *, source_type, source_id, title, text):
    from apps.notify.models import Kind
    from apps.notify.service import tell as notify

    path = request_path(req)
    for user in users:
        notice = notify(tenant_id=req.tenant_id, recipient_id=user.pk, kind=Kind.REQUESTS,
                        title=title[:120], text=text[:500], url=path,
                        source_type=source_type, source_id=source_id)
        if notice is not None and user.email:
            _email(req, user, title, text, path)


def _email(req, user, subject, text, path):
    """Through the outbox, bound to the request's practice: this runs once the
    change has committed, where no web request may have bound one."""
    from apps.tenancy.context import tenant_context

    try:
        with tenant_context(req.tenant_id):
            _send(req, user, subject, text, path)
    except Exception:                                   # noqa: BLE001
        log.exception("request notice email to user %s not sent", user.pk)


def _send(req, user, subject, text, path):
    from apps.crm.models import OutboxMessage
    from apps.crm.services import email_layout, outbox
    from apps.intake.notices import app_url

    link = app_url(path)
    html = (f"<p>{escape(text)}</p>"
            f'<p><a href="{escape(link)}">Open it in the app</a></p>')
    outbox.create_message(
        tenant=req.tenant, producer=OutboxMessage.Producer.REQUEST_NOTICE,
        to_address=user.email, subject=subject,
        body_text="\n\n".join([text, f"Open it in the app: {link}"]),
        body_html=email_layout.document(req.tenant, content_html=html, subject=subject,
                                        preheader=text[:140], internal=True),
        source_type="logged_request", source_id=req.pk)


def _people(req, *, everyone: bool):
    """The assignee, and for due and passed the managers and the client owner:
    each once, active users of the company only."""
    from django.contrib.auth import get_user_model

    ids = {req.assignee_id} if req.assignee_id else set()
    if everyone:
        ids |= access.told(req.company)
    allowed = {u.pk for u in access.users_who_may_be_assigned(req.company)}
    return list(get_user_model().objects.filter(pk__in=ids & allowed, is_active=True)
                .order_by("email"))


def _line(req) -> str:
    return f"{req.label} · {req.type.name} · {_about(req)}"


# ------------------------------------------------------------ at once

def logged(req) -> None:
    """Logged for the assignee, unless they logged it themself (Bryan,
    2026-12-04); and due today or passed at once if it already is (decisions
    C and the "already late" rule), which reach them either way."""
    if req.assignee_id and req.assignee_id != req.logged_by_id:
        _tell(req, _people(req, everyone=False), source_type="request_logged",
              source_id=req.pk, title=f"{req.label} logged for you",
              text=f"{_line(req)}. Due by the end of {_when(req.due_on)}.")
    scan_one(req, timezone.now())


def reassigned(req, event_id) -> None:
    """To the new assignee, unless they reassigned it to themself (Bryan,
    2026-12-04)."""
    from .models import RequestEvent

    if not (req.assignee_id and req.is_open):
        return
    actor_id = (RequestEvent.all_objects.filter(pk=event_id)
                .values_list("actor_id", flat=True).first())
    if actor_id == req.assignee_id:
        return
    _tell(req, _people(req, everyone=False), source_type="request_reassigned",
          source_id=event_id, title=f"{req.label} reassigned to you",
          text=f"{_line(req)}. Due by the end of {_when(req.due_on)}.")


# ------------------------------------------------------------ 8:00 checks

def due_at_eight(cal, req):
    return clock.at_hour(cal, req.due_on, AT_HOUR)


def passed_at_eight(cal, req):
    return clock.at_hour(cal, clock.next_business_day(cal, req.due_on), AT_HOUR)


def scan_one(req, now, cal=None) -> list[str]:
    """What is owed on one request now; each sent once, stamped first so a
    second tick in the same minute can't send it twice."""
    from .models import LoggedRequest

    if not req.is_open or not access.is_on(req.company):
        return []
    cal = cal or req_clock(req)
    sent = []
    with transaction.atomic():
        row = LoggedRequest.all_objects.select_for_update().get(pk=req.pk)
        if not row.is_open:
            return []
        late = now >= row.due_at
        due_now = (not late and clock.today(cal, now) == row.due_on
                   and now >= due_at_eight(cal, row))
        passed_now = late and (now >= passed_at_eight(cal, row) or _logged_late(row))
        if row.due_told_at is None and due_now:
            row.due_told_at = now
            row.save(update_fields=["due_told_at", "updated_at"])
            sent.append("due")
        if row.passed_told_at is None and passed_now:
            row.passed_told_at = now
            row.save(update_fields=["passed_told_at", "updated_at"])
            sent.append("passed")
    for what in sent:
        transaction.on_commit(lambda what=what: _send_scan(row, what))
    return sent


def _logged_late(row) -> bool:
    """Already late when it was logged: "passed" goes at once."""
    return row.logged_at >= row.due_at


def _send_scan(row, what):
    if what == "due":
        _tell(row, _people(row, everyone=True), source_type="request_due",
              source_id=row.pk, title=f"{row.label} is due today",
              text=f"{_line(row)}. Due by the end of today, {_when(row.due_on)}.")
    else:
        _tell(row, _people(row, everyone=True), source_type="request_passed",
              source_id=row.pk, title=f"{row.label} is past due",
              text=f"{_line(row)}. It was due by the end of {_when(row.due_on)}.")


def req_clock(req):
    from .services import clock_of

    return clock_of(req.company)


def scan(tenant, now=None) -> int:
    """On `work.tick`, every minute: due today and passed, for every company
    of the practice that has Requests on."""
    from apps.crm.models import Company

    from .models import LoggedRequest

    now = now or timezone.now()
    count = 0
    for company in Company.all_objects.filter(tenant=tenant, requests_enabled=True,
                                              is_client_company=True,
                                              deleted_at__isnull=True):
        cal = req_clock_of_company(company)
        if cal is None:
            continue
        today = clock.today(cal, now)
        # Only what may still be owed: due today and not told so, or past its
        # due day and not told it passed.
        rows = (LoggedRequest.all_objects
                .filter(company=company, confirmed_at__isnull=True, withdrawn_at__isnull=True)
                .filter(Q(due_on=today, due_told_at__isnull=True)
                        | Q(due_on__lt=today, passed_told_at__isnull=True))
                .select_related("company", "type", "tenant"))
        for req in rows:
            count += len(scan_one(req, now, cal))
    return count


def req_clock_of_company(company):
    from .models import BusinessCalendar

    found = BusinessCalendar.all_objects.filter(company=company).first()
    return found.as_clock() if found else None

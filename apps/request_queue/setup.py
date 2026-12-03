"""What `manage.py request_queue <company> on` makes, and what its status
line says. The first run makes the calendar, the type and the scorecard's two
KPIs; a later run changes nothing that exists."""

from __future__ import annotations

from django.contrib.auth import get_user_model
from django.db import transaction

from . import access, presets
from .models import BusinessCalendar, ClosedDay, RequestType


class SetupRefused(ValueError):
    pass


def _page(company, page_name):
    from apps.scorecard.models import ScorecardPage

    pages = list(ScorecardPage.all_objects.filter(scorecard__company=company)
                 .order_by("position", "name")) if page_name is not None else []
    found = [p for p in pages if p.name.strip().lower() == page_name.strip().lower()]
    if not found:
        names = ", ".join(f'"{p.name}"' for p in pages) or "none yet"
        raise SetupRefused(f'The company\'s scorecard has no page named "{page_name}". '
                           f"Its pages: {names}.")
    return found[0]


def switch_on(company, *, type_key, assignee_email, page_name) -> list[str]:
    from apps.tenancy.models import AuditEvent

    preset = presets.TYPES.get(type_key)
    if preset is None:
        raise SetupRefused(f"--type must be one of: {', '.join(sorted(presets.TYPES))}.")
    if not assignee_email:
        raise SetupRefused("--assignee needs the assignee's email address.")
    if not page_name:
        raise SetupRefused("--page needs the name of a page on the company's scorecard.")
    user = get_user_model().objects.filter(email__iexact=assignee_email.strip()).first()
    if user is None or not access.may_be_assigned(company, user.pk):
        raise SetupRefused("The assignee isn't an active user of the company who is more "
                           "than a Viewer.")
    page = _page(company, page_name)
    made = []
    with transaction.atomic():
        cal = BusinessCalendar.all_objects.filter(company=company).first()
        if cal is None:
            first = presets.FIRST_CALENDAR
            BusinessCalendar.all_objects.create(tenant_id=company.tenant_id, company=company,
                                                time_zone=first["time_zone"],
                                                weekdays=list(first["weekdays"]))
            ClosedDay.all_objects.bulk_create([
                ClosedDay(tenant_id=company.tenant_id, company=company, day=day, name=name)
                for day, name in first["closed"]
                if not ClosedDay.all_objects.filter(company=company, day=day).exists()])
            made.append(f"Made the calendar: {first['time_zone']}, Monday to Friday, "
                        f"{len(first['closed'])} closed days.")
        else:
            made.append("The calendar was there already; left as it is.")
        type_ = RequestType.all_objects.filter(company=company, key=type_key).first()
        if type_ is None:
            type_ = RequestType.all_objects.create(
                tenant_id=company.tenant_id, company=company, key=type_key,
                name=preset["name"], deadline_days=preset["deadline_days"],
                assignee=user, words_label=preset["words_label"],
                fields=preset["fields"])
            made.append(f'Made the type "{type_.name}": {type_.deadline_days} business days, '
                        f"assigned to {user.full_name or user.email}.")
        else:
            made.append(f'The type "{type_.name}" was there already; left as it is '
                        "(its deadline and assignee are changed in Requests → Settings).")
        made += kpis(company, type_, page, user)
        was_on = company.requests_enabled
        company.requests_enabled = True
        company.save(update_fields=["requests_enabled"])
        AuditEvent.all_objects.create(
            tenant_id=company.tenant_id, actor=None, verb="requests.switched",
            target_type="company", target_id=company.pk,
            payload={"enabled": True, "by": "manage.py request_queue", "type": type_key,
                     "page": page.name, "was_on": was_on, "made": made})
    return made


def kpis(company, type_, page, owner) -> list[str]:
    """The scorecard's two KPIs, found by their feed (`feeds.ensure_kpis`)."""
    from . import feeds

    return feeds.ensure_kpis(company, type_, page, owner)


def describe(company) -> list[str]:
    lines = []
    cal = BusinessCalendar.all_objects.filter(company=company).first()
    if cal:
        closed = ClosedDay.all_objects.filter(company=company).count()
        lines.append(f"Calendar: {cal.time_zone}, {closed} closed days.")
    for t in RequestType.all_objects.filter(company=company).select_related("assignee"):
        who = (t.assignee.full_name or t.assignee.email) if t.assignee else "nobody"
        lines.append(f'Type "{t.name}": {t.deadline_days} business days, assigned to {who}.')
    return lines

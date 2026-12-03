"""Requests (docs/p18_requests.md): a company's queue of things its owners
asked for, each with a business-day clock that feeds two scorecard KPIs.

Build step 1 is the calendar the clock counts on.

Bryan's practice only, switched on per company by `manage.py request_queue`
(`company.requests_enabled`). Its own object, not a task: kept out of
digests, the activity feed, the value report and the AI apps.
"""

from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.tenancy.models import TenantScopedModel

from . import clock


class BusinessCalendar(TenantScopedModel):
    """A company's business days: a time zone, the working weekdays and (in
    `ClosedDay`) the closed days. No business hours, half days or repeating
    holiday rules."""

    company = models.OneToOneField("crm.Company", on_delete=models.CASCADE, related_name="+")
    time_zone = models.CharField(max_length=64)
    #: The working weekdays, Monday 0 to Sunday 6.
    weekdays = models.JSONField(default=list)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "business_calendar"

    def as_clock(self) -> clock.Calendar:
        days = ClosedDay.all_objects.filter(company_id=self.company_id) \
            .values_list("day", flat=True)
        return clock.Calendar.of(self.time_zone, self.weekdays, days)


class ClosedDay(TenantScopedModel):
    """One named day a company is closed: a plain date."""

    company = models.ForeignKey("crm.Company", on_delete=models.CASCADE, related_name="+")
    day = models.DateField()
    name = models.CharField(max_length=80)

    class Meta(TenantScopedModel.Meta):
        db_table = "closed_day"
        ordering = ["day"]
        constraints = [
            models.UniqueConstraint(fields=["company", "day"], name="closed_day_once_per_day"),
        ]

"""Requests (docs/p18_requests.md): a company's queue of things its owners
asked for, each with a business-day clock that feeds two scorecard KPIs.

Bryan's practice only, switched on per company by `manage.py request_queue`
(`company.requests_enabled`). Its own object, not a task: kept out of
digests, the activity feed, the value report and the AI apps.
"""

from __future__ import annotations

from django.conf import settings
from django.db import models
from django.db.models import Q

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


class RequestType(TenantScopedModel):
    """What kind of request it is, with its deadline, assignee and fields.
    Made from a preset (`presets.TYPES`) by the command; its deadline and
    assignee are the company's to change in settings."""

    company = models.ForeignKey("crm.Company", on_delete=models.CASCADE, related_name="+")
    #: The preset it was made from ("owner_rate_change"): how the command and
    #: the scorecard feed find it again.
    key = models.CharField(max_length=40)
    name = models.CharField(max_length=80)
    #: Whole business days, 0 to `clock.MOST_DEADLINE_DAYS`.
    deadline_days = models.PositiveSmallIntegerField()
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                 on_delete=models.SET_NULL, related_name="+")
    #: The label of the owner's own words ("The request, in the owner's words").
    words_label = models.CharField(max_length=120)
    #: The type's own fields: [{key, label, kind: text|choice, required, choices}].
    fields = models.JSONField(default=list, blank=True)
    archived_at = models.DateTimeField(null=True, blank=True)
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "request_type"
        constraints = [
            models.UniqueConstraint(fields=["company", "key"], name="request_type_one_per_key"),
            models.CheckConstraint(condition=Q(deadline_days__lte=clock.MOST_DEADLINE_DAYS),
                                   name="request_type_deadline_in_range"),
        ]


class ArrivedBy(models.TextChoices):
    EMAIL = "email", "Email"
    CALL = "call", "Call"
    TEXT = "text", "Text"
    OTHER = "other", "Other"


class Step(models.TextChoices):
    IMPLEMENTED = "implemented", "Implemented"
    DECLINED = "declined", "Declined"


class LoggedRequest(TenantScopedModel):
    """One request, numbered per company (R-1, R-2, …). Its deadline is
    worked out when it is logged and stored: editing the calendar later
    doesn't move it; correcting the arrival day works it out again."""

    company = models.ForeignKey("crm.Company", on_delete=models.CASCADE, related_name="+")
    type = models.ForeignKey(RequestType, on_delete=models.PROTECT, related_name="requests")
    number = models.PositiveIntegerField()
    #: The day it reached the company, entered by the person logging it.
    arrived_on = models.DateField()
    arrived_by = models.CharField(max_length=8, choices=ArrivedBy.choices)
    #: The request, in the owner's words.
    words = models.TextField()
    #: The type's own fields, by key.
    values = models.JSONField(default=dict, blank=True)
    assignee = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                 on_delete=models.SET_NULL, related_name="+")
    #: The app's own stamp: never corrected.
    logged_at = models.DateTimeField()
    logged_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                  on_delete=models.SET_NULL, related_name="+")
    deadline_days = models.PositiveSmallIntegerField()
    due_on = models.DateField()
    #: The midnight that ends `due_on`, company time, as it was when worked out.
    due_at = models.DateTimeField()
    #: Step 1: implemented or declined, with its line.
    step = models.CharField(max_length=12, choices=Step.choices, blank=True, default="")
    step_line = models.CharField(max_length=300, blank=True, default="")
    step_at = models.DateTimeField(null=True, blank=True)
    step_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                on_delete=models.SET_NULL, related_name="+")
    #: Step 2: confirmed to the owner. This stops the clock.
    confirmed_at = models.DateTimeField(null=True, blank=True)
    confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                     on_delete=models.SET_NULL, related_name="+")
    withdrawn_at = models.DateTimeField(null=True, blank=True)
    withdrawn_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                     on_delete=models.SET_NULL, related_name="+")
    withdrawn_reason = models.CharField(max_length=300, blank=True, default="")
    #: "This follows an earlier request": the owner came back.
    follows = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL,
                                related_name="followed_by")
    #: Some time or field was changed after the fact (its history says how).
    corrected = models.BooleanField(default=False)
    #: When the "due today" and "passed" notices went: each goes once.
    due_told_at = models.DateTimeField(null=True, blank=True)
    passed_told_at = models.DateTimeField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "logged_request"
        ordering = ["due_at", "number"]
        indexes = [models.Index(fields=["company", "due_on"], name="logged_request_by_due")]
        constraints = [
            models.UniqueConstraint(fields=["company", "number"],
                                    name="logged_request_number_per_company"),
            models.CheckConstraint(condition=Q(confirmed_at__isnull=True) | ~Q(step=""),
                                   name="logged_request_confirmed_after_step"),
            models.CheckConstraint(condition=Q(step="") | Q(step_at__isnull=False),
                                   name="logged_request_step_has_a_time"),
        ]

    @property
    def label(self) -> str:
        return f"R-{self.number}"

    @property
    def is_open(self) -> bool:
        return self.confirmed_at is None and self.withdrawn_at is None


class RequestEvent(TenantScopedModel):
    """Everything that happened to a request, written once and never changed:
    who, when, which field, the old and new values, and why."""

    class Kind(models.TextChoices):
        LOGGED = "logged", "Logged"
        STEP = "step", "Implemented or declined"
        CONFIRMED = "confirmed", "Confirmed to owner"
        REASSIGNED = "reassigned", "Reassigned"
        EDITED = "edited", "Edited"
        CORRECTED = "corrected", "Time corrected"
        WITHDRAWN = "withdrawn", "Withdrawn"

    request = models.ForeignKey(LoggedRequest, on_delete=models.CASCADE, related_name="events")
    kind = models.CharField(max_length=12, choices=Kind.choices)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                              on_delete=models.SET_NULL, related_name="+")
    at = models.DateTimeField()
    field = models.CharField(max_length=40, blank=True, default="")
    old = models.JSONField(null=True, blank=True)
    new = models.JSONField(null=True, blank=True)
    reason = models.CharField(max_length=300, blank=True, default="")

    class Meta(TenantScopedModel.Meta):
        db_table = "request_event"
        ordering = ["at", "created_at"]

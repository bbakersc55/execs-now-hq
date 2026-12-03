"""P18 Requests, build step 1: the calendar a company's clock counts on
(docs/p18_requests.md, "The clock"). Every date is fixed: nothing here reads
the server's clock."""

from __future__ import annotations

from datetime import date

import pytest
from django.db import IntegrityError, transaction

from apps.request_queue import clock
from apps.request_queue.models import BusinessCalendar, ClosedDay

from .factories import ClientCompanyFactory, RequestCalendarFactory, RequestClosedDayFactory

pytestmark = pytest.mark.django_db


def test_a_companys_clock_counts_only_its_own_closed_days(tenant_a):
    cal = RequestCalendarFactory(tenant=tenant_a)
    RequestClosedDayFactory(tenant=tenant_a, company=cal.company, day=date(2026, 12, 25),
                            name="Christmas Day")
    other = ClientCompanyFactory(tenant=tenant_a)
    RequestClosedDayFactory(tenant=tenant_a, company=other, day=date(2026, 12, 28),
                            name="Another company's day")
    counted = cal.as_clock()
    assert not counted.is_business_day(date(2026, 12, 25))
    assert counted.is_business_day(date(2026, 12, 28))
    assert not counted.is_business_day(date(2026, 12, 26))               # Saturday
    # Thursday the 24th is open here: Friday is closed, so Monday and Tuesday.
    assert clock.due_day(counted, date(2026, 12, 24), 2) == date(2026, 12, 29)


def test_the_working_weekdays_are_the_calendars_own(tenant_a):
    cal = RequestCalendarFactory(tenant=tenant_a, weekdays=[0, 1, 2, 3])  # Monday to Thursday
    counted = cal.as_clock()
    assert not counted.is_business_day(date(2027, 2, 5))                  # a Friday
    assert clock.due_day(counted, date(2027, 2, 3), 2) == date(2027, 2, 8)


def test_a_day_is_closed_once_per_company(tenant_a):
    closed = RequestClosedDayFactory(tenant=tenant_a, day=date(2027, 1, 1))
    with pytest.raises(IntegrityError), transaction.atomic():
        ClosedDay.all_objects.create(tenant=tenant_a, company=closed.company,
                                     day=date(2027, 1, 1), name="Again")
    other = ClientCompanyFactory(tenant=tenant_a)
    ClosedDay.all_objects.create(tenant=tenant_a, company=other, day=date(2027, 1, 1),
                                 name="New Year's Day")


def test_a_company_has_one_calendar(tenant_a):
    cal = RequestCalendarFactory(tenant=tenant_a)
    with pytest.raises(IntegrityError), transaction.atomic():
        BusinessCalendar.all_objects.create(tenant=tenant_a, company=cal.company,
                                            time_zone="America/Denver", weekdays=[0])

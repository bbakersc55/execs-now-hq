"""P18 Requests, build step 1: the clock, with no database
(docs/p18_requests.md, "The clock" and "Tests").

Every date here is fixed: nothing reads the server's clock, so the evening
and month-turn hours can't change a result.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pytest

from apps.request_queue import clock, presets

DENVER = ZoneInfo("America/Denver")
SKYRUN = clock.Calendar.of("America/Denver", range(5),
                           [day for day, _ in presets.FIRST_CALENDAR["closed"]])


def utc(*args) -> datetime:
    return datetime(*args, tzinfo=timezone.utc)


def denver(*args) -> datetime:
    return datetime(*args, tzinfo=DENVER)


# ------------------------------------------------------------ the preset

def test_the_closed_days_are_the_named_holidays_on_their_observed_weekdays():
    named = {day: name for day, name in presets.FIRST_CALENDAR["closed"]}
    expected = {
        date(2026, 12, 24): ("Christmas Eve", "Thursday"),
        date(2026, 12, 25): ("Christmas Day", "Friday"),
        date(2026, 12, 31): ("New Year's Eve", "Thursday"),
        date(2027, 1, 1): ("New Year's Day", "Friday"),
        date(2027, 5, 31): ("Memorial Day", "Monday"),
        date(2027, 7, 5): ("Independence Day (observed)", "Monday"),
        date(2027, 9, 6): ("Labor Day", "Monday"),
        date(2027, 11, 25): ("Thanksgiving", "Thursday"),
        date(2027, 11, 26): ("Black Friday", "Friday"),
        date(2027, 12, 24): ("Christmas Eve (Christmas Day observed)", "Friday"),
        date(2027, 12, 31): ("New Year's Eve (New Year's Day observed)", "Friday"),
    }
    assert set(named) == set(expected)
    for day, (name, weekday) in expected.items():
        assert named[day] == name
        assert clock.WEEKDAY_NAMES[day.weekday()] == weekday
        assert not SKYRUN.is_business_day(day)
    assert presets.FIRST_CALENDAR["time_zone"] == "America/Denver"
    assert list(presets.FIRST_CALENDAR["weekdays"]) == [0, 1, 2, 3, 4]


def test_the_holidays_fall_where_their_rules_put_them():
    """Memorial Day is May's last Monday, Labor Day September's first,
    Thanksgiving November's fourth Thursday; July 4 and December 25, 2027 and
    January 1, 2028 fall on weekends, so the weekday before or after is off."""
    assert date(2027, 5, 31).weekday() == 0 and (date(2027, 5, 31) + timedelta(7)).month == 6
    assert date(2027, 9, 6).weekday() == 0 and (date(2027, 9, 6) - timedelta(7)).month == 8
    thursdays = [d for d in (date(2027, 11, 1) + timedelta(n) for n in range(30))
                 if d.weekday() == 3]
    assert thursdays[3] == date(2027, 11, 25)
    assert date(2027, 7, 4).weekday() == 6
    assert date(2027, 12, 25).weekday() == 5
    assert date(2028, 1, 1).weekday() == 5


# ------------------------------------------------------------ due days

@pytest.mark.parametrize("arrived, due", [
    (date(2027, 2, 1), date(2027, 2, 3)),          # Monday -> Wednesday
    (date(2027, 2, 4), date(2027, 2, 8)),          # Thursday -> Monday
    (date(2027, 2, 5), date(2027, 2, 9)),          # Friday -> Tuesday
    (date(2027, 2, 6), date(2027, 2, 9)),          # Saturday -> Tuesday
    (date(2027, 2, 7), date(2027, 2, 9)),          # Sunday -> Tuesday
    (date(2026, 12, 24), date(2026, 12, 29)),      # Christmas Eve and Day closed
    (date(2026, 12, 30), date(2027, 1, 5)),        # New Year's Eve and Day closed
    (date(2026, 12, 23), date(2026, 12, 29)),
    (date(2026, 12, 21), date(2026, 12, 23)),
    (date(2027, 5, 27), date(2027, 6, 1)),         # Memorial Day
    (date(2027, 7, 1), date(2027, 7, 6)),          # Independence Day, observed
    (date(2027, 9, 3), date(2027, 9, 8)),          # Labor Day
    (date(2027, 11, 24), date(2027, 11, 30)),      # Thanksgiving and Black Friday
    (date(2027, 12, 23), date(2027, 12, 28)),      # Christmas Day observed
    (date(2027, 12, 30), date(2028, 1, 4)),        # New Year's Day observed
])
def test_due_two_business_days_after_it_arrived(arrived, due):
    assert clock.due_day(SKYRUN, arrived, 2) == due


@pytest.mark.parametrize("closed", [day for day, _ in presets.FIRST_CALENDAR["closed"]])
def test_no_request_is_ever_due_on_a_closed_day(closed):
    for back in range(0, 8):
        for deadline in range(0, 4):
            assert clock.due_day(SKYRUN, closed - timedelta(days=back), deadline) != closed


def test_a_deadline_of_zero_is_the_same_or_the_next_business_day():
    assert clock.due_day(SKYRUN, date(2027, 2, 3), 0) == date(2027, 2, 3)       # Wednesday
    assert clock.due_day(SKYRUN, date(2027, 2, 6), 0) == date(2027, 2, 8)       # Saturday
    assert clock.due_day(SKYRUN, date(2026, 12, 24), 0) == date(2026, 12, 28)   # closed


def test_a_deadline_out_of_range_is_refused():
    with pytest.raises(ValueError):
        clock.due_day(SKYRUN, date(2027, 2, 3), -1)
    with pytest.raises(ValueError):
        clock.due_day(SKYRUN, date(2027, 2, 3), clock.MOST_DEADLINE_DAYS + 1)


def test_a_calendar_with_no_working_day_gives_up_rather_than_looping():
    never = clock.Calendar.of("America/Denver", [])
    with pytest.raises(clock.NoBusinessDay):
        clock.due_day(never, date(2027, 2, 3), 1)


# ------------------------------------------------------------ midnight, company time

def test_due_means_the_midnight_that_ends_the_due_day_in_denver():
    assert clock.end_of(SKYRUN, date(2027, 2, 3)) == utc(2027, 2, 4, 7)          # MST
    assert clock.end_of(SKYRUN, date(2027, 6, 2)) == utc(2027, 6, 3, 6)          # MDT


def test_midnight_across_the_november_1_2026_change():
    # Saturday October 31 ends at midnight MDT; Sunday November 1 at midnight MST.
    assert clock.end_of(SKYRUN, date(2026, 10, 31)) == utc(2026, 11, 1, 6)
    assert clock.end_of(SKYRUN, date(2026, 11, 1)) == utc(2026, 11, 2, 7)
    assert clock.end_of(SKYRUN, date(2026, 11, 1)) - clock.end_of(SKYRUN, date(2026, 10, 31)) \
        == timedelta(hours=25)
    assert clock.at_hour(SKYRUN, date(2026, 11, 2), 8) == utc(2026, 11, 2, 15)


def test_midnight_across_the_march_14_2027_change():
    assert clock.end_of(SKYRUN, date(2027, 3, 13)) == utc(2027, 3, 14, 7)
    assert clock.end_of(SKYRUN, date(2027, 3, 14)) == utc(2027, 3, 15, 6)
    assert clock.end_of(SKYRUN, date(2027, 3, 14)) - clock.end_of(SKYRUN, date(2027, 3, 13)) \
        == timedelta(hours=23)
    assert clock.at_hour(SKYRUN, date(2027, 3, 15), 8) == utc(2027, 3, 15, 14)


def test_today_is_the_companys_date_at_6_pm_in_denver():
    six_pm = denver(2027, 2, 3, 18)
    assert six_pm.astimezone(timezone.utc).date() == date(2027, 2, 4)
    assert clock.today(SKYRUN, six_pm) == date(2027, 2, 3)
    assert clock.today(SKYRUN, utc(2027, 2, 4, 6, 59)) == date(2027, 2, 3)
    assert clock.today(SKYRUN, utc(2027, 2, 4, 7, 0)) == date(2027, 2, 4)


def test_a_naive_time_is_refused():
    with pytest.raises(ValueError):
        clock.today(SKYRUN, datetime(2027, 2, 3, 12))


# ------------------------------------------------------------ logged later

@pytest.mark.parametrize("arrived, logged, later", [
    (date(2027, 2, 6), date(2027, 2, 8), 0),       # Saturday, logged Monday
    (date(2027, 2, 5), date(2027, 2, 8), 1),       # Friday, logged Monday
    (date(2027, 2, 5), date(2027, 2, 6), 0),       # Friday, logged Saturday
    (date(2027, 2, 3), date(2027, 2, 3), 0),       # the same day
    (date(2027, 2, 1), date(2027, 2, 4), 3),
    (date(2026, 12, 24), date(2026, 12, 28), 0),   # arrived closed, logged next business day
    (date(2026, 12, 23), date(2026, 12, 28), 1),   # over Christmas Eve and Day
])
def test_logged_n_business_days_after_it_arrived(arrived, logged, later):
    assert clock.logged_later(SKYRUN, arrived, logged) == later


# ------------------------------------------------------------ how late

def _standing(due, now, confirmed_at=None):
    return clock.standing(SKYRUN, due, due_at=clock.end_of(SKYRUN, due), now=now,
                          confirmed_at=confirmed_at)


def test_how_late_while_open():
    due = date(2027, 2, 3)                                         # Wednesday
    assert _standing(due, denver(2027, 2, 1, 9)).words == "due in 2 business days"
    assert _standing(due, denver(2027, 2, 2, 9)).words == "due in 1 business day"
    assert _standing(due, denver(2027, 2, 3, 23, 59)).words == "due today"
    late = _standing(due, denver(2027, 2, 4, 0, 0))
    assert late.words == "1 business day late" and late.is_past_due
    assert _standing(due, denver(2027, 2, 5, 9)).words == "2 business days late"
    # Over the weekend it stays 2; Monday makes 3.
    assert _standing(due, denver(2027, 2, 7, 9)).words == "2 business days late"
    assert _standing(due, denver(2027, 2, 8, 9)).words == "3 business days late"


def test_late_on_a_closed_day_right_after_the_due_day_is_plain_late():
    due = date(2027, 2, 5)                                         # Friday
    standing = _standing(due, denver(2027, 2, 6, 9))
    assert (standing.state, standing.days, standing.words) == ("late", 0, "late")
    assert standing.is_past_due


def test_how_late_once_confirmed():
    due = date(2027, 2, 3)
    assert _standing(due, denver(2027, 2, 9), denver(2027, 2, 3, 23, 59, 59)).words == "on time"
    one = _standing(due, denver(2027, 2, 9), denver(2027, 2, 4, 0, 0))
    assert (one.state, one.words) == ("confirmed_late", "1 business day late")
    assert not one.is_past_due
    assert _standing(due, denver(2027, 2, 9), denver(2027, 2, 8, 10)).words \
        == "3 business days late"


def test_a_stored_deadline_does_not_move_with_the_calendar():
    """The deadline is fixed when logged: a request's own end of day is kept,
    so a different time zone later doesn't change on time or late."""
    due = date(2027, 2, 3)
    stored = clock.end_of(SKYRUN, due)                             # 07:00 UTC Feb 4
    eastern = clock.Calendar.of("America/New_York", range(5))
    standing = clock.standing(eastern, due, due_at=stored, now=utc(2027, 2, 4, 6, 30))
    assert not standing.is_past_due
    assert clock.standing(eastern, due, due_at=stored, now=utc(2027, 2, 4, 7)).is_past_due

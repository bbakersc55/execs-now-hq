"""A request's clock (docs/p18_requests.md, "The clock").

Pure functions over a company's calendar: no database, no settings, no
server clock. A calendar is a time zone, the working weekdays and the closed
days, each closed day a plain date (no repeating holiday rules).

- A request is due at the end of the Nth business day after the day it
  arrived; with a deadline of 0, the day it arrived if that is a business day,
  otherwise the next one.
- "End of the day" is midnight in the company's time zone. On time means
  confirmed before then.
- "Today" is always the company's date, never the server's (UTC): at 6 PM in
  Denver the server's date is already tomorrow.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo

#: Monday is 0, as `date.weekday()` counts.
WEEKDAY_NAMES = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday",
                 "Sunday")
#: The longest deadline a type may have, in business days.
MOST_DEADLINE_DAYS = 30
#: How far the clock looks for a business day before it gives up: a calendar
#: closed for this long is a mistake, not a calendar.
MOST_DAYS_SEARCHED = 400


class NoBusinessDay(ValueError):
    """The calendar has no business day within reach."""


@dataclass(frozen=True)
class Calendar:
    tz: ZoneInfo
    weekdays: frozenset
    closed: frozenset = frozenset()

    @classmethod
    def of(cls, time_zone: str, weekdays, closed=()) -> "Calendar":
        return cls(ZoneInfo(time_zone), frozenset(int(d) for d in weekdays),
                   frozenset(closed))

    def is_business_day(self, day: date) -> bool:
        return day.weekday() in self.weekdays and day not in self.closed


def date_of(cal: Calendar, moment: datetime) -> date:
    """The company's date at `moment` (an aware datetime)."""
    if moment.tzinfo is None:
        raise ValueError("The clock needs an aware datetime.")
    return moment.astimezone(cal.tz).date()


def today(cal: Calendar, now: datetime) -> date:
    return date_of(cal, now)


def next_business_day(cal: Calendar, day: date) -> date:
    """The first business day after `day`."""
    for n in range(1, MOST_DAYS_SEARCHED + 1):
        candidate = day + timedelta(days=n)
        if cal.is_business_day(candidate):
            return candidate
    raise NoBusinessDay(f"No business day in the {MOST_DAYS_SEARCHED} days after {day}.")


def on_or_after(cal: Calendar, day: date) -> date:
    """`day` if it is a business day, otherwise the next one."""
    return day if cal.is_business_day(day) else next_business_day(cal, day)


def due_day(cal: Calendar, arrived: date, deadline: int) -> date:
    """The day a request is due by the end of."""
    if not 0 <= deadline <= MOST_DEADLINE_DAYS:
        raise ValueError(f"A deadline is 0 to {MOST_DEADLINE_DAYS} business days.")
    if deadline == 0:
        return on_or_after(cal, arrived)
    day = arrived
    for _ in range(deadline):
        day = next_business_day(cal, day)
    return day


def end_of(cal: Calendar, day: date) -> datetime:
    """The midnight that ends `day` in the company's time zone, in UTC.
    Midnight is never skipped or repeated by a daylight-saving change in the
    zones in use (they change at 2 AM), so this is exact. UTC, so that times
    compare and subtract as instants whatever zone they were made in."""
    return datetime.combine(day + timedelta(days=1), time(0), tzinfo=cal.tz) \
        .astimezone(timezone.utc)


def at_hour(cal: Calendar, day: date, hour: int) -> datetime:
    """`hour`:00 on `day`, company time, in UTC."""
    return datetime.combine(day, time(hour), tzinfo=cal.tz).astimezone(timezone.utc)


def business_days_between(cal: Calendar, start: date, end: date) -> int:
    """The business days after `start`, up to and including `end`."""
    count = 0
    day = start
    while day < end:
        day += timedelta(days=1)
        if cal.is_business_day(day):
            count += 1
    return count


def logged_later(cal: Calendar, arrived: date, logged_on: date) -> int:
    """How many business days after it arrived a request was logged: 0 unless
    it was logged on a later business day. One that arrives on a closed day
    counts from the next business day, so Saturday's, logged Monday, is 0 and
    Friday's, logged Monday, is 1."""
    return business_days_between(cal, on_or_after(cal, arrived), logged_on)


def plural(count: int, word: str) -> str:
    return f"{count} {word}" if count == 1 else f"{count} {word}s"


@dataclass(frozen=True)
class Standing:
    """Where a request stands against its deadline."""

    #: due_in | due_today | late (open and past due) | on_time | confirmed_late
    state: str
    #: Business days until it is due (due_in), or late by (late, confirmed_late).
    days: int
    words: str

    @property
    def is_past_due(self) -> bool:
        return self.state == "late"


def standing(cal: Calendar, due: date, *, due_at: datetime, now: datetime,
             confirmed_at: datetime | None = None) -> Standing:
    """How late, in the spec's words. While open: "due today", "due in 1
    business day" or "2 business days late". Once confirmed: "on time" or
    "1 business day late". A business day late is a business day after the
    due day, up to and including the day it was confirmed (or today, while
    open). Late by less than a business day (still open, or confirmed, on a
    closed day right after the due day) is plain "late".

    `due_at` is the stored end of the due day: the deadline is fixed when the
    request is logged, so a later change of time zone doesn't move it."""
    if confirmed_at is not None:
        if confirmed_at < due_at:
            return Standing("on_time", 0, "on time")
        days = business_days_between(cal, due, date_of(cal, confirmed_at))
        return Standing("confirmed_late", days,
                        f"{plural(days, 'business day')} late" if days else "late")
    if now < due_at:
        on = date_of(cal, now)
        if on >= due:
            return Standing("due_today", 0, "due today")
        days = business_days_between(cal, on, due)
        return Standing("due_in", days, f"due in {plural(days, 'business day')}")
    days = business_days_between(cal, due, date_of(cal, now))
    return Standing("late", days, f"{plural(days, 'business day')} late" if days else "late")

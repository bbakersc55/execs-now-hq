"""What `manage.py request_queue <company> on` makes the first time
(docs/p18_requests.md, "The first type" and "The command").

Requests are Bryan's practice's alone, switched on for SkyRun Park City; so
the one calendar preset is SkyRun's. After the first run every value here is
the company's own, changed in Requests → Settings: the command never writes
them again.
"""

from __future__ import annotations

from datetime import date

#: How a request reached the company.
ARRIVED_BY = (("email", "Email"), ("call", "Call"), ("text", "Text"), ("other", "Other"))

#: The request types the command can make, by the key it is given.
TYPES = {
    "owner_rate_change": {
        "name": "Owner rate change",
        "deadline_days": 2,
        "words_label": "The request, in the owner's words",
        # The type's own fields, in the order the form shows them. "Homeowner"
        # and "unit" are what the queue's search and the emails use.
        "fields": [
            {"key": "homeowner", "label": "Homeowner", "kind": "text", "required": True},
            {"key": "unit", "label": "Unit", "kind": "text", "required": True},
            {"key": "number_means", "label": "What the owner's number means",
             "kind": "choice", "required": True,
             "choices": ["Net to the owner",
                         "The guest-facing price, including channel fees"]},
        ],
        # The scorecard's two KPIs (docs/p18_requests.md, "Scorecard").
        "kpi_names": {"on_time": "Owner rate requests confirmed on time",
                      "past_due": "Owner rate requests past due"},
    },
}

#: The company's calendar the first time (Bryan, 2026-12-02): Monday to
#: Friday in Denver, closed on these named holidays on their observed dates.
#: Plain dates, no repeating rules; Bryan adds 2028 in settings.
FIRST_CALENDAR = {
    "time_zone": "America/Denver",
    "weekdays": (0, 1, 2, 3, 4),
    "closed": (
        (date(2026, 12, 24), "Christmas Eve"),
        (date(2026, 12, 25), "Christmas Day"),
        (date(2026, 12, 31), "New Year's Eve"),
        (date(2027, 1, 1), "New Year's Day"),
        (date(2027, 5, 31), "Memorial Day"),
        (date(2027, 7, 5), "Independence Day (observed)"),
        (date(2027, 9, 6), "Labor Day"),
        (date(2027, 11, 25), "Thanksgiving"),
        (date(2027, 11, 26), "Black Friday"),
        (date(2027, 12, 24), "Christmas Eve (Christmas Day observed)"),
        (date(2027, 12, 31), "New Year's Eve (New Year's Day observed)"),
    ),
}

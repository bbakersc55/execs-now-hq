"""The KPI scorecard (M5, `docs/p6_m5_kpi_scorecard.md`), part 1: by hand.

One scorecard per client company (decision 1), split into pages the practice
names, each with an audience. A KPI is a definition; its numbers are readings,
one per period (one per person per period on a per-person KPI). Saving a
reading again replaces its value and keeps every value it has held in
`KpiReadingChange`, with who and when. Nothing here is ever deleted by the
app: a page or a KPI is archived and its readings kept.

Audiences reuse the levels and teams of the company's Teams card (P7): who
sees what is worked out from them when asked (`access.py`), never copied, so a
change on the Teams card shows on the scorecard at once.

A reading is a decimal in the KPI's own unit, as it was typed: a percent as
82, not 0.82; money in dollars; a duration in the KPI's hours or minutes.
"""

from __future__ import annotations

from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.tenancy.models import TenantScopedModel


class Scorecard(TenantScopedModel):
    """A client company's one scorecard. Made with its first page."""

    class WeekStart(models.TextChoices):
        MONDAY = "monday", "Monday to Sunday"
        SUNDAY = "sunday", "Sunday to Saturday"

    company = models.OneToOneField("crm.Company", on_delete=models.CASCADE,
                                   related_name="scorecard")
    #: Decided after the mock-up: a setting per company, Monday by default.
    week_start = models.CharField(max_length=6, choices=WeekStart.choices,
                                  default=WeekStart.MONDAY, db_default=WeekStart.MONDAY)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "scorecard"


class Audience(models.TextChoices):
    """Decision 6. Practice users always see everything."""

    EVERYONE = "everyone", "Everyone at the company"
    LEADERSHIP = "leadership", "Senior leadership and up"
    TEAM = "team", "One team"
    EACH_PERSON = "each_person", "Each person sees their own"
    #: The practice's own scorecard only: the practice owner alone.
    OWNER = "owner", "The practice owner only"


class ScorecardPage(TenantScopedModel):
    """A named page of the scorecard ("Weekly scorecard", "Sales") with its
    audience. A team audience whose team is archived reads as senior
    leadership and up: it narrows, never widens."""

    scorecard = models.ForeignKey(Scorecard, on_delete=models.CASCADE, related_name="pages")
    name = models.CharField(max_length=80)
    position = models.PositiveSmallIntegerField(default=0, db_default=0)
    audience = models.CharField(max_length=12, choices=Audience.choices,
                                default=Audience.EVERYONE, db_default=Audience.EVERYONE)
    team = models.ForeignKey("work.ClientTeam", null=True, blank=True,
                             on_delete=models.SET_NULL, related_name="+")
    archived_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "scorecard_page"
        ordering = ["position", "created_at"]
        constraints = [
            models.CheckConstraint(condition=Q(audience="team") | Q(team__isnull=True),
                                   name="scorecard_page_team_only_for_a_team_audience"),
        ]


class Kpi(TenantScopedModel):
    """One KPI's definition (spec, "A KPI")."""

    class Kind(models.TextChoices):
        NUMBER = "number", "Number"
        PERCENT = "percent", "Percent"
        MONEY = "money", "Money"
        COUNT = "count", "Count"
        DURATION = "duration", "Duration"
        RATING = "rating", "Rating"

    class Direction(models.TextChoices):
        HIGHER = "higher", "Higher is better"
        LOWER = "lower", "Lower is better"
        RANGE = "range", "Within a range"

    class Cadence(models.TextChoices):
        DAILY = "daily", "Daily"
        WEEKLY = "weekly", "Weekly"
        MONTHLY = "monthly", "Monthly"
        QUARTERLY = "quarterly", "Quarterly"

    class Rollup(models.TextChoices):
        SUM = "sum", "Sum"
        AVERAGE = "average", "Average"
        LAST = "last", "Last"

    class Tile(models.TextChoices):
        NUMBER_TREND = "number_trend", "Number with trend"
        GAUGE = "gauge", "Gauge"
        PROGRESS = "progress", "Progress"
        BARS = "bars", "Bars by period"
        LINE = "line", "Line"
        STATUS = "status", "Status"
        LEADERBOARD = "leaderboard", "Leaderboard"
        MY_ROW = "my_row", "My row"

    class KpiAudience(models.TextChoices):
        """A KPI narrows its page's audience, never widens it."""

        PAGE = "page", "Same as its page"
        LEADERSHIP = "leadership", "Senior leadership and up"
        TEAM = "team", "One team"
        EACH_PERSON = "each_person", "Each person sees their own"
        OWNER = "owner", "The practice owner only"

    class DurationUnit(models.TextChoices):
        DAYS = "days", "Days"
        HOURS = "hours", "Hours"
        MINUTES = "minutes", "Minutes"

    class PersonTotal(models.TextChoices):
        SUM = "sum", "Sum"
        AVERAGE = "average", "Average"

    class Component(models.TextChoices):
        """The Six Key Components of the strategy session."""

        VISION = "vision", "Vision"
        PEOPLE = "people", "People"
        DATA = "data", "Data"
        ISSUES = "issues", "Issues"
        PROCESS = "process", "Process"
        TRACTION = "traction", "Traction"

    class Feed(models.TextChoices):
        HAND = "hand", "By hand"
        SHEET = "sheet", "Google Sheet"
        TRACK = "track", "Track PMS"
        APP = "app", "From this app"
        HUBSPOT = "hubspot", "HubSpot"
        BESTY = "besty", "Besty"
        #: Google reviews, from the company's Business Profile (2026-11-04).
        REVIEWS = "reviews", "Google reviews"
        #: P13: the connector rails.
        WEBHOOK = "webhook", "Webhook"
        MCP = "mcp", "Any MCP server"
        API = "api", "Any API"

    class Formula(models.TextChoices):
        """A computed KPI, one step only (spec, "Computed KPIs"): two other
        KPIs of the same scorecard and cadence, never themselves computed."""

        SUM = "sum", "Sum"
        DIFFERENCE = "difference", "Difference"
        RATIO = "ratio", "Ratio"
        AVERAGE = "average", "Average"

    class Priority(models.TextChoices):
        """Bryan, 2026-11-18: a page shows its Top KPIs first, then Medium,
        then Low, each group in the KPIs' own order."""

        TOP = "top", "Top priority"
        MEDIUM = "medium", "Medium"
        LOW = "low", "Low"

    scorecard = models.ForeignKey(Scorecard, on_delete=models.CASCADE, related_name="kpis")
    page = models.ForeignKey(ScorecardPage, on_delete=models.PROTECT, related_name="kpis")
    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=10, choices=Kind.choices)
    direction = models.CharField(max_length=8, choices=Direction.choices,
                                 default=Direction.HIGHER, db_default=Direction.HIGHER)
    cadence = models.CharField(max_length=10, choices=Cadence.choices,
                               default=Cadence.WEEKLY, db_default=Cadence.WEEKLY)
    rollup = models.CharField(max_length=8, choices=Rollup.choices,
                              default=Rollup.SUM, db_default=Rollup.SUM)
    #: The fixed target; a seasonal KPI's month targets (`KpiMonthTarget`)
    #: take its place in the months they name.
    target_value = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    range_low = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    range_high = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    #: Decision 5: within this many percent short is Behind, worse is Off track.
    behind_band_pct = models.DecimalField(max_digits=5, decimal_places=2,
                                          default=10, db_default=10)
    duration_unit = models.CharField(max_length=8, choices=DurationUnit.choices,
                                     blank=True, default="", db_default="")
    rating_scale = models.PositiveSmallIntegerField(null=True, blank=True)
    #: Who is asked for the number when a period closes: a portal user of the
    #: company or someone at the practice.
    reading_owner = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                      on_delete=models.SET_NULL, related_name="+")
    per_person = models.BooleanField(default=False, db_default=False)
    person_total = models.CharField(max_length=8, choices=PersonTotal.choices,
                                    default=PersonTotal.SUM, db_default=PersonTotal.SUM)
    #: Decision 9: off by default.
    leaderboard = models.BooleanField(default=False, db_default=False)
    feed = models.CharField(max_length=12, choices=Feed.choices,
                            default=Feed.HAND, db_default=Feed.HAND)
    tile = models.CharField(max_length=14, choices=Tile.choices,
                            default=Tile.NUMBER_TREND, db_default=Tile.NUMBER_TREND)
    audience = models.CharField(max_length=12, choices=KpiAudience.choices,
                                default=KpiAudience.PAGE, db_default=KpiAudience.PAGE)
    audience_team = models.ForeignKey("work.ClientTeam", null=True, blank=True,
                                      on_delete=models.SET_NULL, related_name="+")
    note = models.CharField(max_length=200, blank=True, default="", db_default="")
    strategy_component = models.CharField(max_length=10, choices=Component.choices,
                                          blank=True, default="", db_default="")
    #: Blank for a KPI with readings of its own; otherwise its value in each
    #: period is worked out from `source_a` and `source_b` and nobody enters it.
    formula = models.CharField(max_length=10, choices=Formula.choices, blank=True,
                               default="", db_default="")
    source_a = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT,
                                 related_name="+")
    source_b = models.ForeignKey("self", null=True, blank=True, on_delete=models.PROTECT,
                                 related_name="+")
    #: What of each source a computed KPI uses (`refs.py`): unset is the
    #: source's own readings; {"kind": "target"} its target; a feed reference
    #: (a sheet column or cell, a Track or HubSpot field) a number its feed
    #: reads beside the reading, so "Contacts ÷ its target" needs no middle KPI.
    operand_a = models.JSONField(null=True, blank=True)
    operand_b = models.JSONField(null=True, blank=True)
    #: A live target (`refs.py`): another KPI's latest reading, or a column,
    #: cell or field of this KPI's own feed. Unset, the target is typed (or per
    #: month) as before; set, it takes their place and the bands judge by it.
    target_live = models.JSONField(null=True, blank=True)
    #: "Helper: not shown as a tile": a value that only feeds a target or a
    #: formula. Entered and fed as any KPI; never drawn on the page.
    helper = models.BooleanField(default=False, db_default=False)
    #: Where it shows on its page: Top first (2026-11-18). Every KPI made
    #: before then is Medium.
    priority = models.CharField(max_length=6, choices=Priority.choices,
                                default=Priority.MEDIUM, db_default=Priority.MEDIUM)
    position = models.PositiveSmallIntegerField(default=0, db_default=0)
    archived_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    #: The order of the groups on a page.
    PRIORITY_RANK = {"top": 0, "medium": 1, "low": 2}

    @property
    def is_computed(self) -> bool:
        return bool(self.formula)

    @property
    def priority_rank(self) -> int:
        return self.PRIORITY_RANK.get(self.priority, 1)

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi"
        ordering = ["position", "created_at"]
        constraints = [
            models.CheckConstraint(
                condition=Q(audience="team") | Q(audience_team__isnull=True),
                name="kpi_team_only_for_a_team_audience"),
            models.CheckConstraint(
                condition=Q(behind_band_pct__gte=0) & Q(behind_band_pct__lte=100),
                name="kpi_behind_band_is_a_percent"),
            models.CheckConstraint(
                condition=(Q(formula="") & Q(source_a__isnull=True) & Q(source_b__isnull=True))
                | (~Q(formula="") & Q(source_a__isnull=False) & Q(source_b__isnull=False)
                   & Q(per_person=False)),
                name="kpi_computed_has_two_sources"),
            models.CheckConstraint(
                condition=~Q(direction="range")
                | (Q(range_low__isnull=False) & Q(range_high__isnull=False)
                   & Q(range_low__lte=models.F("range_high"))),
                name="kpi_range_has_low_and_high"),
        ]

    def __str__(self):
        return self.name


class KpiFeedValue(TenantScopedModel):
    """A number a KPI's feed reads beside its reading, one per period: the
    column, cell or field a live target or a computed KPI's operand names
    (`refs.key_of`). Written by the feed runs only; never by hand."""

    kpi = models.ForeignKey("Kpi", on_delete=models.CASCADE, related_name="feed_values")
    key = models.CharField(max_length=240)
    period_start = models.DateField()
    value = models.DecimalField(max_digits=16, decimal_places=4)
    read_at = models.DateTimeField()

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_feed_value"
        constraints = [
            models.UniqueConstraint(fields=["kpi", "key", "period_start"],
                                    name="kpi_feed_value_one_per_period"),
        ]


class KpiMonthTarget(TenantScopedModel):
    """A seasonal KPI's target for one calendar month (decided after the
    mock-up: in part 1). A month with none uses the KPI's fixed target."""

    kpi = models.ForeignKey(Kpi, on_delete=models.CASCADE, related_name="month_targets")
    month = models.PositiveSmallIntegerField()
    value = models.DecimalField(max_digits=16, decimal_places=4)

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_month_target"
        constraints = [
            models.UniqueConstraint(fields=["kpi", "month"], name="kpi_month_target_once"),
            models.CheckConstraint(condition=Q(month__gte=1) & Q(month__lte=12),
                                   name="kpi_month_target_month_1_to_12"),
        ]


class KpiPerson(TenantScopedModel):
    """A person a per-person KPI tracks: a portal user of the company."""

    kpi = models.ForeignKey(Kpi, on_delete=models.CASCADE, related_name="people")
    membership = models.ForeignKey("tenancy.Membership", on_delete=models.CASCADE,
                                   related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_person"
        constraints = [
            models.UniqueConstraint(fields=["kpi", "membership"], name="kpi_person_once"),
        ]


class KpiReading(TenantScopedModel):
    """One period's value of a KPI, or of one person on a per-person KPI.
    `period_start` is the first day of the KPI's period (the company's week
    start for a weekly one)."""

    class Source(models.TextChoices):
        HAND = "hand", "By hand"
        SHEET = "sheet", "Google Sheet"
        TRACK = "track", "Track PMS"
        APP = "app", "From this app"
        HUBSPOT = "hubspot", "HubSpot"
        BESTY = "besty", "Besty"
        REVIEWS = "reviews", "Google reviews"
        #: P7: entered by a person's AI app over MCP.
        AI = "ai", "Entered by AI"
        #: P12: a tool run's computed value, sent by a person.
        TOOL = "tool", "From a tool"
        #: P13: the connector rails.
        WEBHOOK = "webhook", "From a webhook"
        MCP = "mcp", "From an MCP server"
        API = "api", "From an API"

    kpi = models.ForeignKey(Kpi, on_delete=models.CASCADE, related_name="readings")
    period_start = models.DateField()
    membership = models.ForeignKey("tenancy.Membership", null=True, blank=True,
                                   on_delete=models.CASCADE, related_name="+")
    value = models.DecimalField(max_digits=16, decimal_places=4)
    source = models.CharField(max_length=12, choices=Source.choices,
                              default=Source.HAND, db_default=Source.HAND)
    entered_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")
    entered_at = models.DateTimeField()
    #: How many times the value has been replaced: a tile marks it "edited".
    times_changed = models.PositiveSmallIntegerField(default=0, db_default=0)
    #: A feed's reading of a period still open ("so far"), replaced at each
    #: refresh. Once the period closes the last value read is the final one
    #: and this is cleared (`feeds.finalise`); typing over it clears it too.
    provisional = models.BooleanField(default=False, db_default=False)
    #: P18 Requests: a share's counts, {"n": on time, "of": decided}, so a tile
    #: says "3 of 4" and a window combines its weeks. Null on every other reading.
    counts = models.JSONField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_reading"
        constraints = [
            models.UniqueConstraint(fields=["kpi", "period_start"],
                                    condition=Q(membership__isnull=True),
                                    name="kpi_reading_one_per_period"),
            models.UniqueConstraint(fields=["kpi", "period_start", "membership"],
                                    condition=Q(membership__isnull=False),
                                    name="kpi_reading_one_per_person_per_period"),
        ]
        indexes = [models.Index(fields=["kpi", "period_start"], name="kpi_reading_by_period")]


class KpiReadingChange(TenantScopedModel):
    """Every value a reading has held, the first included, with who and when."""

    reading = models.ForeignKey(KpiReading, on_delete=models.CASCADE, related_name="changes")
    value = models.DecimalField(max_digits=16, decimal_places=4)
    previous_value = models.DecimalField(max_digits=16, decimal_places=4,
                                         null=True, blank=True)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_reading_change"
        ordering = ["created_at"]


class KpiReminder(TenantScopedModel):
    """The one reminder a reading owner gets when a period closes without a
    value. It shows in the app until the reading is in."""

    kpi = models.ForeignKey(Kpi, on_delete=models.CASCADE, related_name="reminders")
    period_start = models.DateField()
    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                  related_name="+")
    #: The client digest that carried it, once one did ("and in the next
    #: digest"). A digest that expires or is skipped gives it back.
    digest = models.ForeignKey("work.Digest", null=True, blank=True, on_delete=models.SET_NULL,
                               related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_reminder"
        constraints = [
            models.UniqueConstraint(fields=["kpi", "period_start"], name="kpi_reminder_once"),
        ]


class KpiFeed(TenantScopedModel):
    """Where a KPI's readings come from when not by hand (M5 part 3, spec
    "Feeds"): a Google Sheet, read through the practice's Google connection
    in column mode (a date column, a value column and, per person, a name
    column) or cell mode (one cell, read at each period's close). A column is
    remembered by its heading as well as its letter, so a column inserted in
    the sheet moves nothing, and a heading that disappears is said by name.

    Stopping a feed keeps it here (inactive) and keeps every reading it made."""

    class Mode(models.TextChoices):
        COLUMN = "column", "By column"
        CELL = "cell", "One cell"
        #: A column per period: a row of dates across, a row of numbers under it.
        ROW = "row", "By row"

    class Refresh(models.TextChoices):
        HOURLY = "hourly", "Every hour"
        DAILY = "daily", "Once a day"

    class DateIs(models.TextChoices):
        """By column: what a row's date is (2026-11-17, "Set up KPIs from a
        sheet"). Unset, the period the date falls in; the first or the last
        day of its period, the period that holds most of the sheet's period,
        so "Week ending" Sundays land in their Monday-start weeks."""

        ANY = "", "A day in the period"
        START = "start", "The first day of the period"
        END = "end", "The last day of the period"

    kpi = models.OneToOneField(Kpi, on_delete=models.CASCADE, related_name="sheet_feed")
    #: The practice's Google connection it reads through. Checked against
    #: the feed's practice before every read (`feeds.client_for`).
    connection = models.ForeignKey("crm.GmailConnection", null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")
    spreadsheet_id = models.CharField(max_length=128)
    spreadsheet_name = models.CharField(max_length=200, blank=True, default="", db_default="")
    tab = models.CharField(max_length=200)
    mode = models.CharField(max_length=8, choices=Mode.choices, default=Mode.COLUMN,
                            db_default=Mode.COLUMN)
    refresh = models.CharField(max_length=8, choices=Refresh.choices, default=Refresh.DAILY,
                               db_default=Refresh.DAILY)
    date_column = models.CharField(max_length=3, blank=True, default="", db_default="")
    date_header = models.CharField(max_length=200, blank=True, default="", db_default="")
    date_is = models.CharField(max_length=5, choices=DateIs.choices, blank=True, default="",
                               db_default="")
    value_column = models.CharField(max_length=3, blank=True, default="", db_default="")
    value_header = models.CharField(max_length=200, blank=True, default="", db_default="")
    name_column = models.CharField(max_length=3, blank=True, default="", db_default="")
    name_header = models.CharField(max_length=200, blank=True, default="", db_default="")
    #: The row of headings, counted from 0; none when the data starts at the top.
    header_row = models.PositiveSmallIntegerField(null=True, blank=True)
    cell = models.CharField(max_length=12, blank=True, default="", db_default="")
    #: By row: the row of dates and the row of numbers, counted from 0, and
    #: the numbers row's label ("Net Income"), by which it is found again
    #: when rows are inserted above it.
    date_row = models.PositiveSmallIntegerField(null=True, blank=True)
    value_row = models.PositiveSmallIntegerField(null=True, blank=True)
    value_label = models.CharField(max_length=200, blank=True, default="", db_default="")
    #: A cell feed's first period: the one open when it was set up. A period
    #: that had closed by then is never given the cell's later number.
    cell_from = models.DateField(null=True, blank=True)
    #: Names in the sheet chosen on the mapping screen: name -> membership id.
    people = models.JSONField(default=dict, blank=True)
    active = models.BooleanField(default=True, db_default=True)
    #: "Also read the current period as it goes": unset follows the KPI's
    #: roll-up (on for Last and Average, off for Sum; `feeds.reads_open`).
    read_open = models.BooleanField(null=True, blank=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    last_success_at = models.DateTimeField(null=True, blank=True)
    #: What went wrong at the last read, in the reading owner's words; blank
    #: once a read succeeds. `error_since` is when this failure began.
    last_error = models.TextField(blank=True, default="", db_default="")
    error_since = models.DateTimeField(null=True, blank=True)
    last_counts = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_feed"
        constraints = [
            models.CheckConstraint(condition=~Q(mode="cell") | ~Q(cell=""),
                                   name="kpi_feed_cell_mode_has_a_cell"),
        ]

    def config(self) -> dict:
        """The mapping, as `feeds.clean` gives it."""
        return {"spreadsheet_id": self.spreadsheet_id, "tab": self.tab, "mode": self.mode,
                "refresh": self.refresh, "spreadsheet_name": self.spreadsheet_name,
                "date_column": self.date_column, "date_header": self.date_header,
                "date_is": self.date_is,
                "value_column": self.value_column, "value_header": self.value_header,
                "name_column": self.name_column, "name_header": self.name_header,
                "header_row": self.header_row, "cell": self.cell, "people": self.people or {},
                "date_row": self.date_row, "value_row": self.value_row,
                "value_label": self.value_label,
                "read_open": self.read_open}


# ---------------------------------------------------------------- bonus plans

def default_tiers():
    """The spec's tier table: under 80% earns nothing, 80 to 100 half, 100 to
    110 all of it, 110 and over 120%. Each row is where a tier starts (an
    achievement percent) and the share of the component it earns."""
    return [{"from": 0, "share": 0}, {"from": 80, "share": 50},
            {"from": 100, "share": 100}, {"from": 110, "share": 120}]


class BonusPlan(TenantScopedModel):
    """A bonus plan for one period of one company (M5 part 2, spec "Per-person
    KPIs and bonus plans"): the people on it, the amount each earns for a full
    period, and two to five weighted components; or per-unit pay
    (`BonusUnitRule`); or both. Its people are named one by one
    (`BonusPerson`), as whole teams (`BonusTeam`), or both. Copying it forward
    makes the next period's plan in the same `series`, which is how a person's
    earlier periods are found. It shows what is earned; it pays nothing (decision 8).

    Closing it freezes it: every person's result, with the readings, targets,
    weights and tiers it came from, is kept in `BonusResult` and shown from
    there ever after. A reading corrected later changes a closed period only
    when the client owner confirms (`BonusReopen`)."""

    class Period(models.TextChoices):
        MONTHLY = "monthly", "Monthly"
        QUARTERLY = "quarterly", "Quarterly"

    class UnitSplit(models.TextChoices):
        """How a plan's per-unit pay (`BonusUnitRule`) reaches its people."""

        EACH = "each", "Each person earns the full amount"
        POOL = "pool", "One pool, split evenly"

    scorecard = models.ForeignKey(Scorecard, on_delete=models.CASCADE,
                                  related_name="bonus_plans")
    series = models.UUIDField()
    name = models.CharField(max_length=120)
    period = models.CharField(max_length=10, choices=Period.choices,
                              default=Period.MONTHLY, db_default=Period.MONTHLY)
    period_start = models.DateField()
    #: Dollars for a full period, for everyone on the plan unless a person
    #: has an amount of their own.
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    #: A straight line instead of tiers: the share is the achievement, capped.
    straight_line = models.BooleanField(default=False, db_default=False)
    cap_pct = models.DecimalField(max_digits=6, decimal_places=2, default=120,
                                  db_default=120)
    #: 2026-11-12: per-unit pay goes to each person in full, or is one pool
    #: split evenly among the people on the plan.
    unit_split = models.CharField(max_length=6, choices=UnitSplit.choices,
                                  default=UnitSplit.EACH, db_default=UnitSplit.EACH)
    copied_from = models.ForeignKey("self", null=True, blank=True,
                                    on_delete=models.SET_NULL, related_name="+")
    closed_at = models.DateTimeField(null=True, blank=True)
    closed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                  on_delete=models.SET_NULL, related_name="+")
    archived_at = models.DateTimeField(null=True, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "bonus_plan"
        ordering = ["-period_start", "name"]
        constraints = [
            models.UniqueConstraint(fields=["series", "period_start"],
                                    name="bonus_plan_one_per_period_of_a_series"),
            models.CheckConstraint(condition=Q(amount__gte=0),
                                   name="bonus_plan_amount_not_negative"),
            models.CheckConstraint(condition=Q(cap_pct__gte=0) & Q(cap_pct__lte=500),
                                   name="bonus_plan_cap_is_a_percent"),
        ]

    def __str__(self):
        return self.name


class BonusComponent(TenantScopedModel):
    """One weighted component of a plan: a per-person KPI, its weight (the
    weights of a plan add to 100), the period's target when it differs from
    what the KPI's own targets add up to, and its tier table."""

    plan = models.ForeignKey(BonusPlan, on_delete=models.CASCADE, related_name="components")
    kpi = models.ForeignKey(Kpi, on_delete=models.PROTECT, related_name="+")
    weight = models.DecimalField(max_digits=5, decimal_places=2)
    target_value = models.DecimalField(max_digits=16, decimal_places=4, null=True, blank=True)
    tiers = models.JSONField(default=default_tiers)
    position = models.PositiveSmallIntegerField(default=0, db_default=0)

    class Meta(TenantScopedModel.Meta):
        db_table = "bonus_component"
        ordering = ["position", "created_at"]
        constraints = [
            models.UniqueConstraint(fields=["plan", "kpi"], name="bonus_component_kpi_once"),
            models.CheckConstraint(condition=Q(weight__gt=0) & Q(weight__lte=100),
                                   name="bonus_component_weight_is_a_percent"),
        ]


class BonusPerson(TenantScopedModel):
    """A person on a plan: a portal user of the company. `amount` is theirs
    when it differs from the plan's; `joined_on` and `left_on` inside the
    period prorate them by days."""

    plan = models.ForeignKey(BonusPlan, on_delete=models.CASCADE, related_name="people")
    membership = models.ForeignKey("tenancy.Membership", on_delete=models.CASCADE,
                                   related_name="+")
    amount = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    joined_on = models.DateField(null=True, blank=True)
    left_on = models.DateField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "bonus_person"
        constraints = [
            models.UniqueConstraint(fields=["plan", "membership"],
                                    name="bonus_person_once_on_a_plan"),
            models.CheckConstraint(condition=Q(amount__isnull=True) | Q(amount__gte=0),
                                   name="bonus_person_amount_not_negative"),
        ]


class BonusUnitRule(TenantScopedModel):
    """Per-unit pay on a plan (2026-11-12): a fixed amount for each unit of a
    company KPI's reading for the period, "$5 per five-star Google review".
    Beside the weighted components, or on its own. The plan's `unit_split`
    says whether each person earns it in full or it is one pool."""

    plan = models.ForeignKey(BonusPlan, on_delete=models.CASCADE, related_name="unit_rules")
    kpi = models.ForeignKey(Kpi, on_delete=models.PROTECT, related_name="+")
    rate = models.DecimalField(max_digits=12, decimal_places=4)
    position = models.PositiveSmallIntegerField(default=0, db_default=0)

    class Meta(TenantScopedModel.Meta):
        db_table = "bonus_unit_rule"
        ordering = ["position", "created_at"]
        constraints = [
            models.UniqueConstraint(fields=["plan", "kpi"], name="bonus_unit_rule_kpi_once"),
            models.CheckConstraint(condition=Q(rate__gt=0), name="bonus_unit_rule_rate_positive"),
        ]


class BonusTeam(TenantScopedModel):
    """A whole team on a plan (2026-11-12): everyone on it is on the plan for
    the period, as it stands, until the close freezes who was."""

    plan = models.ForeignKey(BonusPlan, on_delete=models.CASCADE, related_name="teams")
    team = models.ForeignKey("work.ClientTeam", on_delete=models.CASCADE, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "bonus_team"
        constraints = [
            models.UniqueConstraint(fields=["plan", "team"], name="bonus_team_once_on_a_plan"),
        ]


class BonusResult(TenantScopedModel):
    """One person's result for a closed plan, frozen at the close: the amount
    earned and, in `detail`, every component's readings, target, achievement,
    tier and share it was worked out from. The Payroll list is these rows."""

    plan = models.ForeignKey(BonusPlan, on_delete=models.CASCADE, related_name="results")
    membership = models.ForeignKey("tenancy.Membership", on_delete=models.CASCADE,
                                   related_name="+")
    name = models.CharField(max_length=200)
    full_amount = models.DecimalField(max_digits=12, decimal_places=2)
    earned = models.DecimalField(max_digits=12, decimal_places=2)
    detail = models.JSONField(default=dict)

    class Meta(TenantScopedModel.Meta):
        db_table = "bonus_result"
        constraints = [
            models.UniqueConstraint(fields=["plan", "membership"],
                                    name="bonus_result_once_per_person"),
        ]


class BonusReopen(TenantScopedModel):
    """A closed plan's amounts worked out again from corrected readings, with
    the client owner's confirmation: who confirmed, and every person's amount
    before and after."""

    plan = models.ForeignKey(BonusPlan, on_delete=models.CASCADE, related_name="reopens")
    confirmed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True,
                                     on_delete=models.SET_NULL, related_name="+")
    before = models.JSONField(default=dict)
    after = models.JSONField(default=dict)

    class Meta(TenantScopedModel.Meta):
        db_table = "bonus_reopen"
        ordering = ["created_at"]


class TrackConnection(TenantScopedModel):
    """A client company's Track PMS account (M5 part 4): its Track address,
    and the API key and secret, entered by the practice owner and stored
    encrypted with the same environment key as every `tenant_secret`. They
    are on this row, not in `tenant_secret`, because that table holds one
    secret of a kind per practice (or per person) and a practice has a Track
    account per client company. Write-only: the practice never sees them
    again, only the key's last four. Read only for this company's KPIs."""

    company = models.OneToOneField("crm.Company", on_delete=models.CASCADE,
                                   related_name="track_connection")
    domain = models.CharField(max_length=200)
    key_ciphertext = models.BinaryField(null=True, blank=True)
    secret_ciphertext = models.BinaryField(null=True, blank=True)
    key_last4 = models.CharField(max_length=4, blank=True, default="", db_default="")
    #: The last "Test connection": when, whether Track accepted it, what it said.
    checked_at = models.DateTimeField(null=True, blank=True)
    check_ok = models.BooleanField(null=True, blank=True)
    check_detail = models.TextField(blank=True, default="", db_default="")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "track_connection"


class KpiTrackFeed(TenantScopedModel):
    """A KPI read from its company's Track account (M5 part 4): one measure
    from the menu (`track.MEASURES`), for the company's total, one property
    (`unit_id`) or one Track user (`assignee_id`). Computed per closed period
    on the worker, daily, by the Sheets feed's rules: never over a reading
    typed by hand, never deleting, one notice when a read fails."""

    kpi = models.OneToOneField(Kpi, on_delete=models.CASCADE, related_name="track_feed")
    measure = models.CharField(max_length=24)
    unit_id = models.CharField(max_length=20, blank=True, default="", db_default="")
    unit_name = models.CharField(max_length=200, blank=True, default="", db_default="")
    assignee_id = models.CharField(max_length=20, blank=True, default="", db_default="")
    active = models.BooleanField(default=True, db_default=True)
    #: "Also read the current period as it goes": unset follows the KPI's
    #: roll-up (on for Last and Average, off for Sum; `feeds.reads_open`).
    read_open = models.BooleanField(null=True, blank=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    last_success_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True, default="", db_default="")
    error_since = models.DateTimeField(null=True, blank=True)
    last_counts = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_track_feed"
        constraints = [
            models.CheckConstraint(condition=Q(unit_id="") | Q(assignee_id=""),
                                   name="kpi_track_feed_one_scope"),
        ]


class KpiAppFeed(TenantScopedModel):
    """A KPI of the practice's own scorecard read "From this app": one measure
    of the practice's own data (`practice.MEASURES`), per closed period, once
    a day on the worker, by the Sheets feed's rules."""

    kpi = models.OneToOneField(Kpi, on_delete=models.CASCADE, related_name="app_feed")
    measure = models.CharField(max_length=24)
    #: For "prospects in a stage": the stage's id.
    param = models.CharField(max_length=40, blank=True, default="", db_default="")
    param_label = models.CharField(max_length=120, blank=True, default="", db_default="")
    active = models.BooleanField(default=True, db_default=True)
    #: "Also read the current period as it goes": unset follows the KPI's
    #: roll-up (on for Last and Average, off for Sum; `feeds.reads_open`).
    read_open = models.BooleanField(null=True, blank=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    last_success_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True, default="", db_default="")
    error_since = models.DateTimeField(null=True, blank=True)
    last_counts = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_app_feed"


class HubSpotConnection(TenantScopedModel):
    """A client company's HubSpot account (M5 part 5): a private app's access
    token, entered by the practice owner and encrypted on this row, as a
    Track key is (`tenant_secret` holds one secret of a kind per practice;
    a practice has a HubSpot account per client company). Write-only: the
    practice never sees it again, only its last four. Read only for this
    company's KPIs."""

    company = models.OneToOneField("crm.Company", on_delete=models.CASCADE,
                                   related_name="hubspot_connection")
    token_ciphertext = models.BinaryField(null=True, blank=True)
    token_last4 = models.CharField(max_length=4, blank=True, default="", db_default="")
    #: The last "Test connection": when, whether HubSpot accepted it, what it said.
    checked_at = models.DateTimeField(null=True, blank=True)
    check_ok = models.BooleanField(null=True, blank=True)
    check_detail = models.TextField(blank=True, default="", db_default="")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "hubspot_connection"


class KpiHubSpotFeed(TenantScopedModel):
    """A KPI read from its company's HubSpot account (M5 part 5): one measure
    from the menu (`hubspot.MEASURES`), for the total or one HubSpot owner
    (`owner_id`), and for pipeline value one deal stage or every open one
    (`stage_id`). Computed per closed period on the worker, daily, by the
    Sheets feed's rules."""

    kpi = models.OneToOneField(Kpi, on_delete=models.CASCADE, related_name="hubspot_feed")
    measure = models.CharField(max_length=24)
    owner_id = models.CharField(max_length=24, blank=True, default="", db_default="")
    owner_name = models.CharField(max_length=200, blank=True, default="", db_default="")
    stage_id = models.CharField(max_length=64, blank=True, default="", db_default="")
    stage_name = models.CharField(max_length=200, blank=True, default="", db_default="")
    active = models.BooleanField(default=True, db_default=True)
    #: "Also read the current period as it goes": unset follows the KPI's
    #: roll-up (on for Last and Average, off for Sum; `feeds.reads_open`).
    read_open = models.BooleanField(null=True, blank=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    last_success_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True, default="", db_default="")
    error_since = models.DateTimeField(null=True, blank=True)
    last_counts = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_hubspot_feed"
        constraints = [
            models.CheckConstraint(condition=Q(stage_id="") | Q(measure="pipeline_value"),
                                   name="kpi_hubspot_feed_stage_only_for_pipeline"),
        ]


class BestyConnection(TenantScopedModel):
    """A client company's Besty account (M5 part 6): a long-lived read-only
    MCP token, entered by the practice owner and encrypted on this row, as a
    HubSpot token is (`tenant_secret` holds one secret of a kind per
    practice; a practice has a Besty account per client company).
    Write-only: the practice never sees it again, only its last four. Read
    only for this company's KPIs."""

    company = models.OneToOneField("crm.Company", on_delete=models.CASCADE,
                                   related_name="besty_connection")
    token_ciphertext = models.BinaryField(null=True, blank=True)
    token_last4 = models.CharField(max_length=4, blank=True, default="", db_default="")
    #: The last "Test connection": when, whether Besty accepted it, what it said.
    checked_at = models.DateTimeField(null=True, blank=True)
    check_ok = models.BooleanField(null=True, blank=True)
    check_detail = models.TextField(blank=True, default="", db_default="")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "besty_connection"


class KpiBestyFeed(TenantScopedModel):
    """A KPI read from its company's Besty account (M5 part 6): one measure
    from the menu (`besty.MEASURES`), for the total or one team member
    (`member_id`), and for owner messages one property owner (`owner_id`);
    `param` is an upsell type, or who a response time is for. Computed per
    closed period on the worker, daily, by the Sheets feed's rules."""

    kpi = models.OneToOneField(Kpi, on_delete=models.CASCADE, related_name="besty_feed")
    measure = models.CharField(max_length=24)
    member_id = models.CharField(max_length=64, blank=True, default="", db_default="")
    member_name = models.CharField(max_length=200, blank=True, default="", db_default="")
    owner_id = models.CharField(max_length=24, blank=True, default="", db_default="")
    owner_name = models.CharField(max_length=200, blank=True, default="", db_default="")
    param = models.CharField(max_length=40, blank=True, default="", db_default="")
    active = models.BooleanField(default=True, db_default=True)
    #: "Also read the current period as it goes": unset follows the KPI's
    #: roll-up (on for Last and Average, off for Sum; `feeds.reads_open`).
    read_open = models.BooleanField(null=True, blank=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    last_success_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True, default="", db_default="")
    error_since = models.DateTimeField(null=True, blank=True)
    last_counts = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_besty_feed"


# ----------------------------------------- Google reviews (docs/google_reviews_feed.md)

class GoogleReviewsConnection(TenantScopedModel):
    """A client company's Google Business Profile location, for its reviews:
    the Google sign-in's refresh token (encrypted on this row, as Track's key
    and HubSpot's token are), which account signed in, and the account and
    location chosen from Google's lists. The practice owner connects it; the
    Google account that signs in is whoever manages the client's profile."""

    company = models.OneToOneField("crm.Company", on_delete=models.CASCADE,
                                   related_name="google_reviews_connection")
    token_ciphertext = models.BinaryField(null=True, blank=True)
    google_email = models.CharField(max_length=254, blank=True, default="", db_default="")
    #: Google's resource names: `accounts/123` and `locations/456`.
    account_name = models.CharField(max_length=120, blank=True, default="", db_default="")
    account_label = models.CharField(max_length=200, blank=True, default="", db_default="")
    location_name = models.CharField(max_length=120, blank=True, default="", db_default="")
    location_title = models.CharField(max_length=200, blank=True, default="", db_default="")
    #: From the reviews list itself, kept with each read.
    average_rating = models.DecimalField(max_digits=3, decimal_places=2, null=True, blank=True)
    total_review_count = models.PositiveIntegerField(null=True, blank=True)
    #: Google has not approved the project's Business Profile API access yet
    #: (quota 0, or a 403). The connection stays; reads resume once approved.
    not_approved = models.BooleanField(default=False, db_default=False)
    checked_at = models.DateTimeField(null=True, blank=True)
    check_ok = models.BooleanField(null=True, blank=True)
    check_detail = models.TextField(blank=True, default="", db_default="")
    last_read_at = models.DateTimeField(null=True, blank=True)
    last_success_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True, default="", db_default="")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "google_reviews_connection"


class GoogleReview(TenantScopedModel):
    """One review of the connected location, as Google last gave it. Known by
    Google's review id; read nightly, newest change first, until a review
    already stored and unchanged is reached."""

    connection = models.ForeignKey(GoogleReviewsConnection, on_delete=models.CASCADE,
                                   related_name="reviews")
    review_id = models.CharField(max_length=200)
    star_rating = models.PositiveSmallIntegerField(null=True, blank=True)
    comment = models.TextField(blank=True, default="", db_default="")
    reviewer_name = models.CharField(max_length=200, blank=True, default="", db_default="")
    created_on_google = models.DateTimeField()
    updated_on_google = models.DateTimeField()
    #: When the business replied, if it has.
    reply_at = models.DateTimeField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "google_review"
        ordering = ["-created_on_google"]
        constraints = [
            models.UniqueConstraint(fields=["connection", "review_id"],
                                    name="google_review_once_per_connection"),
            models.CheckConstraint(
                condition=Q(star_rating__isnull=True) | Q(star_rating__gte=1, star_rating__lte=5),
                name="google_review_star_rating_1_to_5"),
        ]
        indexes = [models.Index(fields=["tenant", "connection", "created_on_google"])]


class KpiReviewsFeed(TenantScopedModel):
    """A KPI worked out from its company's stored Google reviews: one measure
    from the menu (`google_reviews.MEASURES`), and for "reviews by star" the
    star. Per closed period, daily, by the Sheets feed's rules."""

    kpi = models.OneToOneField(Kpi, on_delete=models.CASCADE, related_name="reviews_feed")
    measure = models.CharField(max_length=24)
    star = models.PositiveSmallIntegerField(null=True, blank=True)
    active = models.BooleanField(default=True, db_default=True)
    read_open = models.BooleanField(null=True, blank=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    last_success_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True, default="", db_default="")
    error_since = models.DateTimeField(null=True, blank=True)
    last_counts = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_reviews_feed"
        constraints = [
            models.CheckConstraint(condition=Q(star__isnull=True) | Q(star__gte=1, star__lte=5),
                                   name="kpi_reviews_feed_star_1_to_5"),
        ]


# ---------------------------------------------------------------- P13: the connector rails

class _RailState(models.Model):
    """What every rail feed says about its last read."""

    active = models.BooleanField(default=True, db_default=True)
    read_open = models.BooleanField(null=True, blank=True)
    last_run_at = models.DateTimeField(null=True, blank=True)
    last_success_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True, default="", db_default="")
    error_since = models.DateTimeField(null=True, blank=True)
    last_counts = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta:
        abstract = True


class KpiWebhookFeed(_RailState, TenantScopedModel):
    """A KPI's own address (P13): its secret stored hashed, shown once; a post
    replaces the period's reading or adds to it; for another system's own
    payload, paths to the value and the date."""

    class Mode(models.TextChoices):
        REPLACE = "replace", "Replaces the period's reading"
        ADD = "add", "Adds to the period's reading"

    kpi = models.OneToOneField(Kpi, on_delete=models.CASCADE, related_name="webhook_feed")
    secret_hash = models.CharField(max_length=64, unique=True)
    secret_hint = models.CharField(max_length=8, blank=True, default="", db_default="")
    mode = models.CharField(max_length=8, choices=Mode.choices, default=Mode.REPLACE,
                            db_default=Mode.REPLACE)
    value_path = models.CharField(max_length=200, blank=True, default="", db_default="")
    date_path = models.CharField(max_length=200, blank=True, default="", db_default="")
    last_received_at = models.DateTimeField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_webhook_feed"


class CompanyWebhook(TenantScopedModel):
    """One address per company (P13), taking a KPI key with the value."""

    company = models.OneToOneField("crm.Company", on_delete=models.CASCADE,
                                   related_name="kpi_webhook")
    secret_hash = models.CharField(max_length=64, unique=True)
    secret_hint = models.CharField(max_length=8, blank=True, default="", db_default="")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "company_kpi_webhook"


class WebhookDelivery(TenantScopedModel):
    """One post to a rail address, what it carried and what was done: the
    last 20 per KPI, and per company address, are kept."""

    company = models.ForeignKey("crm.Company", on_delete=models.CASCADE,
                                related_name="webhook_deliveries")
    feed = models.ForeignKey(KpiWebhookFeed, null=True, blank=True, on_delete=models.SET_NULL,
                             related_name="deliveries")
    via_company = models.BooleanField(default=False, db_default=False)
    ok = models.BooleanField(default=True, db_default=True)
    what = models.CharField(max_length=500)
    payload = models.TextField(blank=True, default="", db_default="")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_webhook_delivery"
        ordering = ["-created_at"]


class McpConnection(TenantScopedModel):
    """A company's connection to another vendor's MCP server (P13): its
    address, and a token or headers, encrypted, never shown again."""

    company = models.ForeignKey("crm.Company", on_delete=models.CASCADE,
                                related_name="mcp_connections")
    name = models.CharField(max_length=120)
    url = models.CharField(max_length=500)
    secret_ciphertext = models.BinaryField(null=True, blank=True)
    secret_hint = models.CharField(max_length=8, blank=True, default="", db_default="")
    #: The server's tools, as Test connection last listed them.
    tools = models.JSONField(default=list, blank=True)
    checked_at = models.DateTimeField(null=True, blank=True)
    check_ok = models.BooleanField(null=True, blank=True)
    check_detail = models.TextField(blank=True, default="", db_default="")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_mcp_connection"


class KpiMcpFeed(_RailState, TenantScopedModel):
    """A KPI read from an MCP server's tool (P13): the tool, its arguments
    with period placeholders, the path to the number. Read nightly, no AI."""

    kpi = models.OneToOneField(Kpi, on_delete=models.CASCADE, related_name="mcp_feed")
    connection = models.ForeignKey(McpConnection, on_delete=models.CASCADE,
                                   related_name="feeds")
    tool = models.CharField(max_length=120)
    arguments = models.JSONField(default=dict, blank=True)
    value_path = models.CharField(max_length=200, blank=True, default="", db_default="")
    #: Proposed by Claude, then previewed and confirmed by a person.
    from_ai = models.BooleanField(default=False, db_default=False)

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_mcp_feed"


class ApiConnection(TenantScopedModel):
    """A company's API connection (P13): a base address, and a secret that
    goes in a header, as basic sign-in, or as a query key."""

    class AuthKind(models.TextChoices):
        HEADER = "header", "A header"
        BASIC = "basic", "Basic sign-in"
        QUERY = "query", "A query key"

    company = models.ForeignKey("crm.Company", on_delete=models.CASCADE,
                                related_name="api_connections")
    name = models.CharField(max_length=120)
    base_url = models.CharField(max_length=500)
    auth_kind = models.CharField(max_length=8, choices=AuthKind.choices,
                                 default=AuthKind.HEADER, db_default=AuthKind.HEADER)
    #: The header's name, or the query key's.
    auth_name = models.CharField(max_length=80, blank=True, default="", db_default="")
    secret_ciphertext = models.BinaryField(null=True, blank=True)
    secret_hint = models.CharField(max_length=8, blank=True, default="", db_default="")
    checked_at = models.DateTimeField(null=True, blank=True)
    check_ok = models.BooleanField(null=True, blank=True)
    check_detail = models.TextField(blank=True, default="", db_default="")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_api_connection"


class KpiApiFeed(_RailState, TenantScopedModel):
    """A KPI read from an API (P13): GET or POST, period placeholders in the
    path, query or body, and the path to the value in the JSON answer."""

    class Method(models.TextChoices):
        GET = "GET", "GET"
        POST = "POST", "POST"

    kpi = models.OneToOneField(Kpi, on_delete=models.CASCADE, related_name="api_feed")
    connection = models.ForeignKey(ApiConnection, on_delete=models.CASCADE,
                                   related_name="feeds")
    method = models.CharField(max_length=4, choices=Method.choices, default=Method.GET,
                              db_default=Method.GET)
    path = models.CharField(max_length=500, blank=True, default="", db_default="")
    query = models.JSONField(default=dict, blank=True)
    body = models.JSONField(null=True, blank=True)
    value_path = models.CharField(max_length=200, blank=True, default="", db_default="")

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_api_feed"


class KpiLibraryEntry(TenantScopedModel):
    """A practice's own entry in the KPI library (P8), offered "From the
    library" wherever a KPI is made, beside the base library every practice
    has (`apps.scorecard.library`) and the list of each Command Center it
    has on. `source_key` set: the practice's edited copy of a shipped entry,
    which then stands in for it."""

    class Page(models.TextChoices):
        CUSTOMERS = "customers", "Customers"
        OPERATIONS = "operations", "Operations"
        TEAM = "team", "Team"
        MONEY = "money", "Money"

    page = models.CharField(max_length=12, choices=Page.choices)
    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=10, choices=Kpi.Kind.choices)
    direction = models.CharField(max_length=8, choices=Kpi.Direction.choices,
                                 default=Kpi.Direction.HIGHER)
    cadence = models.CharField(max_length=10, choices=Kpi.Cadence.choices,
                               default=Kpi.Cadence.WEEKLY)
    rollup = models.CharField(max_length=8, choices=Kpi.Rollup.choices, default=Kpi.Rollup.SUM)
    duration_unit = models.CharField(max_length=8, blank=True, default="")
    rating_scale = models.PositiveSmallIntegerField(null=True, blank=True)
    behind_band_pct = models.PositiveSmallIntegerField(default=10)
    #: How to read its status bands: "On track at 95% or more; behind within 5%".
    guidance = models.CharField(max_length=200, blank=True, default="")
    #: Suggested feeds: `Kpi.Feed` codes.
    feeds = models.JSONField(default=list, blank=True)
    source_key = models.CharField(max_length=60, blank=True, default="")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")
    archived_at = models.DateTimeField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "kpi_library_entry"

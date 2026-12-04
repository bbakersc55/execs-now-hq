"""Module 1 — Contacts & pipeline (data model §2).

Build order follows `02_data_model.md` §11: company already exists from
Phase 0.5; contact arrives here, then company.primary_contact last.
"""

from __future__ import annotations

from django.conf import settings
from django.contrib.postgres.fields import ArrayField
from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVectorField
from django.db import models

from apps.tenancy.managers import TenantManager
from apps.tenancy.models import TenantScopedModel


# ---------------------------------------------------------------- companies

class PracticeHiddenManager(TenantManager):
    """Companies as everyone means them: the practice's own row (its
    scorecard's holder, `is_practice`) is never one of them."""

    def get_queryset(self):
        return super().get_queryset().filter(is_practice=False)


class Company(TenantScopedModel):
    name = models.CharField(max_length=200, db_index=True)
    #: The practice itself (M5, "My practice"): one hidden row per practice
    #: that holds the practice's own scorecard, so the scorecard tables serve
    #: it unchanged. Never a client, never listed, never matched by name; only
    #: `all_objects` and the scorecard's `practice.practice_company` see it.
    is_practice = models.BooleanField(default=False, db_default=False)

    objects = PracticeHiddenManager()
    industry = models.CharField(max_length=120, blank=True, default="")
    address = models.JSONField(null=True, blank=True)
    # Their own pages on the two networks the practice works from (owner,
    # 2026-10-12). Shown as links; nothing is read from either.
    linkedin_url = models.URLField(max_length=500, blank=True, default="")
    alignable_url = models.URLField(max_length=500, blank=True, default="")

    # FR-1.3a — designated recipient of company-level communication, and the
    # default FCC when portal access is first granted (FR-3.33d).
    primary_contact = models.ForeignKey(
        "crm.Contact", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="primary_for",
    )

    # FR-1.6a — derived from a contact reaching stage `client`; cleared only by
    # hand. The derivation runs one way and is never inferred backwards.
    is_client_company = models.BooleanField(default=False)

    # FR-3.33f — the limit. Usage is counted from live memberships, never
    # stored, so it cannot drift (§12.3). A company that becomes a client
    # starts with the 25 included (decided 2026-11-09/12, built 2026-11-18,
    # `flag_as_client`); one that was a client before then keeps its own.
    seat_count = models.PositiveIntegerField(null=True, blank=True)
    digest_ai_prose = models.BooleanField(default=True)  # FR-3.24
    deleted_at = models.DateTimeField(null=True, blank=True)  # D2
    #: "Mail about this client goes from this mailbox" (2026-10-28). Unset,
    #: the sender's own default.
    mail_from = models.ForeignKey("crm.Mailbox", null=True, blank=True,
                                  on_delete=models.SET_NULL, related_name="+")
    #: The month its fiscal year starts (P11): the plan's year and quarters
    #: follow it. January unless set.
    #: P11 (2026-11-13): in the portal's This week, a team member also sees
    #: their teammates' tasks in the current sprint (title, owner, status),
    #: read only. Off: their own tasks and the team line only.
    sprint_team_tasks = models.BooleanField(default=True, db_default=True)
    #: Intake forms (docs/p14_intake_forms.md): SkyRun Park City's alone,
    #: switched by `manage.py intake_forms`, never in the app (owner, 2026-11-20).
    intake_forms_enabled = models.BooleanField(default=False, db_default=False)
    #: Requests (docs/p18_requests.md): SkyRun Park City's alone, switched by
    #: `manage.py request_queue`, never in the app (Bryan, 2026-12-01).
    requests_enabled = models.BooleanField(default=False, db_default=False)
    fiscal_year_start = models.PositiveSmallIntegerField(default=1, db_default=1)

    class Meta(TenantScopedModel.Meta):
        db_table = "company"
        verbose_name_plural = "companies"
        constraints = [
            models.UniqueConstraint(fields=["tenant"], condition=models.Q(is_practice=True),
                                    name="company_one_practice_row"),
        ]

    def __str__(self):
        return self.name

    #: Client users included per client company (docs/p4_billing.md §9).
    CLIENT_SEATS_INCLUDED = 25

    def flag_as_client(self) -> list[str]:
        """Make it a client company, with the seats included when it has no
        seat count yet. Saves, and returns the fields it set."""
        self.is_client_company = True
        fields = ["is_client_company"]
        if self.seat_count is None:
            self.seat_count = self.CLIENT_SEATS_INCLUDED
            fields.append("seat_count")
        self.save(update_fields=fields + ["updated_at"])
        return fields

    @property
    def seats_in_use(self):
        """Counted, never stored (§12.3). Scoped by this row's own tenant
        rather than through the fail-closed reverse manager, so the property
        works in management commands and jobs with no ambient context."""
        from apps.tenancy.models import Membership

        return Membership.all_objects.filter(
            tenant_id=self.tenant_id, client_company_id=self.pk,
            revoked_at__isnull=True,
        ).count()

    @property
    def seats_available(self):
        if self.seat_count is None:
            return 0
        return max(self.seat_count - self.seats_in_use, 0)


class CompanyDomain(TenantScopedModel):
    """Separate table: domain matching drives participant matching (FR-5.10)."""

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="domains")
    domain = models.CharField(max_length=253, db_index=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "company_domain"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "domain"], name="company_domain_unique")
        ]


class CompanyLocation(TenantScopedModel):
    """Ordered. Feeds {Location A} / {Location B} (FR-1.3, FR-4.9a)."""

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name="locations")
    name = models.CharField(max_length=200)
    position = models.PositiveSmallIntegerField(default=0)

    class Meta(TenantScopedModel.Meta):
        db_table = "company_location"
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "company", "position"], name="company_location_position_unique"
            )
        ]


# ------------------------------------------------------- types and pipeline

class ContactType(TenantScopedModel):
    """Per-tenant rows (D5) — V1 lets tenants customise these."""

    code = models.CharField(max_length=32)
    label = models.CharField(max_length=64)
    position = models.PositiveSmallIntegerField(default=0)

    class Meta(TenantScopedModel.Meta):
        db_table = "contact_type"
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "code"], name="contact_type_code_unique")
        ]

    def __str__(self):
        return self.label


class Pipeline(TenantScopedModel):
    """FR-1.6 — a practice runs more than one (owner, Check 1).

    A sales pipeline for prospects and a nurture pipeline for referral partners
    are different processes with different stages, and collapsing them into one
    made every referral partner look like a stalled prospect. `kind` is what
    behaviour keys on; `name` is the FF's to change.
    """

    class Kind(models.TextChoices):
        SALES = "sales", "Sales"
        REFERRAL = "referral", "Referral partners"
        #: Requests from the marketing site's form (owner, 2026-11-09).
        WEBSITE = "website", "Website leads"
        CUSTOM = "custom", "Custom"

    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=16, choices=Kind.choices, default=Kind.CUSTOM)
    position = models.PositiveSmallIntegerField(default=0)

    class Meta(TenantScopedModel.Meta):
        db_table = "pipeline"
        ordering = ["position", "name"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "name"], name="pipeline_name_unique"),
        ]

    def __str__(self):
        return self.name

    @property
    def won_stage(self):
        return self.stages.filter(semantic=StageSemantic.WON).first()


class StageSemantic(models.TextChoices):
    """What a stage MEANS, independent of what it is called.

    The labels are the owner's ("Consult Given", "Proposal Given") and the FF
    renames them freely. Behaviour cannot key on a label that changes, so every
    rule in the app keys on this instead: the client invariant on `won` in a
    sales pipeline, the non-linear states on `lost` and `parked`.
    """

    ENTRY = "entry", "Entry"
    WORKING = "working", "Working"
    QUALIFIED = "qualified", "Qualified"
    WON = "won", "Won"
    LOST = "lost", "Lost"
    PARKED = "parked", "Parked"
    NONE = "none", "No semantic"


class PipelineStage(TenantScopedModel):
    """A stage within one pipeline. FF may rename, reorder, add and remove."""

    pipeline = models.ForeignKey(
        Pipeline, on_delete=models.CASCADE, related_name="stages"
    )
    code = models.CharField(max_length=32)
    label = models.CharField(max_length=64)
    semantic = models.CharField(
        max_length=12, choices=StageSemantic.choices, default=StageSemantic.NONE
    )
    position = models.PositiveSmallIntegerField(default=0)

    class Meta(TenantScopedModel.Meta):
        db_table = "pipeline_stage"
        ordering = ["position"]
        constraints = [
            # Per pipeline now: "Qualified" may legitimately exist in two.
            models.UniqueConstraint(
                fields=["tenant", "pipeline", "code"], name="pipeline_stage_code_unique"
            ),
            # At most one `won` per pipeline, in the database. "At least one for
            # a sales pipeline" is a cross-row rule and lives in the service.
            models.UniqueConstraint(
                fields=["tenant", "pipeline"], condition=models.Q(semantic="won"),
                name="pipeline_stage_one_won",
            ),
        ]

    def __str__(self):
        return self.label

    @property
    def is_terminal(self):
        """Derived, not stored: a second column would drift from the semantic."""
        return self.semantic in (StageSemantic.LOST, StageSemantic.PARKED)

    def __str__(self):
        return self.label


class ServiceCategory(TenantScopedModel):
    """Vendor search (FR-1.24-25)."""

    name = models.CharField(max_length=120)

    class Meta(TenantScopedModel.Meta):
        db_table = "service_category"
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "name"], name="service_category_name_unique")
        ]


# ----------------------------------------------------------------- contacts

class ReferralCadence(models.TextChoices):
    MONTHLY = "monthly", "Monthly"
    BIMONTHLY = "bimonthly", "Bi-monthly"
    QUARTERLY = "quarterly", "Quarterly"


class Contact(TenantScopedModel):
    first_name = models.CharField(max_length=120, db_index=True)
    last_name = models.CharField(max_length=120, db_index=True)
    title = models.CharField(max_length=160, blank=True, default="")
    company = models.ForeignKey(
        Company, null=True, blank=True, on_delete=models.SET_NULL, related_name="contacts"
    )
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="owned_contacts",
    )
    # FR-1.6a — a contact's position is now per pipeline, in
    # `contact_pipeline_position`. A referral partner who becomes a prospect is
    # in both at once, which one nullable FK could not express.
    source = models.CharField(max_length=120, blank=True, default="")

    # §12.2 — renamed from `notes`. One thing in this product is called a note
    # and it is the `note` table; this is a short "who this is / how we met".
    background = models.TextField(blank=True, default="")
    # Postgres text[] with a GIN index, per the data model. Postgres is settled
    # for this project; nothing here is designed for backend neutrality.
    tags = ArrayField(models.CharField(max_length=64), default=list, blank=True)

    class Discipline(models.TextChoices):
        CMO = "cmo", "Fractional CMO"
        CFO = "cfo", "Fractional CFO"
        COO = "coo", "Fractional COO"
        CHRO = "chro", "Fractional CHRO"
        OTHER = "other", "Other"

    #: R3b (owner, 2026-10-22): a referral partner's general discipline, and
    #: several specialties in the practice's own words ("Go to market", …),
    #: both searchable from Contacts. Separate from campaign tags.
    discipline = models.CharField(max_length=8, choices=Discipline.choices, blank=True,
                                  default="", db_default="")
    specialties = ArrayField(models.CharField(max_length=60), default=list, blank=True)

    class Pronouns(models.TextChoices):
        HE = "he", "He/him"
        SHE = "she", "She/her"

    #: How an introduction speaks of them (owner, 2026-10-24): he, she, or
    #: unset, which reads as they. And a line or two in the practice's words,
    #: "How I'd introduce them", for the Introduction template.
    pronouns = models.CharField(max_length=4, choices=Pronouns.choices, blank=True,
                                default="", db_default="")
    intro_blurb = models.TextField(blank=True, default="", db_default="")
    # As on a company (2026-10-12): shown as links, never read.
    linkedin_url = models.URLField(max_length=500, blank=True, default="")
    alignable_url = models.URLField(max_length=500, blank=True, default="")

    types = models.ManyToManyField(
        ContactType, through="crm.ContactTypeLink", related_name="contacts"
    )
    service_categories = models.ManyToManyField(
        ServiceCategory, through="crm.ContactServiceCategory", related_name="contacts"
    )

    # Referral partner fields (FR-1.20, 1.20a, 1.23c)
    referral_fee_terms = models.CharField(max_length=255, blank=True, default="")
    referral_cadence = models.CharField(
        max_length=16, choices=ReferralCadence.choices, blank=True, default=""
    )
    # FR-1.22 — "the tenant chooses per contact" between AI-drafted prose and an
    # FF-written template. The data model had no column for that choice; this is
    # the smallest thing that expresses it, and it keeps the two states from
    # contradicting each other (a template can be attached without switching).
    # Two honest modes (owner, 2026-10-20): the practice's template, or a
    # draft Claude writes from the partner's record and last meeting, which
    # falls back to the template with no key. The old "ai" mode was fixed
    # wording, not Claude; it became the seeded touch template.
    referral_touch_mode = models.CharField(
        max_length=12,
        choices=[("template", "My template"), ("claude", "Draft with Claude")],
        default="template",
    )
    referral_template = models.ForeignKey(
        "crm.EmailTemplate", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+",
    )
    referral_next_touch_at = models.DateTimeField(null=True, blank=True)
    # Presence prevents onboarding re-triggering (FR-1.23d).
    referral_onboarded_at = models.DateTimeField(null=True, blank=True)

    search_vector = SearchVectorField(null=True, blank=True)
    # FR-1.34 — survivor pointer after a merge.
    merged_into = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.SET_NULL, related_name="merged_from"
    )
    deleted_at = models.DateTimeField(null=True, blank=True)

    #: P5: someone the practice may owe a 1099 at year end (a contractor, a
    #: vendor who is a person or partnership). Set and read only in the
    #: practice owner's finance screens; it is on no contact payload.
    is_1099_payee = models.BooleanField(default=False, db_default=False)

    class Meta(TenantScopedModel.Meta):
        db_table = "contact"
        indexes = [
            GinIndex(fields=["search_vector"], name="contact_search_gin"),
            GinIndex(fields=["tags"], name="contact_tags_gin"),
            models.Index(fields=["tenant", "owner"]),
        ]

    def __str__(self):
        return f"{self.first_name} {self.last_name}".strip()

    @property
    def primary_email(self):
        """Scoped by this row's own tenant, not through the reverse manager.

        The reverse manager is fail-closed (B1) and so needs ambient tenant
        context; a Contact already knows its tenant. Same reasoning as
        Company.seats_in_use — a model property must not break in a management
        command or a background job. `all_objects` here is narrowed by an
        explicit tenant filter, so nothing is unscoped.
        """
        row = (
            ContactEmail.all_objects.filter(tenant_id=self.tenant_id, contact_id=self.pk)
            .order_by("-is_primary", "created_at")
            .first()
        )
        return row.address if row else None


class DuplicateDismissal(TenantScopedModel):
    """Two contacts a person said are **not** duplicates (backlog, 2026-10-03).

    One row per pair, stored in a fixed order (`contact_a` has the smaller
    id), so "A is not B" and "B is not A" are the same row. The Merge
    duplicates screen never links a dismissed pair again; a third contact
    that matches both can still bring them into one group, because that is
    new information, and the group says which pair was already dismissed.
    """

    contact_a = models.ForeignKey("Contact", on_delete=models.CASCADE, related_name="+")
    contact_b = models.ForeignKey("Contact", on_delete=models.CASCADE, related_name="+")
    dismissed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                     on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "duplicate_dismissal"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "contact_a", "contact_b"],
                                    name="duplicate_dismissal_once_per_pair"),
            models.CheckConstraint(condition=models.Q(contact_a__lt=models.F("contact_b")),
                                   name="duplicate_dismissal_ordered_pair"),
        ]


class ContactEmail(TenantScopedModel):
    """Multiple per contact, one primary (FR-1.1). Stakeholder delivery uses the
    primary (FR-3.20); email match is the first matching rule (FR-5.10)."""

    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name="emails")
    address = models.EmailField(db_index=True)
    is_primary = models.BooleanField(default=False)

    class Meta(TenantScopedModel.Meta):
        db_table = "contact_email"
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "contact"], condition=models.Q(is_primary=True),
                name="contact_email_one_primary",
            )
        ]


class ContactPhone(TenantScopedModel):
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name="phones")
    number = models.CharField(max_length=40)
    is_primary = models.BooleanField(default=False)

    class Meta(TenantScopedModel.Meta):
        db_table = "contact_phone"
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "contact"], condition=models.Q(is_primary=True),
                name="contact_phone_one_primary",
            )
        ]


class ContactTypeLink(TenantScopedModel):
    """FR-1.2 — multi-type, because a referral partner is frequently also a
    client and forcing one type would make one relationship invisible."""

    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name="type_links")
    contact_type = models.ForeignKey(ContactType, on_delete=models.PROTECT, related_name="links")
    is_primary = models.BooleanField(default=False)

    class Meta(TenantScopedModel.Meta):
        db_table = "contact_type_link"
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "contact", "contact_type"], name="contact_type_link_unique"
            )
        ]


class ContactPipelinePosition(TenantScopedModel):
    """Where a contact sits in ONE pipeline (FR-1.6).

    Replaces `contact.stage_id`. A contact may hold a position in several
    pipelines at once — a referral partner who becomes a prospect is genuinely
    in both, and the old single FK forced a choice that lost one of them.

    Contact **type does not gate membership**: being in the referral pipeline is
    not the same fact as carrying the referral_partner type, and conflating them
    made one of the two invisible.
    """

    contact = models.ForeignKey(
        Contact, on_delete=models.CASCADE, related_name="pipeline_positions"
    )
    pipeline = models.ForeignKey(
        Pipeline, on_delete=models.PROTECT, related_name="positions"
    )
    stage = models.ForeignKey(
        PipelineStage, on_delete=models.PROTECT, related_name="positions"
    )
    entered_at = models.DateTimeField(auto_now_add=True)
    #: When they entered the stage they are in now (stage rules, part 2). Set
    #: by every move; older rows have none and fall back to their last move
    #: into this stage (`stage_rules.stay_started`).
    stage_entered_at = models.DateTimeField(null=True, blank=True)
    #: The last activity on the contact: an email either way, a note, a
    #: meeting, a finished task or a stage move (`stage_rules.touch`).
    last_activity_at = models.DateTimeField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "contact_pipeline_position"
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "contact", "pipeline"],
                name="contact_pipeline_position_unique",
            )
        ]
        indexes = [models.Index(fields=["tenant", "pipeline", "stage"])]


class ContactServiceCategory(TenantScopedModel):
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name="category_links")
    service_category = models.ForeignKey(
        ServiceCategory, on_delete=models.CASCADE, related_name="links"
    )

    class Meta(TenantScopedModel.Meta):
        db_table = "contact_service_category"
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "contact", "service_category"],
                name="contact_service_category_unique",
            )
        ]


class StageChange(TenantScopedModel):
    """FR-1.7 — actor, timestamp, from/to, optional reason."""

    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name="stage_changes")
    # Denormalised from to_stage: `from_stage` is null on a first entry, so the
    # pipeline a change belongs to cannot always be read off the other end.
    pipeline = models.ForeignKey(
        Pipeline, on_delete=models.PROTECT, related_name="stage_changes"
    )
    from_stage = models.ForeignKey(
        PipelineStage, null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    to_stage = models.ForeignKey(PipelineStage, on_delete=models.PROTECT, related_name="+")
    reason = models.TextField(blank=True, default="")
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )

    class Meta(TenantScopedModel.Meta):
        db_table = "stage_change"
        ordering = ["-created_at"]


class Referral(TenantScopedModel):
    """Someone who sent the practice a prospect (owner, 2026-10-20).

    One row per prospect per pipeline: the first recorded gets the credit, and
    the practice may change who. The outcome is written the first time the
    prospect reaches a won or lost stage and stays when they move on, because a
    referral fee is counted from that moment; a lost referral that comes back
    and is won becomes won. `fee_terms` is the referrer's terms as they stood
    on the day, so a later edit does not rewrite an old deal. Nothing here pays
    a fee: that hangs off this row later.

    `direction` is for R3: an introduction the practice makes for a partner is
    outbound and will live here too. Only inbound rows are made today.
    """

    class Direction(models.TextChoices):
        INBOUND = "inbound", "Referred to us"
        OUTBOUND = "outbound", "Introduced by us"

    class Outcome(models.TextChoices):
        WON = "won", "Won"
        LOST = "lost", "Lost"

    class IntroOutcome(models.TextChoices):
        """R3: how an outbound introduction went, set by the practice."""

        NO_REPLY = "no_reply", "No reply"
        MET = "met", "Met"
        CLIENT = "client", "Became a client"
        NOT_A_FIT = "not_fit", "Not a fit"

    direction = models.CharField(max_length=10, choices=Direction.choices,
                                 default=Direction.INBOUND, db_default=Direction.INBOUND)
    referrer = models.ForeignKey(Contact, on_delete=models.CASCADE,
                                 related_name="referrals_made")
    prospect = models.ForeignKey(Contact, on_delete=models.CASCADE,
                                 related_name="referrals_received")
    pipeline = models.ForeignKey(Pipeline, on_delete=models.PROTECT, related_name="referrals")
    referred_on = models.DateField()
    note = models.TextField(blank=True, default="")
    outcome = models.CharField(max_length=8, choices=Outcome.choices, blank=True, default="")
    outcome_at = models.DateTimeField(null=True, blank=True)
    fee_terms = models.CharField(max_length=255, blank=True, default="")
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")
    #: R3, outbound only: the outcome the practice sets, and the introduction
    #: drafted to the partner (the other person's is beside it in the Outbox).
    intro_outcome = models.CharField(max_length=10, choices=IntroOutcome.choices, blank=True,
                                     default="", db_default="")
    intro_outcome_at = models.DateTimeField(null=True, blank=True)
    outbox_message = models.ForeignKey("OutboxMessage", null=True, blank=True,
                                       on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "referral"
        ordering = ["-referred_on", "-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "prospect", "pipeline"],
                condition=models.Q(direction="inbound"),
                name="referral_one_inbound_per_prospect",
            ),
        ]
        indexes = [models.Index(fields=["tenant", "referrer"])]


# --------------------------------------------------------- automations, mail

class EmailTemplate(TenantScopedModel):
    """The practice's template library (owner, 2026-10-20): plain text with
    `{FirstName}`-style merge fields, picked by every place that drafts an
    email (`apps/crm/services/templates.py`). The signature is never in a
    template; the draft adds it.

    `original` names a built-in one, seeded with the wording the app used
    before the library (`apps/crm/template_seed.py`), which "Restore the
    original" puts back. `kind` is kept for the rows written before the
    library; nothing chooses by it any more."""

    class Kind(models.TextChoices):
        GENERAL = "general", "General"
        STAGE = "stage", "Stage change"
        REFERRAL_TOUCH = "referral_touch", "Referral touch"
        REFERRAL_ONBOARDING = "referral_onboarding", "Referral onboarding"
        PRECALL_INVITE = "precall_invite", "Pre-call invite"

    name = models.CharField(max_length=120)
    kind = models.CharField(max_length=32, choices=Kind.choices, default=Kind.GENERAL,
                            db_default=Kind.GENERAL)
    subject = models.CharField(max_length=255)
    body = models.TextField()
    #: What {FirstName} reads as when a person has none ("Hi there,").
    first_name_fallback = models.CharField(max_length=60, default="there",
                                           db_default="there")
    original = models.CharField(max_length=40, blank=True, default="", db_default="")

    class Meta(TenantScopedModel.Meta):
        db_table = "email_template"
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "original"], condition=~models.Q(original=""),
                name="email_template_one_original_each",
            ),
        ]


class EmailTemplateUse(TenantScopedModel):
    """Which template a practice-wide email uses: the default touch, the
    onboarding note, each thank-you. One row per use; seeded pointing at the
    built-in template for it."""

    class Use(models.TextChoices):
        REFERRAL_TOUCH = "referral_touch", "Referral touch (unless the partner has their own)"
        REFERRAL_ONBOARDING = "referral_onboarding", "A new referral partner's first email"
        THANKS_RECORDED = "thanks_recorded", "Thank-you when a referral is recorded"
        THANKS_WON = "thanks_won", "Thank-you when the prospect is won"
        THANKS_LOST = "thanks_lost", "Thank-you when the prospect is lost"
        INTRODUCTION = "introduction", "An introduction to a referral partner"
        INTRODUCTION_BOTH = "introduction_both", "An introduction, one email to both"

    use = models.CharField(max_length=32, choices=Use.choices)
    template = models.ForeignKey(EmailTemplate, on_delete=models.PROTECT, related_name="uses")

    class Meta(TenantScopedModel.Meta):
        db_table = "email_template_use"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "use"],
                                    name="email_template_use_one_each"),
        ]


class StageAutomation(TenantScopedModel):
    """FR-1.10-1.14. `create_task` fires immediately; `draft_email` only ever
    produces a pending_approval Outbox row (assumption F3)."""

    class Action(models.TextChoices):
        CREATE_TASK = "create_task", "Create a task"
        DRAFT_EMAIL = "draft_email", "Draft an email into the Outbox"
        # Stage rules, part 2 (owner, 2026-10-24).
        MOVE_STAGE = "move_stage", "Move to another stage"
        ENROLL_TOUCHES = "enroll_touches", "Put on referral touches"
        NOTIFY = "notify", "Send a notice"
        # Part 3: start the stage's follow-up without asking.
        START_FOLLOW_UP = "start_follow_up", "Start the stage's follow-up"
        # Calendar (owner, 2026-10-05 and 2026-10-27): a calendar event at a
        # time the person moving the card picks, asked on the move.
        CALENDAR_EVENT = "calendar_event", "Offer a calendar event"
        # E-signature (owner, 2026-10-29): a document from a template, to the
        # contact, into the Outbox for approval like every other email.
        SEND_SIGNATURE = "send_signature", "Send a document for signature"

    class Trigger(models.TextChoices):
        ENTERS = "enters", "Enters the stage"
        IDLE = "idle", "Has sat in the stage with no activity"
        WON = "won", "Is won"
        LOST = "lost", "Is lost"
        # E-signature: a document to them is sent, or they sign one.
        DOC_SENT = "sent", "Is sent a document to sign"
        DOC_SIGNED = "signed", "Signs a document"

    class For(models.TextChoices):
        CONTACT_OWNER = "contact_owner", "The contact's owner"
        PRACTICE_OWNER = "practice_owner", "The practice owner"
        MEMBER = "member", "A team member"

    # FR-1.10 — rules are per pipeline. A "becomes Qualified" rule on the sales
    # pipeline must not fire for the referral pipeline's own Qualified stage.
    pipeline = models.ForeignKey(
        Pipeline, on_delete=models.CASCADE, related_name="automations"
    )
    from_stage = models.ForeignKey(
        PipelineStage, null=True, blank=True, on_delete=models.CASCADE, related_name="+"
    )  # null = any
    #: The stage the rule is on: entered, or sat in. None for won and lost,
    #: which are the pipeline's, whichever stage means them.
    to_stage = models.ForeignKey(PipelineStage, null=True, blank=True,
                                 on_delete=models.CASCADE, related_name="+")
    action_type = models.CharField(max_length=16, choices=Action.choices)
    trigger = models.CharField(max_length=8, choices=Trigger.choices, default=Trigger.ENTERS,
                               db_default=Trigger.ENTERS)
    #: For `idle`: how many days with no activity, counted from the later of
    #: entering the stage and the last activity. Fires once per stay.
    idle_days = models.PositiveSmallIntegerField(null=True, blank=True)
    #: Whom a task or a notice is for.
    task_for = models.CharField(max_length=16, choices=For.choices, default=For.CONTACT_OWNER,
                                db_default=For.CONTACT_OWNER)
    task_assignee = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                      on_delete=models.SET_NULL, related_name="+")
    move_to_stage = models.ForeignKey(PipelineStage, null=True, blank=True,
                                      on_delete=models.CASCADE, related_name="+")
    #: For `enroll_touches`: monthly, bimonthly or quarterly; blank keeps theirs.
    touch_cadence = models.CharField(max_length=12, blank=True, default="", db_default="")
    notice_text = models.CharField(max_length=255, blank=True, default="", db_default="")
    #: For `calendar_event`: how long the event is. Its title is
    #: `task_title_template`, its suggested day `task_due_offset_days` ahead.
    event_minutes = models.PositiveSmallIntegerField(null=True, blank=True)
    position = models.PositiveSmallIntegerField(default=0, db_default=0)

    task_title_template = models.CharField(max_length=255, blank=True, default="")
    task_due_offset_days = models.IntegerField(null=True, blank=True)
    # Whether the client sees the task this rule makes, when it is filed under a
    # client company (owner, 2026-09-28). Internal unless the FF ticks it: a
    # sales follow-up is the practice's work, not the client's. The serializer
    # defaults a new rule on a sales `won` stage to visible, because that task
    # is for the new client.
    task_client_visible = models.BooleanField(default=False)
    email_template = models.ForeignKey(
        EmailTemplate, null=True, blank=True, on_delete=models.PROTECT, related_name="+"
    )
    #: For `send_signature`: which document template.
    document_template = models.ForeignKey(
        "esign.DocumentTemplate", null=True, blank=True, on_delete=models.PROTECT,
        related_name="+")
    # FR-1.12 — default 7 days, configurable per rule.
    send_by_offset_days = models.PositiveSmallIntegerField(default=7)
    is_active = models.BooleanField(default=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "stage_automation"
        constraints = [
            models.CheckConstraint(
                condition=(models.Q(trigger__in=["won", "lost", "sent", "signed"])
                           | models.Q(to_stage__isnull=False)),
                name="stage_automation_stage_rule_has_a_stage"),
            models.CheckConstraint(
                condition=~models.Q(trigger="idle") | models.Q(idle_days__gte=1),
                name="stage_automation_idle_has_days"),
        ]


class FollowUp(TenantScopedModel):
    """A stage's one follow-up (pipeline part 3, S3's "Enroll in X?"): two or
    three emails from the template library, each a number of days after the
    previous one was sent. Moving someone into the stage asks whether to
    start it; a stage rule can start it without asking."""

    stage = models.OneToOneField(PipelineStage, on_delete=models.CASCADE,
                                 related_name="follow_up")
    is_active = models.BooleanField(default=True, db_default=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "follow_up"


class FollowUpStep(TenantScopedModel):
    """One email of a follow-up: which template, and how many days after the
    previous step was sent (after the start, for the first)."""

    follow_up = models.ForeignKey(FollowUp, on_delete=models.CASCADE, related_name="steps")
    position = models.PositiveSmallIntegerField()
    template = models.ForeignKey(EmailTemplate, on_delete=models.PROTECT, related_name="+")
    days_after = models.PositiveSmallIntegerField()

    class Meta(TenantScopedModel.Meta):
        db_table = "follow_up_step"
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["follow_up", "position"],
                                    name="follow_up_step_one_per_position"),
            models.CheckConstraint(condition=models.Q(position__gte=1) & models.Q(position__lte=3),
                                   name="follow_up_step_one_to_three"),
        ]


class FollowUpRun(TenantScopedModel):
    """One contact going through a stage's follow-up. It stops when they send
    any email, move to another stage, unsubscribe, a step expires unsent, or
    someone presses Stop; stopping withdraws a draft still waiting."""

    class Status(models.TextChoices):
        ACTIVE = "active", "Running"
        FINISHED = "finished", "Finished"
        STOPPED = "stopped", "Stopped"

    follow_up = models.ForeignKey(FollowUp, on_delete=models.CASCADE, related_name="runs")
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name="follow_ups")
    stage = models.ForeignKey(PipelineStage, on_delete=models.CASCADE, related_name="+")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.ACTIVE,
                              db_default=Status.ACTIVE)
    started_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")
    #: "asked" (the move's question), "rule" (a stage rule), or "example".
    started_via = models.CharField(max_length=10, blank=True, default="", db_default="")
    #: The day the next step is drafted; none while a step waits to be sent.
    next_on = models.DateField(null=True, blank=True)
    stopped_at = models.DateTimeField(null=True, blank=True)
    stopped_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")
    stop_reason = models.CharField(max_length=24, blank=True, default="", db_default="")

    class Meta(TenantScopedModel.Meta):
        db_table = "follow_up_run"
        constraints = [
            models.UniqueConstraint(fields=["follow_up", "contact"],
                                    condition=models.Q(status="active"),
                                    name="follow_up_run_one_running"),
        ]


class FollowUpRunStep(TenantScopedModel):
    """A step drafted for one run: once, ever (the unique pair)."""

    run = models.ForeignKey(FollowUpRun, on_delete=models.CASCADE, related_name="drafted")
    position = models.PositiveSmallIntegerField()
    outbox_message = models.ForeignKey("OutboxMessage", null=True, blank=True,
                                       on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "follow_up_run_step"
        ordering = ["position"]
        constraints = [
            models.UniqueConstraint(fields=["run", "position"],
                                    name="follow_up_run_step_drafted_once"),
        ]


class StageRuleFiring(TenantScopedModel):
    """An idle rule fired for one stay: never again for the same one."""

    rule = models.ForeignKey(StageAutomation, on_delete=models.CASCADE, related_name="firings")
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name="+")
    pipeline = models.ForeignKey(Pipeline, on_delete=models.CASCADE, related_name="+")
    stay_started_at = models.DateTimeField()

    class Meta(TenantScopedModel.Meta):
        db_table = "stage_rule_firing"
        constraints = [
            models.UniqueConstraint(fields=["rule", "contact", "stay_started_at"],
                                    name="stage_rule_firing_once_per_stay"),
        ]


class PipelineNotice(TenantScopedModel):
    """A stage rule's notice to a person: on Home until dismissed, and in one
    email a day when there are any (`stage_rules.send_notice_emails`)."""

    recipient = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                  related_name="+")
    contact = models.ForeignKey(Contact, null=True, blank=True, on_delete=models.CASCADE,
                                related_name="+")
    pipeline = models.ForeignKey(Pipeline, null=True, blank=True, on_delete=models.SET_NULL,
                                 related_name="+")
    rule = models.ForeignKey(StageAutomation, null=True, blank=True, on_delete=models.SET_NULL,
                             related_name="+")
    text = models.CharField(max_length=500)
    emailed_at = models.DateTimeField(null=True, blank=True)
    dismissed_at = models.DateTimeField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "pipeline_notice"
        ordering = ["-created_at"]


# ------------------------------------------------------- threading (carve-back)

class EmailThread(TenantScopedModel):
    """Carved back from Module 6 (ruling 9.3).

    Module 1 promises a CF "send from my own address" and a `manual`
    direct-to-sent producer, so every outbound message needs a thread and a
    token from Phase 1. The inbound half stays in Module 6.
    """

    thread_token = models.CharField(max_length=48, unique=True, db_index=True)
    contact = models.ForeignKey(
        Contact, null=True, blank=True, on_delete=models.SET_NULL, related_name="threads"
    )
    client_company = models.ForeignKey(
        Company, null=True, blank=True, on_delete=models.SET_NULL, related_name="threads"
    )
    # Tier 2 match key (FR-6.6). Populated by Module 6; the column exists now so
    # Phase 1 sends can record it.
    gmail_thread_id = models.CharField(max_length=120, blank=True, default="", db_index=True)
    #: The same key for a practice on Microsoft 365: the Graph `conversationId`
    #: its first send was given (docs/m365_transport.md §3).
    graph_conversation_id = models.CharField(max_length=255, blank=True, default="",
                                             db_default="", db_index=True)
    subject = models.CharField(max_length=255, blank=True, default="")
    last_message_at = models.DateTimeField(null=True, blank=True)
    # Module 6's cursor (FR-6.5). Not a Gmail historyId: that expires after
    # about a week, so a laptop shut for a fortnight would need a full resync.
    # "Which thread did we look at least recently" survives any amount of
    # downtime, and `threads.get` returns the whole thread every time, so
    # catching up is the same operation as keeping up.
    last_polled_at = models.DateTimeField(null=True, blank=True, db_index=True)
    poll_error = models.TextField(blank=True, default="")
    #: A thread that carries money: an invoice and the replies to it (P4A).
    #: Kept apart from the contact's shared history, because an assistant has
    #: no financials and an associate only an assigned client company's
    #: (`permissions.without_money`). Ordinary mail never lands on one.
    is_financial = models.BooleanField(default=False, db_default=False)
    #: Which of the practice's mailboxes the conversation is in (2026-10-28):
    #: replies are read from it and a reply in place goes through it. Unset on
    #: a thread from before mailboxes, or not yet sent.
    mailbox = models.ForeignKey("crm.Mailbox", null=True, blank=True,
                                on_delete=models.SET_NULL, related_name="threads")

    class Meta(TenantScopedModel.Meta):
        db_table = "email_thread"

    @staticmethod
    def new_token():
        import secrets

        return secrets.token_urlsafe(18)


class MailPreference(TenantScopedModel):
    """Per-user sender defaults and signature (FR-1.15c).

    Everything went out from the practice alias, which is right for a digest and
    wrong for a referral touch: a partner being asked for introductions should
    hear from a person, not from `info@`. The default below encodes exactly
    that split, and the FF can change it per producer.

    Both choices are restricted to **verified** send-as addresses, because Gmail
    refuses anything else and a silent rejection at send time would be worse
    than not offering the option.
    """

    class Sender(models.TextChoices):
        ALIAS = "alias", "The practice alias"
        SELF = "self", "My own address"

    #: Producer -> Sender. Defaults are applied in `sender_for`, not stored, so
    #: an unset producer follows the product default rather than a stale copy.
    DEFAULTS = {
        "referral_touch": Sender.SELF,
        "referral_onboarding": Sender.SELF,
        "referral_thanks": Sender.SELF,
        "stage_rule": Sender.ALIAS,
        "manual": Sender.ALIAS,
    }

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mail_preference"
    )
    #: {producer: "alias" | "self"} — only the ones deliberately overridden.
    sender_by_producer = models.JSONField(default=dict, blank=True)
    #: FR-1.15d — replaces the bare practice name as a sign-off.
    signature_text = models.TextField(blank=True, default="")
    signature_html = models.TextField(blank=True, default="")
    #: "My default mailbox" (2026-10-28): what the practice alias would have
    #: been for mail this person sends. Unset, the alias as before.
    default_mailbox = models.ForeignKey("crm.Mailbox", null=True, blank=True,
                                        on_delete=models.SET_NULL, related_name="+")

    class Meta(TenantScopedModel.Meta):
        db_table = "mail_preference"

    def sender_for(self, producer):
        choice = (self.sender_by_producer or {}).get(producer)
        if choice in (self.Sender.ALIAS, self.Sender.SELF):
            return choice
        return self.DEFAULTS.get(producer, self.Sender.ALIAS)


class DevSendAllowlistEntry(TenantScopedModel):
    """FR-0.7 / H6 — an exact address that may receive REAL mail from a
    localhost build.

    `DEV_REAL_SEND_ALLOWLIST` in `.env` already does this, but editing it means
    a file edit and a server restart mid-check. These rows are the same
    mechanism made changeable from the UI, and the two are unioned — `.env`
    entries can never be removed from the app, so the environment stays the
    floor rather than something the UI can quietly lower.

    Exact addresses only. A bare domain or a wildcard would put every colleague
    and client at that domain back in range, which is the whole thing H6 exists
    to prevent.
    """

    address = models.EmailField()
    note = models.CharField(max_length=200, blank=True, default="")
    added_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+",
    )
    #: Only for mail from this mailbox (2026-10-28); unset, from any.
    mailbox = models.ForeignKey("crm.Mailbox", null=True, blank=True,
                                on_delete=models.CASCADE, related_name="allowlist")

    class Meta(TenantScopedModel.Meta):
        db_table = "dev_send_allowlist_entry"
        verbose_name_plural = "dev send allowlist entries"
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "address"], name="dev_send_allowlist_unique"
            )
        ]

    def __str__(self):
        return self.address


class GmailConnection(TenantScopedModel):
    """Tier 1 connect (FR-6.3b). `gmail.send` only.

    Tier 2 adds `gmail.readonly` — a restricted scope over the whole mailbox —
    and is opt-in per user (FR-6.3g). VAs get neither (H7).
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="gmail_connections"
    )
    email_address = models.EmailField()
    scopes = models.JSONField(default=list)
    tier2_enabled = models.BooleanField(default=False)
    last_polled_at = models.DateTimeField(null=True, blank=True)

    # The tenant's send-as alias (e.g. info@getexecutivesnow.com) and whether
    # Gmail has confirmed this account may send as it. Beta sends ALL
    # app-originated mail through this connection, so an unverified alias is a
    # hard error rather than a silent fallback to the personal address.
    send_as_address = models.EmailField(blank=True, default="")
    send_as_verified_at = models.DateTimeField(null=True, blank=True)
    send_as_error = models.TextField(blank=True, default="")
    # Tier 2 inbound: the history cursor, and the last poll's outcome.
    history_id = models.CharField(max_length=40, blank=True, default="")
    last_poll_error = models.TextField(blank=True, default="")
    secret = models.ForeignKey(
        "tenancy.TenantSecret", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )

    class Meta(TenantScopedModel.Meta):
        db_table = "gmail_connection"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "user"], name="gmail_connection_one_per_user")
        ]


class MicrosoftConnection(TenantScopedModel):
    """A Microsoft 365 work account, for a practice whose mail provider is
    Microsoft (docs/m365_transport.md). The twin of `GmailConnection`: FF and
    CF each connect their own (H7), sending always, reading mail only when
    "Also collect replies" was ticked.

    `Mail.ReadBasic` rides with sending, because Graph has no send-as list:
    the practice address is checked by a test send read back from Sent Items
    (D3), and reading back who it was from needs a read of the message's
    envelope, not its body.
    """

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="microsoft_connections"
    )
    email_address = models.EmailField()
    #: The work account's own directory (Entra tenant id), for the record and
    #: for the admin-consent link a practice's admin may need.
    directory_id = models.CharField(max_length=64, blank=True, default="")
    scopes = models.JSONField(default=list)
    send_as_address = models.EmailField(blank=True, default="")
    send_as_verified_at = models.DateTimeField(null=True, blank=True)
    send_as_error = models.TextField(blank=True, default="")
    last_poll_error = models.TextField(blank=True, default="")
    secret = models.ForeignKey(
        "tenancy.TenantSecret", null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )

    class Meta(TenantScopedModel.Meta):
        db_table = "microsoft_connection"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "user"],
                                    name="microsoft_connection_one_per_user")
        ]


class Mailbox(TenantScopedModel):
    """One mailbox the practice sends from and reads (2026-10-28): someone's
    own, a shared address like info@, or a client's mailbox the practice runs
    (`services/mailboxes.py`).

    Someone's own mailbox is their connection in Settings → Email
    (`gmail`/`microsoft`), and its credential, send-as check and read grant
    stay there. A shared or a client's mailbox has nobody's connection: its
    token, send-as and grant are on this row, because a person's own token
    is keyed to them and connecting info@ must never replace it.

    Disconnecting keeps the row (a thread still says which mailbox it was)
    and stops every send through it and every read of it.
    """

    class Provider(models.TextChoices):
        GMAIL = "gmail", "Gmail"
        MICROSOFT = "microsoft", "Microsoft 365"

    class Kind(models.TextChoices):
        OWN = "own", "Someone's own"
        SHARED = "shared", "A shared address"
        CLIENT = "client", "A client's mailbox"

    provider = models.CharField(max_length=10, choices=Provider.choices,
                                default=Provider.GMAIL, db_default=Provider.GMAIL)
    kind = models.CharField(max_length=8, choices=Kind.choices)
    label = models.CharField(max_length=80, blank=True, default="", db_default="")
    email_address = models.EmailField()
    #: Whose own mailbox this is.
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                             on_delete=models.SET_NULL, related_name="+")
    #: A client's mailbox: whose.
    client_company = models.ForeignKey(Company, null=True, blank=True,
                                       on_delete=models.SET_NULL, related_name="+")
    gmail = models.OneToOneField(GmailConnection, null=True, blank=True,
                                 on_delete=models.SET_NULL, related_name="mailbox")
    microsoft = models.OneToOneField(MicrosoftConnection, null=True, blank=True,
                                     on_delete=models.SET_NULL, related_name="mailbox")
    # A shared or a client's mailbox's own credential, send-as and grant. An
    # own mailbox's are on its connection; these stay empty.
    token_ciphertext = models.BinaryField(null=True, blank=True)
    scopes = models.JSONField(default=list, blank=True)
    directory_id = models.CharField(max_length=64, blank=True, default="", db_default="")
    send_as_address = models.EmailField(blank=True, default="", db_default="")
    send_as_verified_at = models.DateTimeField(null=True, blank=True)
    send_as_error = models.TextField(blank=True, default="", db_default="")
    last_poll_error = models.TextField(blank=True, default="", db_default="")
    #: "File mail with contacts and companies" (the Mail tab): new mail in this
    #: mailbox to or from a contact or a company's domain is kept; anything
    #: else is never stored. Off unless someone turns it on.
    files_mail = models.BooleanField(default=False, db_default=False)
    #: How far the filing has read: mail after this moment is next.
    files_after = models.DateTimeField(null=True, blank=True)
    files_error = models.TextField(blank=True, default="", db_default="")
    connected_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                     on_delete=models.SET_NULL, related_name="+")
    disconnected_at = models.DateTimeField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "mailbox"
        constraints = [
            models.UniqueConstraint(fields=["tenant", "provider", "email_address"],
                                    name="mailbox_one_per_address"),
        ]

    def __str__(self):
        return self.email_address

    @property
    def connection(self):
        """What sends and reads for it: an own mailbox's connection, a shared
        or client mailbox itself, or None once disconnected."""
        if self.disconnected_at is not None:
            return None
        if self.kind == self.Kind.OWN:
            return self.gmail or self.microsoft
        return self if self.token_ciphertext else None

    @property
    def is_own(self) -> bool:
        return self.kind == self.Kind.OWN

    def stored_token(self) -> str:
        """A shared or client mailbox's refresh token ("" for none)."""
        from apps.crm.services.secrets import decrypt

        return decrypt(self.token_ciphertext)


class EmailMessage(TenantScopedModel):
    """Outbound is recorded in Phase 1; inbound arrives with Module 6."""

    thread = models.ForeignKey(EmailThread, on_delete=models.CASCADE, related_name="messages")
    direction = models.CharField(
        max_length=8, choices=[("outbound", "Outbound"), ("inbound", "Inbound")]
    )
    provider = models.CharField(max_length=16)  # postmark | gmail
    provider_message_id = models.CharField(max_length=255, blank=True, default="")
    from_address = models.EmailField()
    to_addresses = models.JSONField(default=list)
    cc_addresses = models.JSONField(default=list, blank=True)
    subject = models.CharField(max_length=255, blank=True, default="")
    body_html = models.TextField(blank=True, default="")
    body_text = models.TextField(blank=True, default="")
    body_stripped = models.TextField(blank=True, default="")
    raw = models.JSONField(default=dict, blank=True)
    contact = models.ForeignKey(
        Contact, null=True, blank=True, on_delete=models.SET_NULL, related_name="email_messages"
    )
    matched_by = models.CharField(max_length=24, blank=True, default="")
    received_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    # RFC 5322 threading. With no inbound domain in Beta there is no
    # reply+<token>@ address, so the thread token rides in the Message-ID and a
    # custom header instead, and replies are matched by Gmail thread id or by
    # In-Reply-To / References pointing at a Message-ID we issued.
    message_id_header = models.CharField(max_length=255, blank=True, default="", db_index=True)
    in_reply_to = models.CharField(max_length=255, blank=True, default="")
    references = models.TextField(blank=True, default="")
    gmail_message_id = models.CharField(max_length=120, blank=True, default="", db_index=True)
    gmail_thread_id = models.CharField(max_length=120, blank=True, default="", db_index=True)

    class Leave(models.TextChoices):
        """A reply to a marketing email that asks to leave (owner, 2026-10-19).
        Marked when it comes in; nothing happens until someone clicks."""
        NONE = "", "Not a request to leave"
        ASKED = "asked", "Asked to leave"
        UNSUBSCRIBED = "unsubscribed", "Unsubscribed from the reply"
        KEPT = "kept", "Not a request to leave, said a person"

    leave_request = models.CharField(max_length=12, choices=Leave.choices, blank=True,
                                     default="", db_default="")

    class Meta(TenantScopedModel.Meta):
        db_table = "email_message"
        constraints = [
            # FR-6.12 — a redelivered webhook must not duplicate a message.
            models.UniqueConstraint(
                fields=["tenant", "provider", "provider_message_id"],
                condition=~models.Q(provider_message_id=""),
                name="email_message_provider_id_unique",
            )
        ]


# ------------------------------------------------------------------- outbox

class OutboxMessage(TenantScopedModel):
    """FR-1.15 — both the approval queue AND the complete send log.

    If a message left the app, there is a row here. Rows a human explicitly
    clicked are written directly as `sent` (FR-1.15b); everything else enters
    at `pending_approval`.
    """

    class State(models.TextChoices):
        DRAFT = "draft", "Draft"
        PENDING_APPROVAL = "pending_approval", "Pending approval"
        APPROVED = "approved", "Approved"
        SENT = "sent", "Sent"
        REJECTED = "rejected", "Rejected"
        EXPIRED = "expired", "Expired"
        # FR-3.42 — created while someone was acting as another user. Logged,
        # because the Outbox is the complete record; never delivered.
        SUPPRESSED = "suppressed", "Suppressed (acting as)"

    class Producer(models.TextChoices):
        STAGE_RULE = "stage_rule", "Stage rule"
        REFERRAL_TOUCH = "referral_touch", "Referral touch"
        REFERRAL_ONBOARDING = "referral_onboarding", "Referral onboarding"
        # Thanks to whoever referred a prospect: when it is recorded, won or
        # lost (owner, 2026-10-20). Approved, it counts as their next touch.
        REFERRAL_THANKS = "referral_thanks", "Referral thank-you"
        DIGEST = "digest", "Progress digest"
        STRATEGY_PDF = "strategy_pdf", "Strategy session PDF"
        PRECALL_INVITE = "precall_invite", "Pre-call invite"
        # The questions in the body, for a prospect who will not click a link
        # (owner, 2026-09-21). Its own producer, not a variant of the invite:
        # the two differ in who may send them, what address they go from, and
        # whether anything in them was written by a person.
        PRECALL_QUESTIONS = "precall_questions", "Pre-call questions by email"
        MAGIC_LINK = "magic_link", "Magic link"
        NOTE_PIN_RESET = "note_pin_reset", "Note PIN reset"
        CLIENT_ACTIVITY = "client_activity", "Client activity notice"
        # Stage rules' notices, once a day, to the practice's own people.
        PIPELINE_NOTICES = "pipeline_notices", "Pipeline notices"
        # A step of a stage's follow-up (pipeline part 3): outreach, for approval.
        FOLLOW_UP = "follow_up", "Follow-up"
        # R3: an introduction the practice makes, one draft to each person.
        INTRODUCTION = "introduction", "Introduction"
        # To the practice's own people: digests are ready, about to miss
        # their time, or missed it. Never to a client; never a digest's text.
        DIGEST_REMINDER = "digest_reminder", "Digest reminder"
        PRECALL_COMPLETE = "precall_complete", "Pre-call form completed"
        CADENCE_CHANGE = "cadence_change", "Cadence change"
        INBOUND_FORWARD = "inbound_forward", "Inbound forward"
        CAMPAIGN = "campaign", "Campaign"
        MANUAL = "manual", "Manual"
        # P2: platform mail, sent through the platform owner's own practice
        # (D2) and logged in its Outbox like any other send.
        PRACTICE_INVITE = "practice_invite", "Practice invitation"
        FEEDBACK_NOTICE = "feedback_notice", "Feedback notice"
        # P4A: an invoice to a client, with its PDF. Financial: left out of
        # everything an assistant sees (`permissions.without_money`).
        CLIENT_INVOICE = "client_invoice", "Invoice"
        # P4 part 2: a card payment in the portal. The receipt to whoever
        # paid, and the notice to the practice owner. Financial, like the
        # invoice: left out of everything an assistant sees.
        PAYMENT_RECEIPT = "payment_receipt", "Payment receipt"
        PAYMENT_NOTICE = "payment_notice", "Payment notice"
        # P4 part 4: to the client about their card on file: an auto-pay
        # charge that failed, a card about to expire. Financial too.
        AUTOPAY_NOTICE = "autopay_notice", "Auto-pay notice"
        # P4 part 5: the platform's mail to a practice about its subscription,
        # sent through the platform owner's practice: a receipt with the
        # invoice's PDF, and a failed charge. Financial.
        SUBSCRIPTION_RECEIPT = "subscription_receipt", "Subscription receipt"
        SUBSCRIPTION_NOTICE = "subscription_notice", "Subscription notice"
        # E-signature (owner, 2026-10-29): the request, with {SignLink} filled
        # in on delivery and never stored; the 7-day reminder; and the signed
        # copy to both sides once it is countersigned.
        SIGNATURE_REQUEST = "signature_request", "Signature request"
        SIGNATURE_REMINDER = "signature_reminder", "Signature reminder"
        SIGNED_COPY = "signed_copy", "Signed document"
        # The marketing site's "Request demo access" form (2026-11-09): the
        # practice owner's reply to whoever asked, waiting for approval.
        WEBSITE_REPLY = "website_reply", "Website reply"
        # P10: "Remind" on an SOP: one draft to each person who hasn't read
        # it yet, waiting for approval.
        SOP_REMINDER = "sop_reminder", "SOP reminder"
        # Intake forms: "an owner submitted", "owner dates", to the client
        # company's managers and the practice owner. Never an answer in it,
        # and never to an owner (ENHQ doesn't email owners).
        INTAKE_NOTICE = "intake_notice", "Owner intake notice"
        # Owner agreements (docs/p15_owner_agreements.md): to an owner while the
        # company's owner-email sender is "ENHQ's own sender (testing)", and the
        # notices to the company's own people. Fixed wording; the owner's link
        # is filled in on delivery and never stored.
        OWNER_AGREEMENT = "owner_agreement", "Owner agreement email"
        OWNER_AGREEMENT_NOTICE = "owner_agreement_notice", "Owner agreement notice"
        TAX_NUMBER_CODE = "tax_number_code", "Tax number code"
        # P16: the card pages changed, or a browser blocked a script on one; to
        # the platform owner, through platform mail (apps/cardpages/alerts.py).
        CARD_PAGE_ALERT = "card_page_alert", "Card page alert"
        # P18: a request logged for someone, reassigned to them, due today or
        # past due (apps/request_queue/notices.py).
        REQUEST_NOTICE = "request_notice", "Requests notice"

    #: FR-1.15b. `manual` and `precall_invite` are role-dependent and resolved
    #: at creation time, not listed here.
    ALWAYS_DIRECT_TO_SENT = {
        Producer.STRATEGY_PDF, Producer.MAGIC_LINK, Producer.NOTE_PIN_RESET,
        # Internal, to the practice's own people: no approval gate applies, but
        # it is in the Outbox because every message that left is (FR-1.15).
        Producer.CLIENT_ACTIVITY, Producer.PIPELINE_NOTICES,
        # Likewise internal: "your prospect finished the form" goes to the
        # fractional who is about to run the call (AC-4.3).
        Producer.PRECALL_COMPLETE,
        # Internal too: "digests are waiting" to the practice owner and the
        # associates who can approve them. Names and times, never a digest's
        # text (apps/work/digest_reminders.py).
        Producer.DIGEST_REMINDER,
        Producer.CADENCE_CHANGE, Producer.INBOUND_FORWARD,
        # P2: platform mail to a practice owner or the platform owner.
        Producer.PRACTICE_INVITE, Producer.FEEDBACK_NOTICE,
        # P4 part 2: a receipt for what the client just did, and the owner's
        # notice of it. Fixed wording, nothing written by AI.
        Producer.PAYMENT_RECEIPT, Producer.PAYMENT_NOTICE,
        # P4 part 4: fixed wording about what already happened to their card.
        Producer.AUTOPAY_NOTICE,
        Producer.SUBSCRIPTION_RECEIPT, Producer.SUBSCRIPTION_NOTICE,
        # E-signature: fixed wording about a document already sent, and the
        # signed copy once both sides have signed.
        Producer.SIGNATURE_REMINDER, Producer.SIGNED_COPY,
        # Intake forms: internal, fixed wording, no answers.
        Producer.INTAKE_NOTICE,
        # Requests: internal, fixed wording, never the owner's words.
        Producer.REQUEST_NOTICE,
        # Owner agreements: fixed wording, sent when the owner or staff act.
        Producer.OWNER_AGREEMENT, Producer.OWNER_AGREEMENT_NOTICE,
        # A one-time code to see a tax number, to the person's own sign-in
        # address; the code is put in at delivery and never stored.
        Producer.TAX_NUMBER_CODE,
        # P16: fixed wording to the platform owner about the card pages.
        Producer.CARD_PAGE_ALERT,
    }

    #: Never real mail from a laptop, whatever the allow-list says (owner,
    #: 2026-11-23): owner agreement mail always goes to the dev outbox there.
    NEVER_REAL_FROM_LAPTOP = {Producer.OWNER_AGREEMENT, Producer.OWNER_AGREEMENT_NOTICE,
                              Producer.TAX_NUMBER_CODE}

    state = models.CharField(max_length=20, choices=State.choices, db_index=True)
    producer = models.CharField(max_length=24, choices=Producer.choices, db_index=True)
    to_contact = models.ForeignKey(
        Contact, null=True, blank=True, on_delete=models.SET_NULL, related_name="outbox_messages"
    )
    to_address = models.EmailField()  # resolved at creation; survives contact edits
    #: A second recipient on the same email (owner, 2026-10-26: an introduction
    #: to both people at once). Every check the first address gets, this one
    #: gets too: the dev allow-list, the demo's redirect, unsubscribes.
    also_to_contact = models.ForeignKey(
        Contact, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    also_to_address = models.EmailField(blank=True, default="", db_default="")
    from_address = models.EmailField()
    subject = models.CharField(max_length=255)
    body_html = models.TextField(blank=True, default="")
    body_text = models.TextField(blank=True, default="")
    # Drives the Outbox label (FR-1.23) and the approval rule (FR-3.27).
    is_ai_generated = models.BooleanField(default=False)
    warning = models.TextField(blank=True, default="")  # e.g. stale blurb (FR-1.22a)
    send_by = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    approved_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    provider_message_id = models.CharField(max_length=255, blank=True, default="")
    thread = models.ForeignKey(
        EmailThread, null=True, blank=True, on_delete=models.SET_NULL, related_name="outbox_messages"
    )
    sent_via = models.CharField(max_length=16, blank=True, default="")  # postmark | gmail
    # H6 — a real send from a localhost build is badged, not invisible.
    dev_real_send = models.BooleanField(default=False)
    source_type = models.CharField(max_length=40, blank=True, default="")
    source_id = models.UUIDField(null=True, blank=True)
    #: The mailbox it goes through (2026-10-28), chosen with its From and
    #: changeable on the Outbox item until it is approved.
    mailbox = models.ForeignKey("crm.Mailbox", null=True, blank=True,
                                on_delete=models.SET_NULL, related_name="+")

    #: Marketing, updates or transactional (owner, 2026-09-28). Set when the
    #: row is made; rows from before it are read through `category_for`.
    #: Marketing and updates carry an unsubscribe link; transactional never.
    category = models.CharField(max_length=16, blank=True, default="")

    class Meta(TenantScopedModel.Meta):
        db_table = "outbox_message"
        indexes = [models.Index(fields=["tenant", "state", "send_by"])]


class OutboxAttachment(TenantScopedModel):
    """Carries the marketing flyer on referral onboarding (FR-1.23b)."""

    outbox_message = models.ForeignKey(
        OutboxMessage, on_delete=models.CASCADE, related_name="attachments"
    )
    stored_file = models.ForeignKey(
        "tenancy.StoredFile", on_delete=models.PROTECT, related_name="+"
    )
    filename = models.CharField(max_length=255)

    class Meta(TenantScopedModel.Meta):
        db_table = "outbox_attachment"


class EmailAttachment(TenantScopedModel):
    """A file that arrived on an inbound message (FR-6.10).

    Stored rather than linked: Gmail's attachment ids are scoped to a message
    and a mailbox, so a link would break the day the account is reconnected.
    """

    message = models.ForeignKey(
        EmailMessage, on_delete=models.CASCADE, related_name="attachments"
    )
    stored_file = models.ForeignKey(
        "tenancy.StoredFile", on_delete=models.PROTECT, related_name="+"
    )
    filename = models.CharField(max_length=255)
    content_type = models.CharField(max_length=120, blank=True, default="")
    byte_size = models.BigIntegerField(default=0)
    #: Why a file that came with the message is not here. Recorded rather than
    #: dropped, for the same reason an unreadable Drive file is (FR-5.6).
    skipped_reason = models.TextField(blank=True, default="")

    class Meta(TenantScopedModel.Meta):
        db_table = "email_attachment"
        ordering = ["filename"]


class UnmatchedInbound(TenantScopedModel):
    """A reply we could not place — **kept, never dropped** (FR-6.8, R13).

    A full stored message rather than a log line, because AC-6.4 turns on the
    difference: the thing a person files has to still exist when they get to
    it. It is a separate table from `email_message` for one reason — an
    `EmailMessage` belongs to a thread, and the whole point of this row is that
    we do not know which thread it belongs to.

    Filing it creates the `EmailMessage`, which is the only path from here to a
    contact's timeline.
    """

    class State(models.TextChoices):
        PENDING = "pending", "Waiting to be filed"
        FILED = "filed", "Filed"
        DISCARDED = "discarded", "Discarded"

    provider = models.CharField(max_length=16, default="gmail")
    provider_message_id = models.CharField(max_length=255, db_index=True)
    gmail_thread_id = models.CharField(max_length=120, blank=True, default="")
    graph_conversation_id = models.CharField(max_length=255, blank=True, default="",
                                             db_default="")
    from_address = models.EmailField(blank=True, default="")
    from_name = models.CharField(max_length=200, blank=True, default="")
    to_addresses = models.JSONField(default=list, blank=True)
    subject = models.CharField(max_length=255, blank=True, default="")
    body_text = models.TextField(blank=True, default="")
    body_html = models.TextField(blank=True, default="")
    #: What the reviewer reads — quoted history trimmed off (FR-6.9). The raw
    #: payload is kept beside it, so trimming is never lossy.
    body_stripped = models.TextField(blank=True, default="")
    raw = models.JSONField(default=dict, blank=True)
    received_at = models.DateTimeField(null=True, blank=True)
    #: In the words the queue shows: "no thread, and no contact holds this
    #: address". Saying why it could not be matched is most of filing it.
    reason = models.CharField(max_length=120, blank=True, default="")
    state = models.CharField(max_length=10, choices=State.choices,
                             default=State.PENDING, db_index=True)
    filed_contact = models.ForeignKey(
        Contact, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    filed_thread = models.ForeignKey(
        EmailThread, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    filed_message = models.ForeignKey(
        EmailMessage, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    filed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+"
    )
    filed_at = models.DateTimeField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "unmatched_inbound"
        ordering = ["-received_at", "-created_at"]
        constraints = [
            # FR-6.12 — every poll re-reads the whole thread, so this is load
            # bearing in a way it never was for a webhook.
            models.UniqueConstraint(
                fields=["tenant", "provider", "provider_message_id"],
                name="unmatched_inbound_provider_id_unique",
            )
        ]
        indexes = [models.Index(fields=["tenant", "state"])]


# ------------------------------------------------------------------- import

class ImportMappingProfile(TenantScopedModel):
    """A remembered column mapping, and the value mapping that goes with it.

    The two are saved together deliberately: a value mapping is meaningless
    without knowing which column produced those values, so splitting them
    across two profiles would let them drift apart.
    """

    name = models.CharField(max_length=120)
    mapping = models.JSONField(default=dict)
    # {raw CSV value: {"contact_type": code, "stage": code, "ignore": bool}}
    value_mapping = models.JSONField(default=dict, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "import_mapping_profile"


class ImportBatch(TenantScopedModel):
    """FR-1.26-1.32 — three-step, reversible."""

    class Status(models.TextChoices):
        DRY_RUN = "dry_run", "Dry run"
        COMMITTED = "committed", "Committed"
        ROLLED_BACK = "rolled_back", "Rolled back"

    filename = models.CharField(max_length=255)
    mapping_profile = models.ForeignKey(
        ImportMappingProfile, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRY_RUN)
    counts = models.JSONField(default=dict)
    # What the dry run was computed with. Persisted so the commit writes what
    # the preview showed: re-sending the mapping from the browser let the two
    # drift, which is the one thing a dry run exists to prevent.
    mapping = models.JSONField(default=dict, blank=True)
    value_mapping = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    rolled_back_at = models.DateTimeField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "import_batch"


class ImportRow(TenantScopedModel):
    class Outcome(models.TextChoices):
        CREATE = "create", "Create"
        UPDATE = "update", "Update"
        SKIP = "skip", "Skip"
        ERROR = "error", "Error"
        AMBIGUOUS = "ambiguous", "Ambiguous match"

    import_batch = models.ForeignKey(ImportBatch, on_delete=models.CASCADE, related_name="rows")
    row_number = models.PositiveIntegerField()
    raw = models.JSONField(default=dict)
    outcome = models.CharField(max_length=12, choices=Outcome.choices)
    error_text = models.TextField(blank=True, default="")
    contact = models.ForeignKey(
        Contact, null=True, blank=True, on_delete=models.SET_NULL, related_name="+"
    )
    # FR-1.31 — what makes rollback real: the pre-import value of every field
    # the import changed, so an update can be reversed field by field.
    previous_values = models.JSONField(null=True, blank=True)
    # FR-1.29 — the ranked candidates behind an `ambiguous` outcome, persisted
    # so the reviewer resolves the SAME set the dry run reported rather than a
    # recomputed one that may have drifted.
    candidate_ids = models.JSONField(default=list, blank=True)
    # FR-1.28 — the row as it WILL be written: phones, tags, types, stage.
    # Computed by the dry run with the same code the commit uses, so the
    # preview cannot disagree with the result.
    preview = models.JSONField(default=dict, blank=True)
    # Rollback needs more than scalar fields once an import can write phones
    # and type links: these are the rows it created, to be removed again.
    created_related = models.JSONField(default=dict, blank=True)
    # ...and the pre-import stage and tags, which are not plain CONTACT_FIELDS.
    previous_related = models.JSONField(default=dict, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "import_row"
        ordering = ["row_number"]


# ------------------------------------------------------------------- tasks

class Task(TenantScopedModel):
    """Module 3's table, created early for one Module 1 requirement.

    FR-1.11 says a `create_task` stage rule "fires immediately, no approval".
    Module 1 therefore depends on this table, so Phase 1 created it with only
    the columns a stage rule needs, and the full FR-3.7 status set so no value
    ever had to be migrated.

    **Phase 3 adds** the columns below the Phase 1 block: the hierarchy links,
    client company and assignee, client-side owner, priority, and the two
    visibility flags. `task_checklist_item`, `comment`, `task_update` and
    `stakeholder` live in `apps.work`, which is where everything else Module 3
    introduces lives; the table stays here because stage automations write it.

    **Phase 4 adds** `source_map_row_id` as a real foreign key, with the table
    it points at, exactly as the deferral promised. `source_proposal_item_id`
    (Module 5) is still deferred on the same terms.

    **No `parent_task_id`, ever.** Three levels is enforced by the absence of
    the column (FR-3.4); sub-steps are checklist items.
    """

    class Status(models.TextChoices):
        NOT_STARTED = "not_started", "Not started"
        IN_PROGRESS = "in_progress", "In progress"
        BLOCKED = "blocked", "Blocked"
        WAITING_ON_CLIENT = "waiting_on_client", "Waiting on client"
        DONE = "done", "Done"
        CANCELLED = "cancelled", "Cancelled"

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.NOT_STARTED, db_index=True
    )
    due_date = models.DateField(null=True, blank=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="owned_tasks",
    )
    contact = models.ForeignKey(
        Contact, null=True, blank=True, on_delete=models.SET_NULL, related_name="tasks"
    )
    # Provenance: which stage rule created this, if any (FR-1.11).
    source_automation = models.ForeignKey(
        StageAutomation, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="created_tasks",
    )
    # Provenance, Module 4: the strategy map row this task was converted from
    # (FR-4.31). Arrives with the table it points at, as promised.
    source_map_row = models.ForeignKey(
        "strategy.StrategyMapRow", null=True, blank=True,
        on_delete=models.SET_NULL, related_name="+",
    )
    deleted_at = models.DateTimeField(null=True, blank=True)

    # ------------------------------------------------------ Phase 3 (Module 3)

    # FR-3.5 — both nullable, so a standalone task is a first-class thing.
    # SET_NULL, because deleting a goal or project detaches its children and
    # reports them rather than deleting work (FR-3.6).
    project = models.ForeignKey(
        "work.Project", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="tasks",
    )
    goal = models.ForeignKey(
        "work.Goal", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="tasks",
    )
    client_company = models.ForeignKey(
        Company, null=True, blank=True, on_delete=models.SET_NULL, related_name="tasks",
    )
    #: The scorecard KPI it was made from ("Make a task" on a tile, M5).
    kpi = models.ForeignKey(
        "scorecard.Kpi", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="tasks",
    )
    # The app user doing the work. A client user may only be assigned, or
    # assign, within their own company (FR-3.9).
    assignee = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True,
        on_delete=models.SET_NULL, related_name="assigned_tasks",
    )
    # Who on the client side is accountable — a Contact, since strategy map
    # rows and meeting action items name people who may have no login (FR-3.3a).
    client_owner_contact = models.ForeignKey(
        Contact, null=True, blank=True, on_delete=models.SET_NULL, related_name="+",
    )
    priority = models.SmallIntegerField(default=1)  # work.Priority
    # FR-3.11 — set true at creation when the task has a client company, false
    # otherwise. A default cannot express that, so the code path does; the
    # column default is the safe one.
    is_client_visible = models.BooleanField(default=False)
    created_by_client = models.BooleanField(default=False)  # FR-3.37
    # P7 §1.2: the team of a client's task that is in no project. A task in a
    # project reads its project's team, and this is not consulted.
    client_team = models.ForeignKey(
        "work.ClientTeam", null=True, blank=True, on_delete=models.SET_NULL,
        related_name="tasks",
    )

    class Meta(TenantScopedModel.Meta):
        db_table = "task"
        indexes = [
            models.Index(fields=["tenant", "client_company", "status"]),
            models.Index(fields=["tenant", "project"]),
        ]
        constraints = [
            # One parent, or none. The two are not additive: a goal's children
            # are every task naming it, so a task holding both is listed twice —
            # once straight under the goal and once under its project — while
            # the goal's status rolls it up only through the project. The staff
            # New task form sent both until 2026-09-16; this is so no future
            # caller can put the pair back. A project already belongs to a goal.
            models.CheckConstraint(
                condition=models.Q(goal__isnull=True) | models.Q(project__isnull=True),
                name="task_one_parent_not_both",
            ),
        ]

    def __str__(self):
        return self.title


class Enrollment(TenantScopedModel):
    """A contact deliberately put on a recurring email (owner, 2026-09-28).

    **Nothing enrols anyone by itself.** Before this, giving a contact the
    referral-partner type put them on the touch cadence then and there; now a
    touch is drafted only for a partner the FF or CF has enrolled. Existing
    partners have no row, so they start unenrolled — the FF enrols them.

    A row is a period: it starts when enrolled and ends when unenrolled (or
    unsubscribed), and a new period is a new row, so "who put them on it, and
    when did it stop" stays answerable. At most one open period per contact
    and program.

    Digests are not here: a digest stakeholder's attachment to a task, project
    or goal *is* their enrolment (`work.Stakeholder`), and the contact page
    reads both.
    """

    class Program(models.TextChoices):
        REFERRAL_TOUCHES = "referral_touches", "Referral touches"

    class EndReason(models.TextChoices):
        UNENROLLED = "unenrolled", "Unenrolled"
        UNSUBSCRIBED = "unsubscribed", "Unsubscribed"

    contact = models.ForeignKey(Contact, on_delete=models.CASCADE, related_name="enrollments")
    program = models.CharField(max_length=24, choices=Program.choices)
    enrolled_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                    on_delete=models.SET_NULL, related_name="+")
    ended_at = models.DateTimeField(null=True, blank=True)
    ended_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                 on_delete=models.SET_NULL, related_name="+")
    ended_reason = models.CharField(max_length=16, choices=EndReason.choices,
                                    blank=True, default="")

    class Meta(TenantScopedModel.Meta):
        db_table = "enrollment"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "contact", "program"],
                condition=models.Q(ended_at__isnull=True),
                name="one_open_enrollment_per_program"),
        ]
        indexes = [models.Index(fields=["tenant", "program", "ended_at"])]


class EmailSuppression(TenantScopedModel):
    """"Do not send this category to this person" (owner, 2026-09-28).

    Written by the recipient's own unsubscribe link, one row per category,
    so leaving marketing does not stop their project updates. Keyed on the
    contact when there is one, and on the address when there is not (a staff
    member's activity notices). The Outbox refuses a suppressed category and
    says why. Lifting (the recipient's own "undo") keeps the row, dated.
    """

    class Category(models.TextChoices):
        MARKETING = "marketing", "Marketing"
        UPDATES = "updates", "Updates"

    contact = models.ForeignKey(Contact, null=True, blank=True, on_delete=models.CASCADE,
                                related_name="suppressions")
    address = models.EmailField(blank=True, default="")
    category = models.CharField(max_length=16, choices=Category.choices)
    source = models.CharField(max_length=24, default="unsubscribe_link")
    outbox_message = models.ForeignKey("crm.OutboxMessage", null=True, blank=True,
                                       on_delete=models.SET_NULL, related_name="+")
    lifted_at = models.DateTimeField(null=True, blank=True)

    class Meta(TenantScopedModel.Meta):
        db_table = "email_suppression"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["tenant", "contact", "category"],
                condition=models.Q(lifted_at__isnull=True, contact__isnull=False),
                name="one_open_suppression_per_contact"),
            models.UniqueConstraint(
                fields=["tenant", "address", "category"],
                condition=models.Q(lifted_at__isnull=True, contact__isnull=True),
                name="one_open_suppression_per_address"),
        ]


class Campaign(TenantScopedModel):
    """A marketing email written once and sent to many (owner, 2026-09-28).

    Composed in the rich editor, or as raw HTML with a rendered preview; the
    practice's branded layout wraps it unless `send_as_is`. Merge fields
    ({FirstName}, {Company}, {FractionalName}) are filled per recipient when
    the campaign is queued, so each recipient's Outbox row is exactly what
    they will get. "Enroll and queue" makes one `pending_approval` row per
    recipient, category marketing: nothing leaves without approval.
    """

    class BodyMode(models.TextChoices):
        RICH = "rich", "Written in the editor"
        HTML = "html", "Raw HTML"

    name = models.CharField(max_length=200)
    subject = models.CharField(max_length=255, blank=True, default="")
    #: "alias", "self", or a literal verified address — the Outbox's sender rules.
    sender = models.CharField(max_length=254, blank=True, default="")
    body_mode = models.CharField(max_length=8, choices=BodyMode.choices,
                                 default=BodyMode.RICH)
    body_html = models.TextField(blank=True, default="")
    send_as_is = models.BooleanField(default=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                   on_delete=models.SET_NULL, related_name="+")
    archived_at = models.DateTimeField(null=True, blank=True)
    # "When this campaign is sent" (owner, 2026-10-19): per person, at the moment
    # their draft is approved and sent; never at enrolment, never for a draft
    # refused, deleted, expired or suppressed.
    #: Move each recipient to this stage (of its pipeline). Empty: no move.
    on_sent_stage = models.ForeignKey("crm.PipelineStage", null=True, blank=True,
                                      on_delete=models.SET_NULL, related_name="+")
    #: Enrol each recipient in referral touches at this cadence. Empty: none.
    on_sent_cadence = models.CharField(max_length=10, choices=ReferralCadence.choices,
                                       blank=True, default="", db_default="")
    #: What {FirstName} becomes for someone with no first name (owner,
    #: 2026-10-20), on the real send. "there" reads "Hi there,".
    first_name_fallback = models.CharField(max_length=60, default="there",
                                           db_default="there")

    class Meta(TenantScopedModel.Meta):
        db_table = "campaign"
        ordering = ["-created_at"]


class CampaignAttachment(TenantScopedModel):
    """A file on the campaign itself (owner, 2026-10-19): at most three, each
    within the Outbox's size limit, copied onto every draft the campaign makes
    from then on. A draft already queued keeps what it was made with."""

    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE,
                                 related_name="attachments")
    stored_file = models.ForeignKey("tenancy.StoredFile", on_delete=models.PROTECT,
                                    related_name="+")
    filename = models.CharField(max_length=255)

    class Meta(TenantScopedModel.Meta):
        db_table = "campaign_attachment"
        ordering = ["created_at"]


class CampaignRecipient(TenantScopedModel):
    """One contact enrolled in one campaign, and the email queued for them.

    This is the campaign's enrolment: shown on the contact's "Enrolled in"
    list, ended by unenrolling or by an unsubscribe from marketing.
    """

    campaign = models.ForeignKey(Campaign, on_delete=models.CASCADE,
                                 related_name="recipients")
    contact = models.ForeignKey(Contact, on_delete=models.CASCADE,
                                related_name="campaign_recipients")
    outbox_message = models.ForeignKey("crm.OutboxMessage", null=True, blank=True,
                                       on_delete=models.SET_NULL, related_name="+")
    enrolled_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True,
                                    on_delete=models.SET_NULL, related_name="+")
    ended_at = models.DateTimeField(null=True, blank=True)
    ended_reason = models.CharField(max_length=16, blank=True, default="")

    class Meta(TenantScopedModel.Meta):
        db_table = "campaign_recipient"
        ordering = ["created_at"]
        constraints = [
            models.UniqueConstraint(fields=["tenant", "campaign", "contact"],
                                    name="one_row_per_campaign_recipient"),
        ]

"""Factories for the two mandatory test families."""

from __future__ import annotations

import datetime
import decimal
import uuid

import factory
from django.utils import timezone

from apps.accounts.models import MagicLinkToken, User
from apps.crm.models import (
    EmailAttachment, UnmatchedInbound, Company, CompanyDomain, CompanyLocation, Contact, ContactEmail, ContactPhone,
    ContactPipelinePosition, ContactType, ContactTypeLink, ContactServiceCategory,
    Campaign, CampaignAttachment, CampaignRecipient, DevSendAllowlistEntry, EmailSuppression, Enrollment,
    MailPreference, DuplicateDismissal,
    EmailMessage, EmailTemplate, EmailTemplateUse, EmailThread, GmailConnection, ImportBatch,
    ImportMappingProfile, ImportRow, OutboxAttachment, OutboxMessage, Pipeline,
    PipelineStage, Referral, ServiceCategory, StageAutomation, StageChange, Task,
)
from apps.meetings.models import (
    Commitment, DriveBackfill, DriveExclusion, DriveWatch, DriveWatchFolder, Meeting,
    MeetingParticipant, MeetingProposal, MeetingSourceFile, ProposalItem,
)
from apps.notes.models import Note, NoteFolder, NotePinUnlock
from apps.platform.models import AgreementAcceptance, Feedback
from apps.work.models import (
    ClientTeam, ClientTeamMember,
    Comment, CompanyGoalOrder, Digest, DigestItem, Goal, GoalMeasurement, GoalMilestone,
    GoalOrderProposal, GoalProposal,
    GoalNarrative, GoalNarrativeVersion, GoalReportExport, GoalResolution,
    Project, Stakeholder, StakeholderToken, TaskChecklistItem, TaskUpdate,
)
from apps.strategy.models import (
    StrategyAnswer, StrategyDiagnosticProposal, StrategyMapRow, StrategyPathNote,
    StrategyPrepQuestion, StrategyQuestion, StrategySection, StrategySession,
    StrategySessionPrep, StrategyStyleExample, StrategyTemplate,
)
from apps.tenancy.models import (
    AiCall, AuditEvent, ClientAssignment, Membership, Role, StoredFile,
    Tenant, TenantSecret,
)


class TenantScopedFactory(factory.django.DjangoModelFactory):
    """Base for tenant-scoped factories.

    `objects` is fail-closed (assumption B1), so it raises during factory
    creation — correctly: a factory building rows in two tenants at once has no
    single tenant to bind. Test setup is one of the legitimate uses of the
    explicit `all_objects` escape hatch, so factories use it deliberately.

    Note what this does NOT do: the tests themselves still query through
    `objects`, so the scoping under test is never bypassed.
    """

    class Meta:
        abstract = True

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        return model_class.all_objects.create(*args, **kwargs)


class TenantFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Tenant

    name = factory.Sequence(lambda n: f"Practice {n}")
    slug = factory.Sequence(lambda n: f"practice-{n}")


class UserFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = User

    email = factory.Sequence(lambda n: f"user{n}@example.invalid")
    full_name = factory.Sequence(lambda n: f"User {n}")


class CompanyFactory(TenantScopedFactory):
    class Meta:
        model = Company

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Company {n}")


class ClientCompanyFactory(CompanyFactory):
    is_client_company = True
    seat_count = 3


class MembershipFactory(TenantScopedFactory):
    class Meta:
        model = Membership

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    role = Role.FF


class ClientAssignmentFactory(TenantScopedFactory):
    class Meta:
        model = ClientAssignment

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    company = factory.SubFactory(ClientCompanyFactory)


class TenantSecretFactory(TenantScopedFactory):
    class Meta:
        model = TenantSecret

    tenant = factory.SubFactory(TenantFactory)
    kind = "anthropic_api_key"
    ciphertext = b"encrypted"
    last4 = "abcd"


class AuditEventFactory(TenantScopedFactory):
    class Meta:
        model = AuditEvent

    tenant = factory.SubFactory(TenantFactory)
    verb = "test.event"


class StoredFileFactory(TenantScopedFactory):
    """Writes real bytes, like the real upload path does.

    A factory that produced metadata with no content behind it would reproduce
    the exact bug this class of test exists to catch, and every attachment test
    would pass against an empty file.
    """

    class Meta:
        model = StoredFile

    tenant = factory.SubFactory(TenantFactory)
    bucket = "execs-now-hq-media"
    object_key = factory.Sequence(lambda n: f"object-{n}")
    purpose = "recording_audio"
    content_type = "application/pdf"

    @factory.post_generation
    def content(obj, create, extracted, **kwargs):
        if not create:
            return
        from apps.tenancy import storage

        body = extracted if extracted is not None else b"%PDF-1.4 test content"
        obj.byte_size = storage.write_content(obj, body)
        obj.save(update_fields=["byte_size", "updated_at"])


class AiCallFactory(TenantScopedFactory):
    class Meta:
        model = AiCall

    tenant = factory.SubFactory(TenantFactory)
    purpose = "digest_prose"
    model = "claude-opus-5"


class MagicLinkTokenFactory(TenantScopedFactory):
    class Meta:
        model = MagicLinkToken

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    token_hash = factory.Sequence(lambda n: f"{n:064d}")
    expires_at = factory.LazyFunction(
        lambda: timezone.now() + timezone.timedelta(minutes=20)
    )


# --------------------------------------------------------------- Module 1

class PipelineFactory(TenantScopedFactory):
    class Meta:
        model = Pipeline

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Pipeline {n}")
    kind = "custom"


class PipelineStageFactory(TenantScopedFactory):
    class Meta:
        model = PipelineStage

    tenant = factory.SubFactory(TenantFactory)
    pipeline = factory.SubFactory(PipelineFactory)
    code = factory.Sequence(lambda n: f"stage{n}")
    label = factory.Sequence(lambda n: f"Stage {n}")
    semantic = "none"


class ContactTypeFactory(TenantScopedFactory):
    class Meta:
        model = ContactType

    tenant = factory.SubFactory(TenantFactory)
    code = factory.Sequence(lambda n: f"type{n}")
    label = factory.Sequence(lambda n: f"Type {n}")


class ServiceCategoryFactory(TenantScopedFactory):
    class Meta:
        model = ServiceCategory

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Category {n}")


class CampaignFactory(TenantScopedFactory):
    class Meta:
        model = Campaign

    tenant = factory.SubFactory(TenantFactory)
    name = "Autumn note"
    subject = "Hello {FirstName}"
    body_html = "<p>Hi {FirstName}, a note from {FractionalName} at {Company}.</p>"


class CampaignRecipientFactory(TenantScopedFactory):
    class Meta:
        model = CampaignRecipient

    tenant = factory.SubFactory(TenantFactory)
    campaign = factory.SubFactory(CampaignFactory, tenant=factory.SelfAttribute("..tenant"))
    contact = factory.SubFactory("tests.factories.ContactFactory",
                                 tenant=factory.SelfAttribute("..tenant"))


class CampaignAttachmentFactory(TenantScopedFactory):
    class Meta:
        model = CampaignAttachment

    tenant = factory.SubFactory(TenantFactory)
    campaign = factory.SubFactory(CampaignFactory, tenant=factory.SelfAttribute("..tenant"))
    stored_file = factory.SubFactory(StoredFileFactory, tenant=factory.SelfAttribute("..tenant"))
    filename = "flyer.pdf"


class EmailSuppressionFactory(TenantScopedFactory):
    class Meta:
        model = EmailSuppression

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory("tests.factories.ContactFactory",
                                 tenant=factory.SelfAttribute("..tenant"))
    category = "marketing"


class EnrollmentFactory(TenantScopedFactory):
    class Meta:
        model = Enrollment

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory("tests.factories.ContactFactory",
                                 tenant=factory.SelfAttribute("..tenant"))
    program = "referral_touches"


class ContactFactory(TenantScopedFactory):
    class Meta:
        model = Contact

    tenant = factory.SubFactory(TenantFactory)
    first_name = factory.Sequence(lambda n: f"First{n}")
    last_name = factory.Sequence(lambda n: f"Last{n}")


class ContactPipelinePositionFactory(TenantScopedFactory):
    class Meta:
        model = ContactPipelinePosition

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory(ContactFactory)
    pipeline = factory.SubFactory(PipelineFactory)
    stage = factory.SubFactory(PipelineStageFactory)


class ReferralFactory(TenantScopedFactory):
    class Meta:
        model = Referral

    tenant = factory.SubFactory(TenantFactory)
    referrer = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"))
    prospect = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"))
    pipeline = factory.SubFactory(PipelineFactory, tenant=factory.SelfAttribute("..tenant"),
                                  kind="sales")
    referred_on = factory.LazyFunction(timezone.localdate)


class ContactEmailFactory(TenantScopedFactory):
    class Meta:
        model = ContactEmail

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory(ContactFactory)
    address = factory.Sequence(lambda n: f"contact{n}@example.invalid")
    is_primary = True


class ContactPhoneFactory(TenantScopedFactory):
    class Meta:
        model = ContactPhone

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory(ContactFactory)
    number = "+15555550100"


class ContactTypeLinkFactory(TenantScopedFactory):
    class Meta:
        model = ContactTypeLink

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory(ContactFactory)
    contact_type = factory.SubFactory(ContactTypeFactory)


class ContactServiceCategoryFactory(TenantScopedFactory):
    class Meta:
        model = ContactServiceCategory

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory(ContactFactory)
    service_category = factory.SubFactory(ServiceCategoryFactory)


class CompanyDomainFactory(TenantScopedFactory):
    class Meta:
        model = CompanyDomain

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(CompanyFactory)
    domain = factory.Sequence(lambda n: f"example{n}.invalid")


class CompanyLocationFactory(TenantScopedFactory):
    class Meta:
        model = CompanyLocation

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(CompanyFactory)
    name = factory.Sequence(lambda n: f"Location {n}")
    position = factory.Sequence(lambda n: n % 5)


class StageChangeFactory(TenantScopedFactory):
    class Meta:
        model = StageChange

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory(ContactFactory)
    pipeline = factory.SubFactory(PipelineFactory)
    to_stage = factory.SubFactory(PipelineStageFactory)


class EmailTemplateFactory(TenantScopedFactory):
    class Meta:
        model = EmailTemplate

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Template {n}")
    kind = "stage"
    subject = "Following up"
    body = "Body text"


class EmailTemplateUseFactory(TenantScopedFactory):
    class Meta:
        model = EmailTemplateUse

    tenant = factory.SubFactory(TenantFactory)
    use = "thanks_won"
    template = factory.SubFactory(EmailTemplateFactory, tenant=factory.SelfAttribute("..tenant"))


class StageAutomationFactory(TenantScopedFactory):
    class Meta:
        model = StageAutomation

    tenant = factory.SubFactory(TenantFactory)
    pipeline = factory.SubFactory(PipelineFactory)
    to_stage = factory.SubFactory(PipelineStageFactory)
    action_type = "create_task"


class StageRuleFiringFactory(TenantScopedFactory):
    class Meta:
        model = "crm.StageRuleFiring"

    tenant = factory.SubFactory(TenantFactory)
    rule = factory.SubFactory(StageAutomationFactory, tenant=factory.SelfAttribute("..tenant"))
    contact = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"))
    pipeline = factory.SelfAttribute("rule.pipeline")
    stay_started_at = factory.LazyFunction(timezone.now)


class PipelineNoticeFactory(TenantScopedFactory):
    class Meta:
        model = "crm.PipelineNotice"

    tenant = factory.SubFactory(TenantFactory)
    recipient = factory.SubFactory(UserFactory)
    text = "A notice"


class EmailThreadFactory(TenantScopedFactory):
    class Meta:
        model = EmailThread

    tenant = factory.SubFactory(TenantFactory)
    thread_token = factory.Sequence(lambda n: f"token{n:020d}")


class EmailMessageFactory(TenantScopedFactory):
    class Meta:
        model = EmailMessage

    tenant = factory.SubFactory(TenantFactory)
    thread = factory.SubFactory(EmailThreadFactory)
    direction = "outbound"
    provider = "postmark"
    from_address = "info@example.invalid"


class MailPreferenceFactory(TenantScopedFactory):
    class Meta:
        model = MailPreference

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)


class DevSendAllowlistEntryFactory(TenantScopedFactory):
    class Meta:
        model = DevSendAllowlistEntry

    tenant = factory.SubFactory(TenantFactory)
    address = factory.Sequence(lambda n: f"allowed{n}@example.invalid")


class GmailConnectionFactory(TenantScopedFactory):
    class Meta:
        model = GmailConnection

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    email_address = factory.Sequence(lambda n: f"gmail{n}@example.invalid")
    scopes = ["gmail.send"]


def _encrypt(value):
    from apps.crm.services.secrets import encrypt

    return encrypt(value)


class MailboxFactory(TenantScopedFactory):
    """A shared mailbox (2026-10-28): its own token on its row."""

    class Meta:
        model = "crm.Mailbox"

    tenant = factory.SubFactory(TenantFactory)
    kind = "shared"
    email_address = factory.Sequence(lambda n: f"shared{n}@example.invalid")
    token_ciphertext = factory.LazyFunction(lambda: _encrypt("refresh-test"))


class MicrosoftConnectionFactory(TenantScopedFactory):
    class Meta:
        model = "crm.MicrosoftConnection"

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    email_address = factory.Sequence(lambda n: f"m365-{n}@example.invalid")
    scopes = ["Mail.Send", "Mail.ReadBasic", "User.Read"]


class CalendarConnectionFactory(TenantScopedFactory):
    class Meta:
        model = "calendars.CalendarConnection"

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    provider = "google"
    email_address = factory.Sequence(lambda n: f"calendar{n}@example.invalid")


class CalendarEventFactory(TenantScopedFactory):
    class Meta:
        model = "calendars.CalendarEvent"

    tenant = factory.SubFactory(TenantFactory)
    connection = factory.SubFactory(CalendarConnectionFactory,
                                    tenant=factory.SelfAttribute("..tenant"))
    provider_event_id = factory.Sequence(lambda n: f"event-{n}")
    title = "A meeting"
    starts_at = factory.LazyFunction(timezone.now)
    ends_at = factory.LazyAttribute(lambda o: o.starts_at + datetime.timedelta(minutes=30))


class CalendarEventMatchFactory(TenantScopedFactory):
    class Meta:
        model = "calendars.CalendarEventMatch"

    tenant = factory.SubFactory(TenantFactory)
    event = factory.SubFactory(CalendarEventFactory, tenant=factory.SelfAttribute("..tenant"))


class CalendarEntryFactory(TenantScopedFactory):
    class Meta:
        model = "calendars.CalendarEntry"

    tenant = factory.SubFactory(TenantFactory)
    source_type = "task"
    source_id = factory.Faker("uuid4", cast_to=None)
    provider_event_id = factory.Sequence(lambda n: f"made-{n}")
    title = "Added"
    starts_at = factory.LazyFunction(timezone.now)


class OutboxMessageFactory(TenantScopedFactory):
    class Meta:
        model = OutboxMessage

    tenant = factory.SubFactory(TenantFactory)
    state = "pending_approval"
    producer = "stage_rule"
    to_address = factory.Sequence(lambda n: f"to{n}@example.invalid")
    from_address = "info@example.invalid"
    subject = "Subject"


class OutboxAttachmentFactory(TenantScopedFactory):
    class Meta:
        model = OutboxAttachment

    tenant = factory.SubFactory(TenantFactory)
    outbox_message = factory.SubFactory(OutboxMessageFactory)
    stored_file = factory.SubFactory(StoredFileFactory)
    filename = "flyer.pdf"


class ImportMappingProfileFactory(TenantScopedFactory):
    class Meta:
        model = ImportMappingProfile

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Profile {n}")


class ImportBatchFactory(TenantScopedFactory):
    class Meta:
        model = ImportBatch

    tenant = factory.SubFactory(TenantFactory)
    filename = "contacts.csv"


class ImportRowFactory(TenantScopedFactory):
    class Meta:
        model = ImportRow

    tenant = factory.SubFactory(TenantFactory)
    import_batch = factory.SubFactory(ImportBatchFactory)
    row_number = factory.Sequence(lambda n: n + 2)
    outcome = "create"


class TaskFactory(TenantScopedFactory):
    class Meta:
        model = Task

    tenant = factory.SubFactory(TenantFactory)
    title = factory.Sequence(lambda n: f"Task {n}")


class NoteFactory(TenantScopedFactory):
    class Meta:
        model = Note

    tenant = factory.SubFactory(TenantFactory)
    body = "Note body"


class NoteFolderFactory(TenantScopedFactory):
    class Meta:
        model = NoteFolder

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Folder {n}")


class NotePinUnlockFactory(TenantScopedFactory):
    class Meta:
        model = NotePinUnlock

    tenant = factory.SubFactory(TenantFactory)
    note = factory.SubFactory(NoteFactory, tenant=factory.SelfAttribute("..tenant"))
    user = factory.SubFactory(UserFactory)
    session_key = factory.Sequence(lambda n: f"session{n:032d}")
    expires_at = factory.LazyFunction(lambda: timezone.now() + timezone.timedelta(minutes=30))


# --- Module 3 -----------------------------------------------------------------

class GoalFactory(TenantScopedFactory):
    class Meta:
        model = Goal

    tenant = factory.SubFactory(TenantFactory)
    title = factory.Sequence(lambda n: f"Goal {n}")


class ProjectFactory(TenantScopedFactory):
    class Meta:
        model = Project

    tenant = factory.SubFactory(TenantFactory)
    title = factory.Sequence(lambda n: f"Project {n}")


class TaskChecklistItemFactory(TenantScopedFactory):
    class Meta:
        model = TaskChecklistItem

    tenant = factory.SubFactory(TenantFactory)
    task = factory.SubFactory(TaskFactory, tenant=factory.SelfAttribute("..tenant"))
    text = factory.Sequence(lambda n: f"Step {n}")


class CommentFactory(TenantScopedFactory):
    class Meta:
        model = Comment

    tenant = factory.SubFactory(TenantFactory)
    task = factory.SubFactory(TaskFactory, tenant=factory.SelfAttribute("..tenant"))
    author = factory.SubFactory(UserFactory)
    body = "Internal by default."


class TaskUpdateFactory(TenantScopedFactory):
    class Meta:
        model = TaskUpdate

    tenant = factory.SubFactory(TenantFactory)
    task = factory.SubFactory(TaskFactory, tenant=factory.SelfAttribute("..tenant"))
    kind = TaskUpdate.Kind.STATUS_CHANGED
    from_value = "not_started"
    to_value = "in_progress"


class StakeholderFactory(TenantScopedFactory):
    class Meta:
        model = Stakeholder

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"))
    task = factory.SubFactory(TaskFactory, tenant=factory.SelfAttribute("..tenant"))


class StakeholderTokenFactory(TenantScopedFactory):
    class Meta:
        model = StakeholderToken

    tenant = factory.SubFactory(TenantFactory)
    stakeholder = factory.SubFactory(StakeholderFactory,
                                     tenant=factory.SelfAttribute("..tenant"))
    token_hash = factory.Sequence(lambda n: f"{n:064d}")
    expires_at = factory.LazyFunction(lambda: timezone.now() + timezone.timedelta(days=30))


class DigestFactory(TenantScopedFactory):
    class Meta:
        model = Digest

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"))
    cadence = "weekly"
    period_start = factory.LazyFunction(lambda: timezone.now() - timezone.timedelta(days=7))
    period_end = factory.LazyFunction(timezone.now)
    send_window_at = factory.LazyFunction(lambda: timezone.now() + timezone.timedelta(days=1))


class DigestItemFactory(TenantScopedFactory):
    class Meta:
        model = DigestItem

    tenant = factory.SubFactory(TenantFactory)
    digest = factory.SubFactory(DigestFactory, tenant=factory.SelfAttribute("..tenant"))
    task_update = factory.SubFactory(TaskUpdateFactory,
                                     tenant=factory.SelfAttribute("..tenant"))


# --- Module 4 -----------------------------------------------------------------

class StrategyTemplateFactory(TenantScopedFactory):
    class Meta:
        model = StrategyTemplate

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Operations {n}")
    discipline = "operations"


class StrategySectionFactory(TenantScopedFactory):
    class Meta:
        model = StrategySection

    tenant = factory.SubFactory(TenantFactory)
    template = factory.SubFactory(StrategyTemplateFactory,
                                  tenant=factory.SelfAttribute("..tenant"))
    code = factory.Sequence(lambda n: f"s{n}")
    title = factory.Sequence(lambda n: f"Section {n}")
    position = factory.Sequence(lambda n: n)


class StrategyQuestionFactory(TenantScopedFactory):
    class Meta:
        model = StrategyQuestion

    tenant = factory.SubFactory(TenantFactory)
    section = factory.SubFactory(StrategySectionFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    template = factory.SelfAttribute("section.template")
    key = factory.Sequence(lambda n: f"q{n}")
    prompt = factory.Sequence(lambda n: f"Question {n}?")


class StrategySessionFactory(TenantScopedFactory):
    class Meta:
        model = StrategySession

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"))
    template = factory.SubFactory(StrategyTemplateFactory,
                                  tenant=factory.SelfAttribute("..tenant"))


class StrategyAnswerFactory(TenantScopedFactory):
    class Meta:
        model = StrategyAnswer

    tenant = factory.SubFactory(TenantFactory)
    session = factory.SubFactory(StrategySessionFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    question_key = factory.Sequence(lambda n: f"q{n}")
    value = factory.LazyFunction(lambda: {"text": "An answer."})


class StrategyMapRowFactory(TenantScopedFactory):
    class Meta:
        model = StrategyMapRow

    tenant = factory.SubFactory(TenantFactory)
    session = factory.SubFactory(StrategySessionFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    bottleneck = factory.Sequence(lambda n: f"Bottleneck {n}")


# ---------------------------------------------- Module 4B — the value report

class GoalMeasurementFactory(TenantScopedFactory):
    class Meta:
        model = GoalMeasurement

    tenant = factory.SubFactory(TenantFactory)
    goal = factory.SubFactory(GoalFactory, tenant=factory.SelfAttribute("..tenant"))
    value = decimal.Decimal("7")
    measured_at = factory.LazyFunction(lambda: timezone.localdate())


class GoalMilestoneFactory(TenantScopedFactory):
    class Meta:
        model = GoalMilestone

    tenant = factory.SubFactory(TenantFactory)
    goal = factory.SubFactory(GoalFactory, tenant=factory.SelfAttribute("..tenant"))
    title = factory.Sequence(lambda n: f"Milestone {n}")


class GoalProposalFactory(TenantScopedFactory):
    class Meta:
        model = GoalProposal

    tenant = factory.SubFactory(TenantFactory)
    client_company = factory.SubFactory(ClientCompanyFactory,
                                        tenant=factory.SelfAttribute("..tenant"))
    title = factory.Sequence(lambda n: f"Proposed goal {n}")


class ClientTeamFactory(TenantScopedFactory):
    class Meta:
        model = ClientTeam

    tenant = factory.SubFactory(TenantFactory)
    client_company = factory.SubFactory(ClientCompanyFactory,
                                        tenant=factory.SelfAttribute("..tenant"))
    name = factory.Sequence(lambda n: f"Team {n}")


class ClientTeamMemberFactory(TenantScopedFactory):
    """A client team member's place on their company's default team. Saving
    the membership is what puts them there (`apps.work.signals`), so the row
    this hands back is that one, at the level asked for, and not a second."""

    class Meta:
        model = ClientTeamMember

    tenant = factory.SubFactory(TenantFactory)
    membership = factory.SubFactory(
        MembershipFactory, tenant=factory.SelfAttribute("..tenant"), role="ECC",
        client_company=factory.SubFactory(ClientCompanyFactory,
                                          tenant=factory.SelfAttribute("..tenant")))
    level = "member"

    @classmethod
    def _create(cls, model_class, *args, **kwargs):
        row = model_class.all_objects.get(membership=kwargs["membership"])
        row.level = kwargs["level"]
        row.save(update_fields=["level", "updated_at"])
        return row


class CompanyGoalOrderFactory(TenantScopedFactory):
    class Meta:
        model = CompanyGoalOrder

    tenant = factory.SubFactory(TenantFactory)
    client_company = factory.SubFactory(ClientCompanyFactory,
                                        tenant=factory.SelfAttribute("..tenant"))


class GoalOrderProposalFactory(TenantScopedFactory):
    class Meta:
        model = GoalOrderProposal

    tenant = factory.SubFactory(TenantFactory)
    client_company = factory.SubFactory(ClientCompanyFactory,
                                        tenant=factory.SelfAttribute("..tenant"))


class GoalResolutionFactory(TenantScopedFactory):
    class Meta:
        model = GoalResolution

    tenant = factory.SubFactory(TenantFactory)
    goal = factory.SubFactory(GoalFactory, tenant=factory.SelfAttribute("..tenant"))
    resolution = GoalResolution.Resolution.PAUSED
    # Never blank: the database itself refuses one (AC-4B.10).
    reason = "Paused while the client hires."


class GoalNarrativeFactory(TenantScopedFactory):
    class Meta:
        model = GoalNarrative

    tenant = factory.SubFactory(TenantFactory)
    goal = factory.SubFactory(GoalFactory, tenant=factory.SelfAttribute("..tenant"))
    proposed_body = "A draft nobody has accepted."


class GoalNarrativeVersionFactory(TenantScopedFactory):
    class Meta:
        model = GoalNarrativeVersion

    tenant = factory.SubFactory(TenantFactory)
    narrative = factory.SubFactory(GoalNarrativeFactory,
                                   tenant=factory.SelfAttribute("..tenant"))
    goal = factory.SelfAttribute("narrative.goal")
    body = "What the client was told."


class GoalReportExportFactory(TenantScopedFactory):
    class Meta:
        model = GoalReportExport

    tenant = factory.SubFactory(TenantFactory)
    goal = factory.SubFactory(GoalFactory, tenant=factory.SelfAttribute("..tenant"))
    client_company = factory.SubFactory(ClientCompanyFactory,
                                        tenant=factory.SelfAttribute("..tenant"))
    stored_file = factory.SubFactory(StoredFileFactory,
                                     tenant=factory.SelfAttribute("..tenant"),
                                     purpose="value_report_pdf",
                                     object_key=factory.Sequence(
                                         lambda n: f"value-report/{n}.pdf"))


class StrategyPathNoteFactory(TenantScopedFactory):
    class Meta:
        model = StrategyPathNote

    tenant = factory.SubFactory(TenantFactory)
    session = factory.SubFactory(StrategySessionFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    path = StrategyPathNote.Path.A
    kind = StrategyPathNote.Kind.PRO
    text = factory.Sequence(lambda n: f"A pro {n}")


class StrategyDiagnosticProposalFactory(TenantScopedFactory):
    class Meta:
        model = StrategyDiagnosticProposal

    tenant = factory.SubFactory(TenantFactory)
    session = factory.SubFactory(StrategySessionFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    rule = StrategyDiagnosticProposal.Rule.LOWEST_RATING
    prompt = factory.Sequence(lambda n: f"A diagnostic question {n}?")


class StrategyStyleExampleFactory(TenantScopedFactory):
    class Meta:
        model = StrategyStyleExample

    tenant = factory.SubFactory(TenantFactory)
    kind = StrategyStyleExample.Kind.MAP_HEADER
    proposed = "Claude's words"
    accepted = "The practice's words"
    source_type = "strategy_map_row"
    source_id = factory.Faker("uuid4", cast_to=None)


class StrategySessionPrepFactory(TenantScopedFactory):
    class Meta:
        model = StrategySessionPrep

    tenant = factory.SubFactory(TenantFactory)
    session = factory.SubFactory(StrategySessionFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    summary = "Their site says they clean commercial kitchens."


class StrategyPrepQuestionFactory(TenantScopedFactory):
    class Meta:
        model = StrategyPrepQuestion

    tenant = factory.SubFactory(TenantFactory)
    prep = factory.SubFactory(StrategySessionPrepFactory,
                              tenant=factory.SelfAttribute("..tenant"))
    session = factory.SelfAttribute("prep.session")
    text = factory.Sequence(lambda n: f"A question {n}")


# ------------------------------------------------ Module 5 — meeting ingestion

class DriveWatchFactory(TenantScopedFactory):
    class Meta:
        model = DriveWatch

    tenant = factory.SubFactory(TenantFactory)
    folder_id = factory.Sequence(lambda n: f"folder-{n}")


class DriveBackfillFactory(TenantScopedFactory):
    class Meta:
        model = DriveBackfill

    tenant = factory.SubFactory(TenantFactory)
    watch = factory.SubFactory(DriveWatchFactory,
                               tenant=factory.SelfAttribute("..tenant"))
    scope = "all"


class DriveWatchFolderFactory(TenantScopedFactory):
    class Meta:
        model = DriveWatchFolder

    tenant = factory.SubFactory(TenantFactory)
    watch = factory.SubFactory(DriveWatchFactory,
                               tenant=factory.SelfAttribute("..tenant"))
    folder_id = factory.Sequence(lambda n: f"meet-folder-{n}")
    folder_name = "Google Meet"


class DriveExclusionFactory(TenantScopedFactory):
    class Meta:
        model = DriveExclusion

    tenant = factory.SubFactory(TenantFactory)
    watch = factory.SubFactory(DriveWatchFactory,
                               tenant=factory.SelfAttribute("..tenant"))
    pattern = "AoA"


class MeetingSourceFileFactory(TenantScopedFactory):
    class Meta:
        model = MeetingSourceFile

    tenant = factory.SubFactory(TenantFactory)
    drive_file_id = factory.Sequence(lambda n: f"file-{n}")
    drive_version = "1"
    name = factory.Sequence(lambda n: f"Meeting notes {n}")
    mime_type = "application/vnd.google-apps.document"
    drive_file_owner_email = "bryan@getexecutivesnow.test"
    text = "Dana said she would send the margin breakdown."


class MeetingProposalFactory(TenantScopedFactory):
    class Meta:
        model = MeetingProposal

    tenant = factory.SubFactory(TenantFactory)
    source_file = factory.SubFactory(MeetingSourceFileFactory,
                                     tenant=factory.SelfAttribute("..tenant"))
    title = factory.Sequence(lambda n: f"A meeting {n}")


class ProposalItemFactory(TenantScopedFactory):
    class Meta:
        model = ProposalItem

    tenant = factory.SubFactory(TenantFactory)
    proposal = factory.SubFactory(MeetingProposalFactory,
                                  tenant=factory.SelfAttribute("..tenant"))
    kind = ProposalItem.Kind.ACTION_ITEM
    source_excerpt = "Dana said she would send the margin breakdown."
    payload = factory.LazyFunction(lambda: {"text": "Send the margin breakdown"})


class CommitmentFactory(TenantScopedFactory):
    class Meta:
        model = Commitment

    tenant = factory.SubFactory(TenantFactory)
    contact = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"))
    owner_name = "Dana Reyes"
    owner_kind = "prospect"
    text = "Send the Q3 margin breakdown"
    outcome = "record_only"


class MeetingFactory(TenantScopedFactory):
    class Meta:
        model = Meeting

    tenant = factory.SubFactory(TenantFactory)
    title = factory.Sequence(lambda n: f"A meeting {n}")


class MeetingParticipantFactory(TenantScopedFactory):
    class Meta:
        model = MeetingParticipant

    tenant = factory.SubFactory(TenantFactory)
    meeting = factory.SubFactory(MeetingFactory, tenant=factory.SelfAttribute("..tenant"))
    contact = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"))


class UnmatchedInboundFactory(TenantScopedFactory):
    class Meta:
        model = UnmatchedInbound

    tenant = factory.SubFactory(TenantFactory)
    provider = "gmail"
    provider_message_id = factory.Sequence(lambda n: f"unmatched-{n}")
    from_address = factory.Sequence(lambda n: f"stranger{n}@elsewhere.invalid")
    subject = "Re: Your progress report"
    body_text = "Can you send me the detail?"
    body_stripped = "Can you send me the detail?"
    reason = "no thread, and no contact holds that address"


class EmailAttachmentFactory(TenantScopedFactory):
    class Meta:
        model = EmailAttachment

    tenant = factory.SubFactory(TenantFactory)
    message = factory.SubFactory(EmailMessageFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    stored_file = factory.SubFactory(StoredFileFactory,
                                     tenant=factory.SelfAttribute("..tenant"))
    filename = "q3-margin.csv"


# --- P2: the platform layer ---

class AgreementAcceptanceFactory(TenantScopedFactory):
    class Meta:
        model = AgreementAcceptance

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    version = "v4"
    text_sha256 = "0" * 64


class FeedbackFactory(TenantScopedFactory):
    class Meta:
        model = Feedback

    tenant = factory.SubFactory(TenantFactory)
    practice_name = factory.SelfAttribute("tenant.name")
    submitted_by = factory.SubFactory(UserFactory)
    role = "FF"
    doing = "Approving a digest"
    happened = "The button did nothing"
    expected = "The digest to be approved"
    page_url = "/digests"


class DuplicateDismissalFactory(TenantScopedFactory):
    """A pair said not to be duplicates, stored in id order."""

    class Meta:
        model = DuplicateDismissal

    class Params:
        pair = factory.LazyAttribute(lambda o: sorted(
            [ContactFactory(tenant=o.tenant), ContactFactory(tenant=o.tenant)],
            key=lambda c: str(c.pk)))

    tenant = factory.SubFactory(TenantFactory)
    contact_a = factory.LazyAttribute(lambda o: o.pair[0])
    contact_b = factory.LazyAttribute(lambda o: o.pair[1])


# --- P4A: client invoicing ---

class InvoiceSettingsFactory(TenantScopedFactory):
    class Meta:
        model = "billing.InvoiceSettings"

    tenant = factory.SubFactory(TenantFactory)
    pay_instructions = "Pay by bank transfer to the account on file."


class PaymentAccountFactory(TenantScopedFactory):
    class Meta:
        model = "billing.PaymentAccount"

    tenant = factory.SubFactory(TenantFactory)


class ClientInvoiceFactory(TenantScopedFactory):
    class Meta:
        model = "billing.ClientInvoice"

    tenant = factory.SubFactory(TenantFactory)
    client_company = factory.SubFactory(ClientCompanyFactory,
                                        tenant=factory.SelfAttribute("..tenant"))
    contact = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"),
                                 company=factory.SelfAttribute("..client_company"))
    issue_date = factory.LazyFunction(lambda: __import__("datetime").date(2026, 10, 1))
    due_date = factory.LazyFunction(lambda: __import__("datetime").date(2026, 10, 16))


class PaymentAttemptFactory(TenantScopedFactory):
    class Meta:
        model = "billing.PaymentAttempt"

    tenant = factory.SubFactory(TenantFactory)
    invoice = factory.SubFactory(ClientInvoiceFactory, tenant=factory.SelfAttribute("..tenant"))
    amount_cents = 1000
    status = "declined"


class ClientPaymentMethodFactory(TenantScopedFactory):
    class Meta:
        model = "billing.ClientPaymentMethod"

    tenant = factory.SubFactory(TenantFactory)
    client_company = factory.SubFactory(ClientCompanyFactory,
                                        tenant=factory.SelfAttribute("..tenant"))
    vault_id = factory.Sequence(lambda n: str(90000 + n))
    brand = "Visa"
    last4 = "1111"
    exp_month = 10
    exp_year = 2029


class AutopayConsentFactory(TenantScopedFactory):
    class Meta:
        model = "billing.AutopayConsent"

    tenant = factory.SubFactory(TenantFactory)
    client_company = factory.SubFactory(ClientCompanyFactory,
                                        tenant=factory.SelfAttribute("..tenant"))
    consented_by = factory.SubFactory(UserFactory)
    consented_at = factory.LazyFunction(timezone.now)
    wording = "I authorize it."
    wording_version = "2026-10-21"


def _beta_plan():
    from apps.billing.models import BillingPlan

    return BillingPlan.objects.get_or_create(
        code="beta_at_cost", defaults={"name": "Beta at cost", "price_cents": 2000})[0]


def _addon():
    from apps.billing.models import BillingAddon

    return BillingAddon.objects.get_or_create(
        code="bookkeeping", defaults={"name": "Bookkeeping", "price_cents": 2500})[0]


class PracticeSubscriptionFactory(TenantScopedFactory):
    class Meta:
        model = "billing.PracticeSubscription"

    tenant = factory.SubFactory(TenantFactory)
    plan = factory.LazyFunction(_beta_plan)


class PracticeSubscriptionAddonFactory(TenantScopedFactory):
    class Meta:
        model = "billing.PracticeSubscriptionAddon"

    tenant = factory.SubFactory(TenantFactory)
    subscription = factory.SubFactory(PracticeSubscriptionFactory,
                                      tenant=factory.SelfAttribute("..tenant"))
    addon = factory.LazyFunction(_addon)
    added_at = factory.LazyFunction(timezone.now)
    charged_from = factory.LazyFunction(lambda: timezone.localdate().replace(day=1))


class PracticeInvoiceFactory(TenantScopedFactory):
    class Meta:
        model = "billing.PracticeInvoice"

    tenant = factory.SubFactory(TenantFactory)
    number = factory.Sequence(lambda n: f"ENH-TEST-{n:05d}")
    period_start = factory.Sequence(lambda n: datetime.date(2020 + n // 12, n % 12 + 1, 1))
    period_end = factory.LazyAttribute(lambda o: o.period_start.replace(day=28))
    total_cents = 2000
    subtotal_cents = 2000
    issued_at = factory.LazyFunction(timezone.now)
    due_at = factory.LazyFunction(timezone.now)


class PracticeInvoiceLineFactory(TenantScopedFactory):
    class Meta:
        model = "billing.PracticeInvoiceLine"

    tenant = factory.SubFactory(TenantFactory)
    invoice = factory.SubFactory(PracticeInvoiceFactory, tenant=factory.SelfAttribute("..tenant"))
    description = "Beta at cost"
    amount_cents = 2000


class ClientInvoiceLineFactory(TenantScopedFactory):
    class Meta:
        model = "billing.ClientInvoiceLine"

    tenant = factory.SubFactory(TenantFactory)
    invoice = factory.SubFactory(ClientInvoiceFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    description = "Monthly retainer"
    unit_price_cents = 500000
    amount_cents = 500000


class ClientInvoiceScheduleFactory(TenantScopedFactory):
    class Meta:
        model = "billing.ClientInvoiceSchedule"

    tenant = factory.SubFactory(TenantFactory)
    client_company = factory.SubFactory(ClientCompanyFactory,
                                        tenant=factory.SelfAttribute("..tenant"))
    contact = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"),
                                 company=factory.SelfAttribute("..client_company"))
    day_of_month = 1
    next_on = factory.LazyFunction(lambda: __import__("datetime").date(2026, 11, 1))


class BillingAgreementFactory(TenantScopedFactory):
    """A client owner's agreement to automatic billing (2026-11-17)."""

    class Meta:
        model = "billing.BillingAgreement"

    tenant = factory.SubFactory(TenantFactory)
    schedule = factory.SubFactory(
        ClientInvoiceScheduleFactory, tenant=factory.SelfAttribute("..tenant"), mode="auto",
        days_of_month=[1, 15],
        first_billing_on=factory.LazyFunction(lambda: __import__("datetime").date(2026, 12, 1)))
    client_company = factory.SelfAttribute("schedule.client_company")
    agreed_by = factory.SubFactory(UserFactory)
    agreed_at = factory.LazyFunction(timezone.now)
    wording = "I agree."
    wording_version = "2026-11-17"


class ClientPaymentFactory(TenantScopedFactory):
    class Meta:
        model = "billing.ClientPayment"

    tenant = factory.SubFactory(TenantFactory)
    invoice = factory.SubFactory(ClientInvoiceFactory,
                                 tenant=factory.SelfAttribute("..tenant"),
                                 total_cents=500000)
    amount_cents = 100000
    paid_on = factory.LazyFunction(lambda: __import__("datetime").date(2026, 10, 5))


class CardRefundFactory(TenantScopedFactory):
    """A refund of a client's card payment (2026-11-16)."""

    class Meta:
        model = "billing.CardRefund"

    tenant = factory.SubFactory(TenantFactory)
    payment = factory.SubFactory(ClientPaymentFactory, tenant=factory.SelfAttribute("..tenant"),
                                 method="card", nmi_transaction_id=factory.Sequence(
                                     lambda n: str(70000 + n)))
    invoice = factory.SelfAttribute("payment.invoice")
    kind = "refund"
    status = "done"
    amount_cents = 1000
    reason = "Agreed with the client."
    against_transaction_id = factory.SelfAttribute("payment.nmi_transaction_id")
    environment = "sandbox"


# --- P5: the books ---

class FinanceAccountFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceAccount"

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Checking {n}")
    opening_on = factory.LazyFunction(lambda: __import__("datetime").date(2026, 1, 1))


class FinanceCategoryFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceCategory"

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Category {n}")
    type = "expense"


class FinanceSettingsFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceSettings"

    tenant = factory.SubFactory(TenantFactory)


class FinanceEntryFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceEntry"

    tenant = factory.SubFactory(TenantFactory)
    kind = "expense"
    direction = "out"
    amount_cents = 12500
    on_date = factory.LazyFunction(lambda: __import__("datetime").date(2026, 10, 1))
    account = factory.SubFactory(FinanceAccountFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    category = factory.SubFactory(FinanceCategoryFactory,
                                  tenant=factory.SelfAttribute("..tenant"))
    description = "Software subscription"


# --- P5, second stop: the import and rules ---

class FinanceRuleFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceRule"

    tenant = factory.SubFactory(TenantFactory)
    contains = factory.Sequence(lambda n: f"VENDOR {n}")
    treat_as = "ignore"


class FinanceImportProfileFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceImportProfile"

    tenant = factory.SubFactory(TenantFactory)
    account = factory.SubFactory(FinanceAccountFactory,
                                 tenant=factory.SelfAttribute("..tenant"))


class FinanceImportBatchFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceImportBatch"

    tenant = factory.SubFactory(TenantFactory)
    account = factory.SubFactory(FinanceAccountFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    filename = "export.csv"


class FinanceImportRowFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceImportRow"

    tenant = factory.SubFactory(TenantFactory)
    batch = factory.SubFactory(FinanceImportBatchFactory,
                               tenant=factory.SelfAttribute("..tenant"))
    row_number = 2
    outcome = "new"


class StrategyCallNotesFactory(TenantScopedFactory):
    class Meta:
        model = "strategy.StrategyCallNotes"

    tenant = factory.SubFactory(TenantFactory)
    session = factory.SubFactory(StrategySessionFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    text = "Call notes."
    source = "pasted"


# --- P6 M1, first stop: the category tree ---

class FinanceCategoryChangeFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceCategoryChange"

    tenant = factory.SubFactory(TenantFactory)
    kind = "merge"
    from_category = factory.SubFactory(FinanceCategoryFactory,
                                       tenant=factory.SelfAttribute("..tenant"))
    to_category = factory.SubFactory(FinanceCategoryFactory,
                                     tenant=factory.SelfAttribute("..tenant"))
    entries_moved = 3


# --- P6 M1, second stop: reconciliation and month close ---

class FinanceReconciliationFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceReconciliation"

    tenant = factory.SubFactory(TenantFactory)
    account = factory.SubFactory(FinanceAccountFactory,
                                 tenant=factory.SelfAttribute("..tenant"))
    month = factory.LazyFunction(lambda: __import__("datetime").date(2026, 9, 1))
    statement_on = factory.LazyFunction(lambda: __import__("datetime").date(2026, 9, 30))
    statement_balance_cents = 0
    starting_balance_cents = 0


class FinanceClearedFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceCleared"

    tenant = factory.SubFactory(TenantFactory)
    reconciliation = factory.SubFactory(FinanceReconciliationFactory,
                                        tenant=factory.SelfAttribute("..tenant"))
    entry = factory.SubFactory(FinanceEntryFactory,
                               tenant=factory.SelfAttribute("..tenant"))
    account = factory.SelfAttribute("entry.account")


class FinanceMonthCloseFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceMonthClose"

    tenant = factory.SubFactory(TenantFactory)
    month = factory.LazyFunction(lambda: __import__("datetime").date(2026, 9, 1))
    closed_at = factory.LazyFunction(lambda: __import__("django.utils.timezone",
                                                        fromlist=["now"]).now())


class FinanceGuideFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceGuide"

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    guided = True


class GettingStartedDismissalFactory(TenantScopedFactory):
    class Meta:
        model = "tenancy.GettingStartedDismissal"

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    never = True


class FinanceYearFactsFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceYearFacts"

    tenant = factory.SubFactory(TenantFactory)
    year = 2026
    total_miles = 12000


class FinanceForecastSettingsFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceForecastSettings"

    tenant = factory.SubFactory(TenantFactory)
    floor_cents = 1500000


class FinanceForecastPlannedFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceForecastPlanned"

    tenant = factory.SubFactory(TenantFactory)
    description = "A new hire"
    direction = "out"
    amount_cents = 650000
    on_date = factory.LazyFunction(lambda: __import__("datetime").date(2026, 12, 1))


class FinanceForecastAdjustmentFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceForecastAdjustment"

    tenant = factory.SubFactory(TenantFactory)
    line_key = "pattern:expense|out|x|y|text|rent"
    label = "Rent"
    kind = "not_regular"


class FinanceForecastSnapshotFactory(TenantScopedFactory):
    class Meta:
        model = "finance.FinanceForecastSnapshot"

    tenant = factory.SubFactory(TenantFactory)
    month = factory.LazyFunction(lambda: __import__("datetime").date(2026, 9, 1))
    taken_on = factory.LazyFunction(lambda: __import__("datetime").date(2026, 9, 1))
    forecast = {"start_cents": 0, "in_cents": 0, "out_cents": 0, "end_cents": 0, "by": {}}


# --- Bank feeds (docs/p6_bank_feeds.md) ---

class BankConnectionFactory(TenantScopedFactory):
    class Meta:
        model = "finance.BankConnection"

    tenant = factory.SubFactory(TenantFactory)
    item_id = factory.Sequence(lambda n: f"item-factory-{n}")
    institution_name = "Factory Bank"


class BankFeedAccountFactory(TenantScopedFactory):
    class Meta:
        model = "finance.BankFeedAccount"

    tenant = factory.SubFactory(TenantFactory)
    connection = factory.SubFactory(BankConnectionFactory,
                                    tenant=factory.SelfAttribute("..tenant"))
    provider_account_id = factory.Sequence(lambda n: f"acct-factory-{n}")
    name = "Factory checking"


class BankFeedTransactionFactory(TenantScopedFactory):
    class Meta:
        model = "finance.BankFeedTransaction"

    tenant = factory.SubFactory(TenantFactory)
    feed_account = factory.SubFactory(BankFeedAccountFactory,
                                      tenant=factory.SelfAttribute("..tenant"))
    provider_transaction_id = factory.Sequence(lambda n: f"txn-factory-{n}")
    on_date = factory.LazyFunction(lambda: __import__("datetime").date(2026, 10, 1))
    amount_cents = 1000
    direction = "out"
    outcome = "ignore"


# --- M5 part 1: the KPI scorecard ---

class ScorecardFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.Scorecard"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))


class ScorecardPageFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.ScorecardPage"

    tenant = factory.SubFactory(TenantFactory)
    scorecard = factory.SubFactory(ScorecardFactory, tenant=factory.SelfAttribute("..tenant"))
    name = factory.Sequence(lambda n: f"Page {n}")


class KpiFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.Kpi"

    tenant = factory.SubFactory(TenantFactory)
    page = factory.SubFactory(ScorecardPageFactory, tenant=factory.SelfAttribute("..tenant"))
    scorecard = factory.SelfAttribute("page.scorecard")
    name = factory.Sequence(lambda n: f"KPI {n}")
    kind = "count"


class KpiMonthTargetFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiMonthTarget"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    month = 1
    value = 10


class KpiPersonFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiPerson"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    membership = factory.SubFactory(
        MembershipFactory, tenant=factory.SelfAttribute("..tenant"), role="ECC",
        client_company=factory.SelfAttribute("..kpi.scorecard.company"))


class KpiReadingFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiReading"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    period_start = factory.Sequence(lambda n: datetime.date(2026, 1, 5) + datetime.timedelta(days=7 * n))
    value = 10
    entered_at = factory.LazyFunction(timezone.now)


class KpiReadingChangeFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiReadingChange"

    tenant = factory.SubFactory(TenantFactory)
    reading = factory.SubFactory(KpiReadingFactory, tenant=factory.SelfAttribute("..tenant"))
    value = 10


class KpiFeedFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiFeed"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    spreadsheet_id = "1AbCdEfGhIjKlMnOpQrStUvWxYz0123456789abcd"
    tab = "Data"
    date_column = "A"
    value_column = "B"


class KpiReminderFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiReminder"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    period_start = factory.Sequence(lambda n: datetime.date(2026, 1, 5) + datetime.timedelta(days=7 * n))
    recipient = factory.SubFactory(UserFactory)


class BonusPlanFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.BonusPlan"

    tenant = factory.SubFactory(TenantFactory)
    scorecard = factory.SubFactory(ScorecardFactory, tenant=factory.SelfAttribute("..tenant"))
    series = factory.Faker("uuid4", cast_to=None)
    name = factory.Sequence(lambda n: f"Bonus plan {n}")
    period_start = factory.Sequence(lambda n: datetime.date(2026, 1, 1).replace(
        year=2026 + n // 12, month=n % 12 + 1))
    amount = decimal.Decimal("600.00")


class BonusComponentFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.BonusComponent"

    tenant = factory.SubFactory(TenantFactory)
    plan = factory.SubFactory(BonusPlanFactory, tenant=factory.SelfAttribute("..tenant"))
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"), per_person=True)
    weight = decimal.Decimal("50.00")


class BonusPersonFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.BonusPerson"

    tenant = factory.SubFactory(TenantFactory)
    plan = factory.SubFactory(BonusPlanFactory, tenant=factory.SelfAttribute("..tenant"))
    membership = factory.SubFactory(
        MembershipFactory, tenant=factory.SelfAttribute("..tenant"), role="ECC",
        client_company=factory.SelfAttribute("..plan.scorecard.company"))


class BonusUnitRuleFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.BonusUnitRule"

    tenant = factory.SubFactory(TenantFactory)
    plan = factory.SubFactory(BonusPlanFactory, tenant=factory.SelfAttribute("..tenant"))
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    rate = decimal.Decimal("5.0000")


class BonusTeamFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.BonusTeam"

    tenant = factory.SubFactory(TenantFactory)
    plan = factory.SubFactory(BonusPlanFactory, tenant=factory.SelfAttribute("..tenant"))
    team = factory.SubFactory(ClientTeamFactory, tenant=factory.SelfAttribute("..tenant"),
                              client_company=factory.SelfAttribute("..plan.scorecard.company"))


class BonusResultFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.BonusResult"

    tenant = factory.SubFactory(TenantFactory)
    plan = factory.SubFactory(BonusPlanFactory, tenant=factory.SelfAttribute("..tenant"))
    membership = factory.SubFactory(
        MembershipFactory, tenant=factory.SelfAttribute("..tenant"), role="ECC",
        client_company=factory.SelfAttribute("..plan.scorecard.company"))
    name = "Someone"
    full_amount = decimal.Decimal("600.00")
    earned = decimal.Decimal("300.00")


class BonusReopenFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.BonusReopen"

    tenant = factory.SubFactory(TenantFactory)
    plan = factory.SubFactory(BonusPlanFactory, tenant=factory.SelfAttribute("..tenant"))


# --- Pipeline part 3: follow-ups; P4 §4: the NMI read-back ---

class FollowUpFactory(TenantScopedFactory):
    class Meta:
        model = "crm.FollowUp"

    tenant = factory.SubFactory(TenantFactory)
    stage = factory.SubFactory(PipelineStageFactory, tenant=factory.SelfAttribute("..tenant"))


class FollowUpStepFactory(TenantScopedFactory):
    class Meta:
        model = "crm.FollowUpStep"

    tenant = factory.SubFactory(TenantFactory)
    follow_up = factory.SubFactory(FollowUpFactory, tenant=factory.SelfAttribute("..tenant"))
    position = 1
    template = factory.SubFactory(EmailTemplateFactory, tenant=factory.SelfAttribute("..tenant"))
    days_after = 3


class FollowUpRunFactory(TenantScopedFactory):
    class Meta:
        model = "crm.FollowUpRun"

    tenant = factory.SubFactory(TenantFactory)
    follow_up = factory.SubFactory(FollowUpFactory, tenant=factory.SelfAttribute("..tenant"))
    contact = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"))
    stage = factory.SelfAttribute("follow_up.stage")


class FollowUpRunStepFactory(TenantScopedFactory):
    class Meta:
        model = "crm.FollowUpRunStep"

    tenant = factory.SubFactory(TenantFactory)
    run = factory.SubFactory(FollowUpRunFactory, tenant=factory.SelfAttribute("..tenant"))
    position = 1


class NmiEventFactory(TenantScopedFactory):
    class Meta:
        model = "billing.NmiEvent"

    tenant = factory.SubFactory(TenantFactory)
    event_id = factory.Sequence(lambda n: f"{9000 + n}:refund:20261020120000")
    kind = "refund"
    action_type = "refund"
    transaction_id = factory.Sequence(lambda n: str(9000 + n))
    amount_cents = 1000
    happened_at = factory.LazyFunction(timezone.now)
    outcome = "unmatched"


# --- M5 part 4: Track PMS ---

class TrackConnectionFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.TrackConnection"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    domain = "acme.trackhs.com"


class KpiFeedValueFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiFeedValue"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    key = "column:total homeowners:last"
    period_start = factory.Sequence(lambda n: datetime.date(2026, 1, 5) + datetime.timedelta(days=7 * n))
    value = 108
    read_at = factory.LazyFunction(timezone.now)


class KpiTrackFeedFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiTrackFeed"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    measure = "occupancy"


class KpiAppFeedFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiAppFeed"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    measure = "new_leads"


# --- M5 part 5: HubSpot ---

class HubSpotConnectionFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.HubSpotConnection"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))


class KpiHubSpotFeedFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiHubSpotFeed"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    measure = "deals_won"


# --- M5 part 6: Besty ---

class BestyConnectionFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.BestyConnection"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))


class KpiBestyFeedFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiBestyFeed"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    measure = "reviews_received"


# --- The Notices list and browser notifications (2026-10-26) ---

class NoticeFactory(TenantScopedFactory):
    class Meta:
        model = "notify.Notice"

    tenant = factory.SubFactory(TenantFactory)
    recipient = factory.SubFactory(UserFactory)
    kind = "notice"
    title = "Pipeline"
    text = "Something to know"


class PushSubscriptionFactory(TenantScopedFactory):
    class Meta:
        model = "notify.PushSubscription"

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)
    endpoint = factory.Sequence(lambda n: f"https://fcm.googleapis.com/fcm/send/{n}")
    p256dh = "p" * 80
    auth = "a" * 22


class PushPreferenceFactory(TenantScopedFactory):
    class Meta:
        model = "notify.PushPreference"

    tenant = factory.SubFactory(TenantFactory)
    user = factory.SubFactory(UserFactory)


# ------------------------------------------------------------- e-signature

class DocumentTemplateFactory(TenantScopedFactory):
    class Meta:
        model = "esign.DocumentTemplate"

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Template {n}")
    title = "Proposal"
    body = "# Scope of work\n{Scope}\n\n# Fee\n{Fee}"


class DocumentFactory(TenantScopedFactory):
    """A draft to a contact at a company, both in the document's practice."""

    class Meta:
        model = "esign.Document"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    signer = factory.SubFactory(ContactFactory, tenant=factory.SelfAttribute("..tenant"),
                                company=factory.SelfAttribute("..company"))
    title = factory.Sequence(lambda n: f"Document {n}")
    source = "upload"
    signer_name = "Signer"
    signer_email = factory.Sequence(lambda n: f"signer{n}@example.invalid")


class SignatureFactory(TenantScopedFactory):
    class Meta:
        model = "esign.Signature"

    tenant = factory.SubFactory(TenantFactory)
    document = factory.SubFactory(DocumentFactory, tenant=factory.SelfAttribute("..tenant"))
    role = "signer"
    name = "Signer"
    email = "signer@example.invalid"
    method = "typed"
    typed_text = "Signer"
    consent_version = "2026-10-29"
    consent_text = "I agree."
    signed_at = factory.LazyFunction(timezone.now)
    pdf_sha256 = "0" * 64


# --- Google reviews (docs/google_reviews_feed.md) ---

class GoogleReviewsConnectionFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.GoogleReviewsConnection"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    account_name = "accounts/100"
    location_name = "locations/200"
    location_title = "Factory location"


class GoogleReviewFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.GoogleReview"

    tenant = factory.SubFactory(TenantFactory)
    connection = factory.SubFactory(GoogleReviewsConnectionFactory,
                                    tenant=factory.SelfAttribute("..tenant"))
    review_id = factory.Sequence(lambda n: f"review-{n}")
    star_rating = 5
    created_on_google = factory.LazyFunction(
        lambda: __import__("django.utils.timezone", fromlist=["now"]).now())
    updated_on_google = factory.SelfAttribute("created_on_google")


class KpiReviewsFeedFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiReviewsFeed"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    measure = "new_reviews"



# ---------------------------------------------------------- P7: AI apps, AI actions

class AiAppClientFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = "aiconnect.AiAppClient"

    client_id = factory.Sequence(lambda n: f"client-{n}")
    client_name = "Claude"
    redirect_uris = ["https://claude.ai/api/mcp/auth_callback"]


class AiAppConnectionFactory(TenantScopedFactory):
    class Meta:
        model = "aiconnect.AiAppConnection"

    tenant = factory.SubFactory(TenantFactory)
    client = factory.SubFactory(AiAppClientFactory)
    membership = factory.SubFactory(MembershipFactory, tenant=factory.SelfAttribute("..tenant"))
    user = factory.SelfAttribute("membership.user")
    role = factory.SelfAttribute("membership.role")
    app_name = "Claude"


class AiAppCodeFactory(TenantScopedFactory):
    class Meta:
        model = "aiconnect.AiAppCode"

    tenant = factory.SubFactory(TenantFactory)
    connection = factory.SubFactory(AiAppConnectionFactory, tenant=factory.SelfAttribute("..tenant"))
    code_hash = factory.Sequence(lambda n: f"{n:064d}")
    redirect_uri = "https://claude.ai/api/mcp/auth_callback"
    code_challenge = "x" * 43
    expires_at = factory.LazyFunction(lambda: timezone.now() + datetime.timedelta(minutes=10))


class AiAppTokenFactory(TenantScopedFactory):
    class Meta:
        model = "aiconnect.AiAppToken"

    tenant = factory.SubFactory(TenantFactory)
    connection = factory.SubFactory(AiAppConnectionFactory, tenant=factory.SelfAttribute("..tenant"))
    kind = "access"
    token_hash = factory.Sequence(lambda n: f"t{n:063d}")
    expires_at = factory.LazyFunction(lambda: timezone.now() + datetime.timedelta(hours=1))


class AiActionSettingFactory(TenantScopedFactory):
    class Meta:
        model = "tenancy.AiActionSetting"

    tenant = factory.SubFactory(TenantFactory)
    action = factory.Sequence(lambda n: f"action_{n}")
    runs_in = "app"
    tier = "standard"


# P8: Command Centers.
class PracticeCenterFactory(TenantScopedFactory):
    class Meta:
        model = "centers.PracticeCenter"

    tenant = factory.SubFactory(TenantFactory)
    center = factory.Sequence(lambda n: f"center_{n}")
    enabled_at = factory.LazyFunction(timezone.now)


class PlaybookFactory(TenantScopedFactory):
    class Meta:
        model = "centers.Playbook"

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Playbook {n}")
    outline = "Goal: A goal\n## A project | week 1\n- A task | week 1 | practice\n"


class PlaybookRunFactory(TenantScopedFactory):
    class Meta:
        model = "centers.PlaybookRun"

    tenant = factory.SubFactory(TenantFactory)
    playbook = factory.SubFactory(PlaybookFactory, tenant=factory.SelfAttribute("..tenant"))
    company = factory.SubFactory(CompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    start_date = factory.LazyFunction(lambda: timezone.localdate())


class LibraryRecordFactory(TenantScopedFactory):
    class Meta:
        model = "centers.LibraryRecord"

    tenant = factory.SubFactory(TenantFactory)
    kind = "note"
    source_type = "note"
    source_id = factory.LazyFunction(uuid.uuid4)
    recorded_at = factory.LazyFunction(timezone.now)


class KpiLibraryEntryFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiLibraryEntry"

    tenant = factory.SubFactory(TenantFactory)
    page = "operations"
    name = factory.Sequence(lambda n: f"Library KPI {n}")
    kind = "number"


# --- P11: the plans engine ------------------------------------------------------

class PlanItemFactory(TenantScopedFactory):
    class Meta:
        model = "plans.PlanItem"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    horizon = "quarter"
    period_start = datetime.date(2026, 10, 1)
    title = factory.Sequence(lambda n: f"Plan item {n}")


class PlanItemTaskFactory(TenantScopedFactory):
    class Meta:
        model = "plans.PlanItemTask"

    tenant = factory.SubFactory(TenantFactory)
    item = factory.SubFactory(PlanItemFactory, tenant=factory.SelfAttribute("..tenant"))
    task = factory.SubFactory(TaskFactory, tenant=factory.SelfAttribute("..tenant"))


class PlanItemKpiFactory(TenantScopedFactory):
    class Meta:
        model = "plans.PlanItemKpi"

    tenant = factory.SubFactory(TenantFactory)
    item = factory.SubFactory(PlanItemFactory, tenant=factory.SelfAttribute("..tenant"))
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))


class PlanCloseFactory(TenantScopedFactory):
    class Meta:
        model = "plans.PlanClose"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    horizon = "week"
    period_start = factory.Sequence(lambda n: datetime.date(2026, 1, 5)
                                    + datetime.timedelta(days=7 * n))
    summary = "Week of January 5. 3 of 4 tasks done."


# --- P12: the worksheet engine ---------------------------------------------------

class ToolFactory(TenantScopedFactory):
    class Meta:
        model = "tools.Tool"

    tenant = factory.SubFactory(TenantFactory)
    name = factory.Sequence(lambda n: f"Tool {n}")
    definition = factory.LazyFunction(lambda: {"sections": [{"title": "Numbers", "fields": [
        {"key": "a", "label": "A", "type": "number"}]}], "results": []})


class ToolRunFactory(TenantScopedFactory):
    class Meta:
        model = "tools.ToolRun"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    tool_key = "ops_bottleneck"
    tool_name = "Bottleneck finder"
    name = factory.Sequence(lambda n: f"Run {n}")
    run_date = datetime.date(2026, 11, 13)
    definition = factory.LazyFunction(dict)


# --- P13: the connector rails ----------------------------------------------------

class KpiWebhookFeedFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiWebhookFeed"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    secret_hash = factory.Sequence(lambda n: f"{n:064d}")


class CompanyWebhookFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.CompanyWebhook"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    secret_hash = factory.Sequence(lambda n: f"c{n:063d}")


class WebhookDeliveryFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.WebhookDelivery"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    what = "Week of November 9: saved, now 12."


class McpConnectionFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.McpConnection"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    name = "Helpdesk"
    url = "https://mcp.example.com/mcp"


class KpiMcpFeedFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiMcpFeed"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    connection = factory.SubFactory(McpConnectionFactory, tenant=factory.SelfAttribute("..tenant"))
    tool = "count"


class ApiConnectionFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.ApiConnection"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    name = "Billing"
    base_url = "https://api.example.com"


class KpiApiFeedFactory(TenantScopedFactory):
    class Meta:
        model = "scorecard.KpiApiFeed"

    tenant = factory.SubFactory(TenantFactory)
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))
    connection = factory.SubFactory(ApiConnectionFactory, tenant=factory.SelfAttribute("..tenant"))


# --- P10: the SOP studio ----------------------------------------------------------

class SopFactory(TenantScopedFactory):
    class Meta:
        model = "sops.Sop"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    title = factory.Sequence(lambda n: f"SOP {n}")
    steps = factory.LazyFunction(lambda: [{"text": "Do the first thing", "role": "",
                                           "warning": "", "images": []}])


class SopKpiFactory(TenantScopedFactory):
    class Meta:
        model = "sops.SopKpi"

    tenant = factory.SubFactory(TenantFactory)
    sop = factory.SubFactory(SopFactory, tenant=factory.SelfAttribute("..tenant"))
    kpi = factory.SubFactory(KpiFactory, tenant=factory.SelfAttribute("..tenant"))


class SopAudienceTeamFactory(TenantScopedFactory):
    class Meta:
        model = "sops.SopAudienceTeam"

    tenant = factory.SubFactory(TenantFactory)
    sop = factory.SubFactory(SopFactory, tenant=factory.SelfAttribute("..tenant"))
    team = factory.SubFactory(ClientTeamFactory, tenant=factory.SelfAttribute("..tenant"))


class SopAudiencePersonFactory(TenantScopedFactory):
    class Meta:
        model = "sops.SopAudiencePerson"

    tenant = factory.SubFactory(TenantFactory)
    sop = factory.SubFactory(SopFactory, tenant=factory.SelfAttribute("..tenant"))
    membership = factory.SubFactory(MembershipFactory, tenant=factory.SelfAttribute("..tenant"),
                                    role=Role.ECC,
                                    client_company=factory.SelfAttribute("..sop.company"))


class SopVersionFactory(TenantScopedFactory):
    class Meta:
        model = "sops.SopVersion"

    tenant = factory.SubFactory(TenantFactory)
    sop = factory.SubFactory(SopFactory, tenant=factory.SelfAttribute("..tenant"))
    number = factory.Sequence(lambda n: n + 1)
    snapshot = factory.LazyFunction(dict)
    published_at = factory.LazyFunction(timezone.now)


class SopAckFactory(TenantScopedFactory):
    class Meta:
        model = "sops.SopAck"

    tenant = factory.SubFactory(TenantFactory)
    version = factory.SubFactory(SopVersionFactory, tenant=factory.SelfAttribute("..tenant"))
    sop = factory.SelfAttribute("version.sop")
    membership = factory.SubFactory(MembershipFactory, tenant=factory.SelfAttribute("..tenant"),
                                    role=Role.ECC,
                                    client_company=factory.SelfAttribute("..version.sop.company"))
    user = factory.SelfAttribute("membership.user")
    acknowledged_at = factory.LazyFunction(timezone.now)


class SopTrainingAssetFactory(TenantScopedFactory):
    class Meta:
        model = "sops.SopTrainingAsset"

    tenant = factory.SubFactory(TenantFactory)
    sop = factory.SubFactory(SopFactory, tenant=factory.SelfAttribute("..tenant"))
    kind = "video"
    title = "Walkthrough"
    url = "https://drive.google.com/file/d/walkthrough/view"


class SopAttachmentFactory(TenantScopedFactory):
    class Meta:
        model = "sops.SopAttachment"

    tenant = factory.SubFactory(TenantFactory)
    sop = factory.SubFactory(SopFactory, tenant=factory.SelfAttribute("..tenant"))
    file = factory.SubFactory(StoredFileFactory, tenant=factory.SelfAttribute("..tenant"))
    kind = "image"
    name = "bin.png"


class SopCommentFactory(TenantScopedFactory):
    class Meta:
        model = "sops.SopComment"

    tenant = factory.SubFactory(TenantFactory)
    sop = factory.SubFactory(SopFactory, tenant=factory.SelfAttribute("..tenant"))
    author = factory.SubFactory(UserFactory)
    text = "We scan the tote, not the bin."


class BrainstormFactory(TenantScopedFactory):
    class Meta:
        model = "sops.Brainstorm"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    title = factory.Sequence(lambda n: f"Process {n}")


class BrainstormSourceFactory(TenantScopedFactory):
    class Meta:
        model = "sops.BrainstormSource"

    tenant = factory.SubFactory(TenantFactory)
    brainstorm = factory.SubFactory(BrainstormFactory, tenant=factory.SelfAttribute("..tenant"))
    kind = "pasted"
    title = "Pasted text"
    text = "We pick from paper lists."


class BrainstormMessageFactory(TenantScopedFactory):
    class Meta:
        model = "sops.BrainstormMessage"

    tenant = factory.SubFactory(TenantFactory)
    brainstorm = factory.SubFactory(BrainstormFactory, tenant=factory.SelfAttribute("..tenant"))
    role = "user"
    text = "Help me write the picking SOP."


class BrainstormProposalFactory(TenantScopedFactory):
    class Meta:
        model = "sops.BrainstormProposal"

    tenant = factory.SubFactory(TenantFactory)
    brainstorm = factory.SubFactory(BrainstormFactory, tenant=factory.SelfAttribute("..tenant"))
    kind = "map"
    payload = factory.LazyFunction(lambda: {"map": "flowchart TD\n a[Start] --> b[Done]"})


class PackPromptsFactory(TenantScopedFactory):
    class Meta:
        model = "sops.PackPrompts"

    tenant = factory.SubFactory(TenantFactory)
    prompts = factory.LazyFunction(lambda: [{"title": "Ours", "prompt": "Our own prompt."}])


# ---------------------------------------------------------------- intake forms

class IntakeFormFactory(TenantScopedFactory):
    class Meta:
        model = "intake.IntakeForm"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    brand_name = "Mountain Stays"
    slug = factory.Sequence(lambda n: f"mountain-stays-{n}")


class IntakeSubmissionFactory(TenantScopedFactory):
    class Meta:
        model = "intake.Submission"

    tenant = factory.SubFactory(TenantFactory)
    form = factory.SubFactory(IntakeFormFactory, tenant=factory.SelfAttribute("..tenant"))
    company = factory.SelfAttribute("form.company")
    number = factory.Sequence(lambda n: n + 1)
    token_hash = factory.Sequence(lambda n: f"{n:064d}")
    token_ciphertext = b"not-a-token"
    invite_first_name = "Alex"


class IntakeSubmissionFileFactory(TenantScopedFactory):
    class Meta:
        model = "intake.SubmissionFile"

    tenant = factory.SubFactory(TenantFactory)
    submission = factory.SubFactory(IntakeSubmissionFactory,
                                    tenant=factory.SelfAttribute("..tenant"))
    stored_file = factory.SubFactory(StoredFileFactory, tenant=factory.SelfAttribute("..tenant"),
                                     purpose="intake_file")
    name = "declarations.pdf"
    content_type = "application/pdf"
    byte_size = 21


class IntakeSubmissionSecretFactory(TenantScopedFactory):
    class Meta:
        model = "intake.SubmissionSecret"

    tenant = factory.SubFactory(TenantFactory)
    submission = factory.SubFactory(IntakeSubmissionFactory,
                                    tenant=factory.SelfAttribute("..tenant"))
    kind = "code"
    slot = factory.Sequence(lambda n: f"extra-{n}")
    ciphertext = b"encrypted"


class IntakeSubmissionEventFactory(TenantScopedFactory):
    class Meta:
        model = "intake.SubmissionEvent"

    tenant = factory.SubFactory(TenantFactory)
    submission = factory.SubFactory(IntakeSubmissionFactory,
                                    tenant=factory.SelfAttribute("..tenant"))
    kind = "started"


class IntakeSendRunFactory(TenantScopedFactory):
    class Meta:
        model = "intake.SendRun"

    tenant = factory.SubFactory(TenantFactory)
    submission = factory.SubFactory(IntakeSubmissionFactory,
                                    tenant=factory.SelfAttribute("..tenant"))


class IntakeOwnerDateFactory(TenantScopedFactory):
    class Meta:
        model = "intake.OwnerDate"

    tenant = factory.SubFactory(TenantFactory)
    submission = factory.SubFactory(IntakeSubmissionFactory,
                                    tenant=factory.SelfAttribute("..tenant"))
    start = factory.LazyFunction(lambda: __import__("datetime").date(2027, 7, 1))
    end = factory.LazyFunction(lambda: __import__("datetime").date(2027, 7, 8))


class IntakeTrackListFactory(TenantScopedFactory):
    class Meta:
        model = "intake.TrackListSnapshot"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    kind = factory.Sequence(lambda n: f"kind-{n}")


# ------------------------------------------------------------ owner agreements (P15)

class AgreementProgramFactory(TenantScopedFactory):
    class Meta:
        model = "agreements.Program"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    enabled = True


class AgreementStaffAccessFactory(TenantScopedFactory):
    class Meta:
        model = "agreements.StaffAccess"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    user = factory.SubFactory(UserFactory)
    agreements = True


class IntakeTaxNumberAccessFactory(TenantScopedFactory):
    class Meta:
        model = "intake.TaxNumberAccess"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    user = factory.SubFactory(UserFactory)


class IntakeTaxCodeFactory(TenantScopedFactory):
    class Meta:
        model = "intake.TaxCode"

    tenant = factory.SubFactory(TenantFactory)
    submission = factory.SubFactory(IntakeSubmissionFactory,
                                    tenant=factory.SelfAttribute("..tenant"))
    user = factory.SubFactory(UserFactory)
    code_hash = "0" * 64
    expires_at = factory.LazyFunction(timezone.now)


class OwnerAgreementFactory(TenantScopedFactory):
    class Meta:
        model = "agreements.OwnerAgreement"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    number = factory.Sequence(lambda n: n + 1)
    template_key = "rental_management"
    owner_name = "Alex Sample"


class CoOwnerFactory(TenantScopedFactory):
    class Meta:
        model = "agreements.CoOwner"

    tenant = factory.SubFactory(TenantFactory)
    agreement = factory.SubFactory(OwnerAgreementFactory, tenant=factory.SelfAttribute("..tenant"))
    position = 2
    name = "Pat Sample"
    email = "pat@samplehomes.net"


class AgreementVersionFactory(TenantScopedFactory):
    class Meta:
        model = "agreements.AgreementVersion"

    tenant = factory.SubFactory(TenantFactory)
    agreement = factory.SubFactory(OwnerAgreementFactory, tenant=factory.SelfAttribute("..tenant"))
    revision = factory.Sequence(lambda n: n + 1)
    template_key = "rental_management"
    template_version = "V.2 – November 2026"
    template_sha256 = "0" * 64
    terms = factory.LazyFunction(lambda: {"owner_percent": "70", "manager_percent": "30"})


class CountersignAuthorityFactory(TenantScopedFactory):
    class Meta:
        model = "agreements.CountersignAuthority"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    principal = factory.SubFactory(UserFactory)
    principal_name = "Michael LeClerc"
    principal_title = "President"
    method = "typed"
    typed_text = "Michael LeClerc"
    wording_version = "2026-11-23"
    wording = "I authorize."
    recorded_at = factory.LazyFunction(timezone.now)


class AgreementSignatureFactory(TenantScopedFactory):
    class Meta:
        model = "agreements.AgreementSignature"

    tenant = factory.SubFactory(TenantFactory)
    agreement = factory.SubFactory(OwnerAgreementFactory, tenant=factory.SelfAttribute("..tenant"))
    version = factory.SubFactory(AgreementVersionFactory, tenant=factory.SelfAttribute("..tenant"),
                                 agreement=factory.SelfAttribute("..agreement"))
    role = "owner"
    printed_name = "Alex Sample"
    method = "typed"
    typed_text = "Alex Sample"
    consent_version = "2026-11-23"
    consent_text = "I consent."
    signed_at = factory.LazyFunction(timezone.now)
    text_sha256 = "0" * 64


class AgreementEventFactory(TenantScopedFactory):
    class Meta:
        model = "agreements.AgreementEvent"

    tenant = factory.SubFactory(TenantFactory)
    agreement = factory.SubFactory(OwnerAgreementFactory, tenant=factory.SelfAttribute("..tenant"))
    kind = "created"


class OwnerEmailFactory(TenantScopedFactory):
    class Meta:
        model = "agreements.OwnerEmail"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    kind = "invite"
    to_address = "owner@example.test"
    subject = "Your agreement"
    sender = "testing"
    state = "captured"


# ------------------------------------------------------------ P18 Requests

class RequestCalendarFactory(TenantScopedFactory):
    class Meta:
        model = "request_queue.BusinessCalendar"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    time_zone = "America/Denver"
    weekdays = factory.LazyFunction(lambda: [0, 1, 2, 3, 4])


class RequestClosedDayFactory(TenantScopedFactory):
    class Meta:
        model = "request_queue.ClosedDay"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    day = factory.LazyFunction(lambda: datetime.date(2027, 1, 1))
    name = "New Year's Day"


class RequestTypeFactory(TenantScopedFactory):
    class Meta:
        model = "request_queue.RequestType"

    tenant = factory.SubFactory(TenantFactory)
    company = factory.SubFactory(ClientCompanyFactory, tenant=factory.SelfAttribute("..tenant"))
    key = "owner_rate_change"
    name = "Owner rate change"
    deadline_days = 2
    words_label = "The request, in the owner's words"
    fields = factory.LazyFunction(lambda: [
        {"key": "homeowner", "label": "Homeowner", "kind": "text", "required": True}])


class LoggedRequestFactory(TenantScopedFactory):
    class Meta:
        model = "request_queue.LoggedRequest"

    tenant = factory.SubFactory(TenantFactory)
    type = factory.SubFactory(RequestTypeFactory, tenant=factory.SelfAttribute("..tenant"))
    company = factory.SelfAttribute("type.company")
    number = factory.Sequence(lambda n: n + 1)
    arrived_on = factory.LazyFunction(lambda: datetime.date(2027, 2, 1))
    arrived_by = "email"
    words = "Please set $289 a night for July 1-7, net to me."
    values = factory.LazyFunction(lambda: {"homeowner": "Pat Owner"})
    logged_at = factory.LazyFunction(
        lambda: datetime.datetime(2027, 2, 1, 17, tzinfo=datetime.timezone.utc))
    deadline_days = 2
    due_on = factory.LazyFunction(lambda: datetime.date(2027, 2, 3))
    due_at = factory.LazyFunction(
        lambda: datetime.datetime(2027, 2, 4, 7, tzinfo=datetime.timezone.utc))


class RequestEventFactory(TenantScopedFactory):
    class Meta:
        model = "request_queue.RequestEvent"

    tenant = factory.SubFactory(TenantFactory)
    request = factory.SubFactory(LoggedRequestFactory, tenant=factory.SelfAttribute("..tenant"))
    kind = "logged"
    at = factory.LazyFunction(
        lambda: datetime.datetime(2027, 2, 1, 17, tzinfo=datetime.timezone.utc))

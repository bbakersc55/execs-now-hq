"""Registration of every tenant-scoped model (assumption B3).

Adding a model without adding it here fails `test_registry_completeness`.
That is the point: this file cannot be forgotten, because omitting it is red.
"""

from __future__ import annotations

from apps.accounts.models import MagicLinkToken
from apps.crm.models import (
    EmailAttachment, UnmatchedInbound, Company, CompanyDomain, CompanyLocation, Contact, ContactEmail, ContactPhone,
    ContactServiceCategory, ContactType, ContactTypeLink, EmailMessage,
    ContactPipelinePosition, DevSendAllowlistEntry, EmailTemplate, EmailTemplateUse, EmailThread,
    Campaign, CampaignAttachment, CampaignRecipient, EmailSuppression, Enrollment, MailPreference,
    DuplicateDismissal,
    GmailConnection,
    ImportBatch, Pipeline,
    ImportMappingProfile, ImportRow, OutboxAttachment, OutboxMessage,
    FollowUp, FollowUpRun, FollowUpRunStep, FollowUpStep, PipelineNotice, PipelineStage, Referral, ServiceCategory, StageAutomation, StageChange,
    StageRuleFiring, Task,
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
from apps.meetings.models import (
    Commitment, DriveBackfill, DriveExclusion, DriveWatch, DriveWatchFolder, Meeting,
    MeetingParticipant, MeetingProposal, MeetingSourceFile, ProposalItem,
)
from apps.strategy.models import (
    StrategyCallNotes, StrategyAnswer, StrategyDiagnosticProposal, StrategyMapRow, StrategyPathNote,
    StrategyPrepQuestion, StrategyQuestion, StrategySection, StrategySession,
    StrategySessionPrep, StrategyStyleExample, StrategyTemplate,
)
from apps.tenancy.models import (
    AiCall, AuditEvent, ClientAssignment, Membership, StoredFile, TenantSecret,
)
from apps.billing.models import (
    ClientInvoice, ClientInvoiceLine, ClientInvoiceSchedule, ClientPayment, InvoiceSettings,
    NmiEvent, CardRefund, BillingAgreement,
    AutopayConsent, ClientPaymentMethod, PaymentAccount, PaymentAttempt, PracticeInvoice,
    PracticeInvoiceLine, PracticeSubscription, PracticeSubscriptionAddon,
)
from apps.finance.models import (
    FinanceAccount, FinanceCategory, FinanceCategoryChange, FinanceCleared, FinanceEntry,
    FinanceGuide, FinanceImportBatch, FinanceImportProfile, FinanceImportRow,
    FinanceMonthClose, FinanceReconciliation, FinanceRule, FinanceSettings,
)
from apps.scorecard.models import (
    BonusComponent, BonusPerson, BonusPlan, BonusReopen, BonusResult, BonusTeam, BonusUnitRule, Kpi, KpiMonthTarget, KpiPerson, KpiReading, KpiFeed, KpiReadingChange, KpiReminder, KpiTrackFeed, Scorecard, TrackConnection,
    HubSpotConnection, KpiHubSpotFeed, KpiAppFeed, KpiFeedValue, BestyConnection, KpiBestyFeed,
    ScorecardPage,
)
from apps.tenancy.registry import register

from . import factories

register(Membership, factories.MembershipFactory)
register(ClientAssignment, factories.ClientAssignmentFactory)
register(Company, factories.CompanyFactory)
register(TenantSecret, factories.TenantSecretFactory, api_exposed=False)
register(AuditEvent, factories.AuditEventFactory)
register(StoredFile, factories.StoredFileFactory, api_exposed=False)
register(AiCall, factories.AiCallFactory, api_exposed=False)
register(MagicLinkToken, factories.MagicLinkTokenFactory, api_exposed=False)

# --- Module 1 ---
register(Contact, factories.ContactFactory)
# Read through the contact's own routes (`/enrollments/`), never by id.
register(Enrollment, factories.EnrollmentFactory, api_exposed=False)
# Read through the contact's own routes (`/suppressions/`), never by id.
register(EmailSuppression, factories.EmailSuppressionFactory, api_exposed=False)
register(Campaign, factories.CampaignFactory, endpoints=("/api/campaigns/",))
# Read through the campaign's own routes (`/recipients/`), never by id.
register(CampaignRecipient, factories.CampaignRecipientFactory, api_exposed=False)
# Read through the campaign's own routes (the campaign's `attachments`), never by id.
register(CampaignAttachment, factories.CampaignAttachmentFactory, api_exposed=False)
register(Referral, factories.ReferralFactory, endpoints=("/api/referrals/",))
register(ContactEmail, factories.ContactEmailFactory)
register(ContactPhone, factories.ContactPhoneFactory)
register(ContactType, factories.ContactTypeFactory)
register(ContactTypeLink, factories.ContactTypeLinkFactory)
register(ContactServiceCategory, factories.ContactServiceCategoryFactory)
register(ServiceCategory, factories.ServiceCategoryFactory)
register(PipelineStage, factories.PipelineStageFactory)
register(StageChange, factories.StageChangeFactory)
register(CompanyDomain, factories.CompanyDomainFactory)
register(CompanyLocation, factories.CompanyLocationFactory)
register(StageAutomation, factories.StageAutomationFactory)
register(EmailTemplate, factories.EmailTemplateFactory, endpoints=("/api/email-templates/",))
register(EmailTemplateUse, factories.EmailTemplateUseFactory)
register(EmailThread, factories.EmailThreadFactory)
register(EmailMessage, factories.EmailMessageFactory)
# --- Module 6 — inbound.
register(UnmatchedInbound, factories.UnmatchedInboundFactory,
         endpoints=("/api/unmatched-inbound/",))
register(EmailAttachment, factories.EmailAttachmentFactory, api_exposed=False)
register(GmailConnection, factories.GmailConnectionFactory)
register(DevSendAllowlistEntry, factories.DevSendAllowlistEntryFactory)
register(MailPreference, factories.MailPreferenceFactory)
register(Pipeline, factories.PipelineFactory)
register(ContactPipelinePosition, factories.ContactPipelinePositionFactory)
register(OutboxMessage, factories.OutboxMessageFactory)
register(OutboxAttachment, factories.OutboxAttachmentFactory)
register(ImportBatch, factories.ImportBatchFactory)
register(ImportRow, factories.ImportRowFactory)
register(ImportMappingProfile, factories.ImportMappingProfileFactory)
register(Task, factories.TaskFactory)
register(Note, factories.NoteFactory)
register(NoteFolder, factories.NoteFolderFactory, endpoints=("/api/note-folders/",))
register(NotePinUnlock, factories.NotePinUnlockFactory, api_exposed=False)

# --- Module 3 ---
register(Goal, factories.GoalFactory)
register(Project, factories.ProjectFactory)
register(TaskChecklistItem, factories.TaskChecklistItemFactory)
register(Comment, factories.CommentFactory)
register(TaskUpdate, factories.TaskUpdateFactory)
register(Stakeholder, factories.StakeholderFactory)
register(StakeholderToken, factories.StakeholderTokenFactory, api_exposed=False)
register(Digest, factories.DigestFactory)
register(DigestItem, factories.DigestItemFactory)

# --- Module 4B — the client value report.
register(GoalMeasurement, factories.GoalMeasurementFactory,
         endpoints=("/api/goal-measurements/",))
register(GoalMilestone, factories.GoalMilestoneFactory,
         endpoints=("/api/goal-milestones/",))
register(GoalResolution, factories.GoalResolutionFactory,
         endpoints=("/api/goal-resolutions/",))
# Read through its company (`/api/goal-order/?client_company=`), and decided
# by id: `/api/goal-order/<id>/accept/`. tests/test_goal_order.py covers both.
register(GoalOrderProposal, factories.GoalOrderProposalFactory, api_exposed=False)
# Read through its company (`/api/goal-proposals/?client_company=`), and
# decided by id; tests/test_goal_proposals.py covers both.
register(GoalProposal, factories.GoalProposalFactory, api_exposed=False)
# P7 phase 1: no route reads or writes a team yet. tests/test_client_teams.py
# holds that a team is never reachable from another company or practice.
register(ClientTeam, factories.ClientTeamFactory, api_exposed=False)
register(ClientTeamMember, factories.ClientTeamMemberFactory, api_exposed=False)
# Never addressed by id at all: read and written through `/api/goal-order/`.
register(CompanyGoalOrder, factories.CompanyGoalOrderFactory, api_exposed=False)
register(GoalReportExport, factories.GoalReportExportFactory,
         endpoints=("/api/value-report-exports/",))
# Reached only through their goal — there is no endpoint that takes one by id.
register(GoalNarrative, factories.GoalNarrativeFactory, api_exposed=False)
register(GoalNarrativeVersion, factories.GoalNarrativeVersionFactory,
         api_exposed=False)

# --- Module 5 — meeting ingestion.
register(DriveWatch, factories.DriveWatchFactory, endpoints=("/api/drive-watch/",))
# Read through the folder's own routes, never by id.
register(DriveBackfill, factories.DriveBackfillFactory, api_exposed=False)
# Both read through the folder card (`/api/drive-watch/`), never by id alone.
register(DriveWatchFolder, factories.DriveWatchFolderFactory, api_exposed=False)
register(Commitment, factories.CommitmentFactory, endpoints=("/api/commitments/",))
register(DriveExclusion, factories.DriveExclusionFactory, api_exposed=False)
register(MeetingSourceFile, factories.MeetingSourceFileFactory, api_exposed=False)
register(MeetingProposal, factories.MeetingProposalFactory,
         endpoints=("/api/meeting-proposals/",))
register(ProposalItem, factories.ProposalItemFactory,
         endpoints=("/api/proposal-items/",))
register(Meeting, factories.MeetingFactory, api_exposed=False)
register(MeetingParticipant, factories.MeetingParticipantFactory, api_exposed=False)

# --- Module 4 — the strategy session.
register(StrategyTemplate, factories.StrategyTemplateFactory,
         endpoints=("/api/strategy-templates/",))
register(StrategySession, factories.StrategySessionFactory,
         endpoints=("/api/strategy-sessions/",))
register(StrategyMapRow, factories.StrategyMapRowFactory,
         endpoints=("/api/strategy-map-rows/",))
register(StrategyPathNote, factories.StrategyPathNoteFactory,
         endpoints=("/api/strategy-path-notes/",))
register(StrategyDiagnosticProposal, factories.StrategyDiagnosticProposalFactory,
         endpoints=("/api/strategy-diagnostic-proposals/",))
# Read only into the drafting prompts; no endpoint.
register(StrategyStyleExample, factories.StrategyStyleExampleFactory, api_exposed=False)
register(StrategyPrepQuestion, factories.StrategyPrepQuestionFactory,
         endpoints=("/api/strategy-prep-questions/",))
# Reached only through its session — there is no endpoint that takes one by id.
register(StrategySessionPrep, factories.StrategySessionPrepFactory, api_exposed=False)
# Reached only through their template or their session, never by id of their
# own — there is no endpoint that takes one.
register(StrategySection, factories.StrategySectionFactory, api_exposed=False)
register(StrategyQuestion, factories.StrategyQuestionFactory, api_exposed=False)
register(StrategyAnswer, factories.StrategyAnswerFactory, api_exposed=False)

# --- P2: the platform layer ---
# Accepted once, on the agreement screen; never read back by id.
register(AgreementAcceptance, factories.AgreementAcceptanceFactory, api_exposed=False)
# Staff send it and list their own (/api/feedback/); the platform owner reads
# it through apps/platform/feedback.py, the one crossing.
register(Feedback, factories.FeedbackFactory, endpoints=("/api/feedback/",))

# Backlog 2026-10-03: written and undone through /api/contacts/not-duplicates/;
# never read by id.
register(DuplicateDismissal, factories.DuplicateDismissalFactory, api_exposed=False)

# --- P4A: client invoicing ---
register(ClientInvoice, factories.ClientInvoiceFactory, endpoints=("/api/invoices/",))
register(ClientInvoiceSchedule, factories.ClientInvoiceScheduleFactory,
         endpoints=("/api/invoice-schedules/",))
# Read through their invoice, or the one settings route; never by id.
register(ClientInvoiceLine, factories.ClientInvoiceLineFactory, api_exposed=False)
register(ClientPayment, factories.ClientPaymentFactory, api_exposed=False)
register(InvoiceSettings, factories.InvoiceSettingsFactory, api_exposed=False)
# --- P4 part 1: the practice's NMI account. Its one route is the practice's
# own (/api/payment-account/), never by id.
register(PaymentAccount, factories.PaymentAccountFactory, api_exposed=False)
# P4 part 2: read only through the portal's invoice routes, never by id.
register(PaymentAttempt, factories.PaymentAttemptFactory, api_exposed=False)
# P4 part 4: the company's own, through /api/portal-autopay/ (no ids).
register(ClientPaymentMethod, factories.ClientPaymentMethodFactory, api_exposed=False)
register(AutopayConsent, factories.AutopayConsentFactory, api_exposed=False)
# P4 part 5: the practice's own subscription, through /api/subscription/ (the
# practice owner's; no ids but its invoices' PDFs).
register(PracticeSubscription, factories.PracticeSubscriptionFactory, api_exposed=False)
register(PracticeSubscriptionAddon, factories.PracticeSubscriptionAddonFactory,
         api_exposed=False)
register(PracticeInvoice, factories.PracticeInvoiceFactory, api_exposed=False)
register(PracticeInvoiceLine, factories.PracticeInvoiceLineFactory, api_exposed=False)

# --- P5: the books (the practice owner's only) ---
register(FinanceEntry, factories.FinanceEntryFactory, endpoints=("/api/finance-entries/",))
register(FinanceAccount, factories.FinanceAccountFactory,
         endpoints=("/api/finance-accounts/",))
register(FinanceCategory, factories.FinanceCategoryFactory,
         endpoints=("/api/finance-categories/",))
register(FinanceSettings, factories.FinanceSettingsFactory, api_exposed=False)
register(FinanceImportBatch, factories.FinanceImportBatchFactory,
         endpoints=("/api/finance-imports/",))
register(FinanceRule, factories.FinanceRuleFactory, endpoints=("/api/finance-rules/",))
register(FinanceImportRow, factories.FinanceImportRowFactory, api_exposed=False)
register(FinanceImportProfile, factories.FinanceImportProfileFactory, api_exposed=False)
register(FinanceCategoryChange, factories.FinanceCategoryChangeFactory,
         endpoints=("/api/finance-categories/changes/",))
# P6 M1, second stop. A reconciliation is read on the grid and by id; what it
# cleared, a month's closes and a person's "walk me through it" only through it.
register(FinanceReconciliation, factories.FinanceReconciliationFactory,
         endpoints=("/api/finance-reconcile/",))
register(FinanceCleared, factories.FinanceClearedFactory, api_exposed=False)
register(FinanceMonthClose, factories.FinanceMonthCloseFactory, api_exposed=False)
register(FinanceGuide, factories.FinanceGuideFactory, api_exposed=False)

# The notes of a call, attached to its session: read through the session, by
# the practice owner and an associate on their own prospect, and nobody else.
register(StrategyCallNotes, factories.StrategyCallNotesFactory, api_exposed=False)

# A person's own choice about the dashboard's Getting started card: read and
# written only as oneself, through the one route.
from apps.tenancy.models import GettingStartedDismissal  # noqa: E402

register(GettingStartedDismissal, factories.GettingStartedDismissalFactory,
         api_exposed=False)

# The year's miles and square feet for the CPA's worksheet: the one settings
# route, by year, never by id.
from apps.finance.models import FinanceYearFacts  # noqa: E402

register(FinanceYearFacts, factories.FinanceYearFactsFactory, api_exposed=False)

# P6 M2: the cash forecast's one stored thing, the floor. Read and set
# through the forecast's own route, never by id.
from apps.finance.models import FinanceForecastSettings  # noqa: E402

register(FinanceForecastSettings, factories.FinanceForecastSettingsFactory,
         api_exposed=False)

# P6 M2, stop 2: what the owner has said about the forecast, and the monthly
# snapshot. All read and written through the forecast's own routes.
from apps.finance.models import (  # noqa: E402
    FinanceForecastAdjustment, FinanceForecastPlanned, FinanceForecastSnapshot,
)

register(FinanceForecastPlanned, factories.FinanceForecastPlannedFactory,
         endpoints=("/api/finance-forecast/",))
register(FinanceForecastAdjustment, factories.FinanceForecastAdjustmentFactory,
         endpoints=("/api/finance-forecast/",))
register(FinanceForecastSnapshot, factories.FinanceForecastSnapshotFactory,
         api_exposed=False)

# Bank feeds (2026-11-04): the practice owner's, read through the one route.
from apps.finance.models import (  # noqa: E402
    BankConnection, BankFeedAccount, BankFeedTransaction,
)

register(BankConnection, factories.BankConnectionFactory, endpoints=("/api/finance-bank/",))
register(BankFeedAccount, factories.BankFeedAccountFactory, endpoints=("/api/finance-bank/",))
register(BankFeedTransaction, factories.BankFeedTransactionFactory, api_exposed=False)

# --- M5 part 1: the KPI scorecard. Read only through /api/scorecard/, which
# asks `apps.scorecard.access` (tests/test_scorecard.py). ---
register(Scorecard, factories.ScorecardFactory, api_exposed=False)
register(ScorecardPage, factories.ScorecardPageFactory, api_exposed=False)
register(Kpi, factories.KpiFactory, api_exposed=False)
register(KpiMonthTarget, factories.KpiMonthTargetFactory, api_exposed=False)
register(KpiPerson, factories.KpiPersonFactory, api_exposed=False)
register(KpiReading, factories.KpiReadingFactory, api_exposed=False)
register(KpiReadingChange, factories.KpiReadingChangeFactory, api_exposed=False)
register(KpiReminder, factories.KpiReminderFactory, api_exposed=False)
# M5 part 3: a KPI's sheet feed. Read only through /api/scorecard/feeds/,
# which finds the KPI through `access.company_for` (tests/test_scorecard_feeds.py).
register(KpiFeed, factories.KpiFeedFactory, api_exposed=False)
# M5 part 2: bonus plans. Read only through /api/scorecard/bonus/, which asks
# `apps.scorecard.bonus.BonusReader` (tests/test_scorecard_bonus.py).
register(BonusPlan, factories.BonusPlanFactory, api_exposed=False)
register(BonusComponent, factories.BonusComponentFactory, api_exposed=False)
register(BonusPerson, factories.BonusPersonFactory, api_exposed=False)
register(BonusResult, factories.BonusResultFactory, api_exposed=False)
register(BonusReopen, factories.BonusReopenFactory, api_exposed=False)
# P11: the plans engine. Read only through /api/plans/ and /api/plan-items/,
# which find the company through `apps.plans.access.company_for`
# (tests/test_plans.py).
from apps.plans.models import PlanClose, PlanItem, PlanItemKpi, PlanItemTask  # noqa: E402

register(PlanItem, factories.PlanItemFactory, api_exposed=False)
register(PlanItemTask, factories.PlanItemTaskFactory, api_exposed=False)
register(PlanItemKpi, factories.PlanItemKpiFactory, api_exposed=False)
register(PlanClose, factories.PlanCloseFactory, api_exposed=False)
# P12: the worksheet engine. Read only through /api/tools/ and /api/tool-runs/,
# which reach a company through the plans engine's rule (tests/test_tools.py).
from apps.tools.models import Tool, ToolRun  # noqa: E402

register(Tool, factories.ToolFactory, api_exposed=False)
register(ToolRun, factories.ToolRunFactory, api_exposed=False)
# P13: the connector rails. Read only through /api/scorecard/rails/, which
# finds the company through `access.company_for` (tests/test_rails.py).
from apps.scorecard.models import (  # noqa: E402
    ApiConnection, CompanyWebhook, KpiApiFeed, KpiMcpFeed, KpiWebhookFeed, McpConnection,
    WebhookDelivery,
)

register(KpiWebhookFeed, factories.KpiWebhookFeedFactory, api_exposed=False)
register(CompanyWebhook, factories.CompanyWebhookFactory, api_exposed=False)
register(WebhookDelivery, factories.WebhookDeliveryFactory, api_exposed=False)
register(McpConnection, factories.McpConnectionFactory, api_exposed=False)
register(KpiMcpFeed, factories.KpiMcpFeedFactory, api_exposed=False)
register(ApiConnection, factories.ApiConnectionFactory, api_exposed=False)
register(KpiApiFeed, factories.KpiApiFeedFactory, api_exposed=False)
# 2026-11-12: per-unit pay and whole teams on a plan, read the same way.
register(BonusUnitRule, factories.BonusUnitRuleFactory, api_exposed=False)
register(BonusTeam, factories.BonusTeamFactory, api_exposed=False)

# Stage rules, part 2: an idle rule's once-per-stay record, never served; and
# the notices, served by /api/pipeline-notices/ to their recipient only
# (tests/test_stage_rules_part2.py).
register(StageRuleFiring, factories.StageRuleFiringFactory, api_exposed=False)
register(PipelineNotice, factories.PipelineNoticeFactory, api_exposed=False)

# Pipeline part 3: a stage's follow-up and each contact's run through it,
# served by /api/pipeline-stages/<id>/follow-up/ and the contact's own page
# (tests/test_follow_ups.py).
register(FollowUp, factories.FollowUpFactory, api_exposed=False)
register(FollowUpStep, factories.FollowUpStepFactory, api_exposed=False)
register(FollowUpRun, factories.FollowUpRunFactory, api_exposed=False)
register(FollowUpRunStep, factories.FollowUpRunStepFactory, api_exposed=False)
# P4 §4: what the NMI read-back found, the practice owner's alone
# (/api/nmi-events/, tests/test_nmi_read_back.py).
register(NmiEvent, factories.NmiEventFactory, api_exposed=False)
# 2026-11-16: money given back on a card payment, read through its invoice
# (the practice owner's) or the Practices area (the platform owner's).
register(CardRefund, factories.CardRefundFactory, api_exposed=False)
# 2026-11-17: a client owner's agreement to automatic billing, read through
# its recurring invoice (the practice's) or the portal (the client owner's).
register(BillingAgreement, factories.BillingAgreementFactory, api_exposed=False)

# M5 part 4: a company's Track connection and a KPI's Track measure, served by
# /api/scorecard/track/ through `access.company_for` (tests/test_scorecard_track.py).
register(TrackConnection, factories.TrackConnectionFactory, api_exposed=False)
register(KpiTrackFeed, factories.KpiTrackFeedFactory, api_exposed=False)

# M5, "My practice": a KPI of the practice's own scorecard read "From this
# app", served by /api/scorecard/app-feed/ (tests/test_scorecard_practice.py).
register(KpiAppFeed, factories.KpiAppFeedFactory, api_exposed=False)

# M5 part 5: a company's HubSpot connection and a KPI's HubSpot measure, served
# by /api/scorecard/hubspot/ through `access.company_for`
# (tests/test_scorecard_hubspot.py).
register(HubSpotConnection, factories.HubSpotConnectionFactory, api_exposed=False)
register(KpiHubSpotFeed, factories.KpiHubSpotFeedFactory, api_exposed=False)
# M5 part 6: a company's Besty connection and a KPI's Besty measure, served by
# /api/scorecard/besty/ through `access.company_for` (tests/test_scorecard_besty.py).
register(BestyConnection, factories.BestyConnectionFactory, api_exposed=False)
register(KpiBestyFeed, factories.KpiBestyFeedFactory, api_exposed=False)
register(KpiFeedValue, factories.KpiFeedValueFactory, api_exposed=False)

# Microsoft 365 as a practice's mail (2026-10-27): each person's own, served
# by /api/microsoft-connection/ for the person signed in
# (tests/test_microsoft_transport.py).
from apps.crm.models import MicrosoftConnection  # noqa: E402

register(MicrosoftConnection, factories.MicrosoftConnectionFactory)

# Several mailboxes per practice (2026-10-28): the API's own isolation tests
# are in tests/test_mailboxes.py.
from apps.crm.models import Mailbox  # noqa: E402

register(Mailbox, factories.MailboxFactory, endpoints=("/api/mailboxes/",))

# Calendar (2026-10-27): each person's own connection; Home's events and a
# company's are served by /api/calendar/ (tests/test_calendar.py).
from apps.calendars.models import (  # noqa: E402
    CalendarConnection, CalendarEntry, CalendarEvent, CalendarEventMatch,
)

register(CalendarConnection, factories.CalendarConnectionFactory, api_exposed=False)
register(CalendarEvent, factories.CalendarEventFactory, api_exposed=False)
register(CalendarEventMatch, factories.CalendarEventMatchFactory, api_exposed=False)
register(CalendarEntry, factories.CalendarEntryFactory, api_exposed=False)

# The Notices list and browser notifications (2026-10-26): each person's own,
# served by /api/notify/ for the person signed in (tests/test_notify.py).
from apps.notify.models import Notice, PushPreference, PushSubscription  # noqa: E402

register(Notice, factories.NoticeFactory, api_exposed=False)
register(PushSubscription, factories.PushSubscriptionFactory, api_exposed=False)
register(PushPreference, factories.PushPreferenceFactory, api_exposed=False)

# E-signature (owner, 2026-10-29).
from apps.esign.models import Document, DocumentTemplate, Signature  # noqa: E402

register(DocumentTemplate, factories.DocumentTemplateFactory,
         endpoints=("/api/document-templates/",))
register(Document, factories.DocumentFactory,
         endpoints=("/api/documents/", "/api/portal-documents/"))
register(Signature, factories.SignatureFactory, api_exposed=False)

# Google reviews (2026-11-04): read only through /api/scorecard/reviews/, which
# finds the company through `access.company_for` (tests/test_google_reviews.py).
from apps.scorecard.models import (  # noqa: E402
    GoogleReview, GoogleReviewsConnection, KpiReviewsFeed,
)

register(GoogleReviewsConnection, factories.GoogleReviewsConnectionFactory, api_exposed=False)
register(GoogleReview, factories.GoogleReviewFactory, api_exposed=False)
register(KpiReviewsFeed, factories.KpiReviewsFeedFactory, api_exposed=False)


# P7: AI apps over MCP, and the per-practice AI action settings.
from apps.aiconnect.models import AiAppCode, AiAppConnection, AiAppToken  # noqa: E402
from apps.tenancy.models import AiActionSetting  # noqa: E402

register(AiAppConnection, factories.AiAppConnectionFactory,
         endpoints=("/api/ai/connections/", "/api/ai/apps/"))
register(AiAppCode, factories.AiAppCodeFactory, api_exposed=False)
register(AiAppToken, factories.AiAppTokenFactory, api_exposed=False)
register(AiActionSetting, factories.AiActionSettingFactory, endpoints=("/api/ai/actions/",))

# P8: Command Centers, their playbooks, the practice library, the KPI library.
from apps.centers.models import (  # noqa: E402
    LibraryRecord, Playbook, PlaybookRun, PracticeCenter,
)
from apps.scorecard.models import KpiLibraryEntry  # noqa: E402

register(PracticeCenter, factories.PracticeCenterFactory, endpoints=("/api/command-centers/",))
register(Playbook, factories.PlaybookFactory, endpoints=("/api/playbooks/",))
# Listed on a company's page since 2026-11-12 (tests/test_command_centers.py,
# "what was started at a company").
register(PlaybookRun, factories.PlaybookRunFactory, endpoints=("/api/playbooks/?company=",))
register(LibraryRecord, factories.LibraryRecordFactory, api_exposed=False)
register(KpiLibraryEntry, factories.KpiLibraryEntryFactory,
         endpoints=("/api/scorecard/library/",))
# P10: the SOP studio. Read only through /api/sops/, which reaches a company
# through the plans engine's rule and a client user through the SOP's
# audience (tests/test_sops.py).
from apps.sops.models import (  # noqa: E402
    Brainstorm, BrainstormMessage, BrainstormProposal, BrainstormSource, PackPrompts, Sop, SopAck,
    SopAttachment, SopAudiencePerson, SopAudienceTeam, SopComment, SopKpi, SopTrainingAsset,
    SopVersion,
)

register(Sop, factories.SopFactory, api_exposed=False)
register(SopKpi, factories.SopKpiFactory, api_exposed=False)
register(SopAudienceTeam, factories.SopAudienceTeamFactory, api_exposed=False)
register(SopAudiencePerson, factories.SopAudiencePersonFactory, api_exposed=False)
register(SopVersion, factories.SopVersionFactory, api_exposed=False)
register(SopAck, factories.SopAckFactory, api_exposed=False)
register(SopAttachment, factories.SopAttachmentFactory, api_exposed=False)
register(SopComment, factories.SopCommentFactory, api_exposed=False)
# 2026-11-14: training material, a file or a link (tests/test_sops_layout.py).
register(SopTrainingAsset, factories.SopTrainingAssetFactory, api_exposed=False)
register(Brainstorm, factories.BrainstormFactory, api_exposed=False)
register(BrainstormSource, factories.BrainstormSourceFactory, api_exposed=False)
register(BrainstormMessage, factories.BrainstormMessageFactory, api_exposed=False)
register(BrainstormProposal, factories.BrainstormProposalFactory, api_exposed=False)
register(PackPrompts, factories.PackPromptsFactory, api_exposed=False)

from apps.intake.models import (  # noqa: E402
    IntakeForm, OwnerDate, SendRun, Submission, SubmissionEvent, SubmissionFile,
    SubmissionSecret, TrackListSnapshot,
)

register(IntakeForm, factories.IntakeFormFactory, api_exposed=True)
register(Submission, factories.IntakeSubmissionFactory, api_exposed=True)
register(SubmissionFile, factories.IntakeSubmissionFileFactory, api_exposed=True)
register(SubmissionSecret, factories.IntakeSubmissionSecretFactory, api_exposed=False)
register(SubmissionEvent, factories.IntakeSubmissionEventFactory, api_exposed=True)
register(SendRun, factories.IntakeSendRunFactory, api_exposed=True)
register(OwnerDate, factories.IntakeOwnerDateFactory, api_exposed=True)
register(TrackListSnapshot, factories.IntakeTrackListFactory, api_exposed=False)

from apps.intake.models import TaxCode, TaxNumberAccess  # noqa: E402

# Tax numbers (owner, 2026-11-24): the tick, and the one-time codes (hashes only).
register(TaxNumberAccess, factories.IntakeTaxNumberAccessFactory, api_exposed=True)
register(TaxCode, factories.IntakeTaxCodeFactory, api_exposed=False)

from apps.agreements.models import (  # noqa: E402
    AgreementEvent, AgreementSignature, AgreementVersion, CountersignAuthority, OwnerAgreement,
    OwnerEmail, Program, StaffAccess,
)

# Owner agreements (docs/p15_owner_agreements.md).
register(Program, factories.AgreementProgramFactory, api_exposed=True)
register(StaffAccess, factories.AgreementStaffAccessFactory, api_exposed=True)
register(OwnerAgreement, factories.OwnerAgreementFactory, api_exposed=True)
register(AgreementVersion, factories.AgreementVersionFactory, api_exposed=True)
register(CountersignAuthority, factories.CountersignAuthorityFactory, api_exposed=True)
register(AgreementSignature, factories.AgreementSignatureFactory, api_exposed=True)
register(AgreementEvent, factories.AgreementEventFactory, api_exposed=True)
register(OwnerEmail, factories.OwnerEmailFactory, api_exposed=False)

from apps.agreements.models import CoOwner  # noqa: E402

# Owners 2 to 4 (owner, 2026-11-24): shown on the agreement's own screen.
register(CoOwner, factories.CoOwnerFactory, api_exposed=True)

from apps.request_queue.models import BusinessCalendar, ClosedDay  # noqa: E402

# P18 Requests (docs/p18_requests.md): a company's calendar and closed days.
register(BusinessCalendar, factories.RequestCalendarFactory, api_exposed=True)
register(ClosedDay, factories.RequestClosedDayFactory, api_exposed=True)

from apps.request_queue.models import LoggedRequest, RequestEvent, RequestType  # noqa: E402

# P18 Requests: the types, the requests and their history.
register(RequestType, factories.RequestTypeFactory, api_exposed=True)
register(LoggedRequest, factories.LoggedRequestFactory, api_exposed=True)
register(RequestEvent, factories.RequestEventFactory, api_exposed=True)

import { Fragment, useEffect, useState } from "react";
import {
  Activity as ActivityIcon, BarChart3, Building2, CalendarCheck, CheckSquare,
  ClipboardList,
  Contact as ContactIcon, FileText, Inbox, LayoutGrid, Mail,
  Reply, Store, Target, Upload, Workflow, Megaphone, Send, Hourglass,
  Receipt, Landmark, Users, Gauge, X, FileSignature, Compass, CalendarRange,
  ListChecks, Wrench, BookOpen, House, ClipboardCheck } from "lucide-react";
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { NavLink, Route, Routes, matchPath, useLocation, Navigate } from "react-router-dom";
import { PlanScreen, PlansScreen, ThisWeekScreen } from "./screens/Plan";
import { ToolEditorScreen, ToolRunScreen, ToolsScreen } from "./screens/Tools";
import { SopScreen, SopsScreen } from "./screens/Sops";
import { SopBrainstormScreen } from "./screens/SopBrainstorm";
import { Landing } from "./components/Landing";

import { ActingBanner } from "./components/ActAs";
import { useNarrowWindow, useRemembered } from "./components/shell";
import { ToastHost } from "./components/ui";
import { DemoBanner } from "./components/DemoBanner";
import { SignedOut } from "./components/SignedOut";
import { ErrorBoundary } from "./components/ErrorBoundary";
import { NoteCapture } from "./components/NoteCapture";
import { PendingUploads } from "./components/PendingUploads";
import { makeWords, Words, WordsProvider } from "./lib/words";
import { api, Me, SIGNED_OUT_EVENT } from "./lib/api";
import { PRODUCT_ART, PRODUCT_FAVICON, PRODUCT_NAME, setFavicon, useBranding } from "./lib/branding";
import { applyPortalTokens } from "./lib/palette";
import { usePagePolicy } from "./lib/pagePolicy";
import { LinkBranded } from "./components/LinkBranded";
import { AreaSwitch } from "./components/AreaSwitch";
import { AgreementGate } from "./components/AgreementGate";
import { TopBar } from "./components/TopBar";
import { Profile } from "./screens/Profile";
import { Scorecard } from "./screens/Scorecard";
import { ScorecardCompanies } from "./screens/ScorecardCompanies";
import { ScorecardEntry } from "./screens/ScorecardEntry";
import { DigestSettings } from "./screens/DigestSettings";
import { Settings } from "./screens/Settings";
import { ContactTags } from "./screens/ContactTags";
import { NotesSettingsPage } from "./screens/NotesSettingsPage";
import { ContactDetail } from "./screens/ContactDetail";
import { EmailSettings } from "./screens/EmailSettings";
import { Contacts } from "./screens/Contacts";
import { CompanyDetail } from "./screens/CompanyDetail";
import { Companies } from "./screens/Companies";
import { ImportDoor } from "./screens/ImportDoor";
import { ImportWizard } from "./screens/ImportWizard";
import { Merge } from "./screens/Merge";
import { Duplicates } from "./screens/Duplicates";
import { Outbox } from "./screens/Outbox";
import { CampaignDetail, Campaigns } from "./screens/Campaigns";
import { SendingQueue } from "./screens/SendingQueue";
import { WaitingOnOthers } from "./screens/WaitingOnOthers";
import { Pipeline } from "./screens/Pipeline";
import { ReferralSettings } from "./screens/ReferralSettings";
import { EmailTemplates } from "./screens/EmailTemplates";
import { StageRules } from "./screens/StageRules";
import { PracticeScorecardSetup } from "./screens/PracticeScorecard";
import { Staff } from "./screens/Staff";
import { Vendors } from "./screens/Vendors";
import { Activity } from "./screens/Activity";
import { ClientInvoices } from "./screens/ClientInvoices";
import { YourTeam } from "./screens/YourTeam";
import { Finance } from "./screens/Finance";
import { FinanceSettings } from "./screens/FinanceSettings";
import { InvoiceDetail } from "./screens/InvoiceDetail";
import { Invoices } from "./screens/Invoices";
import { InvoiceSettings } from "./screens/InvoiceSettings";
import { BillingSettings } from "./screens/BillingSettings";
import { PayLink } from "./screens/PayLink";
import { SignDocument } from "./screens/SignDocument";
import { DocumentTemplates } from "./screens/DocumentTemplates";
import { OwnerAgreementDocs } from "./components/OwnerAgreementDocs";
import { PortalDocuments } from "./screens/PortalDocuments";
import { Suspended } from "./screens/Suspended";
import { AiUsage } from "./screens/AiUsage";
import { CommandCenterPage, CommandCentersSettings } from "./screens/CommandCenters";
import { Branding } from "./screens/Branding";
import { Practices } from "./screens/Practices";
import {
  DemoAgreement, DemoEmailSettings, DemoSettingUp, DemoSettings,
} from "./components/DemoVisitor";
import { PlatformFeedback } from "./screens/PlatformFeedback";
import { Dashboard } from "./screens/Dashboard";
import { Meetings } from "./screens/Meetings";
import { Replies } from "./screens/Replies";
import { Notes } from "./screens/Notes";
import { PinReset } from "./screens/PinReset";
import { CadenceLink } from "./screens/CadenceLink";
import { Unsubscribe } from "./screens/Unsubscribe";
import { PreCallForm } from "./screens/PreCallForm";
import { SessionDetail } from "./screens/SessionDetail";
import { SessionTemplate } from "./screens/SessionTemplate";
import { TemplateBuilder } from "./screens/TemplateBuilder";
import { Sessions } from "./screens/Sessions";
import { Digests } from "./screens/Digests";
import { Report } from "./screens/Report";
import { Tasks } from "./screens/Tasks";
import { AgreementDetail } from "./screens/AgreementDetail";
import { AgreementNew, AgreementsScreen } from "./screens/Agreements";
import { AgreementAuthority, AgreementSettings } from "./screens/AgreementSettings";
import { PeoplePermissions } from "./screens/PeoplePermissions";
import { RequestLog, RequestQueue, RequestsHome } from "./screens/Requests";
import { RequestDetail, RequestSettings } from "./screens/RequestDetail";
import { IntakeScreen } from "./screens/Intake";
import { IntakeReview } from "./screens/IntakeReview";
import { IntakeSettings } from "./screens/IntakeSettings";
import { Work } from "./screens/Work";
import { WorkParentDetail } from "./screens/WorkParentDetail";
import { TopScrollbars } from "./components/TopScrollbars";


/**
 * The sidebar's brand: the practice's logo for a client, or its name as text.
 *
 * **Text whenever the image is not there**, not only when the practice has no
 * logo: the row can exist and the file not (a laptop's copy of production has
 * the row and no bucket), and an `<img>` that fails draws a broken-image icon
 * beside its alt. A failed load falls back to the same styled name.
 */
export function BrandMark({ logo, name, inline = false }: {
  logo: string; name: string;
  /** In the phone top bar the name is not the page's heading. */
  inline?: boolean;
}) {
  const [failed, setFailed] = useState("");
  if (logo && failed !== logo) {
    return <img src={logo} alt={name} onError={() => setFailed(logo)} />;
  }
  return inline ? <span className="wordmark">{name}</span>
    : <h1 className="wordmark">{name}</h1>;
}

/** The Practices area's header (owner, 2026-11-05): the product's one-line
 *  lockup, reversed for the dark blue sidebar; its square alone when the
 *  sidebar is collapsed. The heading's text is the alt. */
export function ProductLockup({ collapsed = false, inline = false }: {
  collapsed?: boolean; inline?: boolean;
}) {
  const art = <img className={collapsed ? "product-mark" : "product-lockup"}
    src={collapsed ? PRODUCT_ART.markReversed : PRODUCT_ART.lineReversed} alt={PRODUCT_NAME} />;
  return inline ? art : <h1 className="product-heading">{art}</h1>;
}

const TENANT = ["FF", "CF", "VA"];

/** Where the sidebar gives way to the top bar's menu button and drawer. */
const PHONE_WIDTH = 860;

const CLIENT = ["FCC", "ECC"];

/** `group` is the heading the item sits under in the sidebar. A flat list of
 *  seventeen links is a list nobody reads; the groups say what each part of the
 *  product is for, and they are the same words the modules use. */
type NavItem = {
  /** A function where the label is one of the practice's words (lib/words). */
  to: string; label: string | ((w: Words) => string); roles?: string[]; group?: string;
  /** Every nav item has one (design brief, Tier 1). */
  icon: typeof Mail;
  /** Shown only when this holds for the person signed in. */
  when?: (me: Me) => boolean;
};

/** The Practices area's whole navigation (P2). */
const PLATFORM_NAV: NavItem[] = [
  { to: "/practices", label: "Practices", group: "Platform", icon: Building2 },
  { to: "/feedback", label: "Feedback", icon: Inbox },
];

export const NAV: NavItem[] = [
  // Matrix 4.18 — Module 1 has no client-facing surface, so every CRM entry is
  // scoped to tenant staff. Without this, an FCC saw the whole sidebar.
  { to: "/dashboard", label: "Dashboard", roles: TENANT, group: "Today", icon: LayoutGrid },
  // P8: a Command Center the practice has on, by its discipline alone. Second
  // in the list (2026-11-12): eighteenth, after Finance, it was below the fold
  // at 1366 and the owner did not find it.
  { to: "/centers/operations", label: "Operations", roles: ["FF", "CF", "VA"],
    group: "Command Centers", icon: Compass,
    when: (me) => (me.command_centers ?? []).includes("operations") },
  // P11: the plans, while any Command Center is on.
  { to: "/plans", label: "Plans", roles: ["FF", "CF", "VA"], icon: CalendarRange,
    when: (me) => !!me.has_plan },
  // P12: the worksheet tools, with any Command Center on.
  { to: "/tools", label: "Tools", roles: ["FF", "CF", "VA"], icon: Wrench,
    when: (me) => !!me.has_plan },
  // P10: the SOP studio, with any Command Center on.
  { to: "/sops", label: "SOPs", roles: ["FF", "CF", "VA"], icon: BookOpen,
    when: (me) => !!me.has_plan },
  { to: "/contacts", label: "Contacts", roles: TENANT , group: "Accounts" , icon: ContactIcon },
  { to: "/pipeline", label: "Pipeline", roles: TENANT , icon: Workflow },
  { to: "/companies", label: "Companies", roles: TENANT , icon: Building2 },
  // Matrix 6.9 — notes have no client-visible form in Beta.
  { to: "/notes", label: "Notes", roles: TENANT , icon: FileText },
  // Module 3. The client portal's own navigation arrives with done-item 10.
  { to: "/work", label: "Work", roles: TENANT , group: "The work" , icon: Target },
  { to: "/tasks", label: (w) => w.Tasks, roles: TENANT , icon: CheckSquare },
  { to: "/waiting", label: "Waiting on others", roles: TENANT , icon: Hourglass },
  // P18 Requests (docs/p18_requests.md): SkyRun Park City's alone, for the
  // practice owner and an associate assigned to it. Never an assistant's.
  { to: "/requests", label: "Requests", roles: ["FF", "CF"], icon: ClipboardCheck,
    when: (me) => !!me.has_requests },
  { to: "/digests", label: "Digests", roles: TENANT , icon: Mail },
  // Module 4. A VA sets a session up and sends the form; the call itself is the
  // fractional's, and the screen says so rather than hiding controls (§10).
  { to: "/strategy", label: "Strategy", roles: TENANT , icon: ClipboardList },
  // Module 5 — the queue. No client-facing surface exists (matrix §11).
  { to: "/meetings", label: "Meeting queue", roles: TENANT, icon: CalendarCheck },
  // Module 6 — replies that came back. No client-facing surface either
  // (matrix 12.5): these threads carry correspondence *about* a client.
  { to: "/replies", label: "Replies", roles: TENANT, icon: Reply },
  // Was the client's own log (FR-3.41). The owner reversed that on 2026-09-16:
  // the feed is the practice's view across every account, and a client is
  // refused the endpoint outright.
  { to: "/activity", label: "Activity", roles: TENANT , icon: ActivityIcon },
  // The practice reads the same report the client does, per company.
  { to: "/report", label: "Value report", roles: TENANT , icon: BarChart3 },
  // Every client's scorecard from one place (Bryan, 2026-10-22); the company
  // page's link stays.
  { to: "/scorecard", label: (w) => w.Scorecard, roles: ["FF", "CF", "VA"], icon: Gauge },
  // P4A. Not an assistant's: no financials (matrix 13.4a).
  { to: "/invoices", label: "Invoices", roles: ["FF", "CF"], icon: Receipt },
  // P5. The practice owner's only (matrix 13.1, 13.6–13.10).
  { to: "/finance", label: "Finance", roles: ["FF"], icon: Landmark },
  // Intake forms (docs/p14_intake_forms.md): the practice owner's, while a
  // client company has them on.
  { to: "/intake", label: "Owner intake", roles: ["FF"], icon: House,
    when: (me) => !!me.has_intake },
  // Owner agreements (docs/p15_owner_agreements.md): SkyRun's alone.
  { to: "/agreements", label: "Owner agreements", roles: ["FF"], icon: FileSignature,
    when: (me) => !!me.has_agreements },
  // The client portal: the same work, scoped to their company (FR-3.34).
  { to: "/work", label: "Our work", roles: CLIENT , group: "Your engagement" , icon: Target },
  // P11: the plan and the week, while the practice has a Command Center on.
  { to: "/plan/week", label: "This week", roles: CLIENT, icon: ListChecks,
    when: (me) => !!me.has_plan },
  { to: "/plan", label: "Plan", roles: CLIENT, icon: CalendarRange,
    when: (me) => !!me.has_plan },
  // P10: the SOPs published to this person.
  { to: "/sops", label: "SOPs", roles: CLIENT, icon: BookOpen,
    when: (me) => !!me.has_sops },
  // P12: worksheets the practice has shared with the client owner or a leader.
  { to: "/tools", label: "Shared with you", roles: CLIENT, icon: Wrench,
    when: (me) => !!me.has_tool_runs },
  { to: "/tasks", label: (w) => w.Tasks, roles: CLIENT , icon: CheckSquare },
  // P18: the company's requests, while they're on.
  { to: "/requests", label: "Requests", roles: CLIENT, icon: ClipboardCheck,
    when: (me) => !!me.has_requests },
  // Module 4B — replaces FR-3.38's progress report. A place they can go,
  // not a document somebody remembered to send.
  { to: "/report", label: "Where we are", roles: CLIENT , icon: BarChart3 },
  // M5 part 1: only for someone who sees at least one KPI.
  { to: "/scorecard", label: (w) => w.Scorecard, roles: CLIENT, icon: Gauge,
    when: (me) => !!me.has_scorecard },
  { to: "/invoices", label: "Invoices", roles: CLIENT, icon: Receipt },
  // E-signature (2026-10-29): what was sent to their company to sign.
  { to: "/documents", label: "Documents", roles: CLIENT, icon: FileSignature },
  // P7 phase 3: the client owner sets up their company's teams.
  { to: "/team", label: "Your team", roles: ["FCC"], icon: Users },
  // Intake forms: the company's managers and above, while they're on.
  { to: "/intake", label: "Owner intake", roles: CLIENT, icon: House,
    when: (me) => !!me.has_intake },
  { to: "/agreements", label: "Owner agreements", roles: CLIENT, icon: FileSignature,
    when: (me) => !!me.has_agreements },
  { to: "/vendors", label: "Vendors", roles: TENANT , group: "Elsewhere" , icon: Store },
  { to: "/sending-queue", label: "Sending queue", roles: TENANT , icon: Send },
  { to: "/campaigns", label: "Campaigns", roles: TENANT , icon: Megaphone },
  { to: "/outbox", label: "Outbox (send log)", roles: TENANT , icon: Inbox },
  // U2 (2026-10-20): one door for every importer; the contacts one is behind it.
  { to: "/import", label: "Import", roles: ["FF", "VA"] , icon: Upload },
  // Settings left the sidebar for the profile menu (UI 3): screens/Settings.
];

/** Pre-link a new note to the record on screen; everything else stays optional. */
function captureDefaults(pathname: string) {
  const contact = matchPath("/contacts/:id", pathname);
  if (contact) return { contact: contact.params.id ?? null };
  const company = matchPath("/companies/:id", pathname);
  if (company) return { company: company.params.id ?? null };
  const task = matchPath("/tasks/:id", pathname);
  if (task) return { task: task.params.id ?? null };
  return {};
}

export function App() {
  const location = useLocation();
  // P16: the page's content security policy follows the address: moving to
  // or from a bank page reloads it (docs/p16_card_page_scripts.md).
  usePagePolicy(location.pathname);
  // The pages reachable with **no session at all**: the cadence link in
  // every digest footer (FR-3.33a), the pre-call form (FR-4.6, matrix
  // 10.13), unsubscribe, and an invoice's pay link (P4 part 3). They render
  // before the sign-in check below.
  //
  // They are rendered inside <Routes>, not returned bare. `useParams()` reads
  // from the matched route, so a bare element gets an EMPTY params object and
  // the page fetches `/api/.../undefined` — which the server answers, quite
  // correctly, with "this link has expired". That is the 2026-09-19 bug: a
  // valid token, a valid session, and a page that never sent it.
  const isPublic = matchPath("/updates/:token", location.pathname)
    || matchPath("/strategy/precall/:token", location.pathname)
    || matchPath("/unsubscribe/:token", location.pathname)
    || matchPath("/pay/:token", location.pathname)
    || matchPath("/sign/:token", location.pathname);
  if (isPublic) {
    return (
      <Routes>
        <Route path="/updates/:token"
          element={<LinkBranded kind="cadence"><CadenceLink /></LinkBranded>} />
        <Route path="/strategy/precall/:token"
          element={<LinkBranded kind="precall"><PreCallForm /></LinkBranded>} />
        <Route path="/unsubscribe/:token"
          element={<LinkBranded kind="unsubscribe"><Unsubscribe /></LinkBranded>} />
        <Route path="/pay/:token"
          element={<LinkBranded kind="pay"><PayLink /></LinkBranded>} />
        <Route path="/sign/:token"
          element={<LinkBranded kind="sign"><SignDocument /></LinkBranded>} />
      </Routes>
    );
  }

  const qc = useQueryClient();
  const { data: me, isLoading, isError } = useQuery<Me>({
    queryKey: ["me"],
    queryFn: () => api.get<Me>("/api/me"),
    retry: false,
    // A demo visitor's copy asks again now and then, so an AI allowance used
    // up, or the day it ends, shows without a reload (2026-10-17).
    refetchInterval: (query) => (query.state.data?.demo_visitor ? 30000 : false),
  });

  // White-label: every client-facing surface wears the practice's name, colours
  // and logo; only staff screens name the product. Unauthenticated too — the
  // signed-out screen is the first thing a client with a dead session sees.
  const { data: brand } = useBranding();
  // P2: the Practices area is a staff screen with no practice bound.
  const platform = me?.area === "platform";
  const staff = platform || (!!me?.role && TENANT.includes(me.role));
  // Manual only, and remembered in this browser (design brief, Tier 1).
  const [chosen, setCollapsed] = useRemembered("enhq.sidebar.collapsed", false);
  // Narrow windows collapse it; widening gives it back. The remembered choice
  // is never overwritten, so a deliberate collapse survives both.
  const narrow = useNarrowWindow();
  // Phone width (owner, 2026-10-26): no sidebar at all. The top bar carries
  // the brand and a menu button, and the menu opens as a drawer over the page,
  // so every page starts at the top rather than a screen of icons down.
  const phone = useNarrowWindow(PHONE_WIDTH);
  const [drawer, setDrawer] = useState(false);
  const collapsed = !phone && (chosen || narrow);
  // A link followed in the drawer is a page left: the drawer goes with it.
  useEffect(() => { setDrawer(false); }, [location.pathname]);
  useEffect(() => {
    if (!drawer) return;
    const onKey = (event: KeyboardEvent) => { if (event.key === "Escape") setDrawer(false); };
    document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [drawer]);
  useEffect(() => { if (!phone) setDrawer(false); }, [phone]);
  const wordmark = (staff ? brand?.product_name : brand?.display_name) ?? "";
  const palette = brand?.palette;

  // P1: a client's portal wears the practice's whole color family; staff
  // screens keep the product's look, so their tokens are removed, not set.
  useEffect(() => {
    if (!palette) return;
    applyPortalTokens(document.documentElement,
      staff ? null : { primary: palette.header, accent: palette.accent });
  }, [palette, staff]);

  useEffect(() => {
    if (wordmark) document.title = wordmark;
  }, [wordmark]);

  // The tab icon: the product's for staff, the practice's mark (or its
  // initials) for everyone else. In production the server already wrote the
  // right one into index.html (config/spa.py); this keeps the dev server and
  // a sign-in within the page right.
  useEffect(() => {
    if (!brand) return;
    // Signed out, no practice is known: the product's icon (P2).
    setFavicon(staff || !brand.mark_url ? PRODUCT_FAVICON : brand.mark_url);
  }, [brand, staff]);

  // The server ended the session (signed out elsewhere, or 12 hours idle):
  // ask who we are again, which shows the sign-in screen.
  useEffect(() => {
    const ended = () => { qc.invalidateQueries({ queryKey: ["me"] }); };
    window.addEventListener(SIGNED_OUT_EVENT, ended);
    return () => window.removeEventListener(SIGNED_OUT_EVENT, ended);
  }, [qc]);

  if (isLoading) return <main style={{ padding: "2rem" }}>Loading…</main>;

  if (isError || !me?.authenticated) {
    return <SignedOut practice={brand?.display_name || ""}
      microsoft={Boolean(brand?.microsoft_sign_in)} />;
  }

  // P2: a practice owner reads and accepts the beta agreement before anything
  // else; the server refuses every other call until then.
  if (me.agreement_required) return <AgreementGate />;

  // P4 part 5: a suspended practice's staff see one screen, on the server as
  // well: the practice owner can pay from it.
  if (me.suspended) return <Suspended me={me} />;

  // A demo visitor's copy: first their one tick, then, until it is ready,
  // only that it is being set up (2026-10-17).
  if (me.demo_visitor?.agreement_required) return <DemoAgreement me={me} />;
  if (me.demo_visitor && me.demo_visitor.state !== "ready") return <DemoSettingUp me={me} />;

  // The platform owner's pages keep the default words (2026-10-15).
  const words = makeWords(platform ? null : me.words);
  const visible = platform ? PLATFORM_NAV
    : NAV.filter((n) => (!n.roles || (me.role && n.roles.includes(me.role)))
      && (!n.when || n.when(me)));

  return (
    <WordsProvider pairs={platform ? null : me.words}>
    <div className={["layout", collapsed && "collapsed", phone && "phone",
                     drawer && "drawer-open"].filter(Boolean).join(" ")}>
      {phone && drawer && (
        <div className="drawer-backdrop" aria-hidden="true" onClick={() => setDrawer(false)} />)}
      <aside id="app-menu" className="sidebar" aria-label="Menu"
        {...(phone ? { role: "dialog", "aria-modal": drawer, hidden: !drawer } : {})}>
        <div className="brand">
          {platform ? <ProductLockup collapsed={collapsed} />
            : <BrandMark logo={staff ? "" : brand?.logo_url ?? ""} name={wordmark} />}
          {/* P1: staff see which practice they are in, under the product. */}
          {staff && brand?.display_name && (
            <div className="practice" aria-label="Practice">{brand.display_name}</div>)}
          {phone && (
            <button className="icon-button drawer-close" aria-label="Close the menu"
              onClick={() => setDrawer(false)}><X size={18} /></button>)}
        </div>
        {/* Its own block, above the New note button: inside the brand block it
            overflowed under the button and the dropdown could not be reached. */}
        <AreaSwitch me={me} />
        {me.role && TENANT.includes(me.role) && <NoteCapture defaults={captureDefaults(location.pathname)} />}
        <nav>
          {visible.map((n) => ({ ...n, label: typeof n.label === "string" ? n.label
            : n.label(words) })).map((n) => (
            <Fragment key={`${n.to}-${n.label}`}>
              {n.group && <div className="nav-group">{n.group}</div>}
              <NavLink to={n.to} end={n.to === "/work" || n.to === "/report" || n.to === "/plan"}
                title={collapsed ? n.label : undefined}
                className={({ isActive }) => (isActive ? "active" : "")}>
                <n.icon size={18} strokeWidth={1.75} aria-hidden="true" />
                <span className="label">{n.label}</span>
              </NavLink>
            </Fragment>
          ))}
        </nav>
      </aside>
      <div className="content">
      {/* UI 3: who is signed in, Collapse and Feedback live in the bar now. */}
      <TopBar me={me} practice={brand?.display_name ?? ""} collapsed={collapsed}
        phone={phone ? { open: drawer, onOpen: () => setDrawer(true),
                         brand: platform ? <ProductLockup inline />
                           : <BrandMark logo={staff ? "" : brand?.logo_url ?? ""}
                                  name={staff ? brand?.display_name || wordmark : wordmark} inline /> }
          : undefined}
        // On a narrow window the toggle expands over the content rather than
        // fighting the width: the choice it writes is still the manual one.
        onToggleSidebar={() => setCollapsed(!chosen)}
        feedback={!platform && !!me.role && TENANT.includes(me.role)} />
      {/* FR-3.42 — never dismissible; stopping is the only way out. Outside
          the page's own width, so it runs the whole way across. */}
      <ActingBanner me={me} />
      <main>
        <TopScrollbars />
        <DemoBanner me={me} />
        <ErrorBoundary>
          {me.role && TENANT.includes(me.role) && <PendingUploads />}
          {platform ? (
            <Routes>
              <Route path="/feedback" element={<PlatformFeedback />} />
              <Route path="/profile" element={<Profile />} />
              <Route path="*" element={<Practices me={me} />} />
            </Routes>
          ) : (
          <Routes>
            {/* The landing page (design brief, Tier 2). A client user never
                reaches it: their landing page is the portal. */}
            <Route path="/" element={
              <Landing role={me.role} staff={<Dashboard me={me} />} other={<Contacts me={me} />} />} />
            <Route path="/dashboard" element={<Dashboard me={me} />} />
            <Route path="/contacts" element={<Contacts me={me} />} />
            <Route path="/contacts/:id" element={<ContactDetail me={me} />} />
            <Route path="/merge/:aId/:bId" element={<Merge />} />
            <Route path="/contacts/duplicates" element={<Duplicates />} />
            <Route path="/pipeline" element={<Pipeline />} />
            <Route path="/companies" element={<Companies me={me} />} />
            <Route path="/companies/:id" element={<CompanyDetail me={me} />} />
            {/* M5 part 1: a client's scorecard, for the practice. */}
            <Route path="/companies/:id/scorecard" element={<Scorecard me={me} />} />
            <Route path="/companies/:id/plan" element={<PlanScreen me={me} />} />
            <Route path="/plans" element={<PlansScreen />} />
            <Route path="/plans/practice" element={<PlanScreen me={me} practice />} />
            <Route path="/tools" element={<ToolsScreen me={me} />} />
            <Route path="/tools/:ref/edit" element={<ToolEditorScreen />} />
            <Route path="/tool-runs/:id" element={<ToolRunScreen me={me} />} />
            <Route path="/sops" element={<SopsScreen me={me} />} />
            <Route path="/sops/:id" element={<SopScreen me={me} />} />
            <Route path="/sop-brainstorms/:id" element={<SopBrainstormScreen />} />
            <Route path="/companies/:id/scorecard/enter" element={<ScorecardEntry me={me} />} />
            {/* ...and the portal's own. */}
            <Route path="/scorecard" element={me.role === "FF" || me.role === "CF" || me.role === "VA"
              ? <ScorecardCompanies me={me} /> : <Scorecard me={me} />} />
            <Route path="/scorecard/practice/setup" element={<PracticeScorecardSetup me={me} />} />
            <Route path="/scorecard/enter" element={<ScorecardEntry me={me} />} />
            <Route path="/vendors" element={<Vendors />} />
            <Route path="/sending-queue" element={<SendingQueue me={me} />} />
            <Route path="/waiting" element={<WaitingOnOthers />} />
            <Route path="/campaigns" element={<Campaigns />} />
            <Route path="/campaigns/:id" element={<CampaignDetail />} />
            <Route path="/outbox" element={<Outbox />} />
            <Route path="/import" element={<ImportDoor />} />
            <Route path="/import/contacts" element={<ImportWizard />} />
            {/* Everyone signed in, client users included (UI 3 spec §5). The
                practice's team also connect their calendar there (2026-10-27). */}
            <Route path="/profile" element={<Profile
              staff={!!me.role && ["FF", "CF", "VA"].includes(me.role)} />} />
            {/* Settings: one page, the same addresses as before (UI 3, D4). */}
            <Route path="/settings" element={<Settings me={me} />} />
            <Route path="/settings/email"
              element={<Settings me={me}>{me.demo_visitor ? <DemoEmailSettings me={me} />
                : <EmailSettings me={me} />}</Settings>} />
            <Route path="/settings/demo"
              element={<Settings me={me}><DemoSettings me={me} /></Settings>} />
            <Route path="/settings/branding" element={<Settings me={me}><Branding /></Settings>} />
            {/* Wording is a section of Branding now (2026-10-15); the old
                address still lands on it. */}
            <Route path="/settings/words" element={<Navigate to="/settings/branding#wording" replace />} />
            <Route path="/referrals" element={<Settings me={me}><ReferralSettings /></Settings>} />
            <Route path="/rules" element={<Settings me={me}><StageRules /></Settings>} />
            <Route path="/settings/templates"
              element={<Settings me={me}><EmailTemplates /></Settings>} />
            {me.role === "FF" && <Route path="/settings/documents"
              element={<Settings me={me}><DocumentTemplates /></Settings>} />}
            <Route path="/staff" element={<Settings me={me}><Staff me={me} /></Settings>} />
            <Route path="/ai-usage" element={<Settings me={me}><AiUsage /></Settings>} />
            {me.role === "FF" && <Route path="/settings/command-centers"
              element={<Settings me={me}><CommandCentersSettings me={me} /></Settings>} />}
            <Route path="/centers/:code" element={<CommandCenterPage me={me} />} />
            {me.role === "FF" && <Route path="/settings/digests"
              element={<Settings me={me}><DigestSettings /></Settings>} />}
            {/* The practice owner's only, as the card was on Notes. */}
            {me.role === "FF" && <Route path="/settings/tags"
              element={<Settings me={me}><ContactTags /></Settings>} />}
            {me.role === "FF" && <Route path="/settings/notes"
              element={<Settings me={me}><NotesSettingsPage /></Settings>} />}
            <Route path="/notes" element={<Notes me={me} />} />
            <Route path="/notes/pin-reset/:token" element={<PinReset />} />
            {/* The panel owns both: a link into one note still opens it, and
                opens it beside the list rather than instead of it. */}
            <Route path="/notes/:id" element={<Notes me={me} />} />
            <Route path="/tasks" element={<Tasks me={me} />} />
            {/* The editor is a panel over the board, not a page of its own
                (design brief, Tier 1), so the task's URL renders the board
                with the sheet on top of it. */}
            <Route path="/tasks/:id" element={<Tasks me={me} />} />
            {me.has_agreements && <Route path="/agreements"
              element={<AgreementsScreen me={me} />} />}
            {me.has_agreements && <Route path="/agreements/new"
              element={<AgreementNew me={me} />} />}
            {me.has_agreements && <Route path="/agreements/settings/:companyId"
              element={<AgreementSettings me={me} />} />}
            {me.has_agreements && <Route path="/agreements/authority/:companyId"
              element={<AgreementAuthority me={me} />} />}
            {me.has_agreements && <Route path="/agreements/:id"
              element={<AgreementDetail me={me} />} />}
            {(me.role === "FF" || me.role === "FCC") && <Route path="/permissions/:companyId"
              element={<PeoplePermissions me={me} />} />}
            {me.has_requests && <Route path="/requests" element={<RequestsHome me={me} />} />}
            {me.has_requests && <Route path="/requests/:companyId"
              element={<RequestQueue me={me} />} />}
            {me.has_requests && <Route path="/requests/:companyId/new"
              element={<RequestLog me={me} />} />}
            {me.has_requests && <Route path="/requests/:companyId/settings"
              element={<RequestSettings me={me} />} />}
            {me.has_requests && <Route path="/requests/:companyId/r/:requestId"
              element={<RequestDetail me={me} />} />}
            {me.has_intake && <Route path="/intake" element={<IntakeScreen me={me} />} />}
            {me.has_intake && <Route path="/intake/:id" element={<IntakeReview me={me} />} />}
            {me.has_intake && <Route path="/intake/settings/:companyId"
              element={<IntakeSettings me={me} />} />}
            <Route path="/work" element={<Work me={me} />} />
            <Route path="/plan" element={<PlanScreen me={me} />} />
            <Route path="/plan/week" element={<ThisWeekScreen />} />
            <Route path="/work/goals/:id" element={<WorkParentDetail me={me} kind="goal" />} />
            <Route path="/work/projects/:id" element={<WorkParentDetail me={me} kind="project" />} />
            <Route path="/meetings" element={<Meetings me={me} />} />
            <Route path="/replies" element={<Replies me={me} />} />
            <Route path="/strategy" element={<Sessions me={me} />} />
            <Route path="/strategy/template" element={<SessionTemplate me={me} />} />
            <Route path="/strategy/templates/:id/build" element={<TemplateBuilder me={me} />} />
            <Route path="/strategy/:id" element={<SessionDetail me={me} />} />
            <Route path="/digests" element={<Digests me={me} />} />
            <Route path="/report" element={<Report me={me} />} />
            <Route path="/report/:id" element={<Report me={me} />} />
            <Route path="/activity" element={<Activity me={me} />} />
            {/* P4A. One address, two views: a client sees what their company
                was sent; the practice sees and writes its invoices. */}
            <Route path="/invoices" element={me.role && CLIENT.includes(me.role)
              ? <ClientInvoices /> : <Invoices me={me} />} />
            <Route path="/invoices/:id" element={<InvoiceDetail me={me} />} />
            {me.role && CLIENT.includes(me.role) && <Route path="/documents"
              element={<><PortalDocuments />{me.has_agreements
                && <OwnerAgreementDocs companyId={me.client_company} />}</>} />}
            {me.role === "FCC" && <Route path="/team" element={<YourTeam me={me} />} />}
            {me.role === "FF" && <Route path="/settings/invoices"
              element={<Settings me={me}><InvoiceSettings /></Settings>} />}
            {me.role === "FF" && <Route path="/settings/billing"
              element={<Settings me={me}><BillingSettings /></Settings>} />}
            {/* P5: the books. No route at all for anyone but the practice owner. */}
            {me.role === "FF" && (
              <>
                <Route path="/finance" element={<Finance tab="entries" />} />
                <Route path="/finance/reconcile" element={<Finance tab="reconcile" />} />
                <Route path="/finance/forecast" element={<Finance tab="forecast" />} />
                <Route path="/finance/pnl" element={<Finance tab="pnl" />} />
                <Route path="/finance/import" element={<Finance tab="import" />} />
                <Route path="/finance/1099" element={<Finance tab="payees" />} />
                <Route path="/finance/balance" element={<Finance tab="balance" />} />
                <Route path="/finance/export" element={<Finance tab="export" />} />
                {/* P6 M4: the personal side. */}
                <Route path="/finance/personal" element={<Finance personalTab="overview" />} />
                <Route path="/finance/personal/forecast"
                  element={<Finance personalTab="forecast" />} />
                <Route path="/finance/personal/goals"
                  element={<Finance personalTab="goals" />} />
                <Route path="/finance/personal/debts"
                  element={<Finance personalTab="debts" />} />
                <Route path="/finance/personal/retirement"
                  element={<Finance personalTab="retirement" />} />
                <Route path="/finance/personal/household"
                  element={<Finance personalTab="household" />} />
                <Route path="/finance/personal/taxes"
                  element={<Finance personalTab="taxes" />} />
                <Route path="/finance/personal/entries"
                  element={<Finance personalTab="entries" />} />
                <Route path="/finance/personal/import"
                  element={<Finance personalTab="import" />} />
                <Route path="/finance/personal/accounts"
                  element={<Finance personalTab="accounts" />} />
                <Route path="/finance/personal/categories"
                  element={<Finance personalTab="categories" />} />
                <Route path="/settings/finance"
                  element={<Settings me={me}><FinanceSettings /></Settings>} />
              </>
            )}
          </Routes>
          )}
        </ErrorBoundary>
        <ToastHost />
      </main>
      </div>
    </div>
    </WordsProvider>
  );
}

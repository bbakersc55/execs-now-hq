/** P18 Requests (docs/p18_requests.md, "Screens"): the queue, logging a
 *  request, a request's page, the settings, the People permissions tick and
 *  the menu. Every date here is fixed: nothing reads the real clock. */
import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { NAV } from "../App";
import type { Me } from "../lib/api";
import type { LogForm, Queue, RequestPage, Settings } from "../lib/requests";
import { mockApi, renderRoute } from "../test/render";
import { PeoplePermissions } from "./PeoplePermissions";
import { RequestDetail, RequestSettings } from "./RequestDetail";
import { RequestLog, RequestQueue } from "./Requests";

const ME = { role: "ECC", full_name: "Jackie Doe" } as unknown as Me;
const CO = "11111111-1111-1111-1111-111111111111";
const RID = "33333333-3333-3333-3333-333333333333";
const BASE = `/api/requests/companies/${CO}`;

afterEach(() => vi.unstubAllGlobals());

function queue(over: Partial<Queue> = {}): Queue {
  return {
    company: { id: CO, name: "SkyRun Park City" }, time_zone: "America/Denver",
    today: "2027-02-03", view: "open", q: "",
    counts: { open: 2, due_today: 1, past_due: 1 },
    rows: [
      { id: RID, label: "R-1", number: 1, homeowner: "Pat Owner", unit: "Silver Star 204",
        arrived_on: "2027-02-01", logged_later: 0, due_on: "2027-02-03", state: "due_today",
        standing: "due today", past_due: false, assignee: "Matt Example", step: "Logged",
        corrected: false, came_back: false, follows: null },
      { id: "r2", label: "R-2", number: 2, homeowner: "Lee Owner", unit: "Deer Valley 12",
        arrived_on: "2027-01-27", logged_later: 2, due_on: "2027-01-29", state: "late",
        standing: "3 business days late", past_due: true, assignee: "", step: "Logged",
        corrected: true, came_back: false, follows: null },
    ],
    more: false, may: { log: true, settings: false }, ...over,
  };
}

const FIELDS = [
  { key: "homeowner", label: "Homeowner", kind: "text" as const, required: true },
  { key: "unit", label: "Unit", kind: "text" as const, required: true },
  { key: "number_means", label: "What the owner's number means", kind: "choice" as const,
    required: true, choices: ["Net to the owner", "What guests pay"] },
];

const FORM: LogForm = {
  company: { id: CO, name: "SkyRun Park City" }, today: "2027-02-03",
  types: [{ id: "t1", name: "Owner rate change", deadline_days: 2,
            words_label: "The request, in the owner's words", fields: FIELDS }],
  arrived_by: [{ value: "email", label: "Email" }, { value: "call", label: "Call" }],
  earlier: [],
};

function page(over: Partial<RequestPage> = {}): RequestPage {
  return {
    id: RID, label: "R-1", number: 1, company: { id: CO, name: "SkyRun Park City" },
    time_zone: "America/Denver",
    type: { id: "t1", name: "Owner rate change",
            words_label: "The request, in the owner's words", fields: FIELDS },
    values: { homeowner: "Pat Owner", unit: "Silver Star 204",
              number_means: "Net to the owner" },
    words: "Please set $289 a night.", arrived_on: "2027-02-01", arrived_by: "email",
    arrived_by_label: "Email", logged_at: "2027-02-01T17:00:00Z", logged_by: "Jackie Doe",
    logged_later: 0, deadline_days: 2, due_on: "2027-02-03", state: "due_today",
    standing: "due today", past_due: false, assignee: { id: "u-matt", name: "Matt Example" },
    step: "implemented", step_label: "Implemented", step_line: "$289 a night Jul 1-7",
    step_at: "2027-02-02T18:30:00Z", step_by: "Matt Example", confirmed_at: null,
    confirmed_by: "", withdrawn_at: null, withdrawn_by: "", withdrawn_reason: "",
    follows: null, followed_by: [], corrected: false, history: [],
    may: { step: false, confirm: true, reassign: false, edit: false, withdraw: false,
           correct: {} },
    why: { edit: "", withdraw: "", correct: {} }, assignees: [], ...over,
  };
}

const SETTINGS: Settings = {
  company: { id: CO, name: "SkyRun Park City" },
  types: [{ id: "t1", name: "Owner rate change", deadline_days: 2, assignee: "u-matt",
            assignee_name: "Matt Example" }],
  assignees: [{ id: "u-matt", name: "Matt Example" }, { id: "u-lee", name: "Lee Example" }],
  most_deadline_days: 30,
  calendar: { time_zone: "America/Denver", weekdays: [0, 1, 2, 3, 4],
              closed: [{ day: "2026-12-24", name: "Christmas Eve" }] },
  time_zones: ["America/Denver", "America/New_York"],
  weekday_names: ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday",
                  "Sunday"],
};

describe("the queue", () => {
  it("shows each request's clock, marks the late ones and filters by view", async () => {
    const api = mockApi({ [BASE]: queue() });
    vi.stubGlobal("fetch", api);
    renderRoute(<RequestQueue me={ME} />, { path: "/requests/:companyId",
                                            route: `/requests/${CO}` });
    const late = await screen.findByTestId("request-R-2");
    expect(late).toHaveClass("past-due");
    expect(late.textContent).toMatch(/3 business days late/);
    expect(late.textContent).toMatch(/Logged 2 business days after it arrived/);
    expect(late.textContent).toMatch(/Nobody/);
    expect(within(late).getByText("Corrected")).toBeInTheDocument();
    expect(screen.getByTestId("request-R-1").textContent).toMatch(/Due today/);
    expect(screen.getByRole("link", { name: "R-1" }))
      .toHaveAttribute("href", `/requests/${CO}/r/${RID}`);
    expect(screen.getByRole("link", { name: "Log a request" }))
      .toHaveAttribute("href", `/requests/${CO}/new`);
    expect(screen.queryByRole("link", { name: "Settings" })).toBeNull();
    fireEvent.click(screen.getByRole("button", { name: "Past due (1)" }));
    await waitFor(() => expect(api.calls.some((c) => c.url.includes("view=past_due")))
      .toBe(true));
  });

  it("gives a Viewer no way to log, and the client owner the settings", async () => {
    vi.stubGlobal("fetch", mockApi({ [BASE]: queue({ may: { log: false, settings: true } }) }));
    renderRoute(<RequestQueue me={ME} />, { path: "/requests/:companyId",
                                            route: `/requests/${CO}` });
    expect(await screen.findByRole("link", { name: "Settings" }))
      .toHaveAttribute("href", `/requests/${CO}/settings`);
    expect(screen.getByRole("link", { name: "People and permissions" }))
      .toHaveAttribute("href", `/permissions/${CO}`);
    expect(screen.queryByRole("link", { name: "Log a request" })).toBeNull();
  });
});

describe("logging a request", () => {
  it("previews the due day, refuses a future day and sends what was entered", async () => {
    const api = mockApi({
      [`${BASE}/preview?type=t1&arrived=2027-01-27`]: {
        due_on: "2027-01-29", late: true, words: "3 business days late", future: false },
      [`${BASE}/preview`]: {
        due_on: "2027-02-05", late: false, words: "due in 2 business days", future: false },
      [`POST ${BASE}`]: () => ({ status: 201, body: page() }),
      [`${BASE}/form`]: FORM,
    });
    vi.stubGlobal("fetch", api);
    renderRoute(<RequestLog me={ME} />, { path: "/requests/:companyId/new",
                                          route: `/requests/${CO}/new` });
    expect((await screen.findByTestId("due-preview")).textContent)
      .toMatch(/Due by the end of Friday, February 5 \(due in 2 business days\)\./);
    const day = screen.getByLabelText("The day it arrived");
    fireEvent.change(day, { target: { value: "2027-01-27" } });
    await waitFor(() => expect(screen.getByTestId("due-preview").textContent)
      .toMatch(/Friday, January 29: it is already past its deadline\./));
    fireEvent.change(day, { target: { value: "2027-02-04" } });
    expect(await screen.findByText("The day it arrived can't be in the future."))
      .toBeInTheDocument();
    expect(screen.getByRole("button", { name: "Log the request" })).toBeDisabled();
    fireEvent.change(day, { target: { value: "2027-02-03" } });
    fireEvent.change(screen.getByLabelText("Homeowner"), { target: { value: "Pat Owner" } });
    fireEvent.change(screen.getByLabelText("Unit"), { target: { value: "Silver Star 204" } });
    fireEvent.click(screen.getByLabelText("Net to the owner"));
    fireEvent.click(screen.getByLabelText("Call"));
    fireEvent.change(screen.getByLabelText("The request, in the owner's words"),
                     { target: { value: "Please set $289 a night." } });
    fireEvent.click(screen.getByRole("button", { name: "Log the request" }));
    await waitFor(() => expect(api.calls.find((c) => c.method === "POST")?.body).toEqual({
      type: "t1", arrived_on: "2027-02-03", arrived_by: "call",
      words: "Please set $289 a night.",
      values: { homeowner: "Pat Owner", unit: "Silver Star 204",
                number_means: "Net to the owner" } }));
  });
});

describe("a request's page", () => {
  it("lets the assignee confirm once the step is recorded", async () => {
    const done = page({ confirmed_at: "2027-02-03T16:00:00Z", confirmed_by: "Matt Example",
                        state: "on_time", standing: "on time",
                        may: { ...page().may, confirm: false } });
    const api = mockApi({
      [`POST /api/requests/${RID}/confirm`]: () => ({ body: done }),
      [`/api/requests/${RID}`]: page(),
    });
    vi.stubGlobal("fetch", api);
    renderRoute(<RequestDetail me={ME} />, { path: "/requests/:companyId/r/:requestId",
                                             route: `/requests/${CO}/r/${RID}` });
    expect((await screen.findByTestId("standing")).textContent).toBe("Due today");
    expect(screen.getByText(/\$289 a night Jul 1-7/)).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Confirmed to owner" }));
    await waitFor(() => expect(screen.getByTestId("standing").textContent).toBe("On time"));
    expect(screen.queryByRole("button", { name: "Confirmed to owner" })).toBeNull();
    expect(api.calls.some((c) => c.method === "POST" && c.url.endsWith("/confirm")))
      .toBe(true);
  });

  it("says why Bryan's rule stops a manager instead of hiding it silently", async () => {
    const RULE = "This request is or was assigned to you, so someone else must make this "
      + "change.";
    vi.stubGlobal("fetch", mockApi({ [`/api/requests/${RID}`]: page({
      may: { step: false, confirm: false, reassign: true, edit: false, withdraw: false,
             correct: { arrived_on: false } },
      why: { edit: RULE, withdraw: RULE, correct: { arrived_on: RULE } },
      assignees: [{ id: "u-matt", name: "Matt Example" }, { id: "u-lee", name: "Lee Example" }],
    }) }));
    renderRoute(<RequestDetail me={ME} />, { path: "/requests/:companyId/r/:requestId",
                                             route: `/requests/${CO}/r/${RID}` });
    expect(await screen.findByText(RULE)).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "Edit" })).toBeNull();
    expect(screen.queryByRole("button", { name: "Withdraw" })).toBeNull();
    expect(screen.queryByRole("button", { name: "Correct it" })).toBeNull();
    expect(screen.getByRole("button", { name: "Reassign" })).toBeInTheDocument();
  });

  it("clears a step recorded by mistake, as a correction with its reason", async () => {
    const api = mockApi({
      [`POST /api/requests/${RID}/correct`]: () => ({ body: page({
        step: "", step_label: "", step_line: "", step_at: null, step_by: "", corrected: true,
        may: { ...page().may, confirm: false, correct: { arrived_on: true } } }) }),
      [`/api/requests/${RID}`]: page({
        may: { ...page().may, confirm: false, correct: { arrived_on: true, step_at: true } } }),
    });
    vi.stubGlobal("fetch", api);
    renderRoute(<RequestDetail me={ME} />, { path: "/requests/:companyId/r/:requestId",
                                             route: `/requests/${CO}/r/${RID}` });
    fireEvent.change(await screen.findByLabelText("What to correct"),
                     { target: { value: "step_at" } });
    fireEvent.click(screen.getByLabelText(/recorded by mistake: clear it/));
    fireEvent.change(screen.getByLabelText("Why"),
                     { target: { value: "Recorded on the wrong request" } });
    fireEvent.click(screen.getByRole("button", { name: "Correct it" }));
    await waitFor(() => expect(api.calls.find((c) => c.url.endsWith("/correct"))?.body)
      .toEqual({ field: "step_at", value: null, reason: "Recorded on the wrong request" }));
    expect(await screen.findByText("Corrected")).toBeInTheDocument();
  });

  it("tells its history in words: times and days in the company's zone, a step as done",
     async () => {
    const base = { actor: "Lee Example", reason: "", old: "" };
    vi.stubGlobal("fetch", mockApi({ [`/api/requests/${RID}`]: page({
      corrected: true, confirmed_at: "2027-02-03T23:40:00Z", confirmed_by: "Matt Example",
      history: [
        { ...base, kind: "step", kind_label: "Implemented", actor: "Matt Example",
          at: "2027-02-02T18:30:00Z", field: "step", field_label: "",
          new: "$289 a night Jul 1-7", shape: "text" },
        { ...base, kind: "confirmed", kind_label: "Confirmed to owner", actor: "Matt Example",
          at: "2027-02-04T16:10:00Z", field: "confirmed_at",
          field_label: "When it was confirmed", new: "2027-02-04T16:10:00+00:00",
          shape: "time" },
        { ...base, kind: "corrected", kind_label: "Time corrected", at: "2027-02-05T17:00:00Z",
          field: "confirmed_at", field_label: "When it was confirmed",
          old: "2027-02-04T16:10:00+00:00", new: "2027-02-03T16:40:00-07:00",
          reason: "Told her by phone on Wednesday", shape: "time" },
        { ...base, kind: "corrected", kind_label: "Time corrected", at: "2027-02-05T17:05:00Z",
          field: "arrived_on", field_label: "The day it arrived", old: "2027-02-02",
          new: "2027-02-01", reason: "It came on Monday", shape: "day" },
        { ...base, kind: "corrected", kind_label: "Time corrected", at: "2027-02-05T17:06:00Z",
          field: "deadline_days", field_label: "The deadline", old: "2", new: "3",
          reason: "Agreed with the owner", shape: "days" },
      ],
    }) }));
    renderRoute(<RequestDetail me={ME} />, { path: "/requests/:companyId/r/:requestId",
                                             route: `/requests/${CO}/r/${RID}` });
    const history = await screen.findByTestId("history");
    const items = within(history).getAllByRole("listitem");
    expect(items[0]).toHaveTextContent(/^Feb 2, 11:30\sAM · Matt Example\s*Implemented: \$289 a night Jul 1-7$/);
    expect(items[1]).toHaveTextContent(/Confirmed to owner$/);
    expect(items[2]).toHaveTextContent(/Time corrected: When it was confirmed Feb 4, 9:10\sAM → Feb 3, 4:40\sPM \(Told her by phone on Wednesday\)$/);
    expect(items[3]).toHaveTextContent(/The day it arrived Tuesday, February 2 → Monday, February 1/);
    expect(items[4]).toHaveTextContent(/The deadline 2 business days → 3 business days/);
    expect(history.textContent).not.toMatch(/\d{4}-\d{2}-\d{2}/);
    expect(history).not.toHaveTextContent("Implemented or declined");
  });

  it("offers nothing to change on a withdrawn request", async () => {
    vi.stubGlobal("fetch", mockApi({ [`/api/requests/${RID}`]: page({
      withdrawn_at: "2027-02-02T16:00:00Z", withdrawn_by: "Lee Example",
      withdrawn_reason: "A duplicate", state: "withdrawn", standing: "withdrawn",
      may: { step: false, confirm: false, reassign: false, edit: false, withdraw: false,
             correct: {} },
    }) }));
    renderRoute(<RequestDetail me={ME} />, { path: "/requests/:companyId/r/:requestId",
                                             route: `/requests/${CO}/r/${RID}` });
    expect(await screen.findByText(/by Lee Example: A duplicate/)).toBeInTheDocument();
    expect(screen.queryByText("Manage")).toBeNull();
    expect(screen.queryByRole("button", { name: "Edit" })).toBeNull();
    expect(screen.queryByRole("button", { name: "Correct it" })).toBeNull();
  });
});

describe("Requests settings", () => {
  it("saves the type's deadline, and adds a closed day to the calendar", async () => {
    const api = mockApi({
      [`PUT ${BASE}/settings`]: () => ({ body: SETTINGS }),
      [`${BASE}/settings`]: SETTINGS,
    });
    vi.stubGlobal("fetch", api);
    renderRoute(<RequestSettings me={ME} />, { path: "/requests/:companyId/settings",
                                               route: `/requests/${CO}/settings` });
    fireEvent.change(await screen.findByLabelText("Deadline, in business days"),
                     { target: { value: "3" } });
    fireEvent.click(screen.getByRole("button", { name: "Save Owner rate change" }));
    await waitFor(() => expect(api.calls.filter((c) => c.method === "PUT")[0]?.body)
      .toEqual({ type: "t1", deadline_days: 3, assignee: "u-matt" }));
    fireEvent.click(screen.getByRole("button", { name: "Add a closed day" }));
    fireEvent.change(screen.getByLabelText("Closed day 2"), { target: { value: "2028-01-03" } });
    fireEvent.change(screen.getByLabelText("Closed day 2: name"),
                     { target: { value: "New Year's Day (observed)" } });
    fireEvent.click(screen.getByRole("button", { name: "Save the calendar" }));
    await waitFor(() => expect(api.calls.filter((c) => c.method === "PUT")[1]?.body).toEqual({
      time_zone: "America/Denver", weekdays: [0, 1, 2, 3, 4],
      closed: [{ day: "2026-12-24", name: "Christmas Eve" },
               { day: "2028-01-03", name: "New Year's Day (observed)" }] }));
    expect(await screen.findByText("Saved.")).toBeInTheDocument();
  });
});

describe("People and permissions: Requests: manage", () => {
  it("shows the tick while Requests are on: fixed for the client owner, not the practice "
    + "owner's", async () => {
    vi.stubGlobal("fetch", mockApi({ [`/api/agreements/companies/${CO}/access`]: {
      company: { id: CO, name: "SkyRun Park City" },
      columns: { agreements: false, signed_pdfs: false, intake: false,
                 requests_manage: true },
      rows: [
        { user_id: "u-ff", name: "Bryan Example", role: "Practice owner",
          practice_owner: true, client_owner: false, requests_manage: null },
        { user_id: "u-fcc", name: "Michael Example", role: "Client owner",
          practice_owner: false, client_owner: true, requests_manage: true },
        { user_id: "u-ecc", name: "Jackie Doe", role: "Client team member",
          practice_owner: false, client_owner: false, requests_manage: false },
      ] } }));
    renderRoute(<PeoplePermissions me={ME} />, { path: "/p/:companyId", route: `/p/${CO}` });
    const jackie = await screen.findByLabelText("Jackie Doe: Requests: manage");
    expect(jackie).not.toBeChecked();
    expect(jackie).toBeEnabled();
    const michael = screen.getByLabelText("Michael Example: Requests: manage");
    expect(michael).toBeChecked();
    expect(michael).toBeDisabled();
    expect(screen.queryByLabelText("Bryan Example: Requests: manage")).toBeNull();
    expect(screen.getByText(/The Client owner always manages requests\./)).toBeInTheDocument();
    expect(screen.queryByText(/The practice owner always has/)).toBeNull();
  });
});

describe("the menu", () => {
  it("shows Requests only with has_requests, and never to an assistant", () => {
    const items = NAV.filter((n) => n.to === "/requests");
    const shown = (me: Me) => items.filter((n) => (!n.roles || (me.role
      && n.roles.includes(me.role))) && (!n.when || n.when(me)));
    for (const role of ["FF", "CF", "FCC", "ECC"] as const) {
      expect(shown({ role, has_requests: false } as Me)).toHaveLength(0);
      expect(shown({ role, has_requests: true } as Me)).toHaveLength(1);
    }
    expect(shown({ role: "VA", has_requests: true } as Me)).toHaveLength(0);
  });
});

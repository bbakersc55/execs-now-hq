import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ScorecardSetup } from "../components/ScorecardSetup";
import { ScorecardTile } from "../components/ScorecardTiles";
import { Board, EntryForm, Point, RequestsKpiList, SetupState, Tile } from "../lib/scorecard";
import { aCompany, aMe } from "../test/fixtures";
import { mockApi, renderRoute } from "../test/render";
import { Scorecard } from "./Scorecard";
import { ScorecardEntry } from "./ScorecardEntry";

// P18 Requests on the scorecard (docs/p18_requests.md, "Scorecard"): the
// counts beside the percent, "Nothing due", the list behind the number for
// who sees the requests, the entry form's line and the fixed fields.

const point = (start: string, label: string, value: number | null,
  over: Partial<Point> = {}): Point => ({
  period_start: start, label, value, target: 100, status: value === null ? null
    : value >= 100 ? "on_track" : value >= 90 ? "behind" : "off_track",
  missing: false, edited: false, reading: value === null ? null : `r-${start}`,
  entered_by: "", entered_at: "2027-02-03T17:00:00Z", source: "app", ...over,
});

const HISTORY = [
  point("2027-01-04", "Jan 4", 50, { counts: { n: 1, of: 2 } }),
  point("2027-01-11", "Jan 11", null, { nothing_due: true }),
  point("2027-01-18", "Jan 18", 100, { counts: { n: 1, of: 1 } }),
];

function onTime(over: Partial<Tile> = {}): Tile {
  return {
    id: "kon", name: "Owner rate requests confirmed on time", kind: "percent",
    direction: "higher", cadence: "weekly", rollup: "average", tile: "number_trend", unit: "",
    duration_unit: "", rating_scale: null, note: "Filled from Requests.", component: "",
    per_person: false, leaderboard: false, page: "p1", range_low: null, range_high: null,
    fixed_target: 100, band: 10, owner: "Matt Demirjian", owner_id: "u-matt", may_enter: false,
    computed: "", shape: "number_trend",
    feed: { kind: "app", text: "From Requests: Owner rate change, confirmed on time, kept "
      + "current as each request changes", error: "" },
    requests: { measure: "on_time", type: "t1", type_name: "Owner rate change", company: "c1",
      list: true, history: true, first: "2027-01-01", last: "2027-01-31" },
    summary: { value: 66.7, target: 100, status: "off_track", stale: false, missing: null,
      periods: 5, periods_in: 2, full_target: 100, days_left: 0, elapsed: 1,
      counts: { n: 2, of: 3 } },
    delta: null, spark: HISTORY, history: HISTORY, rows: [], total: true,
    ...over,
  };
}

const NOTHING_DUE = onTime({ id: "kon2", name: "Owner rate requests, this week",
  summary: { value: null, target: null, status: null, stale: false, missing: null,
    periods: 1, periods_in: 0, full_target: null, days_left: 4, elapsed: 0.4,
    counts: null, nothing_due: true } });

const BOARD: Board = {
  exists: true, company: { id: "c1", name: "SkyRun Park City" }, week_start: "monday",
  window: { key: "custom", label: "Jan 1, 2027 to Jan 31, 2027", first: "2027-01-01",
    last: "2027-01-31", text: "Jan 1, 2027 to Jan 31, 2027" },
  pages: [{ id: "p1", name: "Reservations", audience: "everyone" }],
  page: "p1", may_set_up: false, may_enter: false,
  counts: { in: 1, of: 1, on_track: 0, behind: 0, off_track: 1 },
  notices: [],
  kpis: [onTime(), NOTHING_DUE],
};

const LIST: RequestsKpiList = {
  measure: "on_time", n: 1, of: 2, time_zone: "America/Denver",
  counted: [
    { id: "q1", label: "R-1", homeowner: "Pat Owner", unit: "Silver Star 204",
      arrived_on: "2027-01-04", logged_at: "2027-01-04T17:00:00Z", logged_later: 0,
      due_on: "2027-01-06", confirmed_at: "2027-01-05T17:01:00Z", standing: "on time",
      assignee: "Matt Demirjian", corrected: false },
    { id: "q2", label: "R-2", homeowner: "Lee Owner", unit: "Deer Valley 12",
      arrived_on: "2027-01-01", logged_at: "2027-01-05T17:00:00Z", logged_later: 2,
      due_on: "2027-01-07", confirmed_at: "2027-01-12T17:01:00Z",
      standing: "3 business days late", assignee: "Matt Demirjian", corrected: true },
  ],
  left_out: [
    { id: "q3", label: "R-3", homeowner: "Sam Owner", unit: "Canyons 7",
      arrived_on: "2027-01-06", logged_at: "2027-01-06T17:00:00Z", logged_later: 0,
      due_on: "2027-01-08", confirmed_at: null, standing: "withdrawn",
      assignee: "Matt Demirjian", corrected: false, reason: "The owner sold the unit" },
  ],
};

describe("Requests on the scorecard (P18)", () => {
  beforeEach(() => vi.unstubAllGlobals());

  it("shows the percent with its counts, and Nothing due for a week with nothing decided",
    async () => {
      vi.stubGlobal("fetch", mockApi({ "GET /api/scorecard/": BOARD }));
      renderRoute(<Scorecard me={aMe({ role: "FCC", client_company: "c1" })} />);
      const tile = await screen.findByRole("region",
        { name: "Owner rate requests confirmed on time" });
      expect(within(tile).getByText("66.7%")).toBeInTheDocument();
      expect(within(tile).getByText("· 2 of 3")).toBeInTheDocument();
      expect(within(tile).getByText(/filled from Requests/)).toBeInTheDocument();
      const empty = screen.getByRole("region", { name: "Owner rate requests, this week" });
      expect(within(empty).getByText("Nothing due")).toBeInTheDocument();
      expect(within(empty).queryByText(/No reading/)).toBeNull();
      expect(screen.getByText(/1 of 1 readings in/)).toBeInTheDocument();
    });

  it("gives a week or window with nothing due no status, never No target", async () => {
    // The KPI keeps its target; nothing was decided, so there is no reading to judge.
    const user = userEvent.setup();
    vi.stubGlobal("fetch", mockApi({ "GET /api/scorecard/": { ...BOARD,
      kpis: BOARD.kpis.map((k) => ({ ...k, history_is_window: true })) } }));
    renderRoute(<Scorecard me={aMe({ role: "FCC", client_company: "c1" })} />);
    const empty = await screen.findByRole("region", { name: "Owner rate requests, this week" });
    expect(within(empty).getByText("Nothing due")).toBeInTheDocument();
    expect(within(empty).queryByText("No target")).toBeNull();
    const judged = screen.getByRole("region", { name: "Owner rate requests confirmed on time" });
    expect(within(judged).getByText("Off track")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "Grid" }));
    expect(screen.getByLabelText(
      "Owner rate requests, this week, Jan 1, 2027 to Jan 31, 2027: nothing due"))
      .toHaveClass("sc-cell-none");
  });

  it("says nothing due on a status strip's week with nothing decided", () => {
    renderRoute(<ScorecardTile t={onTime({ shape: "status", tile: "status" })} />);
    expect(screen.getByTitle("Jan 11: nothing due")).toHaveClass("sc-strip-none");
    expect(screen.getByTitle("Jan 4: Off track")).toHaveClass("sc-strip-off_track");
  });

  it("lists the requests behind the number on the back, with the ones left out", async () => {
    const user = userEvent.setup();
    const fetchMock = mockApi({ "GET /api/requests/kpis/kon/list": LIST });
    vi.stubGlobal("fetch", fetchMock);
    renderRoute(<ScorecardTile t={onTime()} manage={{ onEdit: () => {}, onArchive: () => {},
      onFeed: () => {}, onApp: () => {}, onRail: () => {} }} />);
    await user.click(screen.getByRole("button",
      { name: "Back of Owner rate requests confirmed on time" }));
    const list = await screen.findByRole("region",
      { name: "The requests behind Owner rate requests confirmed on time" });
    expect(fetchMock.calls.map((c) => c.url)).toContain(
      "/api/requests/kpis/kon/list?first=2027-01-01&last=2027-01-31");
    expect(within(list).getByText("1 of 2 confirmed on time")).toBeInTheDocument();
    expect(within(list).getByRole("link", { name: "R-1" })).toHaveAttribute("href",
      "/requests/c1/r/q1");
    expect(within(list).getByText("3 business days late")).toBeInTheDocument();
    expect(within(list).getByText("Logged 2 business days after it arrived")).toBeInTheDocument();
    expect(within(list).getByText("corrected", { exact: false })).toBeInTheDocument();
    expect(within(list).getByText("Left out")).toBeInTheDocument();
    expect(within(list).getByText(/The owner sold the unit/)).toBeInTheDocument();
    // The week with nothing decided says so; Requests fill it, so no other feed is offered.
    expect(screen.getAllByText("Nothing due").length).toBeGreaterThan(0);
    expect(screen.getByText(/1 of 2/, { selector: "span" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /Feed from a sheet|Read from this app/ }))
      .toBeNull();
    expect(screen.queryByRole("group", { name: /Connect anything/ })).toBeNull();
    expect(screen.getByText(/Latest worked out from Requests/)).toBeInTheDocument();
  });

  it("gives someone who doesn't see the requests the number and counts, never the list",
    async () => {
      const user = userEvent.setup();
      const fetchMock = mockApi({});
      vi.stubGlobal("fetch", fetchMock);
      const t = onTime({ requests: { ...onTime().requests!, list: false, history: false } });
      renderRoute(<ScorecardTile t={t} />);
      expect(screen.getByText("· 2 of 3")).toBeInTheDocument();
      await user.click(screen.getByRole("button",
        { name: "Back of Owner rate requests confirmed on time" }));
      expect(screen.queryByRole("region", { name: /The requests behind/ })).toBeNull();
      expect(screen.queryByRole("button", { name: /History of/ })).toBeNull();
      expect(fetchMock.calls.filter((c) => c.url.startsWith("/api/requests/"))).toEqual([]);
    });
});

const FORM: EntryForm = {
  period: { day: "2027-01-18", week_start: "monday", label: "the week of January 18 to 24, 2027",
    closes: "2027-01-24", open: false },
  choices: [{ day: "2027-01-18", label: "the week of January 18 to 24, 2027" }],
  kpis: [
    { ...onTime({ id: "k-hand", name: "Owner calls returned", kind: "count", may_enter: true,
      requests: null, feed: null }),
    page_name: "Reservations", period_start: "2027-01-18",
    period_label: "the week of January 18 to 24, 2027", target: 20,
    fields: [{ membership: null, name: "", you: false, value: null, reading: null,
      edited: false, last: 18 }] },
  ],
  filled: [{ id: "kon", name: "Owner rate requests confirmed on time", page_name: "Reservations",
    kind: "percent", period_label: "the week of January 18 to 24, 2027", value: 100,
    counts: { n: 1, of: 1 }, text: "Filled from Requests" },
  { id: "kpd", name: "Owner rate requests past due", page_name: "Reservations", kind: "count",
    period_label: "the week of January 18 to 24, 2027", value: 0, counts: null,
    text: "Filled from Requests" }],
  progress: [],
  notices: [],
};

describe("the entry form and the KPI form (P18)", () => {
  beforeEach(() => vi.unstubAllGlobals());

  it("says the Requests KPIs are filled from Requests, with no field to type in", async () => {
    vi.stubGlobal("fetch", mockApi({ "GET /api/scorecard/entry/": FORM }));
    renderRoute(<ScorecardEntry me={aMe({ role: "ECC", client_company: "c1" })} />);
    const filled = await screen.findByRole("region", { name: "Filled from Requests" });
    expect(within(filled).getByText("Owner rate requests confirmed on time")).toBeInTheDocument();
    expect(within(filled).getAllByText("Filled from Requests: nobody types a reading for it"))
      .toHaveLength(2);
    expect(within(filled).getByText("The week of January 18 to 24, 2027: 100% · 1 of 1"))
      .toBeInTheDocument();
    expect(within(filled).queryByRole("textbox")).toBeNull();
    expect(screen.getByLabelText(/Owner calls returned/)).toBeInTheDocument();
  });

  it("keeps what Requests decide, marked Set by Requests, and offers no other source",
    async () => {
      const user = userEvent.setup();
      const kpi = { ...onTime(), position: 1, archived: false, audience: "page",
        audience_team: null, person_total: "sum" as const, target_value: 100,
        behind_band_pct: 10, reading_owner: "u-matt", strategy_component: "",
        month_targets: {}, people: [], formula: "" as const, source_a: null, source_b: null };
      const setup: SetupState = {
        company: { id: "c1", name: "SkyRun Park City" }, exists: true, week_start: "monday",
        pages: [{ id: "p1", name: "Reservations", audience: "everyone", team: null,
          archived: false, position: 1 }],
        kpis: [kpi],
        teams: [{ id: "t1", name: "Everyone", is_default: true }],
        owners: [{ id: "u-matt", name: "Matt Demirjian", side: "client" }],
        people: [], starters: [],
      };
      const fetchMock = mockApi({
        "PATCH /api/scorecard/kpis/kon/": () => ({ status: 200, body: kpi }),
        "GET /api/scorecard/setup/": setup,
      });
      vi.stubGlobal("fetch", fetchMock);
      renderRoute(<ScorecardSetup me={aMe({ role: "FF" })}
        company={aCompany({ id: "c1", is_client_company: true })} />);
      await user.click(await screen.findByRole("button",
        { name: "Edit Owner rate requests confirmed on time" }));
      for (const label of [/^Kind · Set by Requests/, /^Direction · Set by Requests/,
        /^Entered · Set by Requests/, /^Over a window · Set by Requests/]) {
        expect(screen.getByLabelText(label)).toBeDisabled();
      }
      expect(screen.getByLabelText(/^Helper: not shown as a tile/)).toBeDisabled();
      expect(screen.getByLabelText(/^Computed: worked out/)).toBeDisabled();
      expect(screen.getByLabelText(/^Per person: one reading per person/)).toBeDisabled();
      expect(screen.queryByLabelText("The number comes from")).toBeNull();
      expect(screen.getByLabelText("Name")).toBeEnabled();
      await user.clear(screen.getByLabelText("Target"));
      await user.type(screen.getByLabelText("Target"), "95");
      await user.click(screen.getByRole("button", { name: "Save" }));
      await waitFor(() => {
        const body = fetchMock.calls.find((c) => c.method === "PATCH")?.body as
          Record<string, unknown>;
        expect(body.target_value).toBe("95");
        expect(body.kind).toBe("percent");
      });
    });
});

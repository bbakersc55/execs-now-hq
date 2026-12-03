/** A request's page and Requests → Settings (docs/p18_requests.md, "Screens").
 *  Where Bryan's rule stops someone, the page says why instead of hiding the
 *  control silently. */
import { useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";

import { PageHead } from "../components/shell";
import { Banner, Card, Pill } from "../components/ui";
import type { Me } from "../lib/api";
import {
  ARRIVED_BY, cap, dayLabel, localInput, loggedLater, requests, timeLabel, type Correctable,
  type HistoryEvent, type RequestPage, type Settings,
} from "../lib/requests";

/** A confirmation's or withdrawal's value is its own time, already shown
 *  above the entry. */
const ITS_OWN_TIME = new Set(["confirmed", "withdrawn"]);

/** A history value as the page says it: times and days in the company's time
 *  zone, as everywhere else on the page. */
function shown(h: HistoryEvent, value: string, timeZone: string): string {
  if (h.shape === "time") return timeLabel(value, timeZone);
  if (h.shape === "day") return dayLabel(value);
  if (h.shape === "days") return `${value} business day${value === "1" ? "" : "s"}`;
  return value;
}

const CORRECT_LABEL: Record<Correctable, string> = {
  arrived_on: "The day it arrived", deadline_days: "The deadline",
  step_at: "When it was implemented or declined", confirmed_at: "When it was confirmed",
};

export function RequestDetail({ me: _me }: { me: Me }) {
  const { companyId = "", requestId = "" } = useParams();
  const qc = useQueryClient();
  const key = ["request", requestId];
  const { data, error } = useQuery({ queryKey: key, queryFn: () => requests.get(requestId) });
  const [problem, setProblem] = useState("");
  if (error) return <div className="page"><Banner kind="warn">This page isn't here.</Banner>
    </div>;
  if (!data) return <div className="page"><p className="muted">Loading…</p></div>;
  const run = async (action: Parameters<typeof requests.act>[1], body: unknown = {}) => {
    setProblem("");
    try {
      const next = await requests.act(requestId, action, body);
      qc.setQueryData(key, next);
      return true;
    } catch (e) {
      setProblem((e as Error).message);
      return false;
    }
  };
  const tz = data.time_zone;
  return (
    <>
      <PageHead title={`${data.label} · ${data.values.homeowner ?? ""}`}
        sub={`${data.type.name} · ${data.company.name}`}
        crumbs={[{ to: `/requests/${companyId}`, label: "Requests" }]} />
      {problem && <Banner kind="warn">{problem}</Banner>}
      {data.withdrawn_at && (
        <Banner kind="warn">Withdrawn {timeLabel(data.withdrawn_at, tz)} by {data.withdrawn_by}:
          {" "}{data.withdrawn_reason}</Banner>
      )}
      {data.followed_by.length > 0 && (
        <Banner kind="info">The owner came back: {data.followed_by.map((r, i) => (
          <span key={r.id}>{i > 0 && ", "}<Link to={`/requests/${companyId}/r/${r.id}`}>
            {r.label}</Link></span>))}</Banner>
      )}
      <div className="grid-2">
        <Card title="The request">
          <dl className="facts">
            {data.type.fields.map((f) => (
              <div key={f.key}><dt>{f.label}</dt><dd>{data.values[f.key] || "—"}</dd></div>
            ))}
            <div><dt>How it arrived</dt><dd>{data.arrived_by_label}</dd></div>
            <div><dt>{data.type.words_label}</dt><dd className="pre-wrap">{data.words}</dd></div>
            {data.follows && <div><dt>Follows</dt><dd>
              <Link to={`/requests/${companyId}/r/${data.follows.id}`}>{data.follows.label}</Link>
            </dd></div>}
          </dl>
          {data.corrected && <p><Pill kind="muted">Corrected</Pill> <a href="#history">See its
            history</a></p>}
        </Card>
        <Card title="The clock">
          <dl className="facts">
            <div><dt>Arrived</dt><dd>{dayLabel(data.arrived_on)}
              {data.logged_later > 0 && <><br /><span className="small warn-text">
                {loggedLater(data.logged_later)}</span></>}</dd></div>
            <div><dt>Logged</dt><dd>{timeLabel(data.logged_at, tz)} by {data.logged_by}</dd></div>
            <div><dt>Due</dt><dd>By the end of {dayLabel(data.due_on)}
              {" "}({data.deadline_days} business {data.deadline_days === 1 ? "day" : "days"})
              <br /><span data-testid="standing"
                className={data.past_due ? "warn-text" : "muted"}>{cap(data.standing)}</span>
            </dd></div>
            <div><dt>Assignee</dt><dd>{data.assignee?.name ?? "Nobody"}</dd></div>
          </dl>
        </Card>
      </div>
      <Card title="Steps">
        <StepOne data={data} onRecord={(step, line) => run("step", { step, line })} />
        <div className="step-row">
          <strong>Confirmed to owner</strong>{" "}
          {data.confirmed_at
            ? <span>{timeLabel(data.confirmed_at, tz)} by {data.confirmed_by}</span>
            : data.may.confirm
              ? <button type="button" className="primary"
                  onClick={() => run("confirm")}>Confirmed to owner</button>
              : <span className="muted">Not yet</span>}
        </div>
      </Card>
      <Managers data={data} run={run} />
      <Card title="History">
        <ol id="history" className="history" data-testid="history">
          {data.history.map((h, i) => (
            <li key={i}><span className="small muted">{timeLabel(h.at, tz)} · {h.actor}</span>
              <br /><strong>{h.kind_label}</strong>
              {(h.old || h.new) && !ITS_OWN_TIME.has(h.kind) && <>
                : {h.field_label && <>{h.field_label} </>}
                {h.old && <>{shown(h, h.old, tz)} → </>}{h.new ? shown(h, h.new, tz) : "cleared"}
              </>}
              {h.reason && <span className="muted"> ({h.reason})</span>}</li>
          ))}
        </ol>
      </Card>
    </>
  );
}

function StepOne({ data, onRecord }: {
  data: RequestPage; onRecord: (step: string, line: string) => Promise<boolean>;
}) {
  const [step, setStep] = useState("implemented");
  const [line, setLine] = useState("");
  if (data.step) {
    return (
      <div className="step-row"><strong>{data.step_label}</strong>{" "}
        <span>{timeLabel(data.step_at, data.time_zone)} by {data.step_by}</span>
        <br /><span className="pre-wrap">{data.step_line}</span></div>
    );
  }
  if (!data.may.step) {
    return <div className="step-row"><strong>Implemented or declined</strong>{" "}
      <span className="muted">Not yet</span></div>;
  }
  return (
    <form className="step-row stack" onSubmit={async (e) => {
      e.preventDefault();
      if (await onRecord(step, line)) setLine("");
    }}>
      <fieldset><legend>Implemented or declined</legend>
        {[["implemented", "Implemented"], ["declined", "Declined"]].map(([v, label]) => (
          <label key={v} className="inline"><input type="radio" name="step" value={v}
            checked={step === v} onChange={() => setStep(v)} /> {label}</label>
        ))}
      </fieldset>
      <label>{step === "implemented" ? "What was set" : "Why it wasn't"}
        <input value={line} required maxLength={300} onChange={(e) => setLine(e.target.value)}
          placeholder={step === "implemented" ? "$289 a night Jul 1–7, net to owner" : ""} />
      </label>
      <div><button type="submit" className="primary">Record it</button></div>
    </form>
  );
}

function Managers({ data, run }: {
  data: RequestPage;
  run: (action: Parameters<typeof requests.act>[1], body?: unknown) => Promise<boolean>;
}) {
  const fields = Object.keys(data.may.correct) as Correctable[];
  const stopped = data.why.edit || data.why.withdraw
    || Object.values(data.why.correct).find(Boolean) || "";
  if (!data.may.reassign && !data.may.edit && !data.may.withdraw && fields.length === 0
      && !stopped) {
    return null;
  }
  return (
    <Card title="Manage">
      {stopped && <Banner kind="info">{stopped}</Banner>}
      {data.may.reassign && <Reassign data={data} run={run} />}
      {fields.some((f) => data.may.correct[f]) && <Correct data={data} run={run} />}
      {data.may.edit && <Edit data={data} run={run} />}
      {data.may.withdraw && <Withdraw run={run} />}
    </Card>
  );
}

function Reassign({ data, run }: { data: RequestPage;
  run: (action: "reassign", body: unknown) => Promise<boolean> }) {
  const [to, setTo] = useState("");
  return (
    <form className="inline-form" onSubmit={async (e) => {
      e.preventDefault();
      if (to && await run("reassign", { assignee: to })) setTo("");
    }}>
      <label>Reassign to{" "}
        <select aria-label="Reassign to" value={to} onChange={(e) => setTo(e.target.value)}
          required>
          <option value="">Choose…</option>
          {data.assignees.filter((a) => a.id !== data.assignee?.id).map((a) => (
            <option key={a.id} value={a.id}>{a.name}</option>
          ))}
        </select></label>{" "}
      <button type="submit">Reassign</button>
    </form>
  );
}

function Correct({ data, run }: { data: RequestPage;
  run: (action: "correct", body: unknown) => Promise<boolean> }) {
  const open = (Object.keys(data.may.correct) as Correctable[]).filter((f) => data.may.correct[f]);
  const [field, setField] = useState<Correctable>(open[0]);
  const [value, setValue] = useState("");
  const [clear, setClear] = useState(false);
  const [reason, setReason] = useState("");
  const tz = data.time_zone;
  useEffect(() => {
    setClear(false);
    setValue(field === "arrived_on" ? data.arrived_on
      : field === "deadline_days" ? String(data.deadline_days)
        : localInput(field === "step_at" ? data.step_at : data.confirmed_at, tz));
  }, [field, data, tz]);
  const isTime = field === "step_at" || field === "confirmed_at";
  return (
    <form className="stack" onSubmit={async (e) => {
      e.preventDefault();
      const sent = clear ? null : field === "deadline_days" ? Number(value) : value;
      if (await run("correct", { field, value: sent, reason })) setReason("");
    }}>
      <h3 className="h4">Correct a time</h3>
      <label>What{" "}
        <select aria-label="What to correct" value={field}
          onChange={(e) => setField(e.target.value as Correctable)}>
          {open.map((f) => <option key={f} value={f}>{CORRECT_LABEL[f]}</option>)}
        </select></label>
      {field === "arrived_on" && <input type="date" aria-label="The corrected day"
        value={value} onChange={(e) => setValue(e.target.value)} required />}
      {field === "deadline_days" && <input type="number" min={0} max={30}
        aria-label="Business days" value={value} onChange={(e) => setValue(e.target.value)}
        required />}
      {isTime && <>
        <input type="datetime-local" aria-label={`The corrected time (${tz})`} value={value}
          disabled={clear} onChange={(e) => setValue(e.target.value)} required={!clear} />
        <label className="inline"><input type="checkbox" checked={clear}
          onChange={(e) => setClear(e.target.checked)} /> It was recorded by mistake: clear
          it</label>
      </>}
      <label>Why<input value={reason} required maxLength={300}
        onChange={(e) => setReason(e.target.value)} /></label>
      <div><button type="submit">Correct it</button></div>
    </form>
  );
}

function Edit({ data, run }: { data: RequestPage;
  run: (action: "edit", body: unknown) => Promise<boolean> }) {
  const [open, setOpen] = useState(false);
  const [values, setValues] = useState<Record<string, string>>(data.values);
  const [words, setWords] = useState(data.words);
  const [arrivedBy, setArrivedBy] = useState(data.arrived_by);
  const [reason, setReason] = useState("");
  if (!open) return <p><button type="button" onClick={() => setOpen(true)}>Edit</button></p>;
  return (
    <form className="stack" onSubmit={async (e) => {
      e.preventDefault();
      const changes: Record<string, unknown> = {};
      for (const f of data.type.fields) {
        if ((values[f.key] ?? "") !== (data.values[f.key] ?? "")) changes[f.key] = values[f.key];
      }
      if (words !== data.words) changes.words = words;
      if (arrivedBy !== data.arrived_by) changes.arrived_by = arrivedBy;
      if (await run("edit", { changes, reason })) { setOpen(false); setReason(""); }
    }}>
      <h3 className="h4">Edit</h3>
      {data.type.fields.map((f) => f.kind === "choice" ? (
        <label key={f.key}>{f.label}
          <select aria-label={f.label} value={values[f.key] ?? ""}
            onChange={(e) => setValues({ ...values, [f.key]: e.target.value })}>
            {(f.choices ?? []).map((c) => <option key={c} value={c}>{c}</option>)}
          </select></label>
      ) : (
        <label key={f.key}>{f.label}<input value={values[f.key] ?? ""} maxLength={200}
          onChange={(e) => setValues({ ...values, [f.key]: e.target.value })} /></label>
      ))}
      <label>How it arrived
        <select aria-label="How it arrived" value={arrivedBy}
          onChange={(e) => setArrivedBy(e.target.value)}>
          {ARRIVED_BY.map((a) => <option key={a.value} value={a.value}>{a.label}</option>)}
        </select></label>
      <label>{data.type.words_label}<textarea rows={3} value={words} maxLength={5000}
        onChange={(e) => setWords(e.target.value)} /></label>
      <label>Why<input value={reason} required maxLength={300}
        onChange={(e) => setReason(e.target.value)} /></label>
      <div><button type="submit">Save the edit</button>{" "}
        <button type="button" onClick={() => setOpen(false)}>Cancel</button></div>
    </form>
  );
}

function Withdraw({ run }: { run: (action: "withdraw", body: unknown) => Promise<boolean> }) {
  const [reason, setReason] = useState("");
  return (
    <form className="inline-form" onSubmit={async (e) => {
      e.preventDefault();
      await run("withdraw", { reason });
    }}>
      <label>Withdraw it, because{" "}<input value={reason} required maxLength={300}
        placeholder="A duplicate, the owner changed their mind…"
        onChange={(e) => setReason(e.target.value)} /></label>{" "}
      <button type="submit" className="danger">Withdraw</button>
      <span className="small muted"> A withdrawal can't be undone.</span>
    </form>
  );
}

// ------------------------------------------------------------ settings

export function RequestSettings({ me: _me }: { me: Me }) {
  const { companyId = "" } = useParams();
  const qc = useQueryClient();
  const key = ["request-settings", companyId];
  const { data, error } = useQuery({ queryKey: key,
                                     queryFn: () => requests.settings(companyId) });
  const [said, setSaid] = useState("");
  const [problem, setProblem] = useState("");
  if (error) return <div className="page"><Banner kind="warn">This page isn't here.</Banner>
    </div>;
  if (!data) return <div className="page"><p className="muted">Loading…</p></div>;
  const save = async (body: unknown) => {
    setProblem(""); setSaid("");
    try {
      qc.setQueryData(key, await requests.saveSettings(companyId, body));
      setSaid("Saved.");
    } catch (e) {
      setProblem((e as Error).message);
    }
  };
  return (
    <>
      <PageHead title="Requests settings" sub={data.company.name}
        crumbs={[{ to: `/requests/${companyId}`, label: "Requests" }]} />
      <p className="small" aria-live="polite">{said}</p>
      {problem && <Banner kind="warn">{problem}</Banner>}
      {data.types.map((t) => <TypeSettings key={t.id} t={t} data={data} save={save} />)}
      <CalendarSettings data={data} save={save} />
    </>
  );
}

function TypeSettings({ t, data, save }: { t: Settings["types"][number]; data: Settings;
  save: (body: unknown) => Promise<void> }) {
  const [days, setDays] = useState(String(t.deadline_days));
  const [assignee, setAssignee] = useState(t.assignee ?? "");
  return (
    <Card title={t.name}>
      <form className="stack" onSubmit={(e) => {
        e.preventDefault();
        void save({ type: t.id, deadline_days: Number(days),
                    ...(assignee ? { assignee } : {}) });
      }}>
        <label>Deadline, in business days
          <input type="number" min={0} max={data.most_deadline_days} value={days} required
            onChange={(e) => setDays(e.target.value)} /></label>
        <label>Assignee
          <select aria-label="Assignee" value={assignee}
            onChange={(e) => setAssignee(e.target.value)} required>
            <option value="">Choose…</option>
            {data.assignees.map((a) => <option key={a.id} value={a.id}>{a.name}</option>)}
          </select></label>
        <p className="small muted">A change applies to requests logged from now on.</p>
        <div><button type="submit" className="primary">Save {t.name}</button></div>
      </form>
    </Card>
  );
}

function CalendarSettings({ data, save }: { data: Settings;
  save: (body: unknown) => Promise<void> }) {
  const [zone, setZone] = useState(data.calendar.time_zone);
  const [weekdays, setWeekdays] = useState<number[]>(data.calendar.weekdays);
  const [closed, setClosed] = useState(data.calendar.closed);
  return (
    <Card title="The calendar">
      <form className="stack" onSubmit={(e) => {
        e.preventDefault();
        void save({ time_zone: zone, weekdays, closed });
      }}>
        <label>Time zone
          <select aria-label="Time zone" value={zone} onChange={(e) => setZone(e.target.value)}>
            {data.time_zones.map((z) => <option key={z} value={z}>{z}</option>)}
          </select></label>
        <fieldset><legend>Working weekdays</legend>
          {data.weekday_names.map((name, i) => (
            <label key={name} className="inline"><input type="checkbox"
              checked={weekdays.includes(i)}
              onChange={(e) => setWeekdays(e.target.checked
                ? [...weekdays, i].sort() : weekdays.filter((d) => d !== i))} /> {name}</label>
          ))}
        </fieldset>
        <fieldset><legend>Closed days</legend>
          <table className="table"><tbody>
            {closed.map((c, i) => (
              <tr key={i}>
                <td><input type="date" aria-label={`Closed day ${i + 1}`} value={c.day} required
                  onChange={(e) => setClosed(closed.map((x, j) => j === i
                    ? { ...x, day: e.target.value } : x))} /></td>
                <td><input aria-label={`Closed day ${i + 1}: name`} value={c.name} required
                  maxLength={80} onChange={(e) => setClosed(closed.map((x, j) => j === i
                    ? { ...x, name: e.target.value } : x))} /></td>
                <td><button type="button" aria-label={`Remove ${c.name || "this day"}`}
                  onClick={() => setClosed(closed.filter((_, j) => j !== i))}>Remove</button>
                </td>
              </tr>
            ))}
          </tbody></table>
          <button type="button" onClick={() => setClosed([...closed, { day: "", name: "" }])}>
            Add a closed day</button>
        </fieldset>
        <p className="small muted">Requests already logged keep the due day they were given.</p>
        <div><button type="submit" className="primary">Save the calendar</button></div>
      </form>
    </Card>
  );
}

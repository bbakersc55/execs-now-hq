/** Requests (docs/p18_requests.md, "Screens"): the queue, and the form that
 *  logs a request. SkyRun Park City's alone; everywhere else the routes
 *  aren't there and the server answers 404. */
import { useQuery } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { Link, Navigate, useNavigate, useParams } from "react-router-dom";
import { Search } from "lucide-react";

import { FilterBar, PageHead } from "../components/shell";
import { Banner, Card, Empty, Pill } from "../components/ui";
import type { Me } from "../lib/api";
import {
  VIEWS, cap, dayLabel, loggedLater, requests, type LogForm, type Preview, type View,
} from "../lib/requests";

export function RequestsHome({ me: _me }: { me: Me }) {
  const { data, error } = useQuery({ queryKey: ["request-companies"],
                                     queryFn: requests.companies });
  if (error) return <div className="page"><Banner kind="warn">This page isn't here.</Banner>
    </div>;
  if (!data) return <div className="page"><p className="muted">Loading…</p></div>;
  if (data.companies.length === 1) {
    return <Navigate to={`/requests/${data.companies[0].id}`} replace />;
  }
  return (
    <>
      <PageHead title="Requests" />
      <Card>
        {data.companies.length === 0 ? <Empty>No company has Requests.</Empty> : (
          <ul className="plain-list">
            {data.companies.map((c) => (
              <li key={c.id}><Link to={`/requests/${c.id}`}>{c.name}</Link></li>
            ))}
          </ul>
        )}
      </Card>
    </>
  );
}

export function RequestQueue({ me: _me }: { me: Me }) {
  const { companyId = "" } = useParams();
  const [view, setView] = useState<View>("open");
  const [q, setQ] = useState("");
  const { data, error } = useQuery({
    queryKey: ["request-queue", companyId, view, q.trim()],
    queryFn: () => requests.queue(companyId, view, q.trim()),
  });
  if (error) return <div className="page"><Banner kind="warn">This page isn't here.</Banner>
    </div>;
  if (!data) return <div className="page"><p className="muted">Loading…</p></div>;
  const count = (v: View) => (v === "open" || v === "due_today" || v === "past_due")
    ? ` (${data.counts[v]})` : "";
  return (
    <>
      <PageHead title="Requests" sub={data.company.name}
        action={data.may.log
          ? <Link className="button primary" to={`/requests/${companyId}/new`}>Log a request</Link>
          : undefined} />
      <FilterBar onClearAll={q || view !== "open" ? () => { setQ(""); setView("open"); }
                                                  : undefined}>
        <div className="segmented" role="group" aria-label="Which requests">
          {VIEWS.map((v) => (
            <button key={v.key} type="button" aria-pressed={view === v.key}
              className={view === v.key ? "active" : ""}
              onClick={() => setView(v.key)}>{v.label}{count(v.key)}</button>
          ))}
        </div>
        <span className="search">
          <Search size={16} strokeWidth={1.75} />
          <input aria-label="Search by homeowner or unit" placeholder="Homeowner or unit"
            value={q} onChange={(e) => setQ(e.target.value)} />
        </span>
      </FilterBar>
      <Card>
        {data.rows.length === 0 ? <Empty>No requests here.</Empty> : (
          <div className="table-scroll">
            <table className="table requests-table">
              <thead><tr>
                <th>Request</th><th>Arrived</th><th>Due</th><th>Assignee</th><th>Step</th>
              </tr></thead>
              <tbody>
                {data.rows.map((r) => (
                  <tr key={r.id} className={r.past_due ? "past-due" : ""}
                    data-testid={`request-${r.label}`}>
                    <td><Link to={`/requests/${companyId}/r/${r.id}`}>{r.label}</Link>
                      {" "}{r.homeowner}<br /><span className="small muted">{r.unit}</span>
                      {r.corrected && <> <Pill kind="muted">Corrected</Pill></>}
                      {r.came_back && <> <Pill kind="warn">The owner came back</Pill></>}
                      {r.follows && <><br /><span className="small muted">Follows {r.follows}
                      </span></>}</td>
                    <td>{dayLabel(r.arrived_on)}
                      {r.logged_later > 0 && <><br /><span className="small warn-text">
                        {loggedLater(r.logged_later)}</span></>}</td>
                    <td>{dayLabel(r.due_on)}<br />
                      <span className={`small ${r.past_due ? "warn-text" : "muted"}`}>
                        {cap(r.standing)}</span></td>
                    <td>{r.assignee || <span className="muted">Nobody</span>}</td>
                    <td>{r.step}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
        {data.more && <p className="small muted">Showing the first 500. Search to find the
          rest.</p>}
      </Card>
      {data.may.settings && (
        <p className="small"><Link to={`/requests/${companyId}/settings`}>Settings</Link>
          {" · "}<Link to={`/permissions/${companyId}`}>People and permissions</Link></p>
      )}
    </>
  );
}

export function RequestLog({ me: _me }: { me: Me }) {
  const { companyId = "" } = useParams();
  const navigate = useNavigate();
  const { data, error } = useQuery({ queryKey: ["request-form", companyId],
                                     queryFn: () => requests.form(companyId) });
  if (error) return <div className="page"><Banner kind="warn">This page isn't here.</Banner>
    </div>;
  if (!data) return <div className="page"><p className="muted">Loading…</p></div>;
  return <LogFormBody form={data} companyId={companyId}
    onLogged={(id) => navigate(`/requests/${companyId}/r/${id}`)} />;
}

function LogFormBody({ form, companyId, onLogged }: {
  form: LogForm; companyId: string; onLogged: (id: string) => void;
}) {
  const type = form.types[0];
  const [arrived, setArrived] = useState(form.today);
  const [arrivedBy, setArrivedBy] = useState("email");
  const [words, setWords] = useState("");
  const [values, setValues] = useState<Record<string, string>>({});
  const [follows, setFollows] = useState("");
  const [preview, setPreview] = useState<Preview | null>(null);
  const [problem, setProblem] = useState("");
  const [saving, setSaving] = useState(false);
  useEffect(() => {
    if (!type || !arrived) return;
    let live = true;
    requests.preview(companyId, type.id, arrived)
      .then((p) => { if (live) setPreview(p); })
      .catch(() => { if (live) setPreview(null); });
    return () => { live = false; };
  }, [companyId, type, arrived]);
  if (!type) return <div className="page"><Banner kind="warn">No request type is set up.
    </Banner></div>;
  const future = arrived > form.today;
  return (
    <>
      <PageHead title="Log a request" sub={`${form.company.name} · ${type.name}`}
        crumbs={[{ to: `/requests/${companyId}`, label: "Requests" }]} />
      <Card>
        <form className="stack" onSubmit={async (e) => {
          e.preventDefault();
          setProblem("");
          setSaving(true);
          try {
            const made = await requests.log(companyId, {
              type: type.id, arrived_on: arrived, arrived_by: arrivedBy, words, values,
              ...(follows ? { follows } : {}) });
            onLogged(made.id);
          } catch (err) {
            setProblem((err as Error).message);
          } finally {
            setSaving(false);
          }
        }}>
          <label>The day it arrived
            <input type="date" value={arrived} max={form.today} required
              onChange={(e) => setArrived(e.target.value)} /></label>
          {future && <Banner kind="warn">The day it arrived can't be in the future.</Banner>}
          {!future && preview && (
            <p data-testid="due-preview" className={preview.late ? "warn-text" : "muted"}>
              Due by the end of {dayLabel(preview.due_on)}
              {preview.late ? ": it is already past its deadline." : ` (${preview.words}).`}
            </p>
          )}
          <fieldset><legend>How it arrived</legend>
            {form.arrived_by.map((a) => (
              <label key={a.value} className="inline">
                <input type="radio" name="arrived_by" value={a.value}
                  checked={arrivedBy === a.value} onChange={() => setArrivedBy(a.value)} />
                {" "}{a.label}</label>
            ))}
          </fieldset>
          {type.fields.map((f) => f.kind === "choice" ? (
            <fieldset key={f.key}><legend>{f.label}</legend>
              {(f.choices ?? []).map((c) => (
                <label key={c} className="inline">
                  <input type="radio" name={f.key} value={c} required={f.required}
                    checked={values[f.key] === c}
                    onChange={() => setValues({ ...values, [f.key]: c })} />{" "}{c}</label>
              ))}
            </fieldset>
          ) : (
            <label key={f.key}>{f.label}
              <input value={values[f.key] ?? ""} required={f.required} maxLength={200}
                onChange={(e) => setValues({ ...values, [f.key]: e.target.value })} /></label>
          ))}
          <label>{type.words_label}
            <textarea rows={4} value={words} required maxLength={5000}
              onChange={(e) => setWords(e.target.value)} /></label>
          <label>This follows an earlier request (optional)
            <select aria-label="This follows an earlier request" value={follows}
              onChange={(e) => setFollows(e.target.value)}>
              <option value="">No</option>
              {form.earlier.map((r) => (
                <option key={r.id} value={r.id}>{r.label}: {r.homeowner}, {r.unit}</option>
              ))}
            </select></label>
          {problem && <Banner kind="warn">{problem}</Banner>}
          <div><button type="submit" className="primary" disabled={saving || future}>
            Log the request</button></div>
        </form>
      </Card>
    </>
  );
}

/** Requests (docs/p18_requests.md; apps/request_queue/views.py). Times come as
 *  ISO instants; the screens show them in the company's own time zone, which
 *  each payload names. */
import { api } from "./api";

export type View = "open" | "due_today" | "past_due" | "confirmed" | "withdrawn" | "all";
export const VIEWS: { key: View; label: string }[] = [
  { key: "open", label: "Open" }, { key: "due_today", label: "Due today" },
  { key: "past_due", label: "Past due" }, { key: "confirmed", label: "Confirmed" },
  { key: "withdrawn", label: "Withdrawn" }, { key: "all", label: "All" },
];

export interface CompanyRef { id: string; name: string }

/** How a request arrived (apps/request_queue/models.py, ArrivedBy). */
export const ARRIVED_BY: { value: string; label: string }[] = [
  { value: "email", label: "Email" }, { value: "call", label: "Call" },
  { value: "text", label: "Text" }, { value: "other", label: "Other" },
];

export interface QueueRow {
  id: string; label: string; number: number; homeowner: string; unit: string;
  arrived_on: string; logged_later: number; due_on: string; state: string; standing: string;
  past_due: boolean; assignee: string; step: string; corrected: boolean; came_back: boolean;
  follows: string | null;
}

export interface Queue {
  company: CompanyRef; time_zone: string; today: string; view: View; q: string;
  counts: { open: number; due_today: number; past_due: number };
  rows: QueueRow[]; more: boolean; may: { log: boolean; settings: boolean };
}

export interface Field {
  key: string; label: string; kind: "text" | "choice"; required?: boolean; choices?: string[];
}
export interface TypeRef {
  id: string; name: string; deadline_days: number; words_label: string; fields: Field[];
}

export interface LogForm {
  company: CompanyRef; today: string; types: TypeRef[];
  arrived_by: { value: string; label: string }[];
  earlier: { id: string; label: string; homeowner: string; unit: string }[];
}

export interface Preview { due_on: string; late: boolean; words: string; future: boolean }

export interface HistoryEvent {
  kind: string; kind_label: string; actor: string; at: string; field: string;
  field_label: string; old: string; new: string; reason: string;
  /** How its values are said: a time or a day in the company's time zone,
   *  a number of business days, or words as they are. */
  shape: "time" | "day" | "days" | "text";
}

export type Correctable = "arrived_on" | "deadline_days" | "step_at" | "confirmed_at";

export interface RequestPage {
  id: string; label: string; number: number; company: CompanyRef; time_zone: string;
  type: { id: string; name: string; words_label: string; fields: Field[] };
  values: Record<string, string>; words: string; arrived_on: string; arrived_by: string;
  arrived_by_label: string; logged_at: string; logged_by: string; logged_later: number;
  deadline_days: number; due_on: string; state: string; standing: string; past_due: boolean;
  assignee: { id: string; name: string } | null; step: string; step_label: string;
  step_line: string; step_at: string | null; step_by: string; confirmed_at: string | null;
  confirmed_by: string; withdrawn_at: string | null; withdrawn_by: string;
  withdrawn_reason: string; follows: { id: string; label: string } | null;
  followed_by: { id: string; label: string }[]; corrected: boolean;
  history: HistoryEvent[];
  may: { step: boolean; confirm: boolean; reassign: boolean; edit: boolean;
         withdraw: boolean; correct: Partial<Record<Correctable, boolean>> };
  why: { edit: string; withdraw: string; correct: Partial<Record<Correctable, string>> };
  assignees: { id: string; name: string }[];
}

export interface Settings {
  company: CompanyRef;
  types: { id: string; name: string; deadline_days: number; assignee: string | null;
           assignee_name: string }[];
  assignees: { id: string; name: string }[];
  most_deadline_days: number;
  calendar: { time_zone: string; weekdays: number[]; closed: { day: string; name: string }[] };
  time_zones: string[];
  weekday_names: string[];
}

const base = "/api/requests";

export const requests = {
  companies: () => api.get<{ companies: CompanyRef[] }>(`${base}/companies`),
  queue: (companyId: string, view: View, q: string) =>
    api.get<Queue>(`${base}/companies/${companyId}?${new URLSearchParams({ view, q })}`),
  form: (companyId: string) => api.get<LogForm>(`${base}/companies/${companyId}/form`),
  preview: (companyId: string, typeId: string, arrived: string) =>
    api.get<Preview>(`${base}/companies/${companyId}/preview?${new URLSearchParams(
      { type: typeId, arrived })}`),
  log: (companyId: string, body: unknown) =>
    api.post<RequestPage>(`${base}/companies/${companyId}`, body),
  get: (id: string) => api.get<RequestPage>(`${base}/${id}`),
  act: (id: string, action: "step" | "confirm" | "reassign" | "edit" | "correct" | "withdraw",
        body: unknown = {}) => api.post<RequestPage>(`${base}/${id}/${action}`, body),
  settings: (companyId: string) => api.get<Settings>(`${base}/companies/${companyId}/settings`),
  saveSettings: (companyId: string, body: unknown) =>
    api.put<Settings>(`${base}/companies/${companyId}/settings`, body),
};

/** "Wednesday, February 3" for a plain date, read as that day wherever the
 *  browser is. */
export function dayLabel(iso: string): string {
  const [y, m, d] = iso.split("-").map(Number);
  return new Date(Date.UTC(y, m - 1, d)).toLocaleDateString("en-US", {
    weekday: "long", month: "long", day: "numeric", timeZone: "UTC" });
}

/** "Feb 3, 2:30 PM" in the company's time zone. */
export function timeLabel(iso: string | null, timeZone: string): string {
  if (!iso) return "";
  return new Date(iso).toLocaleString("en-US", {
    month: "short", day: "numeric", hour: "numeric", minute: "2-digit", timeZone });
}

/** The value a datetime-local input shows for an instant, in the company's
 *  time zone ("2027-02-03T14:30"). */
export function localInput(iso: string | null, timeZone: string): string {
  if (!iso) return "";
  const parts = Object.fromEntries(new Intl.DateTimeFormat("en-CA", {
    timeZone, year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit",
    minute: "2-digit", hourCycle: "h23" }).formatToParts(new Date(iso))
    .map((p) => [p.type, p.value]));
  return `${parts.year}-${parts.month}-${parts.day}T${parts.hour}:${parts.minute}`;
}

/** The clock's words ("due in 2 business days") where they stand alone. */
export function cap(words: string): string {
  return words ? words[0].toUpperCase() + words.slice(1) : words;
}

export function loggedLater(n: number): string {
  if (!n) return "";
  return `Logged ${n} business ${n === 1 ? "day" : "days"} after it arrived`;
}

# P18 — Requests (spec, 2026-12-01)

**Status: being built on the branch `p18-requests` (from 2026-12-02).**
Written on 2026-12-01 from Bryan's answers to the 26 questions. Bryan settled
its open points the same day (see the last section). On 2026-12-02 he approved
building it now, on its own branch, while the card work waits on the payments
rep. Merging it into `dev` and releasing it wait for him. His one change that
day, SkyRun's closed days, is written into The clock, The first type, Tests
and Before switching it on.

A queue of requests with a response-time clock that feeds the scorecard. The
first use is SkyRun Park City's **owner rate requests**: a homeowner asks for a
rate change, and SkyRun must implement it and confirm it back to the owner
within 2 business days.

## Scope

- **Bryan's practice only, like Owner intake.** A command switches it on for
  one client company (SkyRun Park City). There is no switch in the app for any
  practice. Where it is off, nothing shows: no menu item, no screens (404), no
  permissions tick, no notification choice, no scorecard measures. No other
  practice can see it or switch it on.
- **Base app, not Operations.** It is a tool the client's own team uses every
  day in the portal. Operations is a paid Command Center of discipline content
  for the practice's people, and client users never see it.
- **Its own object, not a kind of task.** Requests have fixed steps stamped by
  the app, a business-day clock, corrections with who and why, and fields of
  their own. As tasks they would also flow into client digests, the activity
  feed, the value report and the practice's task counts.
- **Kept out of** digests, the activity feed, the value report and AI apps
  (MCP), in this version.
- **No Track reads or writes.** The assignee sets the rate wherever they set
  rates, and records a line on what was set.
- **The app never writes to a homeowner.** Confirming to the owner happens
  outside the app; the app records that it was done.
- **Built general.** A company can have several request types, each with its
  own deadline, assignee and fields. One type to start.

## Words

| Word | Meaning |
|---|---|
| Request | One thing a homeowner asked for, logged in the queue |
| Request type | What kind of request it is ("Owner rate change"), with its deadline, assignee and fields |
| Arrived | The day the request reached SkyRun, entered by the person logging it |
| Logged | When it was entered in the app, stamped by the app |
| Due | The end of the day the deadline falls on (midnight, company time) |
| Implemented / Declined | Step 1: what was set, or why it wasn't, in a line |
| Confirmed to owner | Step 2: the owner was told. This stops the clock |
| Withdrawn | Taken out of the queue with a reason; left out of the scorecard |
| Late | Confirmed after it was due, or still open after it was due |
| Past due | Open, and its deadline has passed |
| Corrected | Some time or field on it was changed after the fact, with who and why |

## The flow

1. **Log.** Anyone at the company who isn't a Viewer logs a request:
   - the type (one, so it's already chosen);
   - the day it arrived: today unless changed, never a future day;
   - how it arrived: Email, Call, Text or Other;
   - the type's own fields (for owner rate changes: homeowner, unit, the
     request in the owner's words, and what the owner's number means);
   - optionally, "This follows an earlier request", picked from the company's
     requests.

   Before saving, the form shows when it will be due and says so if it is
   already past its deadline. A request can be late the moment it's logged;
   that is intended. The request is numbered per company (R-1, R-2, …) and
   assigned to the type's assignee.
2. **Implemented or Declined.** The assignee records one, with a required line:
   what was set ("$289 a night Jul 1–7, net to owner") or why it wasn't.
3. **Confirmed to owner.** The assignee records it after step 1. This stops the
   clock.

Recording a step stamps the time it was recorded. Nobody picks a time when
recording. If a step was done earlier and recorded late, someone else corrects
the time afterwards (see Corrections).

**The owner comes back.** If the owner says it's wrong after confirmation, that
is a new request with its own clock, linked to the first. The first one shows
"The owner came back: R-15", and its row in the queue is marked.

## The clock

**The calendar, per company:** a time zone, the working weekdays and a list of
closed days, each with a name. No business hours, half days or repeating
holiday rules. For SkyRun: America/Denver, Monday to Friday, closed on the
eleven days listed under The first type (December 24, 2026 to December 31,
2027). Bryan adds 2028 in settings.

**Due day.** With a deadline of N business days, a request is due at the end
of the Nth business day after the day it arrived. A deadline of 0 means the
same day: the day it arrived if that's a business day, otherwise the next
business day. "End of the day" is midnight in the company's time zone, and
on time means confirmed before then. With SkyRun's 2 days:

| Arrived | Due by the end of |
|---|---|
| Monday | Wednesday |
| Thursday | Monday |
| Friday or Saturday | Tuesday |
| Thursday, December 24, 2026 | Tuesday, December 29 (Christmas Eve and Christmas Day are closed) |
| Wednesday, December 30, 2026 | Tuesday, January 5, 2027 (New Year's Eve and New Year's Day are closed) |

- **Fixed when logged.** The deadline is worked out when the request is
  logged, and stored. Editing the calendar later doesn't move existing
  deadlines. Correcting the arrival day works the deadline out again, with the
  calendar as it then stands.
- **Nothing pauses the clock**, not even waiting on the owner for a missing
  detail.
- **Logged after it arrived.** When a request is logged on a later business day
  than it arrived, the request page, its row in the queue and the list behind
  the scorecard show "Logged 1 business day after it arrived". A request that
  arrives on a closed day counts from the next business day for this. So one
  that arrived Saturday and was logged Monday isn't marked, but one that
  arrived Friday and was logged Monday is.
- **How late.** While open: "due today", "due in 1 business day" or "2
  business days late". Once confirmed: "on time" or "1 business day late". A
  business day late is a business day after the due day, up to and including
  the day it was confirmed.
- **"Today"** is always the company's date, never the server's (UTC). This
  covers the arrival day's default and the no-future-day check. At 6 PM in
  Denver the server's date is already tomorrow.

## Corrections, edits and withdrawals

**What can be corrected:** the arrival day, the time of step 1, the time of
confirmation, and the deadline. The app's own stamp of when a request was
logged is never corrected. Each correction needs a reason. The original stamp
stays beside the new time, with who corrected it, when and why.

- Times can't be in the future, and their order holds: arrival day, then step
  1, then confirmation.
- Correcting the arrival day works the deadline out again, and the history says
  so.

**Edits.** Managers and the client owner may edit a request's fields
(homeowner, unit, the owner's words, how it arrived, what the number means,
and the "follows" link), with a reason. Old and new values are kept. The type
can't be changed: withdraw the request and log it again.

**Withdrawals.** Managers and the client owner may withdraw a request with a
reason (a duplicate, the owner changed their mind, logged in error). A
withdrawn request leaves both scorecard numbers for every week. It is listed
under "Left out" behind the numbers, with its reason. A withdrawal can't be
undone: if it was a mistake, log the request again with the same arrival day.

**Bryan's rule: nobody can correct a time on, edit or withdraw a request that
is or ever was assigned to them, and nobody corrects a step they recorded
themselves, whatever their role or ticks.**
- That covers the client owner and the practice owner too.
- Reassigning a request doesn't lift it, and neither does standing in for the
  assignee.
- The buttons aren't there for them, and the server refuses with one of:
  - "This request is or was assigned to you, so someone else must make this
    change."
  - "You recorded this step, so someone else must correct it."

Every correction, edit and withdrawal marks the request "corrected". The mark
shows on its page, its row in the queue and the list behind the scorecard,
and links to its history.

## People

| Who | Can | Is told |
|---|---|---|
| Anyone at the company who isn't a Viewer | Log a request; see the whole queue | — |
| The assignee | The above; record Implemented or Declined, and Confirmed | When one is logged for them or reassigned to them; due today; passed |
| Managers (the "Requests: manage" tick) | The above, on any request; reassign; edit, withdraw and correct times with a reason, within Bryan's rule | Due today; passed |
| Client owner | Everything managers can; the type's deadline and assignee; the calendar | Due today; passed |
| Viewer | See the queue | — |
| Practice owner | See everything; the type's deadline and assignee; the calendar; correct times with a reason, within Bryan's rule | — |
| Associate assigned to the company | See everything, read only | — |
| Assistant, an unassigned associate, any other company or practice | Nothing: every route is a 404 | — |

- **The tick.** "Requests: manage" is a fourth tick on the People permissions
  screen, beside the agreements and intake ticks. The practice owner and the
  client owner edit it, as they do the others. A new user starts unticked. The
  client owner always has what managers have, ticked or not.
- **The assignee** must be a user of the company who isn't only a Viewer. The
  request takes the type's assignee when it's logged; managers can reassign it.
  A practice user is never the assignee in this version.
- **Settings** (practice owner and client owner):
  - the type's deadline in whole business days, and its assignee;
  - the calendar: time zone, working weekdays and closed days.

  A change to the type applies to requests logged afterwards. Every settings
  change goes in the audit log.

## Notices

Each notice appears in the Notices list (and in the browser for people who
turned that on) and goes by email through the outbox, as intake's team
notices do. A new notification kind, "Requests", is offered only to people who
can see a company's requests.

| Notice | When | To |
|---|---|---|
| Logged for you | At once | The assignee, unless they logged it themself |
| Reassigned to you | At once | The new assignee, unless they reassigned it to themself |
| Due today | 8:00 company time on the due day, if not yet confirmed or withdrawn. At once if it's logged on its due day after 8:00 | The assignee, managers, the client owner |
| Passed | 8:00 company time on the first business day after the due day, if still not confirmed or withdrawn. At once if it's already late when logged | The assignee, managers, the client owner |

- Someone who is in more than one of those roles is told once.
- Nobody is told "Logged for you" or "Reassigned to you" about what they
  did themself; "Due today" and "Passed" still reach them (Bryan,
  December 4).
- Each notice goes once per request. A correction that moves the deadline
  doesn't send it again.
- The 8:00 checks run on the existing every-minute `work.tick`. No new worker
  schedule, so the release needs no `ensure_schedules`.
- **What the emails say:** the request's number and type, the homeowner, the
  unit and the due day, with a link to the request. The owner's words stay in
  the app. An email that fails leaves the notice in the app and undoes
  nothing.

## Scorecard

Two KPIs on SkyRun's scorecard, made by the switch-on command (see The
command). Both are fed by the requests and **feed only**: nobody types a
reading for them, and the entry form says "Filled from Requests".

| | Owner rate requests confirmed on time | Owner rate requests past due |
|---|---|---|
| Kind | Percent | Count |
| Better | Higher | Lower |
| Target | 100% | 0 |
| Status | On track at 100%; Behind from 90% (the scorecard's default 10% band); Off track below | On track at 0; any past due is Off track |
| Cadence | Weekly | Weekly |
| Page and audience | Reservations; whoever sees that page | The same |
| KPI owner | Matt Demirjian | Matt Demirjian |
| Tile | Number with trend, with the counts ("75% · 3 of 4") | Number with trend |

**After the command (Bryan's condition on H).** Bryan can still rename the two
KPIs, change their targets and move them to another page, all with today's
screens. In the scorecard's setup, Edit on a KPI has Name, Page, Target and
"Behind within (%)". The practice owner and associates may use it. The build
keeps all of that.
- Moving a KPI changes who sees it, because its audience is "Same as its page".
- Tile, priority, reading owner, who sees it, note and strategy component stay
  editable too.
- What the feed decides is fixed for these two KPIs, and the form says "Set by
  Requests" beside each: kind, direction, cadence, "Over a window", readings
  per person, computed and helper.
- The command finds its KPIs by their feed, never by name or page. So a
  renamed, moved or archived one is never made again.

**How a week is worked out:**
- **Confirmed on time.** Take the requests of the type, not withdrawn, whose
  due day falls in the week. Each one is:
  - **on time:** confirmed before its deadline;
  - **late:** confirmed after it, or still open once it has passed;
  - **not decided yet:** still open, deadline not passed.

  The percent is on time ÷ (on time + late), and the tile shows the counts
  beside it. **A week with nothing decided shows no reading**: not 0%, not
  100%. The tile says "Nothing due" for it, the page's "readings in" line
  doesn't count it as missing, and nobody is reminded.
- **Past due.** At the end of the week (the midnight that closes its last day),
  count the requests not withdrawn whose deadline had passed and that weren't
  confirmed by then. 0 is a real reading.
- **The open week** shows "so far", as feeds do now, and becomes final when the
  week closes.
- **Month, quarter and year.** The on-time percent combines the weeks: every on
  time over every decided request in the window. It doesn't average the
  weekly percentages. Past due shows the window's latest week.

**Always current.** Any change to a request rereads, at once, the weeks it
touches: logging it, a step, a correction, an edit or a withdrawal. So the
number, its counts and its list always agree. A request logged after it
arrived, or a correction, can therefore change a week that has already closed.
The reading keeps its history of values, as readings do now.

**The list behind each number**, on the back of the tile, for the week or the
window shown:
- **On time:** each request counted, with its number, homeowner, unit,
  arrival day, when it was logged (marked "Logged N business days after it
  arrived" where so), due day, when it was confirmed (or "open"), on time or
  how many business days late, assignee, and the "corrected" mark. Then
  "Left out", with each withdrawn request and its reason.
- **Past due:** each request past due at the week's end (or now, for the open
  week), with how many business days late.

The list is shown only to people who can see the requests. Anyone else who
sees the tile (a practice assistant, say) sees the number and counts only.

**What this changes in the scorecard:**
- "From this app" opens to client companies, for these two measures only. The
  practice's own measures (sales, invoices, cash) stay practice-only.
- Each measure takes the request type as its setting, as "Prospects in a
  stage" takes a stage.
- A reading gets its counts (`kpi_reading.counts`), so tiles can show "3 of 4"
  and windows can combine weeks.
- These KPIs refuse typed readings, aren't in the missing-reading reminder,
  and show "Nothing due" instead of "No reading" for a week with nothing
  decided.
- Goal cards, "Make a task", the Off-track nudge and the digest's Scorecard
  section read these KPIs unchanged.

## Screens

- **Requests** in the portal, under "Your engagement" after Tasks. Also on the
  practice side, under "The work" after "Waiting on others". Shown only where
  a company has it on.
- **The queue.** Open requests first, by due day, with past due at the top.
  Filters: Open, Due today, Past due, Confirmed, Withdrawn, All. Search by
  homeowner or unit. Each row shows:
  - number, homeowner, unit;
  - arrived, with the "logged later" mark;
  - due, with how late;
  - assignee and step;
  - the "corrected" and "came back" marks.

  "Log a request" appears for those who can log.
- **Log a request.** The form described in The flow, with the deadline preview
  and the "already past its deadline" warning.
- **A request.** Its fields; the clock (arrived, logged, due, how late); the
  steps, with buttons for whoever may record them; the history (every event,
  who and when, with corrections showing old, new and why); its follow-ups or
  the request it follows; and, for managers, Reassign, Edit, Correct a time
  and Withdraw. Where Bryan's rule stops someone, the screen says why instead
  of hiding it silently.
- **Settings** (Requests → Settings): the type's deadline and assignee, and the
  calendar.
- **People permissions:** the "Requests: manage" tick.
- **The scorecard tile:** counts, "Nothing due", and the list on its back.

## The first type (SkyRun Park City)

- **Name:** Owner rate change. **Deadline:** 2 business days. **Assignee:**
  Matt Demirjian.
- **Words label:** "The request, in the owner's words" (required, long text).
- **Fields:**
  - Homeowner (required, text);
  - Unit (required, free text; picking from Track's unit list is a later
    step);
  - What the owner's number means (required): "Net to the owner" or "The
    guest-facing price, including channel fees".
- **How it arrived:** Email, Call, Text, Other.
- **Steps:** Implemented / Declined, then Confirmed to owner.
- **Calendar:** America/Denver; Monday to Friday. Closed on these days, each
  a plain date with its name (Bryan, 2026-12-02); Bryan adds 2028 in settings:
  - 2026: Thursday, December 24 (Christmas Eve); Friday, December 25
    (Christmas Day); Thursday, December 31 (New Year's Eve).
  - 2027: Friday, January 1 (New Year's Day); Monday, May 31 (Memorial Day);
    Monday, July 5 (Independence Day, observed); Monday, September 6 (Labor
    Day); Thursday, November 25 (Thanksgiving); Friday, November 26 (Black
    Friday); Friday, December 24 (Christmas Eve; Christmas Day observed);
    Friday, December 31 (New Year's Eve; New Year's Day observed).

## The command

```
python manage.py request_queue <company-id>                                  says whether it's on
python manage.py request_queue <company-id> on --type owner_rate_change \
        --assignee <email> --page Reservations
python manage.py request_queue <company-id> off
```

Like `intake_forms`, it is run by Bryan in the Railway shell, and both on and
off are recorded in the audit log.

**On** needs a client company. It refuses when:
- the assignee isn't an active user of the company who is more than a Viewer;
- the scorecard has no page with that name (it lists the pages).

The first time, it makes:
- the calendar;
- the type, from the preset in code;
- the two KPIs, with the assignee as their owner.

Running it again changes nothing that exists. It finds its KPIs by their
feed, so renaming, moving or archiving them doesn't make it create new ones.

**Off** hides everything again. All data is kept.

## Data and migrations

New tables, each scoped to its practice like every other table, in a new app
`apps/request_queue`:
- `business_calendar`: the company, time zone, working weekdays.
- `closed_day`: the company, day, name; one per company and day.
- `request_type`: the company, name, deadline (whole business days, 0 or
  more), assignee, field definitions and labels (JSON), archived.
- `logged_request` (the type, company, a number per company). It holds:
  - when it arrived and how;
  - the owner's words, and the field values (JSON);
  - the assignee;
  - logged at and by;
  - due day and deadline;
  - step 1 (implemented or declined, the line, at and by);
  - confirmed at and by;
  - withdrawn at, by and why;
  - follows;
  - the corrected mark.
- `request_event`: every event (logged, a step, reassigned, edited, corrected,
  withdrawn), with who, field, old value, new value and reason. Written once,
  never changed.

New columns, each with a default:
- `company.requests_enabled` (false);
- `agreement_staff_access.requests_manage` (false);
- `kpi_reading.counts` (null).

New choices, with no change to any table: a notification kind, an outbox
producer, and the two app-feed measures.

Every change only adds, and nothing is rewritten. On the laptop, the
migration SQL is shown first and applied on `execsnowhq_local` once the full
suite is green. Production follows the runbook's "Releasing a migration".

## Tests

- **The clock**, with no database:
  - weekends; every closed day; arrival on a closed day; a deadline of 0;
  - every row of the table above;
  - midnight across the daylight-saving changes (November 1, 2026 and
    March 14, 2027);
  - the company's "today" at 6 PM Denver;
  - "logged later" and "how late" counts.
- **Records and rules:**
  - required fields, and no future arrival day;
  - a type from another company is refused;
  - steps in order;
  - Bryan's rule, for every role and tick, including the client owner and the
    practice owner: while assigned, after a reassignment, and on a step they
    recorded;
  - corrections keep the original;
  - withdrawals leave the scorecard;
  - the "came back" link.
- **Practice isolation and role boundaries** (non-negotiable):
  - another practice, another company, an assistant and an unassigned
    associate each get a 404 on every route;
  - a company with requests off gets a 404 for everyone, with no menu item,
    tick or notification choice;
  - a Viewer can't log; a member can't manage;
  - the practice owner can't log or record steps;
  - an associate is read only.
- **Notices:**
  - each goes once, to the right people;
  - 8:00 Denver on the due day;
  - the first business day after it (due Wednesday December 23 → passed
    Monday December 28, over Christmas Eve and Christmas Day);
  - at once when already late;
  - nothing for a confirmed or withdrawn request;
  - the email goes through the outbox.
- **Scorecard:**
  - the week comes from the due day;
  - nothing decided → no reading, "Nothing due", no reminder, not counted as
    missing;
  - counts, and months combined from weeks;
  - past due at the week's end, including a request logged late;
  - withdrawn left out;
  - a correction rereads a closed week;
  - a typed reading is refused;
  - the list matches the number for every window, and is hidden from an
    assistant.
- **Screens:**
  - the queue and its filters;
  - the form (deadline preview, late warning, future day refused);
  - each role's buttons on a request, and the reason given where Bryan's rule
    applies;
  - settings, the tick, the menu hidden when off;
  - the tile's counts and list.

## Build order (after Bryan's OK and the card work)

1. The calendar and the clock.
2. Types, requests and their history, the rules and the API, with the
   isolation and role tests.
3. Notices on `work.tick`.
4. Screens, settings, the permissions tick, the menu items and the command.
5. Scorecard.
6. A walk on the laptop. Then the release by the runbook, once the freeze is
   lifted. Then the command for SkyRun.

The queue works after step 4. Size: about a third of Owner intake in code
(roughly 2,000 lines of Python and 1,200 of screens, plus tests). That is an
estimate.

## Before switching it on in production

- Matt Demirjian has an active SkyRun portal sign-in and isn't only a Viewer.
  The command refuses otherwise.
- SkyRun's scorecard has a page named "Reservations".
- The release itself waits until the freeze is lifted: it needs `main` and a
  production redeploy.
- Bryan adds 2028's closed days in settings (2026 and 2027 come with the
  command).

## Decisions on the open points (Bryan, 2026-12-01)

Bryan accepted A to I as proposed, with one condition on H. He also accepted
both scorecard changes:
- "Nothing due" for a week with nothing decided;
- months and quarters as every on time over every decided.

Each is written into the sections above.

- **A. Two gaps in Bryan's rule.**
  1. A manager assigned a request could reassign it to someone else, then
     correct or withdraw it.
  2. A manager who records a step as a stand-in could then correct that
     step's time.

  Decided: nobody may correct, edit or withdraw a request that **is or ever
  was** assigned to them, or correct a step **they recorded**.
- **B. Confirmed late, before the "passed" notice.** A request confirmed after
  midnight but before 8:00 on the next business day gets no "passed" notice.
  It still counts as late on the scorecard and in the list.
- **C. Logged on its due day after 8:00.** "Due today" goes at once.
- **D. Arrival on a closed day.** For the "logged later" mark it counts from
  the next business day (so Saturday arrival, Monday log isn't marked). The
  deadline is unchanged: it still counts business days after the arrival day.
- **E. A step recorded by mistake.** It can be cleared as a correction, under
  the same rules and with a reason.
- **F. Emails** name the request number, type, homeowner, unit and due day.
  The owner's words stay in the app.
- **G. The status bands:**
  - confirmed on time is Behind from 90% to just under 100% (the scorecard's
    default band) and Off track below that;
  - past due has no Behind: any is Off track.
- **H. The command makes the two KPIs.** No screen for attaching these
  measures in this version.
  - Bryan's condition: he can still rename them, change their targets and move
    them to another page with today's screens.
  - All three are possible, and the build keeps them so (see Scorecard,
    "After the command").
- **I. Withdrawals can't be undone.** Log the request again with the same
  arrival day.

# Execs NOW HQ — handoff to the next chat

Written 2026-10-03, replacing the 2026-09-22 version; **last updated
2026-12-04**, after Release 56. **The next session starts at "2026-12-04,
afternoon: Release 56, P18 Requests live and off everywhere, start here"
just below**; then "2026-12-04: P18 Requests merged into `dev`"; then
"2026-12-02: the December 1 charge rejected at settlement";
then "2026-11-30, night:
the first real automatic charge tomorrow"; then "2026-11-28: Release 55, the
security updates live"; then "2026-11-27, night: security updates on a
branch"; then "2026-11-27, evening: Release 54, P16 live"; then "2026-11-27: P16 merged into `dev`"; then
"2026-11-25, night: where things stand"; then
"2026-11-25, evening: the fix round before Michael's test drive, released at
52"; then "2026-11-25: Release 51, owner agreements and tax numbers"; then
"2026-11-25: script controls on the card pages (P16), merged into `dev` on
2026-11-27"; then "2026-11-24, night: the demo walk's fixes, merged into `dev`";
then "2026-11-24, later: several owners, Exhibit A from Sleeps, and
tax numbers, merged into `dev`"; then
"2026-11-24: owner agreements (P15), merged into `dev`" (its release list is
the one to use); then "2026-11-23: Release 50, and the intake read"; then "2026-11-21:
stopping until Monday"; then "2026-11-20: intake forms are SkyRun's alone"; then "2026-11-19, evening: intake forms (P14), on `dev`"; then "2026-11-19: Release 48, priority, company order, connectors in setup"; then "2026-11-18: Release 47, KPIs from a sheet"; then "2026-11-17, evening: Release 46, and INV-0005"; then "2026-11-17: Release 45, automatic recurring billing"; then "2026-11-16, later: no card fee on invoices"; then
"2026-11-16: Release 44, refunds and Test Mode"; then "2026-11-14, evening: Release 43, SOP
sections and the card form's words"; then "2026-11-14: Release 42, the
Operations Command Center's engines"; then "2026-11-13, later: the plans engine (P11)"; then
"2026-11-13: Release 41, the SkyRun bonus"; then
"2026-11-12, late: where things stand"; then
"2026-11-12: Release 40, Command Centers"; then
"2026-11-10: Release 39, AI apps over MCP"; then
"2026-11-10: Release 38, the Website leads pipeline"; then
"2026-11-09: Release 37, the marketing site"; then
"2026-11-05, late: where things stand", which sums up Releases
32 to 36 and everything open; then "2026-11-05, later: Release 36, personal
bank feeds", then "2026-11-05: Release 35, Google reviews", then
"2026-11-04, night: Release 34, the HubSpot and Besty editors",
then "2026-11-04, evening: Release 33, the Track editor", then
"2026-11-04: Release 32, bank feeds on Plaid", then
"2026-10-31: Release 31, letterhead and masked tokens", then
"2026-10-29, night: Release 30, the signing page's PDF", then
"2026-10-29, late: where things stand", then "2026-10-29, evening: Release 29, e-signature", then "2026-10-29: Release 28, several mailboxes and three UI fixes", then
"2026-10-28 and 29: Releases 26 and 27, the scorecard's feeds, targets
and Besty", then "2026-10-27, late: Release 25, and where things stand", which sums up
everything from Release 23 to 25; the dated sections after it have the
detail. Then "2026-10-26: Release 23, and M5 part 5", "2026-10-24: catch-up
reach, and M5 part 3", "2026-10-23: Release 22", "2026-10-22: Release 21,
and M5 part 2", "Where things stand (2026-10-21)", and the older days in
order. Everything from "Next" down was last brought up to date on 10/5;
where it and a newer section disagree, the newer holds. Upload this at the
start of the next chat with: "Read this handoff, then pick up where it
leaves off." The specs in `docs/` are the source of truth; this covers what
they don't, and what changed since 9/30.

## 2026-12-04, afternoon: Release 56, P18 Requests live and off everywhere, start here

**Production runs `0a3a608`** since 22:16 UTC (3:16 PM MT): Release 56,
recorded in `docs/phase7_cutover_runbook.md`, "Observed at Release 56". It
carried P18 Requests (`e6ee548`) and its follow-ups (`0a3a608`, in the
section below), and react-router 7.18.5, which had to be live by January 1,
2027. All five migrations applied `OK`; push to serving about 2 min 26 s;
the worker runs its jobs again. No billing or gateway code changed.

- **Requests is off for every company**: read on production after the
  release, 0 of 45 companies, and no calendar, type or request. The SkyRun
  command was not run.
- **The freeze:** Bryan lifted it for this one release only. Everything else
  stays frozen: no test sale, no retry, no change to any billing record or
  gateway setting; INV-0007 and INV-0008 are not touched (the December 2
  section below).
- **Collect.js changed on the gateway's side** (NMI's update of December 3,
  16:50 UTC: accessible titles on the payment frames, no address added).
  The daily check found it at 13:00 UTC on December 4 and emailed Bryan;
  he approved it with the release at R6b. The evidence for the PCI
  paperwork (both versions, the hashes, the diff) is listed in
  `docs/card_page_scripts.md`, "Changes to Collect.js, approved"; the files
  are on the laptop in `~/enhq-walks/card-page-scripts/collectjs-2026-12-03/`.
  Two approvals were recorded 25 s apart, both "by Bryan" with the same
  note: the first run by Claude Code on Bryan's message, the second his own.
  They hold the same state.
- **The demo's card processor:** its start line says "real calls to the card
  processor on" (`NMI_LIVE_CALLS` true), which the demo's variable list
  (runbook B3) doesn't record. Read on the demo, no key printed: the
  platform account is on `sandbox.nmi.com`, and every practice account there
  is sandbox. Whether to turn it off is Bryan's call; nothing was changed.
- **GitHub's push message** says Dependabot counts 181 vulnerabilities on the
  default branch (16 critical, 102 high). The gate's own audit found 0
  blocking on both commits. Not looked into: GitHub's settings are Bryan's.

**What is left, each on Bryan's word:** steps 2 and 3 of "What is left" in
the section below: the SkyRun command (the read first, then `on`), then the
in-app steps (Requests: manage for SkyRun's managers, the settings, the two
KPIs, telling Matt and Michael). Then the scratch databases and the
worktree, when he says the branch is done.

## 2026-12-04: P18 Requests merged into `dev`

This section was written before Release 56 (above), when production still
ran `158875c` and the freeze held. The
payments investigation in the December 2 section below is unchanged.

**What P18 is.** Requests (`docs/p18_requests.md`) is a queue for requests
that must be done and confirmed within a number of business days, with a
clock on SkyRun's own calendar and two scorecard KPIs fed from it. Its first
and only use is SkyRun Park City's owner rate requests: an owner asks for a
rate change, and SkyRun must implement it and confirm it to the owner within
2 business days. It is Bryan's practice's alone, switched on by a command for
one company; there is no switch in the app.

**Merged into `dev`** on December 4 by a `--no-ff` merge of `p18-requests`
(b751df7, seven commits from 6d29bb1 to b751df7), like P16's. The build
record, with screenshots of the laptop walk (28 of 28 steps), is
`~/enhq-walks/p18/report.md` on the laptop, outside the repo.
- **The migrations were folded at the merge.** The branch's request_queue
  0001 and 0002 became one `request_queue 0001_initial`. Two empty scratch
  databases, one migrated from b751df7 and one from the merged tree, gave
  byte-identical `pg_dump --schema-only` output (both dumps with the same
  fixed `--restrict-key`, since pg_dump otherwise writes a random key into
  each). The other four needed no renumbering: `dev` had not moved.
- **The release's migrations**, each only adding, no data step:
  `request_queue 0001_initial` (five new tables), `crm 0065` (adds
  `company.requests_enabled`, false; the outbox choice is no SQL),
  `agreements 0005` (adds `requests_manage`, false), `notify 0009` (a choice,
  no SQL), `scorecard 0020` (adds `kpi_reading.counts`, empty). Applied on
  `execsnowhq_local` after the merge's green gate.
- **Three small changes follow in the next commit** (Bryan, December 4):
  "Logged for you" isn't sent to the person who logged the request, and
  "Reassigned to you" isn't sent to someone who reassigns a request to
  themself ("Due today" and "Passed" still reach them); a lower-is-better
  target of exactly 0 reads "keep at 0", not "keep under 0", everywhere the
  words appear (the grid's "≤ 0" and the bonus words "to 0 or under" stay);
  and the client-invoicing test that would have failed every gate from 5:00
  PM MT on December 11 has its clock pinned.
- **Flaky tests under the gate's load** (Bryan, December 4; test only, no
  app code). The merge's gate refused twice, the second time with a video
  call running (load 12.7 on 8 cores), each time on tests that passed 3 of 3
  alone:
  - `Strategy.test.tsx`, "says there is nothing to reload rather than
    confirming zero changes": the button wasn't found within the default
    second. Its one `findByRole` now waits up to 5 seconds.
  - `test_rails.py::test_the_sender_is_the_address_the_proxy_saw`: the limit
    counts in whole-minute windows, and the four requests crossed a minute
    (got 404, 404, 404, 429). Its clock now stands still for the four.
  - `test_subscriptions.py::test_the_platform_owner_sets_the_amount_and_never_sees_the_card`:
    the stub's vault id "1000" was found inside a timestamp's microseconds.
    The test now gives the card a vault id no number or id can contain, and
    the check stays strict (the value appears nowhere in the answer).
  - `Shell.test.tsx`, "groups the navigation and gives every item an icon",
    ran past its 15-second timeout. Not changed; if it recurs, it is load.

**What is left, in order, each on Bryan's word:**
1. **The release**, by `docs/phase7_cutover_runbook.md`, "Releasing a
   migration", R1 to R7, with the five migrations above. No R5b: the 8:00
   checks ride the every-minute `work.tick`, so there is no new scheduled
   job. **R6b is needed** (approve the card pages, as every release): the
   frontend bundle changes. The release also carries react-router 7.18.5,
   which must be live by January 1, 2027 (`docs/security_updates.md`).
   Keep clear of the billing jobs: 5:00, 6:00, 7:00 and 9:00 AM MT, so
   release between about 10:00 AM and 4:00 PM MT.
2. **The SkyRun command**, in a terminal, after the release. First the read,
   which changes nothing:

       railway ssh -p 8f0dc06d-0265-4af7-8cab-2ec26c6eccca -e production -s execs-now-hq -- python manage.py request_queue <SKYRUN_COMPANY_ID>

   then:

       railway ssh -p 8f0dc06d-0265-4af7-8cab-2ec26c6eccca -e production -s execs-now-hq -- python manage.py request_queue <SKYRUN_COMPANY_ID> on --type owner_rate_change --assignee <MATT_EMAIL> --page Reservations

   - The first run makes: the calendar (America/Denver, Monday to Friday,
     11 closed days through December 31, 2027); the type "Owner rate
     change" (2 business days, assigned to Matt, three fields); two weekly
     KPIs on Reservations owned by Matt ("Owner rate requests confirmed on
     time", percent, target 100%; "Owner rate requests past due", count,
     lower is better, target 0). It switches Requests on and writes one
     audit entry.
   - It refuses, changing nothing, if: Matt isn't an active SkyRun user above
     Viewer; there is no page named Reservations (it lists the pages); the
     company isn't a client company.
   - A second run is safe: it finds what exists, changes nothing, and adds
     one audit entry.
   - Nobody is told when it is switched on: no notice and no email. The 8:00
     missing-reading reminder skips these two KPIs.
3. **In the app, afterwards:**
   - People and permissions (SkyRun): tick "Requests: manage" for SkyRun's
     managers. The client owner (Michael) has it anyway; everyone else
     starts unticked.
   - Requests → Settings: check the type's 2 days and Matt as assignee.
     Add 2028's closed days some time in 2027.
   - Scorecard → Reservations: look over the two KPIs; renaming them,
     changing their targets or moving them is fine.
   - Tell Matt and Michael that Requests is on: the app tells nobody.
- **Requests stays off on the Railway demo** (Bryan, December 2 and 4). A
  push to `dev` brings the code and migrations there, and no demo company is
  switched on.

**Still to drop when Bryan says the branch is done:** the databases
`execsnowhq_p18` and `execsnowhq_p18_walk` (both with the branch's old
request_queue 0001 and 0002 recorded; same schema as the folded one), the
gate's `test_execsnowhq_p18` and `test_execsnowhq_p18_gw5`, and the worktree
`~/projects/execs-now-hq-p18`. The branch `p18-requests` stays at b751df7 on
GitHub. The two fold scratch databases were dropped on December 4.

**Date-bound tests still waiting** (follow-up 8): about ten tests fail on a
gate started between 5:00 PM and midnight MT unless it runs with `TZ=UTC`;
eleven more fail on a month's last evening (next: December 31) even with
`TZ=UTC`; demo_seed's test fails on the 1st and 2nd UTC (next: January 1–2);
`test_gateway_test_mode.py::test_a_payment_in_test_mode_is_a_test_and_never_in_the_books`
fails from January 1, 2028 (read, not run). Never let a gate straddle 5:00
PM MT (midnight UTC).

### Build list (Bryan, December 3 and 4): recorded, none started

1. Scorecard: "Unanswered reviews, last 12 months" as a priority metric
   beside the all-time one.
2. Scorecard: priority metrics labeled "KPIs" listed first, a dividing line,
   then "Standard" below. All 62 of SkyRun's are on medium today.
3. Scorecard: split Track reviews into Airbnb, Vrbo and Rest of OTAs. First
   check whether Track's review records name the channel.
4. Intake form: previous property manager and that manager's contact
   details. Kept in ENHQ only, never sent to Track.
5. Intake form: all owner block dates, not only upcoming ones. First report
   what limits it today.
6. Onboarding tracker in ENHQ, one per home: two fixed steps (contract
   signed, form pushed to Track), then a list Jackie can customize (home
   staged, pictures taken, Matterport done, directions to home, listing on
   OTAs, rental permit obtained), and an email to the team including Michael
   when it is complete. Details are with Bryan and not confirmed yet.
7. A tile with a target but no reading says "No target" (the scorecard's
   `StatusPill`, since M5; P18 changed it only for its own "Nothing due"
   weeks).
8. A practice user who opens an address they can't reach sees a blank page
   (there is no "not found" page for practice users; agreements' addresses
   behave the same way).
9. AI apps: `company_overview`'s target is always empty. It reads
   `target_text` from the scorecard board, which doesn't send one
   (`apps/aiconnect/tools.py:182`).
10. Google reviews: confirm what Disconnect and reconnect do to stored
    reviews, and whether a reply to an older review is picked up.

## 2026-12-02: the December 1 charge rejected at settlement

No release since Release 55: production still runs `158875c` (read on
December 2). This record is on `dev` only. **Still no push to `main` and no
production changes** (Bryan, December 2).

**SkyRun's December 1 charge was approved, then rejected at settlement.**
- INV-0008, $6,184.25, was made and emailed by the 5:00 AM MT job and charged
  by the 9:00 AM MT job on December 1. The sale was approved ("Approval",
  NMI transaction 12876591305). The processor, Fiserv, then rejected it at
  settlement with "Invalid Transaction Amount".
- INV-0007 was rejected the same way in November: $2,069.00 on the same Amex,
  paid by SkyRun's Client owner in the portal on November 17 at 7:12 PM MT
  (NMI transaction 12820399354).
- Both invoices still say Paid, and the practice's books count both payments
  as received (follow-up 10).
- **Bryan's payments rep and Fiserv are investigating. Nothing is to be
  retried or changed until the rep confirms.**
- For comparison, INV-0009 was approved on December 2 at 9:00 AM MT (NMI
  transaction 12881803013). It was Academy of America's first automatic
  charge: $3,000.00 on a Visa. Its settlement was not known when this was
  written.
- The two items the November 30 record lists as not yet proven in production
  have now run: the 5:00 job made and emailed an invoice, and a saved card was
  charged for real. The sale was approved but did not settle.
- SkyRun's next automatic charge is December 15, by the same two jobs.

**The packet for the rep** is on the laptop, outside the repo, in
`~/enhq-walks/fiserv/`: `api_review.md`, and the same as `api_review.pdf`. It
covers how the amount is calculated and sent, the exact sale requests (rebuilt
with the app's own code; keys, tokens and vault ids removed), every call
around a sale, and what the app stored for INV-0007, INV-0008 and INV-0009.
Its data came from `api_review_read.py`, run read-only in production on
December 2. The folder also holds both automatic-billing agreements as PDF
records.

**New docs, added by Bryan on December 1 and committed with this record:**
- the Vaultix audit of the payment flow, `docs/vaultix_audit_2026-12-01.md`;
- its Part B for the rep, `docs/vaultix_audit_part_b.md`;
- the P18 Requests spec, `docs/p18_requests.md`. It is a spec only: nothing is
  built before Bryan's final OK, after the December 15 card work.

**A security update went in first, in its own commit just before this
record** (Bryan's choice, December 2).
- On December 2 the gate's dependency audit began refusing every tree. It
  found two new high advisories in react-router, which ships in the frontend:
  GHSA-2rq8-3rm6-2w8f and GHSA-qhgm-jj2j-75wj, with a moderate one,
  GHSA-mjj8-rxh9-q8f5. Version 7.18.3 was installed.
- react-router-dom and react-router went to 7.18.5 (`frontend/package.json`
  `^7.18.5`), with react-router's own dependency set-cookie-parser going from
  2.7.2 to 2.7.3. No code changed, and the full gate passed.
- By `docs/security_updates.md`, a high advisory must be live in production
  within 30 days of the alert. That means by January 1, 2027 at the latest,
  or sooner if GitHub's alert came before December 2. It goes out at Bryan's
  next release.
- npm's own audit also lists `ws` 8.21.3 (high: memory exhaustion from
  unbounded pong replies), which comes in through jsdom, the frontend test
  environment. It never ships, so the gate doesn't count it. It was not
  updated here.

**Follow-ups added today, none started** (1–9 are in the November 30 record
below):
10. **The app cannot see a settlement failure; both invoices still say
    Paid.**
    - The app learns a sale's outcome only from the sale's own answer. It
      records the payment then, on the invoice and in the practice's books
      (`card_payments.settle`, `apps/billing/card_payments.py:216`).
    - The daily read-back (`apps/billing/readback.py:79`) passes over the
      app's own sales, `settle` and the other bookkeeping actions, and
      anything the gateway marks unsuccessful (`readback.py:42`, `:96`–`:102`).
      It never reads a transaction's condition.
    - It has recorded nothing since November 1.
    - Wait for the rep before starting it.
11. **The UTC date nearly skipped a December billing.**
    - Academy of America's Client owner agreed to automatic billing on
      December 1 at 4:40 PM MT, about 20 minutes before the UTC date turned.
    - The agreement's day is taken in UTC (`recurring.starts_on`,
      `apps/billing/recurring.py:120`), because the server runs in UTC and no
      practice time zone is applied.
    - After 5:00 PM MT (6:00 PM in summer time) it would have counted as
      December 2, so December 1's invoice would never have been made. The
      agreement's words would have offered January 1, 2027 as the first date
      (`recurring.words`, `recurring.py:213`).
    - The same gap dates INV-0007's payment November 18, though it was paid
      at 7:12 PM MT on November 17 (`card_payments.py:242`).
    - Related: follow-ups 3, 8 and 9.

## 2026-11-30, night: the first real automatic charge tomorrow

Nothing was released today, and nothing in production or Railway was
changed. This record is on `dev` only. **Freeze until about 10:30 AM MT on
December 1:** no push to `main`, no Railway variable changes, no production
redeploy and no `ensure_schedules` until Bryan says so.

**PCI.** The network scan passed on November 29 and was submitted for ASV
review on November 30 (allow 1–2 business days). Section 6 and Review and
Sign wait for that review. The Section 7 paperwork is still to do.

**December 1: the first real automatic charge.** SkyRun Park City, INV-0008
(the next number), $6,184.25, to the Amex ending 3002 that Michael LeClerc
saved with the agreement on November 17.
- **The invoice** is made and emailed at 5:00 AM MT (12:00 UTC) by
  `billing.run_invoice_schedules`. SkyRun's lead is 0 days, as agreed, so
  it is made on the billing date itself. That is why none existed before
  today.
- **The charge** runs at 9:00 AM MT (16:00 UTC) in `billing.run_autopay`
  (`recurring.charge_due`).
- **It is the only scheduled charge that day.** At 4:07 and 4:52 PM MT:
  - the 9:00 list was empty in every practice;
  - no charge was waiting on an answer;
  - no subscription invoice was open (Blue Sky has no card, and Executives
    Now is not billed).
- **Vaultix** (Bryan, in the portal): Test Mode is off, and Address
  Verification and Card ID Verification have no reject rules ticked.
- **Not yet proven in production:**
  - the 5:00 job making and emailing an invoice;
  - a real-money sale of a saved card (the only one so far was the
    November 17 Test Mode sale, INV-0005).

Reads 1–3 and the check line all came back as expected today. The four
scripts are in `~/enhq-walks/dec1/` on the laptop, outside the repo. Each
runs inside one read-only database transaction with Python's network
blocked, and prints no keys, card numbers or tokens. Bryan runs the check
from Claude Code as:

    ! railway ssh -p 8f0dc06d-0265-4af7-8cab-2ec26c6eccca -e production -s execs-now-hq -- sh -c "echo $(base64 -w0 $HOME/enhq-walks/dec1/check.py) | base64 -d > /tmp/enhq_check.py && python manage.py shell < /tmp/enhq_check.py"

Run it at about 5:05 and 9:05 AM MT:
- **At 5:05:** SkyRun has nothing left to make, and INV-0008 is `sent`, with
  its email `sent` to Michael.
- **At 9:05:** INV-0008 is Paid. It has one approved try with test=False
  and one recorded payment, both carrying the same NMI transaction number.

If something is off, Bryan acts alone, because the client is away:
- **No invoice after 5:00.** The bell and email say "Automatic invoice not
  made: SkyRun Park City" and name the setting to fix.
  - With no such notice, check Settings → Billing for the stopped-worker
    warning and restart qcluster. The missed run fires once when it comes
    back.
  - Never write a one-off invoice for December 1: the job would still make
    its own, and SkyRun would be billed twice.
- **Ready to send.** Reconnect Gmail if needed, then press Send on INV-0008.
  If it is sent before 9:00, it is charged at 9:00; otherwise at 9:00 the
  next day.
- **Declined.** Michael and Bryan are emailed, and one retry runs at 9:00
  the next day.
  - A cause on our side, such as Amex not enabled or a limit, goes to
    Vaultix.
  - Never charge the card in Vaultix's portal.
  - If the money comes another way, use Record a payment before the retry.
    Void INV-0008 to stop the retry.
- **"Checking with NMI" for more than an hour.** In the check, a last
  lookup more than about 20 minutes old means the worker stopped: restart
  qcluster.
  - Look for the sale in Vaultix by the order id the check prints. If it
    was approved there, leave it: the app settles it. If it isn't there,
    nothing was charged.
  - Never charge again.
- **Charged twice.** In Vaultix, void the sale that is *not* the recorded
  payment's transaction. If it has already settled, refund it instead.
  Leave the recorded payment alone, and mark the next read-back's flag
  seen.

**Stored credentials: no change before December 1.** Bryan's payments rep
asked that saved-card charges be sent as merchant-initiated recurring, with
the stored-credential fields. They are not sent today.
- The v5 sale (`apps/billing/gateway/nmi.py:84`) sends only five values:
  - the amount and the currency;
  - our order id, also sent as merchant field 1;
  - the vault id.
- It sends no CVV and no address, and the vault holds neither (see
  follow-up 5).

Bryan decided not to change that before December 1. Build it properly,
proven on the sandbox, before the December 15 charge:
- **v5's own field names first.** The rep's names are the Direct Post
  API's. v5 refuses a field it doesn't know with a 422, and the app records
  a 422 as a decline (`apps/billing/card_payments.py:193`). A wrong name
  would fail every saved-card charge.
- **Only on scheduled charges** (`card_payments.charge_on_file`), not when a
  client pays in the portal. Recurring fits automatic billing. Ask the rep
  whether auto-pay on ordinary invoices, which vary, counts as recurring or
  unscheduled.
- **No first transaction id is kept for any card.** Saving a card runs no
  sale, so passing one means changing the save step too.

Waiting on the rep's answer about the initial transaction id, and about
whether a plain vault sale is acceptable.

**Follow-ups found today, none started:**
1. **A 5:00 email failure leaves the invoice "Ready to send", and nobody is
   told.** `recurring.make_one` (`apps/billing/recurring.py:622`) catches
   only BillingError, IntegrityError and SendNotPermitted. A Gmail timeout
   or refusal escapes it, and the 9:00 job charges only Sent invoices.
2. **No email when a lost answer resolves to a decline.**
   `card_payments.resolve_unknown` (`card_payments.py:357`) settles a lost
   answer as a decline, or after an hour as not charged, and tells nobody.
   The retry still runs the next day.
3. **The agreement's invoice email can name a past date.** Suppose an
   invoice is made after its billing date: a client agrees on the day after
   5:00, or a 5:00 run is missed. Its email still says it "will be charged
   … on" that date (`recurring.email_line`, `recurring.py:714`). Auto-pay's
   sentence uses the later of the due date and today.
4. **TRUSTED_PROXY_HOPS=1 on web and mcp, after the charge.** Production
   has none, so the rate limits (`apps/accounts/ratelimit.py`) see clients
   as Railway's proxy addresses, not their own. The demo already has 1.
5. **The card form doesn't collect a billing street or ZIP.** It takes only
   the card number, expiry and security code. The vault gets the card and
   the signed-in user's name (`apps/billing/autopay.py:193`), so no sale
   carries address data.
6. **The marketing site's spare Railway address**,
   `enhq-site-production.up.railway.app`, is still live beside
   www.execsnowhq.com.
7. **ACH, approved by the processor ($7,000 per payment),** to add after
   cards are settled.
8. **Eleven tests fail around a month's turn, so the gate refuses then.**
   - Ten take today's date in UTC (`timezone.localdate()`), while the
     product uses the practice's own date (`scorecard.board.today_for`,
     which the plans pages share, and `finance.tasks._today` for the
     forecast job). From 5:00 PM MT (6:00 PM in summer time) on a month's
     last day until midnight MT, the two fall in different months, and
     TZ=UTC doesn't help. They are the bonus tests (7), closing a plan's
     month, the scorecard grid and the forecast job's isolation test.
   - The demo seed test fails on the 1st (UTC), and by the seed's code on
     the 2nd too. The demo has no client payment in the new month yet, so
     the seed has no deposit to leave unticked, and the test doesn't allow
     for that.
   - All twelve, these eleven and follow-up 9's, fail on `db85f92` too.
     Between them no gate passes from 5:00 PM MT on a month's last day until
     the same hour on the 2nd.
9. **The home page's "week at a glance" uses the UTC date**
   (`apps/work/dashboard.py:41`, passed to `plans.glance`), while the plans
   pages use the practice's date (`apps/plans/views.py:41`). From 5:00 PM MT
   on a month's last day, its off-track count reads next month's items, and
   its test fails. By the same code, its sprint should look at the coming
   week on Sunday evenings (not tested). Cosmetic, not billing.

## 2026-11-28: Release 55, the security updates live

**Release 55** (`158875c`) put P17 live, with no migration. The record is in
`docs/phase7_cutover_runbook.md`, "Observed at Release 55". This record is on
`dev` only, not released. What went live:
- every dependency with a known advisory, updated;
- Debian's current fixes, installed on every build: production's record
  reads `still_upgradable=0`;
- Django's admin, password reset and change, and sign-up: all answer 404;
- the gate's audit, as the gate's first step.

`card_pages check` said "As approved" (the bundle was unchanged), so no
approval was needed.

### Next, in order

1. Bryan switches on GitHub's **Dependency graph** and **Dependabot alerts**,
   and leaves "Dependabot security updates" off (`docs/security_updates.md`).
   The monthly pull requests against `dev` start by themselves now that
   `.github/dependabot.yml` is on `main`.
2. Bryan's PCI questionnaire (SAQ A). The facts for it:
   - the report of 2026-11-27 (accounts, sign-in, who can reach production,
     card data);
   - `docs/security_updates.md`;
   - `docs/pci_card_page_scripts.md`.
3. Still open, report only (2026-11-27, `docs/p17_security_updates.md`):
   - email links for practice users (the demo's visitors need them);
   - two-step sign-in, about P16's size;
   - masking card numbers in free text;
   - the laptop: no disk encryption, an SSH key with no passphrase, and the
     media bucket's service-account key in `~/.config/execs-now-hq/`.

## 2026-11-27, night: security updates on a branch

The branch is `security-updates`, cut from `dev` at `6517289`. It was
fast-forwarded into `dev` on 2026-11-28 (`067382e`) and **released at 55**. The plan, every default and the findings are in
`docs/p17_security_updates.md`; the routine from now on is in
`docs/security_updates.md`. The branch contains:

- every Python package with an advisory moved to a fixed version (Pillow 13,
  allauth 65.22 for oauthlib 4, Django 5.2.19), and Vite 6.4.6 and Vitest 4.1.12;
- the drawn signature made PNG-only before Pillow opens it;
- base images pinned by digest, and fresh Debian fixes on every build;
- the gate's dependency audit, with an allow-list;
- Dependabot;
- Django's admin off outside the laptop, and allauth's unused pages closed.

Next, in order:

1. Bryan reviews; on a yes, merge into `dev` and push. The demo then builds the
   new `Dockerfile` first: check its build log and `/etc/enhq-system-packages`
   (the steps are in the report of 2026-11-27, and at the end of p17).
2. Release by the runbook (no migration). Then `card_pages check`, and
   `card_pages approve` if it reports a change.
3. Bryan switches on GitHub's dependency graph and Dependabot alerts
   (`docs/security_updates.md`, the last section).
4. Still open, report only: email links for practice users (the demo needs
   them), two-step sign-in (about P16's size), masking card numbers in free
   text, and the laptop (see the report).

## 2026-11-27, evening: Release 54, P16 live

**Release 54** (`74419cd`) put the card pages' script controls (P16) live,
with both migrations (`cardpages 0001`, `crm 0064`) applied in the waiting
worker by the runbook. The record is in `docs/phase7_cutover_runbook.md`,
"Observed at Release 54". This record is on `dev` only, not released.

All of P16's "At release" steps are done:
- `ensure_schedules` was run by Bryan and created `platform.card_pages_check`.
- The live headers are right on the card and bank pages.
- The entry script matches its integrity.
- The live card form passed (step 5), acting as the Client owner of Acme
  Facilities: Invoices, "Card on file and auto-pay". The card fields
  appeared, and the only policy line was the expected Apple Pay block.
  Executives Now isn't billed, so Settings, Billing has no "Replace the
  card"; P16's step 5 now describes this way in.
- The first `card_pages approve` was recorded at 22:00 UTC: 3 scripts on 3
  pages.
- `card_pages check` at 22:30 UTC said "As approved". The first daily check
  runs 2026-11-28 13:00 UTC.

From now on, run R6b (`card_pages approve --note "Release N" --by "Bryan"`)
at every release. Otherwise a changed bundle makes the next daily check
alert.

**The demo teardown is done** (Bryan, ~22:40 UTC,
`~/enhq-walks/owner-agreements/demo_teardown.log`):
- Owner agreements and intake forms are off for Acme Fasteners, and nothing
  is on anywhere on the demo.
- Cleared: who signs for the company, the ticks of 13 people, See full tax
  numbers from 1 person, and the stand-in Track connection.
- Left behind, hidden while it's off: 4 owner agreements, 4 owner intakes, 6
  saved door codes and tax numbers (encrypted), and 1 standing
  authorization not ended.
- Left behind and still shown: 25 Outbox emails (the practice owner only)
  and 14 bell notices (each to its own person).

All of it goes at the next reseed (`seed_demo`), which leaves visitors'
copies alone.

### Next, in order

1. Bryan finishes the PCI questionnaire (`docs/pci_card_page_scripts.md` is
   the page for those files).
2. Optional, read only: why Release 51's intake ticks left Michael out.
   Bryan's line is `! sh ~/enhq-walks/owner-agreements/intake_ticks_read.sh`.
   It prints each SkyRun membership's role, team levels and audit trail
   around the migration's time.

### Cleanup list (seen at Release 54; for later, not now)

1. **A burst of 403s and 404s when "Act as" starts.** About 20 GETs fail:
   - 403 on the practice's company page calls: the company, its timeline,
     client status, calendar, portal access and its candidates, contacts,
     meetings, documents, commitments and the scorecard's connections and
     setup;
   - 404 on `/api/playbooks/`, `/api/tools/` and `/api/invoices/card-on-file/`.

   This predates the release: production's web log shows the same set
   under Release 53 (2026-11-26 03:31:06 UTC) and twice under 54 (21:56:00
   and 21:56:48), each in the second the `POST /api/act-as/` returned 201,
   and none after it. The likely cause, read from the code but not proven
   by a test: `useIdentityChange` in `frontend/src/components/ActAs.tsx`
   (from 963d1fd, 2026-09-15) calls `qc.resetQueries()` before
   `navigate(to)`. That refetches every query still on screen, which is
   the practice's company page, under the client's identity. The server
   refuses each one, which is the role boundary doing its job, so nothing
   leaks. The probable fix: remove the queries instead of resetting them,
   or navigate first, plus a test that starting to act fetches nothing for
   the old page.
2. **"Permissions policy violation: unload is not allowed in this
   document" on a document's Preview.** This is Chrome's own message, not
   ENHQ's:
   - ENHQ sends no `Permissions-Policy` header;
   - neither live script file contains "unload";
   - the Preview (`frontend/src/components/Documents.tsx`, unchanged since
     826e0f9, 2026-10-29) is a PDF in a frame, which Chrome renders with
   its built-in PDF viewer. That viewer adds an `unload` listener, and
   Chrome no longer allows `unload` by default.

   So it was there before this release. P16 changed nothing it touches:
   the policy has no say over Permissions Policy, and it allows the
   preview's `blob:` frame. Not reproduced side by side on an older
   release; what's above is from the headers, the bundles and the code.
   No fix is planned unless it bothers someone, since showing PDFs
   without Chrome's viewer would mean bundling a viewer.
3. `card_pages status` labels the expected Apple Pay report "[browser
   extension]". Both kinds are stored as `noise` in
   `apps/cardpages/reports.py`, and the status line has one label for
   both.

## 2026-11-27: P16 merged into `dev`

`card-page-scripts` (`9cfef94`) is **merged into `dev`** (a merge commit,
after a green gate) **and pushed. Not released.** Only this file conflicted
(the two days' sections; both kept). Since the branch was cut at `4c7562f`,
`dev` had added no route, no script loader or script address, no frame and no
server-rendered page, so the inventory (`docs/card_page_scripts.md`) and
`tests/test_card_pages_inventory.py` needed no change. The push deploys the
demo, which applies `cardpages 0001` and `crm 0064` itself at start.
Production is untouched: `main` is still at `353daf1`.

The first gate on the merge failed on one test that had nothing to do with it:
the bonus privacy sweep (`test_a_team_member_sees_no_one_elses_bonus_anywhere`)
found its secret amount, "9137", inside a random id (`12b0794d-9137-…`).
Fixed in the same commit (Bryan's choice): the sweep's two amount checks now
count "9137" only standing on its own (`leaks_amount` in
`tests/test_scorecard_bonus.py`, with a no-database test of its own). The
digest check in that test still looks for the bare digits.

### Next, in order (this replaced the note that was at the top; steps 1 to 3 were done at Release 54)

1. Click through the whole app on the demo with the browser's console open,
   looking for anything the policy blocks ("Refused to load", "Refused to
   frame", "Content Security Policy", or a panel that stays blank). One block
   is expected: Collect.js reaching for Apple's Apple Pay script.
   `manage.py card_pages status` in the demo's web service lists what
   browsers reported. Include the owner agreement and intake screens: the demo
   is still switched on for Acme Fasteners for this.
2. Release by "At release" in `docs/p16_card_page_scripts.md`: the two
   migrations (`cardpages 0001`, `crm 0064`) by the runbook;
   `ensure_schedules`; check the live headers; open a card form without
   paying.
3. Approve the baseline: the first `card_pages approve`, then `card_pages
   check`. From then on, runbook R6b at every release.
4. Run the demo teardown, as Bryan's `!` line:
   `! sh ~/enhq-walks/owner-agreements/demo_teardown.sh`.
5. Then Bryan finishes the PCI questionnaire.

## 2026-11-25, night: where things stand

Bryan wrapped up for the night after Release 53.

### Live

- **Releases 51 to 53 are live**; `main` is at `353daf1`. 51: owner
  agreements (P15) and tax numbers on the intake form. 52: the fix round
  before Michael's test drive. 53: Release 52's record, docs only. The
  runbook records each ("Observed at Release 51" to "53"). `dev` is ahead of
  `main` by docs only: Release 53's record and this section.
- **Owner agreements are on for SkyRun Park City, in test mode.** Bryan ran
  `owner_agreements … on` after Release 52. Intake's Send to Track checks
  everything and writes nothing to Track until the practice owner or the
  Client owner turns test mode off in Form settings.
- **SkyRun's settings, by Bryan on screen:** "Who signs for the company" is
  Michael, and People and permissions is corrected. Release 51 had carried
  "Owner intake" over to Luke, Matt, Kendra, Jackie and Bryan's SkyRun
  account, not to Michael (the Release 51 section below expected Jackie,
  Kendra, Michael and Bryan's Client owner account). **Only Michael is to
  have "Owner agreements" until his test drive is done.** That replaces item
  3 of the Release 51 section's "Next" list ("a for Sandra, Jackie, Kendra,
  Michael, Bryan").

### Michael's test drive

- Bryan's guide for Michael is written and ready to send. The click path and
  screenshots made for it are in `~/enhq-walks/michael-guide/`.
- Michael records his own authorization as its step 2, signed in as himself
  (acting as him is refused).

### Still open for onboarding

- Michael's test drive, and cleaning up its ZZ TEST intake afterwards.
- The ZZ TEST proof on SkyRun's real Track with a made-up tax number (test
  mode has to be off for that one), before a real owner gets an intake link.
- SkyRun's Form settings: check for hand-edited invite or reminder wording
  that still says the form never asks for a Social Security number.
- The GM's read of the agreement, and Exhibit A's rounding, minimum and place
  mat rules (`apps/agreements/exhibit_a.py`, one line each).
- The sender and domain decision (item 6 of the Release 51 section's list).
- The attorney's review.
- After the test drive: tick the rest of the team for "Owner agreements".

### The demo

The demo is still switched on for Acme Fasteners, on purpose. Its teardown
(`~/enhq-walks/owner-agreements/demo_teardown.sh`, Bryan's `!` line) runs
after the card-page click-through, so that check can include the owner
agreement and intake screens.

### Next session, in order

1. Merge `card-page-scripts` into `dev` (gate first) and push.
2. Click through the whole app on the demo for anything the policy blocks.
3. Release with the steps in `docs/p16_card_page_scripts.md`, "At release".
4. Approve the baseline (`card_pages approve`, then `card_pages check`).
5. Run the demo teardown.
6. Then Bryan finishes the PCI questionnaire.

Step 1 was done on 2026-11-27; that section, at the top, has the
detail of the rest.

### After that

Bryan has a different plan for the onboarding checklist, to discuss then.

## 2026-11-25, evening: the fix round before Michael's test drive, released at 52

Bryan's five fixes from the guide walk (branch `michael-fix-round`, cut from
`dev` at `03ac1e8`), gated, merged into `dev` and **released as Release 52**
(`1e48818`, pushed 2026-11-26 02:24 UTC, no migration; serving at 02:25:39;
the record is the runbook's "Observed at Release 52"). That record went out
as Release 53 (`353daf1`, docs only, 02:48 UTC; "Observed at Release 53").

1. **The authorization's consent names the signer**, and the screen shows
   exactly the words recorded: one function for both,
   `services.authorization_words` ("I, Michael LeClerc, adopt…"). Until now
   the screen showed "I, , adopt…".
2. **`.sr-only` has a rule** (`frontend/src/theme.css`), so the tax number's
   "ending 4321" is no longer on screen beside "Show full number", the code
   box or the shown number. Its only use in the app is that one. The
   marketing site's `sr-only` is Tailwind's own and unaffected.
3. **Two people of one name show their roles**: "Bryan Baker (Practice
   owner), Bryan Baker (Client owner)". This covers the authorization in
   force, the signer picker, and the people pickers in Tasks, new tasks
   (staff and client), Meetings and Activity (`frontend/src/lib/people.ts`).
   Everyone else keeps their plain name.
4. **The agreement's welcome**: "This agreement doesn't ask for your Social
   Security number or bank details. The onboarding form that follows asks for
   one tax number, for your rental permit."
5. **A test send reads in plain words**: "Would be created in Track", "Would
   be set on the unit in Track". No API path on screen, and no bare "Would
   send" (the TVs line had one). The call each step would make stays in the
   saved run's `request`. The two test-mode banners now say "shows what each
   step would create or set".

Tests: `tests/test_agreements_authority_words.py`,
`tests/test_intake_test_send_words.py`, `test_intake_p15_changes.py`
(updated); `frontend/src/lib/people.test.ts`, `src/test/srOnly.test.ts`, and
more in `Agreements.test.tsx` and `forms/agreement.test.tsx`. Spec:
`docs/p15_owner_agreements.md`, "Countersigning" and the test mode passage.

Michael's guide (`~/enhq-walks/michael-guide/`, not in the repo) was remade on
this code: 57 screenshots, `click_path.md` and `screenshots.md`.

### Next, in order

1. The steps after the release in "Releasing it" (P15 section below).
   **Owner agreements are on for SkyRun Park City**: Bryan ran
   `owner_agreements … on` in the worker after Release 52 ("Owner agreements
   are now on for SkyRun Park City (practice: Executives Now)."). Who signs =
   Michael and the "Owner agreements" tick for Michael are on screen; I
   haven't seen whether they're done. `click_path.md`'s "Before he starts"
   lists them too.
2. Michael's test drive by `~/enhq-walks/michael-guide/click_path.md`.

## 2026-11-25: Release 51, owner agreements and tax numbers

### Release 51 is live

- **`main` at `49e2d75`**, pushed at 22:13:09 UTC on Bryan's "release",
  after his run-now backup (`execsnowhq_prod_20261125_215652.sql.gz`, 20.8 MB).
- **Ten migrations**, applied by me in the waiting worker 22:14:52–22:15:06,
  each `OK`: `crm 0062`, `intake 0002`, `agreements 0001`–`0004`, `crm 0063`,
  `intake 0003`, `intake 0004`, `notify 0008`. Their SQL is in
  `~/enhq-walks/owner-agreements/` (`migrations.sql` for five,
  `migrations_later.sql`, written before the push, for the other five).
- Worker, web and `mcp` up by themselves by 22:15:40. `/healthz` 200, `mcp`
  `ok`, `/api/agreements/companies` 403 unsigned (404 before). Push to serving
  about 2 min 19 s.
- R5b: Bryan ran `ensure_schedules` (about 22:20): the hourly
  `agreements.tick` created for both practices, the rest updated. The worker
  ran it for both at 22:20:10, each `Processed`.
- Recorded in the runbook ("Observed at Release 51").
- **It carried** the three sections below: owner agreements (P15) with the
  fixes before merging; several owners, Exhibit A from Sleeps and tax numbers
  on the intake form; the demo walk's fixes. **Not P16**: `card-page-scripts`
  (`9cfef94`) was still on its branch (merged into `dev` on 2026-11-27: the
  section at the top).

### What changed for SkyRun when it went live

- Intake's Send to Track is in **test mode** (no setting yet means on): it
  checks everything and writes nothing to Track, until the practice owner or
  the Client owner turns it off in Form settings.
- The intake form asks for a tax number (EIN, SSN or ITIN, or by phone).
  Nobody sees full numbers until the practice owner or the Client owner
  ticks someone.
- `agreements 0002` gave the intake tick to everyone the old rule let in (on
  SkyRun: Jackie, Kendra, Michael and Bryan's Client owner account, by the
  P15 section's list). Not read back on production; People and permissions
  (`/permissions/c4e5ca2a-bee1-4b11-976b-838d63544de1`) shows it.
- Owner agreements stay off until switched on (item 2 below).

### Next, in order ("Releasing it" in the P15 section below)

1. Before a real owner gets an intake link: the one proof on SkyRun's real
   Track with a made-up number shaped like a Social Security number, on a ZZ
   TEST owner (test mode writes nothing, so it has to be off for this). And
   Form settings: an invite or reminder message someone edited may still say
   the form never asks for a Social Security number.
2. `python manage.py owner_agreements c4e5ca2a-bee1-4b11-976b-838d63544de1 on`
   in a production Railway shell.
3. Bryan: Owner agreements → Settings → "Who signs for the company" =
   Michael; People and permissions: a for Sandra, Jackie, Kendra, Michael,
   Bryan; b for Jackie.
4. Michael, signed in as himself, records his authorization (Jackie and
   Bryan). Acting as him is refused.
5. Tick "See full tax numbers" only for the people who file rental permits.
6. Later, apart from any release: Postmark and its DNS, then
   `OWNER_EMAIL_POSTMARK_TOKEN` on web and qcluster; the forms domain once
   chosen.
7. P16, by the 2026-11-27 section at the top.
## 2026-11-25: script controls on the card pages (P16), merged into `dev` on 2026-11-27

Why (Bryan): the card processor's PCI questionnaire asks whether the payment
page scripts are monitored and protected (PCI DSS 6.4.3 and 11.6.1); until
now nothing limited them. Branch `card-page-scripts`, cut from `dev` at
`4c7562f`, one commit after a green gate. Merged into `dev` and pushed
on 2026-11-27 (the section at the top); **not released.** Spec, with the plan and every default taken:
`docs/p16_card_page_scripts.md`. Inventory: `docs/card_page_scripts.md`. The
one-page record for Bryan's files: `docs/pci_card_page_scripts.md`.

- Every page of the app is served with an enforced policy allowing scripts
  only from ENHQ and the gateway's Collect.js address; the three bank pages add
  Plaid and never show a card form; moving between the two reloads the page.
- The daily check (13:00 UTC, production) and browsers' violation reports
  alert the platform owner (Notice and email). `card_pages approve` after every
  release (runbook R6b). The switch: `card_pages mode report-only`.
- Proved on the laptop sandbox: both forms, all five screens, a token each,
  nothing charged (`~/enhq-walks/card-page-scripts/`).
- Migrations `cardpages 0001` (four new tables), `crm 0064` (no SQL); applied
  to `execsnowhq_local` after the green gate. At release: those two, then
  `ensure_schedules`, then check the live headers, then the first approval
  (p16 "At release").

## 2026-11-24, night: the demo walk's fixes, merged into `dev`

Bryan walked round 3 on the demo with his real phone (two owners signing in
order, cancel and start again, the tax number's code): it passed. His fix
round was built on branch `owner-agreements-walk-fixes` (cut from `dev` at
`2b0e315`): `da32b66` (the fixes below) and `804b6b3` (the tax wording's third
sentence), each after a green gate (TZ=UTC). **Merged into `dev` at `804b6b3`
(a fast-forward) and pushed. Not released.** `intake 0004` is on the release
list (item 7 of "Releasing it" below).

1. "Your details" on a desktop screen (≥560px; the phone is unchanged, by
   measurement): Bedrooms/Bathrooms and Square footage/Sleeps line up label to
   label and box to box (a CSS subgrid); "Who owns the property?" has two
   200px cards, so "A company or trust" takes two lines; "Correct it" sits at
   the left. Screenshots: `~/enhq-walks/owner-agreements/15a`–`15c` (and `16a`–`16d`,
   the owner's form with no Track lists).
2. "How it's protected" on the tax number is Bryan's wording, word for word,
   its third sentence as he changed it that night: "Once it's saved to your
   owner account, our team sees only the last four digits." (Track's screens
   show staff only the last four, by his own knowledge of them.)
   `INTAKE_TAX_BACKUP_DAYS` is gone (nothing showed it any more); the 37 days
   are kept as a fact in p14.
3. Owner agreement, intake and code mail shows in the send log only with the
   matching tick (p15 "People and permissions", "The send log"); also in the
   Sending queue, Activity and the email history.
4. The demo visitor gate opens whole paths only: `/api/agreement` no longer
   lets `/api/agreements/...` through (nor `/api/me/profile`).
5. Track's lists on the owner's form: last good copy kept per list; with none,
   plain words and the owner's own words, flagged on the review (p14, "Track's
   lists on the owner's form"). Migration `intake 0004` (an event kind, no SQL),
   applied to `execsnowhq_local`; add it to the release (item 7 below).

The demo teardown script's line "the practice owner and Assistants see these"
(send log) stays true until this branch reaches the demo; after it, only the
practice owner sees them.

## 2026-11-24, later: several owners, Exhibit A from Sleeps, and tax numbers, merged into `dev`

Bryan's line-by-line read of the agreement (2026-11-24). Branch
`owner-agreements-2`, cut from `dev` at `685ffb9`: A `62c0ef1` (the
agreement: up to four owners in order, cancel with a reason and "Start a new
agreement from this one", the owner's page in two parts, Exhibit A from
Sleeps), B `0dac669` (tax numbers on the intake form), and `e29c3b2` (the
owner's page keeps each number on its label's line; the Send plan's line for
an existing owner while a tax number is held; place settings 1.5 × Sleeps up
to 10 and 2 × from 11, decided that day). B `0dac669` sits on A; its own
tests ran green on A too. **Merged into `dev` at `e29c3b2`
(a fast-forward), after a green gate, and pushed. Not released.** `main` and
production are untouched; the demo setup script was not run. Specs:
`docs/p15_owner_agreements.md` (A), `docs/p14_intake_forms.md`, "Tax numbers
on the form" (B). B on its own, gated green on plain `dev`, is the local
branch `tax-numbers-alone` (`4b5a445`), kept in case B ever has to go without A.

### Next, in order

1. Bryan reads the two refreshed sample PDFs (made from `e29c3b2`: owners
   Alex Sample and Taylor Sample, Sleeps 12, so Exhibit A shows the new rule:
   24 place settings, 120 pieces, 28 teaspoons, 24 of each glass, a set of 12
   place mats): `~/enhq-walks/owner-agreements/sample_signed_agreement.pdf`
   and `~/enhq-walks/owner-agreements/sample_owner_copy_awaiting.pdf`.
2. Bryan checks the demo deployed from `dev`: SUCCESS in
   `railway deployment list -p 792ddb0f-a2fb-45a0-9034-fafca1d4d81f -e production --service execs-now-hq`.
3. Bryan runs the demo setup script (in "Walking it on the demo", in the
   section below: unchanged, once).
4. Bryan walks this round on the demo with his real phone (below).
5. Before real owners: the one proof on SkyRun's real Track with a made-up
   SSN-shaped number on a ZZ TEST owner (not run). Exhibit A's place settings
   rule was decided 2026-11-24 (1.5 × Sleeps up to 10, 2 × from 11) and is in.
6. Then release: "Releasing it" in the section below, which now lists
   `agreements 0004` (item 1) and `intake 0003` and `crm 0063` (item 7).

### Walking this round on the demo

After the setup script, signed in as yourself (the practice owner):

1. **Two owners, in order.** Owner agreements → New owner: yourself as the
   owner, then "+ Add another owner" with a second name and email (the same
   email is allowed: the screen says "These owners share an email address.
   Each gets their own link."). Send by email. On your phone, open the first
   owner's link (or Copy the link): Fill in your details (Sleeps 6), Read the
   agreement (Exhibit A shows 12 place settings, 60 pieces, 16 teaspoons, a
   set of 6 place mats), sign, choose Later. The agreement's page now shows the
   second owner "Their turn"; their email goes to the demo's redirect, or use
   "Copy <name>'s link". Before that, the second owner's link only says who
   signs first. Open it: read, sign, a thank-you page, no onboarding. Then
   SkyRun's signature as before (the signer's private window). The final PDF
   has two owner blocks, each named; the signing record has "Owner 1 of 2"
   and "Owner 2 of 2".
2. **Cancel, and start again.** Another agreement with two owners; the first
   owner signs and chooses Now (the intake opens: enter a door code). On the
   agreement: Cancel this agreement, give a reason. The first owner's address
   gets "Your rental management agreement with … was withdrawn"; the second
   owner, who hadn't signed, gets nothing. Then "Start a new agreement from
   this one": a new draft with the same terms, owners and answers. Its intake
   is the same one, moved: its history says "Carried over to owner agreement
   #N", the door code is still saved, and Send to Track waits for the new
   agreement's countersignature.
3. **The tax number's code.** People and permissions (`/permissions/<company
   id>`): tick yourself "See full tax numbers", Save. As the owner, on an
   intake: Tax details → "My Social Security number or ITIN" → a made-up
   number (for example 123-45-6789), submit. On the review it shows "ending
   6789"; press Show full number. A code arrives at the demo's redirect address
   (below); enter it, and the number shows for 60 seconds, then is masked. The
   intake's history has the viewing, and you get the notice. Acting as
   someone, both steps are refused. The Send card's tick shows only with test
   mode off; on the demo, Track always refuses, so a real send there stops
   before any write and the number stays. Also try "I'd rather give it by
   phone": the review says the owner asked for a call.

### The demo's email (checked 2026-11-24, read only)

**The redirect is set:** `DEMO_MAIL_REDIRECT` on the demo's web service is an
`@gmail.com` address. `DEMO_MAIL_FROM` isn't set, so mail leaves from the
default, `demo@getexecutivesnow.com`. That is half of it: the demo sends only
through the demo practice's own Gmail connection sending as
`demo@getexecutivesnow.com`; without that connection it sends nothing, the
code included (and the code is never stored, so it can't be read back).

- **Check the variable:**
  `railway variables -p 792ddb0f-a2fb-45a0-9034-fafca1d4d81f -e production -s execs-now-hq --kv | grep DEMO_MAIL`
- **Check the connection:** on the demo, signed in as yourself, Settings →
  Email: Gmail connected, sending as `demo@getexecutivesnow.com`. If it isn't,
  "Connecting Gmail on the demo" in `docs/phase7_cutover_runbook.md` (step 5
  there is the proof: approve one touch in the Sending queue and look for it
  at the redirect).
- **Set or change the redirect:** Railway → project `execs-now-hq-demo` →
  service `execs-now-hq` → Variables → `DEMO_MAIL_REDIRECT` = one address (the
  demo redeploys), or
  `railway variables -p 792ddb0f-a2fb-45a0-9034-fafca1d4d81f -e production -s execs-now-hq --set "DEMO_MAIL_REDIRECT=<your address>"`.
  One exact address; the setting refuses to exist anywhere but the demo.

## 2026-11-24: owner agreements (P15), merged into `dev`

Built on Bryan's go of 2026-11-23 (answers, the approved change list, "Go").
Spec: `docs/p15_owner_agreements.md`. **Merged into `dev` at `d93346d`
(a fast-forward of `owner-agreements`, cut from `dev` at `9dcac4d`), after a
green gate, and pushed. Not released.** `main` and production are untouched;
the Release 50 record (`9dcac4d`) went up with it. Nothing is released without
Bryan.

### Next, in order

1. Bryan reads the two sample PDFs in detail:
   `~/enhq-walks/owner-agreements/sample_signed_agreement.pdf` and
   `~/enhq-walks/owner-agreements/sample_owner_copy_awaiting.pdf` (the test
   company is "Mountain Stays", so the brand name reads that way there).
2. Bryan checks the demo deployed from `dev`: SUCCESS in
   `railway deployment list -p 792ddb0f-a2fb-45a0-9034-fafca1d4d81f -e production --service execs-now-hq`.
3. Bryan runs the demo setup script ("Walking it on the demo" below).
4. Bryan walks it on the demo with his real phone (the drawing pad is not
   proven on a real phone yet).
5. Then release ("Releasing it" below: migrations `agreements` 0001–0003 and
   the others listed there, by the runbook).

### What it is

- SkyRun's new owners sign the Rental Management Agreement on one link, phone
  first; SkyRun countersigns (Michael, or someone he names under his standing
  authorization, recorded as applied by them); the owner's answers start the
  intake, prefilled; Send to Track waits for the countersignature.
- The words are the 2014 PDF's plus the approved change list, proven by a test
  against the PDF (all 53 finds applied, nothing else differs).
- One permissions screen (ticks: agreements, signed PDFs, intake). It replaced
  intake's "Manager or above" rule.
- Owner email: "ENHQ's own sender (testing)" (the start) or "our own domain"
  (Postmark; no account yet; no domain decided).
- Intake: King Sofa Sleeper 2 / Roll Away Bed 1; Water Softener and
  Landscaping to their own fields; the new-submission notice names the owner
  and the address; test mode (on to start); square footage → unit `area`;
  emergency contact → new owner's notes (task for an existing owner).

### Read-only line that ran (2026-11-23)

`sh scripts/track_definitions.sh <log>` (committed with this build): bed types
20 and 21, fields 199 and 200 (text), no square-footage or emergency field,
unit `area`, contract codes = the manager's percent, and the five people's
accounts (Bryan has two: FF and SkyRun FCC).

### Releasing it (when Bryan says "release")

1. It has **migrations**: the runbook's "Releasing a migration" sequence.
   `agreements 0001` (8 new tables), `agreements 0002` (data: ticks intake for
   everyone the old rule let in; adds rows only; on SkyRun that is Jackie,
   Kendra, Michael, Bryan's FCC account), `intake 0002` (one column with a
   default), `agreements 0003` (two columns with a default: the signed text,
   the authorization's recorder's name), `crm 0062` and `notify 0008` (no SQL),
   `agreements 0004` (2026-11-24, later: the co-owners table, columns with
   defaults, the signature constraint widened to one per owner, and a data
   step that only fills `all_signed_at` on agreements already signed; nothing
   is dropped). Then `ensure_schedules` (new hourly `agreements.tick`).
   Exhibit A's rules (`apps/agreements/exhibit_a.py`, one line each) were
   decided 2026-11-24: place settings 1.5 × Sleeps up to 10, 2 × from 11.
2. From the release, **intake's Send to Track is in test mode** (missing
   setting = on) until the practice owner or the Client owner turns it off in
   Form settings (nobody else can, and not while acting as someone).
3. `python manage.py owner_agreements c4e5ca2a-bee1-4b11-976b-838d63544de1 on`.
4. Bryan: Owner agreements → Settings → "Who signs for the company" = Michael;
   People and permissions: a for Sandra, Jackie, Kendra, Michael, Bryan; b for
   Jackie (c is already there from the migration).
5. Michael, signed in as himself, records his authorization (Jackie and
   Bryan). Acting as him is refused.
6. Later, apart from the release: Postmark sign-up and its DNS, then
   `OWNER_EMAIL_POSTMARK_TOKEN` on web and qcluster; the forms domain once
   chosen (p14 "Adding a domain", p15 "The form's address").
7. **Tax numbers on the intake form** (2026-11-24, its own commit; p14 "Tax
   numbers on the form"): migrations `intake 0003` (two new tables, the "See
   full tax numbers" tick and the one-time codes; the history's two new kinds
   need no SQL), `crm 0063` (a new Outbox producer, no SQL) and, from the walk's
   fixes, `intake 0004` (the history's `lists_missing` kind, no SQL). Nobody is
   ticked to see full numbers until the practice owner or the Client owner
   ticks someone. **Operating rule: tick "See full tax numbers" only for the
   people who file rental permits**, because the owner's wording promises it
   ("Only the few people who file your rental permit can view it"). **Before real owners use it:** one proof on SkyRun's real
   Track with a made-up number shaped like a Social Security number, on a ZZ
   TEST owner, to see what Track stores and shows (not run). And check
   SkyRun's Form settings: an invite or reminder message someone edited may
   still say the form never asks for a Social Security number (unedited
   defaults are updated by the code).

### Fixes before merging (Bryan, 2026-11-24), same branch

- Nothing that signs, authorizes or changes anything while acting as someone
  ("You're acting as [name]. Stop acting as them to do this.").
- The signing record names the signed-in account (applied by, signed
  personally by, the authorization's recorder), never the template's name.
- The two fingerprints explained on the record; the exact signed text kept and
  downloadable by people ticked for signed PDFs.
- People and permissions at `/permissions/<company id>`, whenever intake or
  agreements is on, showing only the columns for what is on.
- Test mode: only the practice owner and the Client owner change it; each
  change audited with from/to; the latest shown on Form settings.
- New tests: `tests/test_agreements_fixes.py`, `tests/test_agreements_ai_sweep.py`
  (no leak found), and more in `frontend/src/screens/Agreements.test.tsx`.
- Migration `agreements 0003` (two columns with defaults).
- Then (Bryan, 2026-11-24, later): intake's Send to Track and "Try the rest
  again", real and test, refused while acting as someone; the fingerprint
  sentences use the form's brand name, as the signing words do.

### Not proven

- Against SkyRun's real Track: `area` (its unit isn't in Track's reference;
  read a unit back after the first real send), the two new fields.
- Postmark end to end. A real phone's drawing pad.

### Walking it on the demo (`dev` is pushed; not run yet)

The demo deploys from `dev` and applies its own migrations at start; its Track
client always refuses, so no Track is involved. Wait for SUCCESS:
`railway deployment list -p 792ddb0f-a2fb-45a0-9034-fafca1d4d81f -e production --service execs-now-hq`.
Then, from the laptop (it switches intake **and** owner agreements on for the
first demo client company with a Client owner, makes that Client owner "Who
signs", ticks them, and prints a 20-minute sign-in link for them):

```sh
cd ~/projects/execs-now-hq
cat > /tmp/demo_agreements_setup.py <<'PY'
from django.conf import settings
from django.core.management import call_command
from apps.accounts.models import MagicLinkToken
from apps.agreements.models import Program, StaffAccess
from apps.crm.services import secrets as cipher
from apps.scorecard.models import TrackConnection
from apps.tenancy.models import Membership
from config import environment
assert environment.is_demo(), "Not the demo: stopping."
ff = (Membership.all_objects.select_related("tenant").filter(role="FF", revoked_at__isnull=True,
      user__email="bryan.baker@getexecutivesnow.com").order_by("created_at").first())
fcc = (Membership.all_objects.select_related("user", "client_company").filter(tenant=ff.tenant,
       role="FCC", revoked_at__isnull=True, client_company__deleted_at__isnull=True)
       .order_by("client_company__name").first())
company = fcc.client_company
TrackConnection.all_objects.get_or_create(tenant=ff.tenant, company=company, defaults={
    "domain": "demo-no-track.invalid", "key_ciphertext": cipher.encrypt("demo"),
    "secret_ciphertext": cipher.encrypt("demo"), "key_last4": "demo"})
call_command("intake_forms", str(company.pk), "on")
call_command("owner_agreements", str(company.pk), "on")
program = Program.all_objects.get(company=company)
program.signer = fcc.user
program.save()
StaffAccess.all_objects.update_or_create(tenant=ff.tenant, company=company, user=fcc.user,
    defaults={"agreements": True, "signed_pdfs": True, "intake": True})
_, raw = MagicLinkToken.issue(tenant=ff.tenant, user=fcc.user)
print("Company:", company.name, company.pk)
print("Signer (stands in for Michael):", fcc.user.full_name)
print("Sign in as the signer (20 minutes):", f"{settings.PUBLIC_BASE_URL.rstrip('/')}/auth/magic/{raw}")
PY
B=$(base64 -w0 < /tmp/demo_agreements_setup.py)
railway ssh -p 792ddb0f-a2fb-45a0-9034-fafca1d4d81f -e production -s execs-now-hq -- \
  sh -c "python manage.py shell -c \"\$(echo $B | base64 -d)\""
```

Walk: as yourself, Owner agreements → New owner → Copy the link → open it on
your phone, sign, choose Now. Open the printed sign-in link in a private window
(you are now the signer), record the authorization ticking yourself, then
apply SkyRun's signature from your own window. Don't use "act as" for the
signer: it is refused now. People and permissions is at
`/permissions/<company id>`. Demo email goes only to the demo's redirect, if
set. No worker in the demo: no reminders. Intake's Track lists are empty there.

## 2026-11-23: Release 50, and the intake read

### Release 50 is live

- **`main` at `e010c77`**, pushed with `dev` at 17:33:07 UTC.
- **No migration**, no `WAITING`, no new scheduled job.
- Worker, web and `mcp` were all SUCCESS by 17:34:39. `/healthz` 200, `mcp`
  `ok`, and the served bundle carries the new review-screen line.
- Recorded in the runbook ("Observed at Release 50").
- **It carried:**
  - Friday's fix round (`0ba527d`): sensitive values save as they're typed,
    and a send never starts without them.
  - The commit below.
- **Not yet seen on production:**
  - A real intake through the save-as-you-type fields.
  - The note on intakes #1 and #2's locked records. Each should now say the
    link takes effect on December 1, 2026.

### Released at 50 (`e010c77`)

One gate over everything that was waiting:

- **The link's start date, made plain** (Bryan's decision, 2026-11-23).
  - The default stays the owner's ready date.
  - The review screen says "Track shows the owner on the unit from this date."
    beside the start date, with "Start today" (the practice's date; the
    Contract Effective Date is left alone).
  - A link that starts after the send day says so on its send step and on
    the locked record.
  - Spec: `docs/p14_intake_forms.md`, "The start date is when Track shows the
    owner on the unit". No migration.
- `docs/handoff.md` (the 11-21 and 11-23 updates).
- `docs/phase7_cutover_runbook.md`: Release 49's record.
- `scripts/intake_inspect.py` and `.sh`: the read below.
- Tests: `tests/test_intake_inspect.py`, `tests/test_intake_link_date.py` and
  `frontend/src/screens/IntakeReview.test.tsx`.

### Next, in order

1. Bryan opens intake #1 on production. Its locked record should say the
   link takes effect on December 1, 2026.
2. Bryan deletes the test records below in Track, and tidies ENHQ.
3. Optional: confirm the cause in Track (owner 266 lists unit 222; owner 267
   lists nothing until December 1).
4. The Release 50 record (runbook and this handoff) is committed on `dev`
   after its own gate, and not pushed.

### The read (2026-11-23, Bryan's `!` line)

- `sh scripts/intake_inspect.sh <log>`, log in
  `~/intake_inspect_2026-11-23.log`. ENHQ: one read-only transaction,
  rolled back. Track: 14 GETs, no writes. It prints only ids, kinds, states,
  times and yes/no.
- **SkyRun has two intakes, both sent** (all times MST, Friday 2026-11-20):
  - **#1 (`bb8765b0`):** three runs. 11:48:25 stopped at `code:door` (no
    value). 15:03:45 stopped the same way. 15:05:38 succeeded at 15:05:40.
  - **#2 (`99c219a9`):** one run, 15:44:34 to 15:44:41, succeeded.
- **Both owner-to-unit links exist in Track**, each with
  `startDate=2026-12-01` and no end date:
  - #1: link 227 (owner 267, unit 223), created 15:05:39.
  - #2: link 228 (owner 268, unit 225), created 15:44:41.
- 2026-12-01 is each owner's ready date, which is the default start when
  the reviewer doesn't set one (`derive.staff_defaults`).
- Both owners are active, with `activeUnitCount=0`. Both units are inactive
  and not bookable.
- The codes started 2026-11-20, the practice's date, so the date fix holds.
- "Confirmed by Track: none" is expected on Release 49, which doesn't record
  `track.sent` (the fix round adds it). The `secrets_deleted` events show that
  Track confirmed each value.
- Unit 223 was changed in Track at 14:09 MST Friday, between ENHQ's runs, so
  not by ENHQ.

### Why Bryan saw owner and unit untied (Friday about 15:54 MST)

- **Not "not made yet", for either intake.** At 15:54, #1's link was 49
  minutes old and #2's was 13 minutes old.
- **The one difference seen is the start date.** Both links start on
  2026-12-01. The proof's link 226, which showed as tied, started the day it
  was made. Track's `activeUnitCount=0` on both owners fits a Track that
  shows only current ownerships.
- **Not proven:** Track's own screen wasn't read, and neither was owner 266's
  `activeUnitCount` for comparison. Bryan can settle it in Track: owner 266
  should list unit 222, and owner 267 should list nothing until December 1.
- **Decided (Bryan, 2026-11-23):** keep the owner's ready date as the
  default and make it plain, not move it to the send day. Built and
  committed: see "Committed on `dev`" above.

### Test records in SkyRun's Track (complete; replaces 11-21's item 6)

There's no API delete; Bryan deletes these by hand.

- **ZZ TEST (2026-11-19):** ownership 225, unit 221 (rooms 1502–1507, codes
  534–552), owner 265 / company 301, contacts 10919 and 10920.
- **ZZ TEST 2, the proof (2026-11-19):** ownership 226, unit 222 (rooms
  1508–1512, codes 553–554), owner 266 / company 302, contacts 10922 and
  10923.
- **Intake #1 (`bb8765b0`):** ownership 227, unit 223 (rooms 1513–1519,
  codes 555–556), owner 267 (active) / company 303, contact 10927.
- **Intake #2 (`99c219a9`):** ownership 228, unit 225 (rooms 1523–1528,
  codes 557–559), owner 268 (active) / company 304, contact 10931.
- **Not ENHQ's:** contact 10921. The gaps between our ids are not ENHQ's
  either: unit 224, contacts 10928–10930 and rooms 1520–1522. They're
  Bryan's only if Bryan also tested through Tally/Make that afternoon.

### Test records in ENHQ

- The two intakes' onboarding projects (#1 with 9 tasks, #2 with 12).
- #2's owner date, held for 2026-12-22 to 12-28. Cancel it before unit 225
  is deleted, so the hourly job stops looking for that unit.

## 2026-11-21: stopping until Monday

### Monday, in order

1. Gate and commit this handoff (see the note at the top).
2. Ask Bryan before pushing `dev`: it holds Friday's fix round, unpushed.
3. Write Release 49's runbook record (below: it isn't written yet).
4. Get Bryan's three checks on the owner-to-unit link (open issue below)
   and the Track ids of everything made since Friday's read.
5. Release the fix round only when Bryan says "release". Until then
   production still has the Save-button field and the old plan.

### 1. Friday's fix round: committed on `dev`, not pushed, not released

- **What was built** (from Bryan's first live test: intake #1 stopped at
  "Add the door code", because the code was typed, never saved, and the plan
  made the step anyway). The details are in `docs/p14_intake_forms.md`,
  "They save like every other answer".
  - Codes, the Tax ID and the Wi-Fi password save as they're typed and on
    leaving the field, showing "Saved securely". The Save button is gone.
  - Continue, Back, Edit, Submit and Send save anything typed first, and
    stay put if that fails (`frontend/src/forms/pending.ts`).
  - The plan lists every sensitive value the answers call for. A missing
    one blocks Send. It shows beside its question and in the "Sensitive
    values" card, with "enter it" or "there is none" (`staff.no_value`).
    The worker and the writer check again before any write.
  - A code step only for a code that is held. The closet and alarm
    questions now say whether there's a code; an old "yes" reads as "with
    a code".
  - A missing value "isn't in ENHQ" (never "no longer").
  - Values Track confirmed (`track.sent`), or whose step is done, count as
    done on a retry. The "Tax ID was chosen but none was entered" warning
    is gone.
- **Tests:** `tests/test_intake_sensitive.py` (fake Track),
  `tests/test_intake_browser.py` (Chrome via Playwright on a live server,
  both bundles built from the tree; needs the laptop's Chrome), and
  `frontend/src/forms/forms.test.tsx`.
- **Gate: green** on tree `f07c99a`. Backend 5547 passed, 3 skipped, 2
  xfailed; frontend 1570 passed; migration check clean.
- **Commit `0ba527d` on `dev`. Not pushed:** `dev` is one ahead of
  `origin/dev`. **Not released.** No migration. Nothing in it is unfinished.
- Not run against the real Track or on production.

### 2. Release 49 (2026-11-20): live; runbook record not written

- **`main` at `3837c62`.** It carried the intake forms build (`b7fc804`),
  the proof script's fixes (`a99d0cd`), the practice's dates (`5924daf`),
  and intake made SkyRun's alone (`3837c62`). The full gate passed: backend
  5530, frontend 1560.
- **Four migrations:** crm 0061, work 0016, intake 0001, notify 0007,
  applied by the runbook sequence.
  - Backup: Bryan's manual dump, `execsnowhq_prod_20261120_162702.sql.gz`
    (19.3 MB, 16:27:08 UTC).
  - Push 17:17:16 UTC. The worker waited at 17:18:27 on exactly those four,
    applied 17:18:45 to 17:18:58. Migrations current 17:19:01, worker
    running 17:19:07.
  - Web and mcp came up by themselves by 17:19:37. healthz 200.
- **`ensure_schedules` ran.** Bryan ran R5b himself (auto mode refused
  mine). Its output never reached me, but the worker log shows
  `intake.place_owner_dates` running hourly for both practices. I haven't
  seen `intake.purge` (daily at 3:00) in a log window.
- **Intake was switched on for SkyRun by command.** Bryan ran `manage.py
  intake_forms c4e5ca2a-bee1-4b11-976b-838d63544de1 on`. SkyRun's
  submissions since prove it's on.
- **The runbook's record ("Observed at Release 49") is not written yet**
  in `docs/phase7_cutover_runbook.md`. Write it from this section.
- **Still open from Release 49:** the hourly owner-dates job still places
  dates already held for a company that has been switched off.

### 3. Open issue, not yet diagnosed: owner and unit not tied together in Track

- **What Bryan saw:** in a live test, the owner and the unit did not show as
  tied together in Track. The proof's did (ownership 226).
- **Working guess:** the link was made with a future start date. The first
  test's step read "from 2026-12-01", while the proof used that day's date.
  - The default comes from `apps/intake/derive.py`, `staff_defaults`: the
    owner's ready date if they gave one, otherwise today. The Contract
    Effective Date follows it.
- **Bryan still owes three checks:**
  1. Which intake it was.
  2. Whether "Link the owner to the unit" has a check mark, and what date it
     shows.
  3. Whether the unit is listed on the owner's record in Track.
- **Candidates** (from production's web log, read 2026-11-21):
  - Intake #1 (`bb8765b0`) was sent again at 22:03:45 and 22:05:38 UTC on
    Friday, after my last read, with two values saved at 22:05.
  - A second intake (`99c219a9`) was sent at 22:44:34 UTC.
  - The logs don't show how these runs ended.
- **If confirmed, the planned fix:** default the start date to the day the
  intake is sent. Not built.

### 4. Still unproven live

- A block on a bookable but inactive unit (owner dates).
- The form's own domain on Railway.
- "Add another property" with the existing-owner path.
- Whether Track emails a newly created active owner. Intake #1's owner 267
  was created active.

### 5. Before the first real owner

- Check SkyRun's portal user levels. Anyone left at the default Manager
  level counts as a manager for intakes and sees "Owner intake".
- Choose the form's own address (`INTAKE_FORM_HOSTS` and the form's
  domain).
- Ask the GM when she makes new units bookable.
- Delete the Tally export from Downloads.
- Tally and Make stay on until a few real owners have gone through.

### 6. Test records in SkyRun's Track for Bryan to delete by hand

There's no API delete.

- **ZZ TEST, 2026-11-19:** unit 221 (rooms 1502–1507, codes 534–552),
  owner 265 and its owner company 301, contacts 10919 and 10920,
  ownership 225.
- **ZZ TEST 2, the production proof, 2026-11-19 18:30 MST:** unit 222
  (rooms 1508–1512, codes 553–554), owner 266 and company 302, contacts
  10922 and 10923, ownership 226.
- **Intake #1 (`bb8765b0`), 2026-11-20:**
  - Seen at Friday's read: contact 10927, owner 267 (active) and company
    303, contact 10927's link to it, unit 223 (inactive, not bookable),
    rooms 1513–1519. No codes or ownership then.
  - Its two later sends may have added codes and the ownership. Their ids
    are unknown.
- **Intake `99c219a9`, sent 2026-11-20 22:44 UTC:** whatever it made. Ids
  unknown.
- Contact 10921 isn't ours.
- **To get the unknown ids:** each intake's review screen lists its steps
  with Track ids. Or Bryan runs a read-only inspection as a `!` line.
  Friday's script was in the session scratchpad
  (`inv/inspect_intake.py`): it read only the newest submission, and may be
  gone after a reboot.

## 2026-11-20: intake forms are SkyRun's alone

- **Owner's decision:** intake forms are for SkyRun Park City only, not a
  feature offered to other ENHQ clients or practices.
- **Found before the change** (report only, then fixed): the company page
  showed every practice owner an "Owner intake forms" card with an "On for
  this company" switch on every client company, in any practice, the demo
  included (deployed from `dev` on 11-19; disabled there, as the demo refuses
  Track). The browser-notification choices listed "Owner intake forms" to
  every practice owner and every client user. A switched-off company's
  links still opened. The menu, routes, settings, website, feature lists and
  the AI connector never showed it.
- **Now:** no switch in the app; `manage.py intake_forms <company-id>
  on|off` in the Railway shell. The card, menu item and notification choice
  show only to people who run a company with it on, and only for that
  company. Switched off, the owner's links, pages and the form's domain
  answer "This page isn't here". Spec: `docs/p14_intake_forms.md`, "Who".
  Tests: `tests/test_intake_skyrun_only.py`, `CompanyDetail.test.tsx`.

## 2026-11-19, evening: intake forms (P14), on `dev`, not released

- **What:** SkyRun Park City's new-owner and property intake, written into
  SkyRun's Track. Spec as built: `docs/p14_intake_forms.md` (the Track write
  behaviour proven live is there, moved from session memory). Built on
  `intake-forms` from `dev` (`8b15831`), then fast-forwarded into `dev` and
  pushed after a green gate (so the demo has it). **Not released.**
- **Live Track work** (SkyRun's account, everything named ZZ TEST and left
  inactive):
  - The first write test was refused by Track's AWS firewall because of an
    @example.com email, not because of the key.
  - The full write test made unit 221 (rooms 1502–1507), owner 265 / company
    301, contacts 10919–10920, ownership 225 and codes 534–552. A live check
    then typed room 1506 as a half bath and added sofa-bed room 1507.
  - **The production proof ran at 18:30 MST** through the feature's own
    `plan` and `track_writer`: all 16 steps in 40 calls. It made unit 222
    (rooms 1508–1512, codes 553–554), owner 266 / company 302, contacts
    10922–10923 and ownership 226. Details and what is still unproven are in
    the spec, "Proof".
  - **Bryan deletes both sets in Track** (there's no API delete): units 221
    and 222, owners 265 and 266, contacts 10919, 10920, 10922 and 10923.
    Contact 10921 isn't ours. None of these units is bookable, and the hourly
    owner-dates job never touches them.
- **Dates fixed after the proof:** it started its ownership and codes on the
  20th, the server's UTC date. Intake now takes "today" in the practice's time
  zone everywhere; `tests/test_intake_dates.py` pins the clock to 18:30 MST.
- **Migrations:** `intake 0001`, `crm 0061_company_intake_forms`,
  `notify 0007_intake_notices` and `work 0016_intake_task_source`, all
  additive, applied on the laptop's `execsnowhq_local`.
- **What the release needs beyond a normal one:**
  - R1–R6 with these four migrations: R3's `WAITING` should list exactly
    these four.
  - **R5b**: `ensure_schedules`, for `intake.place_owner_dates` (hourly) and
    `intake.purge` (daily at 3:00).
  - After it: the owner switches SkyRun Park City on in the Railway shell,
    `python manage.py intake_forms <SkyRun's company id> on` (there is no
    switch in the app: SkyRun only, 2026-11-20); then Form settings: logo,
    icon, contact line and "Refresh from Track now".
  - Before anyone at SkyRun uses it: their portal users' levels, since the
    default Manager level counts as a manager for intakes.
  - **Don't run the proof line again after the release.** The deploy clears
    its progress file, so it would make a second ZZ TEST 2 set.
- **The owner's bundle** builds separately (`npm run build` now runs both;
  `vite.forms.config.ts` → `frontend/dist/forms/`, served at `/static/forms/`;
  the Dockerfile already builds and collects it).
- **A form's own domain** is optional for the release. It needs Railway, DNS
  and `INTAKE_FORM_HOSTS` (steps in the spec). Until then links use
  `app.getexecutivesnow.com/forms/<slug>/…` and the settings warn.
- **Other proof:** the full gate, the fake-Track run (new owner, existing
  owner, a failed step resumed, owner dates held then placed) and a browser
  walk. Screenshots are in `~/projects/execs-now-hq-walks/intake-2026-11-19/`
  (outside the repo).
- **Open:**
  - A block on a bookable but inactive unit is untested.
  - The amenity and custom-field values in Track haven't been read back.

## 2026-11-19: Release 48, priority, company order, connectors in setup

- **Release 48 is live:** `main` at `239e3a3`. One migration, `scorecard
  0019_kpi_priority` (additive), applied 01:14:57–15:01 by the runbook
  sequence; web and `mcp` came up by themselves; serving 01:15:41. Recorded
  in the runbook ("Observed at Release 48").
- **Company lists:** every picker and filter lists clients first, then other
  companies, each A–Z ignoring case, under "Clients" / "Other companies"
  where both show (`frontend/src/lib/companies.tsx`). Plans, SOPs and tool
  runs keep "Our practice" first. Left alone: the Companies table (its own
  sort headers) and the Dashboard's client cards (by overdue work).
- **Scorecard priority:** Top, Medium or Low per KPI (all Medium before); a
  page shows Top, then Medium, then Low under light headings when it has
  more than one, in the app and the portal. Ask Claude sits below the tiles.
  There is no "Focus filter" in the code; the brief named one.
- **Connectors in setup:** the KPI form's "The number comes from" opens that
  connector's settings in place (the tile's pop-ups drawn inline); a new KPI
  is added, then connected. Walked with a webhook; the other connectors'
  inline settings were not walked.
- **Seats:** a company becoming a client with no seat count gets 25;
  p4_billing.md §9 records the decision; charging for extra blocks not built.
- **AI apps:** `scorecard_readings` takes a page by id or name, or returns
  every page.
- **Open:** "spend" still guesses lower-is-better in sheet setup (not asked);
  the evening UTC-date test window (about ten tests, 17:00–24:00 Mountain)
  wants `timezone.localdate()` in those tests.

## 2026-11-18: Release 47, KPIs from a sheet

- **Release 47 is live:** `main` at `c9c71f8`. One migration, `scorecard
  0018_kpifeed_date_is` (additive), applied 02:23:47–51 by the runbook
  sequence; web and `mcp` deployed by hand (they had given up waiting while
  `WAITING` went unseen); serving 02:24:59. Recorded in the runbook
  ("Observed at Release 47").
- **Set up KPIs from a sheet** (`docs/p6_m5_kpi_scorecard.md`): on a
  company's scorecard card; a sheet's columns become KPIs at once, each with
  a Sheets feed on its own column, history loaded. The Sheets feed now knows
  a date is a period's first or last day (`KpiFeed.date_is`). Walked on a
  recorded sheet (the laptop has no Google connection): its **first real
  sheet is still to be done on production** ("Week ending" in A, 39 columns).
- **"Clear test payments"** asks reopen or void with no default; an invoice
  dated after its agreement's end is voided either way (INV-0005).
- **People (HRIS) part 2** is on branch `people-hris` (`932aa22`), not merged:
  `docs/p9_people_hris.md`, "Built 2026-11-17: the employee records".

## 2026-11-17, evening: Release 46, and INV-0005

- **Release 46 is live:** `main` at `5db7eff`, no migration (`docs/p4_billing.md`
  §14.11: auto-pay beside automatic billing is "for other invoices", Remove
  the card held through the end date, the schedule and the stop rule said,
  and the daily jobs keep practice time). Backup `execsnowhq_prod_20261117_200005`
  (the owner's run-now); pushed 20:01:44; worker, web and `mcp` SUCCESS
  20:03:06. R5b: `tenancy.keep_local_hours` created for both practices and 8
  daily jobs each moved back an hour (the 5:00, 7:00 and 9:00 jobs now 12:00,
  14:00 and 16:00 UTC). Recorded in the runbook ("Observed at Release 46").
- **The worker now says "real calls to the card processor on."** The owner set
  `NMI_LIVE_CALLS` on `qcluster` (its redeploy at 15:55 UTC): scheduled card
  jobs run from the next 9:00.
- **INV-0005 (read-only look, the owner's yes):** a $12.34 automatic-billing
  test for Acme, run now in Test Mode for December 1 and paid by a test; the
  end moved to December 10, then "Stop now". "Clear test payments" at 17:45 UTC
  was **sent with "reopen"**, the dialog's default then, so it reopened an
  invoice dated after the end; the owner voided it by hand at 17:46 ("Test").
  Fixed on `dev` (not released): the dialog has no default and Clear waits for
  a choice, and an invoice dated after its agreement's end is voided by
  clearing whichever choice is sent (`docs/p4_billing.md` §12). **INV-0003
  ($3.33, Acme) is still open** from the 2026-11-17 01:02 clear, also "reopen".

## 2026-11-17: Release 45, automatic recurring billing

- **Release 45 is live:** `main` at `fb4b4d3`. Two migrations, applied by the
  runbook sequence: backup `execsnowhq_prod_20261117_035420` (the owner's
  run-now); pushed 03:55:30; applied 03:57:09–29, both `OK`; web serving about
  2 min 16 s after the push. Worker and `mcp` up too. Recorded in the runbook
  ("Observed at Release 45"). On start the worker printed "real calls to the
  card processor OFF" and web "on": the INV-0004 cause, seen by the services
  themselves.
- Spec as built: `docs/p4_billing.md` §14. Migrations `billing
  0014_automatic_billing` (additive) and `notify 0006_payments_notices`
  (choices only), applied on the laptop's `execsnowhq_local` after a green
  gate.
- **What skipped INV-0004 on 2026-11-16:** `NMI_LIVE_CALLS` is true on web
  and not on the worker (`qcluster`) in production. **Waiting on the owner:**
  set `NMI_LIVE_CALLS=true` on `qcluster` in Railway (it redeploys the
  worker). Until then nothing is charged by schedule (auto-pay, automatic
  billing, subscriptions, lookups, the read-back). After this release,
  Practices and Settings → Billing say so in red, and the platform owner gets
  a Notice and an email once a day. Before setting it, look at what the
  worker's first 7:00 and 9:00 runs would charge across practices: every
  practice subscription left open since the 1st, and any invoice due under
  auto-pay.
- **Auto-pay never passes over an invoice silently** now: the reason goes on
  the invoice's history and the practice owner is told. A card saved in Test
  Mode is never charged once the processor is live.
- **Automatic billing:** "Bill automatically" beside "You send each invoice";
  monthly on days 1 to 28 (the 1st and 15th in one); the client owner agrees
  in the portal with a card; invoices made and emailed by themselves (3 days
  before, by default) at 5:00 and charged at 9:00 on the date; Stop with
  notice to the end of the next month; the owner can end it earlier or stop
  now; price changes from the first date at least 7 days out; "Run the next
  billing now" only in Test Mode.
- **Proved:** the tests (§14.9) and NMI's sandbox in headless Chrome
  (`nmi_token_proof.py --automatic` and `--run-now`).
- **Demo:** Acme Fasteners has one active recurring invoice billed
  automatically on the 1st and 15th, and one with notice given.
- **On release:** no new scheduled job; the start scripts now set
  `APP_SERVICE` (web, worker) and run `manage.py report_service`. Nothing was
  set in Railway; `NMI_LIVE_CALLS` on `qcluster` is the owner's separate step
  above, still waiting.

## 2026-11-16, later: no card fee on invoices (a decision; no code)

- **Decided by Bryan and the processor, 2026-11-16:**
  - no card fee line or fee option on invoices;
  - any card fee is discussed with the client beforehand and put in the
    price, so **an invoice stays one amount**.
- **Dropped:** the card-fee build. That is the fee line, two totals,
  credit/debit detection and the surcharge field. §1.5's C rows stay as
  findings only.
- **Still planned:** bank account (ACH) payments, with the payer choosing card
  or bank for the same total.
  - The processor is setting up a **separate ACH merchant ID**.
  - Nothing is built.
  - Open: how that merchant ID reaches the app (its own keys, or a second
    processor on the same gateway account), and how a return is reported.
- Recorded in `docs/p4_billing.md` §13, with a line at its top and a note on
  §1.5.

## 2026-11-16: Release 44, refunds and Test Mode

- **Release 44 is live:** `main` at `b679800`. Two migrations, applied by the
  runbook sequence: backup `execsnowhq_prod_20261116_183119` (the owner's
  run-now); pushed 18:32:03; applied 18:34:14–26, both `OK`; web serving about
  2 min 26 s after the push. Worker and `mcp` up too. Recorded in the runbook
  ("Observed at Release 44").
- **What it carried.** Spec as built: `docs/p4_billing.md` §11
  (void and refund from the app) and §12 (knowing when the processor is in
  Test Mode). Migrations `billing 0013_refunds_and_test_mode` and `finance
  0018_refunds_and_test_mode`, additive; applied on the laptop's
  `execsnowhq_local` after a green gate.
- **Proved on NMI's sandbox in headless Chrome:** `nmi_token_proof.py
  --refunds` (pay, cancel unsettled, pay again, $2.00 refund, the rest with the
  invoice voided, the read-back flags none, a portal-made refund recorded with
  one click) and `--test-mode` (banner, test payment and refund out of the
  books, a test card, then back in live mode: Clear test payments).
- **On release:** no new scheduled job; nothing to set in Railway. Refunds and
  voids go while card payments are paused.
- **Open, production only:** what secure.vaultixpay.com's `test_mode_status`
  answers for the live key (the read-only line is in §12); a settled sale's
  refund and a live void, at the first real one.
- **Still not arrived:** the two HRIS prompts (part 1, security foundation;
  part 2, records and checklists).

## 2026-11-14, evening: Release 43, SOP sections and the card form's words

- **Release 43 is live:** `main` at `88a84a5`. One migration,
  `sops 0002_sop_layout_and_training`, applied by the runbook sequence:
  - backup `execsnowhq_prod_20261114_222411` (the owner's run-now);
  - pushed 22:25:53;
  - applied 22:28:03–11, `OK`;
  - web serving about 2 min 24 s after the push.

  Worker and `mcp` are up too. Recorded in the runbook ("Observed at
  Release 43"). The migration's one write numbers existing SOPs (OPS-01 …)
  in its new column; the owner's "release" approved it. The numbers it gave
  production's SOPs were not read (a production shell read waits on the
  owner's ask).
- **It carried:**
  - SOPs in eleven sections, a brain dump, training material per SOP and a
    per-SOP Notebook pack; an accepted process map lands on its SOP at once;
    the four Operations tools improved (`b50cea0`, `docs/p10_sop_studio.md`);
  - the card form's words (`88a84a5`, `docs/p4_billing.md`, "2026-11-14:
    "Field is empty""): each Collect.js box says what it needs beside it,
    in plain words, once left or after Pay; Collect.js's own text is never
    shown; the banner is only for real failures; Pay works again at once
    instead of after Collect.js's 15 s hold;
  - bank payments and card fees proved on NMI's sandbox, and the Apple Pay
    console error quieted (`2da72ff`, `docs/p4_billing.md` §1.5);
  - two tests and the demo seed no longer depend on the hour or the weekday
    (`24743a0`).
- **On release:** nothing to set in Railway, and no new scheduled job.
- **Open:**
  - NMI's Payment Component (the sandbox and NMI's own host) keeps its own
    messages beside each box; it gives no way to change the words.
  - The card form on the live Vaultix host was not opened in a browser.
  - The two HRIS prompts (part 1, security foundation; part 2, records and
    checklists) have not reached a session yet.

## 2026-11-14: Release 42, the Operations Command Center's engines

- **Release 42 is live:** `main` at `d403a92`. Eighteen additive migrations,
  applied by the runbook sequence:
  - backup `execsnowhq_prod_20261113_235448` (the owner's run-now);
  - pushed 00:00:08;
  - applied 00:01:52–02:13, all `OK`;
  - web serving about 2 min 12 s after the push.

  Worker and `mcp` are up too. Recorded in the runbook ("Observed at
  Release 42").
- **It carried:**
  - the plans engine (P11, `docs/p11_plans_engine.md`), with This week's
    team line and teammates' sprint tasks behind a per-client switch, on by
    default;
  - the worksheet engine (P12): four Operations tools and the tool builder;
  - the connector rails (P13): a webhook, any MCP server or any API feeding a
    KPI, with webhook limits per sender and per address;
  - the SOP studio (P10, `docs/p10_sop_studio.md`), with the media key
    (Gemini) off until a practice enters one;
  - the card form fix (`docs/p4_billing.md` §1.4, 2026-11-13): Collect.js
    refused our script tag's `data-collect-js`; a form that can't load now
    tells the payer and gives the practice owner a Notice;
  - the New bonus plan form fix.
- **On release:** nothing to set in Railway, and no new scheduled job.
  `NMI_SANDBOX_CARD_FORM_HOST` is for laptop proofs only and refused elsewhere.
- **Card payments stay paused.** After Resume, the first live pay page on
  `secure.vaultixpay.com` is the first proof that Vaultix accepts the live
  public key and draws the fields; a token and a sale there are proved only
  by the first real payment.
- **Not yet exercised in production:** an SOP, a brainstorm, a tool run, a
  connector feeding a KPI, a plan.

## 2026-11-13, later: the plans engine (P11), built on `dev` (released at 42)

- **Spec as built:** `docs/p11_plans_engine.md`.
  - One plan per company and one for the practice, in five horizons.
  - Draft from sources and Break this down, on the Deep tier with the price
    shown first, into a tray.
  - Close the week, month or quarter, with the summary in the weekly digest
    drafts.
  - The portal by level, and This week.
  - Home's week at a glance.
  - Two MCP tools.
- **Migrations, additive:** `plans 0001`, `crm 0058` (`company.fiscal_year_start`)
  and `centers 0003` (choices only).
- **Also in it:** the New bonus plan form fix (`bd14886`).
- **For Bryan:** the choices list at the end of the spec.

## 2026-11-13: Release 41, the SkyRun bonus

- **Release 41 is live:** `main` at `4065f35`. One additive migration,
  `scorecard 0015`, applied by the runbook sequence:
  - backup `execsnowhq_prod_20261113_021843`;
  - pushed 02:20:05;
  - applied 02:23:10–15;
  - web serving about 3.5 minutes after the push.

  Worker and `mcp` are up too. Recorded in the runbook ("Observed at
  Release 41").
- **It carried:**
  - the SkyRun bonus: per-unit pay, teams on a plan, and "Total reviews (all
    time)" (detail in the next section);
  - P9 and this handoff's state.
- **On release:** nothing to set in Railway.
- **For SkyRun's plan:** the reviews KPI it pays on should read the open
  month ("Also read the current period as it goes"), so the month's count
  shows while it runs. A Sum KPI has that off by default.
- **Not yet exercised in production:** a per-unit plan or a team plan.

## 2026-11-12, late: where things stand

- **Release 40 is live.** The detail is in the next section.
- **Card payments are paused.** The platform owner turned on "Pause card
  payments" (`billing 0012`). It stays on until the processor confirms the
  settings for its own host. This replaces Release 40's "card payments
  carried on unchanged".
- **The Operations Command Center is on for the Executives Now practice.**
- **SkyRun's Google reviews feed is live**, so the 2026-11-05 note that the
  reviews connection shows "not approved" in production is out of date.
- **The build order:**
  1. **the SkyRun bonus**, built on `dev` (below);
  2. **the rest of the Operations Command Center:** the SOP studio, the plans
     engine, the worksheet engine with four tools and the tool builder, and
     the connector rails;
  3. **People, with the HRIS** (P9, below);
  4. **Technology**.
- **The SkyRun bonus is built, and released at Release 41** (spec as built:
  `docs/p6_m5_kpi_scorecard.md`, "Per-unit pay and teams on a plan").
  - Bonus plans gain **per-unit pay**: a fixed amount per unit of a company
    KPI's reading for the period, either to each person in full or as one
    pool split evenly.
  - Their people can be **whole teams, people one by one, or both**.
  - The Google reviews feed gains **"Total reviews (all time)"**.
  - Migration `scorecard 0015`, additive, applied on the laptop and, at
    Release 41, in production.
  - The demo seeds Stark Tool & Die's "Five-star review bonus" (reseeded
    2026-11-13).
- **P9, the People Command Center with an HRIS, was decided on November 12;
  it is not built.** Spec: `docs/p9_people_hris.md`.
  - The record and who sees it, offer letters through the app's e-signature,
    what is never stored, onboarding and offboarding, security, the state
    rules library, the six rated areas, pulse surveys and the price.
  - It ends with four questions to settle before the build.
- **Microsoft: the app registration is still open.** It needs a business
  directory.
- **Backlog:** the MCP contact search should also match discipline and
  specialties.

## 2026-11-12: Release 40, Command Centers

- **Release 40 is live**: `main` at `057400d`, five additive migrations
  applied by the runbook sequence (backup `execsnowhq_prod_20261112_214918`,
  push 21:51:18, applied 21:53:38–47), web serving about 2 min 35 s after
  the push; worker, `mcp` and `enhq-site` up too. Recorded in the runbook
  ("Observed at Release 40").
- **Also in it:** the demo's fixes. A demo copy's thread never names one of
  Summit's mailboxes, and the reseed lets go of old ones (`83a5797`). The
  demo's Command Center is findable: Operations second in the menu, the
  template's Command Center start first, what was started listed on the
  company page, and the three library KPIs with targets and thirteen weeks of
  readings (`057400d`). The demo was reseeded after it and checked by read-only
  queries. The seven checks were walked in headless Chrome on a scratch
  database, not on the live demo.
- **Not yet exercised in production:** the catalog's rows (seeded by
  `centers 0002`, applied `OK`; a read of them was not run), and turning a
  Command Center on for a paying practice.

### What Release 40 carried

- **Built** (spec as built: `docs/p8_command_centers.md`):
  - the catalog of eight, with Settings → Command Centers' switch ($50 each,
    capped at $150, the platform owner's practice free, the demo refusing);
  - the Operations Command Center: a plain-words session template, the KPI
    library (every practice's base, plus Operations' list), six playbooks
    started from a company's page, an SOP, weekly note and quarterly review
    (Word), recommended feeds first, three AI actions as MCP prompts;
  - the practice library, recording while a Command Center is on;
  - the site's "Command Centers".
- **Payments** (`0942b46`): the gateway's host is configurable
  (`NMI_API_HOST`, default `secure.nmi.com`), Collect.js serves the
  white-label host, and the platform owner has a "Pause card payments" switch
  (`billing 0012`). Production refuses every card call only when real calls
  are off (`NMI_LIVE_CALLS` false) or the switch is on. Neither holds, so
  card payments carried on unchanged through the release.
- **Migrations, additive:** `billing 0012` (the hold), `centers 0001` and
  `0002` (the catalog and its add-on rows), `scorecard 0014`, `work 0013`
  (a choice only).
- **On release:** nothing to set in Railway. The demo seed turns Operations on.

## 2026-11-10: Release 39, AI apps over MCP

- **Release 39 is live**: `main` at `757ff1d`, six additive migrations
  applied by the runbook sequence (backup `execsnowhq_prod_20261110_154850`,
  push 15:50:31, applied 15:52:57–15:53:07), everything serving in about 3.5
  minutes. Recorded in the runbook ("Observed at Release 39").
- **The `mcp` services exist** in production (`mcp.getexecutivesnow.com`) and
  the demo (`mcp-demo.getexecutivesnow.com`), DNS in place at GoDaddy; both
  answer `/healthz` and the unsigned 401 with their resource metadata. Their
  variables are references to web's; a new web variable must be added to
  `mcp` too. Ids in the runbook and `railway/README.md`.
- **The site says so:** stop 8 of "How a practice runs on it", "Works with
  your AI"; a line in "Every plan includes"; an FAQ entry. Notes and tasks
  an AI app adds are described as marked, not as waiting for approval: they
  have no approval queue.
- **Not yet exercised:** a real Claude connection to production, and the
  ChatGPT steps.

### What Release 39 carried

- **Built** (spec as built: `docs/p7_mcp.md`):
  - the MCP server AI apps connect to, with OAuth 2.1 sign-in served by the app;
  - "Connected AI apps" on Profile;
  - Settings → AI ("AI usage" renamed) with "AI apps" and "Actions" (where
    each AI action runs, on which tier);
  - the platform tier table in the Practices area;
  - "Do this in your AI" on the in-app AI buttons;
  - the site's privacy and terms paragraphs on connected AI apps.
- **Migrations, additive, applied on the laptop:** `aiconnect 0001` (with
  the three tiers), `tenancy 0024`, `work 0012`,
  `strategy 0021`, `notes 0005`, `scorecard 0013` (the last two choices only).
- **The `mcp` service** (`railway/mcp.json`) waits like the worker; the
  sequence's R6a checks it.
- **Changed every practice's models at release:** AI actions moved off the
  single `claude-opus-5` onto the tiers. Fast is Haiku 5.5, Standard Sonnet
  5.5, Deep Opus 5.5.
- **Mail stays out of AI apps** (Google's Limited Use terms): no tool returns
  anything read from Gmail or Microsoft 365. See `docs/p7_mcp.md`.
- **Open:** the ChatGPT steps, not yet tried against ChatGPT.

## 2026-11-10: Release 38, the Website leads pipeline

- **Release 38 is live**: `main` at `6ffc959`, **one migration**
  (`crm 0057_pipeline_kind_website`, choices only, no SQL), applied by the
  runbook; **no new scheduled job**. Runbook, "Observed at Release 38".
- **The site service deploys from `main` on its watch path** (`/site/**`):
  the release's push built `enhq-site` by itself. No more `railway up` for a
  released site change; a site change on `dev` reaches production at the
  next release (or by `railway up` from the repo root, as before, when it
  cannot wait).
- **The approved privacy and terms pages are on `main`** too (`65354a8`).
- **Open for Bryan:** in production, click "Add the Website leads pipeline"
  in Settings → Stage rules; until then website leads land in Sales.
  Confirm where his own 2026-11-09 request went (the read-only block given
  that evening).

- **Bryan's own demo request, ~23:56 UTC**: the site forwarded it, the app
  answered 201. Which contact it became could not be read from here
  (production reads are the owner's); the "Website lead" notice on Home
  links to it. Until this change a lead went to Sales' "Initial Contact
  Made", whose column shows its first 100 cards by last name.
- **Website leads**, a third pipeline: New, Contacted, Demo access given,
  Call booked, Converted (`won`), Not a fit (`lost`). New practices get it
  from the seed; an existing one adds it with one click in Settings → Stage
  rules (`POST /api/pipelines/website-leads/`, practice owner only). A
  website lead lands in New (a sales position is kept beside it); without
  the pipeline, Sales as before. Converted puts the contact in Sales' entry
  stage, with its rules, and makes no client. Three starter rules. One
  migration, `crm 0057_pipeline_kind_website`, choices only (no SQL).
- Each lead received or dropped by the hidden field is now one log line in
  web's deploy log, by id only. The site's server answers a malformed
  address with 404, not 500.

## 2026-11-09: Release 37, the marketing site

- **Release 37 is live**: `main` at `9397d7d`, **three migrations**
  (`accounts 0006_rate_count`, `crm 0056`, `notes 0004`; additive, the last
  two choices only), applied by the runbook; **no new scheduled job**.
  Runbook, "Observed at Release 37".
- **In it**, besides the Release 36 notes above:
  - the parallel gate (`6ef2c60`) and the brand files (`40b96b3`);
  - the product's own interface on the logo palette (`#0D2C54`, `#E87722`);
    practice-branded surfaces unchanged. Orange buttons carry navy text
    (4.7:1) with a lighter hover (5.5:1);
  - **a client user's sign-in lands on Our work** (`/work`). Before, every
    sign-in ended on `/`, which showed a client the staff Contacts screen
    and four refused requests; reproduced with a real magic link;
  - three small fixes: Home names a digest's cadence, and two dropped spaces
    (Settings → Email, Digests); the Branding tab preview's mark is 16×16;
  - **the marketing site** (`site/`, Astro, Railway service `enhq-site`;
    `site/README.md`), with Bryan's review applied: new pricing (Micro
    practice $199, Team $299, `site/src/data/pricing.ts`), Microsoft 365 and
    Google Workspace both shown as available now, a "Capture the meeting"
    stop, **no changelog anywhere**, one site address
    (`site/src/site-url.mjs`, `https://www.execsnowhq.com`);
  - **`POST /api/public/leads`**: the demo form, forwarded by the site's
    server, makes a prospect in the Executives Now practice with a note, a
    Notice and a "Website reply" draft for approval.
- **Since closed:**
  - `SITE_LEAD_TOKEN` was set by the owner the same evening: the site's
    forward of Bryan's request at 23:56 UTC was answered 201.
  - **The site's watch path** was `site/**`, and Railway skipped this
    release's site deployment. Set to `/site/**`; proved at Release 38.
- **Privacy and terms are approved** (Bryan, 2026-11-09): `LEGAL_DRAFT` is
  false, no draft notice, both indexed and in the sitemap, "Effective
  November 9, 2026". Live by `railway up` on 2026-11-09; on `main` at
  Release 38.
- **Open:**
  - `www.execsnowhq.com` answers (CNAME to `hu8tx0t5.up.railway.app`,
    `/healthz` 200 on 2026-11-09).
  - Azure/Entra app registration, still on Bryan's side.

## 2026-11-05, late: where things stand

- **Releases 32 to 36 are live**:
  - bank feeds on Plaid, for the practice (Release 32) and for Personal
    finance (Release 36);
  - the Google reviews feed (Release 35);
  - the Track, HubSpot and Besty editor fixes (Releases 33 and 34).

  The sections below have the detail of each.
- **Plaid is on the production trial plan.** `PLAID_CLIENT_ID`, `PLAID_SECRET`
  and `PLAID_ENVIRONMENT` are set on both web (`execs-now-hq`) and
  `qcluster`.
  - Bryan has real banks connected on both sides, the practice and Personal
    finance; on the practice side it is US Bank.
  - **An FNBO card could not be connected; the cause is not yet known.**
- **Google Business Profile API access**:
  - The first application was rejected because the website did not match.
  - It was resubmitted on 2026-11-05 as **case 7-5687000041618**; Google says
    7 to 10 business days.
  - `business.manage` is now on the OAuth consent screen.
  - Bryan is a Manager on the client's Business Profile, under Bryan's
    Executives Now address.
  - **Until the quota turns on**, the reviews connection shows "not approved"
    on production. That is expected; the connection is kept.
- **The gate now runs in parallel** (`6ef2c60`). The backend runs on six
  workers (pytest-xdist, `--dist loadfile`), with the frontend checks
  alongside.
  - It takes about 12 to 20 minutes, against about 34 for the old serial
    gate.
  - `GATE_SERIAL=1 scripts/gate.sh` runs it the old way, one step at a time.
- **Brand assets for Execs NOW HQ are on `dev` (`40b96b3`), not yet released.**
  `docs/brand/README.md` lists the files; `docs/brand/contact-sheet.png`
  shows all of them. They are used in four places:
  - the tab icons and the web manifest;
  - the sign-in page's header, only when no practice is named;
  - the Practices area's header;
  - platform mail's header.
- **Next small task:** move the platform interface's tokens to the logo
  palette (`#0D2C54`, `#E87722`, in place of `#0A3A65` and `#F58220`). Leave
  practice-branded surfaces alone.
- **Teller was dropped**: it has no self-serve sign-up. Plaid is the only
  bank provider.
- **Open on Bryan's side:**
  - **Azure/Entra:** the app registration (for Microsoft 365 mail, Sign in
    with Microsoft, OneDrive notes and Microsoft calendars).
  - **The website plan:**
    - `execsnowhq.com` is registered at GoDaddy.
    - The product site and the rebuilt consulting site are to be built on
      Astro, as Railway services.
    - The direction and pricing decisions are pending.
  - **Google verification:**
    - It needs three pages on the site (`docs/google_verification.md`).
    - The app uses three restricted scopes, which means a CASA security
      assessment.
    - As the interim for beta reconnects, move the External OAuth client to
      "In production".

## 2026-11-05, later: Release 36, personal bank feeds

- **Release 36 is live**: `main` at `2099487`, **two migrations**
  (`personal 0007`, `finance 0017`, additive), applied by the runbook; **no
  new scheduled job**. Runbook, "Observed at Release 36".
- **Bank feeds on the personal side** (`docs/p6_bank_feeds.md`, "Personal
  finance"): connected from Personal → Import, mapped to household accounts
  only, lines into the owner's ledger with none of the practice's rules and
  nothing in the books; listed under "Personal" in Settings → Finance; the
  count covers both sides. Six choices taken as the simplest reading, listed
  in the doc for the owner.
- **Demo:** the reseed right after the push ran on the old code (its deploy
  was blocked by the reseed itself); redeployed 18:00:26 UTC. **A further
  reseed is needed** for Aspen Credit Union to show (summary
  `"connections": 2`).

## 2026-11-05: Release 35, Google reviews

- **Release 35 is live**: `main` at `e595d62`, **one migration,
  `scorecard 0012_google_reviews`** (additive), applied by the runbook;
  **no new scheduled job**. Runbook, "Observed at Release 35".
- **The Google reviews feed** (`docs/google_reviews_feed.md`): a company's
  Google Business Profile card (owner connects through the existing OAuth
  client, `business.manage` asked for on its own consent), a read-only Google
  reviews card, and six measures a KPI can be fed from. Read nightly on
  `scorecard.read_feeds`.
- **Waiting on Google before it works for a real client**: `business.manage`
  added to the OAuth consent screen (`docs/google_verification.md`), and the
  Business Profile API access request approved for the project. Until then the
  card shows "Google hasn't approved this app's access…" and keeps the
  connection.
- **The demo** (reseeded by the owner 2026-11-05): Stark Tool & Die, Long
  Island, 4.30 from 38 reviews; a "Reputation" page with Google rating (12
  readings) and New Google reviews (13).

## 2026-11-04, night: Release 34, the HubSpot and Besty editors

- **Release 34 is live**: `main` at `d0c3a0d`, **no migrations, no new
  scheduled job**. Runbook, "Observed at Release 34".
- The HubSpot and Besty feed editors get their menus with the KPI's own data,
  as Track's does since Release 33; Besty's upsell types and reply groupings
  too. One shared line (`ConnectionRead`) shows a spinner while owners,
  stages, the team or properties are read, and a plain error beside the list
  when the read fails or the server caught a refusal, in all three editors.
  Tested with a fake slow-then-failing connection in headless Chrome.

## 2026-11-04, evening: Release 33, the Track editor

- **Release 33 is live**: `main` at `9e7b67e`, **no migrations, no new
  scheduled job**. Runbook, "Observed at Release 33".
- **The Track feed editor** (SkyRun Park City): its measure list came only
  with Track's properties and people, which paged through every work order
  and took minutes; until then the list held only its headings. The menu now
  comes with the feed, the people are read from two pages of work orders, and
  a spinner or a plain error shows while Track is read. **Not yet seen on
  SkyRun's own scorecard.** HubSpot and Besty build their menus the same way
  (not changed).
- **Bank feeds, settled**: the ten choices answered (nine accepted; pending
  lines now stay out of the P&L, the forecast's lines and the CPA downloads).
- The Accounts table fits at 1366; the unsubscribe-header test's clock is
  frozen; the demo test checks a client owner's portal Invoices list.
- **Google verification** was reviewed (no changes): the live /hq page is
  nearly empty, the privacy policy says the app "does not read other email"
  (mail filing contradicts it) and omits Calendar and Sheets, and the bare
  domain's /hq pages are 404 (use www). Steps for Bryan were given in chat.

## 2026-11-04: Release 32, bank feeds on Plaid

- **Release 32 is live**: `main` at `5d003bc`, migrations `finance 0016` and
  `notify 0003` (additive) applied in the waiting worker, all OK; **no new
  scheduled job**. Runbook, "Observed at Release 32". The Railway CLI had come
  unlinked; name the project with `-p 8f0dc06d-… -e production`.
- **Bank feeds, version one** (`docs/p6_bank_feeds.md`): Settings → Finance →
  Bank connections and Finance → Import, Plaid behind a provider interface,
  nightly sync inside the daily Finance job, Check now once an hour, the
  SYNC_UPDATES_AVAILABLE and item webhooks at `/webhooks/plaid` (verified),
  Reconnect, Disconnect, balances into the forecast and Reconcile.
  `scripts/plaid_proof.py` passed on the sandbox.
- **Hidden in production until** `PLAID_CLIENT_ID`, `PLAID_SECRET` and
  `PLAID_ENVIRONMENT=production` are set in Railway, and the webhook
  `https://app.getexecutivesnow.com/webhooks/plaid` is entered in Plaid's
  dashboard. **Not yet seen with a real bank or a real webhook.**
- **The demo was reseeded** on `5d003bc` by Bryan: Front Range Bank, two
  accounts fed, five lines, two pending.
- **Open for Bryan:** the ten "Choices made" in the spec; next, client-company
  connections and the $0.50 charge beyond five.
- `test_marketing_carries_the_one_click_unsubscribe_headers` failed one gate
  run on a second boundary (a signed link's timestamp); it passes alone.

## 2026-10-31: Release 31, letterhead and masked tokens

- **Release 31 is live**: `main` at `762c0c6`, **no migrations, no new
  scheduled job**. Runbook, "Observed at Release 31", has the five failed
  deployments of the first attempt; the cause looked like Railway's but was
  never shown.
- **The letterhead** (`docs/p6_esign.md`, "The letterhead"): template
  documents and every signature page wear the strategy map PDF's letterhead,
  on every page; uploads stay as uploaded apart from the signature page. Real
  PDFs were rendered and looked at. **Not yet seen on a production document.**
  Documents already made keep the PDF they were made with.
- **Signing tokens are masked** in production's access log, seen there with
  wrong tokens only. Lines from before Release 31 still hold whole links.
- **The demo was reseeded** on `762c0c6`, so Summit's own data was reset;
  `summit-demo` holds Sheinhardt's proposal and Pied Piper's letter on the
  letterhead. Visitors' copies were left alone and have no documents.
- **The demo seed's Scorecard digest**: from Friday to Sunday Michael's
  digest had no Scorecard section, because Friday's digest was newer than the
  last closed week, which failed `tests/test_demo_seed.py` on those days. The
  seed now leaves that week as news.
- **The gate now takes about 25 minutes**; the backend suite alone took
  22 min 29 s.

## 2026-10-29, night: Release 30, the signing page's PDF

- **Release 30 is live**: `main` at `a0427c9`, **no migrations, no new
  scheduled job**; web came up by itself about a minute after the push.
  Runbook, "Observed at Release 30".
- **The fix**: on production the signing page's PDF frame showed Chrome's
  broken-document icon, signed out and in incognito. The PDF was served
  (200, 12.6 KB, `application/pdf`, inline, read from the log), but with the
  site-wide `X-Frame-Options: DENY`, so Chrome would not show it even in our
  own page's frame. `/api/sign/<token>/pdf` now sends `SAMEORIGIN`; the page
  itself keeps `DENY`. A test fetches the framed PDF signed out with the
  token; headless Chrome at 1366 and 390 showed a real PDF in the frame and
  from "Open the document full size". **Not yet seen on production with a
  live link.**
- **The backup grew from 5.4 MB to 8.4 MB** (18:06 to 23:28 UTC), compared
  table by table from the two dumps: mail filing on the Executives Now
  mailbox, still storing its 30 days (`email_message` +200 rows, about 12.6
  of the 12.8 MB uncompressed growth; `email_attachment` +253;
  `email_thread` +128). Everything else is a few rows: the document
  templates and the one document, three more stage rules, two pipeline
  stages fewer.
- **On `dev`, not yet released**: signing tokens are masked in the logs
  (`config/log_masking.py`): the access log's path, query and Referer, and a
  server error's line, show `<token>`. Production's log before it holds whole
  links from the 21:23 UTC requests; they die with their document (signed,
  declined, voided or expired).
- **E-signature version two** in `docs/p6_esign.md` now includes proposals and
  engagement letters on the practice's letterhead, as the strategy map PDF is.

## 2026-10-29, late: where things stand

- **Releases 28 and 29 are live**: several mailboxes per practice with the
  Mail tab, and e-signature version one (Release 30, just above, fixed its
  PDF frame).
- **Still to exercise on production**, with a real account:
  - a real signature request sent through Gmail, signed by a signer on a
    phone, then countersigned (tested end to end only with fakes);
  - the Mail tab on contact and company pages now that mail filing is
    switched on for the Executives Now mailbox.
- **Bryan's own pipeline** (Executives Now) now runs Strategy Call Given →
  Proposal Given (by "is sent a document") → Closed Won (by "signs a
  document"), with the Welcome letter rule on entering Closed Won. That
  supersedes "Executives Now has none of them yet" in the Release 29 section
  below.
- **Open items:**
  - Azure/Entra: the app registration for Microsoft 365 mail, Sign in with
    Microsoft, OneDrive notes and Microsoft calendars;
  - Google verification (`docs/google_verification.md`);
  - spec first, nothing built: the discipline module; shared clients with
    referral fees; introduction suggestions; e-signature version two
    (several signers, and creating the invoice on signing); the balance
    sheet.

## 2026-10-29, evening: Release 29, e-signature

- **Release 29 is live**: `main` at `b67563e`, three additive migrations
  (`esign 0001`: the `document_template`, `document` and `document_signature`
  tables; `crm 0055`: the stage rule's document template, and its stage
  check widened for the two document triggers; `notify 0002`: a notice kind,
  no SQL) applied by the runbook in the waiting worker, all OK; **no new
  scheduled job** (expiry and the 7-day reminder run in the existing daily
  stage-rules job); web came up by itself; push to worker running 2 min 41 s.
  Runbook, "Observed at Release 29". `dev` is ahead of `main` only by this
  write-up.
- **E-signature, version one** (`826e0f9`, `docs/p6_esign.md`): Settings →
  Documents (Proposal and Engagement letter built in, `{Scope}` `{Fee}`
  `{Term}` `{StartDate}`, Restore); a Documents card on every company page
  (template or uploaded PDF, preview, signer and From, into the Outbox with a
  `{SignLink}` chip made at delivery and never stored); the public signing
  page `/sign/<token>` (the PDF, the versioned ESIGN consent line, typed in
  Dancing Script or drawn, Decline with a reason; one-use expiring links; the
  PDF's SHA-256 checked before signing; a signature page appended);
  countersigning on the card, the final PDF emailed to both; the portal's
  Documents list; notices and push on viewed, signed, declined and
  countersign needed; stage-rule action "Send a document for signature" and
  triggers "is sent a document" and "signs a document" (forward only).
- **Default rules for new practices and the demo** (`b67563e`): sent → Proposal
  Given, signed → Closed Won, and entering Closed Won drafts the **Welcome
  letter** (its terms from the signed document, `{Goals}` from the company)
  into the Outbox for approval. Executives Now has none of them yet; all three
  are in the stage rules' examples. The demo was reseeded on the e-signature
  code: Jack Donaghy's proposal waits to be signed ("Open the signing page",
  demo only), and Pied Piper's engagement letter is complete.
- **Not yet exercised on production**: a real signature request through
  Gmail, and a real signer on a phone. Tested end to end with fakes.
- **The backup grew from 4.3 MB to 5.4 MB that afternoon** (14:34 to 18:06
  UTC). The owner's explanation: mail filing ("File mail with contacts and
  companies") was switched on for the Executives Now mailbox, which stored
  the last 30 days of matching mail. Expected, not a problem.
- **Also**: contact merges move a document's signer; the Outbox preview test
  pins the signing clock (it failed once when a second ticked mid-test).

## 2026-10-29: Release 28, several mailboxes and three UI fixes

- **Release 28 is live**: `main` at `c8cd614`, one additive migration
  (`crm 0054_mailboxes`: the `mailbox` table and five nullable columns)
  applied by the runbook in the waiting worker, OK; **no new scheduled job**
  (mailbox polling and filing run in the existing inbound poll); web came up
  by itself; push to worker running 2 min 1 s. Runbook, "Observed at
  Release 28". `dev` is ahead of `main` only by this write-up.
- **It also released what was on `dev` after Release 27** (`08b8b31`, no
  migrations): the starter "My practice" scorecard for new practices, the
  Meeting view's 30-second cycle, and the strategy PDF's optional Scorecard
  section (see the section below for each).
- **Several mailboxes per practice** (`b2117aa`, `docs/mailboxes.md`): a
  practice connects its owner's own mailbox, a shared address such as info@,
  or a client's mailbox it runs, each with its own send-as, dev allow-list
  and reply polling (Microsoft ones once Entra is configured). Every send
  has a From choice: the Outbox item's, then the thread's mailbox, the
  company's "Mail about this company goes from", the sender's own address
  where their settings ask, their default mailbox, then the practice alias.
  A disconnected mailbox refuses to send and stops polling, and is never
  silently replaced. Every contact and company page has a **Mail** tab
  (owners and associates; assistants for assigned clients; clients never)
  with reply-in-place through the thread's mailbox; an assistant's reply
  becomes an Outbox draft. "File mail with contacts and companies" is off
  per mailbox until turned on; when on, only mail matching a contact or a
  company's domain is stored, and nothing else, not even as unmatched.
  Existing practices send exactly as before, their one connection becoming
  their one mailbox the first time it is needed. **Proven only with fakes**:
  a second mailbox's real Google or Microsoft consent, live filing, and
  Graph listing; nobody has connected a second mailbox on production yet.
- **Three UI fixes** (`c8cd614`): the strategy session's agenda rail wraps a
  long step label onto a second line, its minutes right-aligned on the first
  (the rail is the only place a step label sits beside its minutes); the
  Tasks toolbar is two rows, search (growing), a joined Mine / My team /
  Everyone and a joined Board / List on the first, the dropdowns
  left-aligned on the second (Goals unchanged); and the PDF card says when
  no accepted move names a KPI, so the Scorecard section would stay out, and
  how to name one. The demo's seed was unchanged: Dunder Mifflin's review
  already links two moves, and the demo seed test now checks its PDF lists
  both KPIs once the section is on. A headless Chrome layout test covers the
  rail and the toolbar at 1366 and 390.

## 2026-10-28 and 29: Releases 26 and 27, the scorecard's feeds, targets and Besty

- **Release 27 is live**: `main` at `f798d93`, one additive migration
  (`scorecard 0011`, the two Besty tables) applied by the runbook in the
  waiting worker, OK; no new scheduled job (Besty feeds run in the existing
  feed job); web came up by itself; push to worker running 1 min 45 s.
  Runbook, "Observed at Release 27". `dev` is ahead of `main` by this
  write-up and the four small items below.
- **Release 26 is live** before it: `main` at `606e0aa`, three additive
  migrations (`scorecard 0008`–`0010`) applied by the runbook in the waiting
  worker, all OK; no new scheduled job; web came up by itself; push to
  worker running 4 min 51 s. Runbook, "Observed at Release 26".
- **The Besty feed** (`f798d93`, M5 part 6, `docs/besty_feed.md`): a
  company's Besty connection on its company page (token encrypted on that
  company's row, Test connection = initialize and the tool list), and a KPI
  feed "Besty" with ops tasks (open, overdue, completed, days to close, work
  time; by team member or total), upsell revenue and count by type, guest
  response time (everyone, people, autopilot, or one team member), reviews
  and average rating, owner messages and owners contacted per team member,
  and calls answered. Daily on the worker; the open period read as it goes;
  Besty's long answers come as Parquet files, so every measure asks Besty to
  count and add up instead, and nothing beyond readings is stored. **No
  company is connected on production yet**; a live token answers "Connected:
  124 read-only tools."
- **On `dev` since, not released** (no migrations): a new practice starts
  with a "My practice" scorecard of six KPIs on "From this app" (new leads,
  proposals given, won, invoices overdue, cash on hand, tasks overdue; no
  targets; `practice.make_starter`, called by provisioning; existing
  practices are left alone); the Meeting view's "Cycle pages" turns every
  30 seconds (it was 20); the strategy PDF has a sixth toggle, "the
  Scorecard section", listing the KPIs the accepted moves point at with
  their latest reading and status, read as the practice owner reads that
  company's scorecard (a per-person KPI as its total), on page three and in
  the Word copy; a new KPI's Behind band was already 10 on every path, now
  pinned by a test. The leftover "Contoso (check)" practice is deleted from
  the laptop (`execsnowhq_local`), with its one sign-in.
- **Feeds read the open period so far** (`fdaa764`): Sheet, Track, HubSpot
  and app feeds each have "Also read the current period as it goes", on by
  default for a Last or Average KPI and off for a Sum. The open period gets
  a provisional reading, replaced at each refresh, marked "so far" on tiles
  and grids and never prompting the missing-reading reminder; after the
  close `feeds.finalise` (in `scorecard.read_feeds`) makes the last value
  final. A number typed by hand still wins. The tile's front shows the open
  period; Details lists the closed ones below it. **On production this
  turns on for existing Last and Average feeds at their next refresh.**
- **A new cadence re-fits readings** (`readings.refit`): each reading lands
  in the period holding its date (a quarter-end date in that quarter),
  readings sharing a period combine by the KPI's roll-up, history moves with
  them, hand wins. A source KPI's cadence change offers to move its computed
  KPIs in the same save. The computed picker lists KPIs on the form's
  cadence; the Window dropdown offers all six windows.
- **Live targets, operands, helpers** (`ec73e31`): a target can be typed,
  per month, or live from another KPI's latest reading, a column or cell of
  the KPI's own sheet, or a Track or HubSpot field (`refs.py`,
  `KpiFeedValue`); the tile, Details and status bands use it, and a reader
  who can't see the source KPI doesn't get the target. A computed KPI's
  operands can be a KPI, the KPI's own target, or a feed column, cell or
  field. "Helper: not shown as a tile" keeps a KPI off the board. Progress
  tiles read "102 of 108 · 94%". The demo's example is Hooli Field
  Services' "Homeowner contacts" page (fictional, at the owner's choice).
- **Sheet feed by row** (`606e0aa`): a third layout, "By row (a column per
  period)": click the dates row and the numbers row, same preview; month
  names, quarter labels (2-digit years too) and "Oct '24" parse,
  parentheses are negative, "$1,101,321" parses, percentages go into
  Percent KPIs. A feed writes as far back as the sheet goes; January 2025 is
  only the period pickers' floor.
- **Only a real sheet can confirm:** a by-row feed on a live finance sheet,
  and a live target read from a real sheet column. Unchanged from Release
  25: the Microsoft 365 checks and the calendar checks. R1's listing worked
  again this time (gcloud signed in).

## 2026-10-27, late: Release 25, and where things stand

- **Release 25 is live**: `main` at `e25ba88`, eight migrations applied by
  the runbook in the waiting worker, all OK (`accounts 0005`, `tenancy
  0022`–`0023`, `crm 0052`–`0053`, `calendars 0001`, `meetings`
  `0009`–`0010`; additive or no-op); R5b created `calendars.sync` for both
  practices; web came up by itself; push to worker running 2 min 17 s. R1 was
  read from the backup service's log, gcloud's sign-in having expired.
  Runbook, "Observed at Release 25".
- **On production now, since Release 23:**
  - *Release 24:* the HubSpot feed (M5 part 5), the M5 ties into the rest of
    the app, the polish (figures as said, banners at phone width, one-email
    introductions, the platform's NMI read-back) and browser notifications
    with the Notices list.
  - *Release 25:* Microsoft 365 as a practice's mail transport; Sign in with
    Microsoft and meeting notes from OneDrive; the calendar (Home's "Today
    and tomorrow", a company's Meetings, Add to calendar, the stage rule's
    calendar event); practice sign-in straight to Google's account chooser
    with the address optional and remembered; and the four small things:
    one-click unsubscribe fixed (the `List-Unsubscribe` header was being
    folded into encoded-words, on Gmail's path too), "@" name suggestions in
    comment boxes, readings proposed from meeting notes, and the mail switch
    waiting for an empty Outbox.
- **Production's configuration:** the **VAPID keys and the Google
  `calendar.events` scope are already on production** (owner, 2026-10-27),
  so browser notifications and Google calendars can be used there.
  **Microsoft 365 is not yet**: mail, Sign in with Microsoft, OneDrive notes
  and Microsoft calendars all wait on the Entra app registration
  (`MICROSOFT_CLIENT_ID`, `MICROSOFT_CLIENT_SECRET`; delegated `Mail.*` per
  `docs/m365_transport.md` §9, `Files.Read`, `Calendars.ReadWrite`,
  `User.Read`); unset, each screen says it isn't set up.
- **The demo fixes**, all on the demo since its 10/27 evening reseed: the
  demo refuses calendar connections, disconnects and reads for every
  practice, and never shows its seeded connection as anyone's (a Disconnect
  there had removed the seeded meetings); calendar matching counts a client
  with portal access as a client (the Acme check-in and review prep had
  matched nothing); Acme Fasteners has a small scorecard, and its weekly
  operations review proposes last week's scrap rate in the meeting queue.
- **Only a real account can confirm:** the Microsoft side, `docs/m365_
  transport.md` §10; the calendar, `docs/calendar.md` (11 points); a
  reading proposed from a real meeting's notes (Claude's extraction is
  untested against live notes); Gmail and Outlook showing one-click
  unsubscribe on a real marketing send.
- **Housekeeping:** `gcloud auth login` on the laptop, so the next R1 can
  use the listing as written. The laptop's `execsnowhq_local` keeps an
  archived "Contoso (check)" practice from the OneDrive check.

## 2026-10-27, late night: one-click unsubscribe, @ suggestions, readings from meetings (released at Release 25)

- **List-Unsubscribe** goes out on one line, as given: Python had folded a
  long one-click URL into encoded-words, which Gmail and Outlook do not read,
  so neither showed one-click unsubscribe. Both transports send the same
  MIME (`transport.MAIL_POLICY`); tests read the raw header as sent.
- **"@" suggestions** in a comment box on a task, project or goal (a report's
  goals included): only the people a mention would tell, for the
  visibility being written (`/api/comments/mentionable/`).
- **Readings from meetings** (`docs/p6_m5_kpi_scorecard.md`, last section):
  `meetings 0010`, no-op. The demo's Acme operations review proposes last
  week's scrap rate; Acme now has a small scorecard.
- **The mail switch waits for an empty Outbox**, refusing with the count, on
  Settings → Email and in the Practices area.

## 2026-10-27, night: the demo's calendar, and straight-to-Google sign-in (released at Release 25)

- **The demo's calendar** is never shown as connected, and Disconnect and
  reading are refused there for every practice (a read or a disconnect had
  removed the seeded meetings). The seed's connection carries no address.
- **Practice sign-in goes straight to Google's account chooser** (no
  "Sign In Via Google, Continue" page): `/accounts/google/start` starts
  allauth's flow itself; `LOGIN_URL` is that start. The address is optional
  (a login hint only) and the last one used is remembered in the browser. A
  practice outside the Workspace still needs its address the first time,
  since the address picks its Google client.
- **Calendar matching**: a client with portal access is matched as a client.

## 2026-10-27, evening: Calendar (released at Release 25)

- **Calendar** (`docs/calendar.md`; migrations `calendars 0001`, four
  tables, `crm 0053`, one column, `tenancy 0023`, no-op; all additive). One
  calendar per team member, Google or Microsoft by the practice's provider;
  Home's "Today and tomorrow"; a company's Meetings; Add to calendar on a
  dated task and a follow-up's next step; the stage rule "Offer a calendar
  event", asked on the board's move. Event bodies are never read; attendee
  addresses only match. **New schedule `calendars.sync`** (every 15 minutes):
  R5b at the release. **Needs** `calendar.events` on both Google OAuth
  clients (and the Calendar API enabled) and `Calendars.ReadWrite` on the
  Entra registration.

## 2026-10-27, later: Sign in with Microsoft, and OneDrive notes (released at Release 25)

- **Sign in with Microsoft** (`accounts 0005`, additive: two columns on
  `app_user` binding the work account) for staff of a practice on Microsoft
  365: invite-only like Google's, an address believed only on a verified
  domain of the signer's own directory, one work account per user. The
  sign-in page shows the second button where it applies. **The Practices
  area now sets "Mail and sign-in"** per practice, so a Microsoft-only owner
  can sign in from day one. Spec §9, "Sign in with Microsoft and OneDrive
  notes, as built".
- **Meeting notes from OneDrive** (`meetings 0009`, additive: `provider` on
  `drive_watch` and `meeting_source_file`): the same pipeline through a
  `OneDriveClient`; a folder picker on the meeting queue; Loop, Word, text and
  `.vtt` read. **Needs `Files.Read`** on the app registration. §10 items
  15–23 are what only a real tenant can confirm.

## 2026-10-27: Release 24, and Microsoft 365 mail (mail released at Release 25)

- **Release 24 is live**: `main` at `778a72e`, seven additive migrations
  applied by the runbook in the waiting worker, all OK (`scorecard 0007`,
  `crm 0050`–`0051`, `work 0011`, `strategy 0020`, `billing 0011`,
  `notify 0001`); no new scheduled job, so no R5b; web came up by itself;
  push to worker running 2 min 30 s. It carried the HubSpot feed, the M5
  ties, the polish and browser notifications below. Production had no
  VAPID keys at the time; **they are set now** (owner, 2026-10-27). Runbook, "Observed at Release 24".
- **Microsoft 365 as a practice's mail transport** (migrations `tenancy
  0022`, `crm 0052`, additive: `tenant.mail_provider`, the
  `microsoft_connection` table, a `graph_conversation_id` column on
  `email_thread` and `unmatched_inbound`; on `dev`, not released). Built to
  `docs/m365_transport.md` §§2–5 and 7, as built in its new §9, with every
  assumption only a real Microsoft 365 tenant can confirm in §10. **One
  transport a practice**, switched by the practice owner on Settings →
  Email ("Mail goes through"); switching deletes nothing. Gmail's path is
  unchanged (`tests/test_microsoft_transport.py`, last section). Not built:
  OneDrive notes (§6), Sign in with Microsoft (D1). **Needs the Entra app
  registration** (`MICROSOFT_CLIENT_ID`, `MICROSOFT_CLIENT_SECRET`;
  `.env.example`) before anyone can connect; unset, the screen says
  Microsoft 365 isn't set up. **Found, not fixed:** `transport.build_mime`
  folds a long `List-Unsubscribe` into RFC 2047 encoded-words, so the header
  every marketing email carries may not be read as one by Gmail or Outlook
  (the one-click unsubscribe button). It is Gmail's path too, so it waits for
  the owner's word. *(Fixed in Release 25, at the owner's word.)*

## 2026-10-26: Release 23, and M5 part 5 (M5 part 5 released at Release 24)

- **Release 23 is live**: `main` at `32479ca`, nine additive migrations
  applied by the runbook in the waiting worker, all OK (`billing 0010`,
  `crm 0045`–`0049`, `scorecard 0004`–`0006`); the three new jobs made by
  `ensure_schedules`; web came up by itself; push to worker running 4 min
  20 s. It carried everything from stage rules part 2 to the phone top bar
  below. Runbook, "Observed at Release 23".
- **M5 part 5, the HubSpot feed (migration `scorecard 0007`, additive: two
  tables, `hubspot_connection` and `kpi_hubspot_feed`; on `dev`, not
  released).** Spec, "Part 5 as built", has the arithmetic and what is
  unverified against a live HubSpot account. No new schedule: it rides the
  hourly `scorecard.read_feeds`, once a day per measure. **One feed a KPI is
  now kept in one place** (`feeds.stop_other_feeds`): before, setting a
  sheet or a Track measure left a "From this app" feed running beside it.
- **M5 ties (migrations `crm 0050`, `work 0011`, `strategy 0020`, additive:
  one nullable column each, `kpi_id`; on `dev`, not released).** Spec, "The
  ties as built". A goal's KPI on its card and in the portal, the scorecard
  grouped by component, a map row's KPI carried to its goal, the digest's
  Scorecard section, "Make a task" and the nudge after three periods Off
  track, and Claude's "Explain this scorecard" and "Draft the weekly note".
  The demo seed links "Deliver the next day" to On-time delivery, has
  Overtime Off track the last three weeks, and drafts Michael Scott's weekly
  digest after the scorecard, so its Scorecard section shows on Digests.

## 2026-10-26, later: polish, and browser notifications (released at Release 24)

- **Polish.** A goal's figures read as said ("54% → 90%", "$1,200", "1,250.5";
  `apps/work/figures.py` and `lib/figures.ts`; the API keeps its decimals),
  and the sheet preview shows readings by the KPI's kind. A banner's words
  are one body, so a link in its sentence no longer breaks into fragments at
  phone width (every banner; the acting bar keeps its sentence and button).
  The demo seeds Dunder Mifflin's quarterly review, whose map names
  Overtime and On-time delivery. **An introduction can be one email to both**
  (the Introduce form's "Send it as"; library template "Introduction, one
  email to both"): the outbox carries a second recipient (`crm 0051`), and
  every check is made per address: the dev allow-list (real only when both
  are listed), unsubscribes (either stops it), and the demo, which sends only
  to its redirect and whose Gmail transport refuses a second address.
  **The platform's NMI read-back** (`billing 0011`): the practice owner's own
  practice's daily `read_back_nmi` also reads the platform account; a refund,
  void or chargeback of a subscription charge lands on that practice's row
  against its subscription invoice, a "sub-" action matching none on the
  platform owner's practice; both in the Practices area with Mark as seen,
  never in a practice's own list.
- **Browser notifications** (`apps/notify`, `notify 0001`: `notice`,
  `push_subscription`, `push_preference`). **The Notices list (the bell in
  the top bar, practice and portal) is the source of truth**: a stage rule's
  notice, a reading waiting on someone, a message on work shared with the
  client (the practice's to the client's people who see it; a client's to
  the practice people on the work, else the owner and assigned associates),
  and a mention ("@Full Name", or "@First" when one person has it, told only
  to someone who can see the comment). Profile, "Notify me in the browser":
  one Web Push subscription per browser, only to a browser push service's
  own address; every kind a switch; pushed at once after commit (the demo has
  no worker), never on a demo visitor's copy, never while acting. **New
  dependency `pywebpush==1.14.1`** (with `http_ece`, `py-vapid`, `six`):
  1.14 is the last on `requests` rather than `aiohttp`. **Needs VAPID keys per
  environment** (`manage.py make_vapid_keys`; `.env.example`); unset, Profile
  says it isn't set up and the Notices list works regardless. The laptop's
  `.env` has its own pair. "@" name suggestions came in Release 25. **The
  VAPID keys are on production** (owner, 2026-10-27).

## 2026-10-24: catch-up reach, and M5 part 3 (released at Release 23)

- **Catch-up reach (`a9c4e94`).** The May 2026 limit seen on production was
  not reproduced: production's bundle is `dev`'s, and locally a monthly KPI's
  From reached November 2024. The pickers now reach back to the earlier of
  two years and January 2025, the table has Earlier and Later, and the
  single-period dropdown groups its weeks by month. Bryan to say whether
  production still stops at May 2026 after the next release.
- **M5 part 3, the Google Sheet feed (migration `scorecard 0004`, additive:
  one table, `kpi_feed`).** `sheets.py` (reading a grid), `feeds.py` (the
  connection, preview, run, notices), `views_feeds.py` (routes under
  `/api/scorecard/feeds/`). Spec, "Part 3 as built", has the choices. **At
  the release:** the migration by the runbook, then R5b (`ensure_schedules`:
  one new job, `scorecard.read_feeds`). **Before anyone uses it:** the scope
  `https://www.googleapis.com/auth/spreadsheets.readonly` added to both OAuth
  clients' consent screens (Internal and External), then "Reconnect Google"
  on a scorecard tile.
- **Stage rules, part 2 (pipeline plan of 10/20; migration `crm 0045`,
  additive: two tables, `stage_rule_firing` and `pipeline_notice`; new
  columns on `stage_automation` and `contact_pipeline_position`; and
  `stage_automation.to_stage_id` loses NOT NULL, because won and lost rules
  have no stage).** Settings → Stage rules is one card per stage: rename,
  reorder, add, remove (refused while it holds contacts), and the stage's
  rules; won and lost are the pipeline's own card. Triggers: enters (from
  any or a named stage), sat N days with no activity (`crm.stage_rules_daily`
  at 7:00, once per stay), won, lost. Actions: a task (merge fields, due in N
  days, for the contact's owner, the practice owner or a named member), a
  draft email, a move, referral touches at a cadence, a notice (Home, and one
  email a day). Loop guard: a rule's move runs the next stage's rules but not
  their moves. `apps/crm/services/stage_rules.py` holds it all;
  `stage_entered_at` and `last_activity_at` are kept by `change_stage` and by
  signals on email, notes, meetings and finished tasks (older positions fall
  back to their last move into the stage, so there is no backfill). The
  starter rules are one-click examples on the screen, found by the seeded
  stage codes; **the plan of 10/20 was not in the repo, so the examples are
  proposed afresh** (listed in `stage_rules.EXAMPLES`). At the release:
  `crm 0045` by the runbook, then R5b (`crm.stage_rules_daily` is new).
- **Pipeline part 3, a stage's follow-up (migration `crm 0046`, additive:
  four tables).** `apps/crm/services/follow_ups.py`. A stage carries one
  follow-up of two or three steps (library template, N days after the one
  before was sent); the move asks "Start the <stage> follow-up?" (No first),
  and a rule action starts it without asking. Each step is drafted once
  (`follow_up_run_step` unique pair) on its day by `crm.stage_rules_daily`,
  into the Outbox for approval (producer `follow_up`, marketing). It stops on
  an inbound email, a move, an unsubscribe, a step expired or refused, or
  Stop on the contact's page, withdrawing a waiting draft. Starters: Proposal
  Given (3, 7 days) and New Partner (5, 20), each adding two templates to
  the library. No new schedule.
- **P4 §4, the NMI read-back (migration `billing 0010`, additive: `nmi_event`).**
  See the billing spec §4, "As built". New daily job `billing.read_back_nmi`:
  R5b at the release.
- **R3, outbound introductions, and R3b's specialties (migration `crm 0047`,
  additive: columns on `contact` and `referral`).** `apps/crm/services/
  introductions.py`, routes `/api/introductions/`. An introduction is an
  outbound `referral` row (referrer = the partner, prospect = the other
  contact, on the referral pipeline) with date, note, who made it and the
  outcome the practice sets (no reply, met, became a client, not a fit). It
  drafts the library's new "Introduction" template (merge fields `{OtherName}`,
  `{OtherCompany}`, `{OtherDiscipline}`, `{OtherSpecialties}`, `{IntroNote}`)
  **to each of the two, as two drafts**: one email with both on it needs the
  send path to carry a second recipient past its guards (dev allowlist, demo
  redirect, each person's unsubscribes), which it does not yet. The template is
  seeded into a practice's library the first time it is wanted. Specialties:
  a discipline (fractional CMO, CFO, COO, CHRO, other) and free-text phrases,
  suggested from those used; Contacts filters by both and the search box finds
  them. Activity: introductions, outcomes, specialty changes, follow-ups.
- **M5 part 4, the Track PMS feed (migration `scorecard 0005`, additive: two
  tables).** Spec, "Part 4 as built", has the arithmetic and the list of what
  is unverified against a live Track account. No new schedule: it rides the
  hourly `scorecard.read_feeds`, once a day per measure.
- **My practice, and "From this app" (migrations `crm 0048`, additive: the
  `company.is_practice` flag and its one-per-practice index; `scorecard 0006`,
  additive: `kpi_app_feed`).** Spec, "My practice". `Company.objects` hides
  the practice's row; `all_objects` does not, and the three name lookups
  that use it skip it. The demo seed gives Summit one with seven KPIs.
- **Phone width (below 700px, `theme.css`):** every table in `main` scrolls
  inside its own box, keeping normal word breaks; single-column grids are
  `minmax(0, 1fr)` (plain `1fr` held the settings, contact and company pages
  open at their widest table); cards, sections and row children may shrink;
  tab bars scroll; long words outside tables break; the bulk-action bar's
  buttons wrap. Swept at 390 in headless Chrome over 72 views (every app
  route, a company, a contact, an invoice, both scorecards and their Grid
  view, the catch-up table, and the portal as a client owner): none scrolls
  sideways; 27 of them have tables.
- **Demo findings on the Oct 24 builds (migration `crm 0049`, additive: two
  columns on `contact`).** The demo was already on the tip of `dev`; the three
  missing seed items mean its last reseed never ran on that build.
  (1) Catch-up: the cadence menu offers only the cadences the person has KPIs
  in (`cadences` on `/api/scorecard/bulk/`), switching to the first if the
  one showing has none. Earlier itself was not reproduced blank: on the laptop
  and against the demo's own data it steps monthly and quarterly back with
  their rows. (2) A stage card's Remove refuses on the card itself, at once
  when it holds contacts; the server also refuses a stage people have moved
  through (its `stage_change` history protected it with a 500); a removal is
  on Activity (`pipeline.stage_removed`). (3) The contact owner picker sent the
  membership's id; it sends the person (`user`), and offers only current
  staff. (4) A follow-up drafts step 1 the moment it starts; step 1 has no
  days of its own (stored 0); the job drafts the rest. Starters: Proposal
  Given (at the start, then 7 days), New Partner (at the start, then 20).
  (5) Enter readings' side panel leaves computed KPIs out. (6) Below 700px,
  tables marked `cards-on-phone` show each row as a card with its facts
  labelled (`data-label`): Contacts, the company page's People, Portal access
  and Teams, both Invoices screens and Recurring invoices. Every other table
  that scrolls sideways gets a drawn bar above it (`components/
  TopScrollbars.tsx`, one instance in the shell; phones hide native
  scrollbars until a box moves). (7) Every contact has pronouns (he, she,
  unset reads as they) and "How I'd introduce them" on the "What they do"
  card, now on every contact page. Merge fields `{HeShe}` `{HimHer}`
  `{HisHer}` `{Specialties}` `{Blurb}` for the person written to and
  `{OtherHeShe}` `{OtherHimHer}` `{OtherHisHer}` `{OtherBlurb}` for who
  they're meeting; a pronoun starting a sentence is capitalised, and a
  pronoun no longer holds open a line whose facts are missing. The
  Introduction original is rewritten warmly; a practice's existing copy
  keeps its words (the library never rewrites one) and shows "Restore the
  original" for the new ones.
- **Phone top bar and drawer (860px and below, 2026-10-26).** The sidebar no
  longer stacks above the page: the top bar (navy, like the sidebar) holds the
  menu button, the practice's logo or name, Feedback and the profile menu, and
  the menu opens as a drawer over the page (`#app-menu`), closed by its ×,
  Escape, the gray, or choosing a page. Staff and portal alike. Swept at 390
  in headless Chrome as the practice owner (every nav screen, a contact, a
  company, Profile, Settings) and as a client owner (every portal screen):
  the page starts at 56px, under the bar, and none scrolls sideways. Seen
  there, not fixed: on the portal's Our work, a project row under a goal
  breaks its name one letter per line.
- **The scorecard pickers' two years, on a Monday.** The gate failed on
  Monday 10/26: 105 weekly periods back from a Monday is 728 days, so the
  week holding the date two years ago was not offered. `reach()` now always
  includes that period; a test runs it on every weekday and on February 29.
- **Digest race tests** add six days in local time; they had failed in UTC
  across the November 1 clock change.

## 2026-10-23: Release 22

- **Release 22 is live**: `main` at `708f85e`, `scorecard 0003` (bonus
  plans, additive) applied by hand in the waiting worker at 15:33 UTC on
  10/23, OK. The worker waited about 13 minutes; web's build timed out
  waiting and was deployed by commit; `/healthz` 200. No new scheduled
  jobs, so no `ensure_schedules`. It carried M5 part 2 (bonus plans) and
  the scorecard fixes (a KPI made only by Save, edit and archive from the
  tile, Percent ratios, catch up from any period). Runbook, "Observed at
  Release 22".

## 2026-10-22: Release 21, and M5 part 2

- **Release 21 is live** (22:18–22:46 UTC): `main` at `7285b6c`, fourteen
  migrations applied by the runbook, all OK: `tenancy 0020–0021`, `crm
  0040–0044`, `billing 0005–0009`, `scorecard 0001–0002`. It carried P4
  billing parts 2 to 5 (card payments, pay links, auto-pay, the practice's
  own subscription), the template library, M5 part 1 (the scorecard) and the
  demo fixes since. `crm 0041`'s data step had Bryan's yes on a dry run of
  the whole release on a scratch copy of the 22:04 dump (237 touch modes
  `ai` to `template`, 10 seeded templates, the $20.00 beta plan).
  Runbook, "Observed at Release 21", has the times.
- **Two lessons, now in the runbook's table.** The worker's `WAITING` list
  stops at ten migrations (`head -10`), so a bigger release looks short:
  check the rest against the plan order. And R4 goes to Bryan the moment
  `WAITING` shows: web's build waits only six minutes for it, and at Release
  21 it came ~24 minutes after the push, so web needed the hand deploy.
- **`ensure_schedules` was not run after the release.** Nothing runs it on
  its own. A read-only check in the worker found none of the four new jobs
  (`billing.resolve_card_payments`, `billing.run_autopay`,
  `billing.charge_subscription`, `scorecard.remind_missing`), and Bryan was
  given the line: `railway ssh --service qcluster -- python manage.py
  ensure_schedules`, which he ran at about 00:05 UTC on 10/23: all four
  created for both practices. It is R5b in the runbook from now on.
- **M5 part 2, bonus plans (on `dev`, not released; migration `scorecard
  0003`, additive: five new tables).** `apps/scorecard/bonus.py` holds the
  arithmetic, who sees whose and the close; `views_bonus.py` the routes
  under `/api/scorecard/bonus/`; `payroll.py` the two-sheet .xlsx, written
  with the standard library. A plan is one period of one company (monthly
  or quarterly) with its people, an amount per person (or their own), and
  two to five weighted per-person KPIs, each with a tier table, or a
  straight line for the whole plan. Copy forward makes the next period's
  plan in the same `series`. Achievement to date is against the target
  prorated to today for a summed KPI, the target as it stands for an
  averaged one, flipped for lower is better; someone added part-way is
  prorated by days, amount and target, and only their periods count.
  Decision 7: My bonus (a person on a plan), Team bonus (a manager: their
  own and their teams'), All bonuses (senior leadership, the client owner,
  the practice owner and associates; assistants without dollars). Closing
  (practice or client owner, once the period has ended) writes
  `BonusResult` rows with every reading, target, weight and tier, and shows
  them ever after; a reading changed later is listed against the frozen one,
  and only the client owner can confirm working the amounts out again
  (`BonusReopen`, audited). The Payroll list is on All bonuses for a closed
  period, with "Download spreadsheet". The demo seed now starts its readings
  three months back and adds Revenue per order (computed), each rep's Sales
  booked, and the Sales floor bonus for Dunder Mifflin: July to September
  closed, October copied forward, Andy joining July part-way.

## Where things stand (2026-10-21 UTC): Release 20 is live

- **The template library (10/21 UTC, on `dev`, not released; migrations `crm
  0040`, additive, and `crm 0041`, data: it adds rows and rewrites one
  column's value).** Backlog S4 part 1, from the plan Bryan approved on
  10/20 with his five choices. `EmailTemplate` gains `original` (a built-in
  one's key) and `first_name_fallback`; `EmailTemplateUse` says which
  template each practice-wide email uses (the default touch, onboarding, the
  three thank-yous). `apps/crm/template_seed.py` holds the old wording and
  seeds every practice (0041 for existing ones, `crm.seed` for new ones; it
  never rewrites a template, and keeps a practice's own onboarding template
  as its onboarding email). `apps/crm/services/templates.py` is the one
  renderer: `{FirstName}` and eight more fields, the fallback, a line of
  only empty fields left out, unknown fields refused on save, the signature
  added once by `compose`. Stage rules, touches, onboarding, thank-yous and
  bulk email go through it; campaigns merge the same seven general fields
  and copy a template with "Start from a template". Touch modes are now
  "template" and "claude": every old "ai" partner became "template" (the
  same words); "Draft with Claude" sends the partner's record, their last
  meeting and the template's shape (purpose `referral_touch`) and falls back
  to the template, saying why, with no key. Invoices offer `{FirstName}`,
  `{DueDate}`, `{PaymentTerms}` and still merge the old spaced forms. The
  screens: Settings → Email templates (owner only), the stage rules screen
  no longer makes templates, Referral settings has "Which template each
  email uses", a partner's page has the two modes and their own template,
  and "Email these contacts" starts from a template with the chip editor.
  `manage.py seed_email_templates --dry-run` shows what 0041 will do, and
  needs 0040's columns. At the next release, in the waiting worker:
  `migrate crm 0040` (additive), the dry run, Bryan's yes on it (CLAUDE.md:
  data-rewriting), then `migrate`.

- **Release 20** (00:31–00:35 UTC, the evening of 10/20 Mountain): `main` at
  `936714f`, `tenancy 0019` and `crm 0039` applied by the runbook
  (00:34:15–20), both OK; `/healthz` 200. Railway built from the push this
  time, but web's own build had given up on the pending migrations a minute
  before they were applied, so web was deployed by commit (runbook,
  "Observed at Release 20"). The demo checks of the referrals passed before
  it (Bryan).
- **Web waits for a release's migrations (10/21, on `dev`, not released).**
  `migrate_if_empty --wait 360 --every 10` in `start_web.sh`: a `WAITING
  (Ns of 360s) for: …` line every 10 s, then it starts once they are
  applied, or refuses as before after six minutes. It never migrates. Web's
  health check timeout must be 480 s on Railway (`railway/web.json`;
  `serviceInstanceUpdate`, run by Bryan, since Claude's auto mode refuses a
  production setting). Runbook R6 is now "usually nothing to do". The worker
  is unchanged.
- **Inbound referrals (10/20, Release 20; migrations `tenancy
  0019` and `crm 0039`, both additive).** `apps/crm/services/referrals.py`:
  one `referral` row per prospect per pipeline (Sales), first recorded has
  the credit, changeable on the prospect's page ("Referred by", any contact,
  referral partners first; it does not make them a partner). Recording puts
  them in Sales at the first stage unless they are in it. `change_stage`
  records the outcome the first time they are won or lost (lost can become
  won; a late-recorded one is dated from the stage move). Thank-you drafts
  (`referral_thanks`, correspondence, from the person) at recorded, won and
  lost, each a switch in Referral settings (`tenant.referral_thanks_*`), once
  per referrer and moment; the lost one gives no reason; an approved one
  moves the referrer's next touch a cadence on (only if they have one). The
  referrer's page has a Referrals card; the board card says "via". A CSV
  "Referred by" column (email, then exact full name) records history without
  thanks and rolls back. Merges carry referrals both ways. `direction` is
  there for R3's outbound introductions; `fee_terms` copies the referrer's
  terms on the day, for referral fees later. The demo seeds five (Ben Wyatt:
  Wiley won, Eldon lost, Selina open with a thank-you waiting; Elle Woods:
  Lucille; Jessica Pearson: Harvey).
- **Meeting queue: a promise is a mark on a task (10/20, Release 19; migration `meetings 0008`, one added column).** The parse prompt
  asks for each thing once, a promise flagged `promised_to_client` on its
  action item; "What was promised" is gone for new proposals, and an older
  pending one folds a repeated line into its action item before it is shown
  (`apps/meetings/folding.py`). A task line's "Promised to <company>" tick
  (pre-ticked from Claude's flag) makes the task and a commitment with
  `side = ours`, outcome "Our task", done when the task is. It shows as
  "Waiting on us" on the company page, never on Waiting on others or its
  dashboard count; the portal lists no commitments, so it shows there only
  as the client-visible task. Every drafting prompt now ends "Use American
  spelling." (`claude.drafting`); the strategy goldens moved by that line
  only.
- **U2, one import door (10/20, Release 19):** Import in the
  sidebar (was "CSV import") is now a page at `/import` asking "What are you
  importing?": contacts and companies (CSV, owner and assistant), a business
  statement and meeting notes from Drive (owner), and a personal statement
  (owner, with Personal finance, not while acting). The contacts wizard moved
  to `/import/contacts`; Contacts gained an Import button; the Finance and
  Personal Import tabs are unchanged. Getting started's contacts line names
  the door.
- **Personal finance's legal texts (10/20, Release 19):** the
  privacy policy draft (`docs/google_verification.md` §5) gains a "Personal
  finance" paragraph, and the beta agreement is **v3**
  (`docs/legal/beta_agreement_v3.md`: v1 plus clause 8, estimates not tax
  advice, no real figures on a demo copy). v3, not v2: v2's card-on-file
  costs clause still waits for subscriptions, which will ship as v4 (v3 with
  v2's clause 3). Every practice owner and every demo visitor is asked once
  more at their next sign-in; a visitor's tick now counts only for the
  version ticked (`visitors.must_agree`). The privacy policy is published
  on the website, not by the app: Bryan updates getexecutivesnow.com/hq/privacy.
- **Release 19** (19:57–20:23 UTC): `main` at `2b1c257`, `meetings 0008`
  applied by the runbook, OK; `/healthz` 200. Railway built nothing from the
  push, so the worker and web were deployed by commit by hand (runbook,
  "Observed at Release 19"). Personal finance is still off for every
  practice; with v3 live it can be offered, after Bryan updates the
  website's privacy page.
- **Release 18** (04:30–04:32 UTC): `main` at `6af19f2`, `crm 0038` applied
  by the runbook, OK; R6 skipped (web's own deployment SUCCESS). It carries
  the campaign test copy (its files, bracketed placeholders, the test line)
  and the first-name fallback.
- The demo was reseeded from the terminal on 10/19, after stop 4.

## 2026-10-20, early: Release 17

- **Release 17 is live** (2026-10-20 03:36–03:38 UTC): `main` at `93bbd6a`,
  migrations `crm 0037` and `personal 0003–0006` applied by the runbook, all
  OK; `/healthz` 200 throughout. Details: the runbook's "Observed at Release
  17". Production now has M4 stops 2–4 (Personal finance is still off for
  every practice: the privacy policy and beta agreement come first),
  campaign follow-through and the editor's merge-field chips.
- Bryan kept every choice of stop 4 and C1 (10/19) and asked for the QBI
  choice (`9e3e703`) and the editor fix (`93bbd6a`), both in the release.
- **The demo still needs its reseed** to show stop 4's seeded data.

## 2026-10-19, evening: stop 4 and C1 built, then accepted

- **M4 stop 4 is built on `dev`** (decisions 20–23, the review's envelope,
  goal and set-aside proposals, the payoff orders renamed). As built and ten
  choices for Bryan: `docs/p6_m4_personal_finance.md`, "As built: stop 4".
  **Waiting on Bryan's acceptance on the demo**, after a reseed.
- **Release 17** (not yet released) carries `personal 0003`, `0004` and now
  **`0005`**: two new tables (`personal_tax_year`, `personal_tax_item`) and a
  nullable `personal_line.draw_entry_id`; additive, no data step. By the
  runbook, on Bryan's "release".
- **Backlog:** U3 (the payoff orders) done with stop 4; **D1, a module for
  your discipline**, added under "Spec first", status later.
- **Stop 4 is committed (`e03f884`) and pushed to `dev`**; the demo deployed
  it. **The demo was not reseeded:** the permission check refused the
  `railway ssh … seed_demo` call this time (classed as a production deploy).
  Bryan runs it, or allows it (see below).
- **Campaign follow-through (backlog C1) built on `dev`**, migration
  **`crm 0037`** (additive: two campaign columns, `email_message.leave_request`,
  a `campaign_attachment` table), applied on the laptop after a green suite.
  The next release carries it with `personal 0003–0005`.
- **Next:** Bryan's acceptance of stop 4 and C1 on the demo, after the
  reseed; then Melissa's Notion/ClickUp import, when her samples arrive.

## 2026-10-19, evening: campaign follow-through (C1, not released)

- **Built:** a campaign's files (three at most, within the Outbox's 10 MB per
  file, the same stored file on each draft); "When this campaign is sent", a
  stage and a referral-touch cadence, run by `campaigns.after_sent` from
  `outbox.approve` once the copy is sent (so a refused, deleted, expired or
  suppressed copy does nothing, and an unsubscribed person never moves);
  "Asked to leave" on Replies (`apps/crm/services/leaving.py`, flagged when a
  reply is stored or filed, from what the person wrote with the quote taken
  off); the audience count and "Select all shown".
- **Choices for Bryan:** a stage move from a campaign runs that stage's own
  rules, as a move by hand does; only referral partners are put on touches
  (anyone else is left off and their history says so); someone already on
  touches keeps their cadence; "Unsubscribe them" is for the practice owner
  or an associate, an assistant sees the list; a reply is read as answering
  the last email sent on its thread.
- **The demo has no campaign with follow-through, and no "asked to leave"
  reply,** until something is set up on it by hand: the seed is unchanged.

## 2026-10-19: M4 stop 4, taxes and the CPA (not released)

- **Built on `dev`:** the pay-yourself loop (draws matched to pay, "Pay from
  <practice>", the Overview's card that sets the business forecast's line),
  Personal → Taxes (the estimate, the four dates, the safe harbor, the
  set-aside and the Tax envelope), For your CPA with both sections and one
  PDF (the business CSV unchanged, checked line for line), standard against
  itemized, the personal facts, Review with Claude on envelopes, goals and
  the set-aside, and "Smallest balance first" / "Highest rate first".
- **Migration `personal 0005`**, additive, applied on the laptop
  (`execsnowhq_local`) after a green suite. **The next release carries it.**
  Until it was applied, the dev server on 8100 errored on personal pages
  (`runserver` reloads model edits before the migration exists).
- **The demo** must be **re-seeded** to show stop 4 (pushing `dev` migrates
  it). Seeding a scratch demo locally took 70 s. Things to look at are in the
  report of 10/19 and in "As built: stop 4", "The demo".
- **The demo's seed changed in the books too:** this year's last two state
  estimated payments are no longer the practice's (they are paid from joint
  savings), so the business worksheet for 2026 shows two fewer state lines.
- Headless Chrome on a scratch demo: Django on 8199 with a scratch database
  (`APP_ENVIRONMENT=demo`, `STORAGE_BACKEND=local`, a non-production
  `GCS_BUCKET_MEDIA`), the frontend started through Vite's JS API on 5299
  (a config file outside `frontend/` cannot resolve `react-refresh`), a
  `force_login` session cookie, and a CDP script. None of it is in the repo.

## 2026-10-17, night: M4 stop 3, the forecast and the rest (not released)

- **Stop 2 accepted on the demo** by Bryan, all six choices kept; the demo
  was reseeded first (Summit only).
- **Stop 3 built on `dev`:** decisions 15–19, the personal forecast's
  Explain and Review, Unassigned toward debts; open questions as recommended
  (Snowball the default, 6% assumed). New pages Forecast, Debts, Retirement,
  Household; the Overview gains both sides' cash in 90 days and net worth.
  As built and the choices for Bryan: `docs/p6_m4_personal_finance.md`,
  "As built: stop 3".
- **Migration `personal 0004`**: three new tables (`personal_asset`,
  `personal_forecast_snapshot`, `personal_forecast_adjustment`), nullable or
  defaulted columns, and `personal_balance`'s one check constraint dropped
  and put back to allow a third kind (an asset's value); no data step.
  Applied on the laptop after a green suite. **The next release carries it.**
- **The demo** must be **re-seeded** to show stop 3 (pushing `dev` migrates
  it). Seeding locally took 73 s.
- Gotcha: `pkill -f "runserver …"` in a command whose own text contains the
  pattern kills the shell running it (exit 144). Kill by port or pid.

## 2026-10-17, evening: M4 stop 2, the budget (not released)

- **Release 16** went out first, the same evening: demo visitors with Bryan's
  two changes (`0c1fd61`, `tenancy 0017–0018`), by the runbook, all OK.
- **Stop 2 built on `dev`:** decisions 9–14, the Cash flow table, Explain
  this budget; the Personal side opens on its Overview. As built and six
  choices for Bryan: `docs/p6_m4_personal_finance.md`, "As built: stop 2".
- **Migration `personal 0003`**, additive (four tables, two nullable goal
  columns), applied on the laptop after a green suite. **The next release
  carries it.**
- **The demo** has to be **re-seeded** to show the budget (pushing `dev`
  migrates it, and the reseed now leaves visitors' copies alone). A visitor's
  copy made before then has no budget until it is reset.

## 2026-10-17: the sign-off fix, Release 15, and demo visitors (not released)

- **The sign-off fix** (`00d5bac`): a strategy document shows Settings →
  Branding's closing line, email and website as they are now, unless the
  document has its own, written in "Change the words on the document"
  (marked "From Branding" until then). Pre-fix saved closings are Branding's
  copies and are not read. The "On the prospect's map" tick is gone for the
  pre-call and What they value.
- **Release 15**, the same day: `dev` → `main` at `00d5bac`, seven
  migrations by the runbook (`finance 0013–0015`, `personal 0001–0002`,
  `strategy 0019`, `tenancy 0016`), all OK; backup of 17:20 UTC; push to web
  live 3 min 11 s; `/healthz` 200 throughout, the old web serving meanwhile.
- **Demo visitors (W1)**, built on `dev`, not released (it is demo-only; the
  demo deploys from `dev`). Bryan's eight decisions as given, built as:
  - A visitor's copy is an ordinary practice made by the demo seed
    (`demo.build(visitor=…)`), the visitor its owner playing John Carter as
    the platform owner does in Summit. `demo_visitor` (migration
    `tenancy 0017`, a new table) is the platform's record of it.
  - **Setup runs as a process of its own**, `manage.py demo_visitors setup
    <id>`, started from the web request (`visitors.launch`), not in the
    request and not on a worker: Summit's seed took 185 s on Railway, the
    seed moves the process's clock (`clock.at`, a global mock), and the demo
    has no worker. The visitor sees "Your demo is being set up"; a setup
    killed part-way (a redeploy) rolls back whole and reads "did not finish"
    after 20 minutes; Reset tries again.
  - Each copy's fictional addresses carry its tag (`ellen.ripley+k3x9q2@…`),
    because a sign-in address is the whole database's.
  - Mail: a copy sends through the demo's own send-only Gmail connection
    (Summit's), from `DEMO_MAIL_FROM`, to the visitor's address only. **The
    invitation is sent only if that connection works;** otherwise the list
    says why and offers "Send the invitation".
  - AI: `DEMO_ANTHROPIC_API_KEY` if set, else the key Summit holds; hard stop
    at $2 a day and $10 in all (spend survives a reset), checked in
    `claude.complete_with_call`; every AI button shows the reason instead
    (`AiGate`).
  - Life: ends after its days, read-only a week, then deleted with its files
    and people by an hourly sweep that any demo request may start (no
    worker). Extend, Reset, Delete, and Send the invitation in Practices.
  - Not on the Practices list; no beta agreement, Gmail, Drive, Anthropic
    key or "Getting started" items for those.
- **Bryan's two changes, the same evening:** (1) `seed_demo` now empties and
  refills **Summit's own practice only** (`demo.reset_summit`); visitors'
  copies keep their sign-ins, data and end dates (tested in
  `test_demo_visitors_seed.py`). The old empty-every-table path is
  `--whole-database`, refused anywhere but a localhost build. (2) A visitor's
  first sign-in shows one screen: fictional data, the days it lasts, no
  warranty, a link to the beta agreement, one box; nothing else answers
  until it is ticked (`DemoVisitorGate`), recorded with its time and the
  agreement's version on `demo_visitor` (migration `tenancy 0018`), so a
  reset never asks again. The platform list shows when each visitor agreed.
- **Still open for Bryan:** an address that already signs in to a practice
  on the demo cannot be a visitor (use a plus address); a visitor plays John
  Carter.

## 2026-10-15, night: the strategy document redesigned (not released)

- **What:** beta feedback S2, from Bryan's approved mock. The strategy PDF is
  now the two-page design for every practice: headline, three stat tiles, the
  mirror as a dark callout with Working / Not yet, the components as cards
  with Strong / Watch / Fix pills; then the 30/60/90 boxes, the two paths
  with For / Against and Recommended, "Before we meet again", and the
  sign-off band. Lora and Lato are bundled (`apps/strategy/fonts/`). The
  Word file follows the same order. As built, and six things the two pages
  no longer carry for Bryan to keep or overrule: the P3 spec, §10.
- **Every line has a length**, and the page is measured as well: a save that
  would overrun a page is refused naming it, the editor warns, and **Send
  refuses** an overrunning document (409).
- **Words:** "Change the words on the document" edits every line; "Draft the
  words with Claude" (purpose `strategy_document`) proposes, a person saves.
  The sign-off's closing line, email and website are in Settings → Branding.
- **Migrations:** `strategy 0019` and `tenancy 0016`, both additive (new
  columns with defaults), applied on the laptop after a green suite. **The
  next release now carries seven:** `finance 0013–0015`, `personal 0001–0002`,
  `strategy 0019`, `tenancy 0016`, by the runbook.
- **Goldens:** only the PDF HTML files changed (six), rewritten on purpose;
  nothing else in them moved.
- **The demo:** Wayne Industries has a complete session whose document is the
  mock. Pushing `dev` migrates the demo; **re-seed it** to get the session.

## 2026-10-15, evening: M4 stop 1 finished (not released)

- **Bryan's rulings:** stop 1's five choices all stand; the demo seed's
  personal side is not a migration data step, so it was built.
- **Built:** rules by hand (Settings → Finance → Import rules: Add rule,
  Edit, with a side); "remember" for a hand split saves its percent;
  Personal → Import (CSV, OFX, PDF) with business lines **paid personally**
  (in the P&L and the CPA's worksheet, in no practice account); transfers
  between the household's accounts, paired on import; optional reconcile of
  a personal account; **Sort these with Claude** on To sort (priced, costed,
  on Finance's 20 a day and the monthly budget); the demo's personal side
  (`apps/tenancy/demo/household.py`). Details and six new choices for Bryan
  are in the spec's "As built: stop 1".
- **Migrations:** `finance 0015_paid_personally` (a wider `side` column and
  a looser check) and `personal 0002` (new tables, nullable columns), both
  additive, applied on the laptop after a green suite. **The next release
  carries five:** `finance 0013`, `0014`, `0015` and `personal 0001`, `0002`,
  by the runbook.
- **The demo seed takes longer:** about 50% more in the test (105 s to
  155 s), so expect about 4–5 minutes on Railway rather than 3. The demo
  must be **re-seeded** to show the personal side (pushing `dev` migrates it
  but does not seed it).

## 2026-10-15, later: M4 spec, and stop 1's first slice

- **"Words" is now "Wording"**, a section of Settings → Branding (`9920f2f`).
- **The M4 spec** is `docs/p6_m4_personal_finance.md` (`96428b1`), written
  from Bryan's draft (`docs/p6_m4_personal_finance_spec_draft.md`, verbatim)
  and the brief; three *Brief wins* points are marked in it.
- **M4 stop 1, first slice** (sides): see the spec's "Stop 1 as built".
  Migrations `finance 0013`, `personal 0001`, `finance 0014`, additive, on
  the laptop only. Production needs them at the next release, and the module
  switched on per practice. Not built yet: personal-account imports,
  transfers, personal reconcile, Sort these with Claude, the demo seed.

## 2026-10-15: Release 13, three jobs, Release 14

- **Release 14 is live: `84880d5`,** all of `dev`: the invoice modal (U1),
  the practice's words (W2) and the strategy map as Word (W3). `tenancy 0015`
  applied by the runbook (WAITING listed it alone; applied 18:43:51–57).
  Push to new code 2 min 22 s, `/healthz` 200 on all 47 samples, worker
  paused about 41 s, nothing unapplied. `python-docx` built and runs in
  production. Backup: the owner's run-now dump of 15:24:58 UTC. **The
  push's own web deployment went live by itself once the migration was in**,
  so the R6 redeploy was redundant this time (runbook, Release 14).
- **Release 13's open checks are closed:** its run-now backup was confirmed
  (15:24:58 UTC, 3.2 MB), and its worker was processing jobs at 18:42:13,
  just before Release 14's push.
- Demo checks of all three jobs passed (owner, 2026-10-15). **Not yet seen in
  production:** the practice's words with anything but the defaults (no
  practice has set any), and a Word file opened in Word itself.

- **Release 13 is live: `f91c08c`,** no migration: P7 phases 3 and 4 (the
  client owner's Your team page; what each level sees and may do), team
  changes on Activity, the Senior leadership labels, the Viewer's line and
  no comment box for a Viewer, and the company page's layout. Pushed 15:29:02
  UTC, new bundle served 15:32:33 (3 min 31 s), `/healthz` 200 on all 38
  samples. (Its two open checks were closed at Release 14, below.)
- **Layout is now looked at before it is committed,** in headless Chrome
  with a throwaway harness (the real app, canned API answers, a button
  clicked by name), at 1920 and 1366. The harness is not committed.
- **Job 1, U1: "New invoice", "New recurring invoice" and a schedule's "Edit"
  open as a modal** over a grayed-out page (`Modal` in `shell.tsx`): Esc, the
  close button, Cancel or a click on the gray close it with nothing saved.
  "New invoice"'s button is now "Save the draft" (it starts the draft and
  opens it). A sent invoice's page is unchanged. `e9e068c`.
- **Job 2, W2: each practice names its goals, projects, tasks and steps**
  (`3cd0deb`). **Settings → Branding → Wording** (practice owner; renamed
  from a "Words" page the same day); `tenant.work_words`
  (migration **tenancy 0015, additive, on the laptop; production needs it at
  the next release**). `apps/tenancy/words.py` and `frontend/src/lib/words.ts`
  (`useWords()`: `w.task`, `w.Tasks`, `w.aTask`, `w.count`, `w.counted`).
  Shown in the sidebar, screens, portal, read-only lines and refusals,
  Activity, digests (and the AI prompt, only when the words differ), the value
  report PDF, the meeting queue, stage automations and the map's conversion.
  Not on the platform owner's pages, the API's fields or stored data. **A new
  readable string with one of the four words must use them**; five test files
  (`tests/test_practice_words*.py`, `frontend/src/test/words_*.test.tsx`)
  hold it for what exists. W2's Getting started item was added after Release
  14 ("Choose your wording…", to Branding's Wording section, done once any
  word differs from the default).
- **Job 3, W3: the strategy map as Word.** "Download as Word" beside the
  map's PDF (`/api/strategy-sessions/<id>/docx/`, `apps/strategy/docx_export.py`):
  the PDF's sections and headings from the same filtered content, so the
  private-note flags hold; the practice's logo or name, header colour, accent
  on the lowest score, and footer. Text the PDF shortens is whole. New
  dependency **python-docx 1.1.2** (with lxml 6.1.3). Clients have no strategy
  screens, so there is no portal link. Looked at through LibreOffice; not yet
  opened in Word itself, and the logo path was not exercised (the sample
  practice had none).

## 2026-10-14: Release 12 is out

- **Release 12 is live: `bd6dceb`,** all of `dev` as planned, recorded step
  by step in the runbook. The dry run of P7 phase 1's data step was read from
  production first and Bryan said yes to it: 4 default teams, 6 portal users
  as Manager, 14 projects and 100 tasks given a team. `work` 0010 and `crm`
  0036 printed exactly those. A fresh backup was taken by Bryan first.
  `/healthz` 200 throughout; push to new code 3 min 18 s.
- **R1's check command was wrong:** `gcloud storage ls -l` ends in a `TOTAL:`
  line, which `sort -k2 | tail -1` showed in place of the newest dump. The
  runbook's R1 now drops it with `grep -v '^TOTAL'`.
- **The first real PDF statement was read on production by Bryan:** the
  beginning balance, the ending balance and every line correct. **Estimated
  $0.15, cost $0.08.** The estimate runs about double the actual: not a bug,
  something to tune later.
- **On production, set by Bryan:** payment terms, and both client invoice
  schedules. A schedule's day writes a draft only: it is numbered when a
  person makes it ready, and sent only when the send is approved in the
  Sending queue. There is no setting that sends one by itself.
- **Backlog U1** (a new "UI" section in `docs/beta_feedback_2026-10-12.md`):
  "New invoice" and a schedule's "Edit" open as a modal over a grayed-out
  page. Later.
- **P7 phase 3 is being built on `dev`** (the client owner's Teams card in
  the portal); see the spec's "As built: phase 3" once it is there.
- Still open from "After the release" below: the demo reseed for its PDF
  statement, if it has not been done; the laptop's `pip install` and qcluster
  restart.

## Release 12: the plan as it was (done 10/14; see above)

**Bryan, the evening of 10/13: Release 12 is all of `dev`, after the phase 1
dry run on production and his yes.** Not phase 1 alone, as first planned.
Production is `main` at `147087f` (Release 11). Nothing below has been
released, **and none of it has been seen in a browser by anyone.**

### In this order

1. **The dry run of P7 phase 1's data step, by Bryan, on production.**
   Production has no P7 code, so `manage.py client_teams_dry_run` is not
   there yet. `scripts/p7_phase1_dry_run.py` reads the same plan using only
   columns that exist today, writes nothing, and a test holds its words to
   the command's. Production reads are refused to Claude Code, so it is
   handed to Bryan as a paste block (Claude Code prompt, with `!`):

   ```
   ! cd ~/projects/execs-now-hq && railway ssh --service execs-now-hq -- "echo $(base64 -w0 scripts/p7_phase1_dry_run.py) | base64 -d | python manage.py shell"
   ```

   He pastes the output back. It lists, for every company that gets a
   default team: its portal users before, and the team, the people placed
   as Manager and the work given a team after. **The release waits for his
   yes on it.** For comparison, the laptop's copy of production (as of its
   last refresh): 4 default teams, 3 portal users placed as Manager, 12
   projects and 86 tasks given a team, 28 tasks left to follow their project.
   Production will have more portal users than the laptop's scrubbed copy
   shows if any were invited since the refresh.
2. **Confirm the backup** (R1). A fresh one before the release is Bryan's to
   run: the "run now" command was refused to Claude Code.
3. **Release, on the word "release":** `git push origin dev:main`, by
   "Releasing a migration". The commit to release is the head of `dev`, which
   must be a tree the gate passed.
4. **Six migrations will be listed as waiting, and no others:**

   | Migration | What | Data step |
   |---|---|---|
   | `tenancy` 0014 | `membership.may_create`, `leads_all_teams` | none |
   | `work` 0010 | client teams, a project's team, `goal.created_by_client` | **yes: default teams, people as Manager, projects.** Prints its counts |
   | `crm` 0036 | a task's team | **yes: tasks in no project.** Prints its count |
   | `billing` 0003 | payment terms on an invoice and a schedule | none |
   | `billing` 0004 | a schedule's own how-to-pay and covering email | none |
   | `finance` 0012 | an import's source, statement, period and the call that read it | none |

   Compare the two printed counts with the dry run's before going on.
5. **A new dependency, `pypdf`**, is in `requirements.txt`, so the build
   installs it. `config/startup.py` names it: a build without it refuses to
   start and says why.
6. **After:** no new schedule, so `ensure_schedules` is not needed.
   `/healthz`; a route that exists only in this release goes from 404 to 403
   (`/api/client-teams/`). Then the record in the runbook, as Release 12.

### What Release 12 carries, in the order it was built

| Commit | What |
|---|---|
| `31e13a8` | **P7 phase 1:** client teams, levels and may-create, everyone a Manager of their company's default team |
| `9645a16` | Strategy map: the model is told to write no em dashes (goldens regenerated on Bryan's yes) |
| `5285f41` | **P7 phase 2:** the practice's Teams card, the Team field and filter, the invitation's team, level and may-create |
| `6e42a15` | The dry-run script for a database without P7 |
| `a1dd5e6` | P7: the client owner may delete a colleague's task |
| `37661d3` | Invoicing: payment terms |
| `23faf54` | Invoicing: a recurring invoice can be edited |
| `235787e` | Bank import: OFX, QFX and QBO files |
| `6f17916` | Bank import: a PDF statement, read by Claude |
| the two after it | The demo's seed imports one PDF statement; this handoff |

### What changes for people on the day

- **Client users, two things** (Bryan's rulings): a client's project is
  deleted only by whoever made it or by the client owner, where any client
  user of the company could before; and the client owner may delete a task a
  colleague made. Nothing else about any portal user's reach changes: each is
  a Manager of a team called "Everyone".
- **A person invited to a portal from now on starts as a Member** (P7-9) and
  sees only work that is theirs, unless the form is set otherwise. In a
  company still on one team, that is less than the people already there see.
- **The practice** gains the Teams card, payment terms under Settings →
  Finance → Paid invoices, Edit on a recurring invoice, and OFX, QFX, QBO and
  PDF in the bank import.
- **A draft invoice's due date is no longer typed:** it is the issue date and
  the terms.

### Not proven, to check in a browser once it is out

- **No PDF statement has been read by a real key.** How well Claude copies a
  real bank's layout, and what a read really costs, are unknown. The first
  real one is the test: check its lines against the PDF, and that "the lines
  add up" says so.
- **No real OFX, QFX or QBO file has been tried.** The reader is tested on
  the two forms of the format, written by hand.
- **The em-dash sentence has not been through a real call.**
- **P7:** no level other than Manager has been held by a real person. Before
  setting anyone below Manager, know that the portal's own screens have not
  changed (phases 3 and 4): "New task" is still offered to someone who may
  not create, and answers with a sentence.
- Everything from Release 11 that was unseen is still unseen: the M2 fixes
  ("Explain this forecast" above all, whose fix rests on an inferred cause).

### After the release

- **Reseed the demo** (the three steps under "The demo as it is set up") to
  get the PDF statement there: last month's bank statement, fictional and
  saying so, imported, and shown on Reconcile for that month and under
  Earlier imports. The seed draws it without Claude, so it shows no cost.
- **The laptop:** `pip install -r requirements.txt` after a pull (for
  `pypdf`); every `dev` migration is applied to `execsnowhq_local`. Its
  qcluster still needs a restart and `ensure_schedules`.
- **Open with Bryan:** P7 phases 3 (the client owner's own Teams card) and 4
  (the portal for members, managers and senior leaders, and goals by a client
  user); M3's spec; §5.6's move of old invoice income; a smoke check of
  Releases 10 and 11; "the monthly AI budget can be set to stop, not warn".

## 2026-10-13: three M2 findings from the demo, Release 11, and P7 put to Bryan

**This section is the newest.** **Production is `main` at `147087f`: Release
11, 2026-10-14 00:05 UTC (10/13, 6:05 PM Mountain).** It carries everything
that was on `dev`: P6 M2 (the cash forecast, both stops), the ten fixes of
10/12, and the three below. Six migrations, all OK; the record is in the
runbook. Where the sections below say "not released" or "production is
unchanged", this is the newer.

- **The Cash forecast module is off for Executives Now** until Bryan switches
  it on in the Practices area (it needs Bookkeeping).
- `ensure_schedules` was run in production: `finance.keep_month_forecast`
  exists for both practices. **The laptop's qcluster still needs a restart
  and `ensure_schedules`.**
- **Nothing in Release 11 has been seen in a signed-in browser on
  production.** The smoke check is Bryan's: the Forecast tab once the module
  is on, Explain pressed once, Review run once, and one of the 10/12 fixes
  (Notes folders, the Tags setting).
- A fresh backup before a release is Bryan's to run: the "run now" command
  was refused to Claude Code by the permission check.

**Bryan looked at stop 2 on the demo** (queue item 2) and found three things.
Each is its own commit on a green gate; the detail is in the M2 spec, "As
built: after Bryan's look on the demo".

| Commit | What |
|---|---|
| `54b9d6c` | "Explain this forecast" was cut off every time: the output ceiling is 16,000 for the three pressed buttons, and Explain asks for low effort |
| `e4aa2df` | The form a review's proposal opens follows the proposal: its cadence, and the date it next falls. A planned line can repeat "Every year". **Migration `finance` 0011** (a new choice, no SQL), applied to `execsnowhq_local` |
| `147087f` | Review is sent a summary of the money in the forecast already has, by client, and told not to ask about it |

- **Not proven:** none of the three has been run with a real key or seen in
  a browser. The cause of the first is inferred from how the model is
  documented to behave; the demo's `ai_call` rows were not read. The first
  thing to do on the demo after its deploy is press Explain once.
- **The demo deploy of these commits was not checked.**
- **Still open behind this:** M3's spec (queue item 6); §5.6's move of old
  invoice income; the smoke check of Release 10; "the monthly AI budget can
  be set to stop, not warn".

**P7: Bryan answered all fifteen decisions as recommended (10/13)** and added
two things: a fourth level, **Viewer** (sees everything in the company
read-only; for a board member or an investor), and **"nothing"** as a
may-create choice. They are recorded in the spec, §10, and the task
migration is corrected to `crm` 0036.

**P7 phase 1 is built, committed and pushed (`31e13a8`), and not released.**
The tables, the three migrations (`tenancy` 0014, `work` 0010 with the data
step, `crm` 0036 with its task half), the rule in `apps/work/permissions.py`,
`manage.py client_teams_dry_run`, and `tests/test_client_teams.py`. The
spec's "As built: phase 1" says what is wired, what is ruled and not yet
opened, and the readings Bryan ruled on (1, 2, 4 and 5 stand; 3 overruled).

- **One release-day change, by Bryan's ruling:** a client's project is
  deleted only by whoever made it or by the client owner; anyone else who may
  change it sets it to cancelled.
- **Applied to the laptop's `execsnowhq_local`** after the gate was green: 4
  default teams, 3 portal users placed as Manager, 12 projects and 86 tasks
  given a team, as the dry run said. Not in production.
- **Golden files regenerated on Bryan's yes, twice, each for one cause:** in
  `31e13a8`, `converted_goals.json` and `converted_projects.json` gain the two
  new columns; in the commit after it, `claude_requests.json` and
  `prompt_constants.json` gain the no-em-dash sentence. The real-session
  fingerprints are still 4 identical.
- **The model is now told to write no em dashes** in the four drafting
  prompts (rows, consolidate, mirror, pros and cons). The filter stays. No
  real call has been made with the new prompts.
- **P7 phase 2 is built on `dev` and not released** (the commit after
  `9645a16`): the practice's Teams card on a client company's page, the Team
  field on projects and tasks with a filter by team, and the invitation's
  team, level and may-create. No migration. The spec's "As built: phase 2"
  has five readings for Bryan, the first being that **an assistant does not
  set teams up** (P7-8's two halves disagree). **Not seen in a browser.**
  Phases 3 (the client owner's card) and 4 (the portal for members, managers
  and senior leaders) are not started.
- **How phase 1 is released is now "Tomorrow: Release 12", at the top:** all
  of `dev`, after the dry run on production and Bryan's yes.

### Later on 10/14 UTC (the evening of 10/13 Mountain): one ruling and two invoicing fixes

All on `dev`, pushed, each on a green gate, **none released, none seen in a
browser.**

| Commit | What |
|---|---|
| `a1dd5e6` | P7: the client owner may delete a colleague's task, as a project. A task the practice made or assigned stays untouchable |
| `37661d3` | Invoicing: payment terms. The practice's default under Settings → Finance → Paid invoices; each schedule's and each invoice's own; the due date worked out from them; printed on the invoice. **Migration `billing` 0003** |
| `23faf54` | Invoicing: a recurring invoice can be edited (client, lines, day, terms, income category, how to pay, covering email), for the invoices it writes from then on; recorded from and to. **Migration `billing` 0004** |

- Both billing migrations are additive with no data step, applied to the
  laptop's `execsnowhq_local`, and not in production.
- **Then, the same evening, the bank import from statements:** OFX, QFX and
  QBO files (`235787e`, no migration), a PDF statement read by Claude
  (`6f17916`, **migration `finance` 0012**, and the new dependency `pypdf`),
  and one PDF statement in the demo's seed. The specs are the two sections
  added to `docs/p5_finance_accounting.md` on 2026-10-14.
- **The release carries six migrations:** see "Tomorrow: Release 12".
- Bryan accepted P7 phase 2 and its readings 1, 2 and 3 (an assistant does
  not set teams up). Phases 3 and 4 are not started.

## The night of 2026-10-12: the call's backlog, a spec, and ten fixes

**Read this after the section above, then "Tonight's state" below, which is
as it was on 10/10 except where this says otherwise.**

**Production is unchanged: `main` at `a4037fb`, Release 10.** Everything
below is on `dev`, pushed, and not released. The demo deploys from `dev` and
applies the three new migrations itself at start; **that deploy was not
checked.**

**Earlier on 10/12:** two M2 fixes (`c06279e`, empty forecast lists say
"None."; `82cffe4`, the month's forecast kept by a daily job,
`finance.keep_month_forecast`), and the demo was reseeded onto `82cffe4` by
Bryan, with the forecast data in it. Queue items 1, 3 and 4 below are done;
item 2, Bryan's look at stop 2, is still his.

**The record of the 10/12 call** (`61aef34`):

- `docs/beta_feedback_2026-10-12.md` is the backlog, each item with a status
  and, for tonight's, the commit that built it.
- `docs/p4_billing.md` §9 is the pricing heard on the call, not decided.
- `docs/p7_client_teams_permissions.md` is the **spec for client teams and
  permissions, with fifteen decisions open (§10). No code.** The one to
  read first is P7-1: "their current rights" is what a Manager of the
  default team has, not what a Member has.

**Ten quick fixes, each its own commit on a green gate:**

| Commit | What |
|---|---|
| `f86df49` | Portal "Where we are": goal cards stay in the current order while a client proposes another; the proposal is a list; the Goals box is full width |
| `4d43f57` | Work: a goal card in rows (title; status, date, owner; progress and bar) |
| `800987c` | Tasks: sorted by due date by default, with a sort control on board and list |
| `7a3f4b5` | Meeting queue: the practice by name; a practice task to anyone on the team; a client's task filed under goal, project and task, existing or new, keeping its assignee; portal seats read live |
| `0401a1a` | Contacts and companies: LinkedIn and Alignable links. Settings, Tags (rename, remove). **Migration `crm` 0035** |
| `891aa9c`, `67536fc` | Notes: search matches part of a word in the body; folders. **Migration `notes` 0003** |
| `ffd8ca0` | Template builder: any section can be taken out; "On the prospect's map" on each. **Migration `strategy` 0018** |
| `795f762` | Strategy map: no em dashes in drafted text; the mirror, values and next steps editable on the PDF card |
| `32daa97` | Replies: a sentence under the title |
| `562397a` | Test only: an invitation to an address outside the client's domain signs in by link |

- **The three migrations are additive, with no data step, and are applied to
  the laptop's `execsnowhq_local`.** None is in production. At the next
  release they ride with `finance` 0009 and 0010: five in all, none
  destructive, so no dry run is owed.
- **The laptop's qcluster needs a restart and `ensure_schedules`** to have
  `finance.keep_month_forecast`; production gets that schedule only when
  `ensure_schedules` is run there after the release.

**Open from tonight, each Bryan's:**

1. **Done 2026-10-13, on Bryan's yes (see the section above).** As it was
   written: **Telling the model not to write em dashes** changes the prompts, and the
   prompts are in the v2, classic and v3 golden files
   (`claude_requests.json`, `prompt_constants.json`). Goldens are regenerated
   only on his yes. Until then the filter (`apps/strategy/dashes.py`) is what
   keeps them out of drafted rows, mirrors and pros and cons.
2. **Melissa's assignment bug was not reproduced** from its one line. What
   was found and fixed is in `7a3f4b5`'s message. If it happens again: who
   was named, whether they had a portal sign-in at the time, and which
   button was pressed.
3. **Words on the PDF that still cannot be changed for one session:** the
   ones that come from the template (a next step's label, the two paths'
   titles and lines, the rated items' labels, the chart's heading, the header
   chips' labels, a custom section's questions). They are changed on the
   template, for sessions started after.
4. **"What you have changed" and "How good it has been"** on the Forecast tab
   still hide when empty; only the two lists he named say "None."
5. **Nothing built tonight has been seen in a browser by anyone.**

Tests at the last code commit, by `scripts/gate.sh`: **3051 backend passed
(3 skipped, 2 xfailed), 997 frontend**, migration check and type check clean,
the v2 and v3 golden files unchanged.

## Tonight's state (end of 2026-10-10 Mountain)

**Production is `main` at `a4037fb`: Release 10, 2026-10-11 01:28 UTC.** `dev`
is three commits ahead, at `0abb177`. The runbook has the observed record of
every release through 10 (`docs/phase7_cutover_runbook.md`, "Releasing a
migration").

**Release 10 put P6 M1, Bookkeeping, in production**
(`docs/p6_m1_reconciliation_month_close.md`): sub-categories with combine,
split, archive and remove; the CPA's chart as the starting chart (§5.4) and
the CPA's worksheet export; reconciliation, month close and guided mode with
"Explain this step"; the "Estimated tax payment" mark on an owner draw and
the year-end facts; bulk actions on entries; the Getting started dismissals;
and invoice income entered by the kind of invoice (§5.6). M1 was accepted by
Bryan on the demo before it went.

- **Nine migrations,** applied in the waiting worker, all OK: `tenancy` 0012
  and 0013, `finance` 0003 to 0008, `billing` 0002.
- `finance` 0008 was added at the release, on Bryan's choice: production's
  chart had no "Retainers", so it adds one under "Client fees" for Executives
  Now and points recurring invoices at it. From the release on, payments on
  recurring invoices go to Retainers and on one-off invoices to Project fees
  with no setting touched.
- **§5.6's move is specified and not built.** Every invoice payment
  Executives Now recorded before Release 10 still sits on the "Client fees"
  parent. The move (each to Retainers or Project fees by its invoice's kind,
  closed months included, totals asserted unchanged) is in the spec under
  "The move, for books that already have invoice income on the parent". It is
  built and run only on Bryan's word, as part of a release, after a dry run.
- **Not done at Release 10:** nothing in it had been seen in a signed-in
  browser on production when it went out; production's database was not read
  afterwards; `/healthz` was sampled only from R3 on; the backup relied on
  was the 08:03 UTC dump, 17 hours old, with no fresh one taken.
- Recorded for later, not built: **"the monthly AI budget can be set to stop,
  not warn"** (M1 §12). Until then a person pressing a button is held only by
  the 20 a day below and, on the demo, by the key's own limit in the
  Anthropic console.

**P6 M2, the cash forecast, is built on `dev` in two stops and not released**
(`docs/p6_m2_cash_forecast.md`; its decisions table §12, the brief beside it
§12a, and an "As built" section for each stop).

| Commit | What |
|---|---|
| `a94c74e` | The M2 spec, and the runbook's Release 10 record |
| `849f854` | **Stop 1:** the forecast from known and regular lines, the card, the floor, the screen with 30, 90 and 180 days by week and 12 months, the dashboard line, the download, and the `forecast` module ("Cash forecast"; needs Bookkeeping; off for existing practices). Migration `finance` 0009 |
| `0abb177` | **Stop 2:** planned lines and what-ifs, changes to a line with undo, "how good it has been", "Explain this forecast", "Review with Claude", the setting "Include client names in AI explanations", and the demo's forecast data. Migration `finance` 0010 |

- Both migrations are additive with no data step, and are applied to the
  laptop's `execsnowhq_local`. Neither is in production.
- **Stop 1 was on the demo and timed there:** Forecast tab 110 ms median,
  dashboard line 88 ms, so no cache was added.
- **Stop 2 is pushed and not yet on the demo in any way that can be looked
  at.** The push deploys the demo by itself and the demo applies 0010 at
  start, but **that deploy was not checked**, and until the reseed the demo
  has the module off and none of the seeded forecast data.
- **Pressed AI calls:** "Explain this step", "Explain this forecast" and
  "Review with Claude" share one limit of 20 a day per practice and never go
  past the monthly AI budget. The worker's daily cap counts only what nobody
  asked for (decided 10/10).
- **Not proven:** nobody has seen any M2 screen in a browser; no real key has
  answered Explain or Review (a fake answers in the tests); nothing in M2 has
  run on real books.
- Tests at `0abb177`, by `scripts/gate.sh`: **2975 backend passed (3 skipped,
  2 xfailed), 971 frontend**, migration check and type check clean.

**The brief for the rest of P6 is `docs/p6_finance_expansion_brief.md`,**
saved verbatim from Bryan on 10/10. **It is the source for M3 and M4.** Where
a recorded decision in a spec differs from it, the decision holds (M2 §12a
shows how that was done for M2). The CPA's chart note for M4 is in M1 §5.4.

### The demo as it is set up

- **demo.getexecutivesnow.com**, Railway project `execs-now-hq-demo` (id
  `792ddb0f-a2fb-45a0-9034-fafca1d4d81f`), environment `production`, web
  service `execs-now-hq`, database `railway`. It deploys from `dev` on every
  push, applies its own migrations at start, and has **no worker**.
- **The practice is Summit Operations Partners,** fictional, owned by "John
  Carter", who signs in as `bryan.baker@getexecutivesnow.com` with the
  Internal Google client. Its books run January 2025 to today: 21 months
  reconciled and closed through September 2026, October in progress.
- **Mail goes only through the redirect.** `DEMO_MAIL_REDIRECT` on the demo
  service replaces every recipient with one address before a message is
  built, and it goes out from `DEMO_MAIL_FROM`. Empty, the demo sends
  nothing. The setting refuses to exist anywhere but the demo. Because there
  is no worker, **approving a digest on the demo sends it at once**, inside
  the request, and a digest whose window has passed is marked expired at the
  next page load. Production is unchanged by either.
- **A reseed empties the demo's database and rebuilds it, and keeps three
  things:** Django's own tables (sites, migrations and the rest of
  `demo.DJANGOS_OWN`), the owner's **Gmail connection**, and the practice's
  **Anthropic key**. The key's own limit in the Anthropic console is the
  guard on the demo's AI spend.
- **Changing a variable on the demo service** was refused to Claude Code by
  the permission check; variable changes go to Bryan as a copy-paste block.

**Reseeding, in three steps, each a paste-back:**

1. **The pre-check, read-only, run by Bryan.** Claude Code's own run of it
   was refused twice by the permission check ("production reads"), so it is
   handed over. Save the script below to a file, then in the Claude Code
   prompt:

   ```
   ! cd ~/projects/execs-now-hq && railway ssh -p 792ddb0f-a2fb-45a0-9034-fafca1d4d81f -e production -s execs-now-hq -- "echo $(base64 -w0 <the file>) | base64 -d | python manage.py shell"
   ```

   ```python
   import os
   from django.conf import settings
   from django.db import connection
   from django.db.migrations.executor import MigrationExecutor
   from apps.crm.models import GmailConnection
   from apps.tenancy.models import Tenant, TenantSecret
   from apps.tenancy import demo
   print("ENV", settings.APP_ENVIRONMENT, "| DB", settings.DATABASES["default"]["NAME"])
   print("COMMIT", os.environ.get("RAILWAY_GIT_COMMIT_SHA"))
   ex = MigrationExecutor(connection)
   print("UNAPPLIED", [str(m[0]) for m in ex.migration_plan(ex.loader.graph.leaf_nodes())])
   for t in Tenant.objects.all():
       print("PRACTICE", t.pk, t.slug, "| oauth_client", t.oauth_client, "| from", t.from_address)
   k = demo.kept_mail_connection()
   print("WOULD_KEEP", None if k is None else {a: k[a] for a in ("user_email", "email_address", "send_as_address", "oauth_client")})
   print("SECRETS", TenantSecret.all_objects.count())
   with connection.cursor() as c:
       for t in demo.DJANGOS_OWN:
           c.execute(f'SELECT count(*) FROM "{t}"')
           print("OWN", t, c.fetchone()[0])
   k = demo.kept_ai_key()
   print("AI_KEY would keep", None if k is None else {"owner_emails": k["owner_emails"], "last4 set": bool(k["last4"]), "cipher bytes": len(k["ciphertext"]), "verified_at": k["verified_at"]})
   ```

   These lines are cut from the script used on 10/8 to 10/10, which lived in
   a session's scratch folder and is **not in the repo**; the cut-down copy
   here has not itself been run.
2. **Read what comes back. Reseed only if all of these hold;** otherwise stop
   and say which does not:
   - `ENV` is `demo` and the database is `railway`;
   - `COMMIT` is the commit meant to be looked at, and `UNAPPLIED` is empty;
   - `WOULD_KEEP` is not `None` (the Gmail connection will be kept), and its
     `oauth_client` is what the seed is given as `--oauth-client`;
   - `AI_KEY would keep` is not `None`;
   - Django's own tables are there, with their counts noted to compare after.
3. **The reseed,** which Claude Code has been allowed to run, about three
   minutes:

   ```
   railway ssh -p 792ddb0f-a2fb-45a0-9034-fafca1d4d81f -e production -s execs-now-hq -- python manage.py seed_demo --database railway --ff-email bryan.baker@getexecutivesnow.com --oauth-client internal
   ```

   It prints its counts, which are reported back; for the forecast they are
   under `forecast` (cash today, the floor, the 90-day low, the first week
   under the floor, lines by kind, planned, what-ifs, changes, not counted,
   likely annual, months kept).

## Tomorrow's queue

In this order.

1. **Reseed the demo** onto `0abb177` by the three steps above. Before
   reading anything else, confirm the deploy itself: `COMMIT` is `0abb177…`
   and `UNAPPLIED` is empty, which is the first evidence that `finance` 0010
   applied there.
2. **Bryan's look at stop 2 on the demo.** First time any of it is in a
   browser, and the first real answers from Explain and Review. What he
   finds is fixed in M2, each fix its own commit, gate green.
3. **Empty forecast lists say "None".** **Done 10/12 (`c06279e`)** for "Not
   counted" and "Likely annual, to confirm", the two Bryan named; "What you
   have changed" and "How good it has been" still hide when empty. As it
   was written: Bryan's ask, not built. Which lists
   are meant (Known, Regular, Planned, Changes, Not counted, Likely annual)
   and whether a list that hides itself when empty should show instead is to
   be settled with him or from his look; today "Likely annual" and some
   others are not drawn at all when empty.
4. **A first-of-the-month snapshot job.** **Done 10/12:**
   `finance.keep_month_forecast`, daily at the practice's midnight, a no-op
   once the month's is kept (M2 spec, "As built: after stop 2"). No
   migration; **production gets the schedule only when `ensure_schedules` is
   run there after the release**, and the laptop's qcluster needs a restart
   and `ensure_schedules` to have it. As it was written: today the month's forecast is kept
   the first time the forecast is worked out in that month, so a month the
   owner never opens the app has no row in "how good it has been". The job
   takes it on the 1st for every practice with the module. It goes in the
   worker's schedules (`ensure_schedules`); it calls no AI; the lazy snapshot
   stays as the fallback. The demo has no worker, so its seed keeps taking
   them itself.
5. **Release M2,** on the word "release", by "Releasing a migration":
   `finance` 0009 and 0010, both additive, nothing destructive, so no dry
   run is owed, and any migration item 4 adds rides along. The module stays
   off for Executives Now until Bryan switches it on in the Practices area.
6. **M3's spec,** from `docs/p6_finance_expansion_brief.md`, in the shape of
   M1's and M2's: what it proposes in plain terms and a decisions table with
   a recommendation on each. No code until Bryan answers.

Still open behind these, in no order: §5.6's move for production's old
invoice income (above); a smoke check of Release 10 in a signed-in browser on
production; "the monthly AI budget can be set to stop, not warn".

## Next (as of 10/5, updated after Release 7; older than the two sections above)

In this order.

**0. Release 7 went out 2026-10-08 03:03 UTC (`main` = `dev` = `6627b03`,
then documents).** It carried everything that was on `dev`: the digest
schedule below, the "team" wording, and two rounds of portal, Tasks and Value
report work (invitations, the open goal, goal order, goal proposals, width,
buttons, the logo fallback). Seven migrations, record in the runbook. **Item 1
below was released without its laptop checklist**, on the owner's yes to the
dry run: the checklist is now a production smoke check, and Bryan still sets
Draft on to Friday 3:00 PM himself. Reminder emails are live;
`DIGEST_REMINDERS_ENABLED=false` stops them without a release.

**1. The digest schedule: ~~check it on the laptop, then release it~~ released
in Release 7; check it in production.**
(`docs/digest_schedule.md`; §12 is the as-built record. Built on `dev` 10/5 in
three phases, not released.)

- **Restart the laptop's qcluster first.** It does not reload code, and the
  tick is what drafts, marks late and sends reminders.
- Bryan runs the checklist on localhost:5200 (it is in the 10/5 chat):
  Settings → Digests with Draft on and Send on; Digests → "Generate now" with
  the send time in 2 minutes; Update this draft; Send now… with the whole
  email shown first; a digest going "Not sent on time" and being sent by hand;
  an approved digest staying on the screen; and the three reminder emails in
  Mailpit at http://localhost:8125 (ready, last call, not sent), none of which
  contains a digest's text.
- **If it passes, release.** This one has a migration that writes data, so it
  goes by "Releasing a migration" in the runbook **with a dry run of the data
  step and Bryan's yes before "release"**. `tenancy 0011` adds two columns to
  the practice and runs one `UPDATE` that gives each practice the day before
  its send day at the same hour, which is exactly today's behavior. The dry
  run prints each practice's before and after. `work 0006` and `crm 0032` ride
  along and run no SQL, so the worker will list three migrations as waiting.
- **Then Bryan sets Draft on to Friday 3:00 PM on his own practice in
  production** (Settings → Digests). The release deliberately does not choose
  it for him; until he does, Executives Now is draft Sunday 8:00 AM, send
  Monday 8:00 AM.
- **The same release carries** the "staff" to "team" wording (`c075766`) and
  the flaky Strategy test fix (`f9e8e04`). Neither has a migration.
- `DIGEST_REMINDERS_ENABLED=false` stops the reminder emails without a release
  if they turn out to be noise.

**2. Finish the v2 test session in production, then run a v3 one.**
The v2 test session for **Test Prospect** is in production and has been taken
as far as the diagnostic. Finish it from the diagnostic onward: the call, the
map, the PDF, and converting to a client. Then run a **v3** test session. This
is the rehearsal for **Cory Muscato's session on Thursday 10/8 at 1:00 PM**,
and it gates P3 part two phase 2 (custom sections): no part two code until both
are done and anything they turn up is fixed. The first real Claude call on v3
happens here.

**3. The profile picture bug.** On `feature/profile-picture` (commit
`7094dcf`), not on `dev` and not released. Adding a picture failed for Bryan
with an error saying the file was not the correct type, when it was.
**Waiting on Bryan's details: the file's type, its rough size, and the exact
wording of the error.** Nothing has been investigated yet. Its migration is
numbered `tenancy 0011`, which **now clashes with the digest migration** of the
same number on `dev`: when the branch is rebased onto `dev` it must be
renumbered to follow it (the laptop's database already has both applied, under
their different names).

### Where things are at the end of 10/5

- **Releases 5 and 6 are live.** Production is `main` at `e4222f6`. Release 5
  (`31286cf`): the Pipeline board, clickable rows, the Notes grid, the top bar
  with Sign out and the staff session rules, Settings by role, and Profile
  with the editable name. Release 6: sign-in wording, the practice address
  chosen by the owner, "Mark as a client" with its undo, and the digest day
  and time. Both passed Bryan's production smoke checks. Neither had a
  migration.
- **Bryan's production digest schedule is send Monday 8:00 AM.** Production
  still drafts a fixed 24 hours before, so his weekly digests are written
  **Sunday 8:00 AM** and are not sent unless approved by Monday 8:00 AM. That
  holds until the digest release in item 1 and his change to Friday 3:00 PM.
- **Shawn (Blue Sky Business Consulting) is set up on the beta.** Bryan is
  telling him about the new sign-in wording ("Practice sign-in"), "Mark as a
  client", and that **his strategy template needs two rated items**. **Any
  staff Shawn invites must be added as Google test users first**, or Google
  will refuse their sign-in while the app is unverified
  (`docs/google_verification.md`). His feedback and what was done about each
  item is in `docs/beta_feedback.md`.
- **Still open:**
  - the `/hq` homepage copy, needed for Google verification;
  - connecting a second mail account or a separate inbox (roadmap; needs its
    own spec; `docs/beta_feedback.md`, item B);
  - stage automations offered as a prompt when a card moves (roadmap;
    `docs/ui1_pipeline_board.md` §8);
  - two-factor authentication (roadmap;
    `docs/ui3_top_bar_settings_profile.md` §10);
  - UI 3 phase 5, pictures wherever initials show (after the picture bug).

### Branches at the end of 10/5

| Branch | Holds | State |
|---|---|---|
| `main` | Releases 1–6 | Live in production, at `e4222f6` |
| `dev` | `main` plus: the "team" wording, the flaky test fix, the digest schedule (three phases, with `tenancy 0011`, `work 0006`, `crm 0032`), and documents | **Unreleased.** Pushed. The demo deploys from it, and applies these migrations to its fictional data when it starts |
| `feature/profile-picture` | The profile picture (UI 3 phase 4) and its own `tenancy 0011` | **Unreleased, held for the bug.** Pushed. One commit on top of `31286cf`; needs rebasing onto `dev` and its migration renumbered |
| `backup/dev-2026-10-05` | A copy of `dev` as it was before the picture was moved off it | Nothing that is not on the two branches above. Safe to delete once the picture is released |

The laptop's `execsnowhq_local` has every `dev` migration applied, **and** the
picture's column from when that branch was on `dev`; `dev`'s code ignores it.

## What this is, in one paragraph

Execs NOW HQ is a multi-tenant SaaS for fractional executives, built by the
owner (Bryan Baker, Executives Now, an operations fractional; Noble Rose LLC)
with Claude Code (CC) doing the coding and this chat doing product direction,
review and the prompts CC receives. Django 5.2 / DRF / Postgres / Django-Q2
(ORM broker, no Redis); React + Vite + TypeScript; WeasyPrint PDFs; the Claude
API; Google (Gmail send and read, Drive read, Speech-to-Text); GCS for files
and backups. **Production runs on Railway at app.getexecutivesnow.com since
the cutover on 9/30.** Repo github.com/bbakersc55/execs-now-hq: work on
`dev`, release to `main`.

## The three environments, and their rules

| | Production | Demo | Laptop |
|---|---|---|---|
| Where | app.getexecutivesnow.com (Railway project `execs-now-hq-live-app-no-testing`) | demo.getexecutivesnow.com (Railway project `execs-now-hq-demo`) | `~/projects/execs-now-hq` |
| Code | `main`, only on the word **"release"**, full suite green | `dev`, every push | `dev` |
| Data | the real practice | a fictional practice (Summit Operations Partners), seeded | **`execsnowhq_local`**: a scrubbed copy of production (B7) |
| Worker | the Railway `qcluster` service | **none**; the demo sends nothing and reads no mailbox or Drive | a local qcluster is fine on `execsnowhq_local`; never on `execsnowhq_dev` |
| Migrations | **only by "Releasing a migration"** (runbook): confirm the newest backup, release, apply in the waiting worker with `railway ssh --service qcluster -- python manage.py migrate`, redeploy web (`railway redeploy --service execs-now-hq -y`) | applied by web at start (`APP_ENVIRONMENT=demo` only) | CC applies when `.env` names `execsnowhq_local` and the suite is green; no backup needed |
| Backups | nightly 08:00 UTC (02:00 MT), Railway cron → `gs://execs-now-hq-db-backups/execsnowhq_prod_*` | none needed | none needed: `./scripts/refresh_dev_from_prod.sh` rebuilds it from the newest production dump, scrubbed |
| Files | `gs://execs-now-hq-media` | its own demo bucket (refuses production's) | `STORAGE_BACKEND=local` (`media/`): production's files are not on the laptop |

- **`execsnowhq_dev`** (the laptop's pre-cutover database) is the fallback until
  runbook **C12, about 10/14**. Then the owner says so and it's deleted (dry
  run first). Nothing points at it.
- **The release sequence is proven** (Release 2, 10/3, P1 + P2, 7
  migrations): push to new code serving took **4 min 22 s**, and the **old web
  kept serving throughout** (polled every 5 s, every response 200). The worker
  paused about 68 s. Releases 3 and 4 the same day took 2 min 10 s and 2 min
  28 s. Recorded in `docs/phase7_cutover_runbook.md`.
- **The demo is reached without relinking the CLI**, which stays linked to
  production: `railway ssh -p <demo project id> -e production -s execs-now-hq --
  <command>`. Check `$APP_ENVIRONMENT` is `demo` in the same command.
- Laptop session (five tabs): see `docs/05_dev_environment.md` §8. Tab 1 runs
  `gcloud config configurations activate execs-now-hq`, `git pull`, the
  installs, `migrate` and `ensure_schedules`; then runserver 8100, qcluster,
  Vite 5200 and Mailpit 8125. The old daily `backup_db.sh` is no longer part
  of it.

## Where it stands

| | State |
|---|---|
| Modules 0.5–6 | Built and in use; details below in "Open threads" |
| Phase 7 cutover | Done 9/30 (Release 1); B7 laptop move done 10/2 |
| **P1** vocabulary, roles, branding | **Released 10/3** |
| **P2** Practices admin and onboarding | **Released 10/3**; Blue Sky created and its owner invited 10/3 |
| **P3** strategy template builder and session v3 | **Released 10/3 (Release 4, `main` at `0a07322`)**, phases 1–5; **no screen seen in a browser yet**; the demo dry run was waived |
| **P3 part two** custom sections, AI per section, per-session rewordings | **Spec approved 10/3** (`docs/p3_part2_custom_sections_ai.md`); **phase 1 done** (v3 pinned by 43 golden files); phase 2 waits on the two test sessions |
| **UI 1** Pipeline board, clickable rows, Notes grid, Work outlines | **Released 10/5 (Release 5, `main` at `31286cf`, no migration)**. Spec and UI backlog: `docs/ui1_pipeline_board.md`. Seen by Bryan on the laptop; **not yet smoke-checked in production** |
| **UI 3** top bar, Sign out, staff session rules, Settings by role, Profile (name) | **Phases 1–3 released 10/5 (Release 5)**. Spec: `docs/ui3_top_bar_settings_profile.md`, D1–D12 accepted |
| **UI 3 phase 4** profile picture | **Built, NOT released.** Commit `7094dcf` is on the branch **`feature/profile-picture`** (on GitHub), one commit on top of `31286cf`. **It is not on `dev`**, which was rebuilt without it on 10/5 so the rest can be released and the demo never gets the broken control. Migration `tenancy 0011` (one nullable column, `membership.avatar_id`) is still applied to `execsnowhq_local`; `dev`'s code ignores the extra column. Held back for the upload bug. To bring it back once fixed: rebase the branch onto `dev`, and if `dev` has gained a `tenancy` migration by then, renumber 0011 to follow it. `backup/dev-2026-10-05` on GitHub is the old line of `dev`, kept as a copy |
| **Beta feedback, Shawn 10/5** (`docs/beta_feedback.md`) | **Released 10/5 (Release 6, `main` at `e4222f6`, no migration):** "Practice sign-in" / "Client sign-in"; the practice address chosen by the owner (own email allowed); "Mark as a client" and its undo; digest day, time and time zone with a one-time prompt. No migration |
| UI 3 phase 5 pictures wherever initials show | Not started |
| **Digest schedule** Draft on / Send on, Update this draft, Send now, late, reminder emails | **Built on `dev` 10/5 (`21a3be2`, `c37f101`, `9eac353`), NOT released.** Spec and as-built: `docs/digest_schedule.md`. Release needs the dry run of `tenancy 0011`'s data step and Bryan's yes. Not seen in a browser by anyone yet |
| "Staff" to "team" wording; flaky Strategy test fix | **On `dev` (`c075766`, `f9e8e04`), NOT released**; they go with the digest release |
| **P6 M1** Bookkeeping: sub-categories, the CPA's chart, reconciliation, month close | **Released 10/10 Mountain (Release 10, `main` at `a4037fb`, nine migrations).** §5.6's move of old invoice income not built. See "Tonight's state" |
| **P6 M2** cash forecast | **Both stops built on `dev` (`849f854`, `0abb177`), NOT released.** Stop 2 not yet looked at on the demo. See "Tonight's state" |
| **P6 M3** | Not specified. Source: `docs/p6_finance_expansion_brief.md` |
| **Strategy document redesign** (S2) | **Built on `dev`, NOT released** (needs `strategy 0019`, `tenancy 0016`). P3 spec §10 |
| **P6 M4** personal finance | **Spec** `docs/p6_m4_personal_finance.md`. **Stop 1 built on `dev`, NOT released** (needs `finance 0013–0015`, `personal 0001–0002`). Stops 2–4 not built |
| P4 billing | **Spec written** (`docs/p4_billing.md`), ten decisions open, no code |
| Microsoft 365 transport | **Mail transport built on `dev` 10/27** (`docs/m365_transport.md` §9–10); OneDrive notes and Microsoft sign-in not built |
| Backlog, built 10/3, **released 10/3 (Release 3)** | dashboard blocks drag across rows; "Not duplicates" on Merge duplicates (migration `crm 0031`); remove an accepted diagnostic question |

Tests on `dev` at the end of 10/5 (`9eac353`, with the digest schedule):
**2361 backend passed (3 skipped, 2 xfailed), 683 frontend**, goldens
unchanged, real-session fingerprints 4 identical.

Tests as of 10/5, on the released commit `e4222f6`: **2280 backend passed (3
skipped, 2 xfailed), 665 frontend**, goldens unchanged, real-session
fingerprints 4 identical. (`feature/profile-picture`, at `7094dcf`, was 2250
and 649 when it was built on the earlier base.)

Tests on `dev` as of 10/3, after P3: the backend suite green (P3 added 65
tests across four files), **566 frontend**. The
tenant-isolation and role-boundary families are registries that fail on an
unregistered model; the isolation family now includes the platform owner.

### P1 in brief (`docs/p1_practices_vocabulary_branding.md`)

- **Vocabulary:** a tenant is a **Practice**. Roles are shown by name:
  practice owner (FF), associate (CF), assistant (VA), client owner (FCC),
  client team member (ECC). Codes stay in code and data. Guard tests fail on a
  role code or "tenant" in readable text.
- **Branding per practice** (Settings → Branding, practice owner only): display
  name, logo, mark (favicon and email sign-off), primary and accent colors,
  email footer.
  - **Contrast rules:** primary vs white ≥ 4.5 and accent vs primary ≥ 3
    block a save; accent vs white only warns, and the accent is never used
    for text on white.
  - **Unbranded default:** an unbranded practice shows its name over neutral
    grays, with an initials mark.
  - **Where it applies:** the portal, client emails and PDFs. Staff screens
    keep the product look and show the practice name under the wordmark.
- **The product favicon** comes from `assets/brand/mark-transparent.png`,
  derived from the owner's `mark.png` (original kept).

### P2 in brief (`docs/p2_practices_admin_onboarding.md`)

- **Platform owner** = the owner's own sign-in (set in production 10/3 with
  `set_platform_owner`). The sidebar switch goes between "Executives Now" and
  "Practices". In the Practices area **no practice is bound**: it shows each
  practice's record and totals, and the feedback staff send, never anything
  inside a practice (`docs/data_and_the_platform_owner.md`).
- **Practices:**
  - **Create:** sets your defaults (AI $50 a month and $5 a day unattended,
    digests held, no strategy template, neutral brand, never Executives Now's
    addresses).
  - **Invite owner:** sends only when you press it, and is refused while the
    practice's Google client isn't set up.
  - **Archive / unarchive:** archiving signs everyone out, stops the jobs and
    keeps the data.
- **Signed-out pages** name no practice. Only an emailed link names one
  (`?via=` token), and the tab shows the product icon until the practice is
  known.
- **The beta agreement** (`docs/legal/beta_agreement_v1.md`) gates a practice
  owner on the server until accepted; the acceptance records a hash of the
  text.
- **Getting started:** a seven-item checklist on the practice owner's
  dashboard, computed from the practice's own data.
- **Feedback button** on every staff screen; it goes to the platform owner.
- **Two Google OAuth clients** (D1):
  - **Executives Now** keeps its Internal client.
  - **Outside practices** use a second client, External/Testing, in a new GCP
    project: staff are added as test users, and connections expire every 7
    days until Google verifies the app.
  - **Staff sign-in is email-first:** the address decides which client.

### P3 in brief (`docs/p3_strategy_templates_session_v3.md`)

- **Three template formats, side by side.** Classic, v2 ("Operations —
  focused") and **v3**, made in the builder. A session keeps the format it was
  created with, frozen in its snapshot. Nothing converts one into another.
- **The builder** (Strategy → Manage the templates → New template; practice
  owner only): eight parts in session order.
  - The practice's own pre-call questions, rated items with labels, fixed
    diagnostic questions, mirror questions, values, the two paths and scope.
  - Settings per template: diagnostic questions per session (1 to 8, default
    3), the rating scale line, each path's words on the PDF, and how Claude
    describes the practice.
  - "What they value" can be taken out. A template needs two rated items to be
    **ready to run**; one that is not ready cannot start a session.
- **A v3 session:** pre-call questions, ratings on the call, a diagnostic
  proposed from the pre-call answers (plus "Propose from the ratings" and "Add
  a question" by hand, eight at most), the mirror under its own questions, the
  five-row card map, the two-page PDF with the template's own chips, labels and
  path copy. Conversion and prep are the existing code.
- **Every AI output still lands as proposed.** A rejected map row or
  diagnostic question is told to Claude and not proposed again.
- **v2 is pinned.** `tests/test_strategy_v2_golden.py` holds 34 golden files
  each for a classic and a v2 session, and
  `scripts/strategy_session_fingerprints.py --check` compares the real sessions
  on the laptop against a baseline. **Both must stay identical; a golden is
  never regenerated to make a test pass.**
- **"Restore from seed" is refused** (and not shown) for a practice with no
  classic or v2 template, so another practice cannot take the Operations
  questions.
- **Deferred from P3, now in part two:** custom sections; adding, removing and
  reordering sections; talk tracks; starting from a copy of a classic or v2
  template; the pre-call form preview in the builder; next-step sentences in a
  v3 covering note.
- **v3 is pinned too** (part two, phase 1): `tests/test_strategy_v3_golden.py`,
  43 files for a builder template and one session from it. They must stay
  identical for a template that uses no part two feature.
- **Found and left alone, for the owner to decide:**
  - Duplicating "Operations — focused" in the old editor gives a *classic*
    copy. Do not duplicate it before 10/8.
  - On a card map (v2 and v3) the mechanics note never prints, whatever its
    PDF flag says.

## Blocked on the owner

1. **Blue Sky Business Consulting** (blueskybizconsulting.com, owner Shawn):
   **the practice is created and the owner invitation is sent (owner, 10/3).**
   **Bryan meets Shawn Monday 10/5 in the afternoon.** For that meeting:
   - Shawn signs in under Staff with Google, passes Google's unverified-app
     warning, and accepts the beta agreement.
   - Branding is Shawn's own to set (Settings → Branding); the mark must be a
     **square PNG, at least 64 × 64 px, up to 500 KB**.
   - He connects Gmail, enters his Anthropic key, and reconnects Google every
     7 days until the app is verified.
   - His first template is built in the builder (Strategy → Manage the
     templates → New template). "Restore from seed" is not offered to him.
   - Any staff he adds must be test users on the External client first.
2. **Google verification** (`docs/google_verification.md`), the owner's steps:
   - **Steps 4–6 are done (owner, 10/3):** the consent screen and the External
     client exist, its two variables are in production on web
     (`execs-now-hq`) and `qcluster`, and Shawn is a test user.
   - **Open before step 7** (the demo video, which opens on that page): the
     `/hq` homepage copy, and the privacy policy beside it (drafted; have a
     lawyer read the policy).
   - Then record the demo video (script drafted) and submit with the drafted
     scope justifications.
   - Answer Google's emails, then the annual CASA assessment for the
     restricted scopes, then publish.
   - Scope classifications and costs are marked to confirm in the console.
3. **P4 and Microsoft 365 decisions** (the tables at the end of each spec).
5. **C12** (about 10/14): say the word, and `execsnowhq_dev` is deleted with a
   dry run.

## Rules and decisions that live outside the repo docs (or are easy to miss)

- **Every AI output and every client email goes through a human.** Review
  queues everywhere; `hold_all_digests` ON; magic links and PIN resets are the
  deliberate direct sends. Platform mail (invitations, feedback notices) goes
  through Executives Now's Gmail and its Outbox.
- **Nothing sends without the full body on screen** (incident 9/22). **A
  rewording never changes a question's shape.**
- **White-label:** a client never sees the product's name. Signed-out pages
  show the product icon but no product name; a practice's own surfaces wear its
  brand.
- **Migrations:** SQL shown before generating, always.
  - **Laptop:** applied by CC on `execsnowhq_local` once the suite is green,
    destructive or not.
  - **Production:** only through the release sequence, after that day's
    backup.
  - **Demo:** migrates itself at start.
  - Never a migrating start command for production.
- **Branches:** work on `dev`; `main` only on "release" with the full suite
  green at the merged commit.
- **Snapshot rule:** a strategy session freezes its template at Start.
- **Goals → Projects → Tasks**, three levels; clients create tasks and projects,
  never goals. **Percent-of-tasks-done is never a headline.**
- **Stakeholders are contacts**, not users; digests reach contacts without
  logins.
- **AC-3.5 faithfulness:** every Claude narrative asserts nothing absent from
  its input.

## Gotchas that cost time before

- **qcluster does not reload** on code changes; restart it after a backend
  commit or migrate. `runserver` does reload: a model change breaks the dev
  server until its migration is applied.
- **Production's web service is named `execs-now-hq`**, not `web`.
- `railway ssh` reaches only an active instance. The waiting worker is how a
  migration reaches production; a shell in old web would run old code.
- **A refused web deployment shows FAILED, and the old one keeps serving** until
  web is redeployed after the migration.
- Hard-reload Vite before calling a frontend change broken. `pip install`
  after pulls.
- On the laptop, mail goes to Mailpit unless the address is on the dev
  allow-list (`.env` plus Email settings).
- **Google OAuth:** the Internal consent screen accepts getexecutivesnow.com
  only. The External client is for everyone else and has Testing mode's 7-day
  expiry until verified. `gmail.settings.basic`, `gmail.readonly` and
  `drive.readonly` are (to confirm) restricted scopes, which means CASA.
- **GCP** project `execs-now-hq`: buckets `execs-now-hq-db-backups` and
  `execs-now-hq-media`; the app uses the service-account key (Railway:
  `GOOGLE_SA_APP_JSON`), backups the backup service account. On the laptop,
  `gcloud auth login` expires: run `! gcloud auth login` when a gcloud step
  fails with "Reauthentication failed".
- **Secrets:** `FIELD_ENCRYPTION_KEY` is in the owner's password manager;
  losing it loses every stored token and key.
- **Test data:** Acme Facilities and Noble Baker are test rows in production;
  keep them out of external demos. "Fake Practice, LLC" exists only on the
  laptop and goes with the next refresh from production; leave it.

## Open threads

1. **Phase 6 live checks** wait on a real reply on an app-started thread.
   Confirm `gmail.readonly` was granted by reading `GmailConnection.scopes`, not
   by memory.
2. **Brett Murray, Grime Fighters:** the strategy session ran 9/29 as planned,
   and the map and PDF were sent the same day. **Proposal pending, no decision
   yet.** That is one of the two real sessions the exit criteria ask for.
   Module 4B's manual checks still need real goals with measurements (Brett, if
   he signs).
3. **Referral-touch drafts** were scheduled to appear on 10/7 for approval.
4. **Meeting ingestion:** live pickup of a brand-new Google Meet meeting had not
   been observed at last check.
5. **Not seen in a browser yet:** P1 (Branding screen, portal colors), P2
   (Practices, switcher fix, agreement, checklist, feedback), the three
   backlog items, and **all of P3** (the builder, the v3 live view, the v3
   PDF, and that the v2 screens look as they did). The click-by-click checklist
   for one v3 and one v2 session is in the 10/3 chat; the demo is ready for it
   ("Operations — focused" is its default, migration applied), and needs an
   Anthropic key entered on its AI usage screen.
6. **Cory Muscato, Thursday 10/8 at 1:00 PM:** his session is created in production on
   "Operations — focused", **with the form not sent**. It was created before P3
   was released, so its questions were frozen first. Bryan emailed Cory a
   questionnaire some time ago and has **no reply yet**. Run it on v2 as
   planned.
7. **No real Claude call has been made on v3.** Every P3 test scripts Claude;
   how the model words v3 diagnostic questions and rows is unseen until the
   two test sessions in production ("Next", above).
8. **Small items, open, each the owner's to decide:**
   - The v2 **"Six Key Components"** label wording (the live view's summary
     card and the PDF heading say six; "Operations — focused" rates five).
   - The **mechanics note does not print on a card map** (v2 and v3), whatever
     its PDF flag says.
   - **Duplicating "Operations — focused"** in the old editor gives a
     *classic* copy. Do not duplicate it before 10/8.
   - The **`/hq` homepage copy**, needed before Google verification step 7.
   Any change to the first three touches v2, so it moves the v2 goldens and
   needs the owner's yes before they are regenerated.

9. **From Release 5 (10/5):**
   - **Staff session rules are live:** quitting the browser signs staff out
     (not when the browser restores its last session), and 12 hours without a
     click, key or scroll signs them out; background refreshes do not count.
     **Client portal sessions are unchanged (30 days)**, waiting on Bryan's
     decision; the recommendation is to leave them.
   - **"Act as a colleague" is the client owner's control only.** Staff view a
     client's portal with "View portal as…". **Nobody can view the app as an
     associate or assistant**; that would be a new permission, not specced.
     The associate's and assistant's menus and Settings are covered by tests,
     not seen by eye.
   - **The flaky test below is fixed** (`f9e8e04`, 10/5): the same three
     steps now run before Apply. Kept here for the history.
   - **A flaky frontend test, not an app fault:** `session prep > ticks all,
     then unticks one, before applying` in `Strategy.test.tsx` failed once in
     a full run. Its last three lines act on the session screen after "Apply"
     has navigated away; the test's one-route router reopens the screen as a
     session called "template", and the control is briefly absent. Reproduced
     on demand, passes 15 of 15 alone. Fix when convenient: move those three
     lines before the Apply click. The test and the screen are unchanged from
     Release 4.
   - **Notes:** a locked note is found by every filter and by its typed title;
     its contents never match. The open-note page is two columns up to 1760px.
   - **Pipeline:** a column loads 100 cards, then "Show more" loads the rest
     in one response; fine for Beta, revisit for a column in the thousands.

## Roadmap (recorded, not scheduled)

- **From 10/5, recorded in the UI specs:** per-stage automations offered as a
  prompt when a card moves, including calendar events and nurture campaigns
  (`docs/ui1_pipeline_board.md` §8); two-factor authentication
  (`docs/ui3_top_bar_settings_profile.md` §10: staff get it from Google
  Workspace's 2-Step Verification; client users are the gap).

- **P3 part two** (`docs/p3_part2_custom_sections_ai.md`), which takes in the
  items P3 deferred: custom sections and talk tracks, AI per section,
  per-session rewordings and the form preview, the PDF and covering note,
  starting from a copy. Two releases.
- **Then**, in this order: P4 billing, Microsoft 365 transport per its spec,
  the campaign/sequence editor, task dependencies, private tasks, notes stacks,
  Google Calendar, an in-app AI helper (inbox triage first), other AI models
  through an integration layer, dark mode, per-practice labels for
  Goal/Project/Task, and a multi-site service-business strategy template.
- **Post-Beta modules**, in `CLAUDE.md`'s order: invoicing (P4 §2) → basic
  financials → e-signature → simple HRIS → connectors → product billing and
  self-serve onboarding. The HRIS is now P9, the People Command Center
  (`docs/p9_people_hris.md`, decided 2026-11-12), placed by the build order
  in "2026-11-12, late: where things stand".

## Beta exit criteria (from the build plan)

5 real digests approved and delivered, 2 real strategy sessions end to end
with a PDF sent, 10 real meeting proposals reviewed with the approve/reject
rate reported (27 reviewed on 9/26: 18 approved, 9 rejected), a backup
restored at least once (done), all mandatory test families green.

## How we work (keep this rhythm)

- The owner runs everything through copy-paste blocks with a stated target
  (terminal, Claude Code, Railway shell). A separate Aris project must never
  be touched.
- CC finishes a unit, commits on `dev`, pushes, and reports: what's tested
  end to end versus written but not exercised, and anything not seen in a
  browser. The owner reviews several units at once.
- Prompts to CC are specific: the gap, the rule, the test, "commit, stop".

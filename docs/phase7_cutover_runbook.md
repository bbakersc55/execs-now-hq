# Phase 7 — Cutover runbook: laptop → Railway

*Written 2026-09-29. Preparation only: nothing below has been run. Nothing has
been deleted and the app has not moved.*

> **Three environments (owner, 2026-09-29, later the same day).** This replaces
> the separate staging service the first version described:
>
> | | Where | Deploys from | Database | Worker | Email out | Drive / mailbox |
> |---|---|---|---|---|---|---|
> | **Local** | the laptop, debug | the working tree | `execsnowhq_dev` now, `execsnowhq_local` after cutover | the owner's tab | Mailpit (+ the allow-list) | yes |
> | **Demo** | `demo.getexecutivesnow.com` | `dev` | its own, seeded (`manage.py seed_demo`) | **none** | **only to its redirect** (2026-10-08, below) | **none** |
> | **Production** | `app.getexecutivesnow.com` | `main`, on "release" | its own | yes | yes | yes |
>
> The demo's "none"s are enforced in code by `APP_ENVIRONMENT=demo`
> (`config/environment.py`), not left to how Railway happens to be set up. It
> sends mail to a backend that discards it; Drive polling, the inbox poll,
> "Sync now" and both Google connects refuse; `qcluster` refuses to start; it
> refuses the production media bucket; staff see a "Demo" banner. **Both Railway
> environments, both DNS records and both sets of OAuth URIs are set up in the
> same pass (A1–A4).**

This is the runbook for the move described in `04_build_plan.md` Phase 7. The
build plan says **what** the move involves and why. This document says **who does
what, in what order**, and what has to be true before the next step starts.

- **Part A** lists the owner's steps, in the order they happen.
- **Part B** lists Claude Code's steps, in the order they happen.
- **Part C** is the combined timeline, showing how A and B fit together.
- **Part D** is the post-cutover verification list.
- **Part E** is the test data to delete before the move. **It needs your
  confirmation, row by row.**

Every step is marked **[proven]** (done and checked), **[built, not run]**,
**[to run]** or **[to build]**. As of 2026-09-29: B0 proven; B1, B3, B4 and B7
built and tested locally, not run on Railway; B5 proven on the laptop;
everything else to run.

---

## State at 2026-09-29, evening

**Done by the owner:** A0 (the ruleset on `main`); A1 as **two Railway
projects**, not two environments in one: `execs-now-hq-live-app-no-testing`
(branch `main`) and `execs-now-hq-demo` (branch `dev`), each with Postgres and a
web service; A2 (custom domains `app.` and `demo.getexecutivesnow.com` on port
8080, CNAME and TXT at GoDaddy); A3 (the "Execs NOW HQ" OAuth client carries
both hosts). **Not yet done: A4a (the backup service account) and A4b (the
demo bucket and service account).** Neither exists in GCP.

**Done by Claude, and checked:**

| Step | Result |
|---|---|
| Part E deletions | **Applied 18:08 MDT** after a fresh backup (`execsnowhq_dev_20260929_180818`) and a dry run: E1 8 rows, E2 8, E4 5, E5 24 (Steven Paul and his session, confirmed by the owner), E6 22 = 67, each group audited. Hj hj kept. |
| gunicorn | Pinned to 8080 (`scripts/start_web.sh`, `Dockerfile`). |
| Postgres versions | Production came up at **18**. The demo's image had been changed to 16 over an 18 data directory, so **it could not start**; set back to 18. Both are 18 now, and the image's `pg_dump` is 18. |
| Railway settings | Config-as-code is **deprecated** on Railway, so each web service's settings (Dockerfile, start command `scripts/start_web.sh`, health check `/healthz`, restart on failure) were applied through Railway's API. `railway/*.json` are the written record. |
| First deploy on an empty database | `migrate_if_empty` builds the schema only on a database with no migrations and no tables. Anywhere else a deploy refuses to start with a migration unapplied. |
| **Demo** | **Live at `https://demo.getexecutivesnow.com`**, from `dev` (the service had been on `main`; switched). Schema built, `/healthz` 200, the app and its assets served, sign-in route up. Variables set; see "Variables" below. **Not seeded**: the seed stores a PDF, and the demo bucket does not exist yet (A4b). |
| **Production web** | Variables and settings set. **Still failing to deploy, as expected**: `main` has no Dockerfile until the owner says "release". |
| **Rehearsal (C4)** | **Passed.** Laptop dump (9.7 MB) restored into a throwaway Postgres 18 in 32 s, no errors. Row counts, the same dump loaded locally vs the throwaway: 96 tables, 6,867 rows, 0 problems (and the same against the live laptop). **Decryption: 2 of 2 secrets** (Anthropic key, Gmail token), checked from the laptop against the throwaway with the laptop's own key, so **the production key never went to Railway**. Dump to restore to checks took 61 s. The throwaway database was then deleted and the dump shredded. |

**The freeze will be short:** the rehearsal suggests about a minute of dump and
restore, plus the checks.

### Release 1, 2026-09-30 02:49 UTC

- **"release"**: the full suite green on `dev` at `b72a671` (1,886 backend,
  478 frontend), `main` fast-forwarded to it. **Production deployed from the
  Dockerfile, built its schema on the empty database, and `/healthz` returns
  200.** The earlier localhost:5432 crash was the pre-Railway `main`, deployed
  before `DATABASE_URL` existed; settings were never at fault (now pinned by a
  test).
- **The owner's secrets had been staged, not deployed**, in both projects
  (Railway holds dashboard edits until "Deploy"). Committed through the API.
  Checked by fingerprint, not value: production's `FIELD_ENCRYPTION_KEY` and
  `GOOGLE_OAUTH_CLIENT_SECRET` **match the laptop exactly**; its service-account
  key is `execs-now-hq-app`, the demo's is `demo-app`. The demo's
  `GOOGLE_OAUTH_CLIENT_SECRET` had not been entered; set from the laptop's
  `.env` (the same OAuth client).
- **Demo seeded** (`seed_demo`, inside the container): Summit Operations
  Partners, 3 clients, 3 prospects, 3 digests waiting, 1 strategy session with
  its PDF in `execs-now-hq-demo-media`, 2 meeting proposals. Nothing written to
  the production bucket.
- **Backup cron (B4/C10) running, ahead of plan**: service `backup` in the
  production project, `scripts/backup_db_railway.sh` at `0 8 * * *`, as
  `backup-writer`. One run forced (schedule briefly every 5 minutes, then put
  back): `pg_dump` 18.6, 38.6 KB dump uploaded as
  `execsnowhq_prod_20260930_025522.sql.gz`, media copy and prune OK. The key
  file on the laptop was shredded after it was stored.
- **Not yet created: `qcluster`** in production. It is created at C9, after
  the cutover checks, not before.

**Next is the freeze (C6), which starts with the owner.**

### Cutover, 2026-09-30 ~02:58–03:01 UTC (C6–C7)

- **C6:** the owner stopped the laptop worker, dev server and Vite. Checked: no
  process, 0 queued jobs, no note transcribing or drafting. One file, the
  15 May note, had been left in `parsing` by the old worker at 15:43 UTC. The
  new poll never retries that state, so it was marked failed and needing a
  person (`auto_parse_failures=2`, 54 failures before the cap). It shows under
  "Couldn't be read" with Read again.
- **C7.1–7.2:** final dump 9.74 MB. Production's database was checked to hold
  only the rows the schema build makes (permissions, content types, migration
  records, the site row), then its schema reset and the dump restored: 40 s,
  no errors, through a temporary TCP proxy deleted straight afterwards.
- **C7.3:** the job queue was already empty; schedules kept (9). `ensure_schedules`
  runs at C9 with the worker.
- **C7.4 gate: 96 tables, 6,867 rows, 0 problems**, laptop vs production.
- **C7.5: `hold_all_digests` is ON.** Decryption on production, with its own
  key: **2 of 2** (Anthropic key, Gmail token). Daily AI cap $5.
- **C7.6:** web restarted on the restored data: "Migrations are current", 200.
- Freeze to live: **3 minutes**. The dump and credentials were shredded.

**The laptop's `execsnowhq_dev` is now the two-week fallback. Do not start the
laptop worker or dev server against it**: it still holds working Gmail and Drive
tokens, and a laptop worker would poll alongside production (B7 moves the
laptop to a separate scrubbed database).

**Next: C8, the owner's re-consent and D-checks 1–5**, then C9 (the worker).

### C8–C9, 2026-09-30 ~03:10–03:35 UTC

- **C8 (owner):** Gmail reconnected, Drive watch confirmed (after the
  Disconnect was undone), a test message to `bbakersc1@gmail.com` delivered
  from `info@getexecutivesnow.com` at 03:18:45, and the reply reached the
  owner's inbox. **The magic-link check could not be done:** production's
  signed-out screen had no client sign-in form. Fixed on `dev` (35bfe23); it
  reaches production at the next release. **Reply collection is not granted:**
  the reconnect did not include `gmail.readonly`, so the inbox poll reports
  "not connected". Cause: the Email settings screen had no reply-collection
  tick — the API accepted the flag but nothing sent it, so neither the laptop
  nor production ever held the scope. Tick added on `dev`; after the next
  release, redo A6 step 2.
- **C9:** `hold_all_digests` confirmed ON; `ensure_schedules` realigned the 9
  schedules. Service `qcluster` created in production from `main`
  (`scripts/start_qcluster.sh`, restart on failure, no domain). Its variables
  are Railway references to the web service's, so nothing was pasted twice (the
  encryption key's fingerprint matches). **First cycle, 03:31:48: every job
  succeeded** (tick, Drive poll, import step, inbox poll, notes), 0 failures, 0
  AI calls, 0 digests generated, nothing sent (the one message in the window is
  the owner's test, 13 minutes before the worker started).

### Variables

`*` = set by Claude. A generated secret was piped straight into Railway and
never displayed. **You paste only the four marked ☐.**

**Production, web service `execs-now-hq`:**

| Variable | Value |
|---|---|
| `APP_ENVIRONMENT`* | `production` |
| `PUBLIC_BASE_URL`* | `https://app.getexecutivesnow.com` |
| `APP_ROOT_URL`* | `/` |
| `DJANGO_DEBUG`* | `False` |
| `DJANGO_ALLOWED_HOSTS`* | `app.getexecutivesnow.com,healthcheck.railway.app` |
| `DATABASE_URL`* | `${{Postgres.DATABASE_URL}}` |
| `DJANGO_SECRET_KEY`* | generated |
| `GOOGLE_OAUTH_CLIENT_ID`* | from the laptop's `.env` |
| `GOOGLE_CLOUD_PROJECT`* · `GOOGLE_STT_LANGUAGE`* | `execs-now-hq` · `en-US` |
| `STORAGE_BACKEND`* · `GCS_BUCKET_MEDIA`* | `gcs` · `execs-now-hq-media` |
| `ANTHROPIC_MODEL`* · `APP_MAIL_TRANSPORT`* · `DEFAULT_FROM_ADDRESS`* · `Q_CLUSTER_WORKERS`* | `claude-opus-5` · `gmail` · `info@getexecutivesnow.com` · `4` |
| ☐ `FIELD_ENCRYPTION_KEY` | **exactly** the laptop `.env` value |
| ☐ `GOOGLE_OAUTH_CLIENT_SECRET` | the laptop `.env` value |
| ☐ `GOOGLE_SA_APP_JSON` | the **contents** of `~/.config/execs-now-hq/sa-app.json` |

The `qcluster` and `backup` services are created later (C9, C10). qcluster
takes the web's values by Railway reference (`${{execs-now-hq.FIELD_ENCRYPTION_KEY}}`),
so nothing is pasted twice. backup needs `GOOGLE_SA_BACKUP_JSON` (A4a) then.

**Demo, web service `execs-now-hq`:** everything set (`APP_ENVIRONMENT=demo`,
`PUBLIC_BASE_URL=https://demo.getexecutivesnow.com`,
`DJANGO_ALLOWED_HOSTS=demo.getexecutivesnow.com,healthcheck.railway.app`,
`DATABASE_URL=${{Postgres.DATABASE_URL}}?connect_timeout=10`,
`GCS_BUCKET_MEDIA=execs-now-hq-demo-media`, and a generated `DJANGO_SECRET_KEY`
and `FIELD_ENCRYPTION_KEY` of its own) except:

| Variable | Value |
|---|---|
| ☐ `GOOGLE_OAUTH_CLIENT_SECRET` | the same laptop `.env` value |
| (after A4b) `GOOGLE_SA_APP_JSON` | the **demo-app** key's contents, never the app's |

---

## Branching — in effect from 2026-09-29

- **`dev`** is the working branch. Every change lands there and is pushed there.
- **`main`** is production. Once Railway is connected, **a push to `main`
  deploys to `app.getexecutivesnow.com`** (build plan Phase 7 §1).
- **I merge `dev` → `main` only when you say "release".** The gate is the
  **full test suite, green on `dev` at the commit being merged**. A red suite
  means no merge, whatever the change.
- **The demo (B3) deploys from `dev`.** So "pushed to dev" means "live on the
  demo", and "release" means "live in production". The demo applies its own
  migrations at start (2026-10-02); production never does. This replaces both the
  staging service of this runbook's first version and the `staging` branch of
  the Phase 8+ note. One working branch is enough while one person releases.
- **The GitHub rule on `main`: approved (owner, 2026-09-29), and it is step
  A0 below.** It is yours because this laptop has no `gh` CLI and no GitHub
  token for me to set it with.

---

## Releasing a migration — the only way a migration reaches production

Owner, 2026-10-02. **No deploy ever migrates production.** `start_web.sh`
builds the schema only on an empty database and otherwise refuses to start
with a migration unapplied. `start_qcluster.sh` **waits** in the same case, and
that is deliberate. `railway ssh` reaches only an *active* instance, and the
waiting worker is the only active container running the new code, where the
migration files are. (A shell in the old web container would run the old
code's `migrate` and find nothing to apply.) No other route is used: not
`railway run … migrate` from the laptop, and not a start command that migrates.
**The demo is the one exception** (owner, 2026-10-02): its web applies its own
migrations at start, because it deploys from `dev` with no worker and holds
only fictional data. `migrate_if_empty` refuses that if the host is
`app.getexecutivesnow.com`, whatever `APP_ENVIRONMENT` says.

**Before "release":** the migration's SQL has been shown (`sqlmigrate`), the
full suite is green on `dev`, and the laptop's `execsnowhq_local` is migrated.
Anything destructive or data-rewriting has your explicit yes on the dry run
(CLAUDE.md).

**On "release", in one sitting, straight through:**

| # | Step | Command | Gate |
|---|---|---|---|
| R1 | Confirm the backup | `gcloud storage ls -l "gs://execs-now-hq-db-backups/execsnowhq_prod_*" \| grep -v '^TOTAL' \| sort -k2 \| tail -1` (the `grep` drops the listing's closing `TOTAL:` line, which otherwise sorts last and is all `tail -1` shows; seen at Release 12) | The newest dump is from the most recent 08:00 UTC run (02:00 Mountain), under 24 hours old, and over the 1 KB floor. If not, stop: run the backup by hand first and check again. **Not `railway redeploy --service backup`**, which rebuilds the service and runs nothing (observed 2026-10-08). The cron's "run now" is `railway api 'mutation($id:String!){deploymentInstanceExecutionCreate(input:{serviceInstanceId:$id})}' --raw-var id=8653b0cf-2067-45ab-b09c-8303172165f2`; the dump landed three seconds after it. |
| R2 | Release | merge `dev` → `main`, push | Railway builds web and qcluster. If `railway deployment list --service qcluster` shows no new deployment within 2 minutes, deploy the commit by hand (`serviceInstanceDeployV2`, Release 19), worker first; never `railway redeploy` |
| R3 | Watch the worker | `railway logs --service qcluster` | `WAITING` lists exactly the release's migrations, nothing else. **It shows at most ten** (`head -10` in `start_qcluster.sh`): a bigger release looks short, so check the ten shown are the first ten in plan order and that nothing outside the release is among them (Release 21, 14 migrations) |
| R4 | **Apply, immediately** | `railway ssh --service qcluster -- python manage.py migrate` | Each migration `OK`; output pasted into the report. **Within six minutes of web's build starting**, or web gives up and R6 needs the hand deploy: Claude hands this line to the owner the moment `WAITING` appears, not after checking anything else (Release 21: R4 came ~24 minutes after R2) |
| R5 | Worker resumes by itself | `railway logs --service qcluster` | `migrations current`, then `Q Cluster … starting`, within 30 s |
| R5b | **New scheduled jobs**, when the release adds any to `ensure_schedules.SCHEDULES` | `railway ssh --service qcluster -- python manage.py ensure_schedules` | Each new job created for every practice; nothing else does this (neither start script runs it). Missed at Release 21, found the same evening |
| R6a | The `mcp` service (P7, from the release that adds it) | Nothing to do: it waits like the worker and starts once R4 lands (`railway logs --service mcp` shows `migrations current`, then uvicorn) | `curl -s https://mcp.getexecutivesnow.com/healthz` is `ok` |
| R6 | Web onto the new code | Usually nothing to do: since Release 20, web's own build **waits up to six minutes** for R4 (`migrate_if_empty --wait 360`, a `WAITING (Ns of 360s) for: …` line every 10 s in `railway logs --service execs-now-hq`) and comes up by itself. Only if it gave up (R4 came more than six minutes after web started, or its deployment shows FAILED): deploy the commit to web by hand (`serviceInstanceDeployV2`, as at Release 19) | Web's new deployment SUCCESS; `curl -s -o /dev/null -w '%{http_code}' https://app.getexecutivesnow.com/healthz` is `200` |
| R6b | **Approve the card pages** (P16, every release, with or without a migration; docs/p16_card_page_scripts.md) | after web is on the new code: `railway ssh --service qcluster -- python manage.py card_pages approve --note "Release N" --by "Bryan"` | It prints what changed on the card pages since the last approval: only what this release meant to change (its own script files; a policy change it carries). Anything else: stop and look before approving. Until this is done the 13:00 UTC daily check alerts that the pages changed |
| R7 | Report | | R1–R6b results, the migration names, and the time from R2 to R6 |

**What it costs.** The worker is paused from R2 to R5. That is intended, so no
old-code job runs while the schema changes. Web's new deployment fails its
health check until R4 (since Release 20 it waits for R4 instead, up to six
minutes, and passes once it lands). Whether Railway keeps the old web serving in the
meantime, as it does for a failed health check, **has not been observed yet**:
if it does, nothing goes down; if not, web is down from R2 to R6, a few minutes
when R4 follows R3 immediately. The first migration release records which.

**Observed at Release 2 (2026-10-03, 7 migrations, P1 + P2):**

| Step | UTC | |
|---|---|---|
| R1 | 03:58 | newest dump 2026-10-02 08:02, 2.9 MB |
| R2 | 03:58:38 | `main` fast-forwarded to `27aea5a` and pushed |
| R3 | 04:00:53 | the new worker `WAITING`, listing exactly the 7 migrations |
| R4 | 04:01:25–29 | `railway ssh --service qcluster -- python manage.py migrate`: all OK. **A waiting worker does count as active for `railway ssh`.** |
| R5 | 04:01:58 | `migrations current`; cluster started 04:02:00 |
| R6 | 04:02:33 | redeploy; the new code answering by 04:03:00 |

- **R2 to R6: 4 min 22 s**, most of it the build (push to `WAITING` was 2 min 15 s).
- **The old web kept serving the whole time.** Production was polled every 5 s from before the push: 53 samples from the old code, then 4 from the new, **every one a 200**, with the switch between 04:02:55 and 04:03:00. The refused new web deployment showed as FAILED, and the old one stayed live. **No web downtime** was observed at 5-second resolution.
- **The worker was paused about 68 s** (new worker waiting at 04:00:52, running at 04:02:00), as intended.
- `railway redeploy` on the backup cron: **observed 2026-10-08, and it does not run a backup.** It rebuilt and redeployed the service (SUCCESS) and no dump appeared in three minutes. R1 now gives the command that does.

**Observed at Release 3 (2026-10-03, 1 migration, `crm 0031`, the three
backlog items):** pushed 04:58:17; worker `WAITING` 04:58:52 listing exactly
`crm.0031`; applied 04:59:16–19; worker running 04:59:26; web redeployed
04:59:51; new code serving by 05:00:27. **Push to new code: 2 min 10 s.**
Old web served throughout: 29 samples at 5 s, every one 200. **Worker paused
36 s.**

**Observed at Release 4 (2026-10-03, 1 migration, `strategy 0016`, P3):**
backup confirmed (dump of 08:03 UTC, 2.9 MB); pushed 21:42:56; worker
`WAITING` 21:43:53 listing exactly `strategy.0016_template_builder`; applied
21:44:10–17; `migrations current` 21:44:29, worker running 21:44:33; web
redeployed 21:44:48; new code serving by 21:45:24. **Push to new code: 2 min
28 s.** Web answered 200 at every sample (about every 9 s). **Worker paused
about 40 s.**

**Observed at Release 5 (2026-10-05, no migration, the UI work: Pipeline,
clickable rows, Notes grid, top bar, Settings, Profile name):** `main`
fast-forwarded from `0a07322` to `31286cf` and pushed 20:58:31 UTC, by
`git push origin 31286cf:main` so that the unreleased commit after it on `dev`
stayed behind. Web `SUCCESS` by 20:59:58 (gunicorn listening 20:59:51,
"Migrations are current"); worker `migrations current` 21:00:52, running
21:00:54. **Push to new code: about 1 min 25 s.** With no migration the worker
never waits and R1, R3–R6 do not apply; the check is that web says
"Migrations are current" and the worker starts. Confirmed serving the new code
from outside: `/auth/sign-out` answers 405 to a GET and `/api/me/profile` 401
(both 404 before).

**Observed at Release 6 (2026-10-05 evening, no migration, Shawn's beta
feedback: sign-in wording, practice address, Mark as a client, digest day and
time):** `main` fast-forwarded from `31286cf` to `e4222f6` (which is `dev`;
the profile picture had been moved to `feature/profile-picture` first) and
pushed 02:02:13 UTC on 10/6. Web listening 02:03:05 with "Migrations are
current"; worker `migrations current` 02:04:23, running 02:04:26. **Push to
new code: about 55 s.** Confirmed from outside: the new routes answer 403
signed out (404 before) and the served bundle contains "Practice sign-in".
**Noted for rollback:** once a new deployment succeeds, Railway lists the
previous one as REMOVED, so do not count on redeploying it from the
dashboard; a no-migration release is rolled back by reverting on `main` and
pushing, which is another deploy of about a minute.

**Observed at Release 9 (2026-10-08, 1 migration, `strategy 0017`: a map row
written by hand and the call notes as context for drafts):** backup confirmed
(20:10 UTC dump, 3.1 MB) and a fresh one taken first (22:27:58 UTC, 3,091,732
bytes). The commit released, `31c00d9`, had passed `scripts/gate.sh`. `main`
fast-forwarded from `fc814df` and pushed 22:29:18, by
`git push origin 31c00d9:main`; worker `WAITING` 22:30:46 listing exactly
`strategy.0017_call_notes_and_hand_added_rows`; applied 22:31:00–04, OK;
worker running 22:31:21; web redeployed 22:31:36; new web listening 22:32:00
with "Migrations are current" (the call-notes route, which exists only in this
release, answers 403). **Push to new code: 2 min 42 s.** Old web served
throughout: 73 samples at 5 s, every one 200. **Worker paused about 35 s.**
**Neither addition had been seen in a signed-in browser, and no real Claude
draft or Drive pick had been made with call notes, when it went out.**

**Observed at Release 10 (2026-10-11 UTC, 9 migrations: P6 M1, both stops,
the CPA's chart, the worksheet export, the estimated-tax mark, invoice income
by kind, and the Getting started dismissals):** backup confirmed (the
2026-10-10 08:03 UTC dump, 3,125,892 bytes, 17 hours old; no fresh one was
taken first). The commit released, `a4037fb`, had passed `scripts/gate.sh`.
`main` fast-forwarded from `31c00d9` and pushed 01:28:54, by
`git push origin dev:main`; worker `WAITING` 01:31:07 listing exactly
`tenancy.0012`, `tenancy.0013`, `finance.0003` to `finance.0008` and
`billing.0002`; applied 01:31:19–28, all OK. `finance.0006` (the
estimated-tax move) found nothing, as it could not: production had no
sub-categories before this release. `finance.0008` printed its one line:
practice `a0625688…`, recurring invoices now go to "Retainers", under "Client
fees" (added). Worker running 01:31:44; web redeployed 01:31:59; the new code
answering by 01:32:29 (the reconcile route, which exists only in this
release, answers 403 where the old code answered 404). **Push to new code:
3 min 35 s.** `/healthz` was 200 at every sample taken, but it was sampled
only from R3 on and not every 5 s as before. **Worker paused about 37 s.**
**Nothing in the release had been seen in a signed-in browser on production
when it went out, and production's database was not read afterwards: what
the data steps did is known from the migration's own output and from the
code.**

**Observed at Release 12 (2026-10-14 UTC, 6 migrations: P7 phases 1 and 2,
client teams; invoicing's payment terms and a recurring invoice's Edit; bank
import from OFX, QFX, QBO and a PDF statement):** the dry run of P7 phase 1's
data step (`scripts/p7_phase1_dry_run.py`, piped into production's shell by
the owner) printed 4 default teams, 6 portal users as Manager, 14 projects
and 100 tasks given a team, 38 tasks left to follow their project; the owner
said yes to it, with "stop if either migration prints lower". A fresh backup
taken first by the owner with R1's "run now": `execsnowhq_prod_20261014_154923`,
15:49:26, 3,239,847 bytes. The commit released, `bd6dceb`, had passed
`scripts/gate.sh`. `main` fast-forwarded from `147087f` and pushed 15:52:08;
worker `WAITING` 15:54:04 listing exactly `billing.0003`, `billing.0004`,
`tenancy.0014`, `work.0010`, `crm.0036` and `finance.0012`; applied
15:54:28–36, all OK. **The data steps printed what the dry run did:**
`work.0010: 4 default team(s); 6 portal user(s) placed as Manager; 14
project(s) given a team.` and `crm.0036: 100 task(s) in no project given
their company's default team.` `migrations current` 15:54:37, worker running
15:54:40; web redeployed 15:55:01, "Migrations are current" in its log (so
`pypdf` was there: `config/startup.py` refuses a start without it); new code
answering by 15:55:26 (`/api/client-teams/` 404 to 403). **Push to new code:
3 min 18 s.** `/healthz` 200 at all 46 samples, every 5 s from 15:52:07 to
15:56:09. **Worker paused about 36 s.** After: no new schedule, so no
`ensure_schedules`; no migration unapplied. **Nothing in the release had been
seen in a signed-in browser on production when it went out** (the owner had
checked it all on the demo); no PDF statement has been read with a real key.

**Observed at Release 11 (2026-10-14 UTC, 6 migrations: P6 M2, the cash
forecast, both stops and the three fixes from the owner's look on the demo;
the ten fixes of 10/12):** backup confirmed (the 2026-10-13 08:01 UTC dump,
3,209,336 bytes, 16 hours old). **No fresh one was taken:** the "run now"
command in R1 was refused to Claude Code by the permission check
("Production Deploy"), so a fresh dump before a release is the owner's to
run. The commit released, `147087f`, had passed `scripts/gate.sh`. `main`
fast-forwarded from `a4037fb` and pushed 00:05:02, by
`git push origin dev:main`; worker `WAITING` 00:06:08 listing exactly
`crm.0035`, `finance.0009`, `finance.0010`, `finance.0011`, `notes.0003` and
`strategy.0018`; applied 00:06:31–38, all OK; `migrations current` 00:06:42,
worker running 00:06:45. **Web came up on the new code by itself,** before
R6: gunicorn listening 00:06:55 with "Migrations are current", sixteen
seconds after the migration. R6 was run all the same at 00:06:58, which
deployed it once more. The new code was answering by 00:07:03 (the forecast
route, which exists only in this release, answers 403 where the old code
answered 404). **Push to new code: 2 min 1 s.** `/healthz` was 200 at every
sample, every 5 to 6 s from 00:05 on. **Worker paused about 37 s.** After:
`ensure_schedules` created `finance.keep_month_forecast` for both practices
(first run 2026-10-14 00:00 Mountain); no migration unapplied. All six
migrations are additive with no data step. **Nothing in the release had been
seen in a signed-in browser on production when it went out; the three fixes
of 10/13 had not been run with a real key anywhere; production's database
was not read afterwards.**

**Observed at Release 8 (2026-10-08, 5 migrations: P3's example and sections,
the alignment pass, client invoicing, the books, and the import with 1099
payees):** backup confirmed (08:00 UTC dump, 3.1 MB), and a fresh one taken by
hand first so the day's work was in it (20:10:07 UTC, 3,084,117 bytes, by the
"run now" command R1 now gives). The commit released, `fc814df`, had passed
`scripts/gate.sh`, and the pre-push hook let it through. `main` fast-forwarded
from `6627b03` and pushed 20:10:24; worker `WAITING` 20:13:30 listing exactly
`crm.0033`, `billing.0001`, `crm.0034`, `finance.0001`, `finance.0002`;
applied 20:13:39–48, all OK; `migrations current` 20:14:03, worker running
20:14:05; web redeployed 20:14:16; new code serving by 20:14:56 (a route that
exists only in this release went from 404 to 403). **Push to new code: 4 min
32 s**, three minutes of it the build. Old web served throughout: 59 samples
at 5 s, every one 200. **Worker paused about 35 s.** After: `ensure_schedules`
created `billing.run_invoice_schedules` for both practices (first run
2026-10-09 05:00 Mountain); `backfill_invoice_income` (dry run) found 0
payments; no migration unapplied. **No screen in this release had been seen in
a signed-in browser when it went out**, and the owner released knowing that.

**Observed at Release 7 (2026-10-08 UTC, 7 migrations: the digest schedule,
portal invitations, the value report's open goal, goal order and goal
proposals, and the width and button pass):** backup confirmed (dump of
2026-10-07 08:00 UTC, 3.0 MB, 19 hours old). Dry run of `tenancy 0011`'s data
step read from production and accepted by the owner before the push:
Executives Now draft Sunday 8:00 for send Monday 8:00, Blue Sky draft Thursday
8:00 for send Friday 8:00. `main` fast-forwarded from `e4222f6` to `6627b03`
and pushed 03:03:26; worker `WAITING` 03:04:50 listing exactly
`accounts.0004`, `crm.0032`, `tenancy.0011`, `work.0006`, `work.0007`,
`work.0008`, `work.0009`; applied 03:05:04–08, all OK; `migrations current`
03:05:23, worker running 03:05:25; web redeployed 03:05:36; new code serving
by 03:06:01. **Push to new code: 2 min 35 s.** Old web served throughout: 34
samples at 5 s, every one 200. **Worker paused about 35 s.** Checked after:
no migration unapplied, the two practices hold the values the dry run
printed, `project_client_created_has_no_goal` is gone, the three new tables
exist, and the served bundle contains the new screens' text. **The owner had
not run the digest schedule's laptop checklist before this release**; nothing
in it has been seen in a browser in production yet.

**Observed at Release 13 (2026-10-15 UTC, no migration: P7 phases 3 and 4,
the Senior leadership labels, the Viewer's line, the company page's
layout):** `main` fast-forwarded from `bd6dceb` to `f91c08c` and pushed
15:29:02; new bundle served 15:32:33. **Push to new code: 3 min 31 s.**
`/healthz` 200 on all 38 samples. A run-now backup was taken by the owner
first (dump of 15:24:58 UTC, 3.2 MB). The worker's "migrations current" was
not read at the time; at Release 14 its log showed it processing jobs at
18:42:13, just before the push (`apps.work.tasks.tick` and others), so it had
started, and nothing was left unapplied.

**Observed at Release 14 (2026-10-15 UTC, 1 migration, `tenancy 0015`:
the invoice modal, the practice's words, the strategy map as Word, and the
new dependency `python-docx`):** R1 by the owner's ruling: the run-now dump
of 15:24:58 UTC that morning (3,246,579 bytes), newer than the 08:00 run.
`main` fast-forwarded from `f91c08c` to `84880d5` and pushed 18:42:18; worker
`WAITING` 18:43:36 listing exactly `tenancy.0015_practice_work_words`;
applied 18:43:51–57, OK; `migrations current` 18:44:12, `Q Cluster …
starting` 18:44:17; R6 redeploy sent 18:44:28. **New code serving by
18:44:40: 2 min 22 s from the push.** `/healthz` 200 on all 47 samples at
5 s, 18:42:10–18:47:30. **Worker paused about 41 s.** No migration left
unapplied (`showmigrations`: 0 open). **New this time: the push's own web
deployment succeeded by itself** once the migration was in: its health check
was still retrying, so it went live at 18:44:40, before the R6 redeploy had
built. The redeploy then built and succeeded at 18:46:08, redundantly. R6 is
still worth running, because a web deployment whose health check has already
given up stays FAILED, but check the deployment list first: if the push's
own deployment is SUCCESS on the new commit, R6 can be skipped. Done from
Claude Code end to end: `railway logs`, `railway ssh … migrate` and
`railway redeploy` against production were allowed this time.

**Observed at Release 17 (2026-10-20 UTC, 5 migrations: P6 M4 stops 2–4 and
the QBI choice, campaign follow-through, the editor's merge-field chips):**
R1: the owner's run-now dump `execsnowhq_prod_20261020_033246.sql.gz`
(3,570,167 bytes, 03:32:48), newer than the 08:00 run. `main`
fast-forwarded from `0c1fd61` to `93bbd6a` and pushed 03:36:05; worker
`WAITING` 03:36:59 listing exactly `crm.0037_campaign_follow_through` and
`personal.0003`–`0006`; applied 03:37:14–21, each OK; `migrations current`
03:37:32, `Q Cluster … running` 03:37:35. **New code serving between 03:37:30
and 03:37:36, by itself** (as at Release 14), before the R6 redeploy sent at
03:37:51, which was redundant: the deployment list was not checked first, as
Release 14's note says to. **Push to new code: about 1 min 30 s.** `/healthz`
200 on all 24 samples at 5 s from 03:35:54. **Worker paused about 36 s.**

**Observed at Release 18 (2026-10-20 UTC, 1 migration, `crm 0038`: the
campaign test copy and the first-name fallback):** R1: the owner's run-now
dump of 04:25:48 (3,577,692 bytes). `main` fast-forwarded from `93bbd6a` to
`6af19f2` and pushed 04:30:43; worker `WAITING` 04:31:21 listing exactly
`crm.0038_campaign_first_name_fallback`; applied 04:31:35–38, OK; `migrations
current` 04:31:54, running 04:31:57. **R6 skipped, as Release 14's note
allows:** `railway deployment list --service execs-now-hq` showed the push's
own web deployment SUCCESS. `/healthz` 200 on all samples at 5 s. **Worker
paused about 36 s.**

**Observed at Release 19 (2026-10-20 UTC, 1 migration, `meetings 0008`: a
promise is a mark on a task; also the personal-finance legal texts, the
Import door, American spelling, campaign select-all):** R1: the owner's
run-now dump of 19:30:17 (3,722,135 bytes), read from `railway logs --service
backup` because gcloud's sign-in had expired; the log names the uploaded
object, which is as good as the listing. `main` fast-forwarded from `6af19f2`
to `2b1c257` and pushed about 19:57. **Railway built nothing from the push:**
ten minutes on, every service still ran `6af19f2` and `railway deployment
list` showed no new deployment (Release 18's started within 40 s). Filled in
by deploying the commit to each service by hand, worker first:
`railway api 'mutation($s:String!,$e:String!){serviceInstanceDeployV2(serviceId:$s,environmentId:$e,commitSha:"<full sha>")}' --raw-var s=<service id> --raw-var e=f694d9b5-58fe-4e00-b8d1-a80f85465e52`
(qcluster `6c85de85-20e8-40e3-9e96-9d63f3615f38`, web `execs-now-hq`
`c832e0bf-8cef-4d1d-911a-10588e0f279f`). **Not `railway redeploy`**, which
rebuilds the deployment's own commit, the old one. Worker deploy 20:18:16;
`WAITING` 20:21:20 listing exactly `meetings.0008_commitment_side`; applied
20:21:41–45, OK; running 20:21:57. Web deploy 20:23:20, SUCCESS; `/healthz`
200 on all 6 samples at 5 s. **Worker paused about 37 s.** The backup cron
stays on `6af19f2` until a push builds it; its files did not change.

**Observed at Release 20 (2026-10-21 UTC, 2 migrations, `tenancy 0019` and
`crm 0039`: inbound referrals; also the R3b backlog row):** R1: the owner's
run-now dump `execsnowhq_prod_20261020_193017.sql.gz` (3,722,135 bytes),
seen in the backup log and then in the bucket listing. `main` fast-forwarded
from `2b1c257` to `936714f` and pushed 00:31 UTC, by Claude this time.
**Railway built from the push** (both deployments at 00:31:59), unlike
Release 19. Worker `WAITING` 00:33:50 listing exactly
`tenancy.0019_referral_thanks_settings` and `crm.0039_referrals`; applied
00:34:15–20, both OK; worker running 00:34:26. **Web's own build had
already failed:** it started 00:32:59, refused on the unapplied migrations,
and used up its five restarts by about 00:33:12, a minute before R4. The old
web served throughout (`/healthz` 200). Web deployed by commit 00:35:07,
listening 00:35:33, SUCCESS; `/healthz` 200, and `/api/referrals/` 403
signed out (the route is there). **Worker paused about 36 s; push to new code
about 4 min.** What followed (owner, 2026-10-20): web now waits up to six
minutes for the migrations before refusing, checking every 10 s, and its
health check timeout is 480 s so Railway does not fail it first; R6 above
changed to match. The worker is unchanged.

**Observed at Release 21 (2026-10-22 UTC, 14 migrations: P4 billing parts 2
to 5, the template library, M5 part 1 and its fixes):** `tenancy 0020–0021`,
`crm 0040–0044`, `billing 0005–0009`, `scorecard 0001–0002`. Before:
the SQL of all fourteen shown; the gate green on `7285b6c`; `execsnowhq_local`
migrated; a dry run of the whole release on a scratch copy of the 22:04 dump
(restored, migrated with `dev`'s code, counted, scrubbed, dropped; the dump
shredded): `crm 0041` added 10 seeded templates (6 for Executives Now, 5 for
Blue Sky, counting one already there) and 10 template uses, and moved 237
contacts' touch mode from `ai` to `template`; `billing 0009` added the plan
`beta_at_cost` at $20.00. Bryan's yes on that dry run before R2. R1: the
owner's run-now dump `execsnowhq_prod_20261022_220454.sql.gz` (3,907,420
bytes); the 08:03 one was there too. R2: `main` fast-forwarded from
`936714f` to `7285b6c` and pushed 22:18:08, by Claude. Worker `WAITING`
22:23:28, **its list cut at ten** by `head -10`: the first ten in plan order,
the other four (`billing 0009`, `crm 0044`, `scorecard 0001–0002`) checked
against the dry run's plan. R4: the owner ran `migrate` at about 22:42, all
fourteen OK; `migrations current` 22:42:40, worker running 22:42:45. **Web's
build had given up waiting** (R4 came ~24 minutes after R2; it waits six),
so R6 was the hand deploy: `serviceInstanceDeployV2` to web at 22:43:12,
deployment `16f01dff` SUCCESS by 22:46:13; `/healthz` 200 at six samples 5 s
apart, and `/api/scorecard/companies/` 403 signed out where the old code
gave 404. **Worker paused about 24 minutes; push to new code about 28
minutes**, nearly all of it waiting for R4. `/healthz` was 200 whenever
sampled, so the old web kept serving; it was sampled, not watched. **Not
done at the time: `ensure_schedules`.** Four jobs are new in this release
(`billing.resolve_card_payments`, `billing.run_autopay`,
`billing.charge_subscription`, `scorecard.remind_missing`); a read-only check
in the worker afterwards found none of them, and the owner was given the
line (R5b, added from this). **Run by the owner at about 00:05 UTC on
10/23:** the four created for both practices (first runs that day: the
lookup 00:07 UTC, the subscription 07:00, the reminder 08:00, auto-pay 09:00
Mountain), every other schedule re-timed, nothing else created. Production's
data was not read beyond that check. Lessons, now in the table: R3's list stops at ten; R4 goes to the
owner the moment `WAITING` shows.

**Observed at Release 22 (2026-10-23 UTC, 1 migration, `scorecard 0003`,
additive: M5 part 2, bonus plans; also the scorecard fixes since):** `main`
fast-forwarded to `708f85e`. R4: `scorecard 0003` applied by hand in the
waiting worker at 15:33 UTC, OK; **the worker waited about 13 minutes** for
it. **Web's build timed out again** (R4 came after its six minutes), so R6
was the deploy by commit; `/healthz` 200 afterwards. R5b did not apply: the
release adds no scheduled job. Times as reported by the owner; R1's dump
name and the push time were not recorded here. Third release running where
web gave up waiting: R4 still lands later than six minutes after the push.

**Observed at Release 23 (2026-10-26 UTC, 9 migrations, all additive:
`billing 0010`, `crm 0045`–`0049`, `scorecard 0004`–`0006`; ten commits,
from stage rules part 2 to the phone top bar):** R1: the 08:00 run's dump
(`execsnowhq_prod_20261026_080242`, 3.9 MB) and one the owner ran by hand
first with the run-now mutation (`…_153629`, 15:36:32). R2: `main`
fast-forwarded to `32479ca`, pushed 15:39:15. R3: the worker `WAITING`
15:42:17, listing exactly the nine. **R4 run by Claude**, `railway ssh
--service qcluster -- python manage.py migrate`, 15:42:38–55, all OK (3 min
23 s after the push, inside web's six minutes). R5: `migrations current`
15:43:28, cluster running 15:43:35. R5b: `ensure_schedules` created the
three new jobs (`crm.stage_rules_daily` 07:00 and `billing.read_back_nmi`
06:00 Mountain, `scorecard.read_feeds` hourly); the owner's re-run showed
every job as "updated" for both practices, nothing missing. R6: nothing to
do: the push's own web deployment came up by itself (SUCCESS), `/healthz`
200 at 15:43:36. **Push to worker running: 4 min 20 s.** The first release
since 20 where web did not give up waiting: R4 followed `WAITING` at once.

**Observed at Release 24 (2026-10-27 UTC, 7 migrations, all additive:
`scorecard 0007`, `crm 0050`–`0051`, `work 0011`, `strategy 0020`,
`billing 0011`, `notify 0001`; four commits, from the HubSpot feed to
browser notifications):** R1: the owner ran the backup by hand with the
run-now mutation; `execsnowhq_prod_20261027_005253.sql.gz`, 4.0 MB, 00:52:56.
R2: `main` fast-forwarded `32479ca..778a72e`, pushed 00:55:28. R3: the worker
`WAITING` 00:57:20, listing exactly the seven. **R4 run by Claude**,
00:57:31–39, all OK (2 min 3 s after the push). R5: `migrations current`
00:57:55, cluster running 00:57:58. R5b: not needed, the release adds no
scheduled job. R6: nothing to do: web's deployment SUCCESS by itself by
00:58:30, `/healthz` 200 and `/sw.js` 200. **Push to worker running: 2 min
30 s.** Browser notifications need production's own VAPID keys, set as
Railway variables by the owner; until then Profile says they aren't set up.

**Observed at Release 25 (2026-10-27 UTC, 8 migrations, all additive or
no-op: `accounts 0005`, `tenancy 0022`–`0023`, `crm 0052`–`0053`,
`calendars 0001`, `meetings 0009`–`0010`; six commits, from Microsoft 365
mail to readings from meetings):** R1: the owner ran the backup by hand with
the run-now mutation; gcloud's sign-in had expired, so the dump was read from
`railway logs --service backup`, as at Release 19:
`execsnowhq_prod_20261027_204736.sql.gz`, 4,178,389 bytes, 20:47:36. R2:
`main` fast-forwarded `778a72e..e25ba88`, pushed 20:49:54. R3: the worker
`WAITING` 20:51:31, listing exactly the eight. **R4 run by Claude**,
20:51:45–56, all OK (1 min 51 s after the push). R5: `migrations current`
20:52:07, cluster running 20:52:11. R5b: `ensure_schedules` created the one
new job, `calendars.sync` (every 15 minutes), for both practices. R6: nothing
to do: web's deployment SUCCESS by itself, the new code answering by
20:52:46 (`/api/branding` carrying `microsoft_sign_in`), and
`/accounts/google/start` going straight to Google's account chooser. **Push
to worker running: 2 min 17 s.** Production already had the VAPID keys and
the Google `calendar.events` scope; Microsoft 365 waits on the Entra
registration's variables.

**Observed at Release 26 (2026-10-28 UTC, 3 migrations, all additive:
`scorecard 0008`–`0010`; three commits, from feeds reading the open period
to the sheet feed by row):** R1: the owner ran the backup by hand with the
run-now mutation; `execsnowhq_prod_20261028_214425.sql.gz`, 4.2 MB,
21:44:28. R2: `main` fast-forwarded `e25ba88..606e0aa`, pushed 21:47:23.
R3: the worker `WAITING` 21:51:28, listing exactly the three. **R4 run by
Claude**, 21:51:51–52:04, all OK (4 min 28 s after the push, inside web's
six minutes). R5: `migrations current` 21:52:08, cluster running 21:52:14.
R5b: not needed, the release adds no scheduled job. R6: nothing to do: web's
deployment (`4b25fa1f`) SUCCESS by itself, `/healthz` 200. **Push to worker
running: 4 min 51 s.** From this release, an existing feed on a Last or
Average KPI reads the open period "so far" at its next refresh (the new
default); a feed's own screen turns it off.

**Observed at Release 27 (2026-10-29 UTC, 1 migration, additive:
`scorecard 0011`, the Besty connection and feed tables; one commit, the
Besty feed):** R1: the owner ran the backup by hand with the run-now
mutation; `execsnowhq_prod_20261029_021633.sql.gz`, 4.3 MB, 02:16:38. R2:
`main` fast-forwarded `c23dabf..f798d93`, pushed 02:19:34. R3: the worker
`WAITING` 02:20:38, listing exactly `scorecard.0011_besty`. **R4 run by
Claude**, 02:20:59–21:06, OK (1 min 25 s after the push). R5: `migrations
current` 02:21:15, cluster running 02:21:19. R5b: not needed, Besty feeds
run in the existing feed job. R6: nothing to do: web's deployment
(`5268462a`) SUCCESS by itself by 02:21:28, `/healthz` 200, and the new
`/api/scorecard/besty/connection/` answering 403 signed out (404 before).
**Push to worker running: 1 min 45 s.** No company has a Besty connection
until someone enters a token on its company page.

**Observed at Release 28 (2026-10-29 UTC, 1 migration, additive:
`crm 0054_mailboxes`, the `mailbox` table and five nullable columns; three
commits, the starter practice scorecard and PDF Scorecard section, several
mailboxes and the Mail tab, and three UI fixes):** R1: the owner ran the
backup by hand with the run-now mutation;
`execsnowhq_prod_20261029_143402.sql.gz`, 4.3 MB, 14:34:05 (the 08:04 run
also present). R2: `main` fast-forwarded `f798d93..c8cd614`, pushed
14:36:29. R3: the worker `WAITING` 14:37:42, listing exactly
`crm.0054_mailboxes`. **R4 run by Claude**, 14:38:06–18, OK (1 min 37 s
after the push); the owner's own rerun afterwards found "No migrations to
apply". R5: `migrations current` 14:38:22, cluster running 14:38:30. R5b:
not needed, no scheduled job added (mailboxes poll and file in the existing
inbound poll). R6: nothing to do: web's deployment (`6ed75772`) SUCCESS by
itself by 14:38:33, `/healthz` 200, and the new `/api/mailboxes/` answering
403 signed out (404 before). **Push to worker running: 2 min 1 s.** Every
practice keeps its one connection as its one mailbox until someone connects
another.

**Observed at Release 29 (2026-10-29 UTC, 3 migrations, additive:
`esign 0001_initial`, the e-signature tables; `crm 0055_esign`, the stage
rule's document template and its stage check dropped and re-made wider in one
transaction; `notify 0002_alter_notice_kind`, choices only, no SQL; two
commits, e-signature and the Welcome letter rule):** R1: the owner ran the
backup by hand with the run-now mutation;
`execsnowhq_prod_20261029_180635.sql.gz`, 5.4 MB, 18:06:40. It was 4.3 MB at
14:34 the same day: mail filing had been switched on for the Executives Now
mailbox in between (the owner's explanation), storing 30 days of matching
mail. R2: `main` fast-forwarded `80e7a3f..b67563e`, pushed 19:23:50. R3: the
worker `WAITING` 19:25:45, listing exactly the three. **R4 run by Claude**,
19:26:07–21, all OK (2 min 17 s after the push). R5: `migrations current`
19:26:25, cluster running 19:26:31. R5b: not needed, no scheduled job added
(expiry and the reminder run in `crm.stage_rules_daily`). R6: nothing to do:
web's deployment (`879f5beb`) SUCCESS by itself by 19:27:05, `/healthz` 200,
`/api/documents/` 403 and `/api/sign/<wrong token>` 404 signed out.
**Push to worker running: 2 min 41 s.** No practice's rules changed: the
three defaults are for new practices only.

**Observed at Release 30 (2026-10-29 UTC, no migrations: the signing page's
PDF allowed in a same-origin frame, `a0427c9`, with the handoff and the
e-signature spec's version two):** R1: the owner ran the backup by hand with
the run-now mutation; `execsnowhq_prod_20261029_232825.sql.gz`, 8.4 MB,
23:28:27. It was 5.4 MB at 18:06: mail filing on the Executives Now mailbox
went on storing its 30 days of mail (`email_message` 284 → 484 rows, 178 of
the 200 inbound, received from 10/2 on; `email_attachment` 51 → 304;
`email_thread` 214 → 342; about 12.6 MB of the 12.8 MB uncompressed growth
is `email_message`). R2: `main` fast-forwarded `b67563e..a0427c9`, pushed
23:31:09. R3–R5: nothing to do, no migration; the worker's deployment
(`be56271f`) started 23:32:43 and was SUCCESS by 23:32:47. R6: nothing to
do: web's deployment (`c1a312ca`) SUCCESS by itself; `/api/sign/<wrong
token>/pdf` answered `X-Frame-Options: DENY` at 23:31:59 and `SAMEORIGIN`
at 23:32:15; `/healthz` 200. **Push to web serving: about 1 min.**

**Observed at Release 31 (2026-10-31 UTC, no migrations: signing tokens masked
in the logs, `5ba67c1`, and proposals, letters and signature pages on the
letterhead, `762c0c6`):** R1: the owner ran the backup by hand;
`execsnowhq_prod_20261031_193546.sql.gz`, 8.8 MB, 19:35:50. **The first push
failed on Railway's side.** `5ba67c1`, pushed 19:39:34: five deployments
FAILED, none with a line from the app and no reason given (web `fb1f39ba`,
empty logs; worker `45732bd4`, built, then stuck in `INITIALIZING` until it
was removed; hand deploys web `f91915cb` and `ec16b194`, each failing during
`image push`; worker `64fea91b`, no build lines). The old web and worker kept
running throughout, `/healthz` 200. The exact gunicorn command passed
`--check-config` on the laptop, and the status page showed only "Degraded
Performance", so the cause is an inference, not a finding. The demo built
`762c0c6` without trouble at 21:08. Stopped after one retry and waited for
the owner. R2 again: `main` fast-forwarded `5ba67c1..762c0c6`, pushed
21:20:40, no hand deploy. R3–R5: nothing to do, no migration; the worker's
deployment (`f3e9c98b`) running 21:23:01. R6: nothing to do: web's deployment
(`2f7d0b25`) SUCCESS by itself by 21:23:10, `/healthz` 200;
`/api/sign/<wrong token>?via=sign:…` logged `<token>` in both places at
21:23:36. **Push to web serving: under 3 min.**

**Observed at Release 32 (2026-11-04 UTC, bank feeds on Plaid, `5d003bc`;
`finance 0016_bank_feeds` and `notify 0003_bank_feeds`, additive):** R1: the
owner ran the backup by hand; `execsnowhq_prod_20261104_185449.sql.gz`,
11.1 MB, 18:54:52. R2: `main` fast-forwarded `762c0c6..5d003bc`, pushed
18:57:44. **The Railway CLI was no longer linked in the repo folder** ("No
linked project found"), which cost about six minutes before R3; every command
from then on named the project: `-p 8f0dc06d-0265-4af7-8cab-2ec26c6eccca -e
production` (`execs-now-hq-live-app-no-testing`). R3: worker `e465065f`
`WAITING` for exactly the two (the first line read was 19:02:52, read late;
web's build had begun waiting at about 18:58:55). R4: applied by me
19:04:23–32, both `OK`. R5: `migrations current` 19:04:38, cluster starting
19:04:41. R5b: no new scheduled job (the nightly bank sync runs inside
`finance.keep_month_forecast`). R6: nothing to do, **but close**: web
`18094bb9` was at 331 s of its 360 s wait when R4 landed, listening 19:04:38,
SUCCESS by itself. From outside: `/healthz` 200, `/api/finance-bank/` 403
signed out (404 before), an unsigned `POST /webhooks/plaid` 400. **Push to
web serving: 6 min 54 s.** The Plaid variables are not set in production yet,
so the feature is hidden there until they are.

**Observed at Release 33 (2026-11-04 UTC, no migrations: the Track feed
editor's measure list no longer waits on Track (SkyRun Park City), pending
bank lines out of the P&L and CPA downloads, the Accounts table's fit;
`9e7b67e`):** R1: the owner ran the backup by hand;
`execsnowhq_prod_20261104_211853.sql.gz`, 11.2 MB, 21:18:59, media copied.
R2: `main` fast-forwarded `5d003bc..9e7b67e`, pushed 21:26:29, the project
named with `-p 8f0dc06d-… -e production` from the start. R3–R5: nothing to
do; worker `9f9ff6b2` `migrations current` 21:27:47, running 21:27:50. R6:
web `94c7bb01` SUCCESS by itself, listening 21:27:56; `/healthz` 200 and the
served bundle carries the editor's new text. **Push to web serving: 1 min
27 s.**

**Observed at Release 34 (2026-11-04 UTC, no migrations: the HubSpot and
Besty feed editors' menus no longer wait on the connection, `d0c3a0d`):**
R1: the newest dump was still Release 33's run-now,
`execsnowhq_prod_20261104_211853.sql.gz`, 11.2 MB, 21:18:59 (1 h 22 min
old). R2: `main` fast-forwarded `9e7b67e..d0c3a0d`, pushed 22:41:50. R3–R5:
nothing to do; worker `fe9d9663` `migrations current` 22:43:48, running
22:43:51. R6: web `c98640c5` SUCCESS by itself, listening 22:44:03;
`/healthz` 200 and the served bundle carries the shared reading line.
**Push to web serving: 2 min 13 s.**

**Observed at Release 35 (2026-11-05 UTC, one migration,
`scorecard 0012_google_reviews`: the Google reviews feed, `e595d62`):** R1:
the owner ran the backup by hand; `gcloud` was signed out, so read from
`railway logs --service backup`: `execsnowhq_prod_20261105_155242.sql.gz`,
11.5 MB, media copied. R2: `main` fast-forwarded `d0c3a0d..e595d62`, pushed
15:53:25. R3: worker `1e0750b2` `WAITING` 15:54:48, listing exactly
`scorecard.0012_google_reviews`. R4: applied by me 15:55:05–10, `OK`. R5:
`migrations current` 15:55:22, running 15:55:25. R5b: no new scheduled job
(the reviews are read on `scorecard.read_feeds`). R6: web `ad2561af` SUCCESS by
itself, listening 15:57:00; `/healthz` 200 and
`/api/scorecard/reviews/connection/` 403 signed out (404 before). **Push to
web serving: 3 min 35 s.** Connecting a profile needs `business.manage` on
the OAuth consent screen and Google's Business Profile API approval; until
then the card shows the "not approved" line.

**Observed at Release 36 (2026-11-05 UTC, two migrations,
`personal 0007_bank_feeds_personal` and `finance 0017_bank_feeds_personal`:
bank feeds on the personal side, `2099487`):** R1: no new run-now; the newest
dump was Release 35's, `execsnowhq_prod_20261105_155242.sql.gz`, 11.5 MB
(2 h 10 min old, after the day's 08:00 run; the backup log showed nothing and
`gcloud` was signed out, so it was taken from Release 35's reading). R2: `main`
fast-forwarded `e595d62..2099487`, pushed 18:03:17. R3: worker `b88a0f9f`
`WAITING` 18:05:01, listing exactly the two. R4: applied by me 18:05:16–22,
both `OK`. R5: running 18:05:38. R5b: no new scheduled job. R6: web
`84b22375` SUCCESS by itself, listening 18:05:25; `/healthz` 200 and the
served bundle carries the "Personal: bank feeds" card. **Push to web serving:
2 min 8 s.** The demo's own deploy of the same commit had failed earlier
(its start-up migration blocked by a reseed running at the same time) and was
redeployed by hand at 18:00:26, SUCCESS.

**Observed at Release 37 (2026-11-09 UTC, three migrations,
`accounts 0006_rate_count`, `crm 0056_outbox_website_reply_producer` and
`notes 0004_note_source_website`: the marketing site, the website's lead
endpoint, the logo palette and the client landing fix, `9397d7d`):** R1: the
owner ran the backup by hand: `execsnowhq_prod_20261109_201708.sql.gz`,
13.0 MB, media copied (the run's 30-day prune took the 2026-10-10 08:03 dump).
R2: `main` fast-forwarded `2099487..9397d7d`, pushed 21:25:50. R3: worker
`WAITING` 21:27:57, listing exactly the three; **the header was logged a
moment before its list**, so a read at that instant shows no migrations: read
the log again before judging it. R4: applied by me 21:28:14–21, all `OK`
(0006 creates `rate_count`; 0056 and 0004 are choices only, no SQL). R5:
`migrations current` 21:28:33, running 21:28:38. R5b: no new scheduled job.
R6: web `e1bbf71a` SUCCESS by itself; `/healthz` 200 at 21:28:59, and
`POST /api/public/leads` answers 503 (new route; `SITE_LEAD_TOKEN` not yet
set). **Push to web serving: about 3 min.** `enhq-site`'s deployment of the
push was **SKIPPED, "No changes to watched files"**, though `site/` changed:
its watch path was `site/**`. Set to `/site/**` the same evening
(`serviceInstanceUpdate`), and proved at Release 38. The owner deployed
`9397d7d` to the site by hand meanwhile (`0740e43d`, watch paths ignored).

**Observed at Release 38 (2026-11-10 UTC, one migration,
`crm 0057_pipeline_kind_website`, choices only, no SQL: the Website leads
pipeline, the approved privacy and terms pages, `6ffc959`):** R1: the owner
ran the backup by hand: `execsnowhq_prod_20261110_015251.sql.gz`, 13.3 MB,
media copied. R2: `main` fast-forwarded `9397d7d..6ffc959`, pushed 01:54:09.
R3: worker `WAITING` 01:55:21, listing exactly `crm.0057`. R4: applied by me
01:55:28–34, `OK`. R5: `migrations current` 01:55:57, running 01:56:03. R5b:
no new scheduled job. R6: web `dd54e7f5` SUCCESS by itself; `/healthz` 200 at
01:56:24, and `POST /api/pipelines/website-leads/` 403 signed out (new
route). **Push to web serving: about 2 min 15 s.** **`enhq-site` now deploys
from `main` on its watch path**: deployment `6f40e8d1` of the push built and
went live by itself (reason `deploy`, watch paths not ignored), the first
since the path became `/site/**`. A release that changes `site/` redeploys
the site; one that does not leaves it alone.

**Observed at Release 39 (2026-11-10 UTC, six migrations,
`tenancy 0024_aiactionsetting`, `aiconnect 0001_initial` (with the three
model tiers), `notes 0005_note_source_ai_app`, `scorecard
0013_reading_source_ai`, `strategy 0021_strategymaprow_from_ai_app` and
`work 0012_digest_from_ai_app`, all additive: AI apps over MCP, with mail
kept out, `757ff1d`):** R1: the owner ran the backup by hand:
`execsnowhq_prod_20261110_154850.sql.gz`, 13.5 MB, media copied. R2: `main`
fast-forwarded `6ffc959..757ff1d`, pushed 15:50:31. R3: worker `WAITING`
15:52:26, listing exactly the six. R4: applied by me 15:52:57–15:53:07, all
`OK`. R5: running 15:53:47. R5b: no new scheduled job. **R6a, first time:**
`mcp` deployment `13e4992f` SUCCESS by itself once R4 landed;
`https://mcp.getexecutivesnow.com/healthz` `ok`, an unsigned `POST /mcp` 401
naming its resource metadata, which names `https://app.getexecutivesnow.com`
as the authorization server. R6: web `196a3215` SUCCESS by itself; `/healthz`
200 and `/.well-known/oauth-authorization-server` 200 (new route). `enhq-site`
redeployed by itself (the release changed `site/`: the privacy and terms
paragraphs on AI apps). **Push to everything serving: about 3.5 min.**

**The `mcp` services** (created 2026-11-10 through Railway's API, before
Release 39): production `632a48cd-7ce2-46b2-90bd-2705edbfab60` (branch
`main`, `mcp.getexecutivesnow.com`, CNAME `xjr610za.up.railway.app`) and the
demo's `55c1e002-d27e-441d-a326-2bf48c808c52` (branch `dev`,
`mcp-demo.getexecutivesnow.com`, CNAME `7pdd9jja.up.railway.app`), each with
its `_railway-verify` TXT record at GoDaddy. Their variables are Railway
references to each web variable (`${{execs-now-hq.NAME}}`), plus
`MCP_PUBLIC_URL` and `PORT=8080`: **a variable added to web later must be
added to `mcp` the same way.** Production's first deploy, of `main` before
Release 39, FAILED as expected (no `scripts/start_mcp.sh` yet).

**Observed at Release 40 (2026-11-12 UTC, five migrations,
`billing 0012_card_payment_hold`, `work 0013_taskupdate_source_playbook`
(choices only, no SQL), `centers 0001_initial`, `centers 0002_seed_catalog`
and `scorecard 0014_kpi_library_entry`, all additive: Command Centers, the
configurable NMI host and the "Pause card payments" switch, the demo's
fixes, `057400d`):** R1: the owner ran the backup by hand:
`execsnowhq_prod_20261112_214918.sql.gz`, 15.3 MB, landed 21:49:34. R2:
`main` fast-forwarded `757ff1d..057400d`, pushed 21:51:18. R3: worker
`c7fb3c48` `WAITING` 21:53:14, listing exactly the five (the header was
logged before its list again; read twice). Web `55548e92` waiting from
21:53:01. R4: applied by me 21:53:38–47, all `OK`. R5: `migrations current`
21:53:50, running 21:53:55. R5b: no new scheduled job. R6a: `mcp`
`75611c28` SUCCESS by itself, `/healthz` `ok`. R6: web `55548e92` SUCCESS
by itself, gunicorn listening 21:53:53; `/healthz` 200 and
`/api/command-centers/` 403 signed out (404 before) at 21:54:35.
`enhq-site` `94cb0385` SUCCESS (the release changed `site/`). **Push to web
serving: about 2 min 35 s.** Card payments are unchanged: `NMI_LIVE_CALLS`
is true and `NMI_API_HOST` unset, so charges go to `secure.nmi.com` as
before, and the new hold table is empty.

**Observed at Release 41 (2026-11-13 UTC, one migration,
`scorecard 0015_bonus_unit_rules_and_teams`, additive: per-unit pay and teams
on bonus plans, the all-time reviews total, `4065f35`):** R1: the owner ran
the backup by hand: `execsnowhq_prod_20261113_021843.sql.gz`, 15.3 MB, landed
02:18:48. R2: `main` fast-forwarded `057400d..4065f35`, pushed 02:20:05. R3:
worker `ec8bec71` `WAITING` 02:22:53, listing exactly `scorecard.0015`. R4:
applied by me 02:23:10–15, `OK`. R5: `migrations current` 02:23:27, running
02:23:30. R5b: no new scheduled job. R6a: `mcp` `cbc44c81` SUCCESS by itself,
`/healthz` `ok`. R6: web `4f2a9118` SUCCESS by itself by 02:23:37; `/healthz`
200. `enhq-site` not rebuilt (no change under `site/`). **Push to web serving:
about 3 min 32 s.** Card payments stay paused by the platform owner's switch.

**Observed at Release 42 (2026-11-14 UTC, eighteen migrations, all additive,
`d403a92`: the plans engine, the worksheet engine, the connector rails, the
SOP studio, This week's team view, the card form fix):** R1: the owner ran the
backup by hand: `execsnowhq_prod_20261113_235448.sql.gz`, 15.9 MB, done by
23:55 (`gcloud` signed out, so read from `railway logs --service backup`). R2:
`main` fast-forwarded `4065f35..d403a92`, pushed 00:00:08. R3: worker
`ee36e2ad` `WAITING` 00:01:33, its ten shown the first ten in plan order; web's
own `WAITING` line at 00:01:46 named all eighteen, exactly the release's. R4:
applied by me 00:01:52–02:13, all eighteen `OK` (`aiconnect 0002`, `centers
0003–0004`, `crm 0058–0060`, `notify 0004–0005`, `plans 0001–0002`,
`platform 0002`, `scorecard 0016–0017`, `work 0014–0015`, `tenancy 0025`,
`sops 0001`, `tools 0001`). R5: `migrations current` 00:02:43, running
00:02:47. R5b: no new scheduled job. R6a: `mcp` `40bf2c98` current 00:02:34,
`/healthz` `ok`. R6: web `884dc040` SUCCESS by itself, gunicorn booting
00:02:20; `/healthz` 200 and `/api/sops/` 403 signed out (404 before).
`enhq-site` SKIPPED (no change under `site/`). **Push to web serving: about
2 min 12 s.** Card payments stay paused by the platform owner's switch.

**Observed at Release 43 (2026-11-14 UTC, one migration,
`sops 0002_sop_layout_and_training`: new columns with database defaults, one
new table, two unique constraints, and one write that numbers existing SOPs
in a new column, which the owner's "release" approved; `88a84a5`: SOPs in
eleven sections, the card form's words, the sandbox proofs):** R1: the owner
ran the backup by hand: `execsnowhq_prod_20261114_222411.sql.gz`, 16.0 MB,
landed 22:24:14. R2: `main` fast-forwarded `d403a92..88a84a5`, pushed
22:25:53. R3: worker `66e74ced` `WAITING` 22:27:52, listing exactly
`sops.0002`. R4: applied by me 22:28:03–11, `OK`. R5: `migrations current`
22:28:26, running 22:28:30. R5b: no new scheduled job. R6a: `mcp` `a285a290`
SUCCESS by itself, `/healthz` `ok`. R6: web `f20da588` SUCCESS by itself,
gunicorn listening 22:28:17; `/healthz` 200, and the served bundle carries
"Enter your card number" and no "Field is empty". `enhq-site` SKIPPED (no
change under `site/`). **Push to web serving: about 2 min 24 s.** Not
checked: the numbers the write gave production's SOPs (a production shell
read waits on the owner's ask).

**Observed at Release 44 (2026-11-16 UTC, two migrations,
`billing 0013_refunds_and_test_mode` and `finance 0018_refunds_and_test_mode`:
two new tables, new columns with database defaults, check and unique
constraints, no write; `b679800`: void and refund from the app, the card
processor's Test Mode, and two date-dependent demo-seed checks):** R1: the
owner ran the backup by hand: `execsnowhq_prod_20261116_183119.sql.gz`,
16.7 MB, landed 18:31:23. R2: `main` fast-forwarded `88a84a5..b679800`, pushed
18:32:03. R3: worker `07eec4d6` `WAITING` 18:33:56, listing exactly
`billing.0013` and `finance.0018`. R4: applied by me 18:34:14–26, both `OK`.
R5: `migrations current` 18:34:31, running 18:34:35. R5b: no new scheduled job
(a lost refund answer is found by the existing `billing.resolve_card_payments`).
R6a: `mcp` `b11a2de8` SUCCESS by itself, `/healthz` `ok`. R6: web `a278c7ff`
SUCCESS by itself, gunicorn listening 18:34:29 (its wait was at 70 s of 360 s);
`/healthz` 200, and the served bundle carries "Refund or cancel this payment"
and "Clear test payments". `enhq-site` SKIPPED. **Push to web serving: about
2 min 26 s.** Not checked: what the live key's `test_mode_status` reads (a
production read waits on the owner's ask; the line is in `docs/p4_billing.md`
§12).

**Observed at Release 45 (2026-11-17 UTC, two migrations,
`billing 0014_automatic_billing` (three new tables, new columns with database
defaults, check and partial unique constraints, no write) and
`notify 0006_payments_notices` (choices only, a no-op); `fb4b4d3`: recurring
invoices that bill automatically, auto-pay never passing over an invoice
silently, and each service reporting its own real calls):** R1: the owner ran
the backup by hand: `execsnowhq_prod_20261117_035420.sql.gz`, 17.1 MB, landed
03:54:24. R2: `main` fast-forwarded `b679800..fb4b4d3`, pushed 03:55:30. R3:
worker `WAITING` 03:56:57, listing exactly `billing.0014` and `notify.0006`.
R4: applied by me 03:57:09–29, both `OK`. R5: `migrations current` 03:57:34,
then the new start line **"worker: real calls to the card processor OFF."**,
running 03:57:42. R5b: no new scheduled job (automatic billing rides the 5:00
and 9:00 jobs). R6a: `mcp` `336d06be` SUCCESS by itself, `/healthz` `ok`. R6:
web `00523adb` SUCCESS by itself (its wait was at 20 s of 360 s), **"web: real
calls to the card processor on."**, gunicorn listening 03:57:46; `/healthz`
200, and the served bundle carries "Bill automatically", "Agree and start
automatic billing", "Run the next billing now" and "Refused today".
`enhq-site` SKIPPED. **Push to web serving: about 2 min 16 s.** The worker's
`NMI_LIVE_CALLS` is still off (the owner's step, `docs/p4_billing.md` §14.1):
nothing is charged by schedule until it is set, and Practices shows it in red.

**Observed at Release 46 (2026-11-17 UTC, no migration; `5db7eff`: auto-pay
beside automatic billing, the box's words, and the daily jobs keeping practice
time, `docs/p4_billing.md` §14.11):** R1: the owner ran the backup by hand:
`execsnowhq_prod_20261117_200005.sql.gz`, 17.5 MB, landed 20:00:09. R2: `main`
fast-forwarded `fb4b4d3..5db7eff`, pushed 20:01:44. R3–R5: nothing waited; the
worker logged `migrations current` 20:02:51, **"worker: real calls to the card
processor on."** (the owner had set `NMI_LIVE_CALLS` on `qcluster`, its redeploy
at 15:55), running 20:02:58. **R5b, needed:** `ensure_schedules` created
`tenancy.keep_local_hours` for both practices and moved 8 daily jobs each back
onto practice time (a second run showed the 5:00, 7:00 and 9:00 jobs at 12:00,
14:00 and 16:00 UTC, and moved nothing); the new job ran for both at 20:04.
R6a: `mcp` `4d297a7e` SUCCESS, `/healthz` `ok`. R6: web `4e3defc2` SUCCESS by
itself 20:03:06, `/healthz` 200, the served bundle carries "Auto-pay for other
invoices" and "Last charge". `enhq-site` SKIPPED. **Push to serving: about
1 min 22 s.**

**Observed at Release 47 (2026-11-18 UTC, one migration,
`scorecard 0018_kpifeed_date_is` (one column with a database default, no
write); `c9c71f8`: "Set up KPIs from a sheet", and "Clear test payments"
asking reopen or void with no default):** R1: the owner ran the backup by
hand: `execsnowhq_prod_20261118_015917.sql.gz`, 18.2 MB, landed 01:59:22. R2:
`main` fast-forwarded `5db7eff..c9c71f8`, pushed 02:07:49. R3: the worker
`WAITING` for exactly `scorecard.0018`, **seen late**: my watcher read
`railway logs <deployment id>` without `--service`, which answers "No service
linked" and printed nothing through its filter, so `WAITING` sat about 14
minutes unseen. R4: applied by me 02:23:47–51, `OK`. R5: `migrations
current` 02:24:08, "worker: real calls to the card processor on.", running
02:24:15. R5b: no new scheduled job. **R6, by hand**: web and `mcp` had given
up waiting (both FAILED, the old web serving throughout); deployed `c9c71f8`
to web (`c832e0bf-8cef-4d1d-911a-10588e0f279f`) and `mcp`
(`632a48cd-7ce2-46b2-90bd-2705edbfab60`) with `serviceInstanceDeployV2` at
02:24:16; both SUCCESS by 02:24:59, `/healthz` 200 and `ok`; the served
bundle carries "Set up KPIs from a sheet" and "Reopen their invoices, or void
them?", and `/api/scorecard/sheet-setup/open/` answers 403 signed out.
**Push to serving: about 17 min 10 s**, all of it the missed `WAITING`. A log
watcher names its service (`--service qcluster` with `-p`/`-e`) and shows its
first read before it is trusted.

**Observed at Release 48 (2026-11-19 UTC, one migration,
`scorecard 0019_kpi_priority` (one column with a database default, no
write); `239e3a3`: company lists clients first, scorecard priority, a KPI's
connector in setup, 25 seats for a new client):** R1: the owner ran the
backup by hand: `execsnowhq_prod_20261119_011135.sql.gz`, 18.7 MB, landed
01:11:40. R2: `main` fast-forwarded `751850f..239e3a3`, pushed 01:13:36; the
worker deployment `e1e6f7fd` appeared 11 s later. R3: the watcher (a Monitor
on `railway deployment list` and `railway logs <id> --service qcluster` with
`-p`/`-e`, its first read checked) saw `WAITING` for exactly
`scorecard.0019` at 01:14:41. R4: applied by me 01:14:57–15:01, `OK`. R5:
`migrations current` 01:15:15, running 01:15:20. R5b: no new scheduled job.
R6: web `e0e7eed0` and `mcp` `64fedd6c` SUCCESS by themselves by 01:15:41,
`/healthz` 200 and `ok`; the served bundle carries "The number comes from",
"Top priority" and "Other companies". **Push to serving: about 2 min 5 s.**
The commit's gate ran with `TZ=UTC`: between 17:00 and midnight Mountain
about ten older tests compare the laptop's date with the app's UTC date and
fail on any commit; all pass in UTC.

**Observed at Release 49 (2026-11-20 UTC, four migrations, all additive:
`crm 0061_company_intake_forms`, `work 0016_intake_task_source`,
`intake 0001_initial` and `notify 0007_intake_notices`; `3837c62`: intake
forms (P14), the proof script's fixes, the practice's dates, intake made
SkyRun's alone):** the full gate passed first (backend 5530, frontend 1560).
R1: the owner ran the backup by hand:
`execsnowhq_prod_20261120_162702.sql.gz`, 19.3 MB, landed 16:27:08. R2:
`main` fast-forwarded `239e3a3..3837c62`, pushed 17:17:16. R3: the worker
waited at 17:18:27 for exactly those four. R4: applied 17:18:45–58. R5:
`migrations current` 17:19:01, running 17:19:07. R5b: `ensure_schedules`, for
`intake.place_owner_dates` (hourly) and `intake.purge` (daily at 3:00). The
owner ran it, because auto mode refused mine. Its output never
reached me, but the worker's log shows `intake.place_owner_dates` running
hourly for both practices; `intake.purge` had not yet been seen in a log
window. R6: web and `mcp` came up by themselves by 17:19:37, `/healthz` 200.
**Push to serving: about 2 min 21 s.** After the release, the owner switched
intake forms on for SkyRun Park City in the Railway shell (`python manage.py
intake_forms c4e5ca2a-bee1-4b11-976b-838d63544de1 on`); SkyRun's submissions
since show it's on. Still open: the hourly owner-dates job still places dates
already held for a company that has since been switched off.

**Observed at Release 50 (2026-11-23 UTC, no migration; `e010c77`: intake
sensitive values save as they're typed and a send never starts without them
(`0ba527d`), the link's start date made plain, the read-only intake read,
Release 49's record):** the full gate passed first on tree `5b7e33d` (backend
5553, frontend 1573). R1: the owner's run-now:
`execsnowhq_prod_20261123_172823.sql.gz`, 19.8 MB, landed 17:28:27. R2:
`main` fast-forwarded `3837c62..e010c77`, pushed with `dev` at 17:33:07; the
worker, web and `mcp` deployments (`fea19e9e`, `3c2fb252`, `d83f0bba`)
appeared at 17:33:09. R3/R4: no migration, and no `WAITING` on the new
worker. R5: `migrations current` 17:34:09, the cluster starting 17:34:16; the
worker and web both print "real calls to the card processor on". R5b: no new
scheduled job. R6: web listening 17:34:14; all three SUCCESS by 17:34:39;
`/healthz` 200 and `mcp` `ok`; the served bundle carries "Track shows the
owner on the unit from this date." and "Start today". **Push to serving:
about 1 min 7 s.** A watcher polling `railway deployment list` with `-p`/`-e`
for the three services, and the new worker's log for `WAITING`, saw the new
ids on its first read.

**Observed at Release 51 (2026-11-25 UTC, ten migrations: `crm 0062` and
`0063`, `intake 0002`–`0004`, `agreements 0001`–`0004` and `notify 0008`;
nothing dropped from an existing table: `agreements 0002` adds intake ticks
from the old rule and `0004` swaps a constraint and fills a date, both on
tables new in the release; `49e2d75`: owner agreements (P15), tax numbers on
the intake form, the demo walk's fixes):** the full gate had passed on that
exact tree (`5f1c339`, 06:20 UTC, in `.git/green-trees`; its counts weren't
kept). Before the push, the SQL of the five migrations missing from
`~/enhq-walks/owner-agreements/migrations.sql` was written beside it as
`migrations_later.sql`. R1: the owner's run-now:
`execsnowhq_prod_20261125_215652.sql.gz`, 20.8 MB, landed 21:56:58. R2:
`main` fast-forwarded `e010c77..49e2d75` without a checkout (`git fetch .
dev:main`, then `git push origin main`), pushed 22:13:09; the worker, web and
`mcp` deployments (`346825c5`, `16a971e8`, `a7a5b729`) appeared at
22:13:14–15. R3: the worker waited at 22:14:24 for exactly the ten, all shown
(in another order than the laptop's plan); web's own line at 22:14:28 named
the same ten. R4: applied by me 22:14:52–22:15:06, each `OK`. R5:
`migrations current` 22:15:34, "real calls to the card processor on", the
cluster running 22:15:40. R5b: `ensure_schedules` for `agreements.tick`
(hourly), run by the owner from a copy-paste block, as at Release 49: created
for both practices, the rest updated; the worker ran it for both at 22:20:10,
each `Processed`. R6: web and
`mcp` SUCCESS by themselves at 22:15:28; `/healthz` 200 and `mcp` `ok`;
`/api/agreements/companies` answers 403 unsigned (404 before). **Push to
serving: about 2 min 19 s.** No R6b: P16 (`card-page-scripts`) is not in this
release. Release 50's watcher caught every step; reading the worker's log by
hand the moment its deployment showed SUCCESS found `WAITING` 15 s after it
was logged.

**Observed at Release 52 (2026-11-26 UTC, no migration; `1e48818`: the fix
round before Michael's test drive: the authorization's consent names the
signer, `.sr-only` has a rule, two people of one name show their roles, the
welcome's tax line, a test send in plain words; and Release 51's record):**
the full gate had passed on that exact tree (`debccd0`, 01:00 UTC, run with
`TZ=UTC`: backend 5730, frontend 1617). R1: the owner's run-now:
`execsnowhq_prod_20261126_021912.sql.gz`, 20.8 MB, landed 02:19:18. R2: `main`
fast-forwarded `49e2d75..1e48818` without a checkout, pushed 02:24:28; the
worker, web and `mcp` deployments (`b30bbf4a`, `e0a87594`, `6e910c37`)
appeared at 02:24:33–34. R3/R4: no migration, and no `WAITING` on the new
worker. R5: `migrations current` 02:25:27, "real calls to the card processor
on", the cluster starting 02:25:39 and running 02:25:40. R5b: no new scheduled
job. R6: the worker, `mcp` and web SUCCESS by themselves at 02:25:30, 02:25:31
and 02:25:39; `/healthz` 200 and `mcp` `ok`; the served bundle carries the
`.sr-only` rule and "would create or set", and the form's bundle "The
onboarding form that follows asks for one tax number" where the old one had
"never asks". **Push to serving: about 1 min 11 s.** No R6b: P16
(`card-page-scripts`) is not in this release. Release 51's watcher, with only
the commit changed, caught every step.

**Observed at Release 53 (2026-11-26 UTC, docs only, no migration; `353daf1`:
Release 52's record):** the full gate passed first on tree `fff6ee1` (02:48
UTC, `TZ=UTC`: backend 5730, frontend 1617). R1: the owner's run-now:
`execsnowhq_prod_20261126_022809.sql.gz`, 20.8 MB, landed 02:28:14. R2: `main`
fast-forwarded `1e48818..353daf1`, pushed with `dev` at 02:48:41; the worker,
web and `mcp` deployments (`5e89b221`, `bbbdc828`, `678c40ec`) appeared at
02:48:46–47. **Railway rebuilds all three for a push that changes only
`docs/`.** R3/R4: no `WAITING`. R5: `migrations current` 02:49:13, the cluster
running 02:49:19. R5b: none. R6: `mcp`, the worker and web SUCCESS by
themselves at 02:49:12, 02:49:20 and 02:49:29; `/healthz` 200 and `mcp` `ok`;
the served bundles are Release 52's own four files, so the code is unchanged.
**Push to serving: about 48 s.**

**Observed at Release 54 (2026-11-27 UTC, two migrations, both additive:
`cardpages 0001` creates four new tables, `card_page_setting`, `_baseline`,
`_check` and `_violation`, with their indexes and one foreign key between
two of them, and `crm 0064` has no SQL, a new choice on an existing field;
`74419cd`: the card pages' script controls (P16), merged into `dev` with the
bonus sweep's id fix):** the full gate had passed on that exact tree
(`9580044`, just before the commit at 19:58 UTC: backend 5772, frontend
1628). Before the release, the demo deployed the merge from `dev` (`d194f879`, SUCCESS 20:00:01) and applied
both migrations itself; the owner's `card_pages status` there showed 0
violations. R1: the scheduled dump, no run-now:
`execsnowhq_prod_20261127_080148.sql.gz`, 20.9 MB, landed 08:01:52. R2: `main`
fast-forwarded `353daf1..74419cd` without a checkout (`git fetch . dev:main`),
pushed 20:59:43; the worker deployment (`10269550`) was seen at 20:59:47. R3:
the worker waited at 21:00:39 for exactly the two. R4: applied by me
21:01:02–08, each `OK`. R5: `migrations current` 21:01:14, the cluster
running 21:01:19. R5b: `ensure_schedules`, run by the owner from a
copy-paste block: `created platform.card_pages_check next run 2026-11-28
13:00 UTC`, the 46 jobs of the two practices updated. R6: web (`b48ead04`)
and `mcp` (`1bde6aba`) SUCCESS by themselves by 21:01:48; `/healthz` 200 and
`mcp` `ok`. **Push to serving: about 2 min 5 s.** P16's own checks: the live
headers by `curl` (the first read came back empty, the retry was right): `/`,
`/invoices`, `/pay/x` and `/settings/billing` carry the card policy, enforced,
with `https://secure.vaultixpay.com/token/Collect.js` and the frames
`secure.nmi.com` and `secure.vaultixpay.com`; the three bank pages add only
Plaid's script and frames; reports go to
`https://app.getexecutivesnow.com/csp-report`. The entry script
(`index-D7tZPawl.js`, the demo's own bundle) matches its `integrity`;
Collect.js answers 200. P16 step 5, the live card form, by the owner.
Executives Now isn't billed, so Settings, Billing has no "Replace the
card". Instead, acting as the Client owner of the test client Acme
Facilities, Invoices, "Card on file and auto-pay": the card number, expiry
and security code fields appeared, from `secure.vaultixpay.com`. Nothing
was typed, then Cancel. The console's only policy line was Apple's Apple Pay script
refused, which is also the only report browsers sent after the release
(21:59, `/invoices`, ×1). Starting "Act as" logged ~20 GETs answered 403
or 404 (21:56:00 and 21:56:48), the same set as under Release 53 (11-26
03:31:06): not from this release. P16's step 5 now describes this way in.
R6b, the first approval, by the owner at 22:00: "3 scripts on 3 pages"
(the pages `/pay/card-page-check`, `/invoices` and `/settings/billing`; the
scripts: the entry script, the one part it loads, `index-p9O_qjoa.js`, and
Collect.js); "(the first approval)". `card_pages check` at 22:30: "As approved". The
first daily check runs 2026-11-28 13:00 UTC. A watcher in the background
(the new worker deployment's id, then its log for `WAITING`) caught every
step.

**Observed at Release 55 (2026-11-28 UTC, no migration; `158875c`: the
security updates (P17, `docs/p17_security_updates.md`) and the CLAUDE.md line
naming the gate's audit):**

The release carried:
- every dependency with a known advisory, updated to a fixed version;
- the gate's dependency audit;
- Dependabot;
- a fresh Debian package step on every build;
- Django's admin and allauth's unused pages closed.

*The gate.* It had passed on that exact tree (`6f43cda`, 01:30 UTC, run with
`TZ=UTC`): backend 5838, frontend 1628, audit 0 blocking.

*The demo first.* It built `067382e` (`00fd0111`, SUCCESS 01:04:35) and
`158875c` (`96cc2693`, SUCCESS 01:33:21). Each build ran the system-package
step afresh: 64 fetches, and the first build upgraded `libpam*`
1.5.2-6+deb12u3 and `libzstd1`. Each running service's
`/etc/enhq-system-packages` named its own commit, with
`still_upgradable=0`. `/admin/` and password reset answered 404. A made-up
Summit Associate's invitation link and sign-in link each signed them in, and
a used one was refused. No real visitor's account was used.

*R1–R6.*
- R1: the owner's run-now: `execsnowhq_prod_20261128_014116.sql.gz`, 21.0 MB,
  landed 01:41:20.
- R2: `main` fast-forwarded `74419cd..158875c`, pushed 01:43:26; the worker
  deployment (`2e61eceb`) was seen at 01:43:32.
- R3/R4: no `WAITING`; `migrations current` 01:44:59.
- R5: "real calls to the card processor on", the cluster running 01:45:05.
- R5b: none.
- R6: worker SUCCESS 01:45:03; web (`3a584187`) and `mcp` (`38be5510`)
  SUCCESS by themselves by 01:45:43; `/healthz` 200 and `mcp` `ok`. **Push to
  serving: about 2 min 17 s at most.** The system-package step and
  `pip install` now run on every build.

*The checks after.*
- Both services' records read `commit=158875c…` (web `built=01:44:21Z`, worker
  `01:43:52Z`) with `still_upgradable=0`.
- `/admin/`, `/admin/login/`, password reset and change, and both sign-up
  pages answer 404; `/accounts/login/` redirects to `/`.
- Google sign-in starts at Google with the registered callback
  (`/accounts/google/login/callback/`), which is live: 401 with no sign-in in
  progress.
- The email-link request answers its constant 200 for a made-up address; no
  real person was signed in.

*R6b.* `card_pages check --no-alert` at 01:46:59 said "As approved": the
app's script files, their hashes and the headers were the same as Release
54's approval. **No approval was needed.** The watcher was Release 54's,
carried on to web and `mcp`.

**Observed at Release 56 (2026-12-04 UTC, five migrations, all additive;
`0a3a608`: P18 Requests, its follow-ups, and react-router 7.18.5):**

The release carried:
- P18 Requests (`docs/p18_requests.md`), merged into `dev` as `e6ee548`,
  and its follow-ups `0a3a608`. Requests is switched on per company by
  `manage.py request_queue`, which was **not** run: Requests is off for
  every company.
- react-router 7.18.5, the security update (`5b5c80e`), which had to be
  live by 2027-01-01.
- The migrations: `agreements 0005_staffaccess_requests_manage` (a false
  column), `crm 0065_requests_enabled_and_notice` (a false column; the
  outbox choice has no SQL), `notify 0009_notice_kind_requests` (no SQL),
  `request_queue 0001_initial` (five new tables), `scorecard
  0020_reading_counts` (an empty JSON column). No data step.
- No billing or gateway code: between `158875c` and `0a3a608` only the two
  Vaultix audit documents and two billing test files differ.

*The gates.* Each commit's full gate passed on its exact tree, with
`TZ=UTC`: `e6ee548` (tree `d97e1fc`): backend 5985, frontend 1646;
`0a3a608` (tree `01f9f84`): backend 5988, frontend 1649; audit 0 blocking
on both. Before the release the demo deployed `0a3a608` (`81588e0b`,
SUCCESS 20:09:44) and applied the five itself; `execsnowhq_local` had them
since 19:39.

*The demo's card processor (asked before the release).* The demo's start
line says "web: real calls to the card processor on": `NMI_LIVE_CALLS` is
true there, which the demo's variable list (B3) doesn't record. Read on the
demo at 22:09 UTC, printing no key: `demo platform account mode: sandbox |
host: sandbox.nmi.com | real calls: True | practice accounts: ['sandbox']`.
Every call it can make goes to NMI's sandbox.

*R1–R6.*
- R1: the owner's run-now: `execsnowhq_prod_20261204_221252.sql.gz`, 23.6 MB,
  landed 22:12:56.
- R2: `main` fast-forwarded `158875c..0a3a608` (`git fetch . dev:main`),
  pushed 22:13:46; worker `21fc90e5`, web `647269f6` and `mcp` `032cf0cd`
  created 22:13:48.
- R3: the worker waited at 22:15:23 for exactly the five (all five shown).
- R4: applied by me 22:15:39–48, each `OK`.
- R5: `migrations current` 22:15:57, "worker: real calls to the card
  processor on.", the cluster running 22:16:03; `work.tick`,
  `resolve_card_payments`, `process_notes` and the meetings backfill
  processed from 22:17:03, no error.
- R5b: none (`ensure_schedules` unchanged).
- R6: web, `mcp` and the worker SUCCESS by themselves by 22:16:12;
  `/healthz` 200 and `mcp` `ok`. **Push to serving: about 2 min 26 s.**
- After: on production, 0 of 45 companies with Requests on; no calendar,
  request type or request.

*R6b.* `card_pages check --no-alert` at 22:16:38: "Changed". The entry
script `index-D7tZPawl.js` became `index-C1bCD4rN.js` on `/invoices`,
`/pay/card-page-check` and `/settings/billing`, "exactly the files of the
release now running"; and **Collect.js had changed on the gateway's side**
(sha256 `0de27db2…` approved, `5354ead6…` now), which this release didn't
do. As R6b says, I stopped and looked before approving: it is NMI's own
update of 2026-12-03 16:50 UTC, byte-identical on `secure.nmi.com`, adding
accessible titles to the payment frames, with no address added or removed.
The evidence (both versions, the diff, the hashes) is in
`docs/card_page_scripts.md`, "Changes to Collect.js, approved". The daily
check had found it at 13:00:04 and alerted the owner (Notice, and the email
sent 13:00:06). The owner approved both. **Two approvals were recorded, 25
s apart**, each with the note "Release 56: P18 Requests, react-router
7.18.5, NMI Collect.js update of Dec 3" and "by Bryan":
- 22:28:15, run by me on the owner's message, which was the approve line
  itself. It printed both changes.
- 22:28:40, the owner's own run of the same line. It printed "Nothing had
  changed." `approve` compares with the newest approval, which was the one
  25 s before.

The two record the same three scripts. `card_pages check --no-alert` at
22:28:23 and 22:30:40: "As approved".

---

## Part A — the owner's steps, in order

### A0. Protect `main` on GitHub — *now; five minutes*

1. GitHub → `bbakersc55/execs-now-hq` → **Settings → Rules → Rulesets → New
   branch ruleset** (older screens: Settings → Branches → Add rule).
2. Name it `main`. Enforcement: **Active**. Target: **the default branch**
   (`main`).
3. Tick **Restrict deletions** and **Block force pushes**. Tick nothing else.
   Requiring pull requests or status checks would block my "release" merge,
   which is a plain push after the suite passes here.
4. Leave the bypass list empty, and save.
5. Tell me. I cannot check it from here: a dry-run push never reaches GitHub,
   and there is no `gh` on this laptop. So its first real test is the first
   force-push anyone tries, which should be never.

### A1. Railway account and project — *any time before B1*

1. Create the Railway account (or sign in) and put a payment method on it.
   Two Postgres databases and four app services will exceed the free allowance.
2. Create one **project** named `execs-now-hq`. Make two **environments** in it:
   `production` and `demo`. Each gets its own Postgres (B1, B3), **at version
   16**, to match the laptop and the image's `pg_dump`. If Railway offers only
   a newer version, stop and tell me, because the Dockerfile changes with it.
   - `production` will hold `web`, `qcluster`, `backup` and `Postgres`, from `main`.
   - `demo` will hold `web` and `Postgres` only, from `dev`. **No qcluster.**
3. Connect the GitHub repo `bbakersc55/execs-now-hq` to the project. This is
   Railway's GitHub app, and it asks for access to that repo only. Grant access
   to this repo only, not "all repositories".
4. Invite nobody else for now.
5. Tell me it is done. I do the service configuration (B1). Adding a service
   yourself is fine too, but leave its settings to me so the three services match.

### A2. DNS — two CNAMEs, `app` and `demo` — *after B1 and B3 give you the targets*

1. Once both web services exist: Railway → **production** → web → Settings →
   Networking → **Custom domain** → `app.getexecutivesnow.com`; and **demo** →
   web → the same → `demo.getexecutivesnow.com`. Railway shows a CNAME target
   for each, something like `xxxx.up.railway.app`. They are different targets.
2. At your DNS host for `getexecutivesnow.com`, add two **CNAME** records:
   - Name `app` → the production target
   - Name `demo` → the demo target
   - TTL: the lowest your host allows (300 s is typical) until cutover is done
3. Change nothing else. **Do not touch the MX, SPF, DKIM or DMARC records.**
   Workspace mail depends on them, and the app needs no DNS records of its own
   in Beta (build plan Phase 7 §2).
4. Railway issues the TLS certificate once the CNAME resolves. Tell me when the
   custom domain shows as verified.

Pointing both CNAMEs early is safe. Until cutover, `app` serves an empty
database (it stays empty until the final restore, C7), and `demo` serves only
fictional data.

### A3. Google OAuth — redirect URIs for the new host — *before C5*

In the **`execs-now-hq`** GCP project → APIs & Services → Credentials → the
existing **Web application** OAuth client (the one the laptop uses). **Add these
URIs. Remove none.** The localhost URIs must stay, because the laptop remains the
development machine.

**Authorized JavaScript origins**, add:
- `https://app.getexecutivesnow.com`

**Authorized redirect URIs**, add both. They are two different consents, and a
missing one fails at Google's screen with `redirect_uri_mismatch`:
- `https://app.getexecutivesnow.com/accounts/google/login/callback/` (signing in)
- `https://app.getexecutivesnow.com/accounts/gmail/callback` (Gmail **and** Drive
  consent; both use this one callback)

**For the demo**, in the same pass, add:
- Authorized JavaScript origin: `https://demo.getexecutivesnow.com`
- Redirect URI: `https://demo.getexecutivesnow.com/accounts/google/login/callback/`
  (signing in only)
- Do **not** add the demo's `/accounts/gmail/callback`. The demo never connects
  Gmail or Drive, and refuses to (B3).

Sign-in stays Internal, so only `@getexecutivesnow.com` accounts can sign in to
the demo, and only those the seed gave a membership (`--ff-email`). A prospect
you show it to watches you drive; they do not get a login.

The consent screen stays **Internal**. Nothing else on it changes.

### A4. Secrets — *entered by you, in Railway, before B4 and C6*

You enter these values yourself in Railway → service → Variables. **Do not paste
any of them into this conversation.** I set every non-secret variable; B1 lists them.

| Variable | Where it goes | Value |
|---|---|---|
| `FIELD_ENCRYPTION_KEY` | production **web and qcluster** | **The exact value from the laptop's `.env`.** Copy it; do not generate a new one. Every stored Anthropic key and OAuth token was encrypted with it, and a new key makes all of them unreadable. |
| `DJANGO_SECRET_KEY` | production web and qcluster (same value in both) | A **new** value. Generate: `.venv/bin/python -c "import secrets; print(secrets.token_urlsafe(50))"`. Do not reuse the laptop's. |
| `GOOGLE_OAUTH_CLIENT_SECRET` | production web and qcluster | From the laptop's `.env`. The client ID is not secret; I set it. |
| `GOOGLE_SA_APP_JSON` | production web and qcluster | The **full contents** of `~/.config/execs-now-hq/sa-app.json`, the app's service-account key (Speech-to-Text, media bucket). The variable holds the JSON itself, not a path. B2 makes the app read it that way. |
| `GOOGLE_SA_BACKUP_JSON` | production **backup cron only** | A **new** service-account key for backups (A4a). |
| `SENTRY_DSN` | production web and qcluster | Optional. Only if you want error reporting from day one (A5 in the assumptions). |

**The demo gets its own values, never production's:**

| Variable | Demo web | Value |
|---|---|---|
| `DJANGO_SECRET_KEY` | yes | A **new** value, different from production's |
| `FIELD_ENCRYPTION_KEY` | yes | A **new** Fernet key (the command is in `.env.example`). Nothing real is ever encrypted with it |
| `GOOGLE_OAUTH_CLIENT_SECRET` | yes | The same OAuth client's secret (sign-in only on the demo) |
| `GOOGLE_SA_APP_JSON` | yes | The **demo** service account's key (A4b), not the app's |

**The production encryption key goes into Railway once, for one command,
during the rehearsal (C4.3)**, as a variable on a one-off command in the demo
environment, never on the demo's web service. Then it is removed.

#### A4b. The demo's own bucket and service account — *before B3*

1. GCP `execs-now-hq` → Cloud Storage → create bucket
   **`execs-now-hq-demo-media`**, same region as the production one. The demo
   refuses to boot pointed at `execs-now-hq-media`.
2. IAM → Service accounts → create `demo-app`. Grant it **Storage Object Admin
   on `execs-now-hq-demo-media` only**. Nothing at project level, nothing on
   the production buckets.
3. Create a JSON key and paste its contents into the demo web's
   `GOOGLE_SA_APP_JSON`, then delete the downloaded file.

#### The Anthropic key — not a Railway variable

**Your list included the Anthropic key. It must not go into Railway.** Settings
refuse to start with `ANTHROPIC_API_KEY` set off localhost
(`config/settings.py`, assumption E1.6). That refusal is deliberate: in
production each tenant supplies its own key. **Your key is already in the
database**, encrypted in `tenant_secret`, and it moves with the restore. It
works on Railway because `FIELD_ENCRYPTION_KEY` moves too, and D-check 7 proves
it. If you would rather rotate it at the move, do that after cutover in the app's
Settings screen as the FF, not in Railway.

#### A4a. The backup service account — *before B4*

The laptop backup uses your own `gcloud` login. Railway has none, so it needs its
own identity (build plan Phase 7 §5):

1. GCP `execs-now-hq` → IAM → Service accounts → create `backup-writer`.
2. On bucket **`execs-now-hq-db-backups`** only: grant `Storage Object Admin`.
   It needs to delete too, because the script prunes after 30 days.
3. On bucket **`execs-now-hq-media`**: grant `Storage Object Viewer`. The
   backup copies media into the backup bucket.
4. Grant it nothing at project level.
5. Create a JSON key and paste its contents into `GOOGLE_SA_BACKUP_JSON` on the
   backup cron service. Then delete the downloaded file.

### A5. The freeze on the laptop — *at cutover, C6*

Per the standing rule, the worker runs only in your tab:

1. In your qcluster tab: stop it with **Ctrl-C** and wait for it to exit.
2. Tell me. I confirm no task is mid-flight (C6.2) before anything else happens.
3. Stop the laptop's Django dev server (and Vite) in their tabs.
4. **From here until I say the cutover is done, do not use the laptop app.** Any
   write made after the final dump is lost.

### A6. Gmail and Drive re-consent on the new host — *after cutover, C8*

OAuth grants are tied to the redirect URI. The restored tokens will refresh, but
the app will also be reconnected on the new origin, so every future consent goes
through `app.getexecutivesnow.com`:

1. Sign in at `https://app.getexecutivesnow.com` with Google.
2. **Settings → Email settings → Your Gmail connection.** Tick **Also collect
   replies** (`gmail.readonly`), then **Reconnect**. Confirm the send-as alias
   `info@getexecutivesnow.com` shows as verified, and that "Granted" lists
   "Read your mailbox (Tier 2)". *(Corrected 2026-09-30: this step said "as on
   the laptop", but no screen ever sent the reply-collection flag — the laptop
   connection never held `gmail.readonly` either. The tick and the Reconnect
   button were added on `dev` the same day.)*
3. **Meeting queue: check, do not press anything.** Reconnecting Gmail with
   Drive ticked in step 2 *is* the Drive reconnect; there is no separate
   button. Confirm both watched folders read back with their names and file
   counts ("Meet Recordings", and "Google Meet" at any depth with the Gemini
   pattern), and the never-read list (`AoA`, `Academy of America`, and the
   ignored meetings). **Do not press Disconnect on the folder card:** it
   switches the watch off. *(Corrected 2026-09-30: this step said "Reconnect
   Drive", no such button exists, and Disconnect was pressed at 03:08:59 UTC;
   the watch was switched back on with its cursor unchanged.)*
4. Send one test message to yourself from the app (D-check 5).
5. Tell me. qcluster on Railway does not start until this and D-checks 1–5 pass.

### A7. After cutover — *the following days*

1. **Your session-start routine changes.** `scripts/backup_db.sh` on the laptop
   backs up the laptop database, which is no longer production after cutover.
   The production backup is the Railway cron (B4). Its result is in the Railway
   logs and as a new object in `gs://execs-now-hq-db-backups/`. I will give you
   a one-line check for your morning routine at cutover.
2. **Do not start the laptop's qcluster against the old database.** It still
   holds working Gmail and Drive tokens. A laptop worker would poll your mailbox
   and Drive **alongside** Railway and could send digests twice. B7 moves the
   laptop to a separate, scrubbed dev database before the laptop worker runs again.
3. Keep the old laptop database untouched for **at least two weeks** (to
   2026-10-13 at the earliest if we cut over this week), then tell me to delete it.

---

## Part B — Claude Code's steps, in order

### B0. Branching — **[proven]** 2026-09-29

`dev` created from `main` at `8f8851d` and pushed to `origin/dev`. All work from
now on happens on `dev`. `main` moves only on "release".

### B1. Railway configuration for the production services — **[built, not run]** 2026-09-29

**Built on `dev` and tested locally. None of it has run on Railway,** and the
image has not been built: Docker is not installed on the laptop, so the first
build is Railway's.

| What | Where | Tested how |
|---|---|---|
| `gunicorn==26.2.0` | `requirements.txt` | Installed; `pip check` clean |
| One image for all three services: Node 24 builds the bundle; Python 3.12 slim; WeasyPrint's Pango/HarfBuzz; Arimo and Liberation fonts (what the laptop resolves the PDFs' Helvetica/Arial to); `pg_dump` 16 from PGDG; `collectstatic`; runs as a non-root user | `Dockerfile`, `.dockerignore` | **Not built** (no Docker here) |
| Per-service config | `railway/web.json`, `railway/qcluster.json`, `railway/backup.json`, `railway/README.md` | Key names follow Railway's documented schema; to be checked against the real screens at A1/B1 |
| Behind Railway's proxy: `SECURE_PROXY_SSL_HEADER` (off localhost only), `CSRF_TRUSTED_ORIGINS` (the public origin, plus any named), `/healthz` exempt from the HTTPS redirect | `config/settings.py` | Production settings booted in a subprocess with production variables (`tests/test_production_settings.py`) |
| **Refused off localhost:** the development `DJANGO_SECRET_KEY`, and `DJANGO_DEBUG=True` (joining the two refusals that already existed) | `config/settings.py` | Same tests: each makes boot fail with its message |
| The service-account key from `GOOGLE_SA_APP_JSON` (the key's contents) in preference to the file path, with no key file written to disk; a malformed value is named and never echoed | `apps/tenancy/google_credentials.py`, used by storage and Speech-to-Text | Unit tests with a generated key |
| The React app served by Django: Vite builds with base `/static/` (WhiteNoise serves it), and every path outside `api/ admin/ accounts/ auth/ static/ media/ healthz` returns `index.html`, so a deep link opens the app | `frontend/vite.config.ts`, `config/spa.py`, `config/urls.py` | `npm run build` checked (the index asks for `/static/assets/…`); route tests. **Not seen in a browser.** |
| `/healthz`: the process and the database, nothing else | `config/spa.py` | Test |
| `.env.example` current | `.env.example` | By hand |

**Postgres major version: create the Railway database at 16.** The laptop is on
16.15, and the image's `pg_dump` is 16 (`PG_MAJOR` in the Dockerfile). A newer
server would need both changed together, because a `pg_dump` older than its
server refuses to run.

**Migrations are never applied by a deploy.** `web` and `qcluster` start with
`migrate --check`, so a release that carries a migration **refuses to start**
until the migration is applied by hand in the service shell, after that day's
backup. CLAUDE.md's migration rule (SQL first, additive, green, backup today)
holds in production exactly as on the laptop. The old version keeps serving
until the new one passes its health check. See `railway/README.md`.

**Services in the `production` environment**, all built from `main`:

| Service | Config | Notes |
|---|---|---|
| `web` | `railway/web.json` | Custom domain `app.getexecutivesnow.com`. Health check `/healthz`. |
| `qcluster` | `railway/qcluster.json` | **No public domain.** `Q_CLUSTER_WORKERS=4`; `CONN_MAX_AGE` is already 0. **Starts with 0 replicas** and is scaled to 1 only at C9. |
| `backup` | `railway/backup.json` | Cron `0 8 * * *` (08:00 UTC, 02:00 Mountain). |
| `Postgres` | Railway plugin | **Version 16.** |

**Non-secret variables I set:** `DJANGO_DEBUG=False`,
`DJANGO_ALLOWED_HOSTS=app.getexecutivesnow.com,healthcheck.railway.app` (the
second is the Host header Railway's health check sends),
`PUBLIC_BASE_URL=https://app.getexecutivesnow.com`, `APP_ROOT_URL=/`,
`DATABASE_URL` (Railway reference to the plugin), `APP_MAIL_TRANSPORT=gmail`,
`DEFAULT_FROM_ADDRESS`, `GOOGLE_OAUTH_CLIENT_ID`, `GOOGLE_CLOUD_PROJECT`,
`GOOGLE_STT_LANGUAGE`, `STORAGE_BACKEND=gcs`, `GCS_BUCKET_MEDIA=execs-now-hq-media`,
`ANTHROPIC_MODEL`, `Q_CLUSTER_WORKERS=4`.

**Deliberately absent:** `DEV_REAL_SEND_ALLOWLIST` and `ANTHROPIC_API_KEY`
(settings refuse to boot with either off localhost), `GOOGLE_APPLICATION_CREDENTIALS`
(replaced by `GOOGLE_SA_APP_JSON`), `EMAIL_HOST`/`EMAIL_PORT` (Mailpit only),
`MEDIA_ROOT`.

**`PUBLIC_BASE_URL` is the most consequential variable in the move.** Off
localhost, outbound mail is real mail (FR-0.7). It is set on production from the
start, which is why the production database stays empty until C7 and qcluster
stays at 0 replicas until C9.

**Not built, on purpose:** `sentry-sdk`. Say if you want error reporting from
day one and I will add it; `SENTRY_DSN` then goes in A4.

### B2. The first deploys, both empty of real data — **[to run]**

1. For the first production deploy I ask you for a **"release"** of the B1
   code, with the suite green as always. The demo deploys from `dev` without
   one.
2. Each `web` refuses to start on its empty database (`migrate --check`). That
   is the point of the check. I apply the migrations in each service's shell;
   both databases are empty, so there is nothing to back up. Then each starts.
   The sign-in page at `https://app.getexecutivesnow.com` and at
   `https://demo.getexecutivesnow.com` proves the image, WeasyPrint's
   libraries, the proxy settings, TLS and DNS for both, with no data at stake.
3. Nobody signs in to production yet. There is no tenant in it until C7.

### B3. The demo — **[built, not run]** 2026-09-29 · safety design approved 2026-09-29

The `demo` environment: `web` only, from **`dev`**, its own Postgres at 16, at
`demo.getexecutivesnow.com`. What it does and does not do is set by one
variable, **`APP_ENVIRONMENT=demo`**, and enforced in code:

| Promise | Where it is kept | Tested |
|---|---|---|
| Sends only to its redirect (2026-10-08) | `outbox._deliver` replaces every recipient with `DEMO_MAIL_REDIRECT` before the message is built and adds the banner; `GmailTransport.send` refuses any other recipient or sender; with no redirect or no connection of its own it discards, as before | `tests/test_demo_mail_redirect.py` |
| Reads no Drive, no mailbox | `ingest.poll` and `inbound_poll.poll` refuse, so the timer, "Sync now" and "Collect replies" all stop there | same |
| Connects no Google account | the Gmail and Drive consent starts refuse (409) | same |
| Runs no worker | a system check makes `qcluster` refuse to start | same |
| Holds no real files | boot refused if `GCS_BUCKET_MEDIA` is the production bucket | same (a real boot) |
| Says so | a "Demo" banner for FF, CF and VA; clients never reach it | `DemoBanner.test.tsx` |

**Demo variables I set:** `APP_ENVIRONMENT=demo`,
`PUBLIC_BASE_URL=https://demo.getexecutivesnow.com`, `APP_ROOT_URL=/`,
`DJANGO_DEBUG=False`,
`DJANGO_ALLOWED_HOSTS=demo.getexecutivesnow.com,healthcheck.railway.app`,
`DATABASE_URL` (the demo Postgres), `STORAGE_BACKEND=gcs`,
`GCS_BUCKET_MEDIA=execs-now-hq-demo-media`, `GOOGLE_OAUTH_CLIENT_ID`,
`GOOGLE_CLOUD_PROJECT`, `ANTHROPIC_MODEL`. Secrets are yours (A4, A4b).

**The demo, reseeded and sending through its redirect (owner, 2026-10-08).**
This replaces the seed and the "sends no email" promise described just below,
which are kept as they were written.

*What the seed makes.* **Summit Operations Partners**, owner John Carter (the
`--ff-email` account, shown under that name because the demo has its own
database), two associates and two assistants; eleven client companies with
portal users, goals, readings, milestones, projects and tasks; thirty-one
prospects across every sales stage; thirty-eight referral partners; four
strategy sessions (draft with prep, in the call, complete with its PDF and
call notes, converted); eight sets of meeting notes in the queue and twelve
commitments; digests sent and waiting; a campaign sent and one drafted; and
invoices and books from January 2025 to the day it runs. Everyone in it is a
character from film or television, at a `.example` address
(`apps/tenancy/demo/cast.py`). The history is made by the app's own code with
its clock moved (`apps/tenancy/demo/clock.py`), so it takes a few minutes, and
nothing leaves while it runs.

    railway ssh --project <demo project id> --environment production \
        --service execs-now-hq -- python manage.py seed_demo \
        --database railway --ff-email bryan.baker@getexecutivesnow.com

**Every run empties the whole demo database first**, as before, with the same
three refusals. It then takes the old run's files out of the demo bucket, and
carries the demo's Gmail connection across so it does not have to be connected
again. It prints what it made, in counts.

*Email.* Set `DEMO_MAIL_REDIRECT` on the demo's web service to the one address
that should receive everything. From then on a message the demo sends goes to
that address only, with "Demo: originally addressed to <name> <address>" at
the top, from `DEMO_MAIL_FROM` (`demo@getexecutivesnow.com`). The Sending
queue and each contact's history still show who it was written for. Until
Gmail is connected on the demo, or with the variable unset, the demo sends
nothing.

*Connecting Gmail on the demo* (the practice owner, once):

1. In Gmail, signed in as the account that will send (the one that holds the
   `demo@` alias): Settings → Accounts → "Send mail as" must list
   `demo@getexecutivesnow.com`. An alias added in the Workspace admin console
   appears there by itself after a few minutes; if it does not, "Add another
   email address", untick nothing, and confirm.
2. Google Cloud console → the OAuth client the demo signs in with → Authorized
   redirect URIs → add `https://demo.getexecutivesnow.com/accounts/gmail/callback`.
   (A2 said not to add it. That was for the demo that sent nothing.)
3. The demo's web service needs `GOOGLE_OAUTH_CLIENT_SECRET` (it has it, for
   sign-in) and `FIELD_ENCRYPTION_KEY`: **its own, never production's**. The
   token is stored encrypted under it.
4. On the demo: Settings → Email → Connect Gmail, leaving "collect replies"
   unticked. The demo asks for sending only, keeps no grant that could read a
   mailbox or a Drive, and refuses any practice address but `demo@`.
5. Approve one touch in the Sending queue and look for it at the redirect
   address.

The demo's token is the demo's own: it is issued to the demo's callback and
stored in the demo's database. Production's is not read, copied or affected.
`--oauth-client external` seeds the practice on the External client instead,
for sign-in and Gmail both; that client then needs the demo's two callback
URIs and its id and secret on the demo.

**Seeding and resetting, as first built** (2026-09-29; superseded above):

    railway ssh --service web          # in the demo environment
    python manage.py seed_demo --database <the demo database's name> \
        --ff-email bryan.baker@getexecutivesnow.com --ff-name "Bryan Baker"

Every run **empties the whole demo database first, then seeds it**, so
re-running is the reset. It refuses unless `APP_ENVIRONMENT` is `demo`, refuses
`execsnowhq_dev` by name whatever else is true, and needs the database's name
typed. What it makes, all fictional and all at `.example` addresses: **Summit
Operations Partners**; three client companies (Northwind Facility Services,
Bluebird HVAC, Cedar Ridge Landscaping), each with a goal, projects and tasks
in every status, carrying client-facing updates; weekly digests waiting for
approval, generated by the real digest code; three prospects at pipeline
stages, a referral partner and a vendor; one strategy session with Brianna
Castillo, completed, with a map, both paths, pros and cons, next steps, and its
PDF stored; and two meeting proposals in the queue, one client and one
prospect, built by the same code a real parse uses. The FF is `--ff-email`, and
there is a fictional VA.

**The demo has no Anthropic key**, so Claude's buttons there say so rather than
drafting. If you want to show drafting live, enter a key on the demo's AI usage
screen. It spends on that key, and the daily cap there is $0 for unattended
work, which the demo has none of anyway.

**The rehearsal no longer goes near the demo's database** (B6).

### B4. The backup cron — **[built, not run]** 2026-09-29

`scripts/backup_db_railway.sh`, with `scripts/gcs_backup.py` for the storage
steps. The laptop's `scripts/backup_db.sh` is unchanged, so the script you run
every morning does not change under you. Same flow and safeguards, in the same
order: dump, refuse a dump under 1 KB, upload, media copy (never deletes,
recordings excluded), prune `*.sql.gz` older than 30 days. What differs:

- the database comes from `DATABASE_URL`;
- there is no `gcloud` in the image, so upload, copy and prune use the
  google-cloud-storage library the app already has, as `backup-writer` from
  `GOOGLE_SA_BACKUP_JSON` (A4a); the media copy is server-side, bucket to bucket;
- production dumps are named `execsnowhq_prod_<stamp>.sql.gz`.

**Tested:** what is copied, what is pruned, and the order of the steps
(`tests/test_backup_railway.py`). **Not run:** it needs Railway and the backup
service account, so its first real run is C10, and D-check 9 restores it.

### B5. The row-count comparison — **[proven on the laptop]** 2026-09-29

`scripts/compare_row_counts.sh SOURCE TARGET` (a database name or a `postgres://`
URL on either side) runs an **exact** `count(*)` for every table in `public`,
prints both sides, and **exits 1 on any mismatch or on a table present on one
side only**. `django_q_*` tables are listed but never fail it, since they are
emptied on purpose (C4.4, C7.3). Read-only.

**Run for real:** `execsnowhq_dev` against itself gave 94 tables matching,
6,766 rows, exit 0. Two throwaway databases with a count mismatch, a table on
one side only and a differing queue table reported both problems, ignored the
queue, and exited 1. The throwaway databases were then dropped.

### B6. The rehearsal restore — into a throwaway database — **[to run]**

This is C4 in the timeline below. It uses a **third, temporary Postgres** added
to the demo environment for the day and deleted when the rehearsal is signed
off. **No service ever points at it.** It is used only by one-off commands
(`pg_dump`/`psql`, the row-count comparison, and one decryption check), so the
approved safety rules hold without needing a staging app: no worker, no web,
no Gmail callback, and the production key present only for the length of one
command. I report the row-count output verbatim, and the rehearsal counts as
passed only when you have read it.

### B7. The laptop becomes development-only — **[run]** 2026-10-02

- **`manage.py scrub_dev_data` now exists**, built to the spec in
  `05_dev_environment.md` §8, with one addition the spec could not have
  foreseen. **Until cutover, `execsnowhq_dev` on this laptop *is* production**,
  and it passes both of the spec's localhost checks. So the command also
  refuses that database by name, whatever else is true, and requires the target
  database's name typed as `--database <name>`. It rewrites every contact
  address, user address (`--keep-staff` keeps the practice's own sign-ins),
  phone number, suppression address, message address and parsed participant
  email to `.invalid`; empties CSV import rows; deletes Gmail connections, **all**
  `tenant_secret` rows (the Anthropic key too: the laptop uses its env
  fallback), Google sign-in tokens, outbox messages, queued jobs, magic links
  and stakeholder tokens; clears pre-call tokens; and turns `hold_all_digests`
  back on. Tested: every refusal, and a scrub after which nothing can receive,
  send or sign in (`tests/test_scrub_dev_data.py`). **Never run on real data.**
- **`scripts/refresh_dev_from_prod.sh` fixed.** Its `DEV_DB` was
  `execsnowhq_dev`, so run today it would have **dropped the production
  database** (it would have failed first at the Railway dump, but only because
  Railway does not exist yet). It now restores into `execsnowhq_local`, refuses
  unless `.env` points there, stops on the first SQL error, and calls the scrub
  with the typed name.
- Still to do at C11: the laptop's `.env` moves to `execsnowhq_local`, and
  `05_dev_environment.md` gets the post-move daily workflow next to the pre-move one.
- **Run 2026-10-02.** `execsnowhq_local` was restored from
  `execsnowhq_prod_20261002_080213.sql.gz`, stopping on the first error. The dump
  is from **Postgres 18.6**, not the 16 that C1 planned; its one 17+ line
  (`SET transaction_timeout = 0`) is dropped before restoring into the laptop's
  16. Checked against the database itself, not the scrub's report: no
  `tenant_secret`, `gmail_connection`, `socialaccount_socialtoken`, magic-link
  or allow-list rows; no Google access/refresh token, `sk-ant-` key or private
  key anywhere in the data, decoded Django-Q task history included. **Two gaps
  found and fixed in the scrub:** `dev_send_allowlist_entry` carried a client's
  real address (a localhost build sends REAL mail to those rows), and
  `import_row.preview` still held every CSV address after `raw` was emptied.
  **Not scrubbed, by spec:** real addresses inside free text (email bodies and
  raw headers, meeting transcripts, proposal excerpts, audit payloads). No send
  path reads them.
- The laptop's `.env` is `STORAGE_BACKEND=local`: with `gcs`, deleting a
  recording locally would have deleted production's object.
- All four services started against it, and the worker ran every schedule
  once with no failure. `refresh_dev_from_prod.sh` now restores from the
  newest nightly GCS dump (the live `railway run pg_dump` could not work: laptop
  `pg_dump` 16 cannot dump an 18 server). Run end to end, 5 s.

---

## Part C — the timeline

| # | Who | Step | Gate to continue |
|---|---|---|---|
| C0 | Owner | **A0**: the ruleset on `main` | Tell me |
| C1 | Owner | **A1**: Railway account, project, repo connected; **Postgres created at version 16** in both environments | Tell me |
| C2 | Claude | **B1** code on `dev`, suite green, pushed | Suite green, reported |
| C2a | Owner | **"release"** of B1 → `main` → **B2** first empty deploy | `web` boots |
| C3 | Owner | In one pass: **A2** both CNAMEs, **A3** OAuth URIs for both hosts, **A4** production and demo secrets, **A4a** backup SA, **A4b** demo bucket and SA | Both custom domains verified; the sign-in page loads on both |
| C3d | Claude | **B3**: seed the demo; you sign in to `demo.getexecutivesnow.com` and look around | The Demo banner shows; nothing sent (Outbox rows carry no delivery) |
| C4 | Claude | **The rehearsal**, into a throwaway Postgres (B6): | |
| | | C4.1 fresh laptop dump (`pg_dump --no-owner --no-privileges`), the same form as the final dump | Dump over the size floor |
| | | C4.2 restore into the throwaway database | `psql` exits 0, no errors in the log |
| | | C4.3 **one command with the production key in its environment**: decrypt every `tenant_secret` row, reporting *count decrypted / count total*, never the values | **All** decrypt |
| | | C4.4 **B5** row-count comparison, laptop vs throwaway | **Zero mismatches** |
| | | C4.5 time the whole run, then delete the throwaway database | Gives the length of the real freeze; the database is gone |
| C4r | Owner | Read the C4 report and confirm | Your yes |
| C5 | Both | **Part E** deletions, after your confirmation, then a fresh laptop backup | Deletions reported, backup ran |
| C6 | Owner + Claude | **The freeze.** A5: you stop qcluster and the dev server. I confirm no task is mid-flight: `django_q_ormq` empty of leased rows, and no `MeetingSourceFile` left in `parsing` (one was in `parsing` at 13:03 UTC today, so this check is not academic). | Nothing in flight |
| C7 | Claude | **The cutover**: | |
| | | C7.1 final `pg_dump` of the laptop database | Size floor |
| | | C7.2 restore into production Postgres. `web` was already migrated on the empty DB, so the restore goes into a **dropped and recreated** database, and then `migrate` confirms nothing is outstanding | `psql` exit 0; `showmigrations` shows nothing unapplied |
| | | C7.3 empty the Django-Q **queue** tables (build plan: stale jobs would replay). Keep `django_q_schedule` and run `ensure_schedules`, which realigns `next_run` so nothing fires as "missed" | Done |
| | | C7.4 **B5** row-count comparison, laptop vs production | **Zero mismatches.** Any mismatch stops the cutover and the laptop resumes as production. |
| | | C7.5 confirm **`hold_all_digests` is ON** in the production database | ON |
| | | C7.6 `web` restarted onto the restored database | Sign-in page |
| C8 | Owner | **A6** re-consent, then D-checks 1–5 | All pass |
| C9 | Claude | Only now: **`qcluster` scaled to 1** on Railway. Watch the first ticks, one Drive poll and one inbound poll. | D-checks 6–8 |
| C10 | Claude | **B4** backup cron enabled; first run triggered by hand | D-check 9 |
| C11 | Claude | **B7** laptop to development-only (done 2026-10-02) | Reported |
| C12 | Owner | Two weeks later: say so, and the old laptop database is deleted (dry-run first, per CLAUDE.md) | Your yes |

**Rollback, up to C9:** if any gate from C7 to C8 fails, production is not in
use yet. You restart qcluster and the dev server on the laptop, and the laptop is
production again. Nothing was written to it during the freeze, so nothing is lost.
**After C9** the two sides diverge. Rolling back then means a fresh dump from
Railway to the laptop, and that decision is yours.

---

## Part D — post-cutover verification

In this order. **Check 1 and check 6 have fixed positions and must not move.**

1. **`hold_all_digests` is ON before qcluster starts on Railway** (C7.5, before C9).
2. Google sign-in works on `https://app.getexecutivesnow.com`.
3. A magic link sent to yourself carries `https://app.getexecutivesnow.com/…`,
   not localhost, and signs you in.
4. Gmail reconnected (A6), with the send-as alias verified.
5. One test message from the app to yourself: delivered, shown in the Outbox as
   `sent`, `From` = `info@getexecutivesnow.com`.
6. **qcluster started (C9) only after 1–5.** The first `work.tick` runs and
   generates nothing, because digests are held.
7. **Decryption on production**: the Anthropic key works. Summarize one note, or
   run the smallest Claude call available, and see an `ai_call` row with
   `succeeded=true`.
8. **One Drive poll** completes. The folder health screen shows a fresh
   "last polled", and no file already recorded is read a second time (the
   restored cursor holds). **One inbound poll** completes without error.
9. **The backup cron ran**, its object is in `gs://execs-now-hq-db-backups/`,
   **and it has been restored into a throwaway database** and row-count-compared (build plan
   §5: a backup never restored is a hypothesis).
10. Strategy PDF renders on Railway (WeasyPrint's system libraries present).
11. A stored file (flyer or Outbox attachment) downloads with its real size.
    0 bytes would be the old media failure.
12. One real digest, approved by you, delivered to a real stakeholder. **This is
    your choice of when**, and it means turning `hold_all_digests` off for the
    tenant as a deliberate, logged action (PRD exit criterion 4).

Each check will be reported as passed-and-seen, failed, or not yet run.

---

## Part E — test data to delete before the move

**Applied 2026-09-29 18:08 MDT: 67 rows** (see "State at 2026-09-29, evening").

**The owner's decisions, 2026-09-29.** All deletions are **hard deletes**, run
**after 3 PM Mountain on 2026-09-29** (not before: a live session at 1 PM), as
fresh backup → dry run listing every row → the owner's yes.

| | Decision |
|---|---|
| E1 Test Testing | **Delete** (with its portal login) |
| E2 Testing again testing | **Delete** (with its portal login) |
| E3 Hj hj | **Keep** (owner, 2026-09-29, later): a webinar sign-up with a real address. Its portal login and task stay. |
| E4 Unknown 2 Unknown 2 | **Delete** |
| E5 Steven Paul | **Delete**, with his strategy session (by then in-call with 13 answers; confirmed as a mistaken entry, 18:08) |
| E6 Mike Eller | **Delete the 2026-09-28 contact, meeting and 8 tasks; keep the 2026-09-22 set; add the owner as attended-by on the kept meeting** |
| E7 Acme Facilities, Noble Baker | **Keep**, as the demo company and demo client |

**Do not merge the Mike Eller group** on the new Merge duplicates screen before
this runs. Merging would move the duplicate's 8 tasks onto the kept record;
E6 deletes them instead.

The findings under each row are unchanged below.

All rows belong to tenant Executives Now. The IDs are the first 8 characters of
the UUID. The full IDs are pulled fresh when I run the deletion.

### E1. Test Testing — contact `9d6b03a0`
- Email `test@testemail.com`, company **Acme Facilities**, created 2026-09-12.
- **Has a client-portal login**: membership `8f2b2d51`, role **ECC**, user
  `test@testemail.com`. Deleting the contact alone would **leave the login
  working** (the membership's contact link is `SET NULL`). The delete covers the
  membership and the user.
- Also: 1 stakeholder row and 1 digest row (both cascade with the contact).

### E2. Testing again testing — contact `98279b5f`
- Email `testing.again@testemail.com`, Acme Facilities, 2026-09-12.
- **Portal login**: membership `d2653bf3`, ECC, user
  `testing.again@testemail.com`. Handled as in E1.
- 1 stakeholder row, 1 digest row.

### E3. Hj hj — contact `aee46bf2`
- Email **`hjohn90975@aol.com`**, source "Webinar", Acme Facilities, 2026-09-11.
  **That address looks like a real mailbox, not a test domain.** Please confirm
  it is yours, or a test you made, before it goes.
- **Portal login**: membership `e803f394`, ECC, user `hjohn90975@aol.com`.
- A phone number, a pipeline position, 3 stage-change rows.
- **A task, "Follow up"** (`cd949a4e`, not started), with **2 notes linked to
  it**. The task's contact link is `SET NULL`, so the task would survive as an
  orphan. I propose deleting the task and its 2 notes as well.

### E4. Unknown 2 Unknown 2 — contact `7f5b82ed`
- No email, no company, source "Webinar", 2026-09-11. A phone number, a
  pipeline position, 1 stage change. Nothing else.

### E5. Steven Paul — contact `e45884fd`
- Email `stevenpaul03003667264@gmail.com`, 2026-09-28.
- **A draft strategy session**, `c8a6b39f`, created 2026-09-28. The session
  **blocks** the contact's deletion (`PROTECT`), so it is deleted first.
- A phone number, 1 contact-type link.

### E6. The duplicate Mike Eller, and its meeting

Why the duplicate exists. The same Drive file was read twice: version 12 on
2026-09-22, then version 13 on 2026-09-28, with identical text (104,232
characters). The second read became a **second proposal** instead of being
skipped as unchanged. On that second proposal the matcher **did** offer the
existing Mike Eller (match by email, 0.98), and a new contact was created anyway.
Both are findings about Phase 5, reported with the metric below, and **neither
has been changed today**.

| | Keep (original, 2026-09-22) | Delete (duplicate, 2026-09-28) |
|---|---|---|
| Contact | `047876e1` | `16c9f352` |
| Meeting | `0e5e6562`, participants: Mike only | `686f3ff7`, participants: Bryan + Mike |
| Proposal | `fdd8c1b0` | `06d16d47` |
| Tasks from it | 9 | **8, duplicates of the 9** (all `not_started`, one creation entry each, no work on them) |

**Proposal:** delete the 2026-09-28 contact, its meeting and **its 8 duplicate
tasks**. Your list named the contact and the meeting but not the tasks. Keep the
2026-09-22 set. Then add you as *attended-by* on the kept meeting with the
existing `recognise_practice_participants` command (dry-run shown first), which
restores the one thing the duplicate had that the original lacks. The two
proposals and source files stay as history. The v13 file stays recorded, so it
will not be read a third time.

The 8 tasks to delete: `dd366d86`, `5c01893d`, `f33f6736`, `da1e49e0`,
`ed49493a`, `303e8887`, `6d356f24`, `69d9ed54`.

### E7. For you to decide — not on your list

- **Acme Facilities** (company `0bddb077`, created 2026-09-09). Three of its
  four contacts are E1–E3. The fourth is **Noble Baker** (2026-09-12). It has 4
  portal memberships and 6 tasks against it. If Acme is a test company, it and
  Noble Baker probably go too. If it is real, only E1–E3 leave it. **I have not
  assumed either.**

### How the deletion will run, once you confirm

1. A fresh backup first (CLAUDE.md: significant data is about to change).
2. A **dry run** printing every row to be deleted, grouped as above, with
   counts. **Nothing is written.** You read it.
3. On your yes: one transaction per group (E1…E6), each audited, and a
   row-count before/after per affected table.
4. Everything uses the app's own delete paths where they exist (contacts are
   soft-deleted through the same path as the contact screen's Delete, which
   writes `contact.deleted`), and a hard delete only where you ask for one. **For
   the move, soft-deleted rows travel with the restore.** If you want them gone
   from production entirely, say "hard delete" and the dry run will show that
   instead.

---

## What this runbook assumes and has not checked

- Railway's current UI names (Custom domain, Variables, cron schedule,
  replicas). They are written from how Railway is normally laid out, and I will
  correct them against the real screens at A1/B1.
- The laptop's Postgres major version against Railway's. I check both before C4.
- The freeze length. C4.7 measures it. Until then it is unknown.
- That the restored Gmail and Drive refresh tokens keep working from a new
  origin. They should, because a refresh does not use the redirect URI, but A6
  reconnects them anyway so we do not depend on it.

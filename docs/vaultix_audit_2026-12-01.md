# Vaultix audit of the payment flow, 2026-12-01

Vaultix, our processor (NMI's gateway under its own host,
`secure.vaultixpay.com`), asked for an audit of the payment flow before the
December 15 recurring run. **Part A** is our internal record. **Part B** is
written to paste into an email to the rep; keys, tokens, vault ids, card data
and client names are redacted there.

**How this was put together, 2026-12-01.** Nothing in the code, the database or
Railway was changed, and no call was made to the production gateway.
- **The code and tests** on `dev` at `db85f92`. Also the sandbox findings
  already recorded in `docs/p4_billing.md` (§0 from 2026-10-21, §1.4–1.5,
  §11–12) and in `apps/billing/gateway/nmi.py`.
- **One Customer Vault add on NMI's sandbox**, which Bryan allowed, to capture
  its whole answer (14:17 UTC):
  - NMI's Visa test card was typed into Collect.js's own frames in headless
    Chrome.
  - One `POST /api/v5/customers` was then sent through the app's own client.
  - Nothing else was called: no sale and no delete. The test record is still in
    the sandbox vault.
  - The script and the redacted answer are in `~/enhq-walks/audit/`.
- **Three scratch tests** of a scheduled charge when the app dies or the answer
  is lost (§A3.4). They sit outside the repo, in
  `~/enhq-walks/audit/once_tests/`, and use the repo's fixtures and its
  stand-in gateway. All three pass.
- **Read-only scans for card numbers** (§A2.4): the laptop's copy of
  production, then production itself (run by Bryan after the 9:00 charge),
  then a closer scan of synced email. No real card number was found; the only
  Luhn-valid card-shaped number is the public Visa test card in the rep's
  setup email.

---

## Part A: internal findings

### A0. Against the vendor's checklist

| # | Item | Where we stand |
|---|---|---|
| 1 | Invoices: amount and currency from the record, linked ids, no second payment, no gateway invoices | Met (§A1) |
| 2 | One-time card payments | Met for the payment flow (§A2). Collect.js from Vaultix's host in production; one `sale` per attempt; no authorize and capture. **Gap:** synced email is stored as written, so a card number someone emails us would be kept. Production's scans found no real one, only the public Visa test card in the rep's setup email (§A2.4) |
| 3 | Customer Vault and recurring | **Gap:** a scheduled sale sends no stored-credential fields, and no first transaction id exists for any card. Charging each installment once is met, with one residual risk found here (§A3) |
| 4 | ACH | None in the app (§A4) |
| 5 | Webhooks | None. A Query API read-back instead: it reconciles everything the app sends, but daily, not in real time (§A5) |

### A1. Invoices

**The amount and the currency come from the invoice, never the browser.**
- **What the browser sends.** Only Collect.js's one-time `payment_token`:
  - `apps/billing/views.py:863`: the portal's Pay;
  - `apps/billing/views_pay.py:76`: the pay link.
- **The amount.** `card_payments.start` (`apps/billing/card_payments.py:110`):
  - locks the invoice row;
  - checks that it can be paid;
  - writes the attempt with `amount_cents` equal to the invoice's
    `balance_cents`, read under that lock.

  The sale sends that attempt's amount. The balance the pay form shows comes
  from the server and is display only.
- **The currency.** "USD", fixed in the gateway client
  (`apps/billing/gateway/nmi.py:84`). Every invoice's `currency` is the field's
  default, "usd" (`apps/billing/models.py:191`), and nothing sets another.

**How the ids stay linked.**
- **Invoice to attempt:** `PaymentAttempt.invoice`, written before the gateway
  is asked.
- **Attempt to the gateway:** the attempt's id (a UUID) travels on the sale
  twice, as follows (`docs/p4_billing.md` A9, A13).
  - As `order_details.id`: this is what the Query API searches.
  - As `merchant_defined_fields.field_1`: it comes back on the transaction and
    is carried onto its refunds.
- **The gateway to us:** the answer's transaction id is kept in two places,
  linked one to one by `PaymentAttempt.payment`.
  - On the attempt (`nmi_transaction_id`).
  - On the recorded payment (`ClientPayment.nmi_transaction_id`), unique per
    practice (`apps/billing/models.py:333`).
- **Refunds and voids:**
  - Our refund row keeps the sale's transaction id (`against_transaction_id`)
    and its order id (`sale_reference`).
  - The gateway's refund is a transaction of its own, whose
    `original_transaction_id` is the sale's.
- **Read-back events** (`NmiEvent`) keep the transaction id, the original
  transaction id and the reference, linked to the payment and the invoice.

**What stops a second payment on the same balance.**
- **One payment in flight per invoice, held by the database.** A partial unique
  index allows one pending-or-unknown attempt per invoice
  (`payment_attempt_one_in_flight`, `apps/billing/models.py:471`). `start` also
  checks it under the invoice lock.
  - A double click or a second tab gets "A payment on this invoice is already
    under way."
  - Tests: `test_the_database_holds_one_in_flight_per_invoice`
    (`tests/test_card_payments.py:272`) and
    `test_a_lost_answer_is_unknown_blocks_paying_again_and_is_settled_once`
    (`:192`).
- **Paid leaves nothing to pay.** Once approved, the balance is 0, Pay isn't
  offered, and `start` refuses.
- **Settling twice is harmless.** `settle` locks the attempt and stops if it is
  already paid. A second payment row for the same transaction id can't exist
  (the unique constraint above).
- **The gateway's duplicate check** is the last net. The same card for the same
  amount within minutes gets a 400 `E_DUPLICATE` and nothing is charged
  (`docs/p4_billing.md` A12). The payer sees a plain message, and no second
  attempt starts (`tests/test_card_payments.py:178`).
- **No notifications to repeat.** No webhooks are used. The read-back records
  each gateway action once (unique by transaction, action and time), so reading
  it again changes nothing (`tests/test_nmi_read_back.py:72`).

**Gateway invoices: not used.** The app makes its own invoices, PDFs and pay
page. Nothing calls `/api/v5/invoices`; §A2.1 lists every call the app makes.
NMI's hosted invoice was decided against on 2026-10-21 (`docs/p4_billing.md`
A4).

### A2. One-time card payments

**A2.1 Every call the app makes.** `apps/billing/gateway/nmi.py` is the only
code that talks to the gateway.
- **v5:**
  - `POST /payments/sale`;
  - `POST /payments/{id}/refund`;
  - `POST /payments/{id}/void`;
  - `GET /payments/{id}`, which reads one transaction and is also the
    connection test;
  - `POST /customers`;
  - `DELETE /customers/{id}`.
- **The classic Query API** (`query.php`, read-only):
  - a sale by `order_id`;
  - every action between two times (the read-back);
  - the account's Test Mode.

No authorize, capture, validate, invoices or webhooks.

**A2.2 The card form.** In production every card form is **Collect.js loaded
from `https://secure.vaultixpay.com/token/Collect.js`**. The account is live with
`NMI_API_HOST=secure.vaultixpay.com`.
- **Which forms:** the pay link's page, the portal's Pay, saving a card for
  auto-pay or automatic billing, and a practice's subscription card.
- **How it loads:** inline fields in frames from that host, with the account's
  public tokenization key on the script tag (`gateway.card_form`,
  `apps/billing/gateway/__init__.py:58`;
  `frontend/src/components/NmiCardForm.tsx`).
- **The Payment Component** (`@nmipayments/nmi-pay` 1.1.1, bundled at build
  with its published hash checked) serves only sandbox accounts and NMI's own
  host, since it can't be pointed elsewhere.
- **Script controls:** the pages' Content Security Policy allows scripts only
  from our own address and the gateway's exact Collect.js address
  (`docs/pci_card_page_scripts.md`).

**A2.3 The sale.** The request is `POST
https://secure.vaultixpay.com/api/v5/payments/sale`, with the private key as the
whole `Authorization` header:

```json
{"amount": "<balance, in dollars>", "currency": "USD",
 "order_details": {"id": "<attempt id>"},
 "merchant_defined_fields": {"field_1": "<attempt id>"},
 "payment_details": {"payment_token": "<one-time token>"}}
```

Nothing else is sent, because v5 refuses a field it doesn't know with a 422
(`docs/p4_billing.md` A10).

**A2.4 Keys and card data.**
- **Private keys never leave the server.**
  - Where they live: a practice's keys are encrypted in `tenant_secret` and are
    write-only on screen. The platform's keys are environment variables.
  - What the browser gets: only the public tokenization key
    (`card_payments.pay_config`).
  - Where the private key goes: only the `Authorization` header. An account
    object doesn't print it, and any gateway error text is scrubbed of it
    (`account.scrub`) before anyone sees it.
- **The payment flow puts no card number or security code on our server, in
  our logs or in our database.** Synced email is another way in: it is stored
  as written (point 3). The payment flow was checked four ways:
  1. **By design.** The card is typed into the gateway's own frames, and our
     server receives only the one-time token.
     - No gateway method takes a card parameter. Any body sent to the gateway is
       refused if a key at any depth names card or bank data
       (`refuse_card_fields`, `apps/billing/gateway/__init__.py:217`). This
       holds in both the real client and the stand-in.
     - From an answer the app keeps only the brand, the last four and, for a
       saved card, the expiry month and year. The masked number itself isn't
       stored.
  2. **Logs.** A gateway log line holds the method, the route's shape, the
     account's label, the status and NMI's `ref_id`, never a body
     (`nmi.py`, `_send`).
     - A server error logs its traceback only: no local variables, and no
       request body, headers, cookies or query string (`config/error_log.py`).
     - No third-party error reporter is installed: `SENTRY_DSN` is a setting
       with no client behind it.
  3. **The database, scanned read-only** with `~/enhq-walks/audit/pan_scan.py`.
     It has the network blocked and prints only where a hit is and its shape.
     It searches every text and JSON column for a 13–19 digit run that passes
     the Luhn check, with a space or dash allowed between digits, and for JSON
     keys named like card or bank fields.
     - **The laptop's copy** (`execsnowhq_local`, newest row 2026-10-29): ten
       runs, all explained. 8 are digits inside random hex ids (task ids and
       import links), and 2 are 14-digit timestamps inside read-back event ids.
     - **Production, 2026-12-01 at 16:22 UTC**, run by Bryan after the 9:00
       charge (§A3.5). Outside synced email every run is explained: digits
       inside hex ids (token and AI-call hashes, 3 audit-event ids, a job id,
       an import link, a file key) or timestamps (4 bank-feed descriptions).
       None is in an invoice, payment, payment-attempt, saved-card or agreement
       row, and no JSON key is named like a card or bank field.
     - **Synced email (`email_message`) holds 2,277 runs the scan can't
       explain.** By column: HTML bodies 1,709 (1,527 of them 19 digits), the
       raw Gmail message 428, text bodies 64, stripped bodies 62, Message-ID 5,
       References 9. Card-length ones are few: at 16 digits, 6 in text bodies,
       6 in stripped bodies, 21 in HTML and 2 in raw; at 15, 6 in HTML and 2 in
       raw. The scan recognizes only hex ids and YYYYMMDDhhmmss timestamps,
       while mail carries other long numbers (millisecond times in headers,
       long ids in links, numbers joined across a space or dash). So these are
       unexplained, not cards found.
     - **Synced email is stored as written:** the text and HTML bodies and the
       raw Gmail message. A card number in an email we sync is kept, and
       nothing masks it. Attachments are stored as files, which neither scan
       reads. The laptop's copy has only 63 messages, the newest from
       2026-10-21, so its scan couldn't show any of this.
     - **A second read-only scan of synced email**,
       `~/enhq-walks/audit/email_scan.py`, sorts those runs by where they sit
       and what they are. It lists each card-shaped number (Amex 34/37 at 15
       digits; Visa 4, Mastercard 51–55 or 2221–2720, Discover 6011/65 at 16)
       by message only, Luhn-valid ones apart, and prints no digits. Its
       self-test passes on made-up text.
     - **Its production run, 2026-12-01 at 16:54 UTC**, by Bryan, over 1,236
       messages:
       - None of the runs the first scan couldn't explain is card-shaped. Of
         2,278 (one more than at 16:22, from mail stored since), 1,756 sit
         inside links or HTML markup, 416 are machine-written headers and ids,
         104 are standalone numbers of 13, 14 or 17–19 digits, and 2 are
         numbers joined across a space or dash. Read field by field, the raw
         message gave the first scan's count exactly (477).
       - Its wider search found two card-shaped numbers, both in the same four
         messages of one 2026-11-16 thread with the rep (yappay.app): the
         rep's setup email and the replies quoting it. Bryan read them. The
         Luhn-valid one is the public Visa test card from that setup email,
         and the other is not a card.
       - **So synced email holds no real card number today.** Nothing stops
         one arriving tomorrow, so it stays a gap (§A6, gap 5).
  4. **Tests:** the guard's tests in `tests/test_nmi_gateway.py`, and the
     frontend tests' stand-in Collect.js, which refuses what the real one
     refuses.

**A2.5 Each outcome.**

| What happens | What the app does |
|---|---|
| Approved: HTTP 200, `response` "1" | The attempt is "Paid". The payment is recorded on the invoice with its transaction id. A receipt goes to the payer and a notice to the practice |
| Declined: HTTP 200, `response` "2" | "Declined", with the processor's text shown; nothing recorded. The payer may try again, which is a new attempt |
| Refused: a 422 field error, or a 400 such as `E_DUPLICATE` | "Declined", with the code kept. A duplicate gets its own plain message |
| Timeout (30 s), no connection, a 5xx, or an answer with no transaction in it | "Checking with NMI" (unknown). Nothing recorded, and no new payment can start on that invoice |
| The gateway never asked, e.g. the practice's account isn't usable | "Not charged" |

**A2.6 An unknown result is settled before anything new.**
- **The lookup.** Every ten minutes `billing.resolve_card_payments` runs
  `card_payments.resolve_unknown` (`apps/billing/card_payments.py:357`). It
  looks each attempt up in the Query API by its order id: each unknown attempt,
  and each pending one older than five minutes, which means the process died
  mid-sale.
- **What it settles.**
  - Found: the attempt is finished from the gateway's own record, paid or
    declined, exactly as if the answer had arrived.
  - Not found after an hour: "Not charged".
  - The gateway not answering: the attempt is left for the next run.
- **Until then:** the invoice can't be paid again, and no scheduled try is made.
  The one-in-flight index and the try rule (§A3.4) both hold it.
- Tests: `tests/test_card_payments.py:192` and `:215`.

**A2.7 Void and refund against the original.** The practice owner presses
"Refund or cancel this payment".
- **First**, the app asks the gateway for the sale's state
  (`GET /payments/{id}`).
- **A void:** a sale still pending settlement, given back in full and never
  refunded, gets `POST /payments/{sale id}/void` with an empty body.
- **A refund:** anything else gets `POST /payments/{sale id}/refund` with the
  amount, whole or part, and never more than was paid
  (`apps/billing/refunds.py`).
- **The safeguards:** the refund row is written first, with the payment locked
  (one in flight per payment). The call is made once, and a lost answer is
  looked up by the sale's order id.
- Proved on the sandbox on 2026-11-16 (`docs/p4_billing.md` §11).

**A2.8 Authorize and capture: not used.** Every charge is one `sale`.

### A3. Customer Vault and recurring

**A3.1 Enrollment.** A client saves a card for auto-pay, or with an
automatic-billing agreement.
- **The request.** `autopay.save_card` (`apps/billing/autopay.py:183`) sends one
  `POST /api/v5/customers`:

  ```json
  {"billing": {"first_name": "<signed-in user's first name>",
               "last_name": "<signed-in user's last name>",
               "payment_details": {"payment_token": "<one-time token>"}}}
  ```

  No sale, validate or authorization runs.
- **The whole answer, captured today on the sandbox**, has:
  - `object` "customer", `id` (the vault id) and `created`;
  - a `billing` array. Each record has its own `id`, the names, empty address,
    phone and email fields, `priority`, and `payment_details` with the masked
    `card_number` and `card_exp`;
  - a `shipping` array and `merchant_defined_fields`.

  **There is no transaction id in it**, so the app discards none.
- **What the app keeps:** the vault id, brand, last four and expiry. It drops
  `created` and the billing record's own `id`, which NMI's validate example
  passes as `customer_vault.billing_id`.

**A3.2 The scheduled sale: today's request and the vendor's format.**

Today. `card_payments.charge_on_file` calls `nmi.sale`, the same for auto-pay
and for automatic billing:

```json
{"amount": "<balance>", "currency": "USD",
 "order_details": {"id": "<attempt id>"},
 "merchant_defined_fields": {"field_1": "<attempt id>"},
 "customer_vault": {"id": "<vault id>"}}
```

The vendor's documented format (NMI's "Credential on File" page):

```json
{"amount": "<balance>", "currency": "USD",
 "payment_details": {"customer_vault_id": "<vault id>"},
 "customer_vault": {"billing_method": "recurring"},
 "cit_mit": {"initiated_by": "merchant", "stored_credential_indicator": "used",
             "initial_transaction_id": "<the first transaction's id>"}}
```

What would change:
1. **Add `cit_mit`**, with `initiated_by` "merchant", `stored_credential_indicator`
   "used" and `initial_transaction_id`.
2. **Add `customer_vault.billing_method` "recurring"** for automatic billing.
   Auto-pay on ordinary invoices, whose amounts vary, takes whatever the vendor
   says.
3. **Where the vault id goes.** The vendor's page has
   `payment_details.customer_vault_id`. **Our sandbox refused exactly that on
   2026-10-21** (a 422) and accepted a top-level `customer_vault.id`, which
   every vault sale so far has used (`nmi.py` docstring; `docs/p4_billing.md`
   A2). It must be proved again, with `cit_mit`, before anything changes.
4. **Keep a first transaction id for each card.** That is a new column on
   `ClientPaymentMethod`, so a migration.
   - Enrollment runs no transaction today. It would become a
     customer-initiated one: a $0 validate if the vendor allows it, or a sale
     with `customer_vault.add_customer`, `stored_credential_indicator` "stored"
     and `initiated_by` "customer".
   - We keep that transaction's id.
5. **The card already on file.** SkyRun Park City's card was saved on
   2026-11-17 by a vault add with no transaction, so it has no first
   transaction id. The vendor decides what it gets:
   - the id of the customer-initiated sale the client made in the portal that
     evening (INV-0007), if it was the same card, which hasn't been read yet;
   - a new customer-initiated validate;
   - or none.
6. **Only scheduled charges change.** Sales on a one-time token (the portal's
   Pay and the pay link) stay as they are.
7. **Not asked, but related:** the vault holds only the cardholder's name. The
   card form collects no street or ZIP (handoff follow-up 5).

**A3.3 Where the client's written authorization is tied to the schedule.**
- **`BillingAgreement`** (`apps/billing/models.py:546`) holds:
  - the recurring invoice (`schedule`) and the company;
  - who agreed and when;
  - **the exact words they were shown**, and their version;
  - their IP address and browser;
  - the card on file at that moment;
  - the notice, end and stop dates.

  Only one can be in force per recurring invoice
  (`billing_agreement_one_in_force`).
- **Agreeing.** `recurring.agree` (`apps/billing/recurring.py:254`) accepts only
  when the version and a key computed from the words match what the client was
  shown, so changed terms must be read again
  (`tests/test_automatic_billing.py:257`). A saved card is required first.
- **Charging.**
  - Every invoice the schedule makes carries its `billing_agreement`
    (`apps/billing/models.py:216`).
  - The 9:00 job charges only invoices that carry one, on or after their
    billing date. It skips any whose agreement was stopped or has ended, records
    why, and tells the practice (`recurring.charge_due`,
    `apps/billing/recurring.py:728`).
- **The invoice email** gives the amount, the card's last four and the date it
  will be charged.

**A3.4 Each installment is charged at most once.**

The guards:
1. **An installment is one invoice.** The schedule makes one invoice per
   billing date, and a voided one counts as made
   (`tests/test_automatic_billing.py:287`).
2. **The attempt is committed before the request is sent**, and the database
   holds one in flight per invoice (§A1).
3. **The try rule** (`_another_try_due`, `apps/billing/autopay.py:510`):
   - no try while one is in flight, and none after one went through;
   - never two on one day, and never a third;
   - a second try only after a decline or a "Not charged".
4. **A charged invoice has no balance**, and the job skips it.
5. **The gateway's duplicate check** catches the same card and amount within
   minutes.

The proof:
- **Existing tests.**
  - Charged on its date, and **"never twice"** the same day
    (`tests/test_automatic_billing.py:302`).
  - After a decline: **not twice in a day, one retry, never a third** (`:345`).
  - Auto-pay's job run twice charges once (`tests/test_autopay.py:241`).
- **Today's scratch tests**, using the 9:00 job's own code with the stand-in
  gateway:
  - **The app dies after the sale went out.** The attempt is left pending and
    the sale is approved at the gateway.
    - The job, run twice more that day, sends nothing.
    - The lookup waits out its five minutes, finds the sale by its order id and
      records it once, and the invoice is paid.
    - The next two days send nothing. **One sale.**
  - **The app dies before the sale went out.** Nothing new is sent that day.
    - An hour on, the attempt is "Not charged", with no second try that day.
    - The one retry runs the next day, and nothing after. **One sale.**
  - **The answer is lost on the way back.** The attempt is "Checking with NMI".
    - There is no retry the same day or the next while it stays unknown.
    - The lookup records it. **One sale, one payment.**

**A residual risk, found in this audit.**
- **How it happens.** Suppose the lookup answers for a whole hour but doesn't
  find a sale that did go through. The attempt is marked "Not charged", and the
  next day's retry carries a new order id, which the duplicate check (minutes)
  can't see. The client would be charged twice.
- **The read-back wouldn't flag it.** It treats any sale whose order id is one
  of our attempts as ours, whatever that attempt's state (`readback._ours`,
  `apps/billing/readback.py:65`).
- **How likely.** Unlikely: the Query API shows a sale as soon as it is made.
- **How to close it.** It is cheap to close in three steps:
  - before a retry, look the earlier attempt up once more;
  - have the read-back flag a sale whose attempt isn't "Paid";
  - add the died-mid-sale tests to the repo.

**A3.5 The first scheduled charge, December 1.** The 9:00 AM MT run charged
SkyRun Park City's December 1 installment on its card on file:
- INV-0008, $6,184.25, Amex …3002.
- Approved: the processor's text was "Approval". NMI transaction
  12876591305; our order id `565f4600-f263-4f97-b76b-06658875f9ee` (the
  payment attempt's id). Pending settlement when read on December 1.
- The request itself wasn't read back. By the code released at 55, it was
  sent in today's shape (§A3.2): the vault id at the top level, and no
  stored-credential fields.
- **The gateway's own detail for 12876591305**, read by Bryan in the Vaultix
  control panel on December 1 (no changes made):
  - Entry method: Keyed. Card Sale, Pending Settlement. Response code 100.
  - CVV status: blank.
  - Platform ID: the same as the transaction id.
  - Initiated by: Customer. Stored Indicator: used. Credential on File
    supported: yes.
  - Order ID and Merchant Defined Field 1: both our payment attempt's id.
- **What it means.** A vault sale sent without stored-credential fields is
  recorded by the gateway as a customer-initiated use of a stored credential.
  That is the wrong classification for a scheduled, merchant-initiated
  charge. The December 15 build must send `initiated_by` "merchant",
  `stored_credential_indicator` "used", `initial_transaction_id`, and
  `customer_vault.billing_method` "recurring" (§A3.2, §A8).

### A4. ACH

**The app takes no bank payments today.** There is no ACH sale, no bank account
in the vault, and no bank fields in any form. The sandbox was probed on
2026-11-14 to learn what a build would stand on, with no app code
(`docs/p4_billing.md` §1.5, B1–B8).

The vendor's account has four terms:
- WEB debits for personal accounts;
- CCD debits for business accounts;
- a $7,000 limit per payment;
- a separate terminal for WEB refunds.

A build that honors them would need:
1. **Personal or business.** Ask the payer and keep the answer: personal is WEB,
   business is CCD. It goes as `payment_details.sec_code` beside the token. The
   sandbox approved both, and for CCD it set the account holder type to
   business by itself (B3).
2. **The ACH authorization record**, kept like the card agreement:
   - who, when, the exact words and their version, the IP address and browser;
   - the account's last four, which appear only in the vault's answer (B4);
   - for repeated debits, the schedule;
   - how the payer revokes it.

   WEB needs the consumer's authorization given online, and CCD needs the
   business's.
3. **Tokenizing through the card form.** Collect.js's check fields
   (`checkname`, `checkaba`, `checkaccount`) make the token (B1), and the
   server never sees the numbers. The gateway guard already refuses those field
   names.
4. **The $7,000 limit**, checked before the sale: refuse, or tell the payer to
   split it, so the gateway never has to decline.
5. **Pending until settled.** An approved debit is only accepted, not paid. The
   invoice would show it as pending and count it paid only once it settles. The
   sandbox settles nothing (B6), so how settlement shows in the Query API must
   come from the vendor.
6. **Returns and late returns.**
   - The read-back would map `return` actions to the payment. `return` is the
     only return-like action type the Query API knows (B7).
   - It would reopen the invoice balance, tell the practice and the payer, and
     stop a schedule after a return that forbids trying again.
   - Unauthorized returns on personal accounts can come up to 60 days later,
     which needs a longer look-back than today's 7 days.
7. **WEB refunds on the separate terminal.** That means a second set of keys
   per account, and refunds of WEB debits sent there.
8. **Presenting a returned debit again** is limited by NACHA's rules, apart from
   the card retry rule.

None of it is built.

**The control panel, read by Bryan on December 1** (no changes made):
- It has no Transaction Routing page.
- SEC Code Configuration shows no default set, with WEB, CCD and PPD
  available.
- An Electronic Check menu exists.

So the app would have to send the SEC code with each debit
(`payment_details.sec_code`, need 1) unless the vendor sets a default (§A7).

### A5. Webhooks

**None are used.** Two Query API reads stand in for them:
- **The lost-answer lookup**, every 10 minutes (§A2.6): `query.php` by
  `order_id`.
- **The morning read-back**, `billing.read_back_nmi` at 6:00 AM practice time
  (`apps/billing/readback.py`). It reads `query.php` for every action in the
  last 7 days:
  - **Our own sales** are recognized by transaction id or order id and left
    alone.
  - **A refund, void or chargeback made outside the app** is matched to its
    payment, by transaction id or original transaction id and then by our
    reference, and shown to the practice. A refund or void can be applied with
    one click ("Record this refund").
  - **Anything unmatched**, including a sale made in the gateway's portal, is
    flagged.
  - **Each action is recorded once.** Bookkeeping actions (auth, capture,
    settle, validate, update) are left out.

**Can it reconcile every payment?** Yes, for every payment the app makes. Both
the order id (our attempt id, also merchant field 1) and the transaction id are
kept on our side. A transaction made outside the app has no order id of ours,
so it is flagged for a person.

**What the read-back can't do that webhooks would:**
- **Timing.** Webhooks push in real time. We find a lost answer within 10
  minutes and everything else once a day, so a refund or chargeback made in the
  portal is seen the next morning.
- **Settlement.** `settle` actions are left out, so the app doesn't know when a
  card sale settled. That matters for ACH, which is pending until settled, not
  for cards.
- **Not proved:** the sandbox can't produce chargebacks or returns (B6, B7), so
  how they look in the Query API is unproved.
- **A one-week window.** An action first read more than 7 days late is missed,
  which would take the job being down for a week.
- **Its own blind spot** (§A3.4): a sale on an attempt we marked "Not charged"
  is taken as ours.

If the vendor requires webhooks (pushed events with a signature), that is a
build: an endpoint, signature checks, and processing that is safe to repeat. The
read-back would stay as the safety net.

### A6. Gaps found

1. **Stored-credential fields.** Scheduled sales send none, and no card has a
   first transaction id (§A3.2). Needed for December 15.
2. **A possible double charge.** A retry after "Not charged" can charge twice if
   the lookup missed a real sale, and the read-back wouldn't flag it (§A3.4).
3. **A missing test.** None covers a scheduled charge that dies mid-sale with
   the attempt left pending (§A3.4).
4. **No street or ZIP.** The card form doesn't collect them, so the vault holds
   the name only (handoff follow-up 5).
5. **Card numbers in synced email.** It is stored as written, so a card
   number a client emails us would sit in our database, and nothing masks it.
   Production's scans (2026-12-01) found the app's own tables clean and no
   real card number in synced email: the only Luhn-valid card-shaped number
   there is the public Visa test card in the rep's setup email (§A2.4). That
   clears today's data, not the path, so it stays a gap.
6. **Webhooks:** none, and the read-back is daily (§A5).
7. **ACH:** none (§A4).

### A7. Questions the vendor still needs to answer

1. **Where the vault id goes on v5.** Your page shows
   `payment_details.customer_vault_id`. Our sandbox refused that on 2026-10-21
   with a 422 and accepted a top-level `customer_vault.id`. Which does
   Vaultix's live v5 expect, and with `cit_mit`?
2. **`cit_mit` and `customer_vault.billing_method`.** Are they on for our live
   account? Which values fit automatic billing, a fixed amount on the 1st and
   15th: is it `recurring`?
3. **Auto-pay on ordinary invoices**, whose amounts vary, each charged on its
   due date under a standing consent. Is that recurring, or unscheduled
   credential-on-file?
4. **The card already on file**, saved on 2026-11-17 by a vault add with no
   transaction. What `initial_transaction_id` should it get on December 15?
   - the client's own portal sale that evening, if it was the same card;
   - a new validate;
   - or none.

   If the change isn't proved in time, is a plain vault sale acceptable on
   December 15?
5. **Enrollment from now on.** May the first transaction be
   `POST /api/v5/payments/validate`?
   - Is it $0, and does it work for Amex?
   - Does it take `cit_mit` with `stored` and `customer`?
   - Can its id be the `initial_transaction_id`?

   Or must enrollment be a sale with `add_customer`?
6. **Webhooks.** Which events do you need, and how fast? Is the Query API
   read-back acceptable: daily, plus a 10-minute lookup by order id?
7. **ACH.**
   - How do settlement, returns and late returns show in the Query API?
   - What are the keys and the process for the WEB refund terminal?
   - What authorization wording do you require for WEB and for CCD?
8. **The duplicate window** on the live account. The sandbox's was minutes.
9. **The December 1 sale as the first transaction.** Can 12876591305 serve as
   the `initial_transaction_id` for this card's December 15 charge, given the
   gateway recorded it as customer-initiated with a stored credential
   (§A3.5)?
10. **Vault sales without flags.** Do they always default to customer-initiated
    and `used` on Vaultix's platform?
11. **The ACH SEC code.** Do they want a default SEC code set in the panel, or
    `sec_code` sent with each transaction? Which value for a personal account,
    and which for a business account (§A4)?

### A8. The December 15 change, in build order once they answer

1. **Prove the shape on the sandbox first**, with a proof script and no app
   change:
   - where the vault id goes, `cit_mit` and `billing_method`;
   - the enrollment transaction the vendor picks.

   A wrong field name would fail every scheduled charge, because a 422 is
   recorded as a decline.
2. **A first transaction id for each card.** One new column; its migration SQL
   is shown first and released by the runbook's migration sequence
   (`CLAUDE.md`).
3. **Enrollment.** Run the customer-initiated transaction the vendor chose when
   a card is saved, and keep its id.
4. **The scheduled sale.**
   - Add `cit_mit` and `billing_method` on `charge_on_file`'s path only; the
     portal and pay-link sales stay as they are.
   - A card with no first transaction id is handled the way the vendor says,
     and never silently.
5. **The card already on file:** do what the vendor decides.
6. **Close the double-charge risk (§A3.4) in the same release, with tests:**
   - look the earlier attempt up again before a retry;
   - have the read-back flag a sale whose attempt isn't paid;
   - add the died-mid-sale tests.
7. **Gate, then release to production by about December 10**, so a sandbox
   check fits before December 15's 5:00 and 9:00 AM MT runs. On December 15,
   read the charge as on December 1.

---

## Part B: for the rep (paste into an email)

Below is how our app uses your v5 API and Query API today, a list of gaps
against your checklist, and sanitized requests and responses. Keys, tokens,
customer vault ids, card data and client names are redacted, and ids are shown
as labels so you can see how they link. Each response says where it came from:
- **"sandbox, captured"** is a whole real answer from NMI's sandbox;
- **"sandbox, trimmed"** is a real sandbox answer cut to the fields we read;
- **"sandbox, noted"** is a shape we recorded on the sandbox without keeping
  the body.

### What we do today

- **Invoices and checkout are ours.** We make our own invoices, PDFs and pay
  page, and don't use your invoices (`/api/v5/invoices`). The amount is the
  invoice's balance, read on our server under a lock. The browser sends only
  the payment token.
- **The card form.** Every card form loads Collect.js from
  `https://secure.vaultixpay.com/token/Collect.js` with inline fields. The
  form keeps card numbers and CVVs off our server: they go from those fields
  to you, and you return a token in their place. Our server refuses to send
  any card field to you. Email we sync from our mailbox is stored as written
  and is being checked separately for card numbers.
- **One-time payments** are one v5 `sale` on the token. We don't use authorize
  and capture or a $0 validate.
- **Our reference.** Each payment attempt has its own id, a UUID, sent as both
  `order_details.id` and `merchant_defined_fields.field_1`. Your transaction id
  is kept with it. A second attempt on an invoice can't start while one is in
  flight.
- **Card on file.** It goes into the Customer Vault (`POST /api/v5/customers`
  from a Collect.js token) and is charged by our own scheduled job: one v5
  `sale` on the vault record, at most one try a day, never more than two tries
  for an invoice.
- **Lost answers.** If an answer is lost, we look the sale up in the Query API
  by `order_id` every 10 minutes, and never send another until it is found or
  shown not to exist.
- **The daily check.** Every morning we read the last 7 days of actions from
  the Query API to catch refunds, voids, chargebacks or sales made outside our
  app.
- **Voids and refunds** are made against the original transaction id: a void
  while the sale is pending settlement, otherwise a refund.

### Gaps against your checklist

1. **No stored-credential fields.** Our scheduled sales on the vault carry no
   `cit_mit` (`initiated_by`, `stored_credential_indicator`,
   `initial_transaction_id`) and no `customer_vault.billing_method`.
2. **No initial transaction id.** We keep none. Enrollment is a plain vault add
   that runs no transaction, and its answer has no transaction id (example 4).
3. **Where the vault id goes.** We send it as a top-level `customer_vault.id`.
   Your documented `payment_details.customer_vault_id` was refused (422) on the
   sandbox when we built this on 2026-10-21.
4. **No $0 validate in use.**
5. **No webhooks.** We use the Query API read-back instead: daily, plus a
   10-minute lookup of any sale whose answer was lost.
6. **No ACH.**
7. **No billing street or ZIP** is collected. The vault holds the cardholder's
   name only.

### Example requests and responses

All v5 calls go to `https://secure.vaultixpay.com/api/v5` with headers
`Authorization: <private key>` and `Content-Type: application/json`.

**1. One-time card payment: a sale on a Collect.js token.**

```http
POST /api/v5/payments/sale
```
```json
{"amount": "12.34", "currency": "USD",
 "order_details": {"id": "<our attempt id>"},
 "merchant_defined_fields": {"field_1": "<our attempt id>"},
 "payment_details": {"payment_token": "<payment token>"}}
```

Response, sandbox, trimmed:
```json
{"object": "transaction", "id": "<sale transaction id>", "amount": "12.34",
 "status": "pendingsettlement", "response": "1", "response_text": "SUCCESS",
 "response_code": "100",
 "payment_details": {"card_number": "<masked card number>", "card_type": "Visa"},
 "merchant_defined_fields": {"field_1": "<our attempt id>"}}
```

**2. A decline** (sandbox, noted). The answer is HTTP 200 with `response` "2":
```json
{"object": "transaction", "id": "<transaction id>", "amount": "0.50",
 "status": "failed", "response": "2", "response_text": "DECLINE",
 "response_code": "200"}
```

**3. A duplicate.** The same card and amount within minutes; sandbox, trimmed:
```http
HTTP/1.1 400
```
```json
{"type": "inputError", "error_code": "E_DUPLICATE",
 "message": "Duplicate transaction", "ref_id": "<ref id>"}
```

**4. Enrollment: storing a card in the Customer Vault.**
```http
POST /api/v5/customers
```
```json
{"billing": {"first_name": "<first name>", "last_name": "<last name>",
             "payment_details": {"payment_token": "<payment token>"}}}
```

Response, sandbox, captured 2026-12-01 with NMI's test card. There is no
transaction id in it:
```json
{
  "object": "customer",
  "id": "<customer vault id>",
  "created": "2026-12-01T14:17:11+00:00",
  "billing": [
    {
      "object": "billing",
      "id": "<billing id>",
      "first_name": "<first name>",
      "last_name": "<last name>",
      "company": "", "address1": "", "address2": "", "city": "", "state": "",
      "zip": "", "country": "", "phone": "", "email": "", "fax": "",
      "priority": 1,
      "payment_details": {"card_number": "<masked card number>",
                          "card_exp": "<MMYY>"}
    }
  ],
  "shipping": [
    {
      "object": "shipping",
      "id": "<shipping id>",
      "first_name": "", "last_name": "", "company": "", "address1": "",
      "address2": "", "city": "", "state": "", "zip": "", "country": "",
      "phone": "", "email": "", "fax": "", "priority": 1
    }
  ],
  "merchant_defined_fields": {}
}
```

**5. A scheduled charge on the card on file, as sent today.** The response has
the shape of example 1.
```http
POST /api/v5/payments/sale
```
```json
{"amount": "<invoice balance>", "currency": "USD",
 "order_details": {"id": "<our attempt id>"},
 "merchant_defined_fields": {"field_1": "<our attempt id>"},
 "customer_vault": {"id": "<customer vault id>"}}
```

**6. The same charge as we'd send it after your answers.** This is a proposal,
not sent yet; where the vault id goes is question 1 below.
```json
{"amount": "<invoice balance>", "currency": "USD",
 "order_details": {"id": "<our attempt id>"},
 "merchant_defined_fields": {"field_1": "<our attempt id>"},
 "customer_vault": {"id": "<customer vault id>", "billing_method": "recurring"},
 "cit_mit": {"initiated_by": "merchant", "stored_credential_indicator": "used",
             "initial_transaction_id": "<initial transaction id>"}}
```

**7. A void**, for a sale still pending settlement (sandbox, noted, 2026-11-16):
```http
POST /api/v5/payments/<sale transaction id>/void
```
```json
{}
```
The answer is the sale's own transaction with `status` "canceled" and a "void"
action. Voiding again is a 400 ("Only transactions pending settlement can be
voided"), and a voided sale can't be refunded.

**8. A refund**, whole or partial, against the original sale:
```http
POST /api/v5/payments/<sale transaction id>/refund
```
```json
{"amount": "2.00"}
```
Response, sandbox, trimmed. The refund is a transaction of its own and carries
the sale's reference; `original_transaction_id` is the sale's (sandbox, noted):
```json
{"object": "transaction", "id": "<refund transaction id>", "amount": "-2.00",
 "original_transaction_id": "<sale transaction id>",
 "merchant_defined_fields": {"field_1": "<our attempt id>"}}
```

**9. Finding a sale whose answer was lost: the Query API, by our order id.**
This is read-only.
```http
POST https://secure.vaultixpay.com/api/query.php
Content-Type: application/x-www-form-urlencoded

security_key=<private key>&order_id=<our attempt id>
```
Response, sandbox, trimmed:
```xml
<nm_response><transaction>
  <transaction_id><sale transaction id></transaction_id>
  <condition>pendingsettlement</condition><order_id><our attempt id></order_id>
  <cc_number><masked card number></cc_number><cc_type>Visa</cc_type>
  <action><amount>58.00</amount><action_type>sale</action_type><success>1</success>
    <response_text>SUCCESS</response_text><response_code>100</response_code></action>
</transaction></nm_response>
```
The daily read-back is the same call with `start_date` and `end_date`
(YYYYMMDDhhmmss, UTC) instead of `order_id`.

### Questions for you

1. **Where the vault id goes.** Your page shows
   `payment_details.customer_vault_id`, which the sandbox refused for us and
   `customer_vault.id` worked. Which does our live v5 expect alongside
   `cit_mit`?
2. **`cit_mit` and `billing_method`.** Are they enabled on our live account, and
   is `recurring` right for fixed charges on the 1st and 15th under a signed
   agreement?
3. **Auto-pay on ordinary invoices**, whose amounts vary, each charged on its
   due date under a standing consent. Recurring, or unscheduled
   credential-on-file?
4. **The card already on file.** One client's card was stored on November 17 by
   a vault add with no transaction. What `initial_transaction_id` should it
   carry: that client's own portal payment the same evening (if it was the same
   card), a new validate, or none? Until our change is proved, is a plain vault
   sale acceptable?
5. **New enrollments.** May the initial transaction be
   `POST /api/v5/payments/validate`?
   - Is it $0, and does it work for Amex?
   - Does it take `cit_mit` with `stored` and `customer`?
   - Is its id the one to send as `initial_transaction_id`?

   Or should enrollment be a sale with `add_customer`?
6. **Webhooks.** Which events do you need, and how quickly? Would the Query API
   read-back meet the requirement?
7. **ACH.**
   - How do settlement, returns and late returns appear in the Query API?
   - What are the keys and the process for the separate WEB refund terminal?
   - What authorization wording do you require for WEB and for CCD?
8. **Duplicate checking.** What is the duplicate window on our live account?
9. **Our December 1 scheduled charge, transaction 12876591305.** Your panel
   shows it as initiated by the customer, with the stored indicator `used`.
   Can it serve as the `initial_transaction_id` for that card's December 15
   charge?
10. **Vault sales without stored-credential fields.** Do they always default to
    customer-initiated and `used` on your platform?
11. **ACH SEC codes.** Would you rather set a default SEC code on our account,
    or have us send `sec_code` with each debit? Which value should a personal
    account get, and which a business account? Our panel shows no default,
    with WEB, CCD and PPD available.

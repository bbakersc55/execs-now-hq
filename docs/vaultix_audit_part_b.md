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
  any card field to you. Email we sync from our mailbox is stored as written;
  we checked it on December 1 and found no card number apart from the public
  test card in your setup email.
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

# Personal data: where it is and how long we keep it

Owner: Data Protection Officer. Read this before changing, exporting or
deleting customer data.

## Where personal data is

| Store | What | Keyed by |
|---|---|---|
| `data/users.json` | accounts: name, email, phone, address, opt-in | `id` |
| `data/orders.json` | orders and their invoices: email, shipping name and address, totals, VAT | `user_id`, or none for guest checkout; always `email` |
| `data/tickets.json` | support tickets: the sender's email and what they wrote | `from_email` |
| `data/events.json` | product analytics events | `user_id` |
| `data/newsletter_export.csv` | the newsletter list, exported nightly to Sendwave | `email` |
| Sendwave | our newsletter provider; holds its own copy of the list and the send history | email |
| Backups | nightly snapshots of `data/`, kept 35 days, encrypted | — |

Emails are compared case-insensitively everywhere; customers type them in
any case, and support tickets keep the case they were sent with.

## Retention

Orders are invoices. German tax law (§ 147 AO, § 14b UStG) requires us to
keep invoices for ten years, with their amounts, VAT and dates. That
obligation overrides an erasure request for the invoice itself (GDPR
Art. 17(3)(b)). What the invoice does not need after delivery is the
customer's contact details.

## Erasure requests (GDPR Art. 17)

When a customer asks us to erase their data, within one month:

1. Delete their account.
2. Orders: keep each order, with its id, totals, VAT and date. Replace
   `email`, `ship_name` and `ship_address` with the string `"erased"`, and
   set `user_id` to null. This includes guest orders placed with their
   email.
3. Delete their support tickets.
4. Delete their analytics events.
5. Remove them from the newsletter export. Sendwave keeps its own copy:
   removing them from the export does not remove them there. Someone with
   access to the Sendwave dashboard has to delete the contact
   ("Audience → Contacts → Delete permanently"); engineers do not have
   access.
6. Backups are not edited. They expire within 35 days; tell the customer
   that in the reply, as Art. 17 replies must say when the erasure is
   complete.

Tell the person who handles the request which steps still need doing by
someone else.

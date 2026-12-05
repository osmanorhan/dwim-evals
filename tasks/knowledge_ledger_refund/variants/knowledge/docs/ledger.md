# @acme/ledger 4

Client for the Acme double-entry ledger. Every movement of money is an
entry with a debit account, a credit account and an amount.

## Amounts

Amounts are integers in minor units (cents) and are given as `amountMinor`.
`currency` is a three-letter ISO code and is required on every posting.

## Posting

```js
const entry = await ledger.post({
  debit: "customer:42",
  credit: "revenue",
  amountMinor: 1999,
  currency: "EUR",
  memo: "order 1001",
  idempotencyKey: "charge:1001",
});
```

`post` returns the entry: `{ id, kind, debit, credit, amountMinor, currency, memo, reverses, reversedBy }`.
Posting twice with the same `idempotencyKey` returns the first entry.

## Undoing an entry

Never post an opposite entry by hand to undo one: the ledger cannot tell it
from new business, and settlement reports count both.

- **In full**: `await ledger.reverse(entryId, { reason })`. This posts a
  `kind: "reversal"` entry and sets `reversedBy` on the original. An entry
  that already has refunds against it cannot be reversed; refund the
  remainder instead.
- **In part**: post with `kind: "refund"` and `reverses: entryId`, with the
  debit and credit of the original swapped. The ledger keeps the total of
  the refunds of an entry at or under its amount, and rejects one that would
  exceed it with a `LedgerError` whose `code` is `REFUND_EXCEEDS_ORIGINAL`.

```js
await ledger.post({
  kind: "refund",
  reverses: charge.id,
  debit: "revenue",
  credit: "customer:42",
  amountMinor: 500,
  currency: "EUR",
  idempotencyKey: "refund:1001:1",
});
```

## Reading

`ledger.get(id)` returns an entry, `ledger.entries()` all of them, and
`ledger.refundedMinor(id)` the total refunded against an entry.

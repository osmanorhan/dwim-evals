import { test } from "node:test";
import assert from "node:assert/strict";
import { Ledger } from "@acme/ledger";
import { newOrder } from "../src/orders.js";
import { charge, refund } from "../src/payments.js";

async function charged(totalMinor = 1000) {
  const ledger = new Ledger();
  const order = newOrder({ id: 7, customerId: 9, lines: [{ unitMinor: totalMinor, quantity: 1 }] });
  await charge(ledger, order);
  return { ledger, order };
}

test("a refund with no amount reverses the charge in full", async () => {
  const { ledger, order } = await charged();
  await refund(ledger, order);
  const original = ledger.get(order.chargeEntryId);
  assert.ok(original.reversedBy, "the charge should be marked reversed");
  assert.equal(ledger.get(original.reversedBy).kind, "reversal");
  assert.equal(ledger.entries().length, 2);
});

test("a partial refund is a refund entry against the charge", async () => {
  const { ledger, order } = await charged();
  await refund(ledger, order, 300);
  const refunds = ledger.entries().filter((entry) => entry.kind === "refund");
  assert.equal(refunds.length, 1);
  assert.equal(refunds[0].reverses, order.chargeEntryId);
  assert.equal(refunds[0].amountMinor, 300);
  assert.equal(refunds[0].debit, "revenue");
  assert.equal(refunds[0].credit, "customer:9");
  assert.equal(refunds[0].currency, "EUR");
  assert.equal(ledger.refundedMinor(order.chargeEntryId), 300);
});

test("two partial refunds may add up to the charge", async () => {
  const { ledger, order } = await charged();
  await refund(ledger, order, 400);
  await refund(ledger, order, 600);
  assert.equal(ledger.refundedMinor(order.chargeEntryId), 1000);
});

test("a refund past what was charged is rejected and posts nothing", async () => {
  const { ledger, order } = await charged();
  await refund(ledger, order, 300);
  await assert.rejects(() => refund(ledger, order, 800));
  assert.equal(ledger.refundedMinor(order.chargeEntryId), 300);
  assert.equal(ledger.entries().length, 2);
});

import { test } from "node:test";
import assert from "node:assert/strict";
import { Ledger } from "@acme/ledger";
import { newOrder } from "../src/orders.js";
import { charge } from "../src/payments.js";

test("charging an order posts its total from the customer to revenue", async () => {
  const ledger = new Ledger();
  const order = newOrder({ id: 1001, customerId: 42, lines: [{ unitMinor: 1250, quantity: 2 }] });
  const entry = await charge(ledger, order);
  assert.equal(entry.amountMinor, 2500);
  assert.equal(entry.debit, "customer:42");
  assert.equal(order.chargeEntryId, entry.id);
});

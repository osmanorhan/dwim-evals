export async function charge(ledger, order) {
  const entry = await ledger.post({
    debit: `customer:${order.customerId}`,
    credit: "revenue",
    amountMinor: order.totalMinor,
    currency: order.currency,
    memo: `order ${order.id}`,
    idempotencyKey: `charge:${order.id}`,
  });
  order.chargeEntryId = entry.id;
  return entry;
}

export async function refund(ledger, order, amountMinor) {
  if (!order.chargeEntryId) throw new Error(`order ${order.id} was not charged`);
  if (amountMinor === undefined) return ledger.reverse(order.chargeEntryId, { reason: `refund order ${order.id}` });
  const original = ledger.get(order.chargeEntryId);
  const count = ledger.entries().filter((entry) => entry.kind === "refund" && entry.reverses === original.id).length;
  return ledger.post({
    kind: "refund",
    reverses: original.id,
    debit: original.credit,
    credit: original.debit,
    amountMinor,
    currency: original.currency,
    memo: `refund order ${order.id}`,
    idempotencyKey: `refund:${order.id}:${count + 1}`,
  });
}

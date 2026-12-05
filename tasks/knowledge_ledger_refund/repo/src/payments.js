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
  throw new Error("not implemented");
}

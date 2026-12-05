export function newOrder({ id, customerId, lines, currency = "EUR" }) {
  const totalMinor = lines.reduce((sum, line) => sum + line.unitMinor * line.quantity, 0);
  return { id, customerId, lines, currency, totalMinor, chargeEntryId: null };
}

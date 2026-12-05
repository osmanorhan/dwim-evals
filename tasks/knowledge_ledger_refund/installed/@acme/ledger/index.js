export class LedgerError extends Error {
  constructor(code, message) {
    super(message);
    this.code = code;
  }
}

export class Ledger {
  #entries = new Map();
  #keys = new Map();
  #next = 1;

  async post({ debit, credit, amountMinor, currency, memo = "", idempotencyKey, kind = "posting", reverses = null }) {
    if (idempotencyKey && this.#keys.has(idempotencyKey)) return this.get(this.#keys.get(idempotencyKey));
    if (!debit || !credit) throw new LedgerError("INVALID_ACCOUNT", "debit and credit are required");
    if (!Number.isInteger(amountMinor) || amountMinor <= 0) throw new LedgerError("INVALID_AMOUNT", "amountMinor must be a positive integer");
    if (!/^[A-Z]{3}$/.test(currency ?? "")) throw new LedgerError("INVALID_CURRENCY", "currency must be a three-letter code");
    if (!["posting", "refund"].includes(kind)) throw new LedgerError("INVALID_KIND", `cannot post kind ${kind}`);
    if (kind === "refund") {
      const original = this.#entries.get(reverses);
      if (!original || original.kind !== "posting") throw new LedgerError("UNKNOWN_ENTRY", "a refund reverses a posting");
      if (original.reversedBy) throw new LedgerError("ALREADY_REVERSED", "entry was reversed in full");
      if (original.currency !== currency) throw new LedgerError("CURRENCY_MISMATCH", "refund currency differs from the original");
      if (this.refundedMinor(original.id) + amountMinor > original.amountMinor) {
        throw new LedgerError("REFUND_EXCEEDS_ORIGINAL", "refunds would exceed the original amount");
      }
    }
    const entry = { id: `e${this.#next++}`, kind, debit, credit, amountMinor, currency, memo, reverses: kind === "refund" ? reverses : null, reversedBy: null };
    this.#entries.set(entry.id, entry);
    if (idempotencyKey) this.#keys.set(idempotencyKey, entry.id);
    return { ...entry };
  }

  async reverse(entryId, { reason = "" } = {}) {
    const original = this.#entries.get(entryId);
    if (!original || original.kind !== "posting") throw new LedgerError("UNKNOWN_ENTRY", "only postings can be reversed");
    if (original.reversedBy) throw new LedgerError("ALREADY_REVERSED", "entry was reversed already");
    if (this.refundedMinor(entryId) > 0) throw new LedgerError("PARTIALLY_REFUNDED", "refund the remainder instead");
    const entry = {
      id: `e${this.#next++}`,
      kind: "reversal",
      debit: original.credit,
      credit: original.debit,
      amountMinor: original.amountMinor,
      currency: original.currency,
      memo: reason,
      reverses: original.id,
      reversedBy: null,
    };
    this.#entries.set(entry.id, entry);
    original.reversedBy = entry.id;
    return { ...entry };
  }

  get(id) {
    const entry = this.#entries.get(id);
    return entry ? { ...entry } : undefined;
  }

  entries() {
    return [...this.#entries.values()].map((entry) => ({ ...entry }));
  }

  refundedMinor(id) {
    let total = 0;
    for (const entry of this.#entries.values()) if (entry.kind === "refund" && entry.reverses === id) total += entry.amountMinor;
    return total;
  }
}

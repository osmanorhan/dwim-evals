# Open issues: invoicing 2.3

Exported from the tracker on Friday. All six are planned for 2.3, which
goes to the accountants on Monday.

---

## #41 VAT is rounded down

Reported by: accounting

An invoice for 3 × 12,50 EUR shows VAT of 7,12 EUR. 19 % of 37,50 is
7,125, which is 7,13 by commercial rounding (half a cent rounds up). The
tax office expects commercial rounding of the VAT on the invoice's net
total. We have been under-reporting by up to a cent per invoice.

---

## #42 Invoice numbers must restart every year

Reported by: accounting

Our invoice numbers are `INV-0001`, `INV-0002`, … forever. The auditors
want a separate sequence per calendar year, with the year in the number:
`INV-2026-0001`, `INV-2026-0002`, …, then `INV-2027-0001` for the first
invoice issued in 2027. The year is the year of the invoice's issue date,
not of today: we sometimes issue an invoice dated last December in
January, and it has to continue last year's sequence.

---

## #43 Reverse charge and exports

Reported by: sales

A customer in Austria with a VAT id got an invoice with German VAT. For a
business customer in another EU country that has a VAT id, the invoice
must have no VAT (0) and the note
`Reverse charge: VAT to be accounted for by the recipient (Art. 196 VAT Directive)`.

Same for customers outside the EU: no VAT, note `Tax-free export`.

EU customers without a VAT id (consumers) and German customers pay German
VAT as before.

---

## #44 CSV export breaks the accountants' import

Reported by: accounting

Two problems with `export.to_csv`:

1. A customer named `Müller, Schmidt & Partner` shifts every column after
   the name: the export does not quote fields. It must be proper CSV
   (quoted where needed, as Excel and our import expect).
2. The import reads the amount columns as numbers and rejects
   `1.234,56 EUR`. Amounts in the export must be plain numbers in euros
   with a dot and two decimals: `1234.56`.

---

## #45 Due dates on weekends

Reported by: a customer

Payment is due 30 days after the issue date. When that day is a Saturday
or a Sunday, the due date must be the following Monday; banks do not
process transfers at weekends, and customers who pay on Monday are getting
reminders.

---

## #46 Credit notes

Reported by: accounting

To correct an invoice we issue one with negative amounts. Those are credit
notes and must be numbered in their own sequence, `CN-2026-0001` and so on
(per year, like #42), never `INV-…`. A credit note must say which invoice
it corrects: `issue(..., credit_for="INV-2026-0007")` must name an invoice
that exists in the ledger, and the credit note gets the note
`Credit note for INV-2026-0007`. Issuing negative amounts without
`credit_for`, or with an invoice number the ledger does not have, must
raise `ValueError`.

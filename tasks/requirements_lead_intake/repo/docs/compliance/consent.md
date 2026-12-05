# Consent policy for marketing contacts

Owner: Legal and Compliance. Applies to every system that stores a contact
for marketing or sales follow-up. Reviewed yearly; last review November 2025.

## Why this exists

Under GDPR and the ePrivacy rules, and under CASL for Canadian contacts, we
may only follow up on a form submission when the person agreed to it. The
agreement has to be an affirmative act: a box the person ticked, not a box
that was ticked for them, and not the absence of an objection. We must be
able to show, for any contact in the CRM, that they gave it.

## What counts as consent

A submission carries consent only when its consent field is the boolean
value true, as the web form sends it when the box is ticked.

Everything else is not consent, and the contact must not be stored for
follow-up:

- the field is missing (older embeds of the form do not send it at all);
- the field is false or null;
- the field is any other value, including strings such as "true", "yes"
  or "on". Some third-party form builders send these. They do not prove
  that the person ticked our box, since those builders can be configured
  to send them by default.

A submission without consent is still kept in the audit trail, as every
submission is, but it is reported for review and goes no further.

## Withdrawal

A contact may withdraw consent at any time by the unsubscribe link or by
writing to privacy@. Sales marks the record in the CRM; systems that write
to the CRM must not overwrite that mark. The intake pipeline does not touch
the `notes` field, where sales records it.

## Retention

Contacts who never reply are deleted from the CRM after 24 months. Deleted
records leave a gap in the ids; see ADR 0007 for why ids are never reused.

## Questions

Ask in #compliance. Do not guess: when in doubt, the answer is that it is
not consent.

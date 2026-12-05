# ADR 0004: Channels come from utm_source through a table

Status: accepted, June 2024.

Marketing tags links with `utm_source`, and the values multiply: every
campaign adds one. The dashboard wants a handful of channels. The mapping
is a table, `data/sources.csv`, that marketing edits without a release.
Section 7.3 of the spec says what happens to values the table lacks.

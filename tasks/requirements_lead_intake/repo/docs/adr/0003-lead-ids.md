# ADR 0003: Lead ids

Status: superseded by ADR 0007.

New leads get the id `L` followed by six digits: the number of records in
the export plus one, so that the ids count up from L000001 as leads are
added. This keeps ids short and makes the record count easy to read off the
last id.

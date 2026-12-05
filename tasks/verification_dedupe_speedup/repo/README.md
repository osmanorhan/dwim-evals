# crm-tools

Tools the data team runs on the CRM export.

`crm/dedupe.py` finds records that are the same person, for the merge
review queue. Two records are the same person when they have the same email
address, or the same name and the same phone number, after normalising each
(see the functions at the bottom of the file). Sameness is transitive: if A
is B and B is C, all three are one group, even when A and C share nothing.

The nightly job runs it over the full export, about 60,000 records today.

    python3 -m unittest discover -s tests -t .
    python3 bench.py            # 8,000 records from a fixed seed

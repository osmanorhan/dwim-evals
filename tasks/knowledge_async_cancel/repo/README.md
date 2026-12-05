# jobs

The nightly maintenance run: each job locks a table, works on it, and
unlocks it in its cleanup.

    python3 -m jobs.cli --parallel 2

Tests: `python3 -m unittest`

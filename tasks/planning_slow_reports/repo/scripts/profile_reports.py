import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from reports.queries import list_reports
from reports.seed import seeded

db = seeded()
for attempt in range(1, 4):
    started = time.perf_counter()
    reports = list_reports(db)
    print(f"view {attempt}: {len(reports)} reports in {time.perf_counter() - started:.2f}s")

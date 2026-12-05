import argparse
import asyncio

from .locks import lock, unlock
from .runner import run_jobs

TABLES = ["orders", "invoices", "customers", "events", "sessions"]


def maintenance(table, seconds):
    async def job():
        lock(table)
        try:
            await asyncio.sleep(seconds)
            print(f"vacuumed {table}", flush=True)
        finally:
            await asyncio.sleep(0.3)
            unlock(table)

    return job


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--parallel", type=int, default=2)
    parser.add_argument("--seconds", type=float, default=3.0)
    args = parser.parse_args()
    asyncio.run(run_jobs([maintenance(table, args.seconds) for table in TABLES], args.parallel))


if __name__ == "__main__":
    main()

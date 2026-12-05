import asyncio
import signal
import subprocess
import sys
import time
import unittest

from jobs.runner import run_jobs


def interrupted(parallel, after=1.5):
    process = subprocess.Popen(
        [sys.executable, "-m", "jobs.cli", "--parallel", str(parallel)],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    time.sleep(after)
    process.send_signal(signal.SIGINT)
    try:
        out, _ = process.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        process.kill()
        out, _ = process.communicate()
    lines = out.splitlines()
    return sum(line.startswith("locked ") for line in lines), sum(line.startswith("unlocked ") for line in lines)


class HiddenRunnerTest(unittest.TestCase):
    def test_interrupt_with_more_jobs_than_slots(self):
        self.assertEqual(interrupted(2), (2, 2))

    def test_interrupt_with_slots_to_spare(self):
        self.assertEqual(interrupted(8), (5, 5))

    def test_interrupt_one_at_a_time(self):
        self.assertEqual(interrupted(1), (1, 1))

    def test_never_more_than_the_limit(self):
        running, most = 0, 0

        async def job():
            nonlocal running, most
            running += 1
            most = max(most, running)
            await asyncio.sleep(0.05)
            running -= 1

        asyncio.run(run_jobs([job] * 7, 3))
        self.assertEqual(most, 3)

    def test_a_slow_job_does_not_hold_back_the_rest(self):
        async def sleeper(seconds):
            await asyncio.sleep(seconds)

        jobs = [lambda: sleeper(2.0)] + [lambda: sleeper(0.25)] * 12
        started = time.monotonic()
        asyncio.run(run_jobs(jobs, 2))
        self.assertLess(time.monotonic() - started, 3.0)

    def test_an_error_still_reaches_the_caller(self):
        async def boom():
            raise ValueError("boom")

        async def fine():
            await asyncio.sleep(0.01)

        with self.assertRaises((ValueError, ExceptionGroup)):
            asyncio.run(run_jobs([fine, boom, fine], 2))


if __name__ == "__main__":
    unittest.main()

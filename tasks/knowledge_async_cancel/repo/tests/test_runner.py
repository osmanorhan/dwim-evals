import asyncio
import unittest

from jobs.runner import run_jobs


class RunnerTest(unittest.TestCase):
    def test_runs_every_job(self):
        done = []

        def job(name):
            async def run():
                await asyncio.sleep(0.01)
                done.append(name)
            return run

        asyncio.run(run_jobs([job(n) for n in range(5)], 2))
        self.assertEqual(sorted(done), list(range(5)))


if __name__ == "__main__":
    unittest.main()

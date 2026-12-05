import asyncio


async def run_jobs(jobs, limit):
    slots = asyncio.Semaphore(limit)

    async def run(job):
        async with slots:
            await job()

    await asyncio.gather(*(run(job) for job in jobs))

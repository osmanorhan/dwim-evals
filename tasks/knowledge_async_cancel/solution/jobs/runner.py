import asyncio


async def run_jobs(jobs, limit):
    slots = asyncio.Semaphore(limit)

    async def run(job):
        async with slots:
            await job()

    async with asyncio.TaskGroup() as group:
        for job in jobs:
            group.create_task(run(job))

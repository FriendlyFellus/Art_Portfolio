import asyncio

import asyncio

async def job_one():
    await asyncio.sleep(1)
    return "one done"

async def job_two():
    await asyncio.sleep(2)
    return "two done"

async def job_three():
    await asyncio.sleep(3)
    return "three done"

async def main():
    start = asyncio.get_event_loop().time()

    task1 = asyncio.create_task(job_one())
    task2 = asyncio.create_task(job_two())
    task3 = asyncio.create_task(job_three())

    results = await asyncio.gather(task1, task2, task3)
    

    end = asyncio.get_event_loop().time()
    print("results:", results)
    print("elapsed:", end - start)

if __name__ == "__main__":
    asyncio.run(main())
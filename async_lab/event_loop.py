import asyncio
import time

async def loop_1():
    print("start X")
    await asyncio.sleep(1)
    await asyncio.sleep(1)
    print("first done")

async def loop_2():
    print("start y")
    await asyncio.sleep(1)
    print("second done")

async def main():
    await loop_1()
    await loop_2()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
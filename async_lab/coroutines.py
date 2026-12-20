import asyncio


async def get_data():
    print("inside get_data")
    return 42


async def main():
    print("before await")
    result = await get_data()
    print("after await, result is:", result)
    return result


result = asyncio.run(main())
print("final result is:", result)
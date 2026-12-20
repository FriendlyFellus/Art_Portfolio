import asyncio
import time

import httpx


NUTRITION_URLS = [
    "http://127.0.0.1:5001/nutrition/1",
    "http://127.0.0.1:5001/nutrition/2",
    "http://127.0.0.1:5001/nutrition/3",
]

async def fetch_with_timeout(client, url):
    try:
        return await asyncio.wait_for(client.get(url), timeout=2.0)
    except asyncio.TimeoutError:
        return None


async def main_async() -> None:
    start = time.perf_counter()

    async with httpx.AsyncClient() as client:
        responses = await asyncio.gather(
            fetch_with_timeout(client, NUTRITION_URLS[0]),
            fetch_with_timeout(client, NUTRITION_URLS[1]),
            fetch_with_timeout(client, NUTRITION_URLS[2]),
        )
        
    resp1, resp2, resp3 = responses

    elapsed = time.perf_counter() - start

    for resp in responses:
        if resp is None:
            print("TIMEOUT", end=" ")
        else:
            print(resp.status_code, end=" ")
    print()

    print(f"async sequential took {elapsed:.3f} seconds")
    

if __name__ == "__main__":
    asyncio.run(main_async())
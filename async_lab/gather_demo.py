import asyncio
import time

async def worker(name, delay):
    await asyncio.sleep(delay)
    print("done", name)
    return name

async def main():
    start = time.perf_counter()

    results = await asyncio.gather(
        worker("a", 1),
        worker("b", 2),
        worker("c", 3),
    )

    end = time.perf_counter()
    print("results:", results)
    print("total:", end - start)

asyncio.run(main())
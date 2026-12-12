import asyncio, time, httpx

async def main():
    start = time.perf_counter()
    async with httpx.AsyncClient() as client:
        responses = await asyncio.gather(
            client.get("http://localhost:5001/nutrition/tomato"),
            client.get("http://localhost:5001/nutrition/onion"),
            client.get("http://localhost:5001/nutrition/garlic"),
        )
        for r in responses:
            print(r.status_code, r.json()["ingredient"])
    end = time.perf_counter()
    print("async 3-call seconds:", end - start)

if __name__ == "__main__":
    asyncio.run(main())
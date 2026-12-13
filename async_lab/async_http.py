import asyncio, time, httpx

# async def fetch_recipe(url):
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

# async def fetch_recipe_with_timeout(url, timeout=3.0):
async def fetch_recipes_concurrent_with_timeout():
    urls = [
        "http://localhost:5001/nutrition/tomato",
        "http://localhost:5001/nutrition/onion",
        "http://localhost:5001/nutrition/garlic",
    ]
    try:
        async with httpx.AsyncClient() as client:
            tasks = [
                asyncio.wait_for(client.get(url), timeout=3.0)
                for url in urls
            ]
            responses = await asyncio.gather(*tasks)
            data = [r.json() for r in responses]
            return {
                "status": "ok",
                "data": data,
            }
    except (asyncio.TimeoutError, httpx.HTTPError):
        return {
            "status": "fallback",
            "reason": "slow service unavailable or timeout",
            "data": [],
        }
   
if __name__ == "__main__":
    asyncio.run(main())
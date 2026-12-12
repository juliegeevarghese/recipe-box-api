import asyncio
import httpx

async def fetch_with_timeout(url: str):
    async with httpx.AsyncClient() as client:
        try:
            response = await asyncio.wait_for(
                client.get(url),
                timeout=3.0,  # your 3-second limit
            )
            return {"ok": True, "status_code": response.status_code}
        except asyncio.TimeoutError:
            return {"ok": False, "error": "timeout"}
async def main():
    urls = [
        "https://httpbin.org/delay/1",  # should succeed
        "https://httpbin.org/delay/5",  # should timeout
    ]
    tasks = [fetch_with_timeout(url) for url in urls]
    results = await asyncio.gather(*tasks)
    for url, result in zip(urls, results):
        print(f"URL: {url}, Result: {result}")

if __name__ == "__main__":
    asyncio.run(main()) 
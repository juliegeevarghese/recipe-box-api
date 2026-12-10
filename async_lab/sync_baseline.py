import time
import httpx

BASE_URL = "http://127.0.0.1:5001"

print("sync_baseline starting")

# 1 call
start_1 = time.perf_counter()
httpx.get(f"{BASE_URL}/nutrition/eggs")
end_1 = time.perf_counter()
print("1 call took:", end_1 - start_1, "seconds")

# 3 calls
start_3 = time.perf_counter()
httpx.get(f"{BASE_URL}/nutrition/eggs")
httpx.get(f"{BASE_URL}/nutrition/rice")
httpx.get(f"{BASE_URL}/nutrition/chicken")
end_3 = time.perf_counter()
print("3 calls took:", end_3 - start_3, "seconds")

# 5 calls
start_5 = time.perf_counter()
httpx.get(f"{BASE_URL}/nutrition/eggs")
httpx.get(f"{BASE_URL}/nutrition/rice")
httpx.get(f"{BASE_URL}/nutrition/chicken")
httpx.get(f"{BASE_URL}/nutrition/milk")
httpx.get(f"{BASE_URL}/nutrition/beans")
end_5 = time.perf_counter()
print("5 calls took:", end_5 - start_5, "seconds")
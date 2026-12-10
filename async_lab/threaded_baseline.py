import time
import threading
import requests

BASE_URL = "http://127.0.0.1:5001"

print("threaded_baseline starting")

def one_call():
    requests.get(f"{BASE_URL}/nutrition/eggs")

# 1 threaded call
start_one = time.perf_counter()
t1 = threading.Thread(target=one_call)
t1.start()
t1.join()
end_one = time.perf_counter()
print("1 call took:", end_one - start_one, "seconds")

def main():
    start = time.perf_counter()
    threads = []
    for _ in range(3):
        t = threading.Thread(target=one_call)
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    elapsed = time.perf_counter() - start
    print("3 threaded calls took:", elapsed, "seconds")

if __name__ == "__main__":
    main()
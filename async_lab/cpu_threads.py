import time
import threading

COUNT = 50_000_00  # adjust up/down if it's too fast/slow

# CPU-bound function that counts up to n
def count_up(n):
    x = 0
    for _ in range(n):
        x += 1
    return x

# Run the count_up function sequentially and in 4 threads, measuring the time taken for each approach
def run_sequential():
    start = time.perf_counter()
    count_up(COUNT)
    elapsed = time.perf_counter() - start
    print("sequential CPU took:", elapsed, "seconds")

# Run the count_up function in 4 threads, measuring the time taken
def run_threaded():
    start = time.perf_counter()
    threads = []
    for _ in range(4):
        t = threading.Thread(target=count_up, args=(COUNT // 4,))
        threads.append(t)
        t.start()
    for t in threads:
        t.join()
    elapsed = time.perf_counter() - start
    print("4-thread CPU took:", elapsed, "seconds")

if __name__ == "__main__":
    run_sequential()
    run_threaded()
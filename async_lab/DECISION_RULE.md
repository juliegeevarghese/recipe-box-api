# DRAFT execution decision rule

## 1. Synchronous (plain) I/O
- When I choose it:
  - I use simple synchronous calls when there are only a few I/O calls and total time is acceptable.
- What I reject and why:
  - I reject threads here because the extra complexity is not worth it for small, simple workloads.

## 2. Threaded I/O
- When I choose it:
  - I use threads when I have many independent I/O calls (like multiple HTTP requests) and I want them to overlap.
- What I reject and why:
  - I reject pure synchronous I/O here because it forces calls to run one after another and is too slow for many requests.

## 3. CPU-bound work
- When I choose processes (not threads):
  - For CPU-bound pure-Python work, I would use multiple processes to get real parallelism (implementation is out of scope here).
- What I reject and why:
  - I reject threads for CPU-bound pure-Python work because of the GIL: only one thread runs Python bytecode at a time, so threads do not give real speedup.
  - I know that some native libraries (like hashing or numeric libraries) can release the GIL, but my timing test used pure Python, so the GIL still blocked parallel speedup.

## 4. Async
- When I choose it: 
  - I use async when work is I/O bound (like HTTP calls), the calls are independent so they can overlap, and measured timings show a real win vs sequential. 
- What I reject and why:
  - I reject async when work is CPU‑bound or tightly dependent (can’t overlap), or when measurements show no real speedup versus a simple sync or threaded solution. Async does not make the slow service itself faster; it only overlaps waiting on independent I/O.

## 5. Execution model choice for concurrent nutrition endpoint

- Why async/concurrent is a good fit for this endpoint 
  - This endpoint is I/O‑bound and waits on three independent HTTP calls, so async lets them run concurrently and keeps total time around 1 second instead of ~3 seconds. 
- Why plain sequential sync is worse (use the 3.1s vs 1.06s evidence) 
  - A sequential sync version would run those calls one after another and block the thread for about 3 seconds, which my timings show. 
- Why I didn't choose threads 
  - I didn’t choose threads because async already handles concurrent I/O efficiently in one thread without the extra complexity and overhead of managing multiple threads.
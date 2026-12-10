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

## 4. Async (for later)
- How I plan to use async in the future:
  - I plan to revisit async for I/O-heavy workloads where I need to run many independent waits efficiently.
- What I reject and why (for now):
  - I reject async for now in this project because I have not measured it yet in this lab and this lesson is focused only on sync vs threads; async details come later.
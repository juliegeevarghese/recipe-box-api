# Sync baseline

1 call: 1.0570329999318346 seconds
3 calls: 3.1076254999497905 seconds
5 calls: 5.173360250075348 seconds 

# Async
async 3-call with httpx.AsyncClient + gather (tomato, onion, garlic): 1.0393139170482755 s

# Timeout
I chose a 3.0 second timeout so calls don’t hang too long and the caller stays responsive, even though any response that would arrive after 3 seconds is thrown away.


# Endpoint timings

## Concurrent (fetch-recipes-concurrent-with-timeout)
- Run 1: 1.068s
- Run 2: 1.062s
- Run 3: 1.064s
- Average ≈ 1.06s

## Fallback behavior (slow service down)
- Endpoint: /recipes/async-lab/fetch-recipes-concurrent-with-timeout
- Result: status="fallback", data=[]
- Example run: ~0.095s
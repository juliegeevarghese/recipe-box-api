import asyncio

async def child():
    print("child start")
    await asyncio.sleep(1)
    print("child end")
    return "child result"

async def main():
    print("main start")
    # Python prints after call: <coroutine object child at 0x...> because the coroutine has not been executed yet. 
    c = child()  # only creates a coroutine object, but DOES NOT START RUNNING YET.
    print("after call:", c)
    result = await c  # runs the coroutine (child) and waits for it to finish
    print("main got:", result)
    return result

# asyncio.run(main())  # runs the main coroutine, which in turn runs the child coroutine
# if this file is run as a script, start the asyncio event loop, run the main coroutine once, then stop it. 
# main() is an async function, so it returns a coroutine object and nothing would run.
# asyncio.run(main()) is the single entry point that starts the event loop and awaits main() to finish.
    asyncio.run(main()) 
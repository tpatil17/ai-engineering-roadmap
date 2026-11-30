## Module 1 : Python and SWE for AI engineering ##

- ### Session 1.1 ###
    - QA1: Why does a CI run fail when pytest finds no tests? What exit code does pytest return in that case?
        - Ans: CI expects an exit code 0 in order to pass and fails in every other case. When no tests are found
        pytest exits with code 5, triggering a CI fail.
    - QA2: What does monkeypatch undo after a test finishes? What could go wrong in a test suite without it?
        - Ans: A monkeypatch temporarily changes the environment varible's value and then after the test resets
        the variable's to it's orginal state. Without a monkey patch the environment variable's value set by one test
        permanently change the value affecting other tests in that run.
    - QA3: What is the difference between ruff check and ruff format --check? Which one can find a bug?
        - Ans: Ruff check helps you find bugs where as ruff format --check makes sure a defined code format is followed. The latter cannot find bugs.
    - QA4: Why commit uv.lock to the repo? Describe a problem it prevents.
        - Ans: uv.lock contains the versions required for the repo to run, it is only to be editted by uv although the file
        itself is human readable. This allows uv to maintain a set of requirements allowing other computers to work on the 
        same set up as the developer. It pins the exact versions so that there are no dependancy issues.

- ### Session 1.2 ###

    - QA1: What happens if you call llm.complete("hi") without await? What does Python give back, and does any work happen?
        - Ans: Without await a coroutine object is returned and the program continues. This is a threat as the coroutine object will break
        the program ahead as the value's expected are never extracted. Coroutine was never awaited.
    - QA2: Why does the concurrent run take about as long as the slowest single call, instead of the total of all calls?
        - Ans: In concurrent run the event loop manages multiple events for them to run without waiting for another. When all tasks are complete the run is complete, so the slowest task becomes the bottel neck. 1 task does not have to be complete for the other to be running unless the task awaits the first task.
    - QA3: Would asyncio speed up tokenizing a million documents on your laptop? Explain why or why not.
        - Ans: No, tokenization has no waiting involved. The optimal solution involves true parallel processing by using multiple cores. 
    - QA4: The calls finish in random order. How does gather still return results in input order, and why is that useful?
        - Ans: gather allocates the output of each call a fixed space, the space is ordered to match the calling order. Each call output is stored back in the assigned space and once all outputs or calls have ended their result is returned. It helps us track call vise behaviour and understand how each call reacted.

- ### Session 1.3 ###

    - QA1: A semaphore of 10 is in place, yet the provider still says you sent too many requests per minute. How is that possible?
        - Ans: Semaphore does not help with limiting the rate of calls per minute, it's main job is te regulate the number of concurrent requests.
        A semaphore with 10 will make sure no more than 10 requests run concurrently. Example: Imagine the limit per min is 20 but each call only takes 0.1 sec to complete, the semaphore will make sure no more than 10 calls run concurrently but it is possible to exhaust the rate limit by making multiple calls of batch size 10.
    - QA2: In gather without return_exceptions=True, one call raises. What happens to your results and to the other calls?
        - Ans: Without return_exception=True, the default state is False which rasises an exception on failure for the failed task however other tasks continue but nothing is stored and the results are not available.
    - QA3: Why does in_flight return to 0 after a timeout? What would happen in a long-running service if it did not?
        - Ans: A timeout cancels the task so in_flight returns to 0, we used a try/finally block around in_flight which makes the program robust. Event after an exception or abrupt cancelation the finally block is executed which decreses in_flight by 1. If in_flight is not reduced it will create a false count where no process is runnig but our count indicates otherwise this could lead to infinite starvation is max_limit is set.
    - QA4: Give one situation where you would use as_completed instead of gather, and say why.
        - Ans: In case the order of completion matter's as complete gives us the first completed process. Imagine we are building a loading bar or showing what processes are done, in this as complete will help us get the results of processes done and wait for the ones still running. gather on the other hand returns the same order the way tasks were called. 

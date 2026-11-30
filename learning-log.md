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
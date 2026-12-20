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

- ### Session 1.4 ###

    - QA1: Why should a client never retry a 400 or a 401? What does each one mean?
        - Ans: 400 or 401 are typically associated with a bad request or unauthorized entry, meaning the request sent either has an issue or the user is not authorized to make the request. A retry won't change the result, the request or authorization needs to change. 400 is a bad request, 401 is unauthorized access.

    - QA2: 1,000 clients hit a 503 at the same moment and retry after exactly 1 s. What happens, and how does jitter change it?
        - Ans: In the case above the 1000 client will retry the request again at the same time, a retry storm. They will end up facing the same issue over again. A jitter adds randomness to delay times so all clients don't wake up at the same time, this spreads spawining time and helps resolve requests.

    - QA3: Why does call_with_retry take fn instead of a coroutine? What error do you get if you pass llm.complete("hi") and the first attempt fails?
        -Ans: A function is callable that can be called multiple times, a coroutine cal only be awaited once. The call_with_retry take in a fn() that creates a new coroutine each time it is called. llm.complete("hi") is a coroutine, upon failure an if the coroutine is awaited a seccond time "Runtime Error" will be raised, "cannot reuse alredy awaited coroutine". A TypeError will be raised on passing a coroutine as a callable function.

    - QA4: Name one action an AI agent might take that must not be retried blindly after a timeout. What could go wrong, and how would you make it safe?
        - Ans: In case of timeouts there is no confirmation whether an action or request was completed. An AI Agent might force a retry blindly and actions such as payments or messages might get retried. To avoid duplicate requests I would use an Idempotency key, a uniques ID tied to the request, everytime the request is retried so the server knows its a duplicate if that key exists and confirms it get's executed only once. Other ways include a confirmation check, an agent can request a confirmation or human intervention a human can approve the next step.

- ### Session 1.5 ###

    - QA1: Why does it matter, in money and in speed, that invalid requests are rejected before the LLM is called?
        - Ans: Depending on the nature of the invalid request, if it reaches the LLM, the LLM will try to process it. The response returned would be useless regardless of what it is. Asking LLM to process an input takes time and tokens (money), if we can garuntee that LLM only processes valid inputs we save both. Rejecting an input dereministically without involving an LLM saves time and money ny ensuring all calls valid.
    - QA2: What does the LLMClient Protocol promise? Why does FakeLLM satisfy it without inheriting from it, and how do Depends and dependency_overrides use that to test the route without an API key?
        - Ans: LLMClient promises an async function complete that returns a LLMResult. Since FakeLLM has a function complete that also returns an LLMResult the protocol is followed, a class does not have to inherit from a Protocol class to qualify, it has to fit the protocol. Depends makes sure that FastApi calls get_llm which passes a RealLLM as an argument which also fits the LLMClient protocol. Because our function is designed to accept LLMClient protocol any argument that qualifies (RealLLM or FakeLLM) can be passed. In test dependency_overrides help us change the RealLLM to a Fake on for testing purpose so that we can test functions without an API key .
    - QA3: Your route returns an object with an extra field api_key_used. What does response_model do with it, and why is that useful?
        - Ans: A response model enforces the model defined by the user, if any extra keys are found they are muted. The response_model also verifies all internal fields obey the type.
    - QA4: Why is a bad model reply a 502, rather than a 500 or a 422?
        - Ans: A 422 is reserved for unpprocessable content and 500 for internal server error. A bad Model is neither it means the problem is upstream in the LLM and might resolve on a retry, it is to do with the response returned by the model.

- ### Session 1.6 ###

    - QA1: The provider rate limits your service. Why return 503 and not 429 to your caller? What would a well-built client do differently with each?
        - Ans: 4xx usually mean the request needs modification and a rate limit is imposed by the server for calling too many times. A 503 with retry header helps the sender know that the request has no issue and the server recommends waiting. A 429 means too much is being sent.

    - QA2: Why must a 401 from the provider become a 500 for your caller, and who should be alerted?
        - Ans: A 401 is auth error or api-key issue the caller can't do anything about it, the developer team should be alerted.

    - QA3: Give two concrete risks of putting exception messages in error responses.
        - Ans: It could leak stack traces or keys or exception names. It makes the system vulnerable to both Security risk and Privacy, error from the server could contain private information like the data sent or contain api-keys.

    - QA4: A user reports "it failed at about 3 pm". How does a request ID change how you investigate?
        - Ans: We can trace exactly which request failed and what was sent. There could be an n number of requests sent at 3 pm, and id helps you target the exact issue.

- ### Session 1.7 ###

    - QA1: You have a semaphore of 10. Why do you still need a token bucket? Give numbers.
        - Ans: The semaphore makes sure the concurrency limit is followed (at most 10 calls running at the same time), whereas the token bucket makes sure the rate limit is obeyed (at most 50 calls started per minute). Each tool does one job. With 10 calls at once and about 1 s per call, the semaphore alone allows 10 requests every second, which is 600 requests every minute. With a rate limit of 50 per minute, a system without a token bucket will violate the rate limit by 12 times.

    - QA2: Why does test_long_run_rate end near 2,388 s rather than exactly 2,400 s?
        - Ans: The first 10 requests are essentially free because the bucket starts full, with capacity = 10 tokens (this test uses only the bucket, so concurrency plays no part). The other 1990 have to wait 1.2 s each (60 s / 50 per minute), so the total is 10 x 0 + 1990 x 1.2 = 2388 s.

    - QA3: Why might a bucket set to exactly the provider's limit still get 429 errors? What two settings fix it?
        - Ans: After a quiet time the bucket refills to its capacity, so a burst can send that many requests at once on top of the steady rate. If there is no margin, a 60 second window can then hold more than the permitted requests. Two settings fix it: (1) set the rate a little below the provider's limit, for example 48 per minute against a limit of 50, to leave a safety margin; (2) keep the capacity small, for example 1, so a quiet spell cannot build up a big burst. test_burst_limited_with_margin uses exactly these two settings and stays under 50.

    - QA4: Providers also limit tokens per minute. How would you change acquire to handle that? What would you pass in?
        - Ans: Use a second bucket counted in LLM tokens instead of requests, with its rate set to the provider's tokens-per-minute limit. Note: the current bucket's tokens are permits for requests, not LLM input tokens. Change acquire to take a cost, acquire(cost: float = 1), and wait until cost tokens are available instead of always 1. What you pass in is an estimate of the request's token count made before the call: the prompt's tokens (counted with a tokenizer) plus the most output tokens allowed. Each call then does await requests_bucket.acquire() and await tokens_bucket.acquire(estimated_tokens). The token bucket's capacity must be at least as big as the largest single request, or that request would wait forever.

- ### Session 1.8 ###

    - QA1: Explain "idempotent" in your own words, using save_success as the example.
        - Ans: A task or a functionality is "idempotent" if doing it multiple times for the same instant leaves the same outcome after doing it only ones. If a request that creates a Table "Name" is called twice with same name and only one table with "name" exists the request is idempotent.

    - QA2: The job crashes after the LLM returned row 812 but before it was saved. What happens to row 812 on the next run, and what does it cost?
        - Ans: On the next run the row is 812 is sent to the LLM again as it was never saved, the cost is an extra call and the tokens and latency associated with it.

    - QA3: Why use a TaskGroup here instead of gather(return_exceptions=True)?
        - Ans: gather exception true runs all tasks concurrently and on failure of one the others are still executed, we want to stop the moment we hit an error. TaskGroup raises the error on encounter and stops all tasks. The LLM errors are recorded in failure so the ones that stop TaskGroup are the ones that need a rewrite.

    - QA4: One row fails on every run because its text breaks the model. How does storing attempts help, and what rule would you add? 
        - Ans: Attempts help us identify repeated breakdown and isolate rows that are problematic and need to be handled. To avoid endless attempts we can cap the number of attempts and for text specifically we can enforce a check that rejects input that does not fit model requirements flagging an issue before anything is atempted.
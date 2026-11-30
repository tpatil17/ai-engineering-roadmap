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
        - Ans: Ruff check helps you find bugs where as ruff format --check makes sure a defined code format is followed.
    - QA4: Why commit uv.lock to the repo? Describe a problem it prevents.
        - Ans: uv.lock contains the versions required for the repo to run, it is only to be editted by uv although the file
        itself is human readable. This allows uv to maintain a set of requirements allowing other computers to work on the 
        same set up as the developer.

- ### Session 1.2 ###



# ai-engineering-roadmap #

## Module 1 ##

- ### Results for concurrent vs sequential LLM call simulation ###

20 calls to `FakeLLM(latency=(0.2, 1.5), seed=1)`, run with `python -m m01_python.ex1_gather`.

| Run | Time Seq (s) | Time Conc (s) | Speedup |
| :--- | :--- | :--- | :--- |
| 1 | 18.73 | 1.43 | 13.1x |
| 2 | 18.73 | 1.43 | 13.1x |
| 3 | 18.73 | 1.43 | 13.1x |

The runs match because the seed fixes every simulated delay. Sequential time is the sum of the 20 delays; concurrent time is about the slowest single delay.

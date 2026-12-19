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

- ## JSON returned by summarize end point ##

The request sent: 
'''
curl -X 'POST' \
  'http://127.0.0.1:8000/summarize' \
  -H 'accept: */*' \
  -H 'Content-Type: application/json' \
  -d '{
  "text": "D-Day, which took place on June 6, 1944, was the massive Allied invasion of Normandy, France, that turned the tide of World War II in Europe. Code-named Operation Overlord, this historic operation brought together American, British, Canadian, and other Allied forces to storm the heavily fortified beaches of Nazi-occupied France. It required years of meticulous planning, thousands of ships and airplanes, and immense bravery from the soldiers involved. By successfully breaking through Adolf Hitler s Atlantic Wall, the Allies established a crucial foothold in Western Europe that ultimately led to the defeat of Nazi Germany.\n\nThe execution of the beach landings was a brutal and terrifying test of courage for the Allied troops. Soldiers faced heavy gunfire, landmines, and intense artillery bombardment as they waded through the water toward the five designated landing zones: Utah, Omaha, Gold, Juno, and Sword. Omaha Beach was the site of the fiercest resistance, where American soldiers suffered thousands of casualties in the opening hours alone. Despite the chaotic conditions, unexpected obstacles, and heavy losses, the troops pushed forward, scaled the bluffs, and secured the beachheads. Their relentless determination secured the operational base needed to land more troops, vehicles, and supplies.\n\nIn conclusion, D-Day stands as one of the most significant and defining moments of World War II. The success of the invasion dealt a devastating blow to the German military and marked the beginning of the end for the Nazi regime. It opened up a critical second front in Europe, relieving pressure on the Soviet Union and paving the way for the liberation of Paris just a few months later. Today, D-Day is remembered as a triumph of Allied cooperation and a lasting symbol of the immense sacrifices made to restore freedom to Europe.",
  "max_words": 50,
  "style": "paragraph"
}'
'''

Response:
'''
{"summary":"D-Day, on June 6, 1944, was a pivotal Allied invasion of Normandy that marked a turning point in WWII. Despite brutal resistance, heavy casualties, and intense preparations, American, British, and Canadian forces successfully breached Hitler's Atlantic Wall, enabling a crucial foothold in Western Europe that contributed to Germany's defeat and Europe's liberation.","word_count":52,"model":"gpt-4o-mini","input_tokens":379,"output_tokens":71,"latency_ms":2475}
'''

## Rate limit math

Job: 2,000 rows, a limit of 50 requests a minute, 10 calls at a time, about 1 s per call.

| Limit | Most requests a minute it allows | How you got it |
| --- | --- | --- |
| Rate limit | 50 | given |
| Concurrency | 600 | 10 slots × (60 s ÷ 1 s per call) |
| **Binding limit** | 50 | the smaller of the two |

Minimum run time = 2,000 ÷ 50 = 40 minutes.

The test measured about 2,388 s rather than exactly 2,400 s because first 10 free the 1990 at 1.2s each.

## Crash and resume (session 1.8)

Job: 2,000 prompts, `FakeLLM(latency=(0.2, 1.5))`, 50 calls at once, results saved to `results.db` as each one finishes.

Command: `uv run python -m m01_python.ex7_resumable_job`

### Run 1: interrupted with Ctrl+C

```text
100 rows finished this run
200 rows finished this run
300 rows finished this run
400 rows finished this run
500 rows finished this run
```

### Run 2: same command, resumed

```text
100 rows finished this run
200 rows finished this run
300 rows finished this run
400 rows finished this run
500 rows finished this run
600 rows finished this run
700 rows finished this run
800 rows finished this run
900 rows finished this run
1000 rows finished this run
1100 rows finished this run
1200 rows finished this run
1300 rows finished this run
1400 rows finished this run
this run: {'skipped': 547, 'success': 1453, 'failed': 0}
store totals: {'ok': 2000}
```

### Summary

| | Run 1 (interrupted) | Run 2 (resumed) |
| --- | --- | --- |
| Rows skipped | 0 | 547 |
| Rows succeeded this run | 547 | 1,453 |
| Rows failed this run | 0 | 0 |
| Store total `ok` after the run | 547 | 2,000 |

Rows done in both runs combined: 2,000 of 2,000. Run 2 skipped exactly the 547 rows run 1 had saved, so no saved work was repeated. Up to 50 calls (the concurrency) were in flight when Ctrl+C was pressed; they were never saved, so run 2 sent them again.
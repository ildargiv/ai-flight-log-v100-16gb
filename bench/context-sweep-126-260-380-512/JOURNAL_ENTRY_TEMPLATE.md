# Journal entry template (fill after runs)

Suggested file: `journal/entries/006.md` (adjust number/date if needed)

```md
## №006 · YYYY-MM-DD · engine X.Y.Z-cuda12 · Context sweep needle 126k/260k/380k/512k (V100 16GB)

Железо: Tesla V100-SXM2-16GB, 90 GB RAM host, driver .... Модель: `qwen3.8-flash-next-iq3_s` (IQ3_S, Qwen3.8-Flash-Next), Strata engine ..., drafter DFlash2, `--kv int8 --kv-resident 32768 --expert-cache auto --prefill auto --vision`.

Цель: needle-in-a-haystack (`tools/needle_bench.py`, depths 10/50/90) на запрошенных точках контекста 126k / 260k / 380k / 512k. Для каждой точки сервер перезапускался с соответствующим `--max-context` (отдельные прогоны). 380k/512k — выше обученного/нативного диапазона (ожидается экспериментальный rope scaling; качество может деградировать).

| Точка | `--max-context` | depth | found | prompt_tokens | reused | read | prefill tok/s (engine) | wall s | decode hit rate | примечание |
|---|---:|---:|:---:|---:|---:|---:|---:|---:|---:|---|
| 126k | 131072 | 10% |  |  |  |  |  |  |  |  |
| 126k | 131072 | 50% |  |  |  |  |  |  |  |  |
| 126k | 131072 | 90% |  |  |  |  |  |  |  |  |
| 260k | 262144 | 10% |  |  |  |  |  |  |  |  |
| 260k | 262144 | 50% |  |  |  |  |  |  |  |  |
| 260k | 262144 | 90% |  |  |  |  |  |  |  |  |
| 380k | 393216 | 10% |  |  |  |  |  |  |  | rope scaling (exp) |
| 380k | 393216 | 50% |  |  |  |  |  |  |  |  |
| 380k | 393216 | 90% |  |  |  |  |  |  |  |  |
| 512k | 524288 | 10% |  |  |  |  |  |  |  | rope scaling (exp) |
| 512k | 524288 | 50% |  |  |  |  |  |  |  |  |
| 512k | 524288 | 90% |  |  |  |  |  |  |  |  |

Артефакты: `bench/context-sweep-126-260-380-512/results/*.json`, `bench/context-sweep-126-260-380-512/logs/*`, engine excerpts в `logs/strata-needle-ctx-sweep-YYYY-MM-DD.txt`.

Наблюдения:
- ...

Вывод:
- ...
```

After publishing, also update `journal/README.md`, `journal/feed.jsonl`, and root `README.md` as needed.

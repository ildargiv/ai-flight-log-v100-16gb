# Flight log / Бортовой журнал

Index of dated entries. Language policy: root README is EN-first with a RU summary; entries are
written in the operator's language with an EN one-liner here. Append-only — corrections are new
entries, see [`../RULES.md`](../RULES.md).

Machine feed: [`feed.jsonl`](feed.jsonl). Raw runs: [`../results/`](../results/).

| № | Date | Engine | Class | EN one-liner | RU |
| --- | --- | --- | --- | --- | --- |
| [001](entries/001.md) | 2026-11-18 | 0.1.59-cuda12 | hardware/success | 16 GB card in the 32 GB chassis: PCIe 3.0 x16 confirmed, ECC 0 errors, 300 W, driver 580.178.04; first launch at 262,144 context with a 4,435-slot expert cache | карта встала без сюрпризов: x16, ECC чистая, 300 Вт, первый запуск на 262K |
| [002](entries/002.md) | 2026-11-18 | 0.1.59-cuda12 | tuning/neutral | quick auto-tune: "your current settings are already the fastest" — nothing changed, preset `iq3_s-262k-v100` saved; prefill ~1.4–1.6K tok/s on a 95.9K-token prompt, expert hit rate 97.7–99.1% | автотюнинг: дефолты уже оптимальны, пресет сохранён; hit rate 97.7–99.1% |
| [003](entries/003.md) | 2026-11-18 | 0.1.59 → 0.1.60 | engine/success + config/failure | update to engine 0.1.60 + control 0.1.61 passed its own test-start; expert cache 4,435 → 4,497 slots (+1.4%); old engines removed; tune preset ≠ `launch --preset` | обновление прошло, кэш +1.4%; пресет тюнинга не равен launch-пресету |
| [004](entries/004.md) | 2026-11-18 | 0.1.60-cuda12 | bench/success + harness/failure | needle 250k/260k × 10/50/90: 6/6 FOUND; anchor (250k, 10%, 0 reused) 200,852 tokens @ 1,086 tok/s, hit rate 94–99% at 4,497 slots — "full cache" holds; 260k/10% arm had 16,738 reused tokens | needle 6/6: на ~201k/207k recall есть, кэш держит 94–99%; один рукав не чисто fresh |
| [005](entries/005.md) | 2026-11-18 | 0.1.60 vs llama-dspine@d493f84 | bench/neutral + harness/failure | client A/B on identical prompts: Strata 410/870/1,213 tok/s prefill, 91/89/95 tok/s decode; llama-dspine A (sm_70 build, untuned: `-ncmoe 48 --moe-cache-mib 6000`, q8_0 KV) 113/142/137 and 19/19/19 — ~5–9× behind, config not swept | A/B: Strata в 5–9× быстрее нетюнингованного llama-dspine на тех же GGUF |
| [006](entries/006.md) | 2026-11-27 | 0.1.69-cuda12 | bench/success + config/experimental | needle 126k/260k/380k/512k × 10/50/90: 12/12 FOUND; servers at 262,144 / 393,216 / 524,288 load with yarn rope; actual prompts 104,634 / 207,458 / 308,185 / 420,288 tokens; prefill 1,183–1,583 tok/s, 512k wall ~330 s; ~681 MiB VRAM free at 512k | 12/12: выше 260k контекст поднимается (308k/420k фактических), но 384k/512k — экспериментальный режим, дефолт остаётся 262K |
| [007](entries/007.md) | 2026-12-02 | Lapilli v0.8.0-v100.1 (sm_70) | bench/success + env failure | Inkling 2 Mini NVFP4-DQ8 on 16 GB: 10×2 auto-check quality battery 20/20 pass (greedy, seed 1, reasoning off); 17.1 GiB weights (6.1 VRAM + 11.0 RAM) | Inkling 2 Mini на 16 GB: quality-батарея 20/20, thinking выключен; короткий санити-чек, не полная оценка |
| [008](entries/008.md) | 2026-12-02 | Lapilli v0.8.0-v100.1 (sm_70) | bench/failure (engine stall) | Inkling 2 Mini ctx ladder 262k/384k: servers load but long needle prefill stalls (~713-715s, 0 layers served, no OOM/disk wait), 262k 3/3 HTTP 503, 384k incomplete; 512k+ not run | лесенка контекста остановлена: длинный prefill стабильно стопорится, max ctx не подтверждён |

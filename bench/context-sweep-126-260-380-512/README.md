# Context sweep: 126k / 260k / 380k / 512k (needle)

Prepared: 2026-11-18  
Card/logbook: `ai-flight-log-v100-16gb` (Tesla V100-SXM2-16GB, PCIe host context in this machine, driver 580.178.04)  
Model: `qwen3.8-flash-next-iq3_s` (Qwen3.8-Flash-Next IQ3_S, GSQ-RCO, Strata pack `iq3_s`)  
Engine stack at prep time: Strata engine `0.1.60-linux-x86_64-cuda-cuda12`, control/runtime `0.1.61`, DFlash2 drafter `qwen3.8-flash-next-dflash2.q4_0-selq4.pack`

## Goal

Measure needle-in-a-haystack recall and basic timing at four requested context points:

| Label | Needle length arg | Server `--max-context` | Status vs model context |
|---:|---:|---:|---|
| 126k | `126k` | `131072` (128k) | in-range / easy baseline |
| 260k | `260k` | `262144` | at native/max configured context |
| 380k | `380k` | `393216` (384k) | **experimental** (>256k trained, >262144 native GGUF); rope scaling expected |
| 512k | `512k` | `524288` (512k) | **highly experimental**; rope scaling expected |

Test method: stock `tools/needle_bench.py` from Strata terminal (`~/.local/share/strata/terminal/0.1.56/tools/needle_bench.py`), depths `10,50,90`, `--out <json>` per point.

## Why separate runs are required

- `needle_bench.py` queries `/metrics` and skips a length if `target_tokens*0.98 + 200 > server max_context`.
- Therefore 380k/512k cannot be tested on the current 262k server; each point above 260k needs a restart with larger `--max-context`.
- On this host there is a single V100 16GB (`~521 MiB` free while current server is loaded). **Do not run two engines at once.**
- Restarting Strata on port 8080 will interrupt any client currently using it (including an active OpenCode session bound to `http://127.0.0.1:8080/v1`).

## Pre-flight checks

```bash
nvidia-smi
free -h
curl -s http://127.0.0.1:8080/v1/models
pgrep -af 'strata|8080'
```

Record:
- engine version / exact launch args
- `n_ctx` from `/v1/models`
- free VRAM/RAM before and during run
- whether server was started clean (important for `reused` tokens / prefix-cache contamination in needle)

## Server launch per point

Baseline launch shape (from current working 262k run, 2026-11-18) — adjust only context-related values:

```bash
/home/linux1/.local/share/strata/components/engine/0.1.60-linux-x86_64-cuda-cuda12/strata --serve \
  --pack /home/linux1/packs/iq3_s \
  --native /home/linux1/models/strata/Qwen3.8-Flash-Next-GSQ-RCO-IQ3_S/Qwen3.8-Flash-Next-GSQ-RCO-IQ3_S-00001-of-00002.gguf \
  --ple-gguf /home/linux1/models/strata/Qwen3.8-Flash-Next-GSQ-RCO-IQ3_S/Qwen3.8-Flash-Next-GSQ-RCO-IQ3_S-00002-of-00002.gguf \
  --expert-profile /home/linux1/.local/share/strata/components/control/0.1.57/data/expert-profile.bin \
  --expert-cache auto \
  --prefill auto \
  --max-context <CTX> \
  --kv int8 \
  --kv-resident 32768 \
  --vision \
  --draft dflash2 \
  --draft-model /home/linux1/dflash2/qwen3.8-flash-next-dflash2.q4_0-selq4.pack \
  --draft-fallback none \
  --mtp-draft-vocab /home/linux1/.local/share/strata/components/control/0.1.61/data/draft_vocab_cyrillic.bin \
  --spec 6 \
  --draft-conf 0.7
```

Context values:
- 126k point: `<CTX>=131072`
- 260k point: `<CTX>=262144`
- 380k point: `<CTX>=393216`
- 512k point: `<CTX>=524288`

Alternative (guided/managed): use `strata launch --model-path ... --model IQ3_S --context <128k|256k|384k|512k> ...` with flags matching this setup, but verify resulting args/drafter/vocab match intended comparison. Strata `--plan` for 384k/512k warns:
> `384K/512K is more than the model was trained on (256K). Setup adds rope scaling for it (experimental); answers may get less reliable.`

### Fallbacks if startup/memory fails
- Try `--kv q4_0` (smaller KV, possible quality/speed tradeoff) — **not directly comparable** to int8 baseline, record separately.
- Keep `--kv-resident 32768` (resident VRAM window is fixed vs max context in streaming mode; max context mainly grows pinned RAM KV).
- Ensure enough RAM headroom; current 262k run uses large RSS (PLE table + expert arena + caches).

## Needle run commands

Use a clean server state per point when possible (restart engine) so first arm has `0 reused` prompt tokens.

```bash
TS=$(date -u +%Y-%m-%dT%H%M%SZ)
BENCH=~/.local/share/strata/terminal/0.1.56/tools/needle_bench.py
OUTDIR="ai-flight-log-v100-16gb/bench/context-sweep-126-260-380-512/results"

# example: 126k point
python3 "$BENCH" \
  --url http://127.0.0.1:8080 \
  --lengths 126k \
  --depths 10,50,90 \
  --timeout 3600 \
  --out "$OUTDIR/needle-126k-${TS}.json" \
  | tee "ai-flight-log-v100-16gb/bench/context-sweep-126-260-380-512/logs/needle-126k-${TS}.log"
```

Repeat for `--lengths 260k`, `380k`, `512k` against servers started with matching `--max-context`.
For 380k/512k consider `--timeout 7200` (prefill/read time may grow).

## Results (actual, 2026-11-27)

All four points completed on engine `0.1.69-cuda12` (control 0.1.70), **12/12 FOUND**:

| Point | Server `--max-context` | Actual prompt tokens | Found | Prefill tok/s | Wall s | Server note |
|---|---:|---:|---:|---:|---:|---|
| 126k | 262,144 | 104,634 | 3/3 | 1,506–1,583 | 43–67 | same 262k server |
| 260k | 262,144 | 207,458 | 3/3 | 1,271–1,392 | 100–150 | same 262k server |
| 380k | 393,216 | 308,185 | 3/3 | 1,257–1,380 | 224–226 | yarn 1.5, spec 4 |
| 512k | 524,288 | 420,288 | 3/3 | 1,183–1,276 | 328–337 | yarn 2.0, spec 4 |

Labels are nominal: the bench assumes 3.2 chars/token, this haystack tokenizes at ~3.86, so actual
prompts are ~78–80% of the label. The "512k" run is 420,288 actual tokens, not 524,288. The 380k/512k
launcher used the default spec 4 drafter, not the spec 6 setup of the 262k server, so their decode
speed is not directly comparable. Full table and caveats: [`../../journal/entries/006.md`](../../journal/entries/006.md).

After the sweep the server was restored to `--max-context 262144`.

## Data to capture alongside JSON

For each point save:
- `results/needle-<label>-<ts>.json` (script output)
- `logs/needle-<label>-<ts>.log` (stdout)
- relevant engine log excerpt with lines: `engine started`, `max-context`, `KV streaming`, `expert cache ... slots`, per-request `strata serve: prompt ... reused/read ... tok/s`, `decode expert cache hit rate`
- `curl -s http://127.0.0.1:8080/v1/models`
- `nvidia-smi --query-gpu=memory.used,memory.free,utilization.gpu --format=csv,noheader`

Important caveat (seen in prior runs): later arms in one process may show large `reused` prompt tokens due to conversation/prefix reuse/checkpoint behavior; anchor comparisons should prefer arms with `0 reused` or explicitly document reuse.

## Interpretation notes

- `needle_bench.py` labels are target lengths; actual prompt tokens are tokenizer/server-reported and may be much lower than label in chars-per-token terms (e.g. previous 260k label produced ~207k prompt tokens on this repo haystack).
- `260k`/`380k`/`512k` labels at 0.98 factor imply very large target token budgets; ensure generated prompt + answer fits context.
- 380k/512k are **quality experiments** (rope scaling), not apples-to-apples with native 262k behavior.

## Publishing results to this flight-log repo (GitHub)

Repo: `https://github.com/ildargiv/ai-flight-log-v100-16gb.git` (`master`)

Suggested publication steps after runs complete:

1. Copy/symlink final JSON and key log excerpts into canonical locations:
   - `results/needle-v100-16gb-ctx-sweep-2026-11-xx.json` (or one file per point)
   - `logs/strata-needle-ctx-sweep-2026-11-xx.txt`
2. Add a journal entry, e.g. `journal/entries/006.md`, summarizing setup, per-point table (found, prompt_tokens, reused/read, prefill tok/s, hit rate, wall time), anomalies, and conclusions.
3. Update indexes if maintained:
   - `journal/README.md`
   - `journal/feed.jsonl`
   - root `README.md` (latest/summary section) if appropriate
4. Commit and push:

```bash
cd /home/linux1/Документы/Проект\ по\ умолчанию/ai-flight-log-v100-16gb
git add bench/context-sweep-126-260-380-512 journal/entries/006.md journal/README.md journal/feed.jsonl results/*ctx-sweep* logs/*ctx-sweep* README.md
git commit -m "journal: context sweep needle 126k/260k/380k/512k on V100 16GB"
git push origin master
```

Adjust file list/message to actual artifacts produced.

## Prepared artifacts in this folder

- `configs/126k.json`, `configs/260k.json`, `configs/380k.json`, `configs/512k.json` — point metadata/intent
- `results/` — place raw per-run JSON outputs here
- `logs/` — place per-run console/engine excerpts here
- `README.md` — this plan

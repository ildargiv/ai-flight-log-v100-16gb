# Flight-log rules

English-only. Append-only measurement log. These rules keep entries comparable and honest. The
machine-readable schema in rule 7 must match `journal/feed.jsonl`. See `TEMPLATE.md` for the entry
shape and `GLOSSARY.md` for terminology.

1. **Append-only.** Entries are never edited retroactively. If a number was wrong, add a new
   **correction** entry (`kind: correction`, title `Correction to No. NNN`). The old entry stays
   as-is: the value of a flight log is seeing *what was known, and when*. Language normalization
   to English does not change measured numbers. (See entries 007 + 010 for a worked correction.)
   **Append-only concerns facts, not byte-identity.** This improved **English rendering** translates,
   reformats, fixes stale metadata, and normalizes schema **without changing any measured number**;
   original-language originals remain in version control; raw `logs/`, `results/`, `configs/` are
   untouched; corrections still require new `correction` entries. (The upstream repo itself restores
   structure in place + adds a correction — entries 007 + 010.)
2. **Failure is a first-class entry, same rank as success.** Every failed/aborted measurement
   requires two fields: **how to recognize it** (signal / log line / anomalous number) and
   **what to do instead** (fix / workaround). Otherwise it is a complaint, not data. Never invent
   data; write `not measured`.
3. **Failure class** — one of: `hardware` / `driver` / `engine` / `config` / `operator` (my own
   action error) / `harness` (measurement error). `operator` = the human ran it wrong; `harness`
   = the measuring tool was wrong; `engine` = the inference engine; `hardware` = the card/host;
   `driver` = GPU driver; `config` = wrong settings. Classifying failures shows where the system
   breaks most often. (An entry may also carry topic `class` tags — see rule 7; failure class is
   separate.)
4. **Anchor.** One comparison line, re-measured at every stable engine release:
   **V100 SXM2-16GB + Qwen3.8-Flash-Next IQ3_S + 262,144 context + `--kv int8` + engine defaults
   + `STRATA_ROUTE_PRIOR=1.5`.** Experimental branches (other models / quantizations / toggles /
   engines) are separate, **non-anchor** entries and do not move the anchor. Comparisons with the
   32 GB card link to [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100);
   never merge the two series in one table.
5. **Noise.** Decode without **n=4 repeats on an idle server** is an observation, not a conclusion.
   Differences **< 3 tok/s** are recorded as **"within noise"**. Runs under agent traffic are
   tagged **`under-traffic`**.
6. **Two number classes are never mixed.** **`engine`** = engine timings (`strata bench run`,
   log line `prompt … = … reused + … read`, llama.cpp perf counters); **`client`** = harness
   measurements over HTTP (`tools/ab_bench.py`: **TTFT** + total time + tok/s). `client` prefill
   is lower because it includes TTFT and network/queue overhead. Tables always state the class.
7. **Machine-readable part.** Every entry is duplicated as one line in `journal/feed.jsonl`.
   Fields:
   - `id` (string, `"NNN"`, append-only, no renumbering),
   - `date` (ISO `YYYY-MM-DD`),
   - `kind` ∈ **`success` | `failure` | `neutral` | `mixed` | `correction`**,
   - `class` (array of topic tags, e.g. `hardware`, `driver`, `engine`, `config`, `operator`,
     `harness`, `bench`, `tuning`, `probe`, `ops`, `lapilli`, `inkling2`, `non-anchor`; distinct
     from the failure class in rule 3),
   - `anchor` (boolean; `true` only for the anchor line; default `false`),
   - `hardware`, `engine` (string or object),
   - `summary` (one line),
   - `numbers` (object; `{}` if none; **no new numbers here that aren't in the entry**),
   - `links` (array of repo-relative paths and/or URLs).
   Failure `kind` entries also carry `failure_class`. (Feed lines are append-only too.)
8. **Links to raw.** `results/` = JSON per protocol + raw A/B runs; `logs/` = raw engine log
   excerpts; `configs/` = launch configs. **No secrets** are published. Original-language fragments
   are preserved verbatim; measured numbers are authoritative. **Note:** the original rule says
   logs are "anonymized (no host/IP/user paths)"; in practice the upstream repo's raw
   `logs/`/`results/` retain original host paths such as `/home/linux1/...`, `127.0.0.1`, and host
   alias `linux1`, and `configs/` keep original absolute paths. This English rendering does not add
   secrets, does not change measured numbers, removes incidental IPs from narrative (e.g. entry
   006), and documents this discrepancy rather than claiming full anonymization. Non-anchor raw
   evidence may live in a fork (e.g. `ildargiv/lapilli-v100`).
9. **Publish only after raw.** No run file → no entry. Nothing is published without evidence.
10. **English, standardized data.** Entries, rules, template, index, and feed are English (US).
    Units are explicit (`MiB`/`GiB`, `MHz`, `W`, `°C`, `tok/s`, `s`, `tokens`, `MiB/s`, `n=`).
    Numbers use standard form; no thousands ambiguity. Quoted engine output is verbatim (it may
    contain original-language text).

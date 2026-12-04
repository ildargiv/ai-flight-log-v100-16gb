# AI Flight Log — Tesla V100 SXM2 16 GB (Volta, sm_70): Qwen3.8-Flash-Next IQ3_S on Strata

> **An open, append-only flight log of LLM inference on a 16 GB NVIDIA Tesla V100.**
> Dated, measurement-first benchmarks of **Qwen3.8-Flash-Next IQ3_S** — a 78 GB Mixture-of-Experts
> model with 512 experts / 10 active per token that does **not** fit in 16 GB of VRAM — running on
> the **Strata** inference engine. Every number links to raw evidence. Failures are first-class
> entries. MIT licensed.

**Short answer:** a 16 GB Tesla V100 SXM2 (Volta, `sm_70`) runs Qwen3.8-Flash-Next IQ3_S at full
262,144-token context with no throughput penalty versus the 32 GB card — **16 GB does not cost
speed, it costs expert-cache size.** On Strata 0.1.60 the expert cache holds **4,497 slots / 8.58
GiB** (vs ~15,289 slots on a 32 GB card, ~3.4×); prefill and decode land in the same corridor.
Long-context recall is intact: needle test **6/6** at ~201k–207k tokens, expert hit rate **94–99%**.

- **What:** flight log, not a one-shot benchmark — dated entries, append-only, raw results + logs + configs.
- **Anchor line (comparable over time):** one Tesla V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · 262,144 context · `--kv int8` · engine defaults · `STRATA_ROUTE_PRIOR=1.5`.
- **Rules:** [`RULES.md`](RULES.md) · **Entry template:** [`TEMPLATE.md`](TEMPLATE.md) · **Terminology:** [`GLOSSARY.md`](GLOSSARY.md) · **FAQ:** [`FAQ.md`](FAQ.md)
- **Index + machine-readable feed:** [`journal/README.md`](journal/README.md) · [`journal/feed.jsonl`](journal/feed.jsonl)
- **Maintainer:** [ildargiv](https://github.com/ildargiv) (Ildar Gaisin) · **License:** [MIT](LICENSE)
- **Language:** English (US). Numbers are standardized; units are explicit. Original-language fragments in raw `logs/` are preserved verbatim as evidence.

**Last updated:** 2026-12-02 · **Last journal entry:** [013](journal/entries/013.md) (2026-11-23, ported 2026-12-02) · **Started:** 2026-11-18 · **Entries:** 13 · **Last correction:** [010](journal/entries/010.md) (2026-11-29)

---

## Table of contents

- [What this is](#what-this-is)
- [TL;DR — key findings](#tldr--key-findings)
- [Hardware and software](#hardware-and-software)
- [Model and configuration](#model-and-configuration)
- [Method](#method)
- [Anchor configuration](#anchor-configuration)
- [Results index](#results-index)
- [Headline result](#headline-result)
- [Fleet lineage](#fleet-lineage)
- [Repository layout](#repository-layout)
- [Frequently asked questions](#frequently-asked-questions)
- [Contributing / adding an entry](#contributing--adding-an-entry)
- [Machine-readable data](#machine-readable-data)
- [Citation](#citation)
- [License](#license)

---

## What this is

`ai-flight-log-v100-16gb` is a **measurement-first engineering journal** for running a large
**Mixture-of-Experts (MoE)** language model on a **single 16 GB consumer-class data-center GPU**
(the NVIDIA Tesla V100 SXM2 16 GB, Volta architecture, compute capability `sm_70`).

Most LLM inference guides assume the model fits in VRAM. Here it deliberately does not: a 78 GB
model is streamed from system RAM with a VRAM **expert cache**, and the interesting question is
*what changes when the card has half the VRAM and the model still does not fit?*

This repo answers that with a **flight log**: dated, append-only entries; a fixed anchor line for
comparability; two clearly separated classes of numbers; raw artifacts; and a machine-readable feed.
A **failed measurement is a first-class entry** with the same rank as a passing one.

It is **not** a marketing benchmark, a leaderboard, or a one-shot test. It is a running record of
what was tried, what worked, what failed, why, and how to reproduce it.

---

## TL;DR — key findings

1. **16 GB does not cost throughput; it costs cache.** On the anchor line, prefill and decode on a
   16 GB V100 sit in the same corridor as the 32 GB card (same HBM2 bandwidth); the expert cache is
   simply smaller (4,497 vs ~15,289 slots, ~3.4×). ([004](journal/entries/004.md), [sibling repo](https://github.com/ildargiv/ai-flight-log-v100)).
2. **A 78 GB model runs on 16 GB VRAM.** Qwen3.8-Flash-Next IQ3_S (78 GB, 2 shards, GGUF arch
   `qwen4exp`) streams from RAM; 16 GB VRAM is spent on expert cache + KV + attention weights +
   drafter. Full 262,144-token context works.
3. **Long context holds.** Needle test at 250k/260k tokens × 10/50/90% depth: **6/6 found**;
   expert hit rate **94–99%** at 4,497 slots. ([004](journal/entries/004.md)).
4. **Auto-tune finds nothing on 16 GB.** Strata quick auto-tune: *"your current settings are
   already the fastest"*; preset `iq3_s-262k-v100` saved. Room to tune is squeezed by cache size.
   ([002](journal/entries/002.md)).
5. **Engine updates are safe and small.** Strata 0.1.59 → 0.1.60 + control 0.1.61 via signed feed
   with test-start: expert cache **+1.4%** (4,435 → 4,497 slots), ~120 MiB less overhead.
   ([003](journal/entries/003.md)).
6. **Second engine line works on 16 GB.** Lapilli 0.4.0 `sm_70` (Basalt fork) runs the model;
   16 GB OOM root cause found and fixed with `--kv-resident 32768 --vram-reserve-mib 700`;
   cache 4,602 slots / 8.82 GiB; decode hit rate ~59–74% (vs Strata 97.7–99.1%). ([006](journal/entries/006.md), [007](journal/entries/007.md), [010](journal/entries/010.md)).
7. **A lighter second model fits.** Inkling-2-Mini UD-IQ3_XXS (~10.9 GiB) on Unsloth llama.cpp
   `sm_70` (PR #390): ~90 pp / ~35.8 tg t/s; max verified real-workload context **229,376** with
   q4_0 KV + `-ub 32`. ([008](journal/entries/008.md)).
8. **HBM overclocking is unsafe here.** FBR `v100-unlock` 877.5 → 1053 MHz gives +5.5% decode but
   caused **two uncorrectable ECC events**; restored to stock. **Not recommended.** ([009](journal/entries/009.md)).
9. **Two kinds of numbers are never mixed.** `engine` (engine's own timings) vs `client` (TTFT +
   tok/s measured over HTTP at the client). (see [Method](#method)).

---

## Hardware and software

| Component | Detail (as recorded) |
| --- | --- |
| **GPU** | NVIDIA **Tesla V100-SXM2-16GB**, GV100, **16,384 MiB** HBM2, SXM2→PCIe adapter. Compute capability **`sm_70`** (Volta). |
| **PCIe link** | **PCIe 3.0 x16** (`gen 3 / 16 lanes`, current = max, no downgrade). |
| **ECC** | Enabled, **0 errors** on the anchor line. (Entry 009's overclock test produced 2 uncorrectable ECC events; stock restores clean.) |
| **Power limit** | **300 W** (stock HBM 877.5 MHz). No video outputs (compute-only); desktop runs on the Ryzen iGPU. |
| **CPU** | AMD Ryzen 5 5600G (6c/12t, Cezanne iGPU, AVX2, no AVX-512). |
| **RAM** | 96 GiB nameplate (90.3 GiB by `meminfo`). Entries 001–008 record 96 GiB; **entry 009 records 74 GiB** (2026-11-28, *unverified hardware change*). |
| **Storage** | Samsung 980 500 GB NVMe (~102 GiB free at time of writing; ~99 GiB free after cleanup). |
| **OS** | Ubuntu 22.04.5, kernel 6.8.0-149-generic. |
| **Driver** | NVIDIA **580.178.04**. R580 is the **last branch with Volta**; `-open` kernel module is Turing+ only. |
| **CUDA** | 12.9 (engine `linux-x86_64-cuda-cuda12`; CUDA 13 builds are not for `sm_70`). |
| **Engine — Strata** | app **0.2.15**, control **0.1.61**, engine **0.1.60 `linux-x86_64-cuda-cuda12`** (build `09b603886925+cuda12.9`, `sm_60/61/70/75/80/86/89`, min driver 575.51), signed feed seq 127 stable. Previous engine **0.1.59** kept for rollback. |
| **Engine — Lapilli** | Lapilli **0.4.0 `sm_70`** (entries 006/007/010) **and v0.8.0-v100.1 `sm_70`** (entries 011/012; Inkling NVFP4-DQ8; CUDA 12.9 `sm_70` patches; Python `regex`); Basalt fork [`ildargiv/lapilli-v100`](https://github.com/ildargiv/lapilli-v100). Non-anchor. |
| **Engine — llama.cpp** | Unsloth fork, PR **#390** (`mtp-fixes`, `b1-8aa2f23`, CUDA `sm_70`) for `inkling2`. Non-anchor. |

> **Volta notes.** V100 is Volta (`sm_70`), **not** Turing/HBM2e/Ampere. Use driver R580 (not
> `-open`, not CUDA 13 engines). HBM2 bandwidth is identical to the 32 GB card; only capacity differs.

---

## Engines & models tested on this card (multi-engine + multi-model)

One card, **many engines, many models** — this flight log is not Strata-only and not one-model-only.
**"Newest" = latest version *recorded in this append-only log* (to 2026-12-02); it is not a claim
about external upstream releases.** Anything not measured is `not measured`; experimental branches
are `non-anchor`; no number is invented. Comparable numbers require the same **anchor** + **`n=4`
idle** + **number class** (`engine`/`client`); `engine` and `client` are never mixed.

| Engine (name, version, build) | Models tested on V100-SXM2-16GB | Key settings tested | Entry |
| --- | --- | --- | --- |
| **Strata** app 0.2.15 · control 0.1.61 · engine **0.1.60** `linux-x86_64-cuda-cuda12` (`09b603886925+cuda12.9`, `sm_60/61/70/75/80/86/89`, min 575.51) | **Qwen3.8-Flash-Next GSQ-RCO IQ3_S** (78 GB, GGUF `qwen4exp`, pack `iq3_s`, 512 MoE / 10 active, 262,144) | `--kv int8`, `--kv-resident 32768`, `--expert-cache auto`, `--max-context 262144`, DFlash2 `--spec 6 --draft-conf 0.7`, `STRATA_ROUTE_PRIOR=1.5`, engine defaults, `strata bench run standard-v1`, `standard-v1`, `--spec 4` (config), `--vision cpu`, 300 W, R580 580.178.04, CUDA 12.9 `sm_70`, PCIe 3.0 x16, ECC | 001–005 (anchor; 004 needle; 005 vs dspine) |
| **Strata** engine **0.1.59** `linux-x86_64-cuda-cuda12` | Qwen3.8-Flash-Next IQ3_S | same anchor; cache 4,435 / 8.46 GiB; pre-update baseline; rollback | 001–003 |
| **Lapilli** Basalt fork `ildargiv/lapilli-v100`, **0.4.0 `sm_70`** (entries 006/007/010; `ca6a56b8`/`@58c05f9c`; `CMAKE_CUDA_ARCHITECTURES=70`, `-DBASALT_MODELS=qwen4exp`) **and v0.8.0-v100.1 `sm_70`** (entries 011/012; `cf43393b`, CUDA 12.9 patches, `gcc-13`, `BASALT_CUDA_ARCH_A=70`, Python `regex`) | **Qwen3.8-Flash-Next UD-IQ3_XXS `.basalt`** (`jesdga/Qwen3.8-Flash-Next-Basalt`, 87.6 GB pack; entries 006/007); Qwen3.8-FN; **Inkling 2 Mini NVFP4-DQ8** (`jesdga/Inkling-2-Mini-Basalt`, ~19.7 GB; entries 011/012) | `--kv int8`, `--kv k8v4` (KV-quality tradeoff, ⊥ `--kv-resident`), `--kv-resident 32768`, `--max-context 262144`, `--mmap-experts`, `--resident-experts`, `--ram-reserve-mib 10240`, `--vram-reserve-mib 700` (stable) / `256`, `--expert-cache auto`, spec `--spec 8`/`6`/`0`, `--route-prior 1.0`, `--route-tail-skip 9`, `--adapt-every 1 --adapt-swaps 96`, API `qwen3.8-flash-next-iq3_s`; systemd `Restart=on-failure`; cache 4,602 / 8.82 GiB; `sm_70` kernel fallbacks | 006, 007, 010 + 011, 012 (no-anchor) |
| **llama.cpp** Unsloth fork **PR #390** `mtp-fixes` `b1-8aa2f23` CUDA `sm_70` | **Inkling-2-Mini UD-IQ3_XXS** (`unsloth/Inkling-2-Mini-GGUF`, IQ3_XXS 3.0625 bpw ~10.86 GiB, arch `inkling2`, native ctx 1,048,576) | `-ngl 999`, `-n 128`, `-s 1`, `--temp 0`, `-st`, `--simple-io`, KV `f16`/`q8_0`/`q4_0`, `-ub 32/64/128/256`, `--max-context`, max real ctx 229,376 (q4_0 `ub32`); `ninfer-3090` converter blocked; mainline llama.cpp `inkling2` unsupported | 008 (no-anchor) |
| **llama-dspine** (`Ajay9o9/llama.cpp` fork branch `dspine` `d493f84`, CUDA 12.9 `CMAKE_CUDA_ARCHITECTURES=70`, `sm_70`-only) | Qwen3.8-Flash-Next IQ3_S (78 GB) | `llama-server`, `-ngl 99`, `--n-cpu-moe 48`, `--moe-cache-mib 6000`, `-c 262144`, `-ctk/-ctv q8_0`, `-fa on`, `-np 1`, `--jinja`, `-t 8`; **untuned**; sweep needed (`--moe-cache-mib`, `--moe-cache-cpu-share`, `--n-cpu-moe`, KV `q4_0`, `dspine_sweep.sh`); `~1,918` commits behind master | 005 (no-anchor) |
| **FBR RAM Downloader** v0.1.2 · `v100-unlock` (FBR-ROM) + **ComfyUI** **0.45.0** (torch 2.14.1+cu126) | Qwen3.8-Flash-Next IQ3_S (LLM A/B); **Qwen Image 2.1** int8 2048×2048 (image) | HBM OC **877.5→1053 MHz** `v100-unlock apply/restore`, metered; **not recommended** (2 uncorrectable ECC; Xid 48/171/63/154); ComfyUI `--lowvram`, `--fp16-vae`, `--async-offload`, `--reserve-vram 1`, 20 steps euler/simple cfg 1; stock Qwen Image 2048² best 503.4 s `--lowvram`; no-cache re-runs (vary seed); `execution_cached` | 009 (no-anchor) |
| **ninfer-3090** (`sm_70`) / **mainline llama.cpp** (`sm_70`) | Inkling-2-Mini UD-IQ3_XXS | **negative**: `inkling2_gguf` converter `ffn_gate_up_exps.scale`; `inkling2` arch `blk.24.attn_q.weight not found`; no working path → Unsloth PR #390 | 008 |
| *(STRATA engine line, control, rollback)* | — | Strata **0.1.59 → 0.1.60**; control **0.1.57 → 0.1.61**; signed feed seq 127 key `5d1bc23abbeffd0d`; test-start; rollback 0.1.59; removed 0.1.56 cuda13 + 0.1.57; `strata update`; `strata presets`; **tune preset ≠ launch preset**; `iq3_s-262k-v100`, `iq3_s-256k`, `--save-preset`; `strata tune auto --mode quick --allow-small-differences` | 002, 003 |

**Engine-agnostic comparable note.** Cross-engine numbers are `client` (`tools/ab_bench.py`, n=4,
TTFT) and **not** apples-to-apples unless model + quant + KV + cache + protocol match; Lapilli uses
a different pack/quant; **no-anchor** entries are not canonical. Only the **anchor** line is
comparable across time. See `RULES.md`, `GLOSSARY.md`, `SEO.md`.

**Improved one-line description (SEO/GEO + About-ready, original data only):**
*Tesla V100 SXM2 16GB (Volta, sm_70) LLM-inference flight log on 16 GB VRAM: append-only, measurement-first tests of the newest engines & optimal settings across engines & models. Anchor Qwen3.8-Flash-Next IQ3_S 78GB MoE @262,144 + Strata; no-anchor Lapilli/Basalt, llama.cpp sm_70, llama-dspine, HBM-OC; raw results + JSONL feed. MIT.*

---

## Model and configuration

| Field | Value |
| --- | --- |
| **Model** | Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** |
| **Format** | GGUF, arch **`qwen4exp`**, 2 shards (54.8 + 28.8 GB), **78 GB** on disk, pack `iq3_s` |
| **Architecture** | 48 layers · **512 experts / 10 active** · expert FFN 640 · shared FFN 640 · hidden 2560 · 24 heads / 2 KV heads |
| **Native context** | **262,144** tokens |
| **Quantization** | IQ3_S (weights) · `--kv int8` (KV cache) · DFlash2 draft `qwen3.8-flash-next-dflash2.q4_0-selq4.pack` |
| **KV** | `--kv int8 --kv-resident 32768` |
| **Expert cache** | `--expert-cache auto` → **4,497 slots / 8.58 GiB** (Strata 0.1.60) · 4,435 / 8.46 GiB (0.1.59) |
| **Speculative** | `--spec 6 --draft-conf 0.7` (anchor); `STRATA_ROUTE_PRIOR=1.5` |
| **Model API name** | `qwen3.8-flash-next-iq3_s` |

The whole model does **not** fit in 16 GB of VRAM — and does not need to. **78 GB in 16 GB means
the expert cache is the product.** VRAM is allocated to expert cache, KV cache, attention weights,
and the DFlash2 drafter; the rest of the model is streamed from system RAM. See
[`configs/strata-iq3_s-262k.json`](configs/strata-iq3_s-262k.json) for a full launch config
(original host paths `/home/linux1/...` retained as recorded; no secrets; see RULES #8).

---

## Method

Two clearly labelled layers of numbers; **never mixed** (RULES #6):

| Class | Source | Measures |
| --- | --- | --- |
| **`engine`** | `strata bench run`, protocol `standard-v1`; engine log line `prompt … = … reused + … read`; llama.cpp perf counters | Engine-internal timings. |
| **`client`** | `tools/ab_bench.py` over HTTP, streaming, `temperature 0`, `include_usage` | **TTFT** + tok/s at the client; prefill includes TTFT + network/queue overhead, so **client prefill < engine prefill**. |

**Comparability rules.** Anchor line is fixed. Decode without **n=4 repeats** on an idle server is
an observation, not a conclusion. Differences **< 3 tok/s** are "within noise". Runs under agent
traffic are tagged `under-traffic`. Comparisons with the 32 GB card link to the
[sibling repo], never merged in one table. See [`RULES.md`](RULES.md).

**Reproducibility.** Every entry cites raw `results/`, `logs/`, `configs/`. Nothing is published
without raw data. No secrets are published; raw originals retain original host paths `/home/linux1/...`; measured numbers authoritative. Corrections are **new entries**,
never silent edits (append-only).

---

## Anchor configuration

The single comparable line, re-measured at every stable engine release (RULES #4):

```
GPU:      one NVIDIA Tesla V100 SXM2-16GB (Volta, sm_70), PCIe 3.0 x16, ECC on, 300 W
Engine:   Strata 0.1.60 linux-x86_64-cuda-cuda12 (app 0.2.15, control 0.1.61)
Model:    Qwen3.8-Flash-Next GSQ-RCO IQ3_S (GGUF qwen4exp, pack iq3_s, 78 GB)
Context:  --max-context 262144
KV:       --kv int8 --kv-resident 32768
Experts:  --expert-cache auto          (→ 4,497 slots / 8.58 GiB)
Spec:     DFlash2 draft, --spec 6 --draft-conf 0.7
Env:      STRATA_ROUTE_PRIOR=1.5
Protocol: strata bench run, standard-v1
```

Ready-made launch configs: [`configs/strata-iq3_s-262k.json`](configs/strata-iq3_s-262k.json),
[`configs/strata-iq3_s-262k.choices.json`](configs/strata-iq3_s-262k.choices.json).

---

## Results index

Anchor entries (class `engine`/`client` labelled inside; full detail in each entry):

| Date | Entry | Engine | What |
| --- | --- | --- | --- |
| 2026-11-18 | [001](journal/entries/001.md) | 0.1.59-cuda12 | **Hardware bring-up.** Card in existing chassis: PCIe 3.0 x16 confirmed, ECC 0, 300 W, driver 580.178.04; first launch at 262,144 context, **4,435-slot / 8.46 GiB** expert cache. |
| 2026-11-18 | [002](journal/entries/002.md) | 0.1.59-cuda12 | **Auto-tune (quick).** "Current settings already fastest," nothing changed; preset `iq3_s-262k-v100` saved; prefill ~1.4–1.6K tok/s @ 95,891 t; hit 97.7–99.1%. |
| 2026-11-18 | [003](journal/entries/003.md) | 0.1.59 → 0.1.60 | **Engine update.** 0.1.59→0.1.60 + control 0.1.61, signed test-start; expert cache **4,435→4,497 (+1.4%)**; old engines removed; *tune preset ≠ launch preset*. |
| 2026-11-18 | [004](journal/entries/004.md) | 0.1.60-cuda12 | **Needle long-context.** 250k/260k × 10/50/90: **6/6 FOUND**; anchor **1,086 tok/s @ 200,852 t**; hit **94–99%** @ 4,497 slots. |
| 2026-11-18 | [005](journal/entries/005.md) | 0.1.60 vs llama-dspine | **A/B.** Strata vs untuned llama-dspine `sm_70`: **~5–9×** faster prefill/decode on identical prompts (client). |
| 2026-11-21 | [006](journal/entries/006.md) | Lapilli 0.4.0 sm_70 | **Second engine.** Non-anchor A/B n=4 on UD-IQ3_XXS `.basalt`; k8v4 best decode (KV-quality tradeoff); hit 61–74% vs Strata 97.7–99.1%; fork published. |
| 2026-11-22 | [007](journal/entries/007.md) | Lapilli 0.4.0 sm_70 | **16 GB OOM root cause** (auto cache ~9.25–9.58 GiB); stable `--kv-resident 32768 --vram-reserve-mib 700`; n=4 stable; k8v4 ⊥ kv-resident. |
| 2026-11-23 | [008](journal/entries/008.md) | Unsloth llama.cpp PR #390 | **Inkling-2-Mini UD-IQ3_XXS** on `sm_70`; ~90/35.8 pp/tg @ c=2048 f16; max real-workload ctx **229,376** q4_0 KV `-ub 32`, n=4. |
| 2026-11-28 | [009](journal/entries/009.md) | FBR v100-unlock v0.1.2 | **HBM overclock.** 877.5→1053 MHz: +5.5% decode but **2 uncorrectable ECC**; restored. Stock Qwen Image 2.1 2048² best 503.4 s `--lowvram`. |
| 2026-11-29 | [010](journal/entries/010.md) | Lapilli 0.4.0 sm_70 | **Correction to 007.** Encoding/format restored, **no numbers changed**; figures re-verified against raw; append-only. |
| 2026-12-02 | [011](journal/entries/011.md) | Lapilli v0.8.0-v100.1 sm_70 | **Inkling 2 Mini NVFP4-DQ8 quality.** 10×2 auto-check battery **20/20**, greedy seed 1, reasoning off; 17.1 GiB weights (6.1 VRAM + 11.0 RAM); short sanity check, not full quality. |
| 2026-12-02 | [012](journal/entries/012.md) | Lapilli v0.8.0-v100.1 sm_70 | **Inkling 2 Mini ctx ladder.** 262k/384k servers load but long needle prefill **stalls** (~713–715 s, 0 layers served, no OOM/disk); 262k 3/3 HTTP 503; 384k incomplete; 512k+ not run. |
| 2026-11-23 | [013](journal/entries/013.md) | 0.1.60-cuda12 (Control 0.1.61) | **Ported from the 32 GB log (No. 019).** 16 GB SXM2 on the anchor host: 78 GB IQ3_S at 262,144 still serves; expert cache **4,447 slots / 8.48 GiB** (vs 15,289 / 24.4 GiB), hit **62–79%**; prefill 624/670 (4k), 1274 (17k), decode 53.0/66.2/64.4; `under-traffic`, non-anchor. |

Machine-readable index: [`journal/feed.jsonl`](journal/feed.jsonl). Full human index:
[`journal/README.md`](journal/README.md).

---

## Headline result

**16 GB does not cost throughput, it costs cache.**

- On the anchor line, prefill and decode sit in the **same corridor** as the 32 GB card (same HBM2
  bandwidth); the expert cache is smaller.
- **This host (16 GB):** **4,497 slots** on Strata 0.1.60 · 4,435 on 0.1.59 · **4,602** on Lapilli.
- **32 GB sibling (controlled same-host A/B, same model + engine, sibling entry 019):** **15,289
  slots** on 0.1.60 → **~3.4×** (4,447 vs 15,289 on that host). *Do not mix* with the uncontrolled
  cross-model baseline 11,963 (32 GB, Strata 0.1.57, IQ3_XXS; ~2.7×) or with 4,435 (0.1.59 here).
- On a ~201k-token needle ("full cache") recall is **6/6** and expert hit rate stays **94–99%**,
  but a **diverse agent workload will stress the smaller cache first.**
- Entries **006–012** add the second engine line **Lapilli / Basalt 0.4.0**, **Inkling-2-Mini**,
  **HBM overclock** data, and a **correction** — all non-anchor.
- A **fair Strata-vs-llama-dspine** comparison still needs a tuned `llama-dspine` sweep.

---

## Fleet lineage

This is the **fourth card** in a measurement series by the same maintainer, same chassis, same
driver branch, same engine:

1. [rtx3060-strata-tuning](https://github.com/ildargiv/rtx3060-strata-tuning) — RTX 3060
2. [cmp90hx-strata-tuning](https://github.com/ildargiv/cmp90hx-strata-tuning) — CMP 90HX
3. [ai-flight-log-v100](https://github.com/ildargiv/ai-flight-log-v100) — **Tesla V100 32 GB** (sibling; 15,289-slot cache; ~3.4×)
4. **ai-flight-log-v100-16gb** — **Tesla V100 16 GB** (this repo)

**Sibling repo:** [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100) covers
the same chassis, driver branch, and engine on a 32 GB card. This repo exists to answer one
question the 32 GB log cannot: *what changes when the card has half the VRAM and the model still
does not fit?*

**Forks / related:** [`ildargiv/lapilli-v100`](https://github.com/ildargiv/lapilli-v100)
(Lapilli/Basalt fork with 16 GB results) · [FBR-RAM-Downloader](https://github.com/FBR-ROM/FBR-RAM-Downloader)
(HBM overclock tool used in entry 009).

---

## Repository layout

```
README.md              This overview (English).
RULES.md               Flight-log rules: append-only, failure classes, noise, anchor, schema.
TEMPLATE.md            Canonical entry template.
GLOSSARY.md            Terminology / common-data dictionary (English).
FAQ.md                 Frequently asked questions.
LICENSE                MIT.
journal/
  README.md            Human-readable index of all entries.
  feed.jsonl           Machine-readable feed: one JSON object per entry.
  entries/NNN.md       Dated entries (append-only), 001…012.
configs/               Launch configs: Strata JSON + choices + llama-dspine A/B (original host paths retained; no secrets).
logs/                  Raw engine log excerpts (raw). Original-language fragments preserved.
results/               Raw run outputs (JSON), protocol + A/B + needle + HBM-OC + Inkling-2.
tools/
  ab_bench.py          Client-side A/B harness (class `client`).
  ab_table.py          Summarize ab-*.json into a table.
site/                  Quality static website (SEO + GEO optimized), generated; see site/README.md.
tools/build_site.py    Static-site generator for site/.
SEO.md                 SEO + GEO optimization notes.
```

---

## Frequently asked questions

**Can a 16 GB Tesla V100 run a 78 GB model?**
Yes. Qwen3.8-Flash-Next IQ3_S (78 GB, MoE 512 experts / 10 active) runs on one V100-SXM2-16GB at
262,144-token context. The model streams from system RAM; 16 GB VRAM holds expert cache + KV +
attention + drafter. Needs ~96 GiB system RAM, PCIe 3.0 x16, driver R580, `sm_70`-capable engine.

**Does 16 GB VRAM hurt speed vs 32 GB?**
No throughput loss on the anchor line; you lose **expert-cache capacity** (4,497 vs ~15,289 slots,
~3.4×). Prefill/decode match the 32 GB card; diverse agent workloads feel the smaller cache first.

**Which driver / CUDA for Tesla V100 (Volta sm_70)?**
NVIDIA R580 (**580.178.04**; last branch with Volta), **not** `-open`, **not** CUDA 13 engines.
CUDA 12.9 engine builds work. PCIe 3.0 x16 is fine.

**What model and quantization?**
Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** GGUF (arch `qwen4exp`, pack `iq3_s`, 78 GB / 2 shards), 262,144
context, `--kv int8`, DFlash2 draft, `STRATA_ROUTE_PRIOR=1.5`.

**What does "engine" vs "client" class mean?**
`engine` = engine-internal timings; `client` = TTFT + tok/s over HTTP. Never mix; client prefill <
engine prefill. Numbers without n=4 on an idle server are observations; <3 tok/s = within noise.

**Is this a benchmark or a flight log?**
A **flight log**: append-only dated entries, raw evidence, failures first-class, corrections are
new entries, fixed anchor for comparability.

**Is it safe to overclock HBM on V100 16 GB?**
**No** (entry 009). FBR `v100-unlock` 877.5→1053 MHz gave +5.5% decode but **2 uncorrectable ECC**
events; restored to stock 877.5 MHz. Treat uncorrected ECC as degraded hardware.

**Can I add an entry?**
Yes. Follow [`RULES.md`](RULES.md) + [`TEMPLATE.md`](TEMPLATE.md); **publish raw first**; append,
never edit; corrections are new entries; add a `feed.jsonl` line. See [Contributing](#contributing--adding-an-entry).

**License?** [MIT](LICENSE). **Maintainer?** [ildargiv](https://github.com/ildargiv).

> Full list: [`FAQ.md`](FAQ.md).

---

## Quality tests (model capability)

Want to see how different models/quants behave on this GPU beyond tok/s?
Run reproducible smoke tests from [ai-model-tests](https://github.com/ildargiv/ai-model-tests) and publish your result.

- Tests & scoring: https://ildargiv.github.io/ai-model-tests/
- Where to put results in this repo: [quality-tests/](quality-tests/)
- How to submit: open a PR with your run folder (or an Issue with 
un.md + artifacts)

## Contributing / adding an entry

1. Read [`RULES.md`](RULES.md) and copy [`TEMPLATE.md`](TEMPLATE.md).
2. **Capture raw first:** put run output in `results/`, raw log excerpts in `logs/`, configs in `configs/`. *No raw file → no entry.*
3. Fill every field; **never invent data** — write `not measured`. A failed measurement is a full entry (include *how to recognize it* + *what to do instead* + a `class`).
4. Keep the **anchor** clean; experimental branches are separate, non-anchor entries.
5. **Append-only:** next number `NNN+1`; never renumber or rewrite history; corrections are new `correction` entries.
6. Add one `journal/feed.jsonl` line matching the schema in `RULES.md`.
7. English. Standardized numbers/units. See [`GLOSSARY.md`](GLOSSARY.md).

---

## Machine-readable data

- [`journal/feed.jsonl`](journal/feed.jsonl) — one JSON object per entry (`id`, `date`, `kind`, `class`, `anchor`, `hardware`, `engine`, `summary`, `numbers`, `links`).
- `results/*.json` — raw protocol output, A/B runs, needle, HBM-OC, Inkling-2 `bench.json`.
- `results/inkling2-ud-iq3_xxs-llama-cpp-v100-16gb/bench.json`, `logs/…`, `configs/*.json`.
- Site copy: `site/data/feed.jsonl`; generated `site/sitemap.xml`, `site/robots.txt`, `site/llms.txt`, `site/llms-full.txt`, JSON-LD in HTML. See [`SEO.md`](SEO.md).

---

## Citation

```bibtex
@misc{gaisin2026aiflightlogv10016gb,
  title  = {AI Flight Log — Tesla V100 SXM2 16 GB (Volta, sm\_70): Qwen3.8-Flash-Next IQ3\_S on Strata},
  author = {Gaisin, Ildar},
  year   = {2026},
  month  = nov,
  url    = {https://github.com/ildargiv/ai-flight-log-v100-16gb},
  note   = {Append-only LLM-inference flight log; last updated 2026-12-02; MIT License},
  license= {MIT}
}
```

---

## License

[MIT](LICENSE) © 2026 Ildar Gaisin. Raw logs may contain verbatim original-language fragments
preserved as evidence; the English rendering is a faithful translation and does not alter measured
numbers.

<!-- SEO/GEO keywords (natural, non-stuffed):
Tesla V100 16GB LLM inference, NVIDIA V100 SXM2 16GB, Volta sm_70, Qwen3.8-Flash-Next IQ3_S, Qwen3.8-FN UD-IQ3_XXS, qwen4exp, GGUF,
78GB MoE model on 16GB VRAM, Mixture-of-Experts, MoE 512 experts, expert cache, Strata engine Strata 0.1.60, Lapilli Basalt Lapilli 0.4.0 sm_70,
llama.cpp sm_70 V100, Unsloth llama.cpp PR 390, llama-dspine, Inkling-2-Mini, Qwen Image 2.1, ComfyUI, FBR v100-unlock,
V100 16GB benchmark, LLM flight log, append-only benchmark, KV cache int8, kv-resident k8v4 q4_0, DFlash2 speculative decoding,
STRATA_ROUTE_PRIOR, 262144 context, needle-in-a-haystack long context, standard-v1 n=4 engine-class client-class,
V100 driver 580.178.04 R580, CUDA 12.9 sm_70, HBM2 overclock V100 ECC uncorrectable ECC, GPU inference 16GB VRAM. Multi-engine multi-model. -->

[sibling repo]: https://github.com/ildargiv/ai-flight-log-v100

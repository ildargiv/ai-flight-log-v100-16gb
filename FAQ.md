# Frequently asked questions

**What is AI Flight Log — Tesla V100 SXM2 16 GB?**
An open, append-only, measurement-first flight log of LLM inference on a single **16 GB NVIDIA
Tesla V100** (Volta, `sm_70`). It records dated benchmarks of **Qwen3.8-Flash-Next IQ3_S** (78 GB
MoE) on the **Strata** engine, plus non-anchor second-engine and overclock tests, with raw evidence
and a machine-readable feed. MIT licensed. Maintainer: [ildargiv](https://github.com/ildargiv).

**Can a 16 GB V100 run a 78 GB model?**
Yes. The model streams from system RAM; 16 GB VRAM holds expert cache + KV + attention + drafter.
Full **262,144** context works. Requires ~96 GiB RAM, PCIe 3.0 x16, R580 driver, `sm_70` engine.

**Does 16 GB vs 32 GB VRAM change speed?**
No throughput loss on the anchor line; **expert-cache capacity** drops (4,497 vs ~15,289 slots,
~3.4×). Prefill/decode match; diverse agent workloads stress the smaller cache first. Headline:
**16 GB does not cost throughput, it costs cache.**

**What is the expert cache, and how big is it on 16 GB?**
VRAM cache of MoE experts (`--expert-cache auto`). On Strata 0.1.60: **4,497 slots / 8.58 GiB**
(4,435 / 8.46 on 0.1.59); Lapilli 4,602 / 8.82. On 32 GB sibling ~15,289. Hit rate ~94–99%
(Strata) / ~59–74% (Lapilli).

**Which GPU driver for Tesla V100 (sm_70)?**
NVIDIA **R580, 580.178.04**; last branch with Volta; **not** `-open`; **not** CUDA 13. CUDA 12.9
engine builds work. PCIe 3.0 x16 fine.

**Which model and quantization?**
Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** GGUF (`qwen4exp`, pack `iq3_s`, 78 GB / 2 shards), 262,144
context, `--kv int8`, DFlash2, `STRATA_ROUTE_PRIOR=1.5`, `--spec 6 --draft-conf 0.7`. API name
`qwen3.8-flash-next-iq3_s`.

**What inference engines are tested?**
Anchor: **Strata** 0.1.60 `sm_70`. Non-anchor: **Lapilli** 0.4.0 `sm_70` (Basalt fork,
`ildargiv/lapilli-v100`); **llama.cpp** Unsloth PR #390 (`inkling2`); **llama-dspine** (untuned);
**FBR `v100-unlock`** (HBM overclock); **ComfyUI + Qwen Image 2.1** (image).

**What does "engine class" vs "client class" mean?**
`engine` = engine-internal timings (`strata bench run standard-v1`, `prompt … reused + … read`,
llama.cpp perf). `client` = TTFT + tok/s over HTTP (`tools/ab_bench.py`). Never mixed; client
prefill < engine prefill. See `RULES.md` #6 and `GLOSSARY.md`.

**What is a "flight log" / "append-only"?**
Dated entries, never renumbered; a failed measurement has equal rank; nothing published without
raw data; corrections are **new** `correction` entries, never silent edits. `journal/feed.jsonl`
mirrors entries for machines. See `RULES.md`.

**What is the anchor line?**
One Tesla V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · 262,144 · `--kv int8` · engine defaults ·
`STRATA_ROUTE_PRIOR=1.5`, re-measured each stable engine release; experiments are non-anchor.
`RULES.md` #4.

**How long is the context? What's max context?**
Anchor **262,144**. Needle tested ~200,852/207,459 (6/6). Inkling-2-Mini max verified real-workload
**229,376** (q4_0 KV `-ub 32`); Qwen anchor uses 262,144.

**Is long-context recall good on 16 GB?**
Needle at 250k/260k × 10/50/90% depth: **6/6 found**; hit **94–99%** @ 4,497 slots; no depth
degradation on this synthetic test; diverse agent workloads are the open risk. Entry 004.

**Is HBM overclocking safe on V100 16 GB?**
**No.** FBR `v100-unlock` v0.1.2 877.5→1053 MHz: +5.5% decode (n=8) but **2 uncorrectable ECC**
events; restored to stock. Not recommended; treat uncorrected ECC as degraded. Entry 009.

**What causes OOM on 16 GB with Lapilli?**
Auto expert cache ~9.25–9.58 GiB leaves no VRAM for prompt chunk. Fix:
`--kv-resident 32768 --vram-reserve-mib 700`. `--kv k8v4` incompatible with `--kv-resident`.
Entries 007 + 010.

**Is llama-dspine compared fairly?**
No — entry 005's llama-dspine was **untuned**; Strata ~5–9× faster; a tuned sweep is a follow-up.
Entry 005.

**Can I reproduce it?**
Use `configs/strata-iq3_s-262k.json`, anchor above, `strata bench run standard-v1`, or
`tools/ab_bench.py`. Raw `results/`, `logs/`, `configs/` provided; no secrets; original host paths may remain; measured numbers authoritative.

**How do I add an entry?**
Follow `RULES.md` + `TEMPLATE.md`; capture raw first; never invent; `not measured`; failure needs
*how to recognize* + *what to do instead* + `class`; append-only; add `feed.jsonl` line; English.
`README.md` → Contributing.

**Is there machine-readable data?**
`journal/feed.jsonl`; `results/*.json`; site `data/feed.jsonl`; `sitemap.xml`; `llms.txt`;
JSON-LD. `SEO.md`.

**What license?**
[MIT](LICENSE) © 2026 Ildar Gaisin.

**Where's the 32 GB version?**
Sibling [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100); same chassis,
driver, engine; ~15,289 slots; ~3.4× cache. Fleet lineage in `README.md`.

**What's new / last updated?**
See `journal/README.md`, `journal/feed.jsonl`, entries. **Last updated 2026-12-02; last entry
2026-11-29 (010).** Entry 010 corrects entry 007 without changing numbers.

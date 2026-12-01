# Glossary — terminology & common data (English)

Standardized vocabulary used across `README.md`, `RULES.md`, `TEMPLATE.md`, `journal/`, `feed.jsonl`,
and the website. Use these exact spellings for **common data** and SEO/GEO consistency.

## Core entity

| Term | Definition |
| --- | --- |
| **AI Flight Log** | This append-only, measurement-first engineering journal. |
| **flight log** | Dated append-only record; failures first-class; raw evidence; corrections are new entries. |
| **entry** | One dated journal record `journal/entries/NNN.md` + one `feed.jsonl` line. |
| **No. NNN** | Entry number, zero-padded 3 digits, append-only, never renumbered. (`№` is not used.) |
| **anchor** | The fixed comparison line (RULES #4); `anchor: true`. |
| **non-anchor** | Experimental variant not on the anchor line; `anchor: false`. |
| **correction** | `kind: correction` entry that fixes a prior entry without changing measured numbers. |

## Hardware

| Term | Definition |
| --- | --- |
| **Tesla V100 SXM2 16 GB** | NVIDIA Volta GPU, GV100, 16,384 MiB HBM2, SXM2→PCIe adapter, compute-only, `sm_70`. |
| **V100-SXM2-16GB** | Canonical short name. (`V100 SXM2-16GB`, `V100 16GB`.) |
| **Volta** | GPU architecture; `sm_70`. Not Turing (`sm_75`), not Ampere. |
| **`sm_70`** | CUDA compute capability; engine kernels must include `sm_70`. |
| **HBM2** | High-bandwidth memory; same bandwidth as 32 GB V100; stock **877.5 MHz**. |
| **PCIe 3.0 x16** | Host link; current = max; no downgrade. |
| **ECC** | Error-correcting memory; enabled; `uncorrectable ECC` = hardware fault. |
| **R580** | NVIDIA driver branch; **580.178.04**; last with Volta; not `-open`. |
| **SXM2** | GPU socket; requires adapter for PCIe here. |
| **compute-only** | No video outputs; desktop on Ryzen iGPU. |

## Software / engine

| Term | Definition |
| --- | --- |
| **Strata** | Primary inference engine. app **0.2.15**, control **0.1.61**, engine **0.1.60** `linux-x86_64-cuda-cuda12`. |
| **Lapilli** | Second engine line; **0.4.0 `sm_70`**; **Basalt** fork; `ildargiv/lapilli-v100`. Non-anchor. |
| **Basalt** | Lapilli's model pack format; `.basalt`. |
| **llama.cpp** | Third engine line; Unsloth fork PR #390 for `inkling2`. Non-anchor. |
| **CUDA 12.9** | Toolkit; `linux-x86_64-cuda-cuda12`; not CUDA 13 for `sm_70`. |
| **engine `class`** | Number class `engine`: engine-internal timings. |
| **`standard-v1`** | `strata bench run` benchmark protocol. |

## Model

| Term | Definition |
| --- | --- |
| **Qwen3.8-Flash-Next** | MoE LLM; API name `qwen3.8-flash-next-iq3_s`. |
| **GSQ-RCO IQ3_S** | Quantization; pack `iq3_s`; GGUF. |
| **IQ3_S** | ~3-bit i-quant (weights). |
| **GGUF** | Model file format; arch **`qwen4exp`**; 2 shards (54.8 + 28.8 GB); **78 GB**. |
| **MoE** | Mixture-of-Experts; **512 experts / 10 active**; expert FFN 640; shared FFN 640; hidden 2560; 24 heads / 2 KV heads. |
| **native context** | **262,144** tokens. |
| **DFlash2** | Speculative draft model; `qwen3.8-flash-next-dflash2.q4_0-selq4.pack`. |
| **Inkling-2-Mini** | Second model; `UD-IQ3_XXS`; ~10.86 GiB; arch `inkling2`. Non-anchor. |

## Runtime knobs

| Term | Definition |
| --- | --- |
| **expert cache** | VRAM cache of MoE experts; `--expert-cache auto`; **slots** + **GiB**. |
| **expert cache slot** | One cached expert slot; 4,497 on 16 GB Strata 0.1.60. |
| **expert hit rate** | % of expert accesses served from VRAM; ~94–99% (Strata anchor); ~59–74% (Lapilli 16 GB). |
| **KV cache** | Key/value cache; `--kv int8`; `q4_0`/`q8_0`/`f16` variants. |
| **`--kv int8`** | 8-bit KV cache (anchor). |
| **`--kv-resident`** | Tokens kept KV-resident; **32768** (anchor; Lapilli stable). |
| **`--kv k8v4`** | 8-bit K + 4-bit V KV; KV-quality tradeoff; **incompatible with `--kv-resident`** (Lapilli tested). |
| **`--vram-reserve-mib`** | VRAM reserved for non-cache; **700** MiB stable (Lapilli); **256** tested. |
| **`--mmap-experts` / `--resident-experts`** | Stream experts from RAM / keep resident. |
| **`--expert-cache auto`** | Engine sizes expert cache to free VRAM. |
| **`--max-context`** | **262144**. |
| **`--spec` / speculative** | Speculative decoding; `--spec 6`; DFlash2; `--draft-conf 0.7`. |
| **`STRATA_ROUTE_PRIOR`** | Routing prior; **1.5** (anchor). |
| **`--n-cpu-moe` / `--moe-cache-mib`** | llama-dspine MoE offload knobs (untuned in entry 005). |
| **`-ngl` / `--n-gpu-layers`** | GPU layers; **999/99** = all. |
| **`-ub` / ubatch** | Micro-batch; affects prefill/compute buffer & max context (Inkling-2). |
| **`-ctk`/`-ctv`, `-fa`** | KV quant + flash-attention (llama.cpp). |

## Measurement

| Term | Definition |
| --- | --- |
| **prefill** | Prompt processing; **prefill tok/s**. |
| **decode** | Token generation; **decode tok/s**. |
| **pp / tg** | llama.cpp **prompt t/s** / **generation t/s**. |
| **TTFT** | Time to first token (client). |
| **`client` class** | TTFT + tok/s over HTTP streaming; includes TTFT + network/queue; lower prefill than `engine`. |
| **`engine` class** | Engine-internal timing; not client TTFT. |
| **reused / read** | `prompt … = N reused + M read`; cached prefix vs freshly read tokens. |
| **n** | Repeats; **n=4** minimum for a conclusion; n=1 = observation. |
| **within noise** | Difference **< 3 tok/s**. |
| **`under-traffic`** | Run while agent traffic is present. |
| **warmup** | Pre-series warmup run (excluded). |
| **idle server** | No other load; required for clean n=4. |
| **needle-in-a-haystack** | Long-context recall test; `needle_bench.py`; 250k/260k × 10/50/90; **6/6 FOUND**. |
| **fresh read** | 0 reused tokens; anchor uses depth-10% fresh. |
| **prefix reuse** | Cached prefix; can inflate prefill; not anchor. |

## Failure

| Term | Definition |
| --- | --- |
| **failure class** | `hardware` / `driver` / `engine` / `config` / `operator` / `harness`. |
| **`hardware`** | Card/host fault (e.g. uncorrectable ECC). |
| **`driver`** | GPU driver. |
| **`engine`** | Inference engine. |
| **`config`** | Wrong settings. |
| **`operator`** | Human action error. |
| **`harness`** | Measurement-tool error. |
| **OOM** | Out of memory; `cudaMalloc OOM`; 16 GB VRAM expert-cache root cause (entry 007). |
| **uncorrectable ECC** | Unrecoverable memory error; `Xid 48/171/63/154`; HBM degradation. |
| **`not measured`** | Required value when not measured; never invent. |

## Units

`MiB`/`GiB` (memory; 16,384 MiB), `GB` (model size on disk), `MHz` (HBM; 877.5/1053), `W`, `°C`,
`tok/s`, `s`, `ms`, `tokens`, `MiB/s`, `n=`. Context `262144`. Percent `%`. `n_ctx`.

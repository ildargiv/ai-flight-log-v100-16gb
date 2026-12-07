# Flight log

Index of dated entries. **Language policy:** English-only (US); entries, rules, template, and this
index are English; quoted engine output is verbatim; raw `logs/` may contain original-language
fragments preserved as evidence. **Append-only** — corrections are new `correction` entries, see
[`../RULES.md`](../RULES.md). Anchor line: see [`../README.md`](../README.md#anchor-configuration).

**Machine feed:** [`feed.jsonl`](feed.jsonl) (schema in `RULES.md` #7). **Raw runs:**
[`../results/`](../results/). **Terminology:** [`../GLOSSARY.md`](../GLOSSARY.md).

| No. | Date | Engine | Kind / class | Summary (EN) |
| --- | --- | --- | --- | --- |
| [001](entries/001.md) | 2026-11-18 | 0.1.59-cuda12 | success / hardware | 16 GB card in 32 GB chassis: PCIe 3.0 x16 confirmed, ECC 0 errors, 300 W, driver 580.178.04; first launch at 262,144 context with 4,435-slot / 8.46 GiB expert cache. |
| [002](entries/002.md) | 2026-11-18 | 0.1.59-cuda12 | neutral / tuning | Quick auto-tune: "current settings already fastest" — nothing changed; preset `iq3_s-262k-v100` saved (+0% exact); prefill ~1.4–1.6K tok/s @ 95,891 t; hit 97.7–99.1%. |
| [003](entries/003.md) | 2026-11-18 | 0.1.59 → 0.1.60 | mixed / engine + config | Update to engine 0.1.60 + control 0.1.61 passed test-start; expert cache 4,435 → 4,497 slots (+1.4%); old engines removed; tune preset ≠ launch preset. |
| [004](entries/004.md) | 2026-11-18 | 0.1.60-cuda12 | mixed / bench + harness | Needle 250k/260k × 10/50/90: 6/6 FOUND; anchor (250k, 10%, 0 reused) 200,852 t @ 1,086 tok/s, hit 94–99% @ 4,497 slots; 260k/10% arm had 16,738 reused tokens. |
| [005](entries/005.md) | 2026-11-18 | 0.1.60 vs llama-dspine@d493f84 | mixed / bench + harness | Client A/B on identical prompts: Strata 410/870/1,213 prefill, 91/89/95 decode; llama-dspine A untuned (`n-cpu-moe 48`, `moe-cache-mib 6000`, q8_0 KV) 113/142/137 and 19/19/19 — ~5–9× behind; sweep needed. |
| [006](entries/006.md) | 2026-11-21 | Lapilli 0.4.0 sm_70 (Basalt fork) | mixed / bench + engine + config, non-anchor | Non-anchor client A/B n=4 on UD-IQ3_XXS basalt: base 507/1025/1167 prefill, 57.8/75.4/68.0 decode; k8v4 best decode 67.75/76.5/74.15 (KV-quality tradeoff); hit 61–74% vs Strata 97.7–99.1%; `sm_70` kernel fallbacks; fork published. |
| [007](entries/007.md) | 2026-11-22 | Lapilli 0.4.0 sm_70 | mixed / bench + engine + config + ops, non-anchor | OOM root cause (auto cache 9.25–9.58 GiB); stable `--kv-resident 32768 --vram-reserve-mib 700`; F n=4 stable 497/1033/1174 prefill, 67.8/76.0/70.4 decode, no restarts; G adapt no gain; k8v4 incompatible with kv-resident; model removed. *(Corrected by 010; original had encoding damage.)* |
| [008](entries/008.md) | 2026-11-23 | Unsloth llama.cpp PR #390 sm_70 | mixed / probe + bench + engine + config, non-anchor | Inkling-2-Mini UD-IQ3_XXS on V100 16GB: 90.0/35.8 pp/tg @ c=2048 f16; max verified real-workload ctx 229,376 @ q4_0 KV `ub32` (88.6/34.2), n=4; `ninfer` converter blocked; mainline lacks `inkling2`. |
| [009](entries/009.md) | 2026-11-28 | FBR v100-unlock v0.1.2 + ComfyUI 0.45.0 | mixed / hardware + bench + harness + config, non-anchor | HBM OC 877.5→1053 MHz: +5.52% Strata decode (n=8 pairs, client) but two uncorrectable ECC events (4×200 concurrency; Qwen Image 2.1 2048²); aggregate ECC 1→2; restored. Stock Qwen Image 2.1 2048² best 503.4 s `--lowvram`. |
| [010](entries/010.md) | 2026-11-29 | Lapilli 0.4.0 sm_70 (`@ca6a56b8`) | correction / harness + operator, non-anchor | Correction to 007: encoding/format restored (no numbers changed); all figures re-verified against raw in fork `ildargiv/lapilli-v100` `results/v100-16gb-linux/`; reconstruction of unrecoverable original text; append-only. |
| [011](entries/011.md) | 2026-12-02 | Lapilli v0.8.0-v100.1 sm_70 | mixed / bench + harness + env, non-anchor | Inkling 2 Mini NVFP4-DQ8 on V100 16GB: 10×2 auto-check quality battery 20/20 (greedy, seed 1, reasoning off); 17.1 GiB weights (6.1 VRAM + 11.0 RAM). Short sanity check, not full quality eval. |
| [012](entries/012.md) | 2026-12-02 | Lapilli v0.8.0-v100.1 sm_70 | failure / bench + engine, non-anchor | Inkling 2 Mini ctx ladder 262k/384k: servers load but long needle prefill stalls (~713–715s, 0 layers served, no OOM/disk wait); 262k 3/3 HTTP 503, 384k incomplete; 512k+ not run. |
| [013](entries/013.md) | 2026-11-23 | 0.1.60-cuda12 (Control 0.1.61) | mixed / bench + config + hardware + harness, non-anchor | Ported from the 32 GB log No. 019: 16 GB SXM2 in the anchor host; 78 GB IQ3_S at 262,144 serves; expert cache 4,447 slots / 8.48 GiB (32 GB: 15,289 / 24.4 GiB), hit 62–79%; prefill 624/670 (4k), 1274 (17k), decode 53.0/66.2/64.4; `under-traffic`. |

| [014](entries/014.md) | 2026-12-07 | Lapilli 0.6.0 sm_70 + Qwen4 patches | mixed / bench + engine + harness, non-anchor | Qwen4-35B-A3B UD-IQ4_XS on V100 16GB: decode 78/81/82 spec 0 → 107/123/111 MTP spec 2 (accept 74/100/77%), struct 148 spec 3, prefill 2274–2879 @4k; MTP chain fixed (draft geometry, router, blob offsets); 16K prefill IMA, workaround `--prefill 4096`. |
| [015](entries/015.md) | 2026-12-07 | Lapilli 0.6.0 sm_70 + Qwen4 patches (`750ac5e0`) | mixed / bench + engine + harness, non-anchor | Qwen4-35B-A3B on V100 16GB: the batched prompt path fixed (16 heads / 32 value heads / 8 picks); needle found at 65K-520K; prefill 2536 tok/s @32K and 995 @520K, decode 75.6 -> 35.2 (spec 0), MTP 72.1 @65K / 59.4 @128K; image + video input; n=4 pp4096 1793 ± 98, conv/struct/prose 110/140/101 (spec 3) - pp4096 below No. 014, unexplained. |
| [016](entries/016.md) | 2026-12-07 | Lapilli 0.6.0 sm_70 + Qwen4 patches | mixed / bench + engine + operator + harness, non-anchor | Qwen4-35B-A3B on V100 16GB: the official MTP layer updated in place (31 tensors, same sizes, SHA-checked swap): 65K needle accept 20/23 -> 24/24, decode 72.1 -> 78.5 tok/s; n=4 conv/struct/prose spec 4 118/175/106, spec 5 112/179/102 (accept 67-99%) vs old-MTP spec 3 110/140/101; spec 5 is the default now. |

**Headline:** **16 GB does not cost throughput, it costs cache.** See [`../README.md`](../README.md#headline-result).

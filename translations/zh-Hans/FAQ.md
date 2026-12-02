# 常见问题（ZH-Hans）

*（[`../../FAQ.md`](../../FAQ.md) 的忠实翻译；规范语言为英语；未改动任何数字；技术术语 verbatim。）*

**什么是 AI Flight Log — Tesla V100 SXM2 16 GB？** 在 **NVIDIA Tesla V100 16 GB**（Volta, `sm_70`）上 LLM 推理的开放、append-only、以实测为本的记录。**Qwen3.8-Flash-Next IQ3_S**（MoE 78 GB）在 **Strata** 上的带日期基准 + no-anchor 测试；原始证据 + 机器 feed。MIT。[ildargiv](https://github.com/ildargiv)。

**16 GB V100 能跑 78 GB 模型吗？** 能。从 RAM 流式；16 GB 显存给缓存 + KV + 注意力 + drafter。上下文 **262,144**。~96 GiB 内存，PCIe 3.0 x16，R580，`sm_70`。

**16 vs 32 GB 显存影响速度吗？** 锚点不损失；失去的是**缓存容量**（4,497 vs ~15,289，~3.4×）。prefill/decode 相同；多样化 agent 负载先感受到小缓存。**16 GB 不损失吞吐，损失缓存。**

**什么是专家缓存，16 GB 多大？** MoE 显存缓存（`--expert-cache auto`）。Strata 0.1.60 **4,497 / 8.58 GiB**（4,435/8.46 0.1.59）；Lapilli 4,602/8.82；32 GB ~15,289。命中 ~94–99% / ~59–74%。

**Tesla V100 (sm_70) 用哪个驱动/CUDA？** NVIDIA **R580 580.178.04**；最后支持 Volta；非 `-open`；非 CUDA 13。CUDA 12.9。PCIe 3.0 x16。

**哪个模型与量化？** Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** GGUF（`qwen4exp`,`iq3_s`,78 GB/2），262,144，`--kv int8`，DFlash2，`STRATA_ROUTE_PRIOR=1.5`，`--spec 6 --draft-conf 0.7`。API `qwen3.8-flash-next-iq3_s`。

**测试哪些引擎？** 锚点 **Strata** 0.1.60 `sm_70`。No-anchor：**Lapilli** 0.4.0 `sm_70`（`ildargiv/lapilli-v100`）；**llama.cpp** Unsloth PR #390 `inkling2`；**llama-dspine**；**FBR `v100-unlock`**；**ComfyUI + Qwen Image 2.1**。

**“engine class” vs “client class”？** `engine` 内部；`client` TTFT + tok/s HTTP。绝不混合；client prefill < engine。无 n=4 idle = 观察；<3 tok/s 噪声。

**基准还是飞行日志？** **飞行日志**：append-only，证据，失败一等，修正为新条目，锚点。`journal/feed.jsonl`。

**锚点线？** V100 SXM2-16GB + Qwen3.8-Flash-Next IQ3_S + 262,144 + `--kv int8` + 默认 + `STRATA_ROUTE_PRIOR=1.5`，`standard-v1`。RULES #4。

**多长上下文？最大？** 锚点 **262,144**；needle ~200,852/207,459（6/6）；Inkling-2-Mini 最大真实验证 **229,376**（q4_0 `ub32`）；Qwen 262,144。

**16 GB 长上下文召回？** Needle 250k/260k × 10/50/90 **6/6**；命中 **94–99%** @4,497；此合成测试无深度退化；多样化 agent 风险。004。

**V100 16 GB 上 HBM 超频安全吗？** **否。** FBR `v100-unlock` v0.1.2 877.5→1053 +5.5% 但**2 个不可纠正 ECC**；已恢复。硬件视为退化。009。

**16 GB 上 Lapilli OOM 原因？** 自动缓存 ~9.25–9.58 GiB 无显存给 chunk。`--kv-resident 32768 --vram-reserve-mib 700`。`--kv k8v4` 不兼容。007+010。

**llama-dspine 比较公平吗？** 否——005 未调优；Strata ~5–9×；后续 sweep。005。

**复现？** `configs/strata-iq3_s-262k.json`，锚点，`standard-v1`，`tools/ab_bench.py`。`results/`,`logs/`,`configs/`；无密钥；原路径；权威数字。

**添加条目？** `RULES.md`+`TEMPLATE.md`；raw；绝不编造；`not measured`；失败*如何识别*+*怎么做*+`class`；append-only；`feed.jsonl`；规范英语。

**机器数据？** `journal/feed.jsonl`；`results/*.json`；`site/data/feed.jsonl`；`sitemap.xml`；`llms.txt`；JSON-LD。`SEO.md`。

**许可？** [MIT](../../LICENSE)。**维护者？** [ildargiv](https://github.com/ildargiv)。

**32 GB？** 兄弟 [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100)；~15,289；~3.4×。

**有什么新？** `journal/`,`feed.jsonl`。**更新 2026-12-02；最新 2026-11-29（010）。** 010 修正 007 不改数字。

# AI Flight Log — Tesla V100 SXM2 16 GB（Volta, sm_70）：Strata 上的 Qwen3.8-Flash-Next IQ3_S

> **一个开放、append-only（仅追加）、以实测为本的 LLM 推理「飞行日志」（flight log），运行在 16 GB NVIDIA Tesla V100 上。**
> 带日期、以实测为核心，对 **Qwen3.8-Flash-Next IQ3_S** 进行基准测试——一个 78 GB Mixture-of-Experts 模型，512 专家 / 每 token 10 激活，**无法**放入 16 GB 显存——运行在 **Strata** 引擎上。每个数字都链接到原始证据。失败是一等条目。MIT 许可。

**简短回答：** 16 GB Tesla V100 SXM2（Volta, `sm_70`）以完整 262,144 token 上下文运行 Qwen3.8-Flash-Next IQ3_S，与 32 GB 卡相比**不损失吞吐**——**16 GB 不损失速度，而是损失专家缓存大小。** Strata 0.1.60 下专家缓存 **4,497 槽位 / 8.58 GiB**（32 GB 约 15,289 槽位，约 3.4×）；prefill 与 decode 处于同一区间。长上下文召回保持：needle **6/6** 于 ~201k–207k token，专家命中率 **94–99%**。

- **是什么：** 飞行日志，非一次性基准——带日期、append-only、原始结果 + 日志 + 配置。
- **锚点线（随时间可比）：** 一张 Tesla V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · 上下文 262,144 · `--kv int8` · 引擎默认 · `STRATA_ROUTE_PRIOR=1.5`。
- **规则：** [`RULES.md`](../../RULES.md) · **模板：** [`TEMPLATE.md`](../../TEMPLATE.md) · **术语：** [`GLOSSARY.md`](../../GLOSSARY.md) · **FAQ：** [`FAQ.md`](FAQ.md)
- **索引 + 机器可读 feed：** [`journal/README.md`](../../journal/README.md) · [`journal/feed.jsonl`](../../journal/feed.jsonl)
- **维护者：** [ildargiv](https://github.com/ildargiv)（Ildar Gaisin）· **许可：** [MIT](../../LICENSE)
- **规范语言：** 英语（US）。数字已标准化；单位明确。**忠实翻译；未改动任何数字。** 原文在 `../../`。原始 `logs/` 中的原语言片段原样保留。

**最后更新：** 2026-12-02 · **最新条目：** [010](../../journal/entries/010.md)（2026-11-29）· **起始：** 2026-11-18 · **条目：** 10

---

## 这是什么

`ai-flight-log-v100-16gb` 是一个**以实测为本的工程日志**，用于在**单张 16 GB 消费级数据中心 GPU**（NVIDIA Tesla V100 SXM2 16 GB，Volta，`sm_70`）上运行大型 **Mixture-of-Experts（MoE）** 语言模型。

多数 LLM 指南假设模型装入显存。这里并非如此：78 GB 模型从系统内存流式读取，配合显存**专家缓存**；问题是*当显存减半且模型仍放不下时，会变什么？*

不是营销基准；是记录尝试了什么、什么有效、什么失败、为何、如何复现。

## 关键发现

1. **16 GB 不损失吞吐；损失缓存。** 锚点 prefill/decode 与 32 GB 同带（同 HBM2 带宽）；缓存更小（4,497 vs ~15,289，~3.4×）。
2. **78 GB 模型跑在 16 GB 显存上。** Qwen3.8-Flash-Next IQ3_S（78 GB，2 shard，`qwen4exp`）从 RAM 流式；16 GB 给缓存 + KV + 注意力 + drafter。上下文 262,144。
3. **长上下文保持。** Needle 250k/260k × 10/50/90：**6/6**；命中 **94–99%** @4,497。
4. **16 GB 上自动调优无收益。** “当前设置已最快”；preset `iq3_s-262k-v100`。
5. **引擎更新安全且小。** Strata 0.1.59→0.1.60 + control 0.1.61；缓存 **+1.4%**（4,435→4,497）。
6. **第二引擎线可用。** Lapilli 0.4.0 `sm_70`（Basalt fork）；16 GB OOM 根因 + 修复 `--kv-resident 32768 --vram-reserve-mib 700`；4,602 / 8.82 GiB；命中 ~59–74%。
7. **更轻的第二模型可装入。** Inkling-2-Mini UD-IQ3_XXS（~10.9 GiB）Unsloth llama.cpp `sm_70`（PR #390）：~90 pp / ~35.8 tg t/s；最大已验证真实负载 ctx **229,376** q4_0 `-ub 32`。
8. **HBM 超频不安全。** FBR `v100-unlock` 877.5→1053 MHz +5.5% 但**2 个不可纠正 ECC**；已恢复。**不推荐。**
9. **两类数字绝不混合。** `engine` vs `client`。

## 硬件与软件

| 组件 | 详情 |
| --- | --- |
| **GPU** | NVIDIA **Tesla V100-SXM2-16GB**，GV100，**16,384 MiB** HBM2，SXM2→PCIe 转接。**`sm_70`** Volta。 |
| **PCIe** | **PCIe 3.0 x16**（`gen 3/16`，当前=最大）。 |
| **ECC** | 开启，锚点**0 错误**。（OC 测试产生 2 个不可纠正 ECC；stock 恢复干净。） |
| **功耗** | **300 W**（HBM stock 877.5 MHz）。无视频输出；桌面走 Ryzen iGPU。 |
| **CPU** | AMD Ryzen 5 5600G（6c/12t，Cezanne，AVX2，无 AVX-512）。 |
| **内存** | 96 GiB（90.3 meminfo）；**009 记录 74 GiB**（未核实）。 |
| **存储** | Samsung 980 500 GB NVMe（~102/~99 GiB 空闲）。 |
| **系统** | Ubuntu 22.04.5，内核 6.8.0-149-generic。 |
| **驱动** | NVIDIA **580.178.04**。R580 是**最后支持 Volta** 的分支；`-open` 仅 Turing+。 |
| **CUDA** | 12.9（`linux-x86_64-cuda-cuda12`；`sm_70` 不支持 CUDA 13）。 |
| **Strata** | app **0.2.15**，control **0.1.61**，engine **0.1.60**（`09b603886925+cuda12.9`，`sm_60/61/70/75/80/86/89`，min 575.51），签名 feed seq 127。前版 **0.1.59** 可回滚。 |
| **Lapilli** | Lapilli **0.4.0 `sm_70`**（Basalt fork）。No-anchor。 |
| **llama.cpp** | Unsloth fork PR **#390** `inkling2`。No-anchor。 |

## 模型与配置

Qwen3.8-Flash-Next GSQ-RCO **IQ3_S**；GGUF `qwen4exp`；2 shard（54.8+28.8 GB）；**78 GB**；`iq3_s`；48 层；**512 专家 / 10 激活**；expert FFN 640；shared FFN 640；hidden 2560；24 heads / 2 KV；原生上下文 **262,144**；`--kv int8 --kv-resident 32768`；`--expert-cache auto` → **4,497 / 8.58 GiB**；DFlash2 `--spec 6 --draft-conf 0.7`；`STRATA_ROUTE_PRIOR=1.5`；API `qwen3.8-flash-next-iq3_s`。放不进 16 GB 但无需：**78 GB 于 16 GB → 缓存即产品。**

## 方法

两类已标注、**绝不混合**（RULES #6）：**`engine`**（`standard-v1`，`prompt … reused + … read`，llama.cpp perf）vs **`client`**（`tools/ab_bench.py` HTTP 流式，`temperature 0`，**TTFT** + tok/s；client prefill < engine）。固定锚点；**n=4** idle；**<3 tok/s 噪声**；`under-traffic`；32 GB 对比到[兄弟仓库](https://github.com/ildargiv/ai-flight-log-v100)；**仅在有原始数据时发布**；`not measured`；修正为新 `correction`；append-only。

## 锚点线

V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · `--max-context 262144` · `--kv int8 --kv-resident 32768` · `--expert-cache auto` · DFlash2 `--spec 6 --draft-conf 0.7` · `STRATA_ROUTE_PRIOR=1.5` · Strata 0.1.60 · `standard-v1` · 300 W · PCIe 3.0 x16 · ECC。`configs/strata-iq3_s-262k.json`、`configs/strata-iq3_s-262k.choices.json`。

## 结果索引

完整表见 [`../README.md`](../../README.md#results-index) / [`journal/README.md`](../../journal/README.md)。001–010；feed [`journal/feed.jsonl`](../../journal/feed.jsonl)。

**主结论：** **16 GB 不损失吞吐，损失缓存。** 4,497 / 4,435 / 4,602；32 GB 兄弟 ~15,289（~3.4×）；勿与未受控 11,963 混合（~2.7×）；needle 6/6；命中 94–99%；262,144。006–010 第二线 Lapilli/Basalt、Inkling-2-Mini、HBM OC、修正——均 no-anchor。

## 许可与引用

[MIT](../../LICENSE) © 2026 Ildar Gaisin。引用见规范 `README.md`。忠实翻译；未改动任何数字；未编造数据。

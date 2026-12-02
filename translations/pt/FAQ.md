# Perguntas frequentes (PT)

*(Tradução fiel de [`../../FAQ.md`](../../FAQ.md); canónico inglês; nenhuma cifra alterada; termos técnicos verbatim.)*

**O que é AI Flight Log — Tesla V100 SXM2 16 GB?** Registo aberto, append-only, baseado em medição de inferência LLM numa **NVIDIA Tesla V100 de 16 GB** (Volta, `sm_70`). Benchmarks com data de **Qwen3.8-Flash-Next IQ3_S** (MoE 78 GB) no **Strata** + testes no-anchor; evidência bruta + feed máquina. MIT. [ildargiv](https://github.com/ildargiv).

**Pode uma V100 de 16 GB correr um modelo de 78 GB?** Sim. Transmitido da RAM; 16 GB VRAM para cache + KV + atenção + drafter. Contexto **262.144**. ~96 GiB RAM, PCIe 3.0 x16, R580, `sm_70`.

**16 vs 32 GB VRAM muda velocidade?** Sem perda na âncora; perde-se **capacidade de cache** (4.497 vs ~15.289, ~3,4×). Prefill/decode iguais; carga de agente diversa sente cache menor. **16 GB não custa desempenho, custa cache.**

**O que é cache de especialistas e quanto em 16 GB?** Cache VRAM MoE (`--expert-cache auto`). Strata 0.1.60 **4.497 / 8,58 GiB** (4.435/8,46 0.1.59); Lapilli 4.602/8,82; 32 GB ~15.289. hit ~94–99% / ~59–74%.

**Que driver/CUDA para Tesla V100 (sm_70)?** NVIDIA **R580 580.178.04**; última Volta; não `-open`; não CUDA 13. CUDA 12.9. PCIe 3.0 x16.

**Que modelo e quantização?** Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** GGUF (`qwen4exp`,`iq3_s`,78 GB/2), 262.144, `--kv int8`, DFlash2, `STRATA_ROUTE_PRIOR=1.5`, `--spec 6 --draft-conf 0.7`. API `qwen3.8-flash-next-iq3_s`.

**Que motores são testados?** Âncora **Strata** 0.1.60 `sm_70`. No-anchor: **Lapilli** 0.4.0 `sm_70` (`ildargiv/lapilli-v100`); **llama.cpp** Unsloth PR #390 `inkling2`; **llama-dspine**; **FBR `v100-unlock`**; **ComfyUI + Qwen Image 2.1**.

**"engine class" vs "client class"?** `engine` interno; `client` TTFT + tok/s HTTP. Nunca misturados; client prefill < engine. Sem n=4 idle = observação; <3 tok/s ruído.

**Benchmark ou flight log?** **Flight log**: append-only, evidência, falhas 1ª classe, correções novas, âncora. `journal/feed.jsonl`.

**Linha âncora?** V100 SXM2-16GB + Qwen3.8-Flash-Next IQ3_S + 262.144 + `--kv int8` + defeitos + `STRATA_ROUTE_PRIOR=1.5`, `standard-v1`. RULES #4.

**Quanto contexto? Máx?** Âncora **262.144**; needle ~200.852/207.459 (6/6); Inkling-2-Mini máx real verificado **229.376** (q4_0 `ub32`); Qwen 262.144.

**Recall contexto longo em 16 GB?** Needle 250k/260k × 10/50/90 **6/6**; hit **94–99%** @4.497; sem degradação por profundidade neste teste; carga de agente diversa risco. 004.

**Seguro overclock HBM em V100 16GB?** **Não.** FBR `v100-unlock` v0.1.2 877,5→1053 +5,5% mas **2 ECC não corrigíveis**; restaurado. HW degradado. 009.

**Causa OOM em 16 GB com Lapilli?** cache auto ~9,25–9,58 GiB sem VRAM para chunk. `--kv-resident 32768 --vram-reserve-mib 700`. `--kv k8v4` incompatível. 007+010.

**llama-dspine justo?** Não — 005 sem tuning; Strata ~5–9×; sweep. 005.

**Reproduzir?** `configs/strata-iq3_s-262k.json`, âncora, `standard-v1`, `tools/ab_bench.py`. `results/`,`logs/`,`configs/`; sem segredos; rutas originais; números autoritativos.

**Adicionar entrada?** `RULES.md`+`TEMPLATE.md`; raw; nunca inventar; `not measured`; falha *reconhecer*+*fazer*+`class`; append-only; linha `feed.jsonl`; inglês canónico.

**Dados máquina?** `journal/feed.jsonl`; `results/*.json`; `site/data/feed.jsonl`; `sitemap.xml`; `llms.txt`; JSON-LD. `SEO.md`.

**Licença?** [MIT](../../LICENSE). **Mantenedor?** [ildargiv](https://github.com/ildargiv).

**32 GB?** Irmão [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100); ~15.289; ~3,4×.

**Novidades?** `journal/`,`feed.jsonl`. **Atualizado 2026-12-02; última 2026-11-29 (010).** 010 corrige 007 sem mudar números.

# Preguntas frecuentes (ES)

*(Traducción fiel de [`../../FAQ.md`](../../FAQ.md); canónico inglés; no se altera ninguna cifra; términos técnicos verbatim.)*

**¿Qué es AI Flight Log — Tesla V100 SXM2 16 GB?** Registro abierto, append-only, basado en medición de inferencia LLM en una **NVIDIA Tesla V100 de 16 GB** (Volta, `sm_70`). Benchmarks con fecha de **Qwen3.8-Flash-Next IQ3_S** (MoE 78 GB) en **Strata** + tests no-anchor; evidencia en bruto + feed máquina-legible. MIT. [ildargiv](https://github.com/ildargiv).

**¿Puede una V100 de 16 GB ejecutar un modelo de 78 GB?** Sí. Se transmite desde RAM; 16 GB VRAM para caché de expertos + KV + atención + drafter. Contexto **262.144**. ~96 GiB RAM, PCIe 3.0 x16, R580, `sm_70`.

**¿16 vs 32 GB VRAM cambia la velocidad?** Sin pérdida en la línea ancla; se pierde **capacidad de caché de expertos** (4.497 vs ~15.289, ~3,4×). Prefill/decode iguales; cargas de agente diversas sienten la caché menor. **16 GB no cuesta rendimiento, cuesta caché.**

**¿Cuál es la caché de expertos y cuánto en 16 GB?** Caché VRAM de expertos MoE (`--expert-cache auto`). Strata 0.1.60: **4.497 slots / 8,58 GiB** (4.435/8,46 en 0.1.59); Lapilli 4.602/8,82; 32 GB ~15.289. hit ~94–99% (Strata) / ~59–74% (Lapilli).

**¿Qué driver/CUDA para Tesla V100 (sm_70)?** NVIDIA **R580 580.178.04**; última rama Volta; no `-open`; no CUDA 13. CUDA 12.9. PCIe 3.0 x16.

**¿Qué modelo y cuantización?** Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** GGUF (`qwen4exp`, `iq3_s`, 78 GB/2 shards), 262.144, `--kv int8`, DFlash2, `STRATA_ROUTE_PRIOR=1.5`, `--spec 6 --draft-conf 0.7`. API `qwen3.8-flash-next-iq3_s`.

**¿Qué motores se prueban?** Ancla **Strata** 0.1.60 `sm_70`. No-anchor: **Lapilli** 0.4.0 `sm_70` (fork Basalt `ildargiv/lapilli-v100`); **llama.cpp** Unsloth PR #390 `inkling2`; **llama-dspine** (sin tunear); **FBR `v100-unlock`**; **ComfyUI + Qwen Image 2.1**.

**¿"engine class" vs "client class"?** `engine` = timings internos; `client` = TTFT + tok/s HTTP. Nunca mezclados; client prefill < engine. Sin n=4 en idle = observación; <3 tok/s = dentro del ruido.

**¿Benchmark o flight log?** **Flight log**: append-only, evidencia, fallos de primera clase, correcciones nuevas, ancla fija. `journal/feed.jsonl`.

**¿Línea ancla?** V100 SXM2-16GB + Qwen3.8-Flash-Next IQ3_S + 262.144 + `--kv int8` + defaults + `STRATA_ROUTE_PRIOR=1.5`, `strata bench run standard-v1`. RULES #4.

**¿Cuánto contexto? ¿Máx?** Ancla **262.144**; needle ~200.852/207.459 (6/6); Inkling-2-Mini máx real verificado **229.376** (q4_0 `ub32`); Qwen ancla 262.144.

**¿Recall de contexto largo en 16 GB?** Needle 250k/260k × 10/50/90: **6/6**; hit **94–99%** @4.497; sin degradación por profundidad en este test sintético; carga de agente diversa es el riesgo abierto. Entrada 004.

**¿Es seguro overclock de HBM en V100 16GB?** **No.** FBR `v100-unlock` v0.1.2 877,5→1053 MHz +5,5% decode (n=8) pero **2 ECC no corregibles**; restaurado 877,5. Considerar HW degradado. Entrada 009.

**¿Qué causa OOM en 16 GB con Lapilli?** Caché auto ~9,25–9,58 GiB sin VRAM para chunk. Fix `--kv-resident 32768 --vram-reserve-mib 700`. `--kv k8v4` incompatible con `--kv-resident`. Entradas 007+010.

**¿llama-dspine comparado justo?** No — 005 sin tunear; Strata ~5–9×; sweep de seguimiento. Entrada 005.

**¿Reproducir?** `configs/strata-iq3_s-262k.json`, ancla, `strata bench run standard-v1`, `tools/ab_bench.py`. `results/`,`logs/`,`configs/`; sin secretos; rutas originales pueden quedar; números autoritativos.

**¿Añadir entrada?** `RULES.md`+`TEMPLATE.md`; raw primero; nunca inventar; `not measured`; fallo con *cómo reconocer*+*qué hacer*+`class`; append-only; línea `feed.jsonl`; inglés canónico.

**¿Datos máquina-legibles?** `journal/feed.jsonl`; `results/*.json`; `site/data/feed.jsonl`; `sitemap.xml`; `llms.txt`; JSON-LD. `SEO.md`.

**¿Licencia?** [MIT](../../LICENSE). **¿Mantenedor?** [ildargiv](https://github.com/ildargiv).

**¿32 GB?** Hermano [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100); ~15.289; ~3,4×. Linaje en README.

**¿Qué hay de nuevo?** Ver `journal/`,`feed.jsonl`. **Última actualización 2026-12-02; última entrada 2026-11-29 (010).** 010 corrige 007 sin cambiar números.

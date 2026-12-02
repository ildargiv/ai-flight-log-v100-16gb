# AI Flight Log — Tesla V100 SXM2 16 GB (Volta, sm_70): Qwen3.8-Flash-Next IQ3_S en Strata

> **Un registro de vuelo (flight log) abierto, append-only (solo se añade) y basado en medición para inferencia de LLM en una NVIDIA Tesla V100 de 16 GB.**
> Benchmarks con fecha, centrados en la medición, de **Qwen3.8-Flash-Next IQ3_S** — un modelo Mixture-of-Experts de 78 GB con 512 expertos / 10 activos por token que **no** cabe en 16 GB de VRAM — sobre el motor de inferencia **Strata**. Cada número enlaza a evidencia en bruto. Los fallos son entradas de primera clase. Licencia MIT.

**Respuesta corta:** una Tesla V100 SXM2 de 16 GB (Volta, `sm_70`) ejecuta Qwen3.8-Flash-Next IQ3_S con contexto completo de 262.144 tokens sin penalización de rendimiento frente a la tarjeta de 32 GB — **16 GB no cuesta velocidad, cuesta tamaño de caché de expertos.** En Strata 0.1.60 la caché de expertos contiene **4.497 slots / 8,58 GiB** (vs ~15.289 slots en una de 32 GB, ~3,4×); prefill y decode quedan en la misma banda. El recall de contexto largo se mantiene: test needle **6/6** en ~201k–207k tokens, hit rate de expertos **94–99%**.

- **Qué es:** flight log, no un benchmark de una sola pasada — entradas con fecha, append-only, resultados + logs + configs en bruto.
- **Línea ancla (comparable en el tiempo):** una Tesla V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · contexto 262.144 · `--kv int8` · valores por defecto del motor · `STRATA_ROUTE_PRIOR=1.5`.
- **Reglas:** [`RULES.md`](../../RULES.md) · **Plantilla:** [`TEMPLATE.md`](../../TEMPLATE.md) · **Terminología:** [`GLOSSARY.md`](../../GLOSSARY.md) · **FAQ:** [`FAQ.md`](FAQ.md)
- **Índice + feed máquina-legible:** [`journal/README.md`](../../journal/README.md) · [`journal/feed.jsonl`](../../journal/feed.jsonl)
- **Mantenedor:** [ildargiv](https://github.com/ildargiv) (Ildar Gaisin) · **Licencia:** [MIT](../../LICENSE)
- **Idioma canónico:** inglés (US). Los números están estandarizados; las unidades son explícitas. **Esta es una traducción fiel; no se altera ninguna cifra.** Originales en `../../`. Fragmentos en idioma original en `logs/` en bruto se conservan verbatim.

**Última actualización:** 2026-12-02 · **Última entrada del diario:** [010](../../journal/entries/010.md) (2026-11-29) · **Inicio:** 2026-11-18 · **Entradas:** 10

---

## Qué es esto

`ai-flight-log-v100-16gb` es un **diario de ingeniería centrado en la medición** para ejecutar un gran modelo de lenguaje **Mixture-of-Experts (MoE)** en una **única GPU de centro de datos de clase consumer de 16 GB** (NVIDIA Tesla V100 SXM2 16 GB, arquitectura Volta, capacidad de cómputo `sm_70`).

La mayoría de las guías de inferencia LLM asumen que el modelo cabe en VRAM. Aquí deliberadamente no: un modelo de 78 GB se transmite desde RAM del sistema con una **caché de expertos** en VRAM, y la pregunta interesante es *qué cambia cuando la tarjeta tiene la mitad de VRAM y el modelo aún no cabe?*

No es un benchmark de marketing ni una clasificación; es un registro en ejecución de qué se intentó, qué funcionó, qué falló, por qué y cómo reproducirlo.

## Conclusiones clave

1. **16 GB no cuesta rendimiento; cuesta caché.** En la línea ancla, prefill y decode en una V100 de 16 GB están en la misma banda que la de 32 GB (mismo ancho de banda HBM2); la caché de expertos es más pequeña (4.497 vs ~15.289 slots, ~3,4×).
2. **Un modelo de 78 GB funciona en 16 GB de VRAM.** Qwen3.8-Flash-Next IQ3_S (78 GB, 2 shards, GGUF `qwen4exp`) se transmite desde RAM; 16 GB de VRAM van a caché de expertos + KV + pesos de atención + drafter. Contexto completo de 262.144 tokens.
3. **El contexto largo se mantiene.** Needle 250k/260k × 10/50/90%: **6/6**; hit **94–99%** @ 4.497 slots.
4. **El auto-tuning no encuentra nada en 16 GB.** "tus ajustes actuales ya son los más rápidos"; preset `iq3_s-262k-v100`.
5. **Actualizaciones del motor seguras y pequeñas.** Strata 0.1.59→0.1.60 + control 0.1.61; caché **+1,4%** (4.435→4.497).
6. **Segunda línea de motor funciona.** Lapilli 0.4.0 `sm_70` (fork Basalt); OOM en 16 GB causa + fix `--kv-resident 32768 --vram-reserve-mib 700`; 4.602 slots / 8,82 GiB; hit ~59–74%.
7. **Un segundo modelo más ligero cabe.** Inkling-2-Mini UD-IQ3_XXS (~10,9 GiB) en Unsloth llama.cpp `sm_70` (PR #390): ~90 pp / ~35,8 tg t/s; máx. ctx real verificado **229.376** q4_0 KV `-ub 32`.
8. **El overclock de HBM es inseguro aquí.** FBR `v100-unlock` 877,5→1053 MHz +5,5% decode pero **dos eventos ECC no corregibles**; restaurado. **No recomendado.**
9. **Dos clases de números nunca se mezclan.** `engine` vs `client`.

## Hardware y software

| Componente | Detalle (como se registró) |
| --- | --- |
| **GPU** | NVIDIA **Tesla V100-SXM2-16GB**, GV100, **16.384 MiB** HBM2, adaptador SXM2→PCIe. Capacidad **`sm_70`** (Volta). |
| **PCIe** | **PCIe 3.0 x16** (`gen 3 / 16 lanes`, actual = máx, sin downgrade). |
| **ECC** | Activada, **0 errores** en la línea ancla. (El test de overclock produjo 2 eventos ECC no corregibles; el stock se restaura limpio.) |
| **Límite de energía** | **300 W** (HBM stock 877,5 MHz). Sin salidas de vídeo (solo cómputo); escritorio en iGPU Ryzen. |
| **CPU** | AMD Ryzen 5 5600G (6c/12t, Cezanne iGPU, AVX2, sin AVX-512). |
| **RAM** | 96 GiB nominal (90,3 GiB meminfo). Entradas 001–008: 96 GiB; **009 registra 74 GiB** (2026-11-28, *cambio de hardware no verificado*). |
| **Almacenamiento** | Samsung 980 500 GB NVMe (~102 GiB libres; ~99 GiB tras limpieza). |
| **SO** | Ubuntu 22.04.5, kernel 6.8.0-149-generic. |
| **Driver** | NVIDIA **580.178.04**. R580 es la **última rama con Volta**; `-open` es Turing+. |
| **CUDA** | 12.9 (`linux-x86_64-cuda-cuda12`; no CUDA 13 para `sm_70`). |
| **Motor Strata** | app **0.2.15**, control **0.1.61**, motor **0.1.60** (`09b603886925+cuda12.9`, `sm_60/61/70/75/80/86/89`, min driver 575.51), feed firmado seq 127. Anterior **0.1.59** para rollback. |
| **Lapilli** | Lapilli **0.4.0 `sm_70`** (fork Basalt [`ildargiv/lapilli-v100`](https://github.com/ildargiv/lapilli-v100)). No-anchor. |
| **llama.cpp** | fork Unsloth PR **#390** (`mtp-fixes`, `b1-8aa2f23`, CUDA `sm_70`) `inkling2`. No-anchor. |

## Modelo y configuración

Qwen3.8-Flash-Next GSQ-RCO **IQ3_S**; GGUF `qwen4exp`; 2 shards (54,8+28,8 GB); **78 GB**; pack `iq3_s`; 48 capas; **512 expertos / 10 activos**; expert FFN 640; shared FFN 640; hidden 2560; 24 heads / 2 KV; contexto nativo **262.144**; `--kv int8 --kv-resident 32768`; `--expert-cache auto` → **4.497 slots / 8,58 GiB**; DFlash2 `--spec 6 --draft-conf 0.7`; `STRATA_ROUTE_PRIOR=1.5`; API `qwen3.8-flash-next-iq3_s`. El modelo no cabe en 16 GB pero no hace falta: **78 GB en 16 GB → la caché de expertos es el producto.**

## Metodología

Dos capas etiquetadas, **nunca mezcladas** (RULES #6): **`engine`** (`strata bench run standard-v1`, `prompt … reused + … read`, perf llama.cpp) vs **`client`** (`tools/ab_bench.py` HTTP streaming, `temperature 0`, **TTFT** + tok/s; prefill client < engine). Línea ancla fija; **n=4 repeticiones** en servidor idle; **<3 tok/s = dentro del ruido**; `under-traffic`; comparaciones con 32 GB al [repo hermano](https://github.com/ildargiv/ai-flight-log-v100); **publicar solo con datos en bruto**; `not measured`; correcciones = nuevas entradas `correction`; append-only.

## Línea ancla

V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · `--max-context 262144` · `--kv int8 --kv-resident 32768` · `--expert-cache auto` · DFlash2 `--spec 6 --draft-conf 0.7` · `STRATA_ROUTE_PRIOR=1.5` · Strata 0.1.60 · `strata bench run standard-v1` · 300 W · PCIe 3.0 x16 · ECC. Configs: `configs/strata-iq3_s-262k.json`, `configs/strata-iq3_s-262k.choices.json`.

## Índice de resultados

Ver tabla completa en [`../README.md`](../../README.md#results-index) / [`journal/README.md`](../../journal/README.md). Entradas 001–010; feed [`journal/feed.jsonl`](../../journal/feed.jsonl).

**Resultado principal:** **16 GB no cuesta rendimiento, cuesta caché.** 4.497 (0.1.60) / 4.435 (0.1.59) / 4.602 (Lapilli); 32 GB hermano ~15.289 (~3.4×); no mezclar 11.963 no controlado (~2,7×); needle 6/6; hit 94–99%; contexto 262.144. Entradas 006–010 segunda línea Lapilli/Basalt, Inkling-2-Mini, overclock HBM, corrección — todas no-anchor.

## Licencia y cita

[MIT](../../LICENSE) © 2026 Ildar Gaisin. Cita ver English canonical `README.md`. Traducción fiel; sin alterar cifras; sin inventar datos.

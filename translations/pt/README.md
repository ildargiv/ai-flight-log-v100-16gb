# AI Flight Log — Tesla V100 SXM2 16 GB (Volta, sm_70): Qwen3.8-Flash-Next IQ3_S no Strata

> **Um registro de voo (flight log) aberto, append-only (só se acrescenta) e baseado em medição para inferência de LLM numa NVIDIA Tesla V100 de 16 GB.**
> Benchmarks com data, centrados em medição, de **Qwen3.8-Flash-Next IQ3_S** — modelo Mixture-of-Experts de 78 GB com 512 especialistas / 10 ativos por token que **não** cabe em 16 GB de VRAM — no motor **Strata**. Cada número liga a evidência bruta. Falhas são entradas de primeira classe. Licença MIT.

**Resposta curta:** uma Tesla V100 SXM2 de 16 GB (Volta, `sm_70`) executa Qwen3.8-Flash-Next IQ3_S com contexto completo de 262.144 tokens sem penalização face à placa de 32 GB — **16 GB não custa velocidade, custa tamanho de cache de especialistas.** No Strata 0.1.60 a cache de especialistas tem **4.497 slots / 8,58 GiB** (vs ~15.289 numa de 32 GB, ~3,4×); prefill e decode na mesma banda. Recall de contexto longo mantém-se: needle **6/6** em ~201k–207k tokens, hit rate **94–99%**.

- **O que é:** flight log, não benchmark único — entradas com data, append-only, resultados + logs + configs brutos.
- **Linha âncora (comparável no tempo):** uma Tesla V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · contexto 262.144 · `--kv int8` · defeitos do motor · `STRATA_ROUTE_PRIOR=1.5`.
- **Regras:** [`RULES.md`](../../RULES.md) · **Modelo:** [`TEMPLATE.md`](../../TEMPLATE.md) · **Terminologia:** [`GLOSSARY.md`](../../GLOSSARY.md) · **FAQ:** [`FAQ.md`](FAQ.md)
- **Índice + feed legível por máquina:** [`journal/README.md`](../../journal/README.md) · [`journal/feed.jsonl`](../../journal/feed.jsonl)
- **Mantenedor:** [ildargiv](https://github.com/ildargiv) (Ildar Gaisin) · **Licença:** [MIT](../../LICENSE)
- **Canónico:** inglês (US). Números padronizados; unidades explícitas. **Tradução fiel; nenhuma cifra alterada.** Originais em `../../`. Fragmentos em idioma original em `logs/` brutos preservados.

**Atualizado:** 2026-12-02 · **Última entrada:** [010](../../journal/entries/010.md) (2026-11-29) · **Início:** 2026-11-18 · **Entradas:** 10

---

## O que é isto

`ai-flight-log-v100-16gb` é um **diário de engenharia centrado em medição** para correr um grande modelo de linguagem **Mixture-of-Experts (MoE)** numa **única GPU de classe consumer de 16 GB** (NVIDIA Tesla V100 SXM2 16 GB, Volta, `sm_70`).

A maioria dos guias assume que o modelo cabe em VRAM. Aqui deliberadamente não: modelo de 78 GB transmitido da RAM com cache de especialistas em VRAM; pergunta *o que muda quando a placa tem metade da VRAM e o modelo não cabe?*

Não é benchmark de marketing; é registo do que se tentou, funcionou, falhou, porquê e como reproduzir.

## Conclusões-chave

1. **16 GB não custa desempenho; custa cache.** Linha âncora prefill/decode na mesma banda que 32 GB (mesma largura HBM2); cache menor (4.497 vs ~15.289, ~3,4×).
2. **Modelo de 78 GB em 16 GB VRAM.** Qwen3.8-Flash-Next IQ3_S (78 GB, 2 shards, `qwen4exp`) transmitido da RAM; 16 GB para cache + KV + atenção + drafter. Contexto 262.144.
3. **Contexto longo mantém-se.** Needle 250k/260k × 10/50/90: **6/6**; hit **94–99%** @4.497.
4. **Auto-tuning nada encontra em 16 GB.** "definições já são as mais rápidas"; preset `iq3_s-262k-v100`.
5. **Atualizações do motor seguras e pequenas.** Strata 0.1.59→0.1.60 + control 0.1.61; cache **+1,4%** (4.435→4.497).
6. **Segunda linha de motor funciona.** Lapilli 0.4.0 `sm_70` (fork Basalt); OOM 16 GB causa + fix `--kv-resident 32768 --vram-reserve-mib 700`; 4.602 / 8,82 GiB; hit ~59–74%.
7. **Segundo modelo mais leve cabe.** Inkling-2-Mini UD-IQ3_XXS (~10,9 GiB) Unsloth llama.cpp `sm_70` (PR #390): ~90 pp / ~35,8 tg t/s; máx. ctx real verificado **229.376** q4_0 `-ub 32`.
8. **Overclock HBM inseguro.** FBR `v100-unlock` 877,5→1053 MHz +5,5% mas **2 ECC não corrigíveis**; restaurado. **Não recomendado.**
9. **Duas classes de números nunca se misturam.** `engine` vs `client`.

## Hardware e software

| Componente | Detalhe |
| --- | --- |
| **GPU** | NVIDIA **Tesla V100-SXM2-16GB**, GV100, **16.384 MiB** HBM2, adaptador SXM2→PCIe. **`sm_70`** Volta. |
| **PCIe** | **PCIe 3.0 x16** (`gen 3/16`, atual=máx). |
| **ECC** | Ativada, **0 erros** âncora. (teste OC produziu 2 ECC não corrigíveis; stock restaura.) |
| **Energia** | **300 W** (HBM stock 877,5 MHz). Sem vídeo; ambiente de trabalho na iGPU Ryzen. |
| **CPU** | AMD Ryzen 5 5600G (6c/12t, Cezanne, AVX2, sem AVX-512). |
| **RAM** | 96 GiB (90,3 meminfo); **009 regista 74 GiB** (não verificado). |
| **Armazenamento** | Samsung 980 500 GB NVMe (~102/~99 GiB livres). |
| **SO** | Ubuntu 22.04.5, kernel 6.8.0-149-generic. |
| **Driver** | NVIDIA **580.178.04**. R580 última com Volta; `-open` Turing+. |
| **CUDA** | 12.9 (`linux-x86_64-cuda-cuda12`; não CUDA 13). |
| **Strata** | app **0.2.15**, control **0.1.61**, motor **0.1.60** (`09b603886925+cuda12.9`, `sm_60/61/70/75/80/86/89`, min 575.51), feed assinado seq 127. Anterior **0.1.59** rollback. |
| **Lapilli** | Lapilli **0.4.0 `sm_70`** (fork Basalt). No-anchor. |
| **llama.cpp** | fork Unsloth PR **#390** `inkling2`. No-anchor. |

## Modelo e configuração

Qwen3.8-Flash-Next GSQ-RCO **IQ3_S**; GGUF `qwen4exp`; 2 shards (54,8+28,8 GB); **78 GB**; `iq3_s`; 48 camadas; **512 especialistas / 10 ativos**; expert FFN 640; shared FFN 640; hidden 2560; 24 heads / 2 KV; contexto nativo **262.144**; `--kv int8 --kv-resident 32768`; `--expert-cache auto` → **4.497 / 8,58 GiB**; DFlash2 `--spec 6 --draft-conf 0.7`; `STRATA_ROUTE_PRIOR=1.5`; API `qwen3.8-flash-next-iq3_s`. Não cabe em 16 GB mas não precisa: **78 GB em 16 GB → a cache é o produto.**

## Metodologia

Duas camadas etiquetadas, **nunca misturadas** (RULES #6): **`engine`** (`standard-v1`, `prompt … reused + … read`, perf llama.cpp) vs **`client`** (`tools/ab_bench.py` HTTP streaming, `temperature 0`, **TTFT** + tok/s; client prefill < engine). Linha âncora; **n=4** idle; **<3 tok/s ruído**; `under-traffic`; comparação 32 GB ao [repo irmão](https://github.com/ildargiv/ai-flight-log-v100); **publicar só com dados brutos**; `not measured`; correções novas `correction`; append-only.

## Linha âncora

V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · `--max-context 262144` · `--kv int8 --kv-resident 32768` · `--expert-cache auto` · DFlash2 `--spec 6 --draft-conf 0.7` · `STRATA_ROUTE_PRIOR=1.5` · Strata 0.1.60 · `standard-v1` · 300 W · PCIe 3.0 x16 · ECC. `configs/strata-iq3_s-262k.json`, `configs/strata-iq3_s-262k.choices.json`.

## Índice de resultados

Tabela completa em [`../README.md`](../../README.md#results-index) / [`journal/README.md`](../../journal/README.md). 001–010; feed [`journal/feed.jsonl`](../../journal/feed.jsonl).

**Principal:** **16 GB não custa desempenho, custa cache.** 4.497 / 4.435 / 4.602; irmão 32 GB ~15.289 (~3,4×); não misturar 11.963 (~2,7×); needle 6/6; hit 94–99%; 262.144. 006–010 segunda linha Lapilli/Basalt, Inkling-2-Mini, OC HBM, correção — no-anchor.

## Licença e citação

[MIT](../../LICENSE) © 2026 Ildar Gaisin. Citação: `README.md` canónico. Tradução fiel; sem alterar cifras; sem inventar dados.

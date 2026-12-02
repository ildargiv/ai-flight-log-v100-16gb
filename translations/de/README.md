# AI Flight Log — Tesla V100 SXM2 16 GB (Volta, sm_70): Qwen3.8-Flash-Next IQ3_S auf Strata

> **Ein offenes, append-only (nur anhängendes), messbasiertes Flugprotokoll (flight log) für LLM-Inferenz auf einer NVIDIA Tesla V100 mit 16 GB.**
> Datierte, messorientierte Benchmarks von **Qwen3.8-Flash-Next IQ3_S** — ein 78-GB-Mixture-of-Experts-Modell mit 512 Experten / 10 aktiven pro Token, das **nicht** in 16 GB VRAM passt — auf der Engine **Strata**. Jede Zahl verweist auf Rohdaten. Fehler sind Einträge erster Klasse. MIT-Lizenz.

**Kurzantwort:** Eine Tesla V100 SXM2 mit 16 GB (Volta, `sm_70`) führt Qwen3.8-Flash-Next IQ3_S mit vollem Kontext von 262.144 Tokens ohne Leistungseinbuße gegenüber der 32-GB-Karte aus — **16 GB kostet nicht Geschwindigkeit, sondern Experten-Cache-Größe.** Auf Strata 0.1.60 fasst der Experten-Cache **4.497 Slots / 8,58 GiB** (vs ~15.289 bei 32 GB, ~3,4×); Prefill und Decode in derselben Bahn. Langkontext-Recall hält: Needle **6/6** bei ~201k–207k Tokens, Hit Rate **94–99 %**.

- **Was:** Flight Log, kein Einmal-Benchmark — datierte, append-only Einträge, Roh-Resultate + Logs + Configs.
- **Ankerlinie (über Zeit vergleichbar):** eine Tesla V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · Kontext 262.144 · `--kv int8` · Engine-Defaults · `STRATA_ROUTE_PRIOR=1.5`.
- **Regeln:** [`RULES.md`](../../RULES.md) · **Vorlage:** [`TEMPLATE.md`](../../TEMPLATE.md) · **Terminologie:** [`GLOSSARY.md`](../../GLOSSARY.md) · **FAQ:** [`FAQ.md`](FAQ.md)
- **Index + maschinenlesbarer Feed:** [`journal/README.md`](../../journal/README.md) · [`journal/feed.jsonl`](../../journal/feed.jsonl)
- **Maintainer:** [ildargiv](https://github.com/ildargiv) (Ildar Gaisin) · **Lizenz:** [MIT](../../LICENSE)
- **Kanonisch:** Englisch (US). Standardisierte Zahlen; explizite Einheiten. **Treue Übersetzung; keine Zahl geändert.** Originale unter `../../`. Originalsprachliche Fragmente in rohen `logs/` bleiben verbatim.

**Aktualisiert:** 2026-12-02 · **Letzter Eintrag:** [010](../../journal/entries/010.md) (2026-11-29) · **Start:** 2026-11-18 · **Einträge:** 10

---

## Was ist das

`ai-flight-log-v100-16gb` ist ein **auf Messung ausgerichtetes Engineering-Tagebuch**, um ein großes **Mixture-of-Experts (MoE)**-Sprachmodell auf einer **einzelnen 16-GB-Consumer-class-Datacenter-GPU** (NVIDIA Tesla V100 SXM2 16 GB, Volta, `sm_70`) zu betreiben.

Die meisten LLM-Leitfäden nehmen an, das Modell passt in VRAM. Hier nicht: ein 78-GB-Modell wird aus System-RAM gestreamt mit einem VRAM-Experten-Cache; die Frage ist *was ändert sich, wenn die Karte halb so viel VRAM hat und das Modell immer noch nicht passt?*

Kein Marketing-Benchmark; ein laufendes Protokoll dessen, was versucht, geklappt, gescheitert wurde, warum und wie reproduzieren.

## Kernaussagen

1. **16 GB kostet keine Leistung; es kostet Cache.** Ankerlinie Prefill/Decode wie 32 GB (gleiche HBM2-Bandbreite); kleinerer Cache (4.497 vs ~15.289, ~3,4×).
2. **78-GB-Modell auf 16 GB VRAM.** Qwen3.8-Flash-Next IQ3_S (78 GB, 2 Shards, `qwen4exp`) aus RAM gestreamt; 16 GB für Cache + KV + Attention + Drafter. Kontext 262.144.
3. **Langkontext hält.** Needle 250k/260k × 10/50/90: **6/6**; hit **94–99 %** @4.497.
4. **Auto-Tuning findet auf 16 GB nichts.** "Einstellungen schon am schnellsten"; Preset `iq3_s-262k-v100`.
5. **Engine-Updates sicher & klein.** Strata 0.1.59→0.1.60 + Control 0.1.61; Cache **+1,4 %** (4.435→4.497).
6. **Zweite Engine-Linie funktioniert.** Lapilli 0.4.0 `sm_70` (Basalt-Fork); 16-GB-OOM-Ursache + Fix `--kv-resident 32768 --vram-reserve-mib 700`; 4.602 / 8,82 GiB; hit ~59–74 %.
7. **Leichteres zweites Modell passt.** Inkling-2-Mini UD-IQ3_XXS (~10,9 GiB) Unsloth llama.cpp `sm_70` (PR #390): ~90 pp / ~35,8 tg t/s; max. reale verifizierte ctx **229.376** q4_0 `-ub 32`.
8. **HBM-Overclock unsicher.** FBR `v100-unlock` 877,5→1053 MHz +5,5 % aber **2 unkorrigierbare ECC**; zurück. **Nicht empfohlen.**
9. **Zwei Zahlenklassen nie mischen.** `engine` vs `client`.

## Hardware & Software

| Komponente | Detail |
| --- | --- |
| **GPU** | NVIDIA **Tesla V100-SXM2-16GB**, GV100, **16.384 MiB** HBM2, SXM2→PCIe-Adapter. **`sm_70`** Volta. |
| **PCIe** | **PCIe 3.0 x16** (`gen 3/16`, aktuell=max). |
| **ECC** | aktiv, **0 Fehler** Anker. (OC-Test → 2 unkorrigierbare ECC; Stock stellt sauber.) |
| **Leistung** | **300 W** (HBM Stock 877,5 MHz). Kein Video; Desktop auf Ryzen-iGPU. |
| **CPU** | AMD Ryzen 5 5600G (6c/12t, Cezanne, AVX2, kein AVX-512). |
| **RAM** | 96 GiB (90,3 meminfo); **009 verzeichnet 74 GiB** (ungeprüft). |
| **Speicher** | Samsung 980 500 GB NVMe (~102/~99 GiB frei). |
| **OS** | Ubuntu 22.04.5, Kernel 6.8.0-149-generic. |
| **Treiber** | NVIDIA **580.178.04**. R580 letzte mit Volta; `-open` Turing+. |
| **CUDA** | 12.9 (`linux-x86_64-cuda-cuda12`; kein CUDA 13). |
| **Strata** | app **0.2.15**, control **0.1.61**, Engine **0.1.60** (`09b603886925+cuda12.9`, `sm_60/61/70/75/80/86/89`, min 575.51), signierter Feed seq 127. Vorher **0.1.59** Rollback. |
| **Lapilli** | Lapilli **0.4.0 `sm_70`** (Basalt-Fork). No-anchor. |
| **llama.cpp** | Unsloth-Fork PR **#390** `inkling2`. No-anchor. |

## Modell & Konfiguration

Qwen3.8-Flash-Next GSQ-RCO **IQ3_S**; GGUF `qwen4exp`; 2 Shards (54,8+28,8 GB); **78 GB**; `iq3_s`; 48 Schichten; **512 Experten / 10 aktiv**; expert FFN 640; shared FFN 640; hidden 2560; 24 heads / 2 KV; nativer Kontext **262.144**; `--kv int8 --kv-resident 32768`; `--expert-cache auto` → **4.497 / 8,58 GiB**; DFlash2 `--spec 6 --draft-conf 0.7`; `STRATA_ROUTE_PRIOR=1.5`; API `qwen3.8-flash-next-iq3_s`. Passt nicht in 16 GB, muss nicht: **78 GB in 16 GB → der Cache ist das Produkt.**

## Methode

Zwei gekennzeichnete Schichten, **nie gemischt** (RULES #6): **`engine`** (`standard-v1`, `prompt … reused + … read`, llama.cpp-perf) vs **`client`** (`tools/ab_bench.py` HTTP-Streaming, `temperature 0`, **TTFT** + tok/s; client prefill < engine). Feste Ankerlinie; **n=4** idle; **<3 tok/s Rauschen**; `under-traffic`; 32-GB-Vergleich zum [Schwester-Repo](https://github.com/ildargiv/ai-flight-log-v100); **nur mit Rohdaten veröffentlichen**; `not measured`; Korrekturen neue `correction`; append-only.

## Ankerlinie

V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · `--max-context 262144` · `--kv int8 --kv-resident 32768` · `--expert-cache auto` · DFlash2 `--spec 6 --draft-conf 0.7` · `STRATA_ROUTE_PRIOR=1.5` · Strata 0.1.60 · `standard-v1` · 300 W · PCIe 3.0 x16 · ECC. `configs/strata-iq3_s-262k.json`, `configs/strata-iq3_s-262k.choices.json`.

## Ergebnis-Index

Volle Tabelle in [`../README.md`](../../README.md#results-index) / [`journal/README.md`](../../journal/README.md). 001–010; Feed [`journal/feed.jsonl`](../../journal/feed.jsonl).

**Hauptaussage:** **16 GB kostet keine Leistung, kostet Cache.** 4.497 / 4.435 / 4.602; 32-GB-Schwester ~15.289 (~3,4×); nicht mit 11.963 mischen (~2,7×); needle 6/6; hit 94–99 %; 262.144. 006–010 zweite Linie Lapilli/Basalt, Inkling-2-Mini, HBM-OC, Korrektur — no-anchor.

## Lizenz & Zitation

[MIT](../../LICENSE) © 2026 Ildar Gaisin. Zitation: kanonisches `README.md`. Treue Übersetzung; keine Zahl geändert; nichts erfunden.

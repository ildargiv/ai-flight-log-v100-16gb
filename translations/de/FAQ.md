# FAQ (DE)

*(Treue Übersetzung von [`../../FAQ.md`](../../FAQ.md); kanonisch Englisch; keine Zahl geändert; technische Begriffe verbatim.)*

**Was ist AI Flight Log — Tesla V100 SXM2 16 GB?** Offenes, append-only, messbasiertes LLM-Inferenz-Protokoll auf **NVIDIA Tesla V100 16 GB** (Volta, `sm_70`). Datierte Benchmarks **Qwen3.8-Flash-Next IQ3_S** (MoE 78 GB) auf **Strata** + No-anchor-Tests; Rohdaten + Maschinen-Feed. MIT. [ildargiv](https://github.com/ildargiv).

**Kann eine 16-GB-V100 ein 78-GB-Modell laufen lassen?** Ja. Aus RAM gestreamt; 16 GB VRAM für Cache + KV + Attention + Drafter. Kontext **262.144**. ~96 GiB RAM, PCIe 3.0 x16, R580, `sm_70`.

**16 vs 32 GB VRAM ändert Geschwindigkeit?** Kein Verlust auf Anker; verloren geht **Cache-Kapazität** (4.497 vs ~15.289, ~3,4×). Prefill/decode gleich; diverse Agentenlast spürt kleineren Cache. **16 GB kostet keine Leistung, kostet Cache.**

**Was ist Experten-Cache und Größe auf 16 GB?** VRAM-Cache MoE (`--expert-cache auto`). Strata 0.1.60 **4.497 / 8,58 GiB** (4.435/8,46 0.1.59); Lapilli 4.602/8,82; 32 GB ~15.289. hit ~94–99 % / ~59–74 %.

**Welcher Treiber/CUDA für Tesla V100 (sm_70)?** NVIDIA **R580 580.178.04**; letzte Volta; nicht `-open`; nicht CUDA 13. CUDA 12.9. PCIe 3.0 x16.

**Welches Modell & Quantization?** Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** GGUF (`qwen4exp`,`iq3_s`,78 GB/2), 262.144, `--kv int8`, DFlash2, `STRATA_ROUTE_PRIOR=1.5`, `--spec 6 --draft-conf 0.7`. API `qwen3.8-flash-next-iq3_s`.

**Welche Engines getestet?** Anker **Strata** 0.1.60 `sm_70`. No-anchor: **Lapilli** 0.4.0 `sm_70` (`ildargiv/lapilli-v100`); **llama.cpp** Unsloth PR #390 `inkling2`; **llama-dspine**; **FBR `v100-unlock`**; **ComfyUI + Qwen Image 2.1**.

**„engine class" vs „client class"?** `engine` intern; `client` TTFT + tok/s HTTP. Nie gemischt; client prefill < engine. Ohne n=4 idle = Beobachtung; <3 tok/s Rauschen.

**Benchmark oder Flight Log?** **Flight Log**: append-only, Rohdaten, Fehler 1. Klasse, neue Korrekturen, Anker. `journal/feed.jsonl`.

**Ankerlinie?** V100 SXM2-16GB + Qwen3.8-Flash-Next IQ3_S + 262.144 + `--kv int8` + Defaults + `STRATA_ROUTE_PRIOR=1.5`, `standard-v1`. RULES #4.

**Wie viel Kontext? Max?** Anker **262.144**; Needle ~200.852/207.459 (6/6); Inkling-2-Mini max real verifiziert **229.376** (q4_0 `ub32`); Qwen 262.144.

**Langkontext-Recall auf 16 GB?** Needle 250k/260k × 10/50/90 **6/6**; hit **94–99 %** @4.497; keine Tiefen-Degradation in diesem Test; diverse Agentenlast Risiko. 004.

**HBM-Overclock sicher auf V100 16 GB?** **Nein.** FBR `v100-unlock` v0.1.2 877,5→1053 +5,5 % aber **2 unkorrigierbare ECC**; zurück. HW als degradiert. 009.

**Ursache OOM auf 16 GB mit Lapilli?** auto ~9,25–9,58 GiB ohne VRAM für Chunk. `--kv-resident 32768 --vram-reserve-mib 700`. `--kv k8v4` inkompatibel. 007+010.

**llama-dspine fair verglichen?** Nein — 005 ungetunt; Strata ~5–9×; Sweep. 005.

**Reproduzieren?** `configs/strata-iq3_s-262k.json`, Anker, `standard-v1`, `tools/ab_bench.py`. `results/`,`logs/`,`configs/`; keine Secrets; Originalpfade; autoritative Zahlen.

**Eintrag hinzufügen?** `RULES.md`+`TEMPLATE.md`; raw; nie erfinden; `not measured`; Fehler *erkennen*+*tun*+`class`; append-only; `feed.jsonl`; kanonisches Englisch.

**Maschinen-Daten?** `journal/feed.jsonl`; `results/*.json`; `site/data/feed.jsonl`; `sitemap.xml`; `llms.txt`; JSON-LD. `SEO.md`.

**Lizenz?** [MIT](../../LICENSE). **Maintainer?** [ildargiv](https://github.com/ildargiv).

**32 GB?** Schwester [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100); ~15.289; ~3,4×.

**Neu?** `journal/`,`feed.jsonl`. **Aktualisiert 2026-12-02; letzte 2026-11-29 (010).** 010 korrigiert 007 ohne Zahlenänderung.

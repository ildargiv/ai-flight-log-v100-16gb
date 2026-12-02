# FAQ (FR)

*(Traduction fidèle de [`../../FAQ.md`](../../FAQ.md) ; canonique anglais ; aucun chiffre modifié ; termes techniques verbatim.)*

**Qu'est-ce qu'AI Flight Log — Tesla V100 SXM2 16 Go ?** Carnet ouvert, append-only, fondé sur la mesure d'inférence LLM sur **NVIDIA Tesla V100 16 Go** (Volta, `sm_70`). Benchmarks datés **Qwen3.8-Flash-Next IQ3_S** (MoE 78 Go) sur **Strata** + tests no-anchor ; preuves brutes + flux machine. MIT. [ildargiv](https://github.com/ildargiv).

**Une V100 16 Go peut-elle exécuter un modèle 78 Go ?** Oui. Transmis depuis la RAM ; 16 Go VRAM pour cache + KV + attention + drafter. Contexte **262 144**. ~96 Gio RAM, PCIe 3.0 x16, R580, `sm_70`.

**16 vs 32 Go VRAM change la vitesse ?** Sans perte sur l'ancrage ; on perd la **capacité de cache** (4 497 vs ~15 289, ~3,4×). Prefill/decode identiques ; charge agent diverse sent le cache. **16 Go ne coûte pas de performance, cela coûte le cache.**

**Qu'est-ce que le cache d'experts et taille sur 16 Go ?** Cache VRAM MoE (`--expert-cache auto`). Strata 0.1.60 **4 497 / 8,58 Gio** (4 435/8,46 0.1.59) ; Lapilli 4 602/8,82 ; 32 Go ~15 289. hit ~94–99 % / ~59–74 %.

**Quel driver/CUDA pour Tesla V100 (sm_70) ?** NVIDIA **R580 580.178.04** ; dernière Volta ; pas `-open` ; pas CUDA 13. CUDA 12.9. PCIe 3.0 x16.

**Quel modèle et quantization ?** Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** GGUF (`qwen4exp`,`iq3_s`,78 Go/2), 262 144, `--kv int8`, DFlash2, `STRATA_ROUTE_PRIOR=1.5`, `--spec 6 --draft-conf 0.7`. API `qwen3.8-flash-next-iq3_s`.

**Quels moteurs testés ?** Ancre **Strata** 0.1.60 `sm_70`. No-anchor : **Lapilli** 0.4.0 `sm_70` (`ildargiv/lapilli-v100`) ; **llama.cpp** Unsloth PR #390 `inkling2` ; **llama-dspine** ; **FBR `v100-unlock`** ; **ComfyUI + Qwen Image 2.1**.

**« engine class » vs « client class » ?** `engine` interne ; `client` TTFT + tok/s HTTP. Jamais mélangés ; client prefill < engine. Sans n=4 idle = observation ; <3 tok/s bruit.

**Benchmark ou flight log ?** **Flight log** : append-only, preuves, échecs 1re classe, corrections nouvelles, ancre. `journal/feed.jsonl`.

**Ligne d'ancrage ?** V100 SXM2-16GB + Qwen3.8-Flash-Next IQ3_S + 262 144 + `--kv int8` + défauts + `STRATA_ROUTE_PRIOR=1.5`, `standard-v1`. RULES #4.

**Quel contexte ? Max ?** Ancre **262 144** ; needle ~200 852/207 459 (6/6) ; Inkling-2-Mini max réel vérifié **229 376** (q4_0 `ub32`) ; Qwen 262 144.

**Rappel long contexte sur 16 Go ?** Needle 250k/260k × 10/50/90 **6/6** ; hit **94–99 %** @4 497 ; pas de dégradation par profondeur sur ce test ; charge agent diverse risque. 004.

**Overclock HBM sûr sur V100 16 Go ?** **Non.** FBR `v100-unlock` v0.1.2 877,5→1053 +5,5 % mais **2 ECC non corrigibles** ; restauré. HW dégradé. 009.

**Cause OOM sur 16 Go avec Lapilli ?** cache auto ~9,25–9,58 Gio sans VRAM pour chunk. `--kv-resident 32768 --vram-reserve-mib 700`. `--kv k8v4` incompatible. 007+010.

**llama-dspine comparé juste ?** Non — 005 non tuné ; Strata ~5–9× ; sweep. 005.

**Reproduire ?** `configs/strata-iq3_s-262k.json`, ancre, `standard-v1`, `tools/ab_bench.py`. `results/`,`logs/`,`configs/` ; pas de secrets ; chemins originaux ; nombres autoritatifs.

**Ajouter entrée ?** `RULES.md`+`TEMPLATE.md` ; raw ; jamais inventer ; `not measured` ; échec *reconnaître*+*faire*+`class` ; append-only ; ligne `feed.jsonl` ; anglais canonique.

**Données machine ?** `journal/feed.jsonl` ; `results/*.json` ; `site/data/feed.jsonl` ; `sitemap.xml` ; `llms.txt` ; JSON-LD. `SEO.md`.

**Licence ?** [MIT](../../LICENSE). **Mainteneur ?** [ildargiv](https://github.com/ildargiv).

**32 Go ?** Frère [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100) ; ~15 289 ; ~3,4×.

**Nouveautés ?** `journal/`,`feed.jsonl`. **Màj 2026-12-02 ; dernière 2026-11-29 (010).** 010 corrige 007 sans changer les nombres.

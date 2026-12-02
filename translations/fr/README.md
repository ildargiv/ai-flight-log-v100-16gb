# AI Flight Log — Tesla V100 SXM2 16 Go (Volta, sm_70) : Qwen3.8-Flash-Next IQ3_S sur Strata

> **Un carnet de vol (flight log) ouvert, append-only (ajout seul) et fondé sur la mesure pour l'inférence LLM sur une NVIDIA Tesla V100 de 16 Go.**
> Benchmarks datés, centrés sur la mesure, de **Qwen3.8-Flash-Next IQ3_S** — modèle Mixture-of-Experts de 78 Go avec 512 experts / 10 actifs par token qui **ne** tient **pas** en 16 Go de VRAM — sur le moteur **Strata**. Chaque chiffre renvoie à des preuves brutes. Les échecs sont des entrées de premier ordre. Licence MIT.

**Réponse courte :** une Tesla V100 SXM2 de 16 Go (Volta, `sm_70`) exécute Qwen3.8-Flash-Next IQ3_S avec un contexte complet de 262 144 tokens sans pénalité par rapport à la carte de 32 Go — **16 Go ne coûte pas de vitesse, cela coûte la taille du cache d'experts.** Sur Strata 0.1.60 le cache d'experts contient **4 497 slots / 8,58 Gio** (vs ~15 289 sur 32 Go, ~3,4×) ; prefill et decode dans la même bande. Le rappel long contexte tient : needle **6/6** sur ~201k–207k tokens, hit rate **94–99 %**.

- **Quoi :** flight log, pas un benchmark unique — entrées datées, append-only, résultats + logs + configs bruts.
- **Ligne d'ancrage (comparable dans le temps) :** une Tesla V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · contexte 262 144 · `--kv int8` · défauts moteur · `STRATA_ROUTE_PRIOR=1.5`.
- **Règles :** [`RULES.md`](../../RULES.md) · **Modèle :** [`TEMPLATE.md`](../../TEMPLATE.md) · **Terminologie :** [`GLOSSARY.md`](../../GLOSSARY.md) · **FAQ :** [`FAQ.md`](FAQ.md)
- **Index + flux lisible machine :** [`journal/README.md`](../../journal/README.md) · [`journal/feed.jsonl`](../../journal/feed.jsonl)
- **Mainteneur :** [ildargiv](https://github.com/ildargiv) (Ildar Gaisin) · **Licence :** [MIT](../../LICENSE)
- **Canonique :** anglais (US). Chiffres standardisés ; unités explicites. **Traduction fidèle ; aucun chiffre modifié.** Originaux dans `../../`. Fragments en langue d'origine dans `logs/` bruts conservés.

**Mis à jour :** 2026-12-02 · **Dernière entrée :** [010](../../journal/entries/010.md) (2026-11-29) · **Début :** 2026-11-18 · **Entrées :** 10

---

## Qu'est-ce que c'est

`ai-flight-log-v100-16gb` est un **journal d'ingénierie centré sur la mesure** pour exécuter un grand modèle de langage **Mixture-of-Experts (MoE)** sur un **unique GPU classe consommateur de 16 Go** (NVIDIA Tesla V100 SXM2 16 Go, Volta, `sm_70`).

La plupart des guides supposent que le modèle tient en VRAM. Ici non : modèle de 78 Go transmis depuis la RAM avec un cache d'experts en VRAM ; question *que change une carte à moitié moins de VRAM alors que le modèle ne tient toujours pas ?*

Ce n'est pas un benchmark marketing ; c'est un compte rendu de ce qui a été tenté, ce qui a marché, ce qui a échoué, pourquoi et comment reproduire.

## Enseignements clés

1. **16 Go ne coûte pas de performance ; cela coûte le cache.** Ligne d'ancrage prefill/decode même bande que 32 Go (même bande passante HBM2) ; cache plus petit (4 497 vs ~15 289, ~3,4×).
2. **Modèle de 78 Go sur 16 Go VRAM.** Qwen3.8-Flash-Next IQ3_S (78 Go, 2 shards, `qwen4exp`) transmis depuis la RAM ; 16 Go pour cache + KV + attention + drafter. Contexte 262 144.
3. **Le long contexte tient.** Needle 250k/260k × 10/50/90 : **6/6** ; hit **94–99 %** @4 497.
4. **L'auto-tuning ne trouve rien sur 16 Go.** "vos réglages sont déjà les plus rapides" ; preset `iq3_s-262k-v100`.
5. **Mises à jour moteur sûres et petites.** Strata 0.1.59→0.1.60 + control 0.1.61 ; cache **+1,4 %** (4 435→4 497).
6. **Seconde ligne moteur fonctionne.** Lapilli 0.4.0 `sm_70` (fork Basalt) ; OOM 16 Go cause + fix `--kv-resident 32768 --vram-reserve-mib 700` ; 4 602 / 8,82 Gio ; hit ~59–74 %.
7. **Second modèle plus léger tient.** Inkling-2-Mini UD-IQ3_XXS (~10,9 Gio) Unsloth llama.cpp `sm_70` (PR #390) : ~90 pp / ~35,8 tg t/s ; ctx réel max vérifié **229 376** q4_0 `-ub 32`.
8. **Overclock HBM non sûr.** FBR `v100-unlock` 877,5→1053 MHz +5,5 % mais **2 ECC non corrigibles** ; restauré. **Non recommandé.**
9. **Deux classes de chiffres jamais mélangées.** `engine` vs `client`.

## Matériel et logiciel

| Composant | Détail |
| --- | --- |
| **GPU** | NVIDIA **Tesla V100-SXM2-16GB**, GV100, **16 384 Mio** HBM2, adaptateur SXM2→PCIe. **`sm_70`** Volta. |
| **PCIe** | **PCIe 3.0 x16** (`gen 3/16`, actuel=max). |
| **ECC** | Activée, **0 erreur** ancre. (test OC → 2 ECC non corrigibles ; stock restaure.) |
| **Puissance** | **300 W** (HBM stock 877,5 MHz). Pas de sortie vidéo ; bureau sur iGPU Ryzen. |
| **CPU** | AMD Ryzen 5 5600G (6c/12t, Cezanne, AVX2, sans AVX-512). |
| **RAM** | 96 Gio (90,3 meminfo) ; **009 note 74 Gio** (non vérifié). |
| **Stockage** | Samsung 980 500 Go NVMe (~102/~99 Gio libres). |
| **OS** | Ubuntu 22.04.5, noyau 6.8.0-149-generic. |
| **Driver** | NVIDIA **580.178.04**. R580 dernière avec Volta ; `-open` Turing+. |
| **CUDA** | 12.9 (`linux-x86_64-cuda-cuda12` ; pas CUDA 13). |
| **Strata** | app **0.2.15**, control **0.1.61**, moteur **0.1.60** (`09b603886925+cuda12.9`, `sm_60/61/70/75/80/86/89`, min 575.51), flux signé seq 127. Précédent **0.1.59** rollback. |
| **Lapilli** | Lapilli **0.4.0 `sm_70`** (fork Basalt). No-anchor. |
| **llama.cpp** | fork Unsloth PR **#390** `inkling2`. No-anchor. |

## Modèle et configuration

Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** ; GGUF `qwen4exp` ; 2 shards (54,8+28,8 Go) ; **78 Go** ; `iq3_s` ; 48 couches ; **512 experts / 10 actifs** ; expert FFN 640 ; shared FFN 640 ; hidden 2560 ; 24 heads / 2 KV ; contexte natif **262 144** ; `--kv int8 --kv-resident 32768` ; `--expert-cache auto` → **4 497 / 8,58 Gio** ; DFlash2 `--spec 6 --draft-conf 0.7` ; `STRATA_ROUTE_PRIOR=1.5` ; API `qwen3.8-flash-next-iq3_s`. Ne tient pas en 16 Go mais inutile : **78 Go en 16 Go → le cache est le produit.**

## Méthode

Deux couches étiquetées, **jamais mélangées** (RULES #6) : **`engine`** (`standard-v1`, `prompt … reused + … read`, perf llama.cpp) vs **`client`** (`tools/ab_bench.py` HTTP streaming, `temperature 0`, **TTFT** + tok/s ; client prefill < engine). Ligne d'ancrage ; **n=4** idle ; **<3 tok/s bruit** ; `under-traffic` ; comparaison 32 Go au [dépôt frère](https://github.com/ildargiv/ai-flight-log-v100) ; **publier seulement avec données brutes** ; `not measured` ; corrections nouvelles `correction` ; append-only.

## Ligne d'ancrage

V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · `--max-context 262144` · `--kv int8 --kv-resident 32768` · `--expert-cache auto` · DFlash2 `--spec 6 --draft-conf 0.7` · `STRATA_ROUTE_PRIOR=1.5` · Strata 0.1.60 · `standard-v1` · 300 W · PCIe 3.0 x16 · ECC. `configs/strata-iq3_s-262k.json`, `configs/strata-iq3_s-262k.choices.json`.

## Index des résultats

Tableau complet dans [`../README.md`](../../README.md#results-index) / [`journal/README.md`](../../journal/README.md). 001–010 ; flux [`journal/feed.jsonl`](../../journal/feed.jsonl).

**Principal :** **16 Go ne coûte pas de performance, cela coûte le cache.** 4 497 / 4 435 / 4 602 ; frère 32 Go ~15 289 (~3,4×) ; ne pas mélanger 11 963 (~2,7×) ; needle 6/6 ; hit 94–99 % ; 262 144. 006–010 seconde ligne Lapilli/Basalt, Inkling-2-Mini, OC HBM, correction — no-anchor.

## Licence et citation

[MIT](../../LICENSE) © 2026 Ildar Gaisin. Citation : `README.md` canonique. Traduction fidèle ; aucun chiffre modifié ; rien inventé.

# Частые вопросы (RU)

*(Точный перевод [`../../FAQ.md`](../../FAQ.md); каноничный английский; ни одно число не изменено; технические термины verbatim.)*

**Что такое AI Flight Log — Tesla V100 SXM2 16 ГБ?** Открытый, append-only, основанный на измерениях журнал LLM-инференса на **NVIDIA Tesla V100 16 ГБ** (Volta, `sm_70`). Датированные бенчмарки **Qwen3.8-Flash-Next IQ3_S** (MoE 78 ГБ) на **Strata** + no-anchor тесты; сырые доказательства + машинный фид. MIT. [ildargiv](https://github.com/ildargiv).

**Может ли V100 16 ГБ запустить модель 78 ГБ?** Да. Стримится из RAM; 16 ГБ VRAM под кэш + KV + attention + drafter. Контекст **262 144**. ~96 ГиБ RAM, PCIe 3.0 x16, R580, `sm_70`.

**16 против 32 ГБ VRAM меняет скорость?** На якоре без потери; теряется **ёмкость кэша** (4 497 против ~15 289, ~3,4×). prefill/decode одинаковы; разнообразная agent-нагрузка чувствует меньший кэш. **16 ГБ не стоят пропускной способности, они стоят кэша.**

**Что такое кэш экспертов и сколько на 16 ГБ?** VRAM-кэш MoE (`--expert-cache auto`). Strata 0.1.60 **4 497 / 8,58 ГиБ** (4 435/8,46 0.1.59); Lapilli 4 602/8,82; 32 ГБ ~15 289. hit ~94–99 % / ~59–74 %.

**Какой драйвер/CUDA для Tesla V100 (sm_70)?** NVIDIA **R580 580.178.04**; последняя Volta; не `-open`; не CUDA 13. CUDA 12.9. PCIe 3.0 x16.

**Какая модель и квантизация?** Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** GGUF (`qwen4exp`,`iq3_s`,78 ГБ/2), 262 144, `--kv int8`, DFlash2, `STRATA_ROUTE_PRIOR=1.5`, `--spec 6 --draft-conf 0.7`. API `qwen3.8-flash-next-iq3_s`.

**Какие движки тестируются?** Якорь **Strata** 0.1.60 `sm_70`. No-anchor: **Lapilli** 0.4.0 `sm_70` (`ildargiv/lapilli-v100`); **llama.cpp** Unsloth PR #390 `inkling2`; **llama-dspine**; **FBR `v100-unlock`**; **ComfyUI + Qwen Image 2.1**.

**«engine class» против «client class»?** `engine` внутреннее; `client` TTFT + tok/s HTTP. Не смешиваются; client prefill < engine. Без n=4 idle = наблюдение; <3 tok/s шум.

**Бенчмарк или flight log?** **Flight log**: append-only, доказательства, неудачи первого класса, новые коррекции, якорь. `journal/feed.jsonl`.

**Якорная линия?** V100 SXM2-16GB + Qwen3.8-Flash-Next IQ3_S + 262 144 + `--kv int8` + дефолты + `STRATA_ROUTE_PRIOR=1.5`, `standard-v1`. RULES #4.

**Какой контекст? Максимум?** Якорь **262 144**; needle ~200 852/207 459 (6/6); Inkling-2-Mini макс. проверенный **229 376** (q4_0 `ub32`); Qwen 262 144.

**Длинный контекст на 16 ГБ?** Needle 250k/260k × 10/50/90 **6/6**; hit **94–99 %** @4 497; без деградации по глубине в этом тесте; разнообразная agent-нагрузка риск. 004.

**Разгон HBM безопасен на V100 16 ГБ?** **Нет.** FBR `v100-unlock` v0.1.2 877,5→1053 +5,5 % но **2 неисправимые ECC**; восстановлено. HW деградировано. 009.

**Причина OOM на 16 ГБ с Lapilli?** авто-кэш ~9,25–9,58 ГиБ без VRAM под chunk. `--kv-resident 32768 --vram-reserve-mib 700`. `--kv k8v4` несовместим. 007+010.

**llama-dspine справедливо?** Нет—005 не тюнингован; Strata ~5–9×; sweep. 005.

**Воспроизвести?** `configs/strata-iq3_s-262k.json`, якорь, `standard-v1`, `tools/ab_bench.py`. `results/`,`logs/`,`configs/`; без секретов; исходные пути; авторитетные числа.

**Добавить запись?** `RULES.md`+`TEMPLATE.md`; raw; не выдумывать; `not measured`; неудача *как распознать*+*что делать*+`class`; append-only; `feed.jsonl`; каноничный английский.

**Машинные данные?** `journal/feed.jsonl`; `results/*.json`; `site/data/feed.jsonl`; `sitemap.xml`; `llms.txt`; JSON-LD. `SEO.md`.

**Лицензия?** [MIT](../../LICENSE). **Сопровождающий?** [ildargiv](https://github.com/ildargiv).

**32 ГБ?** Сиблинг [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100); ~15 289; ~3,4×.

**Что нового?** `journal/`,`feed.jsonl`. **Обновлено 2026-12-02; последняя 2026-11-29 (010).** 010 исправляет 007 без изменения чисел.

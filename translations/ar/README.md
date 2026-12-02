# AI Flight Log — Tesla V100 SXM2 16 GB (Volta, sm_70): Qwen3.8-Flash-Next IQ3_S على Strata

> **سجل طيران (flight log) مفتوح، append-only (إضافة فقط)، قائم على القياس للاستدلال بنماذج اللغة الكبيرة على NVIDIA Tesla V100 بسعة 16 GB.**
> معايير مؤرخة قائمة على القياس لـ **Qwen3.8-Flash-Next IQ3_S** — نموذج Mixture-of-Experts بحجم 78 GB مع 512 خبيرًا / 10 نشطة لكل رمز لا **يتسع** في 16 GB من VRAM — على محرك **Strata**. كل رقم يرتبط بدليل خام. الإخفاقات مدخلات من الدرجة الأولى. ترخيص MIT.

**إجابة مختصرة:** بطاقة Tesla V100 SXM2 بسعة 16 GB (Volta, `sm_70`) تشغّل Qwen3.8-Flash-Next IQ3_S بسياق كامل 262,144 رمزًا دون فقدان إنتاجية مقارنةً ببطاقة 32 GB — **16 GB لا تُكلف سرعةً، بل تُكلف حجم ذاكرة الخبراء المؤقتة.** على Strata 0.1.60 تتسع ذاكرة الخبراء **4,497 فتحة / 8.58 GiB** (مقابل ~15,289 على 32 GB، ~3.4×)؛ prefill و decode في نفس النطاق. استدعاء السياق الطويل يبقى: needle **6/6** عند ~201k–207k رمزًا، نسبة إصابة الخبراء **94–99%**.

- **ما هو:** سجل طيران لا معيار لمرة واحدة — مدخلات مؤرخة، append-only، نتائج + سجلات + إعدادات خام.
- **خط الربط (قابل للمقارنة عبر الزمن):** بطاقة Tesla V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · سياق 262,144 · `--kv int8` · افتراضيات المحرك · `STRATA_ROUTE_PRIOR=1.5`.
- **القواعد:** [`RULES.md`](../../RULES.md) · **القالب:** [`TEMPLATE.md`](../../TEMPLATE.md) · **المصطلحات:** [`GLOSSARY.md`](../../GLOSSARY.md) · **الأسئلة:** [`FAQ.md`](FAQ.md)
- **الفهرس + تغذية مقروءة آليًا:** [`journal/README.md`](../../journal/README.md) · [`journal/feed.jsonl`](../../journal/feed.jsonl)
- **المشرف:** [ildargiv](https://github.com/ildargiv) (Ildar Gaisin) · **الترخيص:** [MIT](../../LICENSE)
- **اللغة القانونية:** الإنجليزية (US). أرقام موحّدة؛ وحدات صريحة. **ترجمة أمينة؛ لم يُغيَّر أي رقم.** الأصول في `../../`. أجزاء باللغة الأصلية في `logs/` الخام محفوظة verbatim.

**آخر تحديث:** 2026-12-02 · **آخر مدخل:** [010](../../journal/entries/010.md) (2026-11-29) · **البداية:** 2026-11-18 · **المدخلات:** 10

---

## ما هذا

`ai-flight-log-v100-16gb` **دفتر هندسة قائم على القياس** لتشغيل نموذج لغة **Mixture-of-Experts (MoE)** كبير على **بطاقة GPU واحدة صنف استهلاك بسعة 16 GB** (NVIDIA Tesla V100 SXM2 16 GB، Volta، `sm_70`).

معظم أدلة LLM تفترض أن النموذج يتسع في VRAM. هنا لا: نموذج 78 GB يُبثّ من ذاكرة النظام مع ذاكرة خبراء مؤقتة في VRAM؛ السؤال *ما الذي يتغيّر عندما يكون للبطاقة نصف VRAM والنموذج لا يزال لا يتسع؟*

ليس معيار تسويق؛ سجل مستمر لما جُرِّب، نجح، فشل، لماذا، وكيف يُعاد إنتاجه.

## أهم النتائج

1. **16 GB لا تُكلف إنتاجية؛ تُكلف ذاكرة مؤقتة.** خط الربط prefill/decode كـ 32 GB (نفس عرض نطاق HBM2)؛ ذاكرة أصغر (4,497 مقابل ~15,289، ~3.4×).
2. **نموذج 78 GB على 16 GB VRAM.** Qwen3.8-Flash-Next IQ3_S (78 GB، 2 shard، `qwen4exp`) يُبثّ من RAM؛ 16 GB للذاكرة + KV + انتباه + drafter. سياق 262,144.
3. **السياق الطويل يبقى.** Needle 250k/260k × 10/50/90: **6/6**؛ إصابة **94–99%** @4,497.
4. **الضبط التلقائي لا يجد شيئًا على 16 GB.** "الإعدادات الحالية الأسرع"؛ preset `iq3_s-262k-v100`.
5. **تحديثات المحرك آمنة وصغيرة.** Strata 0.1.59→0.1.60 + control 0.1.61؛ ذاكرة **+1.4%** (4,435→4,497).
6. **خط محرك ثانٍ يعمل.** Lapilli 0.4.0 `sm_70` (fork Basalt)؛ سبب OOM على 16 GB + إصلاح `--kv-resident 32768 --vram-reserve-mib 700`؛ 4,602 / 8.82 GiB؛ إصابة ~59–74%.
7. **نموذج ثانٍ أخف يتسع.** Inkling-2-Mini UD-IQ3_XXS (~10.9 GiB) Unsloth llama.cpp `sm_70` (PR #390): ~90 pp / ~35.8 tg t/s؛ أقصى ctx حقيقي مُتحقّق **229,376** q4_0 `-ub 32`.
8. **رفع تردد HBM غير آمن.** FBR `v100-unlock` 877.5→1053 MHz +5.5% لكن **حدثان ECC غير قابلين للتصحيح**؛ أُعيد. **غير موصى به.**
9. **فئتا أرقام لا تُخلطان.** `engine` مقابل `client`.

## العتاد والبرمجيات

| المكوّن | التفاصيل |
| --- | --- |
| **GPU** | NVIDIA **Tesla V100-SXM2-16GB**، GV100، **16,384 MiB** HBM2، محوّل SXM2→PCIe. **`sm_70`** Volta. |
| **PCIe** | **PCIe 3.0 x16** (`gen 3/16`، الحالي=الأقصى). |
| **ECC** | مفعّل، **0 خطأ** خط الربط. (اختبار OC → حدثان ECC غير قابلين للتصحيح؛ stock يستعيد.) |
| **الطاقة** | **300 W** (HBM stock 877.5 MHz). لا مخرج فيديو؛ سطح المكتب على iGPU Ryzen. |
| **CPU** | AMD Ryzen 5 5600G (6c/12t، Cezanne، AVX2، بلا AVX-512). |
| **RAM** | 96 GiB (90.3 meminfo)؛ **009 تسجّل 74 GiB** (غير مُتحقّق). |
| **التخزين** | Samsung 980 500 GB NVMe (~102/~99 GiB حرّ). |
| **نظام التشغيل** | Ubuntu 22.04.5، نواة 6.8.0-149-generic. |
| **السائق** | NVIDIA **580.178.04**. R580 آخر إصدار مع Volta؛ `-open` Turing+. |
| **CUDA** | 12.9 (`linux-x86_64-cuda-cuda12`؛ لا CUDA 13). |
| **Strata** | app **0.2.15**، control **0.1.61**، engine **0.1.60** (`09b603886925+cuda12.9`، `sm_60/61/70/75/80/86/89`، min 575.51)، تغذية موقّعة seq 127. السابق **0.1.59** rollback. |
| **Lapilli** | Lapilli **0.4.0 `sm_70`** (fork Basalt). No-anchor. |
| **llama.cpp** | fork Unsloth PR **#390** `inkling2`. No-anchor. |

## النموذج والإعداد

Qwen3.8-Flash-Next GSQ-RCO **IQ3_S**؛ GGUF `qwen4exp`؛ 2 shard (54.8+28.8 GB)؛ **78 GB**؛ `iq3_s`؛ 48 طبقة؛ **512 خبيرًا / 10 نشطة**؛ expert FFN 640؛ shared FFN 640؛ hidden 2560؛ 24 heads / 2 KV؛ سياق أصلي **262,144**؛ `--kv int8 --kv-resident 32768`؛ `--expert-cache auto` → **4,497 / 8.58 GiB**؛ DFlash2 `--spec 6 --draft-conf 0.7`؛ `STRATA_ROUTE_PRIOR=1.5`؛ API `qwen3.8-flash-next-iq3_s`. لا يتسع في 16 GB لكن لا حاجة: **78 GB في 16 GB → الذاكرة هي المنتج.**

## المنهجية

طبقتان معنونتان، **لا تُخلطان** (RULES #6): **`engine`** (`standard-v1`، `prompt … reused + … read`، perf llama.cpp) مقابل **`client`** (`tools/ab_bench.py` HTTP streaming، `temperature 0`، **TTFT** + tok/s؛ client prefill < engine). خط ربط ثابت؛ **n=4** idle؛ **<3 tok/s ضجيج**؛ `under-traffic`؛ مقارنة 32 GB إلى [المستودع الشقيق](https://github.com/ildargiv/ai-flight-log-v100)؛ **النشر فقط مع بيانات خام**؛ `not measured`؛ التصحيحات جديدة `correction`؛ append-only.

## خط الربط

V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · `--max-context 262144` · `--kv int8 --kv-resident 32768` · `--expert-cache auto` · DFlash2 `--spec 6 --draft-conf 0.7` · `STRATA_ROUTE_PRIOR=1.5` · Strata 0.1.60 · `standard-v1` · 300 W · PCIe 3.0 x16 · ECC. `configs/strata-iq3_s-262k.json`، `configs/strata-iq3_s-262k.choices.json`.

## فهرس النتائج

الجدول الكامل في [`../README.md`](../../README.md#results-index) / [`journal/README.md`](../../journal/README.md). 001–010؛ [`journal/feed.jsonl`](../../journal/feed.jsonl).

**العنوان الرئيسي:** **16 GB لا تُكلف إنتاجية، تُكلف ذاكرة.** 4,497 / 4,435 / 4,602؛ شقيق 32 GB ~15,289 (~3.4×)؛ لا خلط 11,963 غير مُتحكَّم (~2.7×)؛ needle 6/6؛ إصابة 94–99%؛ 262,144. 006–010 خط ثانٍ Lapilli/Basalt، Inkling-2-Mini، HBM OC، تصحيح — no-anchor.

## الترخيص والاستشهاد

[MIT](../../LICENSE) © 2026 Ildar Gaisin. الاستشهاد `README.md` القانوني. ترجمة أمينة؛ لم يُغيَّر أي رقم؛ لا اختلاق.

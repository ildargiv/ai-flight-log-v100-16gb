# الأسئلة الشائعة (AR)

*(ترجمة أمينة لـ [`../../FAQ.md`](../../FAQ.md)؛ القانونية الإنجليزية؛ لم يُغيَّر أي رقم؛ المصطلحات verbatim.)*

**ما هو AI Flight Log — Tesla V100 SXM2 16 GB؟** سجل مفتوح، append-only، قائم على القياس لاستدلال LLM على **NVIDIA Tesla V100 16 GB** (Volta, `sm_70`). معايير مؤرخة **Qwen3.8-Flash-Next IQ3_S** (MoE 78 GB) على **Strata** + اختبارات no-anchor؛ دليل خام + تغذية آلية. MIT. [ildargiv](https://github.com/ildargiv).

**هل يمكن لـ V100 بسعة 16 GB تشغيل نموذج 78 GB؟** نعم. يُبثّ من RAM؛ 16 GB VRAM للذاكرة + KV + انتباه + drafter. سياق **262,144**. ~96 GiB RAM، PCIe 3.0 x16، R580، `sm_70`.

**هل 16 مقابل 32 GB VRAM يغيّر السرعة؟** دون فقدان على الربط؛ يُفقد **سعة الذاكرة** (4,497 مقابل ~15,289، ~3.4×). prefill/decode متساويان؛ حمل agent متنوّع يشعر بالذاكرة الأصغر. **16 GB لا تُكلف إنتاجية، تُكلف ذاكرة.**

**ما ذاكرة الخبراء وحجمها على 16 GB؟** ذاكرة VRAM MoE (`--expert-cache auto`). Strata 0.1.60 **4,497 / 8.58 GiB** (4,435/8.46 0.1.59)؛ Lapilli 4,602/8.82؛ 32 GB ~15,289. إصابة ~94–99% / ~59–74%.

**أي سائق/CUDA لـ Tesla V100 (sm_70)؟** NVIDIA **R580 580.178.04**؛ آخر Volta؛ لا `-open`؛ لا CUDA 13. CUDA 12.9. PCIe 3.0 x16.

**أي نموذج وتكميم؟** Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** GGUF (`qwen4exp`,`iq3_s`,78 GB/2)، 262,144، `--kv int8`، DFlash2، `STRATA_ROUTE_PRIOR=1.5`، `--spec 6 --draft-conf 0.7`. API `qwen3.8-flash-next-iq3_s`.

**أي محركات مُختبرة؟** الربط **Strata** 0.1.60 `sm_70`. No-anchor: **Lapilli** 0.4.0 `sm_70` (`ildargiv/lapilli-v100`)؛ **llama.cpp** Unsloth PR #390 `inkling2`؛ **llama-dspine**؛ **FBR `v100-unlock`**؛ **ComfyUI + Qwen Image 2.1**.

**«engine class» مقابل «client class»؟** `engine` داخلي؛ `client` TTFT + tok/s HTTP. لا خلط؛ client prefill < engine. بلا n=4 idle = ملاحظة؛ <3 tok/s ضجيج.

**معيار أم سجل طيران؟** **سجل طيران**: append-only، دليل، إخفاق درجة أولى، تصحيحات جديدة، ربط. `journal/feed.jsonl`.

**خط الربط؟** V100 SXM2-16GB + Qwen3.8-Flash-Next IQ3_S + 262,144 + `--kv int8` + افتراضيات + `STRATA_ROUTE_PRIOR=1.5`، `standard-v1`. RULES #4.

**كم السياق؟ الأقصى؟** الربط **262,144**؛ needle ~200,852/207,459 (6/6)؛ Inkling-2-Mini أقصى حقيقي مُتحقّق **229,376** (q4_0 `ub32`)؛ Qwen 262,144.

**استدعاء سياق طويل على 16 GB؟** Needle 250k/260k × 10/50/90 **6/6**؛ إصابة **94–99%** @4,497؛ دون تدهور عمق في هذا الاختبار؛ agent متنوّع خطر. 004.

**رفع تردد HBM آمن على V100 16 GB؟** **لا.** FBR `v100-unlock` v0.1.2 877.5→1053 +5.5% لكن **2 ECC غير قابلين للتصحيح**؛ أُعيد. HW متدهور. 009.

**سبب OOM على 16 GB مع Lapilli؟** ذاكرة تلقائية ~9.25–9.58 GiB بلا VRAM لـ chunk. `--kv-resident 32768 --vram-reserve-mib 700`. `--kv k8v4` غير متوافق. 007+010.

**llama-dspine مقارنة عادلة؟** لا—005 غير مضبوط؛ Strata ~5–9×؛ sweep. 005.

**إعادة الإنتاج؟** `configs/strata-iq3_s-262k.json`، ربط، `standard-v1`، `tools/ab_bench.py`. `results/`,`logs/`,`configs/`؛ بلا أسرار؛ مسارات أصلية؛ أرقام مرجعية.

**إضافة مدخل؟** `RULES.md`+`TEMPLATE.md`؛ raw؛ لا اختلاق؛ `not measured`؛ إخفاق *كيف التعرّف*+*ماذا تفعل*+`class`؛ append-only؛ `feed.jsonl`؛ إنجليزي قانوني.

**بيانات آلية؟** `journal/feed.jsonl`؛ `results/*.json`؛ `site/data/feed.jsonl`؛ `sitemap.xml`؛ `llms.txt`؛ JSON-LD. `SEO.md`.

**ترخيص؟** [MIT](../../LICENSE). **مشرف؟** [ildargiv](https://github.com/ildargiv).

**32 GB؟** شقيق [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100)؛ ~15,289؛ ~3.4×.

**جديد؟** `journal/`,`feed.jsonl`. **محدّث 2026-12-02؛ آخر 2026-11-29 (010).** 010 يصحّح 007 دون تغيير أرقام.

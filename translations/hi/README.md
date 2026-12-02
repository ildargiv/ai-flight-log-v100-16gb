# AI Flight Log — Tesla V100 SXM2 16 GB (Volta, sm_70): Strata पर Qwen3.8-Flash-Next IQ3_S

> **16 GB NVIDIA Tesla V100 पर LLM इन्फ़रेंस के लिए एक खुला, append-only (केवल जोड़ना), माप-आधारित फ्लाइट लॉग (flight log).**
> **Qwen3.8-Flash-Next IQ3_S** के दिनांकित, माप-केंद्रित बेंचमार्क — एक 78 GB Mixture-of-Experts मॉडल, 512 एक्सपर्ट्स / प्रति टोकन 10 सक्रिय, जो 16 GB VRAM में **नहीं** समाता — **Strata** इंजन पर। हर संख्या कच्चे प्रमाण से जुड़ी है। विफलताएँ प्रथम-श्रेणी प्रविष्टियाँ। MIT लाइसेंस।

**संक्षिप्त उत्तर:** 16 GB Tesla V100 SXM2 (Volta, `sm_70`) Qwen3.8-Flash-Next IQ3_S को पूरे 262,144-टोकन कॉन्टेक्स्ट पर 32 GB कार्ड की तुलना में बिना थ्रूपुट हानि चलाता है — **16 GB गति नहीं घटाता, एक्सपर्ट-कैश आकार घटाता है।** Strata 0.1.60 पर एक्सपर्ट कैश **4,497 स्लॉट्स / 8.58 GiB** (32 GB पर ~15,289, ~3.4×); prefill और decode एक ही सीमा। लंबा-कॉन्टेक्स्ट रिकॉल बना रहता है: needle **6/6** ~201k–207k टोकन पर, एक्सपर्ट hit rate **94–99%**।

- **क्या:** flight log, एकबारगी बेंचमार्क नहीं — दिनांकित, append-only, कच्चे नतीजे + लॉग + कॉन्फ़िग।
- **एंकर लाइन (समय में तुलनीय):** एक Tesla V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · कॉन्टेक्स्ट 262,144 · `--kv int8` · इंजन डिफ़ॉल्ट · `STRATA_ROUTE_PRIOR=1.5`।
- **नियम:** [`RULES.md`](../../RULES.md) · **टेम्पलेट:** [`TEMPLATE.md`](../../TEMPLATE.md) · **शब्दावली:** [`GLOSSARY.md`](../../GLOSSARY.md) · **FAQ:** [`FAQ.md`](FAQ.md)
- **इंडेक्स + मशीन-रीडेबल फीड:** [`journal/README.md`](../../journal/README.md) · [`journal/feed.jsonl`](../../journal/feed.jsonl)
- **मेंटेनर:** [ildargiv](https://github.com/ildargiv) (Ildar Gaisin) · **लाइसेंस:** [MIT](../../LICENSE)
- **कैनोनिकल:** अंग्रेज़ी (US)। मानकीकृत संख्याएँ; स्पष्ट इकाइयाँ। **विश्वसनीय अनुवाद; कोई संख्या नहीं बदली।** मूल `../../` में। कच्चे `logs/` में मूल-भाषा अंश verbatim रहते हैं।

**अपडेट:** 2026-12-02 · **अंतिम प्रविष्टि:** [010](../../journal/entries/010.md) (2026-11-29) · **शुरुआत:** 2026-11-18 · **प्रविष्टियाँ:** 10

---

## यह क्या है

`ai-flight-log-v100-16gb` एक **माप-आधारित इंजीनियरिंग जर्नल** है, जो **एक 16-GB कंज़्यूमर-क्लास डेटा-सेंटर GPU** (NVIDIA Tesla V100 SXM2 16 GB, Volta, `sm_70`) पर बड़ा **Mixture-of-Experts (MoE)** भाषा मॉडल चलाता है।

ज़्यादातर LLM गाइड मानते हैं मॉडल VRAM में समाता है। यहाँ नहीं: 78 GB मॉडल सिस्टम RAM से स्ट्रीम होता है VRAM एक्सपर्ट कैश के साथ; सवाल *जब कार्ड के पास आधी VRAM हो और मॉडल अभी भी न समाए तो क्या बदलता है?*

मार्केटिंग बेंचमार्क नहीं; जो आज़माया, काम आया, विफल हुआ, क्यों, कैसे दोहराएँ उसका चलता रिकॉर्ड।

## मुख्य निष्कर्ष

1. **16 GB थ्रूपुट नहीं घटाता; कैश घटाता है।** एंकर prefill/decode 32 GB जैसा (वही HBM2 बैंडविड्थ); छोटा कैश (4,497 vs ~15,289, ~3.4×)।
2. **78 GB मॉडल 16 GB VRAM पर।** Qwen3.8-Flash-Next IQ3_S (78 GB, 2 shard, `qwen4exp`) RAM से स्ट्रीम; 16 GB कैश + KV + अटेंशन + drafter के लिए। कॉन्टेक्स्ट 262,144।
3. **लंबा कॉन्टेक्स्ट बना रहता है।** Needle 250k/260k × 10/50/90: **6/6**; hit **94–99%** @4,497।
4. **16 GB पर ऑटो-ट्यूनिंग कुछ नहीं पाता।** "मौजूदा सेटिंग्स पहले से सबसे तेज़"; preset `iq3_s-262k-v100`।
5. **इंजन अपडेट सुरक्षित व छोटे।** Strata 0.1.59→0.1.60 + control 0.1.61; कैश **+1.4%** (4,435→4,497)।
6. **दूसरी इंजन लाइन काम करती है।** Lapilli 0.4.0 `sm_70` (Basalt fork); 16-GB OOM कारण + फिक्स `--kv-resident 32768 --vram-reserve-mib 700`; 4,602 / 8.82 GiB; hit ~59–74%।
7. **हल्का दूसरा मॉडल समाता है।** Inkling-2-Mini UD-IQ3_XXS (~10.9 GiB) Unsloth llama.cpp `sm_70` (PR #390): ~90 pp / ~35.8 tg t/s; अधिकतम सत्यापित वास्तविक-लोड ctx **229,376** q4_0 `-ub 32`।
8. **HBM ओवरक्लॉक असुरक्षित।** FBR `v100-unlock` 877.5→1053 MHz +5.5% लेकिन **2 असंशोधनीय ECC**; पुनर्स्थापित। **अनुशंसित नहीं।**
9. **दो संख्या वर्ग कभी न मिलाएँ।** `engine` vs `client`।

## हार्डवेयर और सॉफ़्टवेयर

| घटक | विवरण |
| --- | --- |
| **GPU** | NVIDIA **Tesla V100-SXM2-16GB**, GV100, **16,384 MiB** HBM2, SXM2→PCIe एडाप्टर। **`sm_70`** Volta। |
| **PCIe** | **PCIe 3.0 x16** (`gen 3/16`, वर्तमान=अधिकतम)। |
| **ECC** | सक्षम, एंकर **0 त्रुटियाँ**। (OC परीक्षण → 2 असंशोधनीय ECC; stock साफ़ पुनर्स्थापित।) |
| **पावर** | **300 W** (HBM stock 877.5 MHz)। कोई वीडियो नहीं; डेस्कटॉप Ryzen iGPU पर। |
| **CPU** | AMD Ryzen 5 5600G (6c/12t, Cezanne, AVX2, कोई AVX-512 नहीं)। |
| **RAM** | 96 GiB (90.3 meminfo); **009 में 74 GiB** (असत्यापित)। |
| **स्टोरेज** | Samsung 980 500 GB NVMe (~102/~99 GiB मुक्त)। |
| **OS** | Ubuntu 22.04.5, कर्नेल 6.8.0-149-generic। |
| **ड्राइवर** | NVIDIA **580.178.04**। R580 Volta वाला आख़िरी; `-open` Turing+। |
| **CUDA** | 12.9 (`linux-x86_64-cuda-cuda12`; `sm_70` पर CUDA 13 नहीं)। |
| **Strata** | app **0.2.15**, control **0.1.61**, engine **0.1.60** (`09b603886925+cuda12.9`, `sm_60/61/70/75/80/86/89`, min 575.51), हस्ताक्षरित फीड seq 127। पूर्व **0.1.59** rollback। |
| **Lapilli** | Lapilli **0.4.0 `sm_70`** (Basalt fork)। No-anchor। |
| **llama.cpp** | Unsloth fork PR **#390** `inkling2`। No-anchor। |

## मॉडल और कॉन्फ़िगरेशन

Qwen3.8-Flash-Next GSQ-RCO **IQ3_S**; GGUF `qwen4exp`; 2 shard (54.8+28.8 GB); **78 GB**; `iq3_s`; 48 परतें; **512 एक्सपर्ट्स / 10 सक्रिय**; expert FFN 640; shared FFN 640; hidden 2560; 24 heads / 2 KV; मूल कॉन्टेक्स्ट **262,144**; `--kv int8 --kv-resident 32768`; `--expert-cache auto` → **4,497 / 8.58 GiB**; DFlash2 `--spec 6 --draft-conf 0.7`; `STRATA_ROUTE_PRIOR=1.5`; API `qwen3.8-flash-next-iq3_s`. 16 GB में नहीं समाता पर ज़रूरत नहीं: **78 GB 16 GB में → कैश ही उत्पाद।**

## कार्यप्रणाली

दो चिह्नित परतें, **कभी न मिलाएँ** (RULES #6): **`engine`** (`standard-v1`, `prompt … reused + … read`, llama.cpp perf) vs **`client`** (`tools/ab_bench.py` HTTP स्ट्रीमिंग, `temperature 0`, **TTFT** + tok/s; client prefill < engine)। निश्चित एंकर; **n=4** idle; **<3 tok/s शोर**; `under-traffic`; 32 GB [भाई-रेपो](https://github.com/ildargiv/ai-flight-log-v100); **केवल कच्चे डेटा के साथ प्रकाशित**; `not measured`; सुधार नई `correction`; append-only।

## एंकर लाइन

V100 SXM2-16GB · Qwen3.8-Flash-Next IQ3_S · `--max-context 262144` · `--kv int8 --kv-resident 32768` · `--expert-cache auto` · DFlash2 `--spec 6 --draft-conf 0.7` · `STRATA_ROUTE_PRIOR=1.5` · Strata 0.1.60 · `standard-v1` · 300 W · PCIe 3.0 x16 · ECC। `configs/strata-iq3_s-262k.json`, `configs/strata-iq3_s-262k.choices.json`।

## परिणाम इंडेक्स

पूर्ण तालिका [`../README.md`](../../README.md#results-index) / [`journal/README.md`](../../journal/README.md)। 001–010; फीड [`journal/feed.jsonl`](../../journal/feed.jsonl)।

**मुख्य:** **16 GB थ्रूपुट नहीं घटाता, कैश घटाता है।** 4,497 / 4,435 / 4,602; 32-GB भाई ~15,289 (~3.4×); बिना-नियंत्रित 11,963 न मिलाएँ (~2.7×); needle 6/6; hit 94–99%; 262,144। 006–010 दूसरी लाइन Lapilli/Basalt, Inkling-2-Mini, HBM OC, सुधार — no-anchor।

## लाइसेंस और उद्धरण

[MIT](../../LICENSE) © 2026 Ildar Gaisin। उद्धरण कैनोनिकल `README.md`। विश्वसनीय अनुवाद; कोई संख्या नहीं बदली; कुछ नहीं गढ़ा।

# अक्सर पूछे जाने वाले प्रश्न (HI)

*(विश्वसनीय अनुवाद [`../../FAQ.md`](../../FAQ.md); कैनोनिकल अंग्रेज़ी; कोई संख्या नहीं बदली; तकनीकी शब्द verbatim।)*

**AI Flight Log — Tesla V100 SXM2 16 GB क्या है?** **NVIDIA Tesla V100 16 GB** (Volta, `sm_70`) पर LLM इन्फ़रेंस का खुला, append-only, माप-आधारित रिकॉर्ड। **Qwen3.8-Flash-Next IQ3_S** (MoE 78 GB) पर **Strata** दिनांकित बेंचमार्क + no-anchor परीक्षण; कच्चा प्रमाण + मशीन फीड। MIT। [ildargiv](https://github.com/ildargiv)।

**16 GB V100 78 GB मॉडल चला सकता है?** हाँ। RAM से स्ट्रीम; 16 GB VRAM कैश + KV + अटेंशन + drafter के लिए। कॉन्टेक्स्ट **262,144**। ~96 GiB RAM, PCIe 3.0 x16, R580, `sm_70`।

**16 vs 32 GB VRAM गति बदलता है?** एंकर पर नहीं; **कैश क्षमता** घटती है (4,497 vs ~15,289, ~3.4×)। prefill/decode बराबर; विविध agent लोड छोटा कैश महसूस करता है। **16 GB थ्रूपुट नहीं घटाता, कैश घटाता है।**

**एक्सपर्ट कैश क्या है, 16 GB पर कितना?** MoE विस्मृत VRAM कैश (`--expert-cache auto`)। Strata 0.1.60 **4,497 / 8.58 GiB** (4,435/8.46 0.1.59); Lapilli 4,602/8.82; 32 GB ~15,289। hit ~94–99% / ~59–74%।

**Tesla V100 (sm_70) के लिए कौन सा ड्राइवर/CUDA?** NVIDIA **R580 580.178.04**; आख़िरी Volta; `-open` नहीं; CUDA 13 नहीं। CUDA 12.9। PCIe 3.0 x16।

**कौन सा मॉडल और क्वांटाइज़ेशन?** Qwen3.8-Flash-Next GSQ-RCO **IQ3_S** GGUF (`qwen4exp`,`iq3_s`,78 GB/2), 262,144, `--kv int8`, DFlash2, `STRATA_ROUTE_PRIOR=1.5`, `--spec 6 --draft-conf 0.7`। API `qwen3.8-flash-next-iq3_s`।

**कौन से इंजन परीक्षित?** एंकर **Strata** 0.1.60 `sm_70`। No-anchor: **Lapilli** 0.4.0 `sm_70` (`ildargiv/lapilli-v100`); **llama.cpp** Unsloth PR #390 `inkling2`; **llama-dspine**; **FBR `v100-unlock`**; **ComfyUI + Qwen Image 2.1**।

**“engine class” vs “client class”?** `engine` आंतरिक; `client` TTFT + tok/s HTTP। कभी न मिलाएँ; client prefill < engine। n=4 idle बिना = अवलोकन; <3 tok/s शोर।

**बेंचमार्क या फ्लाइट लॉग?** **फ्लाइट लॉग**: append-only, प्रमाण, विफलता प्रथम, नए सुधार, एंकर। `journal/feed.jsonl`।

**एंकर लाइन?** V100 SXM2-16GB + Qwen3.8-Flash-Next IQ3_S + 262,144 + `--kv int8` + डिफ़ॉल्ट + `STRATA_ROUTE_PRIOR=1.5`, `standard-v1`। RULES #4।

**कितना कॉन्टेक्स्ट? अधिकतम?** एंकर **262,144**; needle ~200,852/207,459 (6/6); Inkling-2-Mini अधिकतम सत्यापित **229,376** (q4_0 `ub32`); Qwen 262,144।

**16 GB पर लंबा कॉन्टेक्स्ट रिकॉल?** Needle 250k/260k × 10/50/90 **6/6**; hit **94–99%** @4,497; इस परीक्षण में गहराई-क्षति नहीं; विविध agent जोखिम। 004।

**V100 16 GB पर HBM ओवरक्लॉक सुरक्षित?** **नहीं।** FBR `v100-unlock` v0.1.2 877.5→1053 +5.5% लेकिन **2 असंशोधनीय ECC**; पुनर्स्थापित। HW अवनत। 009।

**16 GB पर Lapilli OOM कारण?** स्वतः ~9.25–9.58 GiB कैश chunk के लिए VRAM नहीं। `--kv-resident 32768 --vram-reserve-mib 700`। `--kv k8v4` असंगत। 007+010।

**llama-dspine न्यायपूर्ण?** नहीं—005 अनट्यून्ड; Strata ~5–9×; sweep। 005।

**दोहराएँ?** `configs/strata-iq3_s-262k.json`, एंकर, `standard-v1`, `tools/ab_bench.py`। `results/`,`logs/`,`configs/`; कोई सीक्रेट नहीं; मूल पथ; प्रामाणिक संख्याएँ।

**प्रविष्टि जोड़ें?** `RULES.md`+`TEMPLATE.md`; raw; कभी न गढ़ें; `not measured`; विफलता *पहचान*+*करें*+`class`; append-only; `feed.jsonl`; कैनोनिकल अंग्रेज़ी।

**मशीन डेटा?** `journal/feed.jsonl`; `results/*.json`; `site/data/feed.jsonl`; `sitemap.xml`; `llms.txt`; JSON-LD। `SEO.md`।

**लाइसेंस?** [MIT](../../LICENSE)। **मेंटेनर?** [ildargiv](https://github.com/ildargiv)।

**32 GB?** भाई [`ai-flight-log-v100`](https://github.com/ildargiv/ai-flight-log-v100); ~15,289; ~3.4×।

**नया?** `journal/`,`feed.jsonl`। **अपडेट 2026-12-02; अंतिम 2026-11-29 (010)।** 010 007 सुधारता है बिना संख्या बदले।

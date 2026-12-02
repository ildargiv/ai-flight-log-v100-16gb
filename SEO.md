# SEO & GEO optimization

How this repo and its website are optimized for **classic search engines** (SEO) and **generative
answer engines** (GEO — being found, understood, and cited by AI). Site source: `site/`, generated
by `tools/build_site.py`. Base URL (canonical): `https://ildargiv.github.io/ai-flight-log-v100-16gb`
(override `SITE_BASE_URL`). **Original data only; no invented facts or images.**

## SEO (search)

- **Unique titles** (< ~60 chars) + **meta description** (~150–160 chars) per page; keyword-rich, natural.
- **Canonical URLs**; `lang="en"`; semantic HTML5 (`header/nav/main/article/section/footer`, `h1`→`h4`, tables, `code`, `blockquote`).
- **Open Graph** + **Twitter Card** metadata; `theme-color`; `viewport`; `robots`; `author`.
- **`robots.txt`** allows all crawlers (incl. AI) + `sitemap`; **`sitemap.xml`** with `lastmod`.
- **Internal linking**: TOC, cross-links README↔RULES↔TEMPLATE↔GLOSSARY↔FAQ↔journal↔entries↔raw↔sibling.
- **Performance**: static, no JS required, minimal CSS, no external fonts/images, no trackers.
- **Accessibility**: skip link, `aria`, `scope`, `caption`, sufficient contrast, `prefers-reduced-motion`, responsive.
- **Content**: answer-first; `TL;DR`; FAQ; consistent terminology (`GLOSSARY.md`); original data; dated.
- **Structured data** (`application/ld+json`, schema.org): `Organization`, `WebSite`, `Dataset`,
  `SoftwareSourceCode`, `Article`, `BreadcrumbList`, `FAQPage`, `ItemList`.

## GEO (generative engines)

- **Answer capsules**: concise, self-contained facts; stable entity names; explicit units; dates.
- **Entity clarity**: one canonical name per thing (see `GLOSSARY.md`); aliases noted; no ambiguity
  (`Tesla V100 SXM2 16 GB`, `Volta sm_70`, `Qwen3.8-Flash-Next IQ3_S`, `Strata`, `Lapilli`, `anchor`, `non-anchor`).
- **Citable facts + raw sources**: every number links to `results/`, `logs/`, `configs/`, entry; license; author; canonical.
- **Machine-readable**: `journal/feed.jsonl` (schema in `RULES.md`), `results/*.json`, JSON-LD, sitemap.
- **`llms.txt`** + **`llms-full.txt`**: curated map + full text for LLMs (llmstxt.org style).
- **AI-crawler friendly `robots.txt`**: explicitly allow `GPTBot`, `OAI-SearchBot`, `ChatGPT-User`,
  `Google-Extended`, `Googlebot`, `Bingbot`, `ClaudeBot`, `Claude-Web`, `PerplexityBot`, `CCBot`, `Applebot`, etc.
- **Freshness**: `dateModified`, "Last updated", append-only dated entries; corrections are new entries.
- **Honesty/calibration**: `engine` vs `client`, `n=4`, `within noise <3 tok/s`, `not measured`,
  `non-anchor`, uncontrolled-comparison warnings, `uncorrectable ECC`, no fabricated data.
- **FAQ + glossary** mirror likely questions; consistent keywords; no keyword stuffing (hidden block in README is reference only).

## Keywords (natural; includes model + engine names)

Tesla V100 16GB LLM inference · NVIDIA V100 SXM2 16GB · Tesla V100 16GB · Volta sm_70 · CUDA sm_70 ·
Qwen3.8-Flash-Next IQ3_S · Qwen3.8-Flash-Next · Qwen3.8-FN UD-IQ3_XXS · qwen4exp · GGUF · IQ3_S ·
UD-IQ3_XXS · 78GB MoE model on 16GB VRAM · Mixture-of-Experts · MoE · 512 experts · expert cache ·
Strata engine · Strata 0.1.60 · Lapilli · Lapilli 0.4.0 sm_70 · Basalt · llama.cpp sm_70 V100 ·
Unsloth llama.cpp PR 390 · llama-dspine · Inkling-2-Mini · Qwen Image 2.1 · ComfyUI · FBR v100-unlock ·
V100 16GB benchmark · LLM flight log · append-only benchmark · KV cache int8 · kv-resident · k8v4 ·
q4_0 · f16 · mmap-experts · DFlash2 speculative decoding · STRATA_ROUTE_PRIOR · 262144 context ·
needle-in-a-haystack long context · standard-v1 · n=4 · engine class · client class ·
V100 driver 580.178.04 R580 · CUDA 12.9 · HBM2 · HBM overclock V100 ECC · uncorrectable ECC ·
GPU inference 16GB VRAM. **Multi-engine + multi-model tested on V100 16GB.**

## Build

```bash
pip install markdown
python tools/build_site.py            # outputs site/
SITE_BASE_URL=https://example.com python tools/build_site.py
```

Deploy `site/` to any static host / GitHub Pages. No build step needed to *read* `site/`.

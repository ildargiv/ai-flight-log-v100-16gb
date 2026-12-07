#!/usr/bin/env python3
"""Static site generator for the AI Flight Log. SEO + GEO optimized. No JS required.

Source of truth: repo Markdown. Output: site/. Requires Python-Markdown (`pip install markdown`).
Usage: python tools/build_site.py [--out site] [--base URL]
Env: SITE_BASE_URL (default https://ildargiv.github.io/ai-flight-log-v100-16gb)
"""
import html
import json
import os
import posixpath
import re
import shutil
import sys
from datetime import date

try:
    import markdown
except ImportError:
    sys.exit("Python-Markdown required: pip install markdown")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_URL = "https://github.com/ildargiv/ai-flight-log-v100-16gb"
GH_BLOB = REPO_URL + "/blob/main/"
DEFAULT_BASE = "https://ildargiv.github.io/ai-flight-log-v100-16gb"

SITE_NAME = "AI Flight Log — Tesla V100 SXM2 16 GB (Volta, sm_70)"
SHORT_NAME = "AI Flight Log V100 16GB"
AUTHOR = "Ildar Gaisin"
AUTHOR_GH = "https://github.com/ildargiv"
LICENSE_URL = REPO_URL + "/blob/main/LICENSE"
TAGLINE = "Append-only, measurement-first LLM-inference flight log: Qwen3.8-Flash-Next IQ3_S (78 GB MoE) on a 16 GB NVIDIA Tesla V100 (Volta sm_70), Strata engine. 16 GB does not cost throughput; it costs expert-cache size."
KEYWORDS = ("Tesla V100 SXM2 16GB, NVIDIA V100 16GB, Tesla V100 16GB, Volta sm_70, CUDA sm_70, LLM inference, "
            "Qwen3.8-Flash-Next, Qwen3.8-Flash-Next IQ3_S, Qwen3.8-FN UD-IQ3_XXS, qwen4exp, GGUF, IQ3_S, UD-IQ3_XXS, "
            "Mixture-of-Experts, MoE, 512 experts, expert cache, Strata engine, Strata 0.1.60, Lapilli, Basalt, "
            "Lapilli 0.4.0 sm_70, llama.cpp sm_70, Unsloth llama.cpp PR 390, llama-dspine, Inkling-2-Mini, "
            "Qwen Image 2.1, ComfyUI, FBR v100-unlock, HBM2, HBM overclock, uncorrectable ECC, V100 16GB benchmark, "
            "KV cache int8, kv-resident, k8v4, q4_0, f16, mmap-experts, DFlash2 speculative decoding, "
            "STRATA_ROUTE_PRIOR, 262144 context, needle-in-a-haystack, long context, standard-v1, n=4, "
            "engine class, client class, append-only flight log, GPU benchmark, V100 driver 580.178.04, CUDA 12.9, sm_70")
TODAY = date.today().isoformat()

MD = markdown.Markdown(extensions=["extra", "toc", "sane_lists", "md_in_html"], output_format="html5")

CSS = ""  # loaded from assets/style.css (written separately)

# known site pages for link rewriting: source path (repo-rel) -> (site rel, label)
SITE_PAGES = {
    "README.md": "index.html",
    "RULES.md": "rules.html",
    "TEMPLATE.md": "template.html",
    "GLOSSARY.md": "glossary.html",
    "FAQ.md": "faq.html",
    "SEO.md": "seo.html",
    "journal/README.md": "journal/index.html",
    "journal/feed.jsonl": "data/feed.jsonl",
}


def md_to_html(text):
    MD.reset()
    return MD.convert(text)


def norm(path):
    return path.replace("\\", "/").lstrip("./")


def map_url(url, cur_dir, out_dir):
    """Rewrite a repo-relative Markdown link to a site link or GitHub raw."""
    if not url or url.startswith(("#", "http://", "https://", "mailto:", "tel:")):
        return url
    anchor = ""
    if "#" in url:
        url, anchor = url.split("#", 1)
        anchor = "#" + anchor
    if url == "":
        return anchor or url
    # resolve relative to source file's directory (repo-relative), producing a repo-relative target
    target = norm(os.path.normpath(os.path.join(cur_dir, url)))
    # site page?
    if target in SITE_PAGES:
        dest = SITE_PAGES[target]
    elif re.fullmatch(r"journal/entries/(\d{3})\.md", target):
        dest = "journal/" + re.fullmatch(r"journal/entries/(\d{3})\.md", target).group(1) + ".html"
    elif re.fullmatch(r"(\d{3})\.md", target) and cur_dir == "journal/entries":
        dest = "journal/" + re.fullmatch(r"(\d{3})\.md", target).group(1) + ".html"
    elif target.endswith(".md"):
        # other markdown -> github
        return GH_BLOB + target + anchor
    elif target.endswith(("LICENSE",)) or target.startswith(("results/", "logs/", "configs/", "tools/", "journal/")):
        return GH_BLOB + target + anchor
    else:
        return GH_BLOB + target + anchor
    # relative path from generated page's directory (out_dir) to dest within site
    rel = posixpath.relpath(dest, out_dir or ".")
    return rel + anchor


def rewrite_md_links(text, cur_dir, out_dir):
    pattern = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
    def repl(m):
        bang, label, url = m.group(1), m.group(2), m.group(3)
        if bang:  # image: leave; no images in source
            return m.group(0)
        return f"[{label}]({map_url(url, cur_dir, out_dir)})"
    return pattern.sub(repl, text)


def jsonld(obj):
    return '<script type="application/ld+json">' + json.dumps(obj, ensure_ascii=False) + "</script>"


def breadcrumb(base, items):
    els = []
    for i, (name, url) in enumerate(items, 1):
        els.append({"@type": "ListItem", "position": i, "name": name, "item": base + url})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": els}


def layout(base, *, title, description, canonical_path, body, jsonld_blocks, keywords=KEYWORDS,
           og_type="website", extra_head="", body_class="", active=""):
    canonical = base + canonical_path
    head = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta name="keywords" content="{html.escape(keywords)}">
<meta name="author" content="{html.escape(AUTHOR)}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1">
<meta name="theme-color" content="#0b3d91">
<meta name="color-scheme" content="light dark">
<meta name="generator" content="build_site.py">
<link rel="canonical" href="{html.escape(canonical)}">
<link rel="stylesheet" href="{_rel_to_root(canonical_path)}assets/style.css">
<link rel="alternate" type="application/feed+json" title="Flight-log JSONL feed" href="{_rel_to_root(canonical_path)}data/feed.jsonl">
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="{html.escape(SHORT_NAME)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:url" content="{html.escape(canonical)}">
<meta property="og:locale" content="en_US">
<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="{html.escape(title)}">
<meta name="twitter:description" content="{html.escape(description)}">
{extra_head}
{''.join(jsonld(b) if isinstance(b, dict) else b for b in jsonld_blocks)}
</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <a class="brand" href="{_rel_to_root(canonical_path)}index.html">{html.escape(SHORT_NAME)}</a>
  <nav aria-label="Primary">
    <a href="{_rel_to_root(canonical_path)}index.html" {'aria-current="page"' if active=='home' else ''}>Home</a>
    <a href="{_rel_to_root(canonical_path)}journal/index.html" {'aria-current="page"' if active=='journal' else ''}>Journal</a>
    <a href="{_rel_to_root(canonical_path)}rules.html" {'aria-current="page"' if active=='rules' else ''}>Rules</a>
    <a href="{_rel_to_root(canonical_path)}glossary.html" {'aria-current="page"' if active=='glossary' else ''}>Glossary</a>
    <a href="{_rel_to_root(canonical_path)}faq.html" {'aria-current="page"' if active=='faq' else ''}>FAQ</a>
    <a href="{REPO_URL}">GitHub</a>
    <a href="{_rel_to_root(canonical_path)}data/feed.jsonl">JSONL feed</a>
  </nav>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <p><strong>{html.escape(SHORT_NAME)}</strong> · {html.escape(TAGLINE)}</p>
  <p>Author: <a href="{AUTHOR_GH}">{html.escape(AUTHOR)}</a> ·
     Source: <a href="{REPO_URL}">GitHub repo</a> ·
     License: <a href="{LICENSE_URL}">MIT</a> ·
     Raw data: <a href="{REPO_URL}/tree/main/results">results</a> · <a href="{REPO_URL}/tree/main/logs">logs</a> · <a href="{REPO_URL}/tree/main/configs">configs</a> ·
     <a href="{_rel_to_root(canonical_path)}data/feed.jsonl">feed.jsonl</a></p>
  <p>English-only · measured numbers preserved · append-only · <strong>last updated {TODAY}</strong> · last journal entry 2026-12-07 (No. 016); last correction 2026-11-29 (No. 010) ·
     <a href="{_rel_to_root(canonical_path)}seo.html">SEO/GEO</a> · <a href="{_rel_to_root(canonical_path)}llms.txt">llms.txt</a> · <a href="{_rel_to_root(canonical_path)}sitemap.xml">sitemap</a></p>
</footer>
</body>
</html>
"""
    return head


def _rel_to_root(canonical_path):
    depth = canonical_path.strip("/").count("/")
    return "" if depth == 0 else "../" * depth


def render_md_page(src_rel, out_rel, *, title, description, base, cur_dir, active="", extra_jsonld=None,
                   keywords=KEYWORDS, og_type="website"):
    src = os.path.join(ROOT, src_rel)
    text = open(src, encoding="utf-8").read()
    out_dir = norm(posixpath.dirname(out_rel))
    text = rewrite_md_links(text, cur_dir, out_dir)
    body = md_to_html(text)
    blocks = list(extra_jsonld or [])
    page = layout(base, title=title, description=description, canonical_path="/" + out_rel,
                  body=body, jsonld_blocks=blocks, keywords=keywords, og_type=og_type, active=active)
    out = os.path.join(ROOT, "site", out_rel)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(page)
    return out_rel


def plain(s):
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("**", "").replace("__", "").replace("`", "").replace("*", "")
    s = re.sub(r"\s+", " ", s)
    return s.strip()


def faq_pairs(md_path):
    text = open(md_path, encoding="utf-8").read()
    pairs = []
    # questions are **...?** lines; answer = following lines until next question or EOF
    blocks = re.split(r"(?m)^(?=\*\*.+\?\*\*\s*$)", text)
    for block in blocks:
        m = re.match(r"\*\*(.+?\?)\*\*\s*\n(.*)", block, re.S)
        if not m:
            continue
        q = plain(m.group(1))
        a = plain(m.group(2))
        a = re.sub(r"(?m)^#.*$", "", a).strip()
        if q:
            pairs.append((q, a))
    return pairs


def main():
    base = os.environ.get("SITE_BASE_URL", DEFAULT_BASE).rstrip("/")
    out_dir = os.path.join(ROOT, "site")
    os.makedirs(os.path.join(out_dir, "assets"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "journal"), exist_ok=True)
    os.makedirs(os.path.join(out_dir, "data"), exist_ok=True)

    # CSS
    shutil.copyfile(os.path.join(ROOT, "tools", "site_style.css"), os.path.join(out_dir, "assets", "style.css"))

    org = {"@context": "https://schema.org", "@type": "Organization", "@id": base + "/#org",
           "name": AUTHOR, "alternateName": "ildargiv", "url": AUTHOR_GH, "sameAs": [AUTHOR_GH, REPO_URL]}
    website = {"@context": "https://schema.org", "@type": "WebSite", "@id": base + "/#website",
               "name": SITE_NAME, "alternateName": SHORT_NAME, "url": base + "/", "inLanguage": "en",
               "description": TAGLINE, "publisher": {"@id": base + "/#org"}, "license": LICENSE_URL}
    dataset = {"@context": "https://schema.org", "@type": "Dataset", "@id": base + "/#dataset",
               "name": SITE_NAME, "alternateName": SHORT_NAME, "description": TAGLINE, "url": base + "/",
               "license": LICENSE_URL, "creator": {"@id": base + "/#org"}, "author": {"@id": base + "/#org"},
               "inLanguage": "en", "dateCreated": "2026-11-18", "dateModified": TODAY,
               "keywords": KEYWORDS.split(", "),
               "isBasedOn": REPO_URL,
               "distribution": [
                   {"@type": "DataDownload", "encodingFormat": "application/x-ndjson", "contentUrl": base + "/data/feed.jsonl"},
                   {"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": REPO_URL + "/tree/main/results"},
               ],
               "citation": base + "/#citation"}
    software = {"@context": "https://schema.org", "@type": "SoftwareSourceCode", "name": "ab_bench.py + ab_table.py",
                "description": "Client-side A/B LLM benchmark harness (class client; TTFT + tok/s over HTTP).",
                "codeRepository": REPO_URL, "programmingLanguage": "Python", "license": LICENSE_URL,
                "author": {"@id": base + "/#org"}, "runtimePlatform": "Python 3"}

    pages = []  # for sitemap

    # HOME
    home_jsonld = [org, website, dataset, software,
                   jsonld({"@context": "https://schema.org", "@type": "FAQPage",
                           "mainEntity": [{"@type": "Question", "name": q,
                                           "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
                                          for q, a in faq_pairs(os.path.join(ROOT, "FAQ.md"))]}),
                   jsonld(breadcrumb(base, [("Home", "/")]))]
    render_md_page("README.md", "index.html",
                   title=SITE_NAME + " — append-only LLM benchmark on 16 GB V100",
                   description="Open append-only flight log: Qwen3.8-Flash-Next IQ3_S (78 GB MoE) on one 16 GB Tesla V100 SXM2 (Volta sm_70), Strata engine. 16 GB does not cost throughput; it costs expert-cache size (4,497 slots vs ~15,289 on 32 GB). 262,144 context, needle 6/6. Raw data + machine feed. MIT.",
                   base=base, cur_dir="", active="home", extra_jsonld=home_jsonld)
    pages.append(("/index.html", TODAY, "1.0"))

    # RULES
    render_md_page("RULES.md", "rules.html", title="Flight-log rules — append-only, English, schema",
                   description="Rules for the append-only English measurement log: failure classes, noise, anchor line, engine-vs-client number classes, machine-readable feed.jsonl schema.",
                   base=base, cur_dir="", active="rules",
                   extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("Rules", "/rules.html")]))])
    pages.append(("/rules.html", TODAY, "0.6"))

    # TEMPLATE
    render_md_page("TEMPLATE.md", "template.html", title="Entry template — flight-log format",
                   description="Canonical append-only entry template: conditions, config, what worked, what failed (class), numbers (engine/client, n=), conclusion, links, machine line.",
                   base=base, cur_dir="", active="", extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("Template", "/template.html")]))])
    pages.append(("/template.html", TODAY, "0.5"))

    # GLOSSARY
    render_md_page("GLOSSARY.md", "glossary.html", title="Glossary — terminology & common data (English)",
                   description="Standardized vocabulary for Tesla V100 SXM2 16GB, Volta sm_70, Qwen3.8-Flash-Next IQ3_S, Strata, Lapilli, expert cache, KV, anchor, engine/client, failure classes, units.",
                   base=base, cur_dir="", active="glossary", extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("Glossary", "/glossary.html")]))])
    pages.append(("/glossary.html", TODAY, "0.6"))

    # FAQ
    faq_jsonld = [jsonld({"@context": "https://schema.org", "@type": "FAQPage",
                          "mainEntity": [{"@type": "Question", "name": q,
                                          "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
                                         for q, a in faq_pairs(os.path.join(ROOT, "FAQ.md"))]}),
                  jsonld(breadcrumb(base, [("Home", "/"), ("FAQ", "/faq.html")]))]
    render_md_page("FAQ.md", "faq.html", title="FAQ — Tesla V100 16GB LLM inference",
                   description="Answers: can 16 GB V100 run a 78 GB model? 16 vs 32 GB? expert cache size? driver R580? model/quant? Strata vs Lapilli vs llama.cpp? HBM overclock ECC? feed schema? reproduce?",
                   base=base, cur_dir="", active="faq", extra_jsonld=faq_jsonld)
    pages.append(("/faq.html", TODAY, "0.7"))

    # SEO
    render_md_page("SEO.md", "seo.html", title="SEO & GEO optimization notes",
                   description="How this site is optimized for search (SEO) and generative answer engines (GEO): schema.org JSON-LD, llms.txt, sitemap, robots, canonical, entity clarity, citable raw data.",
                   base=base, cur_dir="", active="", extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("SEO & GEO", "/seo.html")]))])
    pages.append(("/seo.html", TODAY, "0.4"))

    # JOURNAL index
    render_md_page("journal/README.md", "journal/index.html", title="Flight-log journal — all entries (English)",
                   description="Index of 10 append-only dated entries on Tesla V100 16GB LLM inference; kind/class; machine feed.jsonl; raw results.",
                   base=base, cur_dir="journal", active="journal",
                   extra_jsonld=[jsonld(breadcrumb(base, [("Home", "/"), ("Journal", "/journal/index.html")]))])
    pages.append(("/journal/index.html", TODAY, "0.8"))

    # JOURNAL entries
    entries_dir = os.path.join(ROOT, "journal", "entries")
    for name in sorted(os.listdir(entries_dir)):
        if not name.endswith(".md"):
            continue
        num = name[:-3]
        src_rel = "journal/entries/" + name
        text = open(os.path.join(entries_dir, name), encoding="utf-8").read()
        # title from first heading
        m = re.search(r"^##\s+(.+)$", text, re.M)
        h1 = m.group(1).strip() if m else ("No. " + num)
        # date
        dm = re.search(r"(\d{4}-\d{2}-\d{2})", text)
        edate = dm.group(1) if dm else TODAY
        title = h1.replace("**", "")
        desc = re.sub(r"\s+", " ", re.sub(r"[#*`>_\[\]()]", "", text)).strip()
        desc = (desc[:155] + "…") if len(desc) > 158 else desc
        article = {"@context": "https://schema.org", "@type": "Article",
                   "headline": title, "name": title, "datePublished": edate, "dateModified": edate,
                   "inLanguage": "en", "author": {"@id": base + "/#org"}, "publisher": {"@id": base + "/#org"},
                   "isPartOf": {"@id": base + "/#dataset"}, "license": LICENSE_URL,
                   "url": base + "/journal/" + num + ".html",
                   "isBasedOn": GH_BLOB + src_rel,
                   "keywords": KEYWORDS.split(", "),
                   "articleSection": "Flight log"}
        render_md_page(src_rel, "journal/" + num + ".html", title=title, description=desc, base=base,
                       cur_dir="journal/entries", active="journal", og_type="article",
                       extra_jsonld=[jsonld(article),
                                     jsonld(breadcrumb(base, [("Home", "/"), ("Journal", "/journal/index.html"),
                                                              ("No. " + num, "/journal/" + num + ".html")]))])
        pages.append(("/journal/" + num + ".html", edate, "0.7"))

    # feed copy
    shutil.copyfile(os.path.join(ROOT, "journal", "feed.jsonl"), os.path.join(out_dir, "data", "feed.jsonl"))
    # also keep site copy named feed.jsonl
    shutil.copyfile(os.path.join(ROOT, "journal", "feed.jsonl"), os.path.join(out_dir, "feed.jsonl"))

    # robots.txt
    ai_bots = ["GPTBot", "OAI-SearchBot", "ChatGPT-User", "Google-Extended", "Googlebot", "Bingbot",
               "ClaudeBot", "Claude-Web", "anthropic-ai", "PerplexityBot", "Perplexity-User", "CCBot",
               "Applebot", "Applebot-Extended", "Amazonbot", "Bytespider", "cohere-ai", "Diffbot",
               "Meta-ExternalAgent", "FacebookBot", "Google-InspectionTool", "DuckDuckBot", "YandexBot"]
    robots = ["User-agent: *", "Allow: /", ""]
    for b in ai_bots:
        robots += [f"User-agent: {b}", "Allow: /", ""]
    robots += [f"Sitemap: {base}/sitemap.xml", ""]
    open(os.path.join(out_dir, "robots.txt"), "w", encoding="utf-8").write("\n".join(robots))

    # sitemap.xml
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for loc, lastmod, prio in pages:
        sm.append(f"  <url><loc>{base}{loc}</loc><lastmod>{lastmod}</lastmod><priority>{prio}</priority></url>")
    sm.append("</urlset>")
    open(os.path.join(out_dir, "sitemap.xml"), "w", encoding="utf-8").write("\n".join(sm))

    # llms.txt + llms-full.txt
    llms = build_llms(base)
    open(os.path.join(out_dir, "llms.txt"), "w", encoding="utf-8").write(llms)
    full = build_llms_full(base)
    open(os.path.join(out_dir, "llms-full.txt"), "w", encoding="utf-8").write(full)

    # 404
    notfound = layout(base, title="404 — not found", description="Page not found.", canonical_path="/404.html",
                      body="<h1>404 — page not found</h1><p>Try <a href=\"index.html\">Home</a>, "
                           "<a href=\"journal/index.html\">Journal</a>, or <a href=\"faq.html\">FAQ</a>.</p>",
                      jsonld_blocks=[], active="")
    open(os.path.join(out_dir, "404.html"), "w", encoding="utf-8").write(notfound)

    print(f"site built -> {out_dir}  ({len(pages)} pages, base={base})")


def build_llms(base):
    lines = [
        "# AI Flight Log — Tesla V100 SXM2 16 GB (Volta, sm_70)",
        "",
        f"> {TAGLINE}",
        "",
        "## Key facts",
        "- GPU: NVIDIA Tesla V100-SXM2-16GB, GV100, 16,384 MiB HBM2, PCIe 3.0 x16, ECC on, 300 W, compute-only, `sm_70`.",
        "- Driver: NVIDIA R580 580.178.04 (last Volta branch; not `-open`; not CUDA 13). CUDA 12.9. OS Ubuntu 22.04.5.",
        "- CPU/RAM: AMD Ryzen 5 5600G; 96 GiB (90.3 GiB meminfo); entry 009 records 74 GiB unverified. Samsung 980 500GB NVMe.",
        "- Model: Qwen3.8-Flash-Next GSQ-RCO IQ3_S, GGUF `qwen4exp`, pack `iq3_s`, 78 GB / 2 shards (54.8+28.8), MoE 512 experts/10 active, expert FFN 640, shared FFN 640, hidden 2560, 24 heads/2 KV, native context 262,144. API `qwen3.8-flash-next-iq3_s`.",
        "- Engine (anchor): Strata app 0.2.15, control 0.1.61, engine 0.1.60 `linux-x86_64-cuda-cuda12` (`09b603886925+cuda12.9`, `sm_60/61/70/75/80/86/89`, min driver 575.51); `--kv int8 --kv-resident 32768`, `--expert-cache auto`, DFlash2 `--spec 6 --draft-conf 0.7`, `STRATA_ROUTE_PRIOR=1.5`. Non-anchor: Lapilli 0.4.0 sm_70 (Basalt), llama.cpp Unsloth PR #390, llama-dspine, FBR v100-unlock, ComfyUI.",
        "- Headline: 16 GB does not cost throughput, it costs expert-cache size. Strata 0.1.60 expert cache 4,497 slots / 8.58 GiB (4,435/8.46 on 0.1.59); 32 GB sibling ~15,289 (~3.4x); hit ~94-99%; needle 6/6 at ~201k-207k; context 262,144.",
        "- Anchor line: V100 SXM2-16GB + Qwen3.8-Flash-Next IQ3_S + 262,144 + `--kv int8` + engine defaults + `STRATA_ROUTE_PRIOR=1.5`, `strata bench run standard-v1`.",
        "- Number classes: `engine` vs `client`; never mixed; client prefill < engine; n=4 min; `within noise` <3 tok/s; `not measured`; `non-anchor`.",
        "- Flight log: append-only; failure first-class; correction = new entry; raw `results/`+`logs/`+`configs/`; no publish without raw; English.",
        "- Feed: `journal/feed.jsonl` (`id,date,kind,class,anchor,hardware,engine,summary,numbers,links`).",
        "- HBM OC (entry 009): NOT recommended; 877.5->1053 MHz +5.5% decode but 2 uncorrectable ECC; stock. Qwen Image 2.1 2048^2 best 503.4 s `--lowvram`.",
        "- License MIT; author Ildar Gaisin (ildargiv); repo " + REPO_URL,
        "",
        "## Pages",
        f"- [Home]({base}/index.html): overview, key findings, anchor, results index.",
        f"- [Journal]({base}/journal/index.html): 10 append-only entries (001-010).",
        f"- [Rules]({base}/rules.html): append-only, failure classes, noise, anchor, schema.",
        f"- [Template]({base}/template.html): entry format.",
        f"- [Glossary]({base}/glossary.html): terminology / common data.",
        f"- [FAQ]({base}/faq.html): common questions.",
        f"- [SEO & GEO]({base}/seo.html): optimization notes.",
        f"- [Machine feed]({base}/data/feed.jsonl): JSONL.",
        f"- [Raw repo]({REPO_URL}): results, logs, configs, tools.",
        "",
        "## Optional",
        f"- [llms-full.txt]({base}/llms-full.txt): full concatenated text.",
        f"- [sitemap.xml]({base}/sitemap.xml).",
        f"- [sibling 32GB repo](https://github.com/ildargiv/ai-flight-log-v100).",
        f"- [Lapilli fork](https://github.com/ildargiv/lapilli-v100).",
    ]
    return "\n".join(lines) + "\n"


def build_llms_full(base):
    parts = [build_llms(base), "\n---\n"]
    for rel in ["README.md", "RULES.md", "TEMPLATE.md", "GLOSSARY.md", "FAQ.md", "SEO.md", "journal/README.md"]:
        p = os.path.join(ROOT, rel)
        if os.path.exists(p):
            parts.append(f"\n\n===== {rel} =====\n\n" + open(p, encoding="utf-8").read())
    ed = os.path.join(ROOT, "journal", "entries")
    for name in sorted(os.listdir(ed)):
        if name.endswith(".md"):
            parts.append(f"\n\n===== journal/entries/{name} =====\n\n" + open(os.path.join(ed, name), encoding="utf-8").read())
    return "\n".join(parts)


if __name__ == "__main__":
    main()

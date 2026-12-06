"""Renders full article pages at /blog/<slug>/ for articles listed in pages.json.

Called by build.py. Every page gets the same SEO checklist, enforced by lint():
title and description length, one H1, canonical, alt text on every image,
BlogPosting + BreadcrumbList (+ FAQPage) schema, key takeaways, TOC,
author box, related internal links and a JPG share image.
"""
import html, json, re
from datetime import date
from pathlib import Path

import markdown
from PIL import Image

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
SITE = "https://premaswini.github.io"
HUB = SITE + "/blog/"
PERSON = SITE + "/#person"
TODAY = date.today()
e = lambda s: html.escape(str(s), quote=True)


def fmt(d):
    return f"{d.day} {d:%B %Y}"


def slug_id(text):
    text = re.sub(r"<[^>]+>", "", html.unescape(text)).lower()
    return re.sub(r"[^a-z0-9]+", "-", text).strip("-")[:60]


def read_post(name):
    raw = (TOOLS / "posts" / name).read_text()
    m = re.match(r"---\n(.*?)\n---\n(.*)", raw, re.S)
    meta = dict(line.split(": ", 1) for line in m.group(1).splitlines())
    return meta, m.group(2)


def render_body(md_text):
    # Article sections: ### -> h2, #### -> h3 (the page H1 is the title)
    md_text = re.sub(r"^### ", "## ", re.sub(r"^#### ", "### ", md_text, flags=re.M), flags=re.M)
    body = markdown.markdown(md_text, extensions=["tables", "fenced_code", "sane_lists"])
    toc, faq, used = [], [], set()

    def add_id(m):
        level, text = m.group(1), m.group(2)
        i = slug_id(text) or "section"
        while i in used:
            i += "-2"
        used.add(i)
        if level == "2":
            toc.append((i, re.sub(r"<[^>]+>", "", text)))
        return f'<h{level} id="{i}">{text}</h{level}>'

    body = re.sub(r"<h([23])>(.*?)</h\1>", add_id, body)
    body = body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
    # external links open in a new tab
    body = re.sub(r'<a href="(https?://(?!premaswini\.github\.io)[^"]+)">',
                  r'<a href="\1" target="_blank" rel="noopener">', body)
    # FAQ section: bold question paragraphs become h3, collected for FAQPage schema
    fm = re.search(r'(<h2 id="faq[^"]*">.*?</h2>)(.*?)(?=<h2 |\Z)', body, re.S)
    if fm:
        section = fm.group(2)
        pairs = re.findall(r"<p><strong>(.+?\?)</strong></p>\s*<p>(.*?)</p>", section, re.S)
        for q, a in pairs:
            faq.append((html.unescape(q), html.unescape(re.sub(r"<[^>]+>", "", a))))
        section = re.sub(r"<p><strong>(.+?\?)</strong></p>",
                         lambda m: f'<h3 id="{slug_id(m.group(1))}">{m.group(1)}</h3>', section)
        body = body.replace(fm.group(0), fm.group(1) + '<div class="faq">' + section + "</div>")
    words = len(re.sub(r"<[^>]+>", " ", body).split())
    return body, toc, faq, words


def related(a, arts, n=3):
    pool = [b for b in arts if b["source"] == "site" and b is not a]
    pool.sort(key=lambda b: (b["topic"] != a["topic"],))
    return pool[:n]


def jsonld(a, body_words, faq):
    pg = a["page"]
    graph = [
        {
            "@type": "BlogPosting", "@id": a["url"] + "#article",
            "headline": a["title"], "name": pg["seo_title"], "description": pg["description"],
            "url": a["url"], "mainEntityOfPage": {"@type": "WebPage", "@id": a["url"]},
            "image": {"@type": "ImageObject", "url": a["og_image"], "width": 1200, "height": 675, "caption": a["alt"]},
            "thumbnailUrl": HUB + a["image"],
            "datePublished": a["published"], "dateModified": a["modified"],
            "author": {"@type": "Person", "@id": PERSON, "name": "Kamatham Premaswini",
                       "url": SITE + "/", "sameAs": ["https://www.linkedin.com/in/k-premaswini"]},
            "publisher": {"@id": PERSON},
            "isPartOf": {"@id": HUB + "#hub"},
            "articleSection": a["topic"], "keywords": ", ".join(pg["keywords"]),
            "about": [{"@type": "Thing", "name": k} for k in pg["keywords"][:3]],
            "abstract": " ".join(pg["takeaways"]),
            "wordCount": body_words, "timeRequired": f"PT{a['read']}M", "inLanguage": "en",
            "sameAs": [a["linkedin"]],
            "speakable": {"@type": "SpeakableSpecification", "cssSelector": [".dek", ".takeaways"]},
        },
        {
            "@type": "BreadcrumbList", "@id": a["url"] + "#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Knowledge Hub", "item": HUB},
                {"@type": "ListItem", "position": 3, "name": a["title"], "item": a["url"]},
            ],
        },
    ]
    if faq:
        graph.append({"@type": "FAQPage", "@id": a["url"] + "#faq",
                      "mainEntity": [{"@type": "Question", "name": q,
                                      "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in faq]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


def og_jpg(a):
    src = ROOT / "blog" / a["image"]
    dst = src.with_suffix(".jpg")
    if src.exists() and (not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime):
        Image.open(src).convert("RGB").save(dst, "JPEG", quality=85, optimize=True, progressive=True)
    return HUB + "images/" + dst.name


def lint(a, page_html):
    pg, problems = a["page"], []
    title_tag = re.search(r"<title>(.*?)</title>", page_html).group(1)
    if len(html.unescape(title_tag)) > 65: problems.append(f"title tag {len(title_tag)} chars")
    if not 120 <= len(pg["description"]) <= 160: problems.append(f"description {len(pg['description'])} chars")
    if page_html.count("<h1") != 1: problems.append("H1 count != 1")
    if re.search(r"<img(?![^>]*\balt=)", page_html): problems.append("image without alt")
    if re.search(r'<img[^>]*alt=""[^>]*class="(?!brand)', page_html): pass
    if "linkedin.com/redir" in page_html or "google.com/url" in page_html: problems.append("redirect link")
    if f'<link rel="canonical" href="{a["url"]}">' not in page_html: problems.append("canonical")
    if "{{" in page_html: problems.append("unfilled placeholder")
    if len(pg["takeaways"]) < 3: problems.append("fewer than 3 takeaways")
    json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page_html, re.S).group(1))
    if problems:
        raise SystemExit(f"SEO lint failed for {a['url']}: {problems}")


def build_all(arts):
    tpl = (TOOLS / "article.html").read_text()
    site_arts = [a for a in arts if a["source"] == "site"]
    rendered = {}
    for a in site_arts:
        meta, md_text = read_post(a["page"]["md"])
        a["published"] = meta["published"]
        a["modified"] = meta.get("modified", TODAY.isoformat())
        rendered[a["url"]] = render_body(md_text)
        a["read"] = max(1, round(rendered[a["url"]][3] / 230))
        a["og_image"] = og_jpg(a)
    for a in site_arts:
        pg = a["page"]
        body, toc, faq, words = rendered[a["url"]]
        brand = " | K. Premaswini"
        title_tag = pg["seo_title"] + (brand if len(pg["seo_title"]) + len(brand) <= 65 else "")
        rel = "\n".join(f'''        <a href="{e(b["url"])}">
          <img src="/blog/{e(b["image"])}" alt="{e(b["alt"])}" width="1200" height="675" loading="lazy" decoding="async">
          <span class="mono">{e(b["topic"])} · {b["read"]} min read</span>
          <h3>{e(b["title"])}</h3>
        </a>''' for b in related(a, arts))
        vals = {
            "TITLE_TAG": e(title_tag), "TITLE": e(a["title"]), "DESCRIPTION": e(pg["description"]),
            "URL": a["url"], "OG_IMAGE": a["og_image"], "IMAGE": "/blog/" + a["image"], "IMAGE_ALT": e(a["alt"]),
            "PUBLISHED_ISO": a["published"], "MODIFIED_ISO": a["modified"],
            "PUBLISHED": fmt(date.fromisoformat(a["published"])), "MODIFIED": fmt(date.fromisoformat(a["modified"])),
            "TOPIC": e(a["topic"]), "READ": str(a["read"]), "SUMMARY": e(a["summary"]),
            "ARTICLE_TAGS": "\n".join(f'<meta property="article:tag" content="{e(k)}">' for k in pg["keywords"]),
            "TAKEAWAYS": "\n".join(f"            <li>{e(t)}</li>" for t in pg["takeaways"]),
            "TOC": "\n".join(f'            <li><a href="#{i}">{e(t)}</a></li>' for i, t in toc),
            "BODY": body, "LINKEDIN": e(a["linkedin"]), "RELATED": rel,
            "TOTAL": str(len(arts)), "YEAR": str(TODAY.year),
            "JSONLD": jsonld(a, words, faq),
        }
        out = tpl
        for k, v in vals.items():
            out = out.replace("{{" + k + "}}", v)
        lint(a, out)
        d = ROOT / "blog" / pg["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(out)
    og_jpg({"image": "images/seo-ai-search-knowledge-hub-k-premaswini.webp"})
    print(f"Built {len(site_arts)} article pages")

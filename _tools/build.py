#!/usr/bin/env python3
"""Builds the Knowledge Hub from _tools/articles.json.

Run from the repo root:  python3 _tools/build.py [--covers]

Writes blog/index.html (fully pre-rendered for crawlers), blog/feed.xml,
the /blog/ entry in sitemap.xml and the Knowledge Hub section of llms.txt.
--covers also regenerates the cover images in blog/images.
"""
import html, json, re, subprocess, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "_tools"
SITE = "https://premaswini.github.io"
HUB = SITE + "/blog/"
PERSON = SITE + "/#person"
TODAY = date.today()
ORDER = ["AI Search", "SEO", "Local SEO", "Content", "Analytics", "AI Tools", "Business & Growth"]
TAG = {"AI Search": "ai", "SEO": "seo", "Local SEO": "local", "Content": "content",
       "Analytics": "analytics", "AI Tools": "tools", "Business & Growth": "growth"}
STOP = set("the a an of to for in and what id i d on before its it your you so is heres here s how why t just all that with without they".split())
ARROW = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
e = lambda s: html.escape(str(s), quote=True)


def slugify(title):
    words = re.sub(r"[^a-z0-9]+", " ", re.sub(r"[’'\"]", "", title.lower())).split()
    return "-".join([w for w in words if w not in STOP][:8])


def load():
    arts = json.loads((TOOLS / "articles.json").read_text())
    n = len(arts)
    for i, a in enumerate(arts):
        a["slug"] = slugify(a["title"])
        a["no"] = n - i
        a.setdefault("source", "linkedin")
        a["image"] = f"images/{a['slug']}.webp"
        a["alt"] = f"Cover image for “{a['title']}” by K. Premaswini"
    pages = json.loads((TOOLS / "pages.json").read_text())
    for a in arts:
        pg = pages.get(a["url"])
        if pg:
            a["page"] = pg
            a["linkedin"] = a["url"]
            a["url"] = HUB + pg["slug"] + "/"
            a["source"] = "site"
            a["slug"] = pg["slug"]
            a["image"] = f"images/{a['slug']}.webp"
    slugs = [a["slug"] for a in arts]
    dups = {s for s in slugs if slugs.count(s) > 1}
    if dups:
        sys.exit(f"Duplicate slugs: {dups}")
    return arts


def link_attrs(a):
    return ' target="_blank" rel="noopener"' if a["source"] == "linkedin" else ""


def where(a):
    return "Read on LinkedIn ↗" if a["source"] == "linkedin" else "Read article"


def feature(a):
    return f'''<a class="feature" href="{e(a["url"])}"{link_attrs(a)}>
    <div class="art"><img src="{e(a["image"])}" alt="{e(a["alt"])}" width="1200" height="675" fetchpriority="high" decoding="async"><span class="latest mono">Latest</span></div>
    <div class="body">
      <span class="mono">{e(a["topic"])} · {a["read"]} min read</span>
      <h2>{e(a["title"])}</h2>
      <p>{e(a["summary"])}</p>
      <div class="go"><span class="mono">{where(a)}</span><span class="play">{ARROW}</span></div>
    </div>
  </a>'''


def row(a):
    return f'''<a class="row" href="{e(a["url"])}"{link_attrs(a)}>
    <div class="num">No.<b>{a["no"]:02d}</b></div>
    <img class="thumb" src="{e(a["image"])}" alt="{e(a["alt"])}" width="1200" height="675" loading="lazy" decoding="async">
    <div>
      <h3>{e(a["title"])}</h3>
      <p>{e(a["summary"])}</p>
      <div class="meta"><span class="tag {TAG.get(a["topic"], "")}">{e(a["topic"])}</span><span class="mono">{a["read"]} min read</span><span class="mono">{where(a)}</span></div>
    </div>
    <span class="play">{ARROW}</span>
  </a>'''


def chips(arts):
    topics = sorted({a["topic"] for a in arts}, key=lambda t: ORDER.index(t) if t in ORDER else 99)
    out = [f'<button class="chip" type="button" data-t="All" aria-pressed="true">All<span class="n">{len(arts)}</span></button>']
    for t in topics:
        n = sum(a["topic"] == t for a in arts)
        out.append(f'<button class="chip" type="button" data-t="{e(t)}" aria-pressed="false">{e(t)}<span class="n">{n}</span></button>')
    return "".join(out)


def onsite(url, arts):
    for a in arts:
        if a.get("linkedin") == url:
            return a["url"]
    return url


def faq_html(faq):
    return "\n".join(f'''        <div class="qa">
          <h3>{e(f["q"])}</h3>
          <p>{e(f["a"])} <a href="{e(f["link"])}"{"" if f["link"].startswith(SITE) else ' target="_blank" rel="noopener"'}>{e(f["label"])}{"" if f["link"].startswith(SITE) else " ↗"}</a></p>
        </div>''' for f in faq)


def jsonld(arts, faq):
    graph = [
        {
            "@type": "Person", "@id": PERSON,
            "name": "Kamatham Premaswini", "alternateName": ["K. Premaswini", "Prema"],
            "jobTitle": "Senior SEO & AI Search Strategist",
            "image": SITE + "/premaswini-photo.jpg", "url": SITE + "/",
            "address": {"@type": "PostalAddress", "addressLocality": "Hyderabad", "addressCountry": "IN"},
            "sameAs": ["https://www.linkedin.com/in/k-premaswini"],
            "knowsAbout": ["Search Engine Optimization", "Answer Engine Optimization", "Generative Engine Optimization",
                           "AI Search", "Local SEO", "Technical SEO", "Content Strategy", "Google Analytics 4"],
        },
        {
            "@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/",
            "name": "Kamatham Premaswini", "publisher": {"@id": PERSON}, "inLanguage": "en",
        },
        {
            "@type": ["CollectionPage", "Blog"], "@id": HUB + "#hub", "url": HUB,
            "name": "SEO & AI Search Knowledge Hub by K. Premaswini",
            "description": f"{len(arts)} articles by K. Premaswini on AI search, GEO, AEO, SEO, local SEO, content and analytics.",
            "inLanguage": "en", "isPartOf": {"@id": SITE + "/#website"},
            "author": {"@id": PERSON}, "publisher": {"@id": PERSON},
            "dateModified": TODAY.isoformat(),
            "about": [{"@type": "Thing", "name": n} for n in ["Search Engine Optimization", "Answer Engine Optimization", "Generative Engine Optimization", "AI Search"]],
            "primaryImageOfPage": {"@type": "ImageObject", "url": HUB + "images/seo-ai-search-knowledge-hub-k-premaswini.webp", "width": 1200, "height": 675},
            "breadcrumb": {"@id": HUB + "#breadcrumb"},
            "mainEntity": {"@id": HUB + "#articles"},
        },
        {
            "@type": "BreadcrumbList", "@id": HUB + "#breadcrumb",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "Knowledge Hub", "item": HUB},
            ],
        },
        {
            "@type": "ItemList", "@id": HUB + "#articles", "numberOfItems": len(arts),
            "itemListOrder": "https://schema.org/ItemListOrderDescending",
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "item": {
                    "@type": "Article", "headline": a["title"], "description": a["summary"], "url": a["url"],
                    "author": {"@id": PERSON}, "articleSection": a["topic"], "keywords": ", ".join(a["tags"]),
                    "timeRequired": f"PT{a['read']}M",
                    "image": {"@type": "ImageObject", "url": HUB + a["image"], "width": 1200, "height": 675},
                }} for i, a in enumerate(arts)
            ],
        },
        {
            "@type": "FAQPage", "@id": HUB + "#quick-answers",
            "mainEntity": [{"@type": "Question", "name": f["q"],
                            "acceptedAnswer": {"@type": "Answer", "text": f["a"], "url": f["link"]}} for f in faq],
        },
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


def js_articles(arts):
    keep = ["title", "url", "summary", "topic", "tags", "read", "source", "image", "alt"]
    return json.dumps([{k: a[k] for k in keep} for a in arts], ensure_ascii=False, indent=1)


def build_page(arts, faq):
    t = (TOOLS / "template.html").read_text()
    vals = {
        "JSONLD": jsonld(arts, faq), "ARTICLES": js_articles(arts), "CHIPS": chips(arts),
        "FEATURE": feature(arts[0]), "ROWS": "\n".join(row(a) for a in arts[1:]),
        "TOTAL": str(len(arts)), "FAQ": faq_html(faq),
        "UPDATED_ISO": TODAY.isoformat(), "UPDATED": f"{TODAY.day} {TODAY:%B %Y}",
    }
    for k, v in vals.items():
        t = t.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[A-Z_]+\}\}", t)
    if left:
        sys.exit(f"Unfilled placeholders: {left}")
    (ROOT / "blog" / "index.html").write_text(t)


def pubdate(a):
    if "published" not in a:
        return ""
    d = date.fromisoformat(a["published"])
    return f"\n    <pubDate>{d:%a, %d %b %Y} 09:00:00 +0530</pubDate>"


def build_feed(arts):
    items = "\n".join(f'''  <item>
    <title>{e(a["title"])}</title>
    <link>{e(a["url"])}</link>
    <guid isPermaLink="true">{e(a["url"])}</guid>
    <description>{e(a["summary"])}</description>
    <category>{e(a["topic"])}</category>
    <dc:creator>K. Premaswini</dc:creator>{pubdate(a)}
    <enclosure url="{HUB}{a["image"]}" type="image/webp" length="0"/>
  </item>''' for a in arts)
    feed = f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom" xmlns:dc="http://purl.org/dc/elements/1.1/">
<channel>
  <title>SEO &amp; AI Search Knowledge Hub by K. Premaswini</title>
  <link>{HUB}</link>
  <atom:link href="{HUB}feed.xml" rel="self" type="application/rss+xml"/>
  <description>Articles on AI search, GEO, AEO, SEO, local SEO, content and analytics by K. Premaswini, Senior SEO and AI Search Strategist.</description>
  <language>en</language>
  <lastBuildDate>{TODAY:%a, %d %b %Y} 00:00:00 +0530</lastBuildDate>
{items}
</channel>
</rss>
'''
    (ROOT / "blog" / "feed.xml").write_text(feed)


def build_sitemap(arts):
    path = ROOT / "sitemap.xml"
    s = path.read_text()
    if "xmlns:image" not in s:
        s = s.replace('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
                      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"\n        xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">')
    imgs = [f"{HUB}images/seo-ai-search-knowledge-hub-k-premaswini.webp"] + [HUB + a["image"] for a in arts]
    block = "  <url>\n    <loc>" + HUB + "</loc>\n    <lastmod>" + TODAY.isoformat() + "</lastmod>\n" + \
        "".join(f"    <image:image><image:loc>{u}</image:loc></image:image>\n" for u in imgs) + "  </url>\n"
    s = re.sub(r"  <url>\s*<loc>" + re.escape(HUB) + r"</loc>.*?</url>\n", "", s, flags=re.S)
    for a in arts:
        if a["source"] != "site":
            continue
        s = re.sub(r"  <url>\s*<loc>" + re.escape(a["url"]) + r"</loc>.*?</url>\n", "", s, flags=re.S)
        block += (f"  <url>\n    <loc>{a['url']}</loc>\n    <lastmod>{a['modified']}</lastmod>\n"
                  f"    <image:image><image:loc>{HUB}{a['image']}</image:loc></image:image>\n  </url>\n")
    s = s.replace("</urlset>", block + "</urlset>")
    path.write_text(s)


def build_llms(arts):
    path = ROOT / "llms.txt"
    s = path.read_text()
    lines = ["## Knowledge Hub", "",
             f"SEO & AI Search Knowledge Hub ({HUB}): {len(arts)} articles by K. Premaswini, grouped by topic. Each link opens the full article.", ""]
    for t in ORDER:
        group = [a for a in arts if a["topic"] == t]
        if not group:
            continue
        lines.append(f"### {t}")
        lines += [f"- [{a['title']}]({a['url']}): {a['summary']}" for a in group]
        lines.append("")
    section = "\n".join(lines)
    if "## Knowledge Hub" in s:
        s = re.sub(r"## Knowledge Hub\n.*?(?=\n## (?!#)|\Z)", section.rstrip() + "\n", s, flags=re.S)
    else:
        s = s.replace("## Links", section + "\n## Links")
    path.write_text(s)


if __name__ == "__main__":
    arts = load()
    faq = json.loads((TOOLS / "faq.json").read_text())
    for f in faq:
        f["link"] = onsite(f["link"], arts)
    if "--covers" in sys.argv:
        tmp = TOOLS / ".arts.json"
        tmp.write_text(json.dumps(arts))
        subprocess.run([sys.executable, str(TOOLS / "covers.py"), str(tmp), str(ROOT / "blog" / "images")], check=True)
        tmp.unlink()
    import articles as article_builder
    article_builder.build_all(arts)
    build_page(arts, faq)
    build_feed(arts)
    build_sitemap(arts)
    build_llms(arts)
    print(f"Built {len(arts)} articles")

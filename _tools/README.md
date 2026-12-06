# Knowledge Hub tools

Not published (folders starting with `_` are skipped by GitHub Pages).

- `articles.json` — the article list, newest first.
- `faq.json` — the Quick answers section.
- `template.html` — page design.
- `build.py` — run `python3 _tools/build.py --covers` from the repo root after editing.
  It rebuilds `blog/index.html` (pre-rendered for crawlers), `blog/feed.xml`,
  the `/blog/` entry in `sitemap.xml`, the Knowledge Hub list in `llms.txt`,
  and (with `--covers`) the images in `blog/images/`.

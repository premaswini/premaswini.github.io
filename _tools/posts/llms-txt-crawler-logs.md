---
linkedin: https://www.linkedin.com/pulse/i-recommended-llmstxt-crawler-logs-changed-my-mind-premaswini-oxddf/
published: 2026-11-13
---
Earlier this month I listed "add an llms.txt file" in my 30-day GEO playbook. I've suggested it to clients too.

Then I looked at what the crawler logs actually show. I owe you an update.

### What llms.txt was supposed to do

The idea is simple: a plain-text file at the root of your site that tells AI tools which pages matter and what your business does. A sitemap for large language models.

It sounds sensible. The problem is that almost nobody is reading it.

### What the logs show

These figures come from a round-up of crawler studies published by [Optimizely](https://www.optimizely.com/field-notes/articles/does-llms-txt-work/):

| Study | Sample | What it found |
|---|---|---|
| Ahrefs | 137,210 domains | 97% of llms.txt files received zero requests in May 2026. Fewer than one in five requests came from named AI tools, led by GPTBot and Claude Code. |
| Limy | 500 million+ AI bot visits over 90 days | Only 408 of them requested llms.txt. |
| Otterly | 62,100+ AI bot visits over 90 days | 84 touched the file, about 0.1%. |
| SE Ranking | About 300,000 domains | 10.13% had an llms.txt file, with no clear link to AI citations. Among the 50 most-cited domains, only one had one. |

### What Google says

- In July 2025, Gary Illyes said Google doesn't support llms.txt and has no plans to.
- John Mueller compared it to the old keywords meta tag: a site describing itself, which search engines learned not to trust.
- Google's May 2026 AI optimisation guide lists llms.txt among things you don't need for AI Overviews and AI Mode.

### Where llms.txt still makes sense

It isn't useless everywhere. Coding agents do read it, so it's worth having on documentation-heavy and developer-facing sites. Chrome's experimental Lighthouse audit also checks for it as a sign of readiness for AI agents browsing the web.

If you publish one, generate it from your CMS so it never goes stale. Just don't expect it to win you AI search visibility.

### What I'd do instead

1. **Make sure AI crawlers can reach you.** Check that robots.txt, your CDN and your firewall aren't blocking the AI bots you want.
2. **Put key content in the HTML.** Don't hide prices, specs or answers behind tabs or scripts that load later.
3. **Write answer-first pages.** Lead with a direct 40 to 60 word answer, then the detail.
4. **Use clear structure.** Descriptive headings, short sections, lists and tables that a model can lift cleanly.
5. **Read your own logs.** See which AI bots visit, what they fetch and how often, before you trust anyone's checklist, including mine.

### The bottom line

llms.txt costs little, so I won't tell you to delete it. But it's a five-minute task, not a strategy. The time is better spent making your real pages easy to crawl and easy to quote.

Have you checked whether any AI bot has ever requested your llms.txt? Look in your server logs and tell me what you find.

*Source: "Does llms.txt work? The honest answer, with receipts", [Optimizely](https://www.optimizely.com/field-notes/articles/does-llms-txt-work/), 2026.*

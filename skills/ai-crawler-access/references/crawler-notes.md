# AI crawler notes

- Search/answer crawlers (OAI-SearchBot, Claude-SearchBot, PerplexityBot) decide whether a site can
  be cited in AI answers. Blocking them removes the site from those answers.
- Training crawlers (GPTBot, ClaudeBot, Google-Extended, CCBot) collect data for model training.
  Blocking them is a business choice and does not affect classic Google ranking.
- User agents (ChatGPT-User, Claude-User, Perplexity-User) fetch pages when a user asks; some vendors
  state these may not follow robots.txt in all cases.
- `Google-Extended` is a robots.txt token only; Googlebot does the crawling.
- CDN and firewall rules (for example bot-fight modes) can block crawlers even when robots.txt allows
  them. Check server logs for real hits.
- Verify the current token list in each vendor's documentation before publishing advice.

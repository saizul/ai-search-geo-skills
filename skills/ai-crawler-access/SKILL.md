---
name: ai-crawler-access
description: Check which AI crawlers (GPTBot, OAI-SearchBot, ChatGPT-User, ClaudeBot, Claude-SearchBot, PerplexityBot, Google-Extended, CCBot, Applebot-Extended and others) a robots.txt allows or blocks for a path, using real group and longest-match rules, and explain the search versus training trade-off. Use when the user asks whether ChatGPT or Perplexity can see their site, wants to allow AI search but block training, or is editing robots.txt for GEO.
license: MIT
compatibility: Python 3.8+ standard library only. Offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# AI crawler access

A single `Disallow: /` copied from a forum can remove a site from every AI answer. This skill shows
exactly which crawlers are allowed, which rule decides, and what each crawler is used for.

## When to use

- "Can ChatGPT / Perplexity / Claude see my site?"
- Choosing to allow AI search crawlers but block training crawlers
- Reviewing robots.txt changes before deploy

## When not to use

- Writing the AI index file: `llms-txt-lint`
- Page content for answers: `answer-ready-check`

## Workflow

1. Get `robots.txt` (download or paste) and run `python3 scripts/ai_crawlers.py robots.txt`.
   Test important paths too: `--path /blog/`.
2. Explain the result with [the crawler notes](references/crawler-notes.md): search crawlers affect
   citations, training crawlers do not affect classic ranking.
3. Propose robots.txt edits that match the owner's choice, then re-run to confirm.
4. Remind the user to check CDN/firewall bot rules and server logs, which robots.txt cannot show.

## Output

- A table of crawlers with owner, purpose, allowed or blocked, and the deciding rule.
- Proposed robots.txt lines when asked.

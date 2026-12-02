---
name: answer-ready-check
description: Score how quotable an article or landing page is for AI answer engines (Google AI Overviews, AI Mode, ChatGPT search, Perplexity) with a script that checks question-style headings, short direct answers under each heading, a summary box, FAQPage JSON-LD, update dates, authorship, lists, tables and length. Use when the user wants AEO, GEO or AIO improvements, asks why their page is not cited in AI answers, or is rewriting blog posts for AI search.
license: MIT
compatibility: Python 3.8+ standard library only. Offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# Answer-ready check

Answer engines quote passages that answer a question directly, sit under a matching heading and
come from a page with clear authorship and freshness signals. This skill measures those signals.

## When to use

- Rewriting posts or service pages for AI search
- Auditing why a page is not cited in AI answers
- Content QA before publishing

## When not to use

- Crawler blocking questions: `ai-crawler-access`
- Site-level index file: `llms-txt-lint`

## Workflow

1. Save the rendered HTML and run `python3 scripts/answer_ready.py page.html`.
2. For each failed check, apply [the answer patterns](references/answer-patterns.md): rewrite
   headings as questions, move the answer into the first 40-60 words, add the summary box.
3. Keep facts accurate; do not invent statistics or sources to fill sections.
4. Re-run until the score is 70 or more.

## Output

- Score out of 100, failed checks with fixes, and headings whose first paragraph is too long.
- When asked, rewritten headings and answer paragraphs for the user to approve.

---
name: llms-txt-lint
description: Write or lint an llms.txt file (the llmstxt.org proposal that gives AI assistants a Markdown index of a site) with a script that checks the H1 title, summary blockquote, section headings, link list syntax, absolute https URLs, duplicates and links to other hosts. Use when the user wants AI search visibility (GEO or AIO), asks how to make a site readable for ChatGPT, Claude or Perplexity, or is adding or reviewing /llms.txt.
license: MIT
compatibility: Python 3.9+ standard library only. Offline.
metadata:
  author: Saizul Amin
  version: "0.1.0"
---

# llms.txt lint

`/llms.txt` is a small Markdown file that points AI assistants at the pages that best describe a
site. It is cheap to add, but a broken one (relative links, no sections) is useless.

## When to use

- Creating or reviewing `/llms.txt`
- AI search optimisation work (GEO, AIO, AEO)
- After adding major pages to a site

## When not to use

- Checking whether AI crawlers are blocked: `ai-crawler-access`
- Improving individual pages for answer extraction: `answer-ready-check`

## Workflow

1. Fetch or open the current file and run `python3 scripts/llms_txt_lint.py llms.txt --host example.com`.
2. Fix errors, following [the format notes](references/llms-txt-format.md).
3. When writing a new file, list 10-30 of the most useful pages (services, pricing, docs, about,
   case studies) with one-line notes; put the blog in `## Optional`.
4. Re-run until it exits 0. Remind the user that support by AI crawlers varies.

## Output

- Problems by line, then a corrected llms.txt when asked.

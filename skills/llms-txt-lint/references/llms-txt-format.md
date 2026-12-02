# llms.txt format (llmstxt.org proposal)

```markdown
# Example Studio

> Web and AI automation studio in Dhaka. This file lists the pages that best explain our services.

Short context paragraph (optional).

## Services

- [AI agent development](https://example.com/ai-agents/): what we build, process and FAQs
- [Pricing guide](https://example.com/pricing/): how projects are scoped and quoted

## Optional

- [Blog](https://example.com/blog/): longer articles
```

- Served at `/llms.txt` as plain text or Markdown.
- One H1, then an optional blockquote summary, then `##` sections of links.
- The `## Optional` section marks links an agent may skip when context is short.
- It is a proposal, not a standard; support across AI crawlers varies. Keep it accurate and short.

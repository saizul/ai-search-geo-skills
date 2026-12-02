# ai-search-geo-skills

[![CI](https://github.com/saizul/ai-search-geo-skills/actions/workflows/ci.yml/badge.svg)](https://github.com/saizul/ai-search-geo-skills/actions/workflows/ci.yml)
[![Release](https://img.shields.io/github/v/release/saizul/ai-search-geo-skills?sort=semver)](https://github.com/saizul/ai-search-geo-skills/releases)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Stars](https://img.shields.io/github/stars/saizul/ai-search-geo-skills?style=social)](https://github.com/saizul/ai-search-geo-skills/stargazers)

**Help your agent make sites visible in AI answers: a valid llms.txt, pages that answer questions directly, and crawlers that are actually allowed in.**

AI answer engines cite pages they can reach, parse and quote. Most problems are mechanical: a robots.txt that blocks search crawlers by accident, an llms.txt with relative links, articles that bury the answer in paragraph six. These skills check each of them with a script and explain the fix, without promising rankings no one can guarantee.

- **Deterministic checks.** Each skill ships a standard-library-only Python script that reads
  files you export and reports findings as text or JSON, with CI-friendly exit codes.
- **Safe by default.** Scripts are read-only and offline. They never call an API, change a
  live system or print secret values.
- **Tested.** Every script has unit tests, run on Python 3.11-3.13 in CI, plus a validator for
  the skill format and the plugin manifests.

## Skills

| Skill | What it does | Try asking |
| --- | --- | --- |
| [llms-txt-lint](skills/llms-txt-lint/SKILL.md) | Lint or write an llms.txt index | "Check our llms.txt" |
| [answer-ready-check](skills/answer-ready-check/SKILL.md) | Score a page for AI answer quoting | "Is this post ready for AI Overviews?" |
| [ai-crawler-access](skills/ai-crawler-access/SKILL.md) | Show which AI crawlers robots.txt allows | "Can ChatGPT and Perplexity crawl our site?" |

## Install

### Claude Code: plugin marketplace (recommended)

```text
/plugin marketplace add saizul/ai-search-geo-skills
/plugin install ai-search-geo-skills@ai-search-geo-skills
```

Plugin skills are namespaced, e.g. `/ai-search-geo-skills:llms-txt-lint`. Claude also picks them up when your
request matches a skill's description.

### Claude Code: copy the skills

```bash
git clone https://github.com/saizul/ai-search-geo-skills.git
mkdir -p ~/.claude/skills && cp -r ai-search-geo-skills/skills/* ~/.claude/skills/
```

Each release has one zip per skill and an all-skills zip under
[Releases](https://github.com/saizul/ai-search-geo-skills/releases).

### Codex CLI

```bash
git clone https://github.com/saizul/ai-search-geo-skills.git
mkdir -p ~/.agents/skills && cp -r ai-search-geo-skills/skills/* ~/.agents/skills/
```

[AGENTS.md](AGENTS.md) explains how Codex and other agents should use these skills.

### Any other agent

The skills follow the open [Agent Skills format](https://agentskills.io/specification): a
folder with `SKILL.md`, `scripts/` and `references/`. Every script also works on its own
with `--help`.

## How skills work

At startup the agent loads only each skill's `name` and `description`. When a request
matches, it reads that `SKILL.md` and follows its workflow; `references/` is read only when
a step points to it. Scripts run as normal commands, so their output is exact and repeatable.

## FAQ

**Will this get my site cited by ChatGPT or Google AI Overviews?** No tool can promise that. These skills remove the technical and structural blockers and make pages easier to quote.

**Is llms.txt an official standard?** It is a community proposal (llmstxt.org). Support varies between AI products.

**Does blocking GPTBot hurt my Google ranking?** No. Training crawlers are separate from Googlebot; blocking them only affects training use.

## Roadmap

Ideas for new skills and checks (good first contributions):

- Server log analysis for AI crawler hits
- Citation tracking prompts for manual checks
- llms-full.txt generator from a sitemap
- Entity and sameAs consistency check
- Bangla content patterns for answer boxes

## Contributing

New checks, fixtures from real setups (redacted) and fixes are welcome. See
[CONTRIBUTING.md](CONTRIBUTING.md):

```bash
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py && ruff check . && ruff format --check . && pytest
```

Please follow the [Code of Conduct](CODE_OF_CONDUCT.md) and report security issues privately
as described in [SECURITY.md](SECURITY.md). Product names belong to their owners; this project is not affiliated with OpenAI, Anthropic, Google or Perplexity.

## License

[MIT](LICENSE) (c) Saizul Amin

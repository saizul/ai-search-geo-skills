# Contributing to ai-search-geo-skills

Thank you for helping! New checks, new skills, fixes, redacted fixtures and clearer docs are
all welcome. Comment on an issue before you start so nobody else picks the same one.

## Good first issues

1. Add more crawler tokens with sources
2. Support robots.txt Crawl-delay reporting
3. Check llms.txt link targets against a sitemap file
4. Detect FAQ sections without schema
5. Add Markdown report output
6. Add Bangla question words
7. Fixture set of real (redacted) robots.txt files
8. Score tables of contents

## Development setup

```bash
git clone https://github.com/saizul/ai-search-geo-skills.git
cd ai-search-geo-skills
python -m venv .venv && . .venv/bin/activate
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

## Write a new skill

1. Copy `templates/skill/` to `skills/<your-skill>/` and rename it in the frontmatter.
2. Write the description with a clear "Use when ..." sentence.
3. Keep `SKILL.md` under 400 lines; move detail to `references/`.
4. Add the skill to `.claude-plugin/marketplace.json` and add tests for its script.

## Quality bar

- Scripts are read-only, offline and standard-library only.
- Findings say what is wrong, where, and how to fix it.
- No real customer data, tokens or IP addresses in fixtures.

## Pull request process

Run the validator, ruff and pytest locally, update `CHANGELOG.md` under *Unreleased*, and
describe what you tested in the PR.

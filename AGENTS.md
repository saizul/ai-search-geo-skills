# AGENTS.md

Guidance for Codex CLI and other coding agents that use or work on this repository.

## Using the skills

The skills live in `skills/<name>/SKILL.md` and follow the Agent Skills format.

1. Pick the skill whose `description` matches the user's request:

   | Request is about | Skill |
   | --- | --- |
   | llms.txt files | `llms-txt-lint` |
   | Content for AI answers, AEO | `answer-ready-check` |
   | robots.txt and AI bots | `ai-crawler-access` |

2. Read that `SKILL.md` completely and follow its Workflow section in order.
3. Paths such as `scripts/x.py` and `references/y.md` are relative to the skill folder.
   `${CLAUDE_SKILL_DIR}` in the text means that folder.

## Safety rules (apply to every skill)

- Never claim guaranteed AI citations or rankings.
- Do not invent statistics, sources or quotes when rewriting content.
- Do not change a live robots.txt without the owner's approval; explain the effect on search and training crawlers first.

## Working on this repository

```bash
pip install -r requirements-dev.txt
python tools/validate_skills.py
ruff check . && ruff format --check .
pytest
```

- Scripts: Python 3.8+ standard library only, `#!/usr/bin/env python3`, `argparse` with
  `--help`, `--json` for structured output, exit 0/1/2 (ok / findings / error).
- Every script needs tests in `tests/`. Use `example.com`, documentation IP ranges and
  obviously fake values in fixtures.

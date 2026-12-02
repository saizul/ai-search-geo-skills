#!/usr/bin/env python3
"""Report which AI crawlers a robots.txt allows or blocks for a given path.

Uses robots.txt group matching: the most specific user-agent group wins, '*' is the fallback,
and within a group the longest matching Allow/Disallow rule wins (Allow on ties).
Exit 0 = all listed crawlers allowed, 1 = some blocked, 2 = error.
"""

import argparse
import json
import re
import sys
from pathlib import Path

# Documented crawler tokens. Purpose: "search" = used to show results/citations,
# "training" = model training, "user" = fetches on a user's request.
AI_BOTS = {
    "GPTBot": ("OpenAI", "training"),
    "OAI-SearchBot": ("OpenAI", "search"),
    "ChatGPT-User": ("OpenAI", "user"),
    "ClaudeBot": ("Anthropic", "training"),
    "Claude-SearchBot": ("Anthropic", "search"),
    "Claude-User": ("Anthropic", "user"),
    "PerplexityBot": ("Perplexity", "search"),
    "Perplexity-User": ("Perplexity", "user"),
    "Google-Extended": ("Google", "training"),
    "Applebot-Extended": ("Apple", "training"),
    "CCBot": ("Common Crawl", "training"),
    "Bytespider": ("ByteDance", "training"),
    "Amazonbot": ("Amazon", "search"),
    "meta-externalagent": ("Meta", "training"),
    "Googlebot": ("Google", "search"),
    "Bingbot": ("Microsoft", "search"),
}


def parse(text):
    groups, agents, rules, last_was_agent = [], [], [], False
    for raw in text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if ":" not in line:
            continue
        k, v = (x.strip() for x in line.split(":", 1))
        k = k.lower()
        if k == "user-agent":
            if not last_was_agent and agents:
                groups.append((agents, rules))
                agents, rules = [], []
            agents.append(v.lower())
            last_was_agent = True
        elif k in ("allow", "disallow"):
            last_was_agent = False
            if agents:
                rules.append((k, v))
        else:
            last_was_agent = False
    if agents:
        groups.append((agents, rules))
    return groups


def _rule_re(path):
    pat = re.escape(path).replace(r"\*", ".*")
    if pat.endswith(r"\$"):
        pat = pat[:-2] + "$"
    return re.compile("^" + pat)


def allowed(groups, bot, path="/"):
    b = bot.lower()
    chosen = [r for agents, r in groups if b in agents]
    if not chosen:
        chosen = [r for agents, r in groups if any(a != "*" and a in b for a in agents)]
    if not chosen:
        chosen = [r for agents, r in groups if "*" in agents]
    rules = [x for r in chosen for x in r]
    best = None
    for kind, p in rules:
        if kind == "disallow" and p == "":
            continue
        if _rule_re(p).match(path):
            key = (len(p), kind == "allow")
            if best is None or key > best[0]:
                best = (key, kind, p)
    if best is None:
        return True, None
    return best[1] == "allow", f"{best[1]}: {best[2]}"


def report(text, path="/", bots=None):
    groups = parse(text)
    rows = []
    for bot in bots or AI_BOTS:
        ok, rule = allowed(groups, bot, path)
        owner, purpose = AI_BOTS.get(bot, ("?", "?"))
        rows.append({"bot": bot, "owner": owner, "purpose": purpose, "allowed": ok, "rule": rule})
    return rows


def main(argv=None):
    ap = argparse.ArgumentParser(description="Show which AI crawlers robots.txt allows.")
    ap.add_argument("file", help="robots.txt path, or - for stdin")
    ap.add_argument("--path", default="/", help="URL path to test (default /)")
    ap.add_argument("--bot", action="append", help="test only these user-agent tokens")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        text = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    rows = report(text, a.path, a.bot)
    if a.json:
        print(json.dumps(rows, indent=2))
    else:
        for r in rows:
            mark = "allowed" if r["allowed"] else "BLOCKED"
            print(f"{mark:8} {r['bot']:20} {r['owner']:13} {r['purpose']:9} {r['rule'] or ''}")
    return 0 if all(r["allowed"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())

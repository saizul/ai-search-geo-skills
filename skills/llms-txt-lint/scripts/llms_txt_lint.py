#!/usr/bin/env python3
"""Lint an llms.txt file against the llmstxt.org proposal.

Structure: '# Title' first, optional '> summary' blockquote, optional free text, then '## Section'
headings with Markdown link lists '- [name](url): notes'. Exit 0 ok, 1 problems, 2 error.
"""

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

LINK = re.compile(r"^\s*[-*]\s+\[([^\]]+)\]\(([^)\s]+)\)(?::\s*(.*))?\s*$")


def lint(text, base_host=None):
    lines = text.splitlines()
    out = []

    def add(level, line, msg):
        out.append({"level": level, "line": line, "message": msg})

    nonblank = [(i, ln) for i, ln in enumerate(lines, 1) if ln.strip()]
    if not nonblank:
        add("error", 1, "file is empty")
        return {"links": 0, "sections": 0, "problems": out}
    first_i, first = nonblank[0]
    if not re.match(r"^#\s+\S", first):
        add("error", first_i, "first line must be an H1 title: '# Project name'")
    h1 = [i for i, ln in nonblank if re.match(r"^#\s", ln)]
    for i in h1[1:]:
        add("error", i, "only one H1 is allowed")
    if len(nonblank) < 2 or not nonblank[1][1].startswith(">"):
        add("warning", first_i + 1, "add a '> one-line summary' blockquote after the title")
    sections, links, seen = 0, 0, {}
    in_section = False
    for i, ln in enumerate(lines, 1):
        if re.match(r"^##\s+\S", ln):
            sections += 1
            in_section = True
            if re.match(r"^##\s+optional\s*$", ln, re.I):
                in_section = True
            continue
        if re.match(r"^#{3,}\s", ln):
            add("warning", i, "use '##' section headings; deeper headings are not part of the format")
        if not in_section or not ln.strip():
            continue
        m = LINK.match(ln)
        if not m:
            if ln.lstrip().startswith(("-", "*")):
                add("error", i, "list item is not a Markdown link: - [name](url): notes")
            continue
        links += 1
        name, url, _notes = m.groups()
        parts = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.netloc:
            add("error", i, f"{url!r} must be an absolute http(s) URL")
        elif parts.scheme == "http":
            add("warning", i, f"{url!r} uses http")
        if (
            base_host
            and parts.netloc
            and parts.netloc.lower().removeprefix("www.") != base_host.lower().removeprefix("www.")
        ):
            add("warning", i, f"{url!r} is on another host")
        if url in seen:
            add("warning", i, f"duplicate link (also line {seen[url]})")
        seen.setdefault(url, i)
        if not name.strip():
            add("error", i, "empty link text")
    if sections == 0:
        add("warning", len(lines), "no '## Section' with links; agents get no reading list")
    elif links == 0:
        add("error", len(lines), "sections contain no links")
    if len(text) > 200_000:
        add("warning", 1, "file is very large; keep llms.txt a short index and link to details")
    return {"links": links, "sections": sections, "problems": out}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Lint an llms.txt file.")
    ap.add_argument("file", help="llms.txt path, or - for stdin")
    ap.add_argument("--host", help="site host; warn on links to other hosts")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        text = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    res = lint(text, a.host)
    if a.json:
        print(json.dumps(res, indent=2))
    else:
        print(f"{res['sections']} section(s), {res['links']} link(s)")
        for p in res["problems"]:
            print(f"  line {p['line']} {p['level']}: {p['message']}")
    return 1 if any(p["level"] == "error" for p in res["problems"]) else 0


if __name__ == "__main__":
    sys.exit(main())

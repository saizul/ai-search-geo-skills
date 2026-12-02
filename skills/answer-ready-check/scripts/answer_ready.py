#!/usr/bin/env python3
"""Score how easy it is for answer engines to quote an HTML article.

Checks question-style headings, short direct answers after headings, a summary box, FAQPage
JSON-LD, a visible update date, an author, lists and tables. Exit 0 score >= --min, 1 below, 2 error.
"""

import argparse
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

QWORDS = re.compile(
    r"^(what|how|why|when|where|which|who|is|are|can|does|do|should|will|কী|কেন|কিভাবে|কীভাবে)\b",
    re.I,
)
SUMMARY = re.compile(r"\b(tl;?dr|short answer|key takeaways|in short|summary|quick answer)\b", re.I)
UPDATED = re.compile(r"\b(last updated|updated on|updated:)\b", re.I)


class _P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.sections = []  # [heading text, first paragraph text]
        self.ld = []
        self.text = []
        self.lists = self.tables = 0
        self.author = False
        self._h = None
        self._p = None
        self._ld = None
        self._skip = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script" and (a.get("type") or "").startswith("application/ld+json"):
            self._ld = []
            return
        if tag in ("script", "style"):
            self._skip += 1
            return
        if tag in ("h2", "h3"):
            self._h = []
        elif tag == "p" and self.sections and self.sections[-1][1] is None:
            self._p = []
        elif tag in ("ul", "ol"):
            self.lists += 1
        elif tag == "table":
            self.tables += 1
        if a.get("rel") == "author" or "author" in (a.get("class") or "") or a.get("itemprop") == "author":
            self.author = True

    def handle_endtag(self, tag):
        if tag == "script" and self._ld is not None:
            self.ld.append("".join(self._ld))
            self._ld = None
            return
        if tag in ("script", "style") and self._skip:
            self._skip -= 1
        elif tag in ("h2", "h3") and self._h is not None:
            self.sections.append([" ".join("".join(self._h).split()), None])
            self._h = None
        elif tag == "p" and self._p is not None:
            txt = " ".join("".join(self._p).split())
            if txt:
                self.sections[-1][1] = txt
            self._p = None

    def handle_data(self, d):
        if self._ld is not None:
            self._ld.append(d)
            return
        if self._skip:
            return
        self.text.append(d)
        if self._h is not None:
            self._h.append(d)
        if self._p is not None:
            self._p.append(d)


def _ld_types(blocks):
    found, date_mod, author = set(), False, False
    for b in blocks:
        try:
            data = json.loads(b)
        except json.JSONDecodeError:
            continue
        stack = [data]
        while stack:
            n = stack.pop()
            if isinstance(n, list):
                stack.extend(n)
            elif isinstance(n, dict):
                t = n.get("@type")
                found.update(t if isinstance(t, list) else [t] if t else [])
                date_mod = date_mod or "dateModified" in n
                author = author or "author" in n
                stack.extend(v for v in n.values() if isinstance(v, (list, dict)))
    return found, date_mod, author


def check(html, min_words=15, max_words=80):
    p = _P()
    p.feed(html)
    p.close()
    body = " ".join(" ".join(p.text).split())
    types, date_mod, ld_author = _ld_types(p.ld)
    heads = [s for s in p.sections if s[0]]
    qheads = [s for s in heads if s[0].endswith("?") or QWORDS.match(s[0])]
    answered = [s for s in qheads if s[1] and min_words <= len(s[1].split()) <= max_words]
    checks = [
        ("question_headings", 20, len(qheads) >= 3, f"{len(qheads)} of {len(heads)} H2/H3 are questions; aim for 3+"),
        (
            "direct_answers",
            20,
            bool(qheads) and len(answered) >= max(1, len(qheads) // 2),
            f"{len(answered)}/{len(qheads)} question headings start with a {min_words}-{max_words} word answer",
        ),
        ("summary_box", 15, bool(SUMMARY.search(body[:3000])), "add a TL;DR / short answer near the top"),
        ("faq_schema", 10, "FAQPage" in types, "add FAQPage JSON-LD for the FAQ section"),
        ("updated_date", 10, date_mod or bool(UPDATED.search(body)), "show 'Last updated' and set dateModified"),
        ("author", 10, p.author or ld_author, "name the author (byline and schema)"),
        ("lists_or_tables", 10, p.lists + p.tables >= 2, "use lists or a comparison table for scannable facts"),
        ("length", 5, len(body.split()) >= 600, f"{len(body.split())} words; thin pages are rarely cited"),
    ]
    score = sum(w for _, w, ok, _ in checks if ok)
    long_answers = [s[0] for s in qheads if s[1] and len(s[1].split()) > max_words]
    return {
        "score": score,
        "words": len(body.split()),
        "checks": [{"check": c, "weight": w, "ok": ok, "fix": "" if ok else fix} for c, w, ok, fix in checks],
        "long_first_paragraphs": long_answers,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Score an article's answer-engine readiness.")
    ap.add_argument("file", help="HTML file, or - for stdin")
    ap.add_argument("--min", type=int, default=70, help="pass score (default 70)")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        html = sys.stdin.read() if a.file == "-" else Path(a.file).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    res = check(html)
    if a.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    else:
        print(f"score {res['score']}/100 ({res['words']} words)")
        for c in res["checks"]:
            if not c["ok"]:
                print(f"  - {c['check']} (+{c['weight']}): {c['fix']}")
        for h in res["long_first_paragraphs"]:
            print(f"  long answer under: {h}")
    return 0 if res["score"] >= a.min else 1


if __name__ == "__main__":
    sys.exit(main())

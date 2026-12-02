import json

from conftest import load_script, run_script

mod = load_script("answer-ready-check", "answer_ready.py")
ANSWER = " ".join(["word"] * 45)
FAQ = {
    "@context": "https://schema.org",
    "@type": "FAQPage",
    "dateModified": "2026-12-01",
    "author": {"@type": "Person", "name": "A"},
    "mainEntity": [],
}


def page(questions=3, faq=True, summary=True, filler=700):
    parts = []
    if summary:
        parts.append("<div><p>Short answer: yes.</p></div>")
    for i in range(questions):
        parts.append(f"<h2>How does step {i} work?</h2><p>{ANSWER}</p><ul><li>a</li></ul>")
    parts.append("<h2>Background</h2><p>" + " ".join(["text"] * filler) + "</p><table><tr><td>x</td></tr></table>")
    if faq:
        parts.append(f'<script type="application/ld+json">{json.dumps(FAQ)}</script>')
    return "<html><body>" + "".join(parts) + "</body></html>"


def test_full_score():
    res = mod.check(page())
    assert res["score"] == 100, res["checks"]


def test_weak_page():
    res = mod.check("<h1>Title</h1><p>Short.</p>")
    assert res["score"] < 30
    assert any(not c["ok"] and c["check"] == "question_headings" for c in res["checks"])


def test_long_answers_flagged():
    html = page().replace(ANSWER, " ".join(["w"] * 150))
    res = mod.check(html)
    assert len(res["long_first_paragraphs"]) == 3
    assert not next(c for c in res["checks"] if c["check"] == "direct_answers")["ok"]


def test_bangla_question_heading():
    assert mod.QWORDS.match("কীভাবে ওয়েবসাইট বানাবেন")


def test_visible_updated_and_author_class():
    html = page(faq=False) + '<p class="post-author">By A</p><p>Last updated 1 December 2026</p>'
    checks = {c["check"]: c["ok"] for c in mod.check(html)["checks"]}
    assert checks["updated_date"] and checks["author"] and not checks["faq_schema"]


def test_cli(tmp_path):
    f = tmp_path / "a.html"
    f.write_text(page())
    assert run_script("answer-ready-check", "answer_ready.py", str(f)).returncode == 0
    f.write_text("<p>x</p>")
    r = run_script("answer-ready-check", "answer_ready.py", str(f), "--json")
    assert r.returncode == 1 and json.loads(r.stdout)["score"] < 70
    assert run_script("answer-ready-check", "answer_ready.py", "/nonexistent").returncode == 2

from conftest import load_script, run_script

mod = load_script("llms-txt-lint", "llms_txt_lint.py")
GOOD = """# Example Studio

> AI and web studio in Dhaka.

## Services

- [AI agents](https://example.com/ai/): what we build
- [Pricing](https://example.com/pricing/)

## Optional

- [Blog](https://example.com/blog/)
"""


def levels(text, **kw):
    return [(p["level"], p["message"]) for p in mod.lint(text, **kw)["problems"]]


def test_good():
    res = mod.lint(GOOD, "example.com")
    assert res["problems"] == [] and res["links"] == 3 and res["sections"] == 2


def test_missing_h1_and_summary():
    msgs = " ".join(m for _, m in levels("Some text\n## A\n- [x](https://e.com/)\n"))
    assert "H1" in msgs and "summary" in msgs


def test_bad_links():
    text = "# T\n> s\n## A\n- [rel](/about)\n- not a link\n- [x](http://e.com/)\n- [x](http://e.com/)\n"
    lv = levels(text)
    msgs = " ".join(m for _, m in lv)
    assert "absolute" in msgs and "not a Markdown link" in msgs and "uses http" in msgs and "duplicate" in msgs


def test_other_host_and_empty():
    assert any(
        "another host" in m
        for _, m in levels(GOOD.replace("example.com/ai", "other.org/ai"), base_host="www.example.com")
    )
    assert levels("   ")[0][1] == "file is empty"


def test_no_sections_and_deep_heading():
    msgs = " ".join(m for _, m in levels("# T\n> s\n### Deep\n"))
    assert "no '## Section'" in msgs and "'##'" in msgs


def test_two_h1_and_empty_section():
    msgs = " ".join(m for _, m in levels("# A\n> s\n# B\n## S\ntext only\n"))
    assert "only one H1" in msgs and "no links" in msgs


def test_cli(tmp_path):
    f = tmp_path / "llms.txt"
    f.write_text(GOOD)
    assert run_script("llms-txt-lint", "llms_txt_lint.py", str(f)).returncode == 0
    f.write_text("nothing")
    assert run_script("llms-txt-lint", "llms_txt_lint.py", str(f), "--json").returncode == 1
    assert run_script("llms-txt-lint", "llms_txt_lint.py", "/nonexistent").returncode == 2

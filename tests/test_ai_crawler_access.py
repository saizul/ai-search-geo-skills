import json

from conftest import load_script, run_script

mod = load_script("ai-crawler-access", "ai_crawlers.py")


def by_bot(text, path="/"):
    return {r["bot"]: r["allowed"] for r in mod.report(text, path)}


def test_empty_allows_all():
    assert all(by_bot("").values())


def test_block_training_allow_search():
    robots = "User-agent: GPTBot\nUser-agent: CCBot\nDisallow: /\n\nUser-agent: *\nAllow: /\n"
    r = by_bot(robots)
    assert r["GPTBot"] is False and r["CCBot"] is False
    assert r["OAI-SearchBot"] is True and r["PerplexityBot"] is True


def test_star_block():
    r = by_bot("User-agent: *\nDisallow: /\n")
    assert not any(r.values())


def test_specific_group_overrides_star():
    r = by_bot("User-agent: *\nDisallow: /\n\nUser-agent: PerplexityBot\nAllow: /\n")
    assert r["PerplexityBot"] is True and r["GPTBot"] is False


def test_longest_match_and_wildcards():
    robots = "User-agent: *\nDisallow: /private/\nAllow: /private/public-*\nDisallow: /*.pdf$\n"
    g = mod.parse(robots)
    assert mod.allowed(g, "GPTBot", "/private/x")[0] is False
    assert mod.allowed(g, "GPTBot", "/private/public-page")[0] is True
    assert mod.allowed(g, "GPTBot", "/files/a.pdf")[0] is False
    assert mod.allowed(g, "GPTBot", "/files/a.pdf?x=1")[0] is True


def test_empty_disallow_and_comments():
    robots = "# hi\nUser-agent: ClaudeBot  # comment\nDisallow:\n"
    assert by_bot(robots)["ClaudeBot"] is True


def test_rule_reported():
    rows = mod.report("User-agent: *\nDisallow: /wp-admin/\n", "/wp-admin/x", ["Claude-SearchBot"])
    assert rows[0]["allowed"] is False and rows[0]["rule"] == "disallow: /wp-admin/"


def test_cli(tmp_path):
    f = tmp_path / "robots.txt"
    f.write_text("User-agent: *\nAllow: /\n")
    assert run_script("ai-crawler-access", "ai_crawlers.py", str(f)).returncode == 0
    f.write_text("User-agent: GPTBot\nDisallow: /\n")
    r = run_script("ai-crawler-access", "ai_crawlers.py", str(f), "--json", "--bot", "GPTBot")
    assert r.returncode == 1 and json.loads(r.stdout)[0]["allowed"] is False
    assert run_script("ai-crawler-access", "ai_crawlers.py", "/nonexistent").returncode == 2

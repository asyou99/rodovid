"""I1 / I7: agents and the hook work with every browser the README names:
Claude in Chrome and the Claude app's built-in browser (desktop and cloud
session linked to the computer)."""
import glob
import json
import os
import re

from conftest import ROOT

PREFIXES = ["mcp__claude-in-chrome__", "mcp__Claude_Browser__", "mcp__remote-devices__Claude_Browser__"]
TEXT_TOOLS = {"find", "read_page", "get_page_text", "javascript_tool", "read_console_messages",
              "read_network_requests"}
AGENTS = sorted(glob.glob(os.path.join(ROOT, "agents", "*.md")))


def tools(path):
    with open(path, encoding="utf-8") as fh:
        fm = fh.read().split("---\n", 2)[1]
    m = re.search(r"^tools:\s*(.+)$", fm, re.M)
    return [t.strip() for t in m.group(1).split(",")] if m else None


def by_prefix(ts):
    out = {p: set() for p in PREFIXES}
    for t in ts:
        for p in sorted(PREFIXES, key=len, reverse=True):
            if t.startswith(p):
                out[p].add(t[len(p):].replace("_mcp", ""))
                break
    return out


def test_browser_agents_have_every_browser():
    for path in AGENTS:
        ts = tools(path)
        assert ts is not None, path
        groups = by_prefix(ts)
        if not any(groups.values()):
            continue
        for p in PREFIXES:
            assert {"navigate", "computer", "tabs_context", "tabs_create", "tabs_close"} <= groups[p], (path, p)
        assert groups["mcp__Claude_Browser__"] == groups["mcp__remote-devices__Claude_Browser__"], path


def test_verifier_has_no_text_reading_tool():
    ts = tools(os.path.join(ROOT, "agents", "evidence-verifier.md"))
    names = {t.split("__")[-1] for t in ts}
    assert not names & TEXT_TOOLS, names & TEXT_TOOLS


def test_hook_matches_every_browser():
    with open(os.path.join(ROOT, "hooks", "hooks.json"), encoding="utf-8") as fh:
        matcher = json.load(fh)["hooks"]["PostToolUse"][0]["matcher"]
    for p in PREFIXES:
        for tool in ("computer", "browser_batch"):
            assert re.fullmatch(matcher, p + tool), (p, tool)
    assert not re.fullmatch(matcher, "mcp__Claude_Browser__navigate")


def test_text_calls_reach_the_hook_too():
    """The agents that read pages as text are counted by calls."""
    with open(os.path.join(ROOT, "hooks", "hooks.json"), encoding="utf-8") as fh:
        matchers = [h["matcher"] for h in json.load(fh)["hooks"]["PostToolUse"]]
    for tool in ("mcp__claude-in-chrome__navigate", "mcp__remote-devices__Claude_Browser__javascript_tool",
                 "mcp__Claude_Browser__computer", "WebFetch", "WebSearch"):
        assert sum(bool(re.fullmatch(m, tool)) for m in matchers) == 1, tool
    assert not any(re.fullmatch(m, tool) for m in matchers for tool in ("Bash", "Read", "Edit"))


def test_no_agent_is_told_to_navigate_inside_a_batch():
    """Chrome refuses it: «cannot act on a page after navigating to it»."""
    for name in ("index-searcher", "source-scout", "scan-reader", "evidence-verifier"):
        with open(os.path.join(ROOT, "agents", name + ".md"), encoding="utf-8") as fh:
            body = " ".join(fh.read().split())
        assert "navigat" in body and "a call of its own" in body, name
        assert "`browser_batch` with the navigation" not in body and "`navigate`, `wait`" not in body, name


def test_hook_counts_builtin_browser_screenshots():
    import sys
    sys.path.insert(0, os.path.join(ROOT, "hooks"))
    import screenshot_reminder as hook
    for p in PREFIXES:
        assert hook.count_shots(p + "computer", {"action": "zoom"}) == 1
        batch = {"actions": [{"name": "computer", "input": {"action": "screenshot"}},
                             {"name": "navigate", "input": {"url": "x"}}]}
        assert hook.count_shots(p + "browser_batch", batch) == 1

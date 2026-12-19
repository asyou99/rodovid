"""The hook command runs with plain python3 (no uv) and never fails."""
import json
import os
import shutil
import subprocess
import sys

import pytest

from conftest import ROOT


def command():
    with open(os.path.join(ROOT, "hooks", "hooks.json"), encoding="utf-8") as fh:
        hooks = json.load(fh)["hooks"]["PostToolUse"]
    return hooks[0]["hooks"][0]["command"], hooks[0]["matcher"]


def test_command_does_not_need_uv():
    cmd, _ = command()
    assert "uv " not in cmd and cmd.startswith("python3 ")


@pytest.mark.skipif(sys.platform == "win32" or not shutil.which("sh"), reason="needs a POSIX shell")
def test_command_runs_without_uv(tmp_path):
    cmd, _ = command()
    bindir = tmp_path / "bin"
    bindir.mkdir()
    (bindir / "python3").symlink_to(sys.executable)
    env = {"PATH": str(bindir), "CLAUDE_PLUGIN_ROOT": ROOT, "TMPDIR": str(tmp_path), "HOME": str(tmp_path)}
    payload = json.dumps({"session_id": "t", "hook_event_name": "PostToolUse",
                          "tool_name": "mcp__claude-in-chrome__computer",
                          "tool_input": {"action": "screenshot"}})
    outs = [subprocess.run([shutil.which("sh"), "-c", cmd], input=payload.encode(), capture_output=True, env=env)
            for _ in range(10)]
    assert all(o.returncode == 0 for o in outs)
    assert outs[-1].stdout and "additionalContext" in outs[-1].stdout.decode()
    bad = subprocess.run([shutil.which("sh"), "-c", cmd], input=b"garbage", capture_output=True, env=env)
    assert (bad.returncode, bad.stdout) == (0, b"")


def test_script_headers_say_python_39():
    import glob
    import re
    files = glob.glob(os.path.join(ROOT, "skills", "*", "scripts", "*.py")) + \
        [os.path.join(ROOT, "hooks", "screenshot_reminder.py")]
    for f in files:
        with open(f, encoding="utf-8") as fh:
            text = fh.read()
        m = re.search(r'^# requires-python = "([^"]+)"', text, re.M)
        if m:
            assert m.group(1) == ">=3.9", f
    with open(os.path.join(ROOT, "pyproject.toml"), encoding="utf-8") as fh:
        assert 'requires-python = ">=3.9"' in fh.read()

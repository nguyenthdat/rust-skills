#!/usr/bin/env python3
"""Runs the UserPromptSubmit hook and checks when it speaks.

Run: python3 tests/hook-matcher-test.py   (needs jq)
"""

import json
import subprocess
import sys
import tempfile
from pathlib import Path

HOOK = Path(__file__).parent.parent / ".claude/hooks/rust-skill-eval-hook.sh"

CASES = [
    ("E0382 错误怎么解决", True),
    ("rust ownership问题", True),
    ("how to use tokio", True),
    ("cargo build 报错了", True),
    ("fix src/main.rs please", True),
    ("生命周期错误", True),
    ("I trust this plan", False),
    ("compare React vs Vue", False),
    ("best practice for a REST API in Go", False),
    ("今天天气怎么样", False),
    ("晚饭吃什么", False),
]


def speaks(prompt: str, cwd: str) -> bool:
    data = json.dumps({"prompt": prompt, "cwd": cwd})
    run = subprocess.run(["bash", HOOK], input=data, capture_output=True, text=True, check=True)
    return bool(run.stdout)


failed = 0
with tempfile.TemporaryDirectory() as plain, tempfile.TemporaryDirectory() as project:
    (Path(project) / "Cargo.toml").touch()
    for prompt, cwd, expected in [(p, plain, e) for p, e in CASES] + [("add a test", project, True)]:
        ok = speaks(prompt, cwd) == expected
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}: {prompt!r} expected={expected}")

print(f"{failed} failed")
sys.exit(1 if failed else 0)

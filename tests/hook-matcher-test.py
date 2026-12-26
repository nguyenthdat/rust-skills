#!/usr/bin/env python3
"""Runs the UserPromptSubmit hook and checks when it speaks.

Run: python3 tests/hook-matcher-test.py   (needs jq)
"""

import json
import re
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


# Prompt → skills whose text the hook must put in context, in order.
ROUTES = [
    ("rust E0382 in my axum handler", ["mechanic-ownership", "domain-web"]),
    ("obfuscate my rust crate", ["rust-obfuscate"]),
    ("small release build for my rust app", []),
    ("rust app reads the registry key on Windows", ["domain-windows"]),
    ("tokio deadlock", ["mechanic-concurrency"]),
    ("hardcore rust", []),
    # Both match, but only the first fits in the output limit. The second is named by its path.
    ("rust service with sqlx and roles, rbac", ["domain-web/access-control.md"]),
    ("rust sqlx migrations", ["design-ecosystem/database.md"]),
    ("rust kafka consumer", ["domain-cloud-native/events.md"]),
    ("write a reverse proxy in rust", ["domain-proxy"]),
    ("rust password manager vault", ["domain-crypto"]),
    ("make my rust build faster", ["design-performance/build-profiles.md"]),
    ("rust backtest engine", ["domain-fintech/quant.md"]),
    ("headless chrome screenshot in rust", ["domain-browser"]),
    ("write a parser in rust with winnow", ["design-ecosystem/parsers.md"]),
    ("graceful shutdown for my rust worker", ["design-patterns/structure.md"]),
    ("rust JoinSet error handling", ["mechanic-concurrency/async.md"]),
    ("rust tui with ratatui", ["domain-cli/tui.md"]),
]


def routed(prompt: str, transcript: str = "") -> list[str]:
    data = json.dumps({"prompt": prompt, "cwd": "/", "transcript_path": transcript})
    run = subprocess.run(["bash", HOOK], input=data, capture_output=True, text=True, check=True)
    assert len(run.stdout) < 10_000, f"{prompt!r}: Claude Code cuts longer hook output"
    return re.findall(r"^\[rust-skill ([a-z0-9./-]+)\]", run.stdout, re.M)


failed = 0
with tempfile.TemporaryDirectory() as plain, tempfile.TemporaryDirectory() as project:
    (Path(project) / "Cargo.toml").touch()
    for prompt, cwd, expected in [(p, plain, e) for p, e in CASES] + [("add a test", project, True)]:
        ok = speaks(prompt, cwd) == expected
        failed += not ok
        print(f"{'PASS' if ok else 'FAIL'}: {prompt!r} expected={expected}")

for prompt, expected in ROUTES:
    ok = routed(prompt) == expected
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'}: {prompt!r} routes to {expected}")

with tempfile.NamedTemporaryFile("w", suffix=".jsonl") as transcript:
    print("[rust-skill mechanic-concurrency]", file=transcript, flush=True)
    seen = routed("tokio deadlock", transcript.name)
    print('{"subtype":"compact_boundary"}', file=transcript, flush=True)
    compacted = routed("tokio deadlock", transcript.name)
    ok = (seen, compacted) == ([], ["mechanic-concurrency"])
    failed += not ok
    print(f"{'PASS' if ok else 'FAIL'}: a skill is added once, and again after compaction")

for line in (Path(HOOK).parents[2] / "hooks/skill-routes.tsv").read_text().splitlines()[1:]:
    skill = line.split("\t")[0]
    file = skill if "/" in skill else f"{skill}/SKILL.md"
    if not (Path(HOOK).parents[2] / "skills" / file).is_file():
        failed += 1
        print(f"FAIL: route to missing skill {skill}")

print(f"{failed} failed")
sys.exit(1 if failed else 0)

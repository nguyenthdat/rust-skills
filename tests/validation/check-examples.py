#!/usr/bin/env python3
"""Compile every ```rust block in the example-checked files, each as its own crate.

Usage: tests/validation/check-examples.py            (uses `rustc` from PATH)
       RUSTC="rustup run 1.101.0 rustc" tests/validation/check-examples.py
Blocks fenced as ```rust,crates need third-party crates and are skipped (and counted).
"""
import os
import re
import shlex
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
FILES = [
    "skills/mechanic-type-driven/enum-first.md",
    "skills/design-patterns/patterns.md",
    "skills/rust-modern-features/examples.md",
    "omp-skills/rust-hardcore/examples.md",
]
RUSTC = shlex.split(os.environ.get("RUSTC", "rustc"))


def check(job):
    name, code, tmp = job
    src = Path(tmp) / f"{re.sub(r'[^a-z0-9]+', '_', name.lower())}.rs"
    src.write_text(code)
    cmd = [*RUSTC, "--edition=2024", "--crate-type=lib", "--crate-name=example",
           "--emit=metadata", "-Dwarnings", "-Adead_code", f"--out-dir={src}.out", str(src)]
    done = subprocess.run(cmd, capture_output=True, text=True)
    return name, done.returncode, done.stderr


def main():
    jobs, skipped = [], 0
    with tempfile.TemporaryDirectory() as tmp:
        for file in FILES:
            text = (ROOT / file).read_text()
            for m in re.finditer(r"^```rust(,crates)?\n(.*?)^```", text, re.M | re.S):
                if m[1]:
                    skipped += 1
                    continue
                line = text.count("\n", 0, m.start()) + 1
                jobs.append((f"{file}:{line}", m[2], tmp))
        with ThreadPoolExecutor(4) as pool:
            results = list(pool.map(check, jobs))
    failed = [r for r in results if r[1]]
    for name, _, err in failed:
        print(f"FAIL {name}\n{err}")
    print(f"{len(results) - len(failed)}/{len(results)} examples compile, {skipped} skipped (need crates)")
    return bool(failed) or not results


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Check that the topic TTSR rules fire on the right edits and stay quiet elsewhere. Needs `omp`."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RS, TOML = "src/lib.rs", "Cargo.toml"
CASES = [
    ("rust-desktop-gpui", TOML, 'egui = "0.35"', True),
    ("rust-desktop-gpui", TOML, 'gpui-kit = "1"', False),
    ("rust-os-apple", TOML, 'cocoa = "0.27"', True),
    ("rust-os-apple", RS, "use objc2_app_kit::NSApplication;", True),
    ("rust-os-apple", RS, "let block = blocks.next();", False),
    ("rust-os-windows", RS, "use windows::Win32::Foundation::HANDLE;", True),
    ("rust-os-windows", RS, "for w in data.windows(2) {}", False),
    ("rust-os-linux", RS, "unsafe { libc::getpid() }", True),
    ("rust-os-linux", RS, "fn f(x: libc::c_int) {}", False),
    ("rust-os-android", RS, "fn android_main(app: AndroidApp) {}", True),
    ("rust-os-android", TOML, 'serde = "1"', False),
    ("rust-mlops", TOML, 'ort = "2.0.0-rc.12"', True),
    ("rust-mlops", TOML, 'port = "1"', False),
    ("rust-fuzzing", RS, "fuzz_target!(|data: &[u8]| {});", True),
    ("rust-fuzzing", RS, "fn fuzz_targets() {}", False),
    ("rust-verus", RS, "verus! { fn f() {} }", True),
    ("rust-verus", RS, "let verus = 1;", False),
    ("rust-design-patterns", RS, "pub struct RequestBuilder {}", True),
    ("rust-design-patterns", RS, "pub struct Request {}", False),
    ("rust-build-profiles", TOML, '[package]\nname = "a"\nedition = "2024"\n', True),
    ("rust-build-profiles", TOML, "[profile.release]\nlto = true\n", True),
    ("rust-build-profiles", TOML, '[dependencies]\nserde = "1"\n', False),
    ("rust-tracing", RS, 'println!("got {x}");', True),
    ("rust-tracing", RS, 'tracing::info!(x, "got");', False),
    ("rust-tracing", TOML, 'log = "0.4"', True),
    ("rust-database", TOML, 'diesel = "2"', True),
    ("rust-database", TOML, 'serde = "1"', False),
    ("rust-crypto", TOML, 'argon2 = "0.5"', True),
    ("rust-crypto", TOML, 'string = "1"', False),
    ("rust-domain-stack", TOML, 'pingora = { version = "0.8" }', True),
    ("rust-domain-stack", TOML, 'hickory-resolver = "1"', True),
    ("rust-domain-stack", TOML, 'nautilus-backtest = "0.5"', True),
    ("rust-domain-stack", TOML, 'chromiumoxide = "0.9"', True),
    ("rust-domain-stack", TOML, 'winnow = "1.0"', True),
    ("rust-domain-stack", TOML, 'tokio = "1"', False),
]


def fires(case) -> bool:
    rule, path, snippet, _ = case
    out = subprocess.run(
        ["omp", "ttsr", "test", "--json", "--rule", str(ROOT / f"rules/{rule}.md"),
         "--source", "tool", "--tool", "write", "--path", path, snippet],
        capture_output=True, text=True).stdout
    return bool(json.loads(out)["triggered"])


with ThreadPoolExecutor(6) as pool:
    results = list(pool.map(fires, CASES))
failed = 0
for (rule, _, snippet, expected), got in zip(CASES, results):
    failed += got != expected
    print(f"{'PASS' if got == expected else 'FAIL'}: {rule} {snippet!r} expected={expected}")
print(f"{failed} failed")
sys.exit(bool(failed))

# Rust Skills

[Tiếng Việt](./README-vi.md) | [中文](./README-zh.md) | [日本語](./README-ja.md)

[![Version](https://img.shields.io/badge/version-2.7.0-green.svg)](https://github.com/nguyenthdat/rust-skills/releases)

Rust skills for **Claude Code**, **[omp](https://github.com/can1357/oh-my-pi)** and **Antigravity**. They make an agent look for the
design cause of a problem, not only the fix that compiles, and use current Rust (1.101) and current crates.

## Install

**Claude Code**

```
/plugin marketplace add nguyenthdat/rust-skills
/plugin install rust-skills@rust-skills
```

**omp**

```bash
omp plugin marketplace add nguyenthdat/rust-skills
omp plugin install rust-skills@rust-skills
```

**Antigravity**

```bash
agy plugin install https://github.com/nguyenthdat/rust-skills
```

## How It Works

Only `rust-router` loads by itself. Every other skill is manual and is read when a pattern matches:

| Agent | What matches the pattern |
|-------|--------------------------|
| Claude Code | A hook compares your prompt with [`hooks/skill-routes.tsv`](hooks/skill-routes.tsv) |
| omp | The router, plus the TTSR rules in [`rules/`](rules), which watch Rust edits and are installed with the plugin |
| Antigravity | The agent, from the skill descriptions (it has no manual mode for skills) |

You can also call a skill by name: `/rust-skills:m07-concurrency` in Claude Code, `/skill:m07-concurrency` in omp.

## Skills

| Group | Skills |
|-------|--------|
| Start here | `rust-router`, `rust-learner` (versions, releases), `rust-modern-features`, `coding-guidelines` |
| Language | `m01-ownership`, `m02-resource`, `m03-mutability`, `m04-zero-cost`, `m05-type-driven`, `m06-error-handling`, `m07-concurrency` |
| Design | `rust-design-patterns`, `m09-domain`, `m10-performance`, `m11-ecosystem`, `m12-lifecycle`, `m13-domain-error`, `m14-mental-model`, `m15-anti-pattern` |
| Safety | `unsafe-checker` (audit, fuzzing), `rust-verify` (Verus) |
| Operating systems | `domain-macos`, `domain-windows`, `domain-linux`, `domain-android`, `domain-ios` |
| Domains | `domain-desktop`, `domain-web`, `domain-cli`, `domain-cloud-native`, `domain-ml`, `domain-embedded`, `domain-iot`, `domain-fintech` |
| Bindings | `ffi-boltffi` (Swift, Kotlin, Java, C#, Python, WASM) |
| Code navigation | `rust-code-navigator`, `rust-call-graph`, `rust-symbol-analyzer`, `rust-trait-explorer`, `rust-refactor-helper`, `rust-deps-visualizer` |
| Only when you say the word | `rust-obfuscate` ("obfuscate"), `rust-hardcore` ("hardcore" or a named machine, omp only) |

Commands are in [`commands/`](commands), for example `/crate-info`, `/rust-review` and `/sync-crate-skills`.

## Development

```bash
tests/validation/check-versions.sh        # versions agree
tests/validation/validate-skills.sh       # structure
python3 tests/hook-matcher-test.py        # Claude Code hook
python3 tests/ttsr-rules-test.py          # TTSR rules, needs omp
python3 tests/validation/check-examples.py  # examples compile
```

A push to `main` that changes `VERSION` publishes a GitHub release with that version's section of the
[changelog](CHANGELOG.md).

## Credits

Based on [actionbook/rust-skills](https://github.com/actionbook/rust-skills) by ZhangHanDong and contributors, who
declared it MIT licensed. This repository is developed separately.

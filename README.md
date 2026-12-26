<div align="center">

# 🦀 Rust Skills

**Rust skills for Claude Code, omp and Antigravity**

[![Version](https://img.shields.io/badge/version-2.9.0-green.svg)](https://github.com/nguyenthdat/rust-skills/releases)
[![Rust](https://img.shields.io/badge/rust-1.101-orange.svg)](https://releases.rs)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

<b>English</b> · <a href="./README-vi.md">Tiếng Việt</a> · <a href="./README-zh.md">中文</a> · <a href="./README-ja.md">日本語</a>

</div>

They make an agent look for the design cause of a problem, not only the fix that compiles, and use current Rust (1.101) and current crates.

## Install

| | |
|---|---|
| **Claude Code** | `/plugin marketplace add nguyenthdat/rust-skills`<br>`/plugin install rust-skills@rust-skills` |
| **[omp](https://github.com/can1357/oh-my-pi)** | `omp plugin marketplace add nguyenthdat/rust-skills`<br>`omp plugin install rust-skills@rust-skills` |
| **Antigravity** | `agy plugin install https://github.com/nguyenthdat/rust-skills` |

## How It Works

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
    ask(["You ask, or the agent edits Rust"]) --> router["rust-router<br/>the only skill that loads by itself"]
    ask --> hook["Claude Code<br/>prompt hook"]
    ask --> ttsr["omp<br/>router and TTSR rules"]
    ask --> agy["Antigravity<br/>skill descriptions"]
    router --> pick{{"Only the skills that match"}}
    hook --> pick
    ttsr --> pick
    agy --> pick
    pick --> answer(["Answer that fits the domain"])

    classDef main fill:#f97316,stroke:#c2410c,color:#ffffff
    classDef agent fill:#1e3a5f,stroke:#3b82f6,color:#ffffff
    classDef result fill:#166534,stroke:#22c55e,color:#ffffff
    class router main
    class hook,ttsr,agy agent
    class pick,answer result
```

Every other skill is manual. You can also call one by name: `/rust-skills:domain-web` in Claude Code, `/skill:domain-web` in omp.

## Skills

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
    domain["<b>Domain: why</b><br/><br/>web, proxy, network, cloud<br/>crypto, data, ML, games<br/>CLI, desktop, kernel, embedded<br/>macOS, Windows, Linux, Android, iOS"]
    design["<b>Design: what</b><br/><br/>patterns, performance, ecosystem<br/>lifecycle, domain errors<br/>proofs and tests"]
    language["<b>Language: how</b><br/><br/>ownership, types, errors<br/>concurrency, unsafe"]
    domain ==> design ==> language

    classDef l3 fill:#166534,stroke:#22c55e,color:#ffffff
    classDef l2 fill:#1e3a5f,stroke:#3b82f6,color:#ffffff
    classDef l1 fill:#f97316,stroke:#c2410c,color:#ffffff
    class domain l3
    class design l2
    class language l1
```

<details>
<summary><b>All skills</b></summary>

| Group | Skills |
|---|---|
| Start here | `rust-router`, `rust-learner`, `rust-modern-features`, `coding-guidelines` |
| Language | `mechanic-ownership`, `mechanic-resource`, `mechanic-mutability`, `mechanic-zero-cost`, `mechanic-type-driven`, `mechanic-error-handling`, `mechanic-concurrency` |
| Design | `design-patterns`, `design-anti-pattern`, `design-domain`, `design-domain-error`, `design-ecosystem`, `design-lifecycle`, `design-mental-model`, `design-performance` |
| Safety | `design-verify`, `unsafe-checker` |
| Operating systems | `domain-macos`, `domain-windows`, `domain-linux`, `domain-android`, `domain-ios` |
| Domains | `domain-browser`, `domain-cli`, `domain-cloud-native`, `domain-crypto`, `domain-data`, `domain-desktop`, `domain-embedded`, `domain-fintech`, `domain-game`, `domain-iot`, `domain-kernel`, `domain-ml`, `domain-network`, `domain-proxy`, `domain-web` |
| Bindings | `ffi-boltffi` |
| Code navigation | `rust-code-navigator`, `rust-call-graph`, `rust-symbol-analyzer`, `rust-trait-explorer`, `rust-refactor-helper`, `rust-deps-visualizer` |
| Only when you say the word | `rust-obfuscate` ("obfuscate"), `rust-hardcore` ("hardcore" or a named machine, omp only) |

Commands are in [`commands/`](commands), for example `/crate-info`, `/rust-review` and `/sync-crate-skills`.

</details>

## Development

```bash
tests/validation/check-versions.sh          # versions agree
tests/validation/validate-skills.sh         # structure
python3 tests/hook-matcher-test.py          # Claude Code hook
python3 tests/ttsr-rules-test.py            # TTSR rules, needs omp
python3 tests/validation/check-examples.py  # examples compile
```

A push to `main` that changes `VERSION` publishes a GitHub release with that version's section of the [changelog](CHANGELOG.md).

## Credits and License

Based on [actionbook/rust-skills](https://github.com/actionbook/rust-skills) by ZhangHanDong and contributors, developed separately here. [MIT](LICENSE).

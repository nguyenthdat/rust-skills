# Rust Skills

[English](./README.md) | [Tiếng Việt](./README-vi.md) | [日本語](./README-ja.md)

[![Version](https://img.shields.io/badge/version-2.7.0-green.svg)](https://github.com/nguyenthdat/rust-skills/releases)

面向 **Claude Code**、**[omp](https://github.com/can1357/oh-my-pi)** 和 **Antigravity** 的 Rust 技能集。让 agent 找出问题的设计原因，
而不只是让代码通过编译，并使用最新的 Rust（1.101）和 crate。

## 安装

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

## 工作方式

只有 `rust-router` 会自动加载。其他技能都是手动的，匹配到模式时才读取：

| Agent | 如何匹配模式 |
|-------|--------------------------|
| Claude Code | Hook 将你的提示词与 [`hooks/skill-routes.tsv`](hooks/skill-routes.tsv) 比对 |
| omp | 路由技能，加上 [`rules/`](rules) 中的 TTSR 规则：监视 Rust 编辑，随插件一起安装 |
| Antigravity | 由 agent 根据技能描述选择（Antigravity 没有手动技能模式） |

也可以按名称调用：Claude Code 用 `/rust-skills:m07-concurrency`，omp 用 `/skill:m07-concurrency`。

## 技能

| 分组 | 技能 |
|-------|--------|
| 入口 | `rust-router`, `rust-learner` （版本、发布）, `rust-modern-features`, `coding-guidelines` |
| 语言 | `m01-ownership`, `m02-resource`, `m03-mutability`, `m04-zero-cost`, `m05-type-driven`, `m06-error-handling`, `m07-concurrency` |
| 设计 | `rust-design-patterns`, `m09-domain`, `m10-performance`, `m11-ecosystem`, `m12-lifecycle`, `m13-domain-error`, `m14-mental-model`, `m15-anti-pattern` |
| 安全 | `unsafe-checker` （审计、模糊测试）, `rust-verify` (Verus) |
| 操作系统 | `domain-macos`, `domain-windows`, `domain-linux`, `domain-android`, `domain-ios` |
| 领域 | `domain-desktop`, `domain-web`, `domain-cli`, `domain-cloud-native`, `domain-ml`, `domain-embedded`, `domain-iot`, `domain-fintech` |
| 绑定 | `ffi-boltffi` (Swift, Kotlin, Java, C#, Python, WASM) |
| 代码导航 | `rust-code-navigator`, `rust-call-graph`, `rust-symbol-analyzer`, `rust-trait-explorer`, `rust-refactor-helper`, `rust-deps-visualizer` |
| 仅在你说出该词时 | `rust-obfuscate` ("obfuscate"), `rust-hardcore` （"hardcore" 或指定机器，仅限 omp） |

命令位于 [`commands/`](commands)，例如 `/crate-info`、`/rust-review` 和 `/sync-crate-skills`。

## 开发

```bash
tests/validation/check-versions.sh        # 版本号一致
tests/validation/validate-skills.sh       # 结构
python3 tests/hook-matcher-test.py        # Claude Code hook
python3 tests/ttsr-rules-test.py          # TTSR 规则，需要 omp
python3 tests/validation/check-examples.py  # 示例可编译
```

推送到 `main` 且修改了 `VERSION` 时，会自动发布 GitHub release，内容取自[更新日志](CHANGELOG.md)中的对应章节。

## 致谢

基于 ZhangHanDong 及贡献者的 [actionbook/rust-skills](https://github.com/actionbook/rust-skills)，原项目声明采用 MIT 许可。本仓库独立开发。

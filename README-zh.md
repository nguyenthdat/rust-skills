<div align="center">

# 🦀 Rust Skills

**面向 Claude Code、omp 和 Antigravity 的 Rust 技能集**

[![Version](https://img.shields.io/badge/version-2.9.0-green.svg)](https://github.com/nguyenthdat/rust-skills/releases)
[![Rust](https://img.shields.io/badge/rust-1.101-orange.svg)](https://releases.rs)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

<a href="./README.md">English</a> · <a href="./README-vi.md">Tiếng Việt</a> · <b>中文</b> · <a href="./README-ja.md">日本語</a>

</div>

让 agent 找出问题的设计原因，而不只是让代码通过编译，并使用最新的 Rust（1.101）和 crate。

## 安装

| | |
|---|---|
| **Claude Code** | `/plugin marketplace add nguyenthdat/rust-skills`<br>`/plugin install rust-skills@rust-skills` |
| **[omp](https://github.com/can1357/oh-my-pi)** | `omp plugin marketplace add nguyenthdat/rust-skills`<br>`omp plugin install rust-skills@rust-skills` |
| **Antigravity** | `agy plugin install https://github.com/nguyenthdat/rust-skills` |

## 工作方式

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
    ask(["你提问，或 agent 编辑 Rust"]) --> router["rust-router<br/>唯一自动加载的技能"]
    ask --> hook["Claude Code<br/>提示词 hook"]
    ask --> ttsr["omp<br/>路由与 TTSR 规则"]
    ask --> agy["Antigravity<br/>技能描述"]
    router --> pick{{"只读取匹配的技能"}}
    hook --> pick
    ttsr --> pick
    agy --> pick
    pick --> answer(["符合领域的答案"])

    classDef main fill:#f97316,stroke:#c2410c,color:#ffffff
    classDef agent fill:#1e3a5f,stroke:#3b82f6,color:#ffffff
    classDef result fill:#166534,stroke:#22c55e,color:#ffffff
    class router main
    class hook,ttsr,agy agent
    class pick,answer result
```

其他技能都是手动的，也可以按名称调用：Claude Code 用 `/rust-skills:domain-web`，omp 用 `/skill:domain-web`。

## 技能

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
    domain["<b>领域：为什么</b><br/><br/>Web、代理、网络、云<br/>密码学、数据、ML、游戏<br/>CLI、桌面、内核、嵌入式<br/>macOS、Windows、Linux、Android、iOS"]
    design["<b>设计：做什么</b><br/><br/>设计模式、性能、生态<br/>生命周期、领域错误<br/>证明与测试"]
    language["<b>语言：怎么做</b><br/><br/>所有权、类型、错误<br/>并发、unsafe"]
    domain ==> design ==> language

    classDef l3 fill:#166534,stroke:#22c55e,color:#ffffff
    classDef l2 fill:#1e3a5f,stroke:#3b82f6,color:#ffffff
    classDef l1 fill:#f97316,stroke:#c2410c,color:#ffffff
    class domain l3
    class design l2
    class language l1
```

<details>
<summary><b>全部技能</b></summary>

| 分组 | 技能 |
|---|---|
| 入口 | `rust-router`, `rust-learner`, `rust-modern-features`, `coding-guidelines` |
| 语言 | `mechanic-ownership`, `mechanic-resource`, `mechanic-mutability`, `mechanic-zero-cost`, `mechanic-type-driven`, `mechanic-error-handling`, `mechanic-concurrency` |
| 设计 | `design-patterns`, `design-anti-pattern`, `design-domain`, `design-domain-error`, `design-ecosystem`, `design-lifecycle`, `design-mental-model`, `design-performance` |
| 安全 | `design-verify`, `unsafe-checker` |
| 操作系统 | `domain-macos`, `domain-windows`, `domain-linux`, `domain-android`, `domain-ios` |
| 领域 | `domain-browser`, `domain-cli`, `domain-cloud-native`, `domain-crypto`, `domain-data`, `domain-desktop`, `domain-embedded`, `domain-fintech`, `domain-game`, `domain-iot`, `domain-kernel`, `domain-ml`, `domain-network`, `domain-proxy`, `domain-web` |
| 绑定 | `ffi-boltffi` |
| 代码导航 | `rust-code-navigator`, `rust-call-graph`, `rust-symbol-analyzer`, `rust-trait-explorer`, `rust-refactor-helper`, `rust-deps-visualizer` |
| 仅在你说出该词时 | `rust-obfuscate`（"obfuscate"）、`rust-hardcore`（"hardcore" 或指定机器，仅限 omp） |

命令位于 [`commands/`](commands)，例如 `/crate-info`、`/rust-review` 和 `/sync-crate-skills`。

</details>

## 开发

```bash
tests/validation/check-versions.sh          # 版本号一致
tests/validation/validate-skills.sh         # 结构
python3 tests/hook-matcher-test.py          # Claude Code hook
python3 tests/ttsr-rules-test.py            # TTSR 规则，需要 omp
python3 tests/validation/check-examples.py  # 示例可编译
```

推送到 `main` 且修改了 `VERSION` 时，会自动发布 GitHub release，内容取自[更新日志](CHANGELOG.md)中的对应章节。

## 致谢与许可

基于 ZhangHanDong 及贡献者的 [actionbook/rust-skills](https://github.com/actionbook/rust-skills)，在此独立开发。[MIT](LICENSE)。

<div align="center">

# 🦀 Rust Skills

**Claude Code、omp、Antigravity 向けの Rust スキル集**

[![Version](https://img.shields.io/badge/version-2.9.1-green.svg)](https://github.com/nguyenthdat/rust-skills/releases)
[![Rust](https://img.shields.io/badge/rust-1.101-orange.svg)](https://releases.rs)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

<a href="./README.md">English</a> · <a href="./README-vi.md">Tiếng Việt</a> · <a href="./README-zh.md">中文</a> · <b>日本語</b>

</div>

コンパイルを通すだけでなく設計上の原因を探し、最新の Rust（1.101）と crate を使うようにします。

## インストール

| | |
|---|---|
| **Claude Code** | `/plugin marketplace add nguyenthdat/rust-skills`<br>`/plugin install rust-skills@rust-skills` |
| **[omp](https://github.com/can1357/oh-my-pi)** | `omp plugin marketplace add nguyenthdat/rust-skills`<br>`omp plugin install rust-skills@rust-skills` |
| **Antigravity** | `agy plugin install https://github.com/nguyenthdat/rust-skills` |

## 仕組み

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
    ask(["質問する、またはエージェントが Rust を編集"]) --> router["rust-router<br/>自動で読み込まれる唯一のスキル"]
    ask --> hook["Claude Code<br/>プロンプトのフック"]
    ask --> ttsr["omp<br/>ルーターと TTSR ルール"]
    ask --> agy["Antigravity<br/>スキルの説明"]
    router --> pick{{"一致したスキルだけ"}}
    hook --> pick
    ttsr --> pick
    agy --> pick
    pick --> answer(["ドメインに合った回答"])

    classDef main fill:#f97316,stroke:#c2410c,color:#ffffff
    classDef agent fill:#1e3a5f,stroke:#3b82f6,color:#ffffff
    classDef result fill:#166534,stroke:#22c55e,color:#ffffff
    class router main
    class hook,ttsr,agy agent
    class pick,answer result
```

ほかのスキルは手動です。名前でも呼び出せます。Claude Code では `/rust-skills:domain-web`、omp では `/skill:domain-web` です。

## スキル

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
    domain["<b>ドメイン：なぜ</b><br/><br/>Web、プロキシ、ネットワーク、クラウド<br/>暗号、データ、ML、ゲーム<br/>CLI、デスクトップ、カーネル、組み込み<br/>macOS、Windows、Linux、Android、iOS"]
    design["<b>設計：何を</b><br/><br/>デザインパターン、性能、エコシステム<br/>ライフサイクル、ドメインエラー<br/>証明とテスト"]
    language["<b>言語：どうやって</b><br/><br/>所有権、型、エラー<br/>並行性、unsafe"]
    domain ==> design ==> language

    classDef l3 fill:#166534,stroke:#22c55e,color:#ffffff
    classDef l2 fill:#1e3a5f,stroke:#3b82f6,color:#ffffff
    classDef l1 fill:#f97316,stroke:#c2410c,color:#ffffff
    class domain l3
    class design l2
    class language l1
```

<details>
<summary><b>すべてのスキル</b></summary>

| グループ | スキル |
|---|---|
| 入口 | `rust-router`, `rust-learner`, `rust-modern-features`, `coding-guidelines` |
| 言語 | `mechanic-ownership`, `mechanic-resource`, `mechanic-mutability`, `mechanic-zero-cost`, `mechanic-type-driven`, `mechanic-error-handling`, `mechanic-concurrency` |
| 設計 | `design-patterns`, `design-anti-pattern`, `design-domain`, `design-domain-error`, `design-ecosystem`, `design-lifecycle`, `design-mental-model`, `design-performance` |
| 安全性 | `design-verify`, `unsafe-checker` |
| OS | `domain-macos`, `domain-windows`, `domain-linux`, `domain-android`, `domain-ios` |
| ドメイン | `domain-browser`, `domain-cli`, `domain-cloud-native`, `domain-crypto`, `domain-data`, `domain-desktop`, `domain-embedded`, `domain-fintech`, `domain-game`, `domain-iot`, `domain-kernel`, `domain-ml`, `domain-network`, `domain-proxy`, `domain-web` |
| バインディング | `ffi-boltffi` |
| コードナビゲーション | `rust-code-navigator`, `rust-call-graph`, `rust-symbol-analyzer`, `rust-trait-explorer`, `rust-refactor-helper`, `rust-deps-visualizer` |
| その語を言ったときだけ | `rust-obfuscate`（"obfuscate"）、`rust-hardcore`（"hardcore" またはマシンの指定、omp のみ） |

コマンドは [`commands/`](commands) にあります（例: `/crate-info`、`/rust-review`、`/sync-crate-skills`）。

</details>

## 開発

```bash
tests/validation/check-versions.sh          # バージョンの一致
tests/validation/validate-skills.sh         # 構造
python3 tests/hook-matcher-test.py          # Claude Code hook
python3 tests/ttsr-rules-test.py            # TTSR ルール（omp が必要）
python3 tests/validation/check-examples.py  # 例のコンパイル
```

`VERSION` を変更して `main` に push すると、[変更履歴](CHANGELOG.md)の該当セクション付きで GitHub リリースが公開されます。

## クレジットとライセンス

ZhangHanDong とコントリビューターによる [actionbook/rust-skills](https://github.com/actionbook/rust-skills) を基に、独立して開発しています。[MIT](LICENSE)。

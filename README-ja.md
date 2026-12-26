# Rust Skills

[English](./README.md) | [Tiếng Việt](./README-vi.md) | [中文](./README-zh.md)

[![Version](https://img.shields.io/badge/version-2.7.0-green.svg)](https://github.com/nguyenthdat/rust-skills/releases)

**Claude Code**、**[omp](https://github.com/can1357/oh-my-pi)**、**Antigravity** 向けの Rust スキル集です。コンパイルを通すだけでなく
設計上の原因を探し、最新の Rust（1.101）と crate を使うようにします。

## インストール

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

## 仕組み

自動で読み込まれるのは `rust-router` だけです。ほかのスキルは手動で、パターンに一致したときに読み込まれます。

| Agent | パターンの照合方法 |
|-------|--------------------------|
| Claude Code | フックがプロンプトを [`hooks/skill-routes.tsv`](hooks/skill-routes.tsv) と照合 |
| omp | ルーターと [`rules/`](rules) の TTSR ルール（Rust の編集を監視、プラグインに同梱） |
| Antigravity | エージェントがスキルの説明から選択（手動モードなし） |

名前で呼び出すこともできます。Claude Code では `/rust-skills:m07-concurrency`、omp では `/skill:m07-concurrency` です。

## スキル

| グループ | スキル |
|-------|--------|
| 入口 | `rust-router`, `rust-learner` （バージョン、リリース）, `rust-modern-features`, `coding-guidelines` |
| 言語 | `m01-ownership`, `m02-resource`, `m03-mutability`, `m04-zero-cost`, `m05-type-driven`, `m06-error-handling`, `m07-concurrency` |
| 設計 | `rust-design-patterns`, `m09-domain`, `m10-performance`, `m11-ecosystem`, `m12-lifecycle`, `m13-domain-error`, `m14-mental-model`, `m15-anti-pattern` |
| 安全性 | `unsafe-checker` （監査、ファジング）, `rust-verify` (Verus) |
| OS | `domain-macos`, `domain-windows`, `domain-linux`, `domain-android`, `domain-ios` |
| ドメイン | `domain-desktop`, `domain-web`, `domain-cli`, `domain-cloud-native`, `domain-ml`, `domain-embedded`, `domain-iot`, `domain-fintech` |
| バインディング | `ffi-boltffi` (Swift, Kotlin, Java, C#, Python, WASM) |
| コードナビゲーション | `rust-code-navigator`, `rust-call-graph`, `rust-symbol-analyzer`, `rust-trait-explorer`, `rust-refactor-helper`, `rust-deps-visualizer` |
| その語を言ったときだけ | `rust-obfuscate` ("obfuscate"), `rust-hardcore` （"hardcore" またはマシンの指定、omp のみ） |

コマンドは [`commands/`](commands) にあります（例: `/crate-info`、`/rust-review`、`/sync-crate-skills`）。

## 開発

```bash
tests/validation/check-versions.sh        # バージョンの一致
tests/validation/validate-skills.sh       # 構造
python3 tests/hook-matcher-test.py        # Claude Code hook
python3 tests/ttsr-rules-test.py          # TTSR ルール（omp が必要）
python3 tests/validation/check-examples.py  # 例のコンパイル
```

`VERSION` を変更して `main` に push すると、[変更履歴](CHANGELOG.md)の該当セクション付きで GitHub リリースが公開されます。

## クレジット

ZhangHanDong とコントリビューターによる [actionbook/rust-skills](https://github.com/actionbook/rust-skills)（MIT ライセンスと表明）を基にしています。このリポジトリは独立して開発されています。

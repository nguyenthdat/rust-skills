# Rust Skills

[English](./README.md) | [中文](./README-zh.md) | [日本語](./README-ja.md)

[![Version](https://img.shields.io/badge/version-2.7.0-green.svg)](https://github.com/nguyenthdat/rust-skills/releases)

Bộ skill Rust cho **Claude Code**, **[omp](https://github.com/can1357/oh-my-pi)** và **Antigravity**. Nó giúp agent tìm ra
nguyên nhân từ thiết kế chứ không chỉ sửa cho biên dịch được, và dùng Rust (1.101) cùng các crate đời mới.

## Cài đặt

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

## Cách hoạt động

Chỉ `rust-router` tự bật. Các skill còn lại để manual, chỉ được đọc khi khớp pattern:

| Agent | Khớp pattern bằng gì |
|-------|----------------------|
| Claude Code | Hook so câu bạn gõ với [`hooks/skill-routes.tsv`](hooks/skill-routes.tsv) |
| omp | Router, cộng với các TTSR rule trong [`rules/`](rules): chúng theo dõi lúc agent sửa code Rust và được cài kèm plugin |
| Antigravity | Agent tự chọn theo mô tả của skill (Antigravity không có chế độ manual cho skill) |

Bạn cũng có thể gọi thẳng tên skill: `/rust-skills:m07-concurrency` trong Claude Code, `/skill:m07-concurrency` trong omp.

## Danh sách skill

| Nhóm | Skill |
|------|-------|
| Bắt đầu | `rust-router`, `rust-learner` (phiên bản, bản phát hành), `rust-modern-features`, `coding-guidelines` |
| Ngôn ngữ | `m01-ownership`, `m02-resource`, `m03-mutability`, `m04-zero-cost`, `m05-type-driven`, `m06-error-handling`, `m07-concurrency` |
| Thiết kế | `rust-design-patterns`, `m09-domain`, `m10-performance`, `m11-ecosystem`, `m12-lifecycle`, `m13-domain-error`, `m14-mental-model`, `m15-anti-pattern` |
| An toàn | `unsafe-checker` (audit, fuzzing), `rust-verify` (Verus) |
| Hệ điều hành | `domain-macos`, `domain-windows`, `domain-linux`, `domain-android`, `domain-ios` |
| Lĩnh vực | `domain-desktop`, `domain-web`, `domain-cli`, `domain-cloud-native`, `domain-ml`, `domain-embedded`, `domain-iot`, `domain-fintech` |
| Binding | `ffi-boltffi` (Swift, Kotlin, Java, C#, Python, WASM) |
| Đọc và sửa code | `rust-code-navigator`, `rust-call-graph`, `rust-symbol-analyzer`, `rust-trait-explorer`, `rust-refactor-helper`, `rust-deps-visualizer` |
| Chỉ bật khi bạn nói đúng từ | `rust-obfuscate` ("obfuscate"), `rust-hardcore` ("hardcore" hoặc nêu tên máy, chỉ có trong omp) |

Các lệnh nằm trong [`commands/`](commands), ví dụ `/crate-info`, `/rust-review` và `/sync-crate-skills`.

## Phát triển

```bash
tests/validation/check-versions.sh        # số phiên bản khớp nhau
tests/validation/validate-skills.sh       # cấu trúc
python3 tests/hook-matcher-test.py        # hook của Claude Code
python3 tests/ttsr-rules-test.py          # TTSR rule, cần omp
python3 tests/validation/check-examples.py  # ví dụ biên dịch được
```

Mỗi lần push lên `main` có đổi `VERSION`, GitHub tự đăng bản release kèm phần tương ứng trong [changelog](CHANGELOG.md).

## Nguồn gốc

Dựa trên [actionbook/rust-skills](https://github.com/actionbook/rust-skills) của ZhangHanDong và những người đóng góp, được
họ công bố theo giấy phép MIT. Repo này được phát triển riêng.

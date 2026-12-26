<div align="center">

# 🦀 Rust Skills

**Bộ skill Rust cho Claude Code, omp và Antigravity**

[![Version](https://img.shields.io/badge/version-2.9.1-green.svg)](https://github.com/nguyenthdat/rust-skills/releases)
[![Rust](https://img.shields.io/badge/rust-1.101-orange.svg)](https://releases.rs)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

<a href="./README.md">English</a> · <b>Tiếng Việt</b> · <a href="./README-zh.md">中文</a> · <a href="./README-ja.md">日本語</a>

</div>

Giúp agent tìm ra nguyên nhân từ thiết kế chứ không chỉ sửa cho biên dịch được, và dùng Rust (1.101) cùng các crate đời mới.

## Cài đặt

| | |
|---|---|
| **Claude Code** | `/plugin marketplace add nguyenthdat/rust-skills`<br>`/plugin install rust-skills@rust-skills` |
| **[omp](https://github.com/can1357/oh-my-pi)** | `omp plugin marketplace add nguyenthdat/rust-skills`<br>`omp plugin install rust-skills@rust-skills` |
| **Antigravity** | `agy plugin install https://github.com/nguyenthdat/rust-skills` |

## Cách hoạt động

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
    ask(["Bạn hỏi, hoặc agent sửa code Rust"]) --> router["rust-router<br/>skill duy nhất tự bật"]
    ask --> hook["Claude Code<br/>hook đọc câu bạn gõ"]
    ask --> ttsr["omp<br/>router và TTSR rule"]
    ask --> agy["Antigravity<br/>mô tả của skill"]
    router --> pick{{"Chỉ những skill khớp"}}
    hook --> pick
    ttsr --> pick
    agy --> pick
    pick --> answer(["Câu trả lời hợp với lĩnh vực"])

    classDef main fill:#f97316,stroke:#c2410c,color:#ffffff
    classDef agent fill:#1e3a5f,stroke:#3b82f6,color:#ffffff
    classDef result fill:#166534,stroke:#22c55e,color:#ffffff
    class router main
    class hook,ttsr,agy agent
    class pick,answer result
```

Các skill còn lại đều để manual. Bạn cũng có thể gọi thẳng tên: `/rust-skills:domain-web` trong Claude Code, `/skill:domain-web` trong omp.

## Danh sách skill

```mermaid
%%{init: {"flowchart": {"wrappingWidth": 420}}}%%
flowchart LR
    domain["<b>Lĩnh vực: vì sao</b><br/><br/>web, proxy, network, cloud<br/>mã hóa, dữ liệu, ML, game<br/>CLI, desktop, kernel, embedded<br/>macOS, Windows, Linux, Android, iOS"]
    design["<b>Thiết kế: làm gì</b><br/><br/>design pattern, hiệu năng, crate<br/>vòng đời, lỗi nghiệp vụ<br/>chứng minh và test"]
    language["<b>Ngôn ngữ: làm thế nào</b><br/><br/>ownership, kiểu, lỗi<br/>concurrency, unsafe"]
    domain ==> design ==> language

    classDef l3 fill:#166534,stroke:#22c55e,color:#ffffff
    classDef l2 fill:#1e3a5f,stroke:#3b82f6,color:#ffffff
    classDef l1 fill:#f97316,stroke:#c2410c,color:#ffffff
    class domain l3
    class design l2
    class language l1
```

<details>
<summary><b>Tất cả skill</b></summary>

| Nhóm | Skill |
|---|---|
| Bắt đầu | `rust-router`, `rust-learner`, `rust-modern-features`, `coding-guidelines` |
| Ngôn ngữ | `mechanic-ownership`, `mechanic-resource`, `mechanic-mutability`, `mechanic-zero-cost`, `mechanic-type-driven`, `mechanic-error-handling`, `mechanic-concurrency` |
| Thiết kế | `design-patterns`, `design-anti-pattern`, `design-domain`, `design-domain-error`, `design-ecosystem`, `design-lifecycle`, `design-mental-model`, `design-performance` |
| An toàn | `design-verify`, `unsafe-checker` |
| Hệ điều hành | `domain-macos`, `domain-windows`, `domain-linux`, `domain-android`, `domain-ios` |
| Lĩnh vực | `domain-browser`, `domain-cli`, `domain-cloud-native`, `domain-crypto`, `domain-data`, `domain-desktop`, `domain-embedded`, `domain-fintech`, `domain-game`, `domain-iot`, `domain-kernel`, `domain-ml`, `domain-network`, `domain-proxy`, `domain-web` |
| Binding | `ffi-boltffi` |
| Đọc và sửa code | `rust-code-navigator`, `rust-call-graph`, `rust-symbol-analyzer`, `rust-trait-explorer`, `rust-refactor-helper`, `rust-deps-visualizer` |
| Chỉ bật khi bạn nói đúng từ | `rust-obfuscate` ("obfuscate"), `rust-hardcore` ("hardcore" hoặc nêu tên máy, chỉ có trong omp) |

Các lệnh nằm trong [`commands/`](commands), ví dụ `/crate-info`, `/rust-review` và `/sync-crate-skills`.

</details>

## Phát triển

```bash
tests/validation/check-versions.sh          # số phiên bản khớp nhau
tests/validation/validate-skills.sh         # cấu trúc
python3 tests/hook-matcher-test.py          # hook của Claude Code
python3 tests/ttsr-rules-test.py            # TTSR rule, cần omp
python3 tests/validation/check-examples.py  # ví dụ biên dịch được
```

Mỗi lần push lên `main` có đổi `VERSION`, GitHub tự đăng bản release kèm phần tương ứng trong [changelog](CHANGELOG.md).

## Nguồn gốc và giấy phép

Dựa trên [actionbook/rust-skills](https://github.com/actionbook/rust-skills) của ZhangHanDong và những người đóng góp, được phát triển riêng ở đây. [MIT](LICENSE).

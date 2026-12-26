#!/bin/bash
# UserPromptSubmit hook: a short routing reminder, only for Rust work.
# Claude Code ignores "matcher" for this event, so the check is done here.

input=$(cat)
prompt=$(jq -r '.prompt // empty' <<<"$input" 2>/dev/null)
cwd=$(jq -r '.cwd // empty' <<<"$input" 2>/dev/null)

rust='(^|[^[:alnum:]_])(rust|rustc|rustup|rustfmt|cargo|clippy|crates?\.io|tokio|serde|axum|actix|e0[0-9]{3}|borrow checker)([^[:alnum:]_]|$)|\.rs([^[:alnum:]_]|$)|所有权|借用检查|生命周期'

[[ -f "${cwd:-$PWD}/Cargo.toml" ]] || grep -qiE "$rust" <<<"$prompt" || exit 0

cat <<'MSG'
Rust work: load the matching rust-skills skill first (`rust-router` if unsure), plus the `domain-*` skill if one fits.
- Fixed set of values → `enum`, not a string or `&[&str]`; parse once at the boundary (m05-type-driven/enum-first.md).
- Structure or state question → rust-design-patterns. New std/language features → rust-modern-features.
- Fix the design cause, not only the compile error. Answer directly; no fixed format.
MSG

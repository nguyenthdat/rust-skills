#!/bin/bash
# UserPromptSubmit hook, only for Rust work. Every skill but rust-router is manual (disable-model-invocation), so this
# matches the prompt against hooks/skill-routes.tsv and puts the matching skills in context.
# Claude Code ignores "matcher" for this event, so the Rust check is done here.

limit=9000 # Claude Code cuts hook output at 10,000 characters.

input=$(cat)
prompt=$(jq -r '.prompt // empty' <<<"$input" 2>/dev/null)
cwd=$(jq -r '.cwd // empty' <<<"$input" 2>/dev/null)
transcript=$(jq -r '.transcript_path // empty' <<<"$input" 2>/dev/null)
root=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)

rust='(^|[^[:alnum:]_])(rust|rustc|rustup|rustfmt|cargo|clippy|crates?\.io|tokio|serde|axum|actix|e0[0-9]{3}|borrow checker)([^[:alnum:]_]|$)|\.rs([^[:alnum:]_]|$)|所有权|借用检查|生命周期'

[[ -f "${cwd:-$PWD}/Cargo.toml" ]] || grep -qiE "$rust" <<<"$prompt" || exit 0

# True if the skill was already added since the last compaction.
in_context() {
    [[ -f "$transcript" ]] || return 1
    tac "$transcript" | sed '/"compact_boundary"/q' | grep -F "[rust-skill $1]" >/dev/null
}

cat <<'MSG'
Rust work. Answer directly; no fixed format.
- Fixed set of values → `enum`, not a string or `&[&str]`; parse once at the boundary.
- Fix the design cause, not only the compile error.
- For a topic not covered below, load the `rust-router` skill to find the skill to read.
MSG

count=0 used=0
while IFS=$'\t' read -r skill pattern; do
    [[ -z "$pattern" || "$skill" == \#* ]] && continue
    grep -qiE -- "$pattern" <<<"$prompt" || continue
    file="$root/skills/$skill"
    [[ "$skill" == */* ]] || file+=/SKILL.md
    if ! in_context "$skill"; then
        body=$(awk 'NR == 1 && !/^---$/ {n = 2} n > 1; /^---$/ {n++}' "$file")
        if ((used + ${#body} < limit)); then
            printf '\n[rust-skill %s] from %s\n%s\n' "$skill" "$file" "$body"
            used=$((used + ${#body}))
        else
            printf '\nAlso matches, read it if you need it: %s\n' "$file"
        fi
    fi
    ((++count == 3)) && break
done <"$root/hooks/skill-routes.tsv"
exit 0

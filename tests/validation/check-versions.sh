#!/bin/bash
# Every file that states the version must match VERSION, and CHANGELOG.md must have a section for it.
cd "$(dirname "${BASH_SOURCE[0]}")/../.." || exit 1
version=$(<VERSION)
failed=0
expect() {
    grep -qF -- "$2" "$1" || { echo "FAIL: $1 does not contain: $2"; failed=1; }
}
for file in .claude-plugin/plugin.json .claude-plugin/marketplace.json .omp-plugin/marketplace.json \
    .antigravity-plugin/plugin.json metadata.json; do
    expect "$file" "\"version\": \"$version\""
done
for file in README.md README-vi.md README-zh.md README-ja.md; do
    expect "$file" "version-$version-green"
done
expect skills/rust-router/SKILL.md "**Version:** $version"
expect skills/rust-learner/SKILL.md "**Version:** $version"
expect CHANGELOG.md "## [$version]"
((failed)) || echo "All versions are $version"
exit "$failed"

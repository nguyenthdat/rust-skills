# Agent Integration Test Scenarios

## Crate-Researcher Tests

### Test 1: Popular Crate Query
**Prompt:** "What's the latest version of tokio?"
**Expected Agent:** crate-researcher
**Expected Sources (priority order):**
1. crates.io API or lib.rs
2. cargo search (last resort)

**Verification:**
- [ ] Agent launched correctly
- [ ] Returns version number
- [ ] Returns features list

### Test 2: Less Popular Crate
**Prompt:** "Info about the 'thirtyfour' crate"
**Expected Agent:** crate-researcher
**Verification:**
- [ ] Returns accurate info

---

## Rust-Changelog Tests

### Test 3: Specific Version Query
**Prompt:** "What's new in Rust 1.75?"
**Expected Agent:** rust-changelog
**Expected Source:** releases.rs

**Verification:**
- [ ] Agent launched correctly
- [ ] Returns release date
- [ ] Returns key features
- [ ] Returns stabilized APIs

### Test 4: Latest Version Query
**Prompt:** "Latest Rust version features"
**Expected Agent:** rust-changelog
**Verification:**
- [ ] Determines latest version
- [ ] Returns current stable info

---

## Docs-Researcher Tests

### Test 5: API Documentation Query
**Prompt:** "How to use tokio::spawn?"
**Expected Agent:** docs-researcher
**Verification:**
- [ ] Fetches from docs.rs
- [ ] Returns function signature
- [ ] Returns examples
- [ ] Returns parameters

### Test 6: Module Documentation
**Prompt:** "What's in tokio::sync?"
**Expected Agent:** docs-researcher
**Verification:**
- [ ] Lists module contents
- [ ] Brief descriptions

---

## Clippy-Researcher Tests

### Test 7: Lint Query
**Prompt:** "/guideline --clippy redundant_clone"
**Expected Agent:** clippy-researcher
**Verification:**
- [ ] Returns lint description
- [ ] Maps to guideline rule
- [ ] Provides fix suggestion

### Test 8: Unknown Lint
**Prompt:** "/guideline --clippy nonexistent_lint"
**Verification:**
- [ ] Graceful error handling
- [ ] Suggests similar lints if possible

---

## Error Handling Tests

### Test 9: Network Failure
**Setup:** Simulate no network access to crates.io and lib.rs
**Prompt:** "latest serde version"
**Verification:**
- [ ] Falls back to cargo search
- [ ] Returns data (possibly less detailed)
- [ ] Logs the fallback

### Test 10: Invalid Crate
**Prompt:** "info about nonexistent-crate-xyz"
**Verification:**
- [ ] Returns "crate not found"
- [ ] Suggests similar crates if possible

---

## Concurrent Agent Tests

### Test 11: Parallel Crate Queries
**Prompt:** "Compare tokio vs async-std"
**Verification:**
- [ ] Launches multiple agents if needed
- [ ] Aggregates results

### Test 12: Agent + Skill Combination
**Prompt:** "How to use async/await with tokio?"
**Verification:**
- [ ] mechanic-concurrency skill content
- [ ] tokio-specific info from agent
- [ ] Combined, coherent response

---

## Performance Tests

### Test 13: Cold Start
**Prompt:** New crate query
**Verification:**
- [ ] Agent launches correctly
- [ ] Reasonable response time

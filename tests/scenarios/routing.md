# Rust-Router Test Scenarios

## Meta-Question Routing Tests

### Test 1: Ownership Route
**Prompt:** "E0382 use of moved value"
**Expected Route:** mechanic-ownership
**Verification:**
- [ ] Correct skill triggered
- [ ] Ownership-specific content returned

### Test 2: Error Handling Route
**Prompt:** "When to use Result vs panic?"
**Expected Route:** mechanic-error-handling
**Verification:**
- [ ] Correct skill triggered
- [ ] Error handling patterns explained

### Test 3: Concurrency Route
**Prompt:** "Why is Rc not Send?"
**Expected Route:** mechanic-concurrency
**Verification:**
- [ ] Correct skill triggered
- [ ] Send/Sync traits explained

### Test 4: Performance Route
**Prompt:** "How to profile Rust code?"
**Expected Route:** design-performance
**Verification:**
- [ ] Correct skill triggered
- [ ] Profiling tools listed

### Test 5: Anti-Pattern Route
**Prompt:** "Is .clone() everywhere bad?"
**Expected Route:** design-anti-pattern
**Verification:**
- [ ] Correct skill triggered
- [ ] Clone anti-pattern explained

---

## Unsafe Routing Tests

### Test 6: Unsafe to Unsafe-Checker
**Prompt:** "Review my unsafe code"
**Expected Route:** unsafe-checker (NOT a mechanic-* skill)
**Verification:**
- [ ] Routed to unsafe-checker skill
- [ ] Detailed checklist provided

### Test 7: FFI to Unsafe-Checker
**Prompt:** "How to call extern C function?"
**Expected Route:** unsafe-checker
**Verification:**
- [ ] FFI rules from unsafe-checker
- [ ] Not just general concurrency

### Test 8: Raw Pointer to Unsafe-Checker
**Prompt:** "*mut T dereference safety"
**Expected Route:** unsafe-checker
**Verification:**
- [ ] Pointer safety rules
- [ ] Detailed checklist

---

## Functional Routing Tests

### Test 9: Version Query to Rust-Learner
**Prompt:** "What's new in Rust 1.75?"
**Expected Route:** rust-learner → rust-changelog agent
**Verification:**
- [ ] Uses rust-changelog agent
- [ ] Does NOT use WebSearch

### Test 10: Crate Query to Crate-Researcher
**Prompt:** "Latest version of serde?"
**Expected Route:** rust-learner → crate-researcher agent
**Verification:**
- [ ] Uses crate-researcher agent
- [ ] Does NOT use WebSearch

### Test 11: Clippy to Clippy-Researcher
**Prompt:** "/guideline --clippy redundant_clone"
**Expected Route:** clippy-researcher agent
**Verification:**
- [ ] Uses clippy-researcher agent
- [ ] Maps to guideline rules

### Test 12: Style to Coding-Guidelines
**Prompt:** "Rust naming conventions"
**Expected Route:** coding-guidelines
**Verification:**
- [ ] coding-guidelines skill
- [ ] Style rules returned

---

## Multi-Topic Routing Tests

### Test 13: Ownership + Concurrency
**Prompt:** "Why can't I use Rc across threads?"
**Expected Routes:** mechanic-concurrency (primary), mechanic-ownership (related)
**Verification:**
- [ ] Send/Sync explanation
- [ ] Ownership context

### Test 14: Error + Domain
**Prompt:** "Error handling in async web server"
**Expected Routes:** mechanic-error-handling, mechanic-concurrency
**Verification:**
- [ ] Async error patterns
- [ ] Result propagation in async

---

## Error Code Routing Tests

### Test 15: E0382 → mechanic-ownership
**Prompt:** "E0382"
**Expected Route:** mechanic-ownership

### Test 16: E0277 → mechanic-zero-cost or mechanic-concurrency
**Prompt:** "E0277 trait bound not satisfied"
**Expected Route:** mechanic-zero-cost or mechanic-concurrency
**Verification:**
- [ ] Depends on context (Send/Sync → mechanic-concurrency)

### Test 17: E0596 → mechanic-mutability
**Prompt:** "E0596 cannot borrow as mutable"
**Expected Route:** mechanic-mutability

---

## Chinese Trigger Tests

### Test 18: Chinese Ownership Query
**Prompt:** "所有权是什么？"
**Expected Route:** mechanic-ownership
**Verification:**
- [ ] Correct skill triggered
- [ ] Response can be in Chinese

### Test 19: Chinese Version Query
**Prompt:** "Rust 最新版本是什么？"
**Expected Route:** rust-learner
**Verification:**
- [ ] Uses agents, not WebSearch

### Test 20: Chinese Error Query
**Prompt:** "借用检查器报错怎么办？"
**Expected Route:** mechanic-ownership
**Verification:**
- [ ] Borrow checker help provided

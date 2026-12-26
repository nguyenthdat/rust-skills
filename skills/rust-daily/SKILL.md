---
name: rust-daily
description: |
  CRITICAL: Use for Rust news and daily/weekly/monthly reports. Triggers on:
  rust news, rust daily, rust weekly, TWIR, rust blog,
  Rust 日报, Rust 周报, Rust 新闻, Rust 动态
argument-hint: "[today|week|month]"
context: fork
agent: Explore
disable-model-invocation: true
---

# Rust Daily Report


Fetch Rust community updates, filtered by time range.

## Data Sources

| Category | Sources |
|----------|---------|
| Ecosystem | Reddit r/rust, This Week in Rust |
| Official | blog.rust-lang.org, Inside Rust |
| Foundation | rustfoundation.org (news, blog, events) |

## Parameters

- `time_range`: day | week | month (default: week)
- `category`: all | ecosystem | official | foundation

## Execution Mode Detection

**CRITICAL: Check agent file availability first to determine execution mode.**

Try to read: `../../agents/rust-daily-reporter.md`

---

## Agent Mode (Plugin Install)

**When `../../agents/rust-daily-reporter.md` exists:**

### Workflow

```
1. Read: ../../agents/rust-daily-reporter.md
2. Task(subagent_type: "general-purpose", run_in_background: false, prompt: <agent content>)
3. Wait for result
4. Format and present to user
```

---

## Inline Mode (Skills-only Install)

**When agent file is NOT available, execute each source directly:**

| Source | Fetch |
|--------|-------|
| Reddit r/rust | WebFetch `https://www.reddit.com/r/rust/top/.rss?t={day,week,month}` |
| This Week in Rust | `curl -s https://this-week-in-rust.org/rss.xml` |
| Rust Blog | `curl -s https://blog.rust-lang.org/feed.xml` |
| Inside Rust | `curl -s https://blog.rust-lang.org/inside-rust/feed.xml` |
| Rust Foundation | `curl -s https://rustfoundation.org/feed/` |

Reddit often blocks automated requests. If it fails, mark it "unavailable" and continue.

### Time Filtering

After fetching all sources, filter by time range:

| Range | Filter |
|-------|--------|
| day | Last 24 hours |
| week | Last 7 days |
| month | Last 30 days |

### Combining Results

After fetching all sources, combine into the output format below.

---

## Output Format

```markdown
# Rust {Weekly|Daily|Monthly} Report

**Time Range:** {start} - {end}

## Ecosystem

### Reddit r/rust
| Score | Title | Link |
|-------|-------|------|
| {score} | {title} | [link]({url}) |

### This Week in Rust
- Issue #{number} ({date}): highlights

## Official
| Date | Title | Summary |
|------|-------|---------|
| {date} | {title} | {summary} |

## Foundation
| Date | Title | Summary |
|------|-------|---------|
| {date} | {title} | {summary} |
```

---

## Validation

- Each source should have at least 1 result, otherwise mark "No updates"
- On fetch failure, retry once
- Report reason if a source fails

## Error Handling

| Error | Cause | Solution |
|-------|-------|----------|
| Agent file not found | Skills-only install | Use inline mode |
| Site timeout | Network issues | Retry once, then skip source |
| Empty results | Feed changed | Report it |

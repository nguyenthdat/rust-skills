# Measure

**Profile to find the slow spot, benchmark to prove the fix.** `criterion` for benchmarks; `samply` or `cargo flamegraph` for profiles.

```toml
[dev-dependencies]
criterion = "0.8"

[[bench]]
name = "dedup"
harness = false                 # criterion brings its own main

[profile.profiling]             # release code with file and line
inherits = "release"
debug = "line-tables-only"
strip = false
```

`cargo bench` uses the `bench` profile, which inherits `release`.

## Benchmark

`criterion` lives in the [criterion-rs](https://github.com/criterion-rs/criterion.rs) organisation.

```rust,crates
// src/lib.rs
use std::collections::HashSet;

pub fn dedup_scan(words: &[String]) -> Vec<&str> {
    let mut out: Vec<&str> = Vec::new();
    for word in words {
        if !out.contains(&word.as_str()) {
            out.push(word);
        }
    }
    out
}

pub fn dedup_set(words: &[String]) -> Vec<&str> {
    let mut seen = HashSet::with_capacity(words.len());
    words.iter().map(String::as_str).filter(|word| seen.insert(*word)).collect()
}
```

```rust,crates
// benches/dedup.rs
use std::hint::black_box;

use bench::{dedup_scan, dedup_set};
use criterion::{BenchmarkId, Criterion, Throughput, criterion_group, criterion_main};

fn dedup(c: &mut Criterion) {
    let mut group = c.benchmark_group("dedup");
    for size in [8_usize, 64, 1024] {
        let words: Vec<String> = (0..size).map(|n| format!("word-{}", n % (size / 2))).collect();
        group.throughput(Throughput::Elements(size as u64));
        group.bench_with_input(BenchmarkId::new("scan", size), &words, |b, words| {
            b.iter(|| dedup_scan(black_box(words)))
        });
        group.bench_with_input(BenchmarkId::new("set", size), &words, |b, words| {
            b.iter(|| dedup_set(black_box(words)))
        });
    }
    group.finish();
}

criterion_group!(benches, dedup);
criterion_main!(benches);
```

- `std::hint::black_box` on the input stops the compiler from computing the answer in advance. `iter` does it for the returned value.
- Prepare data outside `iter`. If each run consumes its input, use `iter_batched`.
- Use several sizes. Here the scan won at 8 items (53 ns against 300 ns) and lost at 1024 (612 µs against 28 µs).

Compare two versions:

```sh
cargo bench --bench dedup -- --save-baseline before
# change the code
cargo bench --bench dedup -- --baseline before
```

**Noise**: on a busy desktop the same code run twice came out 35% slower, and criterion reported a regression.
Close other programs, and repeat a comparison before you believe it. Do not gate CI on wall time from shared machines.

## Profile

| Tool | Use when |
|------|----------|
| `samply` | Default: timeline, call tree and flame graph in the Firefox Profiler. Linux, macOS, Windows |
| `cargo flamegraph` | You want one SVG file. Needs `perf` on Linux |

```sh
cargo build --profile profiling
samply record ./target/profiling/myapp
cargo flamegraph --profile profiling --bin myapp
```

- To profile a benchmark, build it with `cargo bench --no-run --profile profiling`, then run
  `samply record <binary> --bench --profile-time 5 scan/1024`. `--profile-time` skips the analysis.
- On Linux, `samply` needs `kernel.perf_event_paranoid` at 1 or lower.
- With `cargo flamegraph` on x86-64 Linux and Rust 1.90 or newer, add `-Clink-arg=-Wl,--no-rosegment` to `rustflags`, or stacks are wrong.
- In a flame graph the width is time on the CPU and the left-to-right order means nothing. Look for wide boxes.
- `samply` on Linux sees only time on the CPU, not time spent waiting.

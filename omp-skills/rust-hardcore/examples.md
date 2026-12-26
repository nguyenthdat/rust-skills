# Hardcore Examples

x86-64. Compiled, tested against the safe version, and measured on an i9-11900. Numbers are in `SKILL.md`.

## Safe Code, Vector Speed

Try this before intrinsics. `algebraic_*` lets the compiler reorder, so it can vectorize the sum.

```rust
#[target_feature(enable = "avx512f")]
fn dot(a: &[f32], b: &[f32]) -> f32 {
    a.iter().zip(b).fold(0.0, |sum: f32, (x, y)| sum.algebraic_add(x.algebraic_mul(*y)))
}
```

## Intrinsics with Run-Time Dispatch

```rust
use std::arch::x86_64::*;
use std::sync::LazyLock;

/// Portable version: the reference for tests and the fallback for other CPUs.
pub fn dot_scalar(a: &[f32], b: &[f32]) -> f32 {
    a.iter().zip(b).map(|(x, y)| x * y).sum()
}

type Dot = fn(&[f32], &[f32]) -> f32;

/// Picked once per process, from the CPU the program really runs on.
static DOT: LazyLock<Dot> = LazyLock::new(|| {
    if is_x86_feature_detected!("avx512f") {
        // SAFETY: AVX-512F was detected on this CPU.
        |a, b| unsafe { dot_avx512(a, b) }
    } else if is_x86_feature_detected!("avx2") && is_x86_feature_detected!("fma") {
        // SAFETY: AVX2 and FMA were detected on this CPU.
        |a, b| unsafe { dot_avx2(a, b) }
    } else {
        dot_scalar
    }
});

pub fn dot(a: &[f32], b: &[f32]) -> f32 {
    assert_eq!(a.len(), b.len());
    DOT(a, b)
}

/// Four accumulators hide the 4-cycle FMA latency, so both FMA ports stay busy.
#[target_feature(enable = "avx2,fma")]
fn dot_avx2(a: &[f32], b: &[f32]) -> f32 {
    let (blocks_a, tail_a) = a.as_chunks::<32>();
    let (blocks_b, tail_b) = b.as_chunks::<32>();
    let mut acc = [_mm256_setzero_ps(); 4];
    for (x, y) in blocks_a.iter().zip(blocks_b) {
        for (lane, sum) in acc.iter_mut().enumerate() {
            // SAFETY: lane < 4, so lane * 8 + 8 <= 32, the block length. loadu needs no alignment.
            let (vx, vy) = unsafe {
                (_mm256_loadu_ps(x.as_ptr().add(lane * 8)), _mm256_loadu_ps(y.as_ptr().add(lane * 8)))
            };
            *sum = _mm256_fmadd_ps(vx, vy, *sum);
        }
    }
    let sum = _mm256_add_ps(_mm256_add_ps(acc[0], acc[1]), _mm256_add_ps(acc[2], acc[3]));
    let mut lanes = [0.0_f32; 8];
    // SAFETY: `lanes` is 8 f32 wide.
    unsafe { _mm256_storeu_ps(lanes.as_mut_ptr(), sum) };
    lanes.iter().sum::<f32>() + dot_scalar(tail_a, tail_b)
}

/// The tail is one masked load instead of a scalar loop.
#[target_feature(enable = "avx512f")]
fn dot_avx512(a: &[f32], b: &[f32]) -> f32 {
    let (blocks_a, tail_a) = a.as_chunks::<64>();
    let (blocks_b, tail_b) = b.as_chunks::<64>();
    let mut acc = [_mm512_setzero_ps(); 4];
    for (x, y) in blocks_a.iter().zip(blocks_b) {
        for (lane, sum) in acc.iter_mut().enumerate() {
            // SAFETY: lane < 4, so lane * 16 + 16 <= 64, the block length.
            let (vx, vy) = unsafe {
                (_mm512_loadu_ps(x.as_ptr().add(lane * 16)), _mm512_loadu_ps(y.as_ptr().add(lane * 16)))
            };
            *sum = _mm512_fmadd_ps(vx, vy, *sum);
        }
    }
    for (x, y) in tail_a.chunks(16).zip(tail_b.chunks(16)) {
        let n = x.len().min(y.len());
        let mask = ((1_u32 << n) - 1) as __mmask16;
        // SAFETY: the mask covers only the first n lanes, and masked-off lanes are not read.
        let (vx, vy) = unsafe { (_mm512_maskz_loadu_ps(mask, x.as_ptr()), _mm512_maskz_loadu_ps(mask, y.as_ptr())) };
        acc[0] = _mm512_fmadd_ps(vx, vy, acc[0]);
    }
    _mm512_reduce_add_ps(_mm512_add_ps(_mm512_add_ps(acc[0], acc[1]), _mm512_add_ps(acc[2], acc[3])))
}
```

## Assembly: One Carry Chain

```rust
/// 256-bit add with one carry chain.
#[inline]
pub fn add_256(a: [u64; 4], b: [u64; 4]) -> ([u64; 4], bool) {
    let [mut r0, mut r1, mut r2, mut r3] = a;
    let carry: u8;
    // SAFETY: only registers are touched. Flags change, so `preserves_flags` is not claimed.
    unsafe {
        std::arch::asm!(
            "add {r0}, {b0}",
            "adc {r1}, {b1}",
            "adc {r2}, {b2}",
            "adc {r3}, {b3}",
            "setc {carry}",
            r0 = inout(reg) r0, r1 = inout(reg) r1, r2 = inout(reg) r2, r3 = inout(reg) r3,
            b0 = in(reg) b[0], b1 = in(reg) b[1], b2 = in(reg) b[2], b3 = in(reg) b[3],
            carry = out(reg_byte) carry,
            options(pure, nomem, nostack),
        );
    }
    ([r0, r1, r2, r3], carry != 0)
}

/// Safe reference for `add_256`.
pub fn add_256_safe(a: [u64; 4], b: [u64; 4]) -> ([u64; 4], bool) {
    let mut out = [0; 4];
    let mut carry = false;
    for i in 0..4 {
        (out[i], carry) = a[i].carrying_add(b[i], carry);
    }
    (out, carry)
}
```

## Prefetch Ahead

The distance (16 here) depends on memory latency and on the work per step. Try 4 to 64.

```rust
use std::arch::x86_64::{_MM_HINT_T0, _mm_prefetch};

pub fn visit(values: &[u64], order: &[u32], mut work: impl FnMut(u64)) {
    for (step, &index) in order.iter().enumerate() {
        if let Some(&ahead) = order.get(step + 16) {
            // SAFETY: SSE is part of every x86-64 CPU, and a prefetch never faults.
            unsafe { _mm_prefetch::<_MM_HINT_T0>(values.as_ptr().wrapping_add(ahead as usize).cast()) };
        }
        work(values[index as usize]);
    }
}
```

## Own Cache Line per Thread

```rust
use std::sync::atomic::AtomicU64;

/// 128, not 64: Intel prefetches lines in pairs, and Apple CPUs have 128-byte lines.
#[repr(align(128))]
pub struct PerThread(pub AtomicU64);
```

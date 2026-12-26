---
name: rust-hardcore
description: "Rust tuned to the limit of one machine with unsafe, SIMD and assembly. Load ONLY when the user says the word \"hardcore\", or asks to optimize for a specific machine, CPU or GPU (\"optimize for this CPU\", \"tối ưu theo máy này / CPU này / GPU này\"). Do NOT load for a plain performance, speed, SIMD or unsafe request that names no hardware."
disable-model-invocation: true
---

# Hardcore Performance

Portability and simplicity are traded for speed on one known machine. Correctness is not.

## 1. Know the Hardware

Look first, never assume. Write what you find into the report.

| What | Linux | macOS |
|------|-------|-------|
| CPU model, features, caches | `lscpu`, `lscpu -C` | `sysctl machdep.cpu hw` |
| What Rust sees | `rustc --print cfg -C target-cpu=native` | same |
| GPU | `nvidia-smi`, `vulkaninfo --summary`, `lspci` | `system_profiler SPDisplaysDataType` |

Then look up that CPU's ports, latencies and vector width (uops.info, vendor guide). Fast instructions on one CPU can be
slow on another.

## 2. The Loop

1. Benchmark the hot path on that machine, pinned to a core (`taskset -c 2`), with real data sizes.
2. Fix algorithm, layout and allocation first: `../../skills/design-performance/SKILL.md`.
3. Change one thing. Read the assembly (`cargo asm`, `objdump -d`, `llvm-mca`).
4. Measure again. **Not faster means revert**, above all when it is `unsafe`.

## 3. The Ladder

Take the first step that reaches the target. Each step down costs more safety.

| Step | Tool |
|------|------|
| 1. Build for the machine | `-C target-cpu=native`, `lto = "fat"`, `codegen-units = 1`, `panic = "abort"`, then PGO |
| 2. Let the compiler vectorize | `as_chunks`, `algebraic_add` / `algebraic_mul` (1.98), `#[target_feature]` |
| 3. Intrinsics | `std::arch`, picked at run time with `is_x86_feature_detected!` |
| 4. `asm!` | Only what the compiler cannot express or keeps getting wrong: carry chains, special instructions |

A `target-cpu=native` binary can crash on another CPU. Ship run-time dispatch if it leaves this machine.

## 4. Unsafe Moves

| Move | Pays when | You must prove |
|------|-----------|----------------|
| Several SIMD accumulators | A reduction waits on instruction latency | Every load stays in its block |
| Masked tail (AVX-512, SVE) | Many short inputs | The mask covers only valid lanes |
| `_mm_prefetch` some steps ahead | Random access to data larger than L3, addresses known early | Nothing: it is only a hint. Tune the distance |
| `spare_capacity_mut` + `set_len` | A large buffer is overwritten at once | Every element is written before `set_len` |
| `get_unchecked` | The bounds check shows up in the profile | One check covers the whole batch |
| `asm!` with `options(pure, nomem, nostack)` | Carry or flag tricks | Each option is true. Wrong options are undefined behavior |

Two moves that need no `unsafe`: `#[repr(align(128))]` on data written by different threads, and splitting work into
blocks that fit L1 or L2.

## 5. Measured, Not Believed

One run on an i9-11900 (Rocket Lake), Rust 1.100. Code in `examples.md`. Measure again on your machine.

| Case | Before | After | |
|------|--------|-------|-|
| `f32` dot product, 4096 values: plain `sum()` → AVX-512 intrinsics | 3183 ns | 110 ns | 29x |
| Same, safe `algebraic_*` body with `#[target_feature]` | 3183 ns | 108 ns | As fast as intrinsics |
| 256-bit add, 1000 times: `carrying_add` → `asm!` | 1464 ns | 1034 ns | 1.4x |
| 1M random lookups in 128 MiB with work between: + prefetch | 20.3 ms | 8.5 ms | 2.4x |
| Two threads, two counters: same cache line → own line | 34 ms | 8.3 ms | 4x |
| 4096 lookups: indexing → checked once + `get_unchecked` | 1426 ns | 1622 ns | **Slower** |
| 65536 squares: `collect()` → `spare_capacity_mut` | 13.3 µs | 13.1 µs | **No gain** |

SIMD and `algebraic_*` add floats in another order, so the last digits change. Ask if results must match bit for bit.

## 6. GPU

1. Read the real limits: with `wgpu`, `adapter.get_info()`, `adapter.limits()` and `adapter.features()` (subgroups, `SHADER_F16`).
2. Time on the GPU (`TIMESTAMP_QUERY`), and time the copies separately. Small jobs often lose to the CPU on copies alone.
3. Tune workgroup size, subgroup operations and memory layout to those limits. Check the vendor's guide.

| Crate | Use for |
|-------|---------|
| `cubecl` | Kernels in Rust for CUDA, HIP, Metal, Vulkan, WebGPU |
| `wgpu` | Portable compute shaders |
| `cudarc` | NVIDIA only, close to CUDA |

## 7. Keep It Correct

- Keep the simple safe version as the fallback and as the reference in tests.
- Compare both on random inputs, all short lengths (0 to 300) and extreme values.
- `// SAFETY:` on every block, then audit and fuzz: `../../skills/unsafe-checker/fuzzing-and-audit.md`. Miri does not run
  `asm!` and lacks many intrinsics, so point it at the fallback.
- Report: hardware, before, after, and the moves that were tried and dropped.

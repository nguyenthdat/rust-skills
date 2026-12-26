---
name: domain-kernel
description: "Use when writing code that runs inside the kernel: Linux modules and drivers, eBPF programs, Windows drivers. Keywords: kernel module, kernel driver, Rust for Linux, KVec, GFP_KERNEL, Kbuild, eBPF, aya, bpf-linker, XDP, kprobe, tracepoint, windows-drivers-rs, WDK, KMDF, UMDF, WDM"
disable-model-invocation: true
---

# Kernel Development

> **Layer 3: Domain Constraints**. User-space code that calls the system: `domain-linux`, `domain-windows`.

**Default on Linux: eBPF with `aya`. Write a module only when eBPF cannot do the job.**

| Job | Use |
|-----|-----|
| Observe, count, filter packets, enforce a policy (LSM) | eBPF: the verifier checks the program before it runs |
| Drive hardware, add a filesystem or a `/dev` node | Linux module, with the kernel's own `kernel` crate |
| Windows driver | `wdk`, `wdk-sys` ([windows-drivers-rs](https://github.com/microsoft/windows-drivers-rs)). Early stage, not yet recommended for production (its README) |

## Rules

- `no_std`: a Linux module has `core` and the `kernel` crate.
- Every allocation can fail: `KBox::new(x, GFP_KERNEL)?`, `KVec::push(x, GFP_KERNEL)?`.
- Never sleep while a spinlock is held or in an interrupt handler: no `Mutex`, and `GFP_ATOMIC` instead of `GFP_KERNEL`.
- Never panic: a Rust panic is a kernel `BUG`. No `unwrap`, no unchecked index; return `Result` with an error code.
- A driver uses safe abstractions, never `bindings::`. Write a missing one as its own layer, with `// SAFETY:` on each `unsafe`.
- Data from user space is hostile: check its size before you allocate.
- Load and test only in a VM (QEMU). Unit tests run with KUnit.

## Linux Module

The API changes between releases: read [rust.docs.kernel.org](https://rust.docs.kernel.org) for yours. For 7.3:

```rust
// SPDX-License-Identifier: GPL-2.0
//! Greeting device.

use kernel::{
    fs::{File, Kiocb},
    iov::IovIterDest,
    miscdevice::{MiscDevice, MiscDeviceOptions, MiscDeviceRegistration},
    prelude::*,
};

module! {
    type: HelloModule,
    name: "hello",
    authors: ["Example Author"],
    description: "Greeting device",
    license: "GPL",
}

/// Dropped on unload, which removes the device.
#[pin_data]
struct HelloModule {
    #[pin]
    _device: MiscDeviceRegistration<Hello>,
}

impl kernel::InPlaceModule for HelloModule {
    fn init(_module: &'static ThisModule) -> impl PinInit<Self, Error> {
        try_pin_init!(Self {
            _device <- MiscDeviceRegistration::register(MiscDeviceOptions { name: c"hello" }),
        })
    }
}

struct Hello {
    text: KVec<u8>,
}

#[vtable]
impl MiscDevice for Hello {
    type Ptr = KBox<Self>;

    fn open(_file: &File, _device: &MiscDeviceRegistration<Self>) -> Result<Self::Ptr> {
        let mut text = KVec::new();
        text.extend_from_slice(b"hello\n", GFP_KERNEL)?;
        Ok(KBox::new(Hello { text }, GFP_KERNEL)?)
    }

    fn read_iter(mut io: Kiocb<'_, Self::Ptr>, to: &mut IovIterDest<'_>) -> Result<usize> {
        let hello = io.file();
        to.simple_read_from_buffer(io.ki_pos_mut(), &hello.text)
    }
}
```

`Makefile`: `obj-m := hello.o`. Build: `make -C /lib/modules/$(uname -r)/build M=$PWD LLVM=1`.
It needs `CONFIG_RUST=y` and exactly the `rustc` build that compiled the kernel; `LLVM=1` is for a kernel built with Clang.

## eBPF

Start from [aya-template](https://github.com/aya-rs/aya-template). The kernel side needs nightly, `bpf-linker` and `-Z build-std=core`.

```rust,crates
#![no_std]
#![no_main]

use aya_ebpf::{
    helpers::bpf_get_current_uid_gid,
    macros::{map, tracepoint},
    maps::PerCpuHashMap,
    programs::TracePointContext,
};

/// Programs started, per user id.
#[map]
static EXECS: PerCpuHashMap<u32, u64> = PerCpuHashMap::with_max_entries(1024, 0);

#[tracepoint(category = "syscalls", name = "sys_enter_execve")]
pub fn count_execs(_ctx: TracePointContext) -> u32 {
    let uid = bpf_get_current_uid_gid() as u32;
    match EXECS.get_ptr_mut(&uid) {
        // SAFETY: a successful lookup gives a live `u64` that belongs to this CPU.
        Some(count) => unsafe { *count += 1 },
        // A full map loses this count.
        None => _ = EXECS.insert(&uid, &1, 0),
    }
    0
}

#[panic_handler]
fn panic(_info: &core::panic::PanicInfo) -> ! {
    loop {}
}
```

User space: `aya::Ebpf::load`, then `load()` and `attach("syscalls", "sys_enter_execve")` on the `TracePoint`, then sum the
per-CPU values. The BPF stack can be only 512 bytes: keep data in maps.

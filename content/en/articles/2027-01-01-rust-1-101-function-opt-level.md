---
title: "Rust 1.101 optimize attribute: per-function speed and size, measured"
keyword: Rust 1.101 optimize attribute
slug: rust-1-101-function-opt-level
date: 2027-01-01
level: Beginner
description: "We measured Rust 1.101's optimize attribute on x86_64 and wasm. Adding size shrank wasm 1208→797 bytes. When speed stays low, and why to add inline(never)."
category: devtools
tags: [rust, webassembly, compiler, benchmarking]
stack: [Rust 1.101.0, wasm32-unknown-unknown, Node.js 22.24.0, LLVM 18.1.3, Ubuntu]
sources:
  - https://blog.rust-lang.org/2026/12/24/Rust-1.101.0/
  - https://rust-lang.github.io/rfcs/2412-optimize-attr.html
  - https://doc.rust-lang.org/reference/attributes/codegen.html
  - https://news.ycombinator.com/item?id=51037898
verify_dir: runs/2027-01-01/verify/rust-1-101-function-opt-level
source_sha: 0dfa13a55bf1
---

> **Key points**
> - You can now choose the optimization strategy per function instead of for the whole program.
> - On our four functions, keeping the whole build speed-first and adding size-first to all four shrank the WebAssembly file from **1208 bytes to 797 bytes** (-34%).
> - If you want to make the files you ship smaller, you can try it by adding one line before a function.

## Overview: what the Rust 1.101 optimize attribute changes

Rust 1.101.0 was released on December 24, 2026, and the optimize attribute (such as `#[optimize(speed)]`) became stable. Up to 1.100.1 it was experimental. Our environment also defaulted to 1.100.1, so we updated before trying it.

A {{compiler|Software that turns code written by people into a form a computer can run}} has a step called "optimization". It replaces code with faster or shorter code that gives the same result.

In Rust, you set how it optimizes with `-C opt-level`. `3` favors speed, while `s` and `z` favor small size. The setting applies to the whole {{crate|The unit Rust builds. One library or one executable}}, so you could not give a different strategy to just one function.

Writing the optimize attribute on the line before a function changes the strategy for that function only. According to the [release notes](https://blog.rust-lang.org/2026/12/24/Rust-1.101.0/), it is only a hint and has no effect with `-C opt-level=0`. The background is in [RFC 2412](https://rust-lang.github.io/rfcs/2412-optimize-attr.html). A [Hacker News thread](https://news.ycombinator.com/item?id=51037898) has 196 points, but that is a reaction to 1.101 as a whole.

## How it works: only the marks passed to LLVM change

![How the optimize attribute becomes LLVM function attributes and affects speed and size](fig:how-it-works)

Rust leaves the second half of compilation to {{LLVM|A foundation shared by many languages that handles optimization and machine code generation. Rust uses it too}}. In its intermediate form (LLVM IR), each function carries marks such as "make it small (optsize)".

Looking at the actual output with `--emit=llvm-ir`, the marks changed like this.

| How it is written | LLVM marks on the function |
|---|---|
| `-C opt-level=3`, no attribute | `noinline` |
| `-C opt-level=z`, no attribute | `minsize, noinline, optsize` |
| `-C opt-level=s/z` + `#[optimize(speed)]` | `noinline` (same as `-C opt-level=3`) |
| `#[optimize(size)]` | `minsize, noinline, optsize` (same under `-C opt-level=3/s/z`) |
| `#[optimize(none)]` | `noinline, optnone` |

`speed` removes the size marks and `size` adds them. `noinline` appears in every row because we added `#[inline(never)]`, explained next.

### Where we stumbled: inlining erases the attribute

When {{inlining|An optimization that copies the body of a small function straight into its caller, removing the cost of the call}} happens, the function melts into its caller and the caller's strategy applies.

When a function marked `#[optimize(size)]` was inlined under `-C opt-level=3`, the caller still had 38 {{SIMD|Instructions that process several pieces of data at once. Fast, but the instructions are large}} instructions, the same as with no attribute. Only `#[optimize(none)]` survives, because it comes with `noinline`.

![Comparison of the attribute being erased and surviving when combined with inline(never)](fig:before-after)

Add `#[inline(never)]` to the functions where you want it to take effect. This is also treated as a hint, but on our four functions they always remained as separate functions. All measurements below use this form.

## Hands-on: measuring speed and size of four functions

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS / CPU | Linux 6.18.44 x86_64, 4-core virtual machine |
| Rust | rustc 1.101.0 (4fe83d837 2026-12-22) / cargo 1.101.0 |
| Extra target | `wasm32-unknown-unknown` (for {{WebAssembly|A small, fast executable format that runs in browsers and elsewhere. Rust can produce it}}) |
| Runtime | Node.js v22.24.0 (to run wasm) |
| Inspection tools | GNU objdump, llvm-objdump from LLVM 18.1.3 |

### Steps

1. Update Rust to 1.101. It worked if `rustc -V` shows `1.101.0` or later.

```bash
rustup update stable
```

2. Create an empty folder and put this minimal example in it. The four functions have the same body; only the attributes differ.

```{ .rust title="optimize_demo.rs" }
#[inline(never)]
#[no_mangle]
pub fn sum_plain(v: &[u32]) -> u64 {
    // Identical bodies would be merged into one and could not be compared, so only the constant differs
    v.iter().map(|&x| x as u64 * x as u64).sum::<u64>() + 1
}

#[optimize(speed)] // Favor speed for this function only, even if the whole crate is -Os/-Oz
#[inline(never)]
#[no_mangle]
pub fn sum_fast(v: &[u32]) -> u64 {
    v.iter().map(|&x| x as u64 * x as u64).sum::<u64>() + 2
}

#[optimize(size)] // Favor size for this function only, even if the whole crate is -O3
#[inline(never)]
#[no_mangle]
pub fn sum_small(v: &[u32]) -> u64 {
    v.iter().map(|&x| x as u64 * x as u64).sum::<u64>() + 3
}

#[optimize(none)] // Almost no optimization. noinline is added as well
#[inline(never)]
#[no_mangle]
pub fn sum_none(v: &[u32]) -> u64 {
    v.iter().map(|&x| x as u64 * x as u64).sum::<u64>() + 4
}

fn main() {
    let v: Vec<u32> = (0..1000).collect();
    println!("{} {} {} {}", sum_plain(&v), sum_fast(&v), sum_small(&v), sum_none(&v));
}
```

`#[no_mangle]` keeps the function name as is, so we can look inside it later.

3. Build with speed first. If you get an error, the update in step 1 did not happen.

```bash
rustc --edition 2021 -C opt-level=3 -C codegen-units=1 optimize_demo.rs -o demo3
```

To keep results from changing between builds, {{codegen-units|How many units the code is split into when turned into machine code. Setting it to 1 gives the same result every time, which makes comparison easier}} is set to 1.

4. {{Disassemble|To turn machine code back into human-readable instruction names}} and count the SIMD instructions (those that use `xmm`). It worked if `sum_small` gives `0`, and `15` when you change it to `sum_plain`.

```bash
objdump -d --disassemble=sum_small demo3 | grep -c xmm
```

5. Also build with size first.

```bash
rustc --edition 2021 -C opt-level=z -C codegen-units=1 optimize_demo.rs -o demoz
```

6. Count `sum_fast`, which is marked speed-first, the same way. We got `0`: even with speed requested, it did not use SIMD.

```bash
objdump -d --disassemble=sum_fast demoz | grep -c xmm
```

7. We also measure on wasm, so add the {{target|Which CPU or runtime the machine code is made for. In Rust you can add targets later}}. It worked if it appears in `rustup target list --installed`.

```bash
rustup target add wasm32-unknown-unknown
```

8. Put the two files used for measurement (in the collapsed section below) in the same folder and build the wasm. It worked if `ls -l out.wasm` shows about 1208. For the version with attributes, append `--cfg attr_size`.

```bash
rustc --edition 2021 -C opt-level=3 -C codegen-units=1 -C debuginfo=0 -C panic=abort --target wasm32-unknown-unknown --crate-type cdylib -C target-feature=+simd128 --cfg force_noinline wasm_lib.rs -o out.wasm
```

`-C panic=abort` stops without cleanup on a crash, which removes all the cleanup code. `-C debuginfo=0` leaves out debug information. Both affect file size, so keep them the same when comparing.

<details>
<summary>Full text of wasm_lib.rs and kernels.rs</summary>

```{ .rust title="wasm_lib.rs" }
#![no_std]
use core::panic::PanicInfo;

#[panic_handler]
fn ph(_: &PanicInfo) -> ! {
    loop {}
}

include!("kernels.rs");

static mut BUF: [u8; 262144] = [0; 262144];

#[no_mangle]
pub extern "C" fn buf_ptr() -> *mut u8 {
    core::ptr::addr_of_mut!(BUF) as *mut u8
}
```

```{ .rust title="kernels.rs" }
// The four measured kernels. Switch the attribute with --cfg attr_speed / attr_size / attr_none.
// Passing no attr_* means "no attribute".

// (1) Vectorizes easily: sum of squares of a u32 array
#[cfg_attr(force_noinline, inline(never))]
#[cfg_attr(attr_speed, optimize(speed))]
#[cfg_attr(attr_size, optimize(size))]
#[cfg_attr(attr_none, optimize(none))]
#[no_mangle]
pub unsafe extern "C" fn k_sum_squares(p: *const u32, n: usize) -> u64 {
    let mut acc: u64 = 0;
    let mut i = 0usize;
    while i < n {
        let v = *p.add(i) as u64;
        acc = acc.wrapping_add(v.wrapping_mul(v));
        i += 1;
    }
    acc
}

// (2) Vectorizes easily: rewriting an array
#[cfg_attr(force_noinline, inline(never))]
#[cfg_attr(attr_speed, optimize(speed))]
#[cfg_attr(attr_size, optimize(size))]
#[cfg_attr(attr_none, optimize(none))]
#[no_mangle]
pub unsafe extern "C" fn k_scale(p: *mut i32, n: usize) {
    let mut i = 0usize;
    while i < n {
        let v = *p.add(i);
        *p.add(i) = v.wrapping_mul(3).wrapping_add(7);
        i += 1;
    }
}

// (3) Does not vectorize: depends on the previous value (LCG)
#[cfg_attr(force_noinline, inline(never))]
#[cfg_attr(attr_speed, optimize(speed))]
#[cfg_attr(attr_size, optimize(size))]
#[cfg_attr(attr_none, optimize(none))]
#[no_mangle]
pub unsafe extern "C" fn k_lcg(seed: u32, n: usize) -> u32 {
    let mut x = seed;
    let mut i = 0usize;
    while i < n {
        x = x.wrapping_mul(1664525).wrapping_add(1013904223);
        x ^= x >> 13;
        i += 1;
    }
    x
}

// (4) Does not vectorize: branch-heavy byte processing (counts words, digits, symbols)
#[cfg_attr(force_noinline, inline(never))]
#[cfg_attr(attr_speed, optimize(speed))]
#[cfg_attr(attr_size, optimize(size))]
#[cfg_attr(attr_none, optimize(none))]
#[no_mangle]
pub unsafe extern "C" fn k_classify(p: *const u8, n: usize) -> u32 {
    let mut words: u32 = 0;
    let mut digits: u32 = 0;
    let mut punct: u32 = 0;
    let mut in_word = false;
    let mut i = 0usize;
    while i < n {
        let c = *p.add(i);
        if (c >= b'a' && c <= b'z') || (c >= b'A' && c <= b'Z') {
            if !in_word {
                words = words.wrapping_add(1);
                in_word = true;
            }
        } else if c >= b'0' && c <= b'9' {
            digits = digits.wrapping_add(1);
            in_word = false;
        } else if c == b' ' || c == b'\n' || c == b'\t' {
            in_word = false;
        } else {
            punct = punct.wrapping_add(1);
            if c == b'"' || c == b'\\' {
                punct = punct.wrapping_add(1);
            }
            in_word = false;
        }
        i += 1;
    }
    words
        .wrapping_mul(1000003)
        .wrapping_add(digits.wrapping_mul(10007))
        .wrapping_add(punct)
}
```

</details>

9. Check whether the wasm contains SIMD instructions. Lines with `i64x2` and the like mean SIMD is in effect.

```bash
llvm-objdump -d out.wasm | grep -E 'i64x2|i32x4|v128' | head
```

### Results

This is the output of the minimal example (命令 means instructions; each line shows SIMD instruction count / total instruction count). Among the functions with an attribute, the `size` and `none` ones lose SIMD.

```text
### -C opt-level=z
sum_plain: SIMD(xmm)命令 0 / 全命令 15
sum_fast:  SIMD(xmm)命令 0 / 全命令 15
sum_small: SIMD(xmm)命令 0 / 全命令 15
sum_none:  SIMD(xmm)命令 0 / 全命令 11
### -C opt-level=3
sum_plain: SIMD(xmm)命令 15 / 全命令 44
sum_fast:  SIMD(xmm)命令 15 / 全命令 44
sum_small: SIMD(xmm)命令 0 / 全命令 15
sum_none:  SIMD(xmm)命令 0 / 全命令 11
```

With `-C opt-level=z`, even `sum_fast` with speed added does not use SIMD. This surprised us.

Next is the main measurement. This is what we measured.

- Four functions: sum_squares (sum of squares), scale (rewriting an array), lcg (a calculation that depends on the previous value) and classify (branch-heavy byte processing).
- Conditions were 3 `opt-level` values × 4 attribute variants, on both x86_64 and wasm.
- For speed, we ran each 10 times in rotating order and report the {{median|The middle value when sorted. It is less affected by an occasional slow run}} and the minimum to maximum.

We also fixed the rule for judging. On this virtual machine, other processes can double the maximum. So we called it "a difference" only when the minimums were at least 10% apart and the instruction sequences also differed.

Excerpt for x86_64 (milliseconds, median [min to max]; bytes are the function body).

| Function | Setting | Time | Size |
|---|---|---|---|
| sum_squares | `-O3`, no attribute | 1.83 [1.77–3.52] | 131B (SIMD 15) |
| sum_squares | `-Os` + speed | 4.07 [3.81–6.08] | 35B (SIMD 0) |
| classify | `-Os`, no attribute | 9.30 [8.91–10.90] | 154B |
| classify | `-Os` + speed | 7.55 [7.46–9.45] | 173B |
| classify | `-O3`, no attribute | 7.54 [7.47–9.24] | 173B |

For classify, `speed` returned to the same speed and instruction sequence as `-O3`, but it did not for sum_squares and scale, which get faster with SIMD. The LLVM marks are the same as `-O3`, yet no SIMD instructions come out. We could not confirm the reason in the official documentation.

`size` shrinks things well: sum_squares 131B→25B, lcg 153B→30B. Only functions where SIMD helps get slower: scale (118B, 13 SIMD instructions) went from 0.94 to 4.14ms at 25B. lcg became 1/5 the size with the same speed.

The trend was the same on wasm32 (the build in step 8). Keeping `-O3` and adding `size` to the four functions took the file from 1208B to 797B (-34%), the same size as building everything with `-Oz`. On wasm, `#[optimize(none)]` slowed scale from 1.97 to 12.79ms. Without simd128 it was 1229B→790B.

We also stumbled once. Calling a pure function 200 times with the same arguments let LLVM merge them into one call, and the first measurement was 0.01ms. We measured again with input that changes each time. The whole x86_64 executable is 4.64MB, so a difference of a few hundred bytes does not show (we also compare distribution sizes in [Bun 1.5 measured: bun compile cuts Express startup to about 1/4](/articles/bun-1-5-compile-aot-benchmark)).

## Summary

- `#[optimize]` became stable in Rust 1.101. All you need is one line before a function, plus `#[inline(never)]`.
- On the four functions we measured, "`-O3` for the whole build, `size` on functions to shrink" worked well, while the reverse, `speed`, did not bring speed back for functions where SIMD helps.
- Start by counting, with `objdump` or `llvm-objdump`, whether the function you want to shrink has SIMD instructions.

### Where to apply it

It helps most when you ship wasm. With the whole build on `-Oz`, classify also got slower on x86_64 (7.54→8.81ms), in addition to sum_squares and scale. Only lcg showed no difference, at 3.23→3.20ms. If you keep `-O3` and add `size` (797B with the four functions), functions without it stay speed-first, so one possible approach is to add it only to functions that are not heavy, such as error handling and initialization (untested). A few dozen bytes per function also seems likely to matter for embedded and {{no_std|Writing code without the standard library. Used for embedded work and small wasm}} command-line tools (untested). The choice between building everything fast or small becomes an allocation per function.

## References

- [Announcing Rust 1.101.0](https://blog.rust-lang.org/2026/12/24/Rust-1.101.0/)
- [RFC 2412: optimize attribute](https://rust-lang.github.io/rfcs/2412-optimize-attr.html)
- [The Rust Reference - Code generation attributes](https://doc.rust-lang.org/reference/attributes/codegen.html)
- [Hacker News thread on Rust 1.101](https://news.ycombinator.com/item?id=51037898)

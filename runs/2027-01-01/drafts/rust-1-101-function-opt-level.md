---
title: Rust 1.101 の optimize 属性を実測 関数ごとに最適化を選ぶ
keyword: Rust 1.101 optimize 属性
slug: rust-1-101-function-opt-level
date: 2027-01-01
level: 初級
description: Rust 1.101 で安定版に入った optimize 属性を、x86_64 と WebAssembly の4関数で実測しました。size を足すと wasm は 1208→797 バイト。速さが戻らない場合と、必要な #[inline(never)] も載せます。
category: devtools
tags: [rust, webassembly, コンパイラ, 性能測定]
stack: [Rust 1.101.0, wasm32-unknown-unknown, Node.js 22.24.0, LLVM 18.1.3, Ubuntu]
sources:
  - https://blog.rust-lang.org/2026/12/24/Rust-1.101.0/
  - https://rust-lang.github.io/rfcs/2412-optimize-attr.html
  - https://doc.rust-lang.org/reference/attributes/codegen.html
  - https://news.ycombinator.com/item?id=51037898
verify_dir: runs/2027-01-01/verify/rust-1-101-function-opt-level
---

> **この記事のポイント**
> - 最適化の方針を、プログラム全体ではなく関数ごとに選べるようになりました。
> - 手元の4関数では、全体を速度優先のままにして4関数に小ささ優先を足すと、WebAssembly のファイルが **1208 バイトから 797 バイト**（-34%）になりました。
> - 配布するファイルを小さくしたい人が、関数の前に1行足して試せます。

## 解説：Rust 1.101 の optimize 属性で何が変わったか

Rust 1.101.0 が 2026 年 12 月 24 日に公開され、optimize 属性（`#[optimize(speed)]` など）が安定版に入りました。1.100.1 までは実験扱いでした。筆者の環境も既定が 1.100.1 で、更新してから試しています。

{{コンパイラ|人が書いたコードを、コンピューターが実行できる形に変換するソフト}}には「最適化」という工程があります。同じ結果になる、より速い書き方・短い書き方に置き換える作業です。

Rust では強さを `-C opt-level` で指定します。`3` は速さ優先、`s` と `z` は小ささ優先です。この指定は{{クレート|Rust のビルドの単位。1つのライブラリや1つの実行ファイルにあたる}}全体にかかり、「この関数だけ別方針」ができませんでした。

optimize 属性は、関数の前に1行書くと、その関数だけ方針を変えます。[リリースノート](https://blog.rust-lang.org/2026/12/24/Rust-1.101.0/)によると、あくまでヒントで、`-C opt-level=0` では効きません。経緯は [RFC 2412](https://rust-lang.github.io/rfcs/2412-optimize-attr.html) にあります。[Hacker News のスレッド](https://news.ycombinator.com/item?id=51037898)は 196 ポイント付いていますが、1.101 全体への反応です。

## 技術のしくみ：LLVM に渡る印が増えるだけ

![optimize 属性が LLVM の関数属性に変わり、速さと大きさに効くまでの流れ](fig:how-it-works)

Rust は変換の後半を {{LLVM|多くの言語が共用する、最適化と機械語生成を担う基盤。Rust もこれを使う}} に任せます。その途中の形（LLVM IR）では、関数ごとに「小さく作れ（optsize）」などの印が付きます。

`--emit=llvm-ir` で実物を見ると、印はこう変わりました。

| 書き方 | 関数に付く LLVM の印 |
|---|---|
| `-C opt-level=3`、属性なし | `noinline` |
| `-C opt-level=z`、属性なし | `minsize, noinline, optsize` |
| `-C opt-level=s/z` + `#[optimize(speed)]` | `noinline`（`-C opt-level=3` と同じ） |
| `#[optimize(size)]` | `minsize, noinline, optsize`（`-C opt-level=3/s/z` のいずれでも同じ） |
| `#[optimize(none)]` | `noinline, optnone` |

`speed` は小ささの印を外し、`size` は付けます。`noinline` が全行にあるのは、後で説明する `#[inline(never)]` を付けたためです。

### つまずいた点：インライン展開されると属性が消える

{{インライン展開|小さな関数の中身を、呼び出し元にそのまま埋め込む最適化。呼び出しの手間が消える}}が起きると、関数は呼び出し元に溶け、呼び出し元の方針が適用されます。

`-C opt-level=3` で `#[optimize(size)]` を付けた関数を展開させると、呼び出し元の {{SIMD|1つの命令で複数のデータをまとめて計算する命令。速いが命令は大きい}} 命令は 38 個のままで、属性なしと同じでした。`#[optimize(none)]` だけは `noinline` が伴うので残ります。

![属性が消える場合と、inline(never) を併用して残る場合の比較](fig:before-after)

効かせたい関数には `#[inline(never)]` を併用します。これもヒント扱いですが、手元の4関数では必ず独立した関数として残りました。以降の計測はこの形です。

## 実践：4つの関数で速さと大きさを測る

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS / CPU | Linux 6.18.44 x86_64、4コアの仮想マシン |
| Rust | rustc 1.101.0 (4fe83d837 2026-12-22) / cargo 1.101.0 |
| 追加のターゲット | `wasm32-unknown-unknown`（{{WebAssembly|ブラウザなどで動く、小さく速い実行形式。Rust から出力できる}} 用） |
| 実行環境 | Node.js v22.24.0（wasm の実行） |
| 調べる道具 | GNU objdump、LLVM 18.1.3 の llvm-objdump |

### 手順

1. Rust を 1.101 にします。`rustc -V` が `1.101.0` 以降なら成功です。

```bash
rustup update stable
```

2. 空のフォルダーを作り、そこに最小例を置きます。中身が同じ4つの関数で、属性だけが違います。

```{ .rust title="optimize_demo.rs" }
#[inline(never)]
#[no_mangle]
pub fn sum_plain(v: &[u32]) -> u64 {
    // 中身が完全に同じだと4つが1つにまとめられて比べられないので、定数だけ変えてある
    v.iter().map(|&x| x as u64 * x as u64).sum::<u64>() + 1
}

#[optimize(speed)] // 全体が -Os/-Oz でも、この関数だけ速度優先にする
#[inline(never)]
#[no_mangle]
pub fn sum_fast(v: &[u32]) -> u64 {
    v.iter().map(|&x| x as u64 * x as u64).sum::<u64>() + 2
}

#[optimize(size)] // 全体が -O3 でも、この関数だけ小ささ優先にする
#[inline(never)]
#[no_mangle]
pub fn sum_small(v: &[u32]) -> u64 {
    v.iter().map(|&x| x as u64 * x as u64).sum::<u64>() + 3
}

#[optimize(none)] // 最適化をほぼ行わない。noinline も同時に付く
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

`#[no_mangle]` は関数名をそのまま残す指定で、後で中身を見るために使います。

3. 速さ優先でビルドします。エラーなら手順1の更新ができていません。

```bash
rustc --edition 2021 -C opt-level=3 -C codegen-units=1 optimize_demo.rs -o demo3
```

ビルドのたびに結果が変わらないよう、{{codegen-units|コードを何個の単位に分けて機械語にするかの指定。1 にすると結果が毎回同じになり、比べやすくなります}} は 1 にしています。

4. {{逆アセンブル|機械語を、人が読める命令の名前に戻して表示すること}}して、SIMD 命令（`xmm` を含む命令）を数えます。`sum_small` は `0`、`sum_plain` に変えると `15` が出れば成功です。

```bash
objdump -d --disassemble=sum_small demo3 | grep -c xmm
```

5. 小ささ優先でもビルドします。

```bash
rustc --edition 2021 -C opt-level=z -C codegen-units=1 optimize_demo.rs -o demoz
```

6. 同じ数え方で、速度優先を指定した `sum_fast` を数えます。手元では `0` で、速度優先を指定しても SIMD にはなりませんでした。

```bash
objdump -d --disassemble=sum_fast demoz | grep -c xmm
```

7. wasm でも測るので、{{ターゲット|どの CPU や実行環境向けに機械語を作るかの指定。Rust では後から追加できる}} を足します。`rustup target list --installed` に出れば成功です。

```bash
rustup target add wasm32-unknown-unknown
```

8. 計測に使ったファイル2つ（下の折りたたみ）を同じフォルダーに置き、wasm を作ります。`ls -l out.wasm` が 1208 前後なら成功です。属性ありの版は末尾に `--cfg attr_size` を足します。

```bash
rustc --edition 2021 -C opt-level=3 -C codegen-units=1 -C debuginfo=0 -C panic=abort --target wasm32-unknown-unknown --crate-type cdylib -C target-feature=+simd128 --cfg force_noinline wasm_lib.rs -o out.wasm
```

`-C panic=abort` は異常終了の時に後片づけをせず止める指定で、後片づけ用のコードが丸ごと消えます。`-C debuginfo=0` はデバッグ情報を入れない指定です。どちらもファイルの大きさに効くので、比べる時はそろえます。

<details>
<summary>wasm_lib.rs と kernels.rs の全文</summary>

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
// 4つの計測対象カーネル。属性は --cfg attr_speed / attr_size / attr_none で切り替える。
// attr_* を一つも渡さなければ「属性なし」。

// (1) SIMD になりやすい: u32 配列の二乗和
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

// (2) SIMD になりやすい: 配列の書き換え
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

// (3) SIMD にならない: 前の値に依存する計算 (LCG)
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

// (4) SIMD にならない: 分岐の多いバイト列の処理（単語数・数字・記号を数える）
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

9. wasm の中に SIMD 命令が入っているかを見ます。`i64x2` などの行が出れば、SIMD が効いています。

```bash
llvm-objdump -d out.wasm | grep -E 'i64x2|i32x4|v128' | head
```

### 結果

最小例の出力です（SIMD 命令数 / 全命令数）。属性を付けた中では `size` と `none` の関数で SIMD が消えています。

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

`-C opt-level=z` では speed を付けた `sum_fast` も SIMD になりません。ここが意外でした。

続いて本番の計測です。何を測ったかは、次の通りです。

- 対象は4関数。二乗和 sum_squares、配列の書き換え scale、前の値に依存する計算 lcg、分岐の多いバイト処理 classify です。
- 条件は `opt-level` 3種 × 属性4通りを、x86_64 と wasm の両方で。
- 速さは順番を入れ替えて各10回走らせ、{{中央値|並べた時のまん中の値。たまに出る遅い回に引きずられにくい}}と最小〜最大を出しました。

どう判定したかも決めておきます。この仮想マシンは他のプロセスの影響で最大値が2倍に跳ねます。そこで、最小値どうしが 10% 以上離れ、かつ命令列にも違いがある組だけを「差あり」としました。

x86_64 の抜粋（ミリ秒、中央値 [最小–最大]、バイト数は関数本体）です。

| 関数 | 設定 | 時間 | 大きさ |
|---|---|---|---|
| sum_squares | `-O3` 属性なし | 1.83 [1.77–3.52] | 131B（SIMD 15） |
| sum_squares | `-Os` + speed | 4.07 [3.81–6.08] | 35B（SIMD 0） |
| classify | `-Os` 属性なし | 9.30 [8.91–10.90] | 154B |
| classify | `-Os` + speed | 7.55 [7.46–9.45] | 173B |
| classify | `-O3` 属性なし | 7.54 [7.47–9.24] | 173B |

`speed` は classify では `-O3` と同じ速さ・同じ命令列に戻りましたが、SIMD で速くなる sum_squares と scale では戻りませんでした。LLVM の印は `-O3` と同じなのに SIMD 命令が出ません。理由は公式文書では分かりませんでした。

`size` はよく縮みます。sum_squares 131B→25B、lcg 153B→30B。遅くなるのは SIMD が効く関数だけで、scale（118B・SIMD 13個）は 0.94→4.14ms・25B になりました。lcg は速さそのままで 1/5 の大きさです。

wasm32（手順8）でも傾向は同じです。`-O3` のまま4関数に `size` を付けるとファイルは 1208B→797B（-34%）で、全体を `-Oz` にした時と同じ大きさです。wasm の `#[optimize(none)]` は scale を 1.97→12.79ms に落としました。simd128 なしでは 1229B→790B でした。

つまずいた点もあります。同じ引数で純粋な関数を200回呼ぶと LLVM が1回にまとめ、最初の計測は 0.01ms でした。入力を毎回変えて測り直しています。x86_64 の実行ファイル全体は 4.64MB で、数百バイトの差は見えません（配布サイズの比較は [Bun 1.5の実測 bun compileでExpressの起動が約1/4](/articles/bun-1-5-compile-aot-benchmark) でも扱っています）。

## まとめ

- `#[optimize]` は Rust 1.101 で安定版に入り、要るのは関数の前の1行と `#[inline(never)]` です。
- 測った4関数では「全体を `-O3`、縮めたい関数に `size`」がよく効き、逆向きの `speed` は SIMD が効く関数で戻りませんでした。
- まずは縮めたい関数に SIMD 命令があるかを、`objdump` か `llvm-objdump` で数える所から始めてください。

### 活かし方

wasm を配る場面が一番効きます。全体を `-Oz` にすると、x86_64 では二乗和・scale のほか classify も遅くなりました（7.54→8.81ms）。lcg だけ 3.23→3.20ms で差なしです。`-O3` のまま `size` を付ければ（4関数で 797B）、付けていない関数は速度優先のまま残るので、エラー処理や初期化など重くない関数にだけ付ける使い方が考えられます（未検証）。組み込みや {{no_std|標準ライブラリを使わない書き方。組み込みや小さな wasm で使います}} の CLI でも、関数単位の数十バイトが効きそうです（未検証）。全体を速くか小さくかの二択が、関数ごとの配分に変わります。

## 参考リンク

- [Announcing Rust 1.101.0](https://blog.rust-lang.org/2026/12/24/Rust-1.101.0/)
- [RFC 2412: optimize attribute](https://rust-lang.github.io/rfcs/2412-optimize-attr.html)
- [The Rust Reference - Code generation attributes](https://doc.rust-lang.org/reference/attributes/codegen.html)
- [Rust 1.101 の Hacker News スレッド](https://news.ycombinator.com/item?id=51037898)

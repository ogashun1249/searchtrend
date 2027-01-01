---
topic: rust-1-101-function-opt-level
result: success
environment: Linux 6.18.44 x86_64（4コア、仮想マシン） / rustc 1.101.0 (4fe83d837 2026-12-22)・cargo 1.101.0 / rustup target wasm32-unknown-unknown / Node.js v22.24.0 / Ubuntu LLVM 18.1.3 (llvm-objdump)・GNU objdump / Python 3.13.18。実施日 2026-12-31
---

## 試したこと

1. `rustup update stable` で 1.100.1 → 1.101.0 に更新し、`#[optimize(speed|size|none)]` が
   feature gate なしで通ることを確かめた。
2. 計測対象の4関数を用意した（`raw/kernels.rs`）。
   - `k_sum_squares` u32 配列の二乗和（-O3 で自動ベクトル化される）
   - `k_scale` 配列の書き換え `x*3+7`（-O3 で自動ベクトル化される）
   - `k_lcg` 前の値に依存する計算（ベクトル化されない）
   - `k_classify` 分岐の多いバイト列の処理（ベクトル化されない）
3. 3プラットフォーム（x86_64 / wasm32+simd128 / wasm32 simd128なし）× `-C opt-level` 3・s・z ×
   属性4通り（なし・speed・size・none）= 36通りをビルドし、
   - 速さ: 1回の起動で暖機3回＋計測1回。これを順番を入れ替えて各10回（`raw/matrix.py`、生データ `raw/timings.json`）。
   - 大きさ: 関数ごとの命令数・バイト数・SIMD命令数と、デバッグ情報なしの成果物サイズ（`raw/sizes.json`）。
   - SIMD の有無: x86_64 は `objdump -d` の xmm/ymm 命令、wasm は `llvm-objdump -d` の `i64x2`/`i32x4` 等で判定。
4. `--emit=llvm-ir` で `#[optimize]` が LLVM の関数属性に何を付けるかを確認（`raw/llvm_attrs.txt`）。
5. `#[inline(never)]` を付けない場合に属性がどうなるかを逆アセンブルで確認（`raw/inline_effect.md`）。

ビルド36通りが5.0秒、計測が81.8秒。計測は決定の「30分以内」に収まっている。
`#[optimize]` 以外の 1.101 の新機能（`SyncView`、`build.profile`、`trim-paths` など）は試していない。

### 計測の読み方（この報告で使う判定）
10回の **中央値 [最小–最大]** を出す。この環境は最大値が他のプロセスで跳ねる（同じ設定で2倍になる回がある）ので、
「差あり」と書くのは **最小値どうしが10%以上離れ、かつ命令列にも違いがある** 組だけにした。それ以外は「差なし」。

---

## 結果

### 大前提: 呼び出し元に展開（inline）されると speed/size は効かない

`#[inline(never)]` なし、`-C opt-level=3`、呼び出し元の関数を逆アセンブルした結果（`raw/inline_effect.md`）:

| 属性 | 呼び出し元の命令数 | SIMD命令数 | 残った `k_*` シンボル |
|---|---|---|---|
| なし | 397 | 38 | 0 |
| `#[optimize(speed)]` | 397 | 38 | 0 |
| `#[optimize(size)]` | 391 | 38 | 0 |
| `#[optimize(none)]` | 118 | 0 | 4 |

`#[optimize(size)]` を付けても呼び出し元に展開されてしまい、SIMD 命令が38個残って属性なしとほぼ同じになる。
`#[optimize(none)]` だけは関数が独立して残る（LLVM で `optnone` と同時に `noinline` が付くため）。
**以降の計測はすべて `#[inline(never)]` を併用している。**

### `#[optimize]` が LLVM に渡すもの（`raw/llvm_attrs.txt`、実際の LLVM IR）

| 書き方 | `k_sum_squares` に付く LLVM 関数属性 |
|---|---|
| `-C opt-level=3`、属性なし | `noinline` |
| `-C opt-level=s`、属性なし | `noinline, optsize` |
| `-C opt-level=z`、属性なし | `minsize, noinline, optsize` |
| `-C opt-level=s/z` + `#[optimize(speed)]` | `noinline`（= opt-level=3 と同じ） |
| `-C opt-level=3/s/z` + `#[optimize(size)]` | `minsize, noinline, optsize`（= opt-level=z と同じ） |
| `-C opt-level=3/s/z` + `#[optimize(none)]` | `noinline, optnone` |

### 速さ（ms、中央値 [最小–最大]、10回）

x86_64:

| 関数 | opt-level | なし | speed | size | none |
|---|---|---|---|---|---|
| sum_squares | 3 | 1.83 [1.77–3.52] | 1.81 [1.76–3.43] | 3.57 [3.44–6.67] | 15.75 [8.28–18.99] |
| sum_squares | s | 4.09 [3.92–6.45] | 4.07 [3.81–6.08] | 3.63 [3.48–9.61] | 14.23 [8.28–18.29] |
| sum_squares | z | 5.03 [3.46–8.43] | 4.57 [4.41–6.85] | 4.72 [3.45–7.49] | 9.51 [8.38–16.38] |
| scale | 3 | 0.94 [0.90–2.46] | 0.97 [0.91–1.72] | 4.14 [4.04–7.30] | 13.08 [9.66–18.12] |
| scale | s | 3.53 [3.43–6.99] | 3.53 [3.49–5.64] | 4.17 [4.02–7.93] | 11.18 [9.59–18.73] |
| scale | z | 4.16 [4.04–8.69] | 3.49 [3.44–6.85] | 4.36 [4.11–8.63] | 10.45 [9.68–18.63] |
| lcg | 3 | 3.23 [3.12–4.54] | 3.19 [3.14–3.29] | 3.23 [3.14–3.39] | 3.23 [3.14–3.59] |
| lcg | s | 3.22 [3.15–3.33] | 3.19 [3.14–3.36] | 3.23 [3.14–3.35] | 3.25 [3.14–3.40] |
| lcg | z | 3.20 [3.15–4.46] | 3.22 [3.17–3.70] | 3.27 [3.13–3.43] | 3.19 [3.14–3.32] |
| classify | 3 | 7.54 [7.47–9.24] | 7.65 [7.47–9.83] | 9.19 [8.03–10.36] | 18.67 [17.99–20.97] |
| classify | s | 9.30 [8.91–10.90] | 7.55 [7.46–9.45] | 8.13 [7.87–9.58] | 19.09 [18.56–22.16] |
| classify | z | 8.81 [8.38–10.91] | 7.61 [7.39–9.30] | 8.70 [8.38–11.13] | 20.43 [18.69–23.68] |

wasm32 + `-C target-feature=+simd128`（Node.js v22.24.0）:

| 関数 | opt-level | なし | speed | size | none |
|---|---|---|---|---|---|
| sum_squares | 3 | 6.46 [6.03–14.56] | 9.01 [6.00–15.53] | 6.62 [5.48–11.43] | 27.31 [26.33–34.47] |
| sum_squares | s | 6.78 [4.61–8.80] | 5.37 [4.57–8.23] | 5.69 [5.48–11.15] | 26.98 [26.43–36.48] |
| sum_squares | z | 6.58 [5.47–10.66] | 4.72 [4.58–16.17] | 6.20 [5.43–9.11] | 26.66 [26.38–27.41] |
| scale | 3 | 1.97 [1.29–2.55] | 1.98 [1.29–2.47] | 5.91 [4.62–9.00] | 12.79 [7.91–17.97] |
| scale | s | 3.57 [3.47–6.71] | 5.76 [3.48–10.56] | 4.63 [4.50–9.71] | 8.00 [7.90–19.31] |
| scale | z | 5.07 [4.54–8.26] | 3.52 [3.47–6.49] | 4.71 [4.56–6.38] | 7.96 [7.88–15.83] |
| lcg | 3 | 3.23 [3.16–3.36] | 3.29 [3.13–3.55] | 3.20 [3.14–3.48] | 3.39 [3.15–4.90] |
| lcg | s | 3.26 [3.12–3.94] | 3.21 [3.13–3.87] | 3.26 [3.12–3.89] | 3.31 [3.15–4.16] |
| lcg | z | 3.21 [3.15–3.81] | 3.17 [3.13–3.91] | 3.20 [3.17–4.22] | 3.17 [3.12–3.30] |
| classify | 3 | 8.94 [8.18–10.44] | 8.72 [8.16–10.71] | 8.88 [8.11–11.32] | 13.02 [12.35–17.65] |
| classify | s | 8.40 [8.05–10.82] | 8.48 [8.15–11.17] | 9.58 [8.18–12.02] | 13.56 [12.39–16.85] |
| classify | z | 8.28 [8.18–11.89] | 8.26 [8.12–10.14] | 8.41 [8.18–10.67] | 12.49 [12.42–13.10]  |

wasm32（simd128 なし）の全表は `raw/summary.md`。要点だけ:
`sum_squares` opt-level=3・属性なしは 5.39 [4.01–10.89]、`scale` は 3.09 [3.04–5.65]。

### 大きさ（関数ごと、抜粋。全表は `raw/summary.md`）

x86_64（命令数 / バイト数 / SIMD命令数）:

| 関数 | opt-level | なし | speed | size | none |
|---|---|---|---|---|---|
| sum_squares | 3 | 39 / 131B / 15 | 39 / 131B / 15 | 10 / 25B / 0 | 21 / 81B / 0 |
| sum_squares | s | 11 / 28B / 0 | 12 / 35B / 0 | 10 / 25B / 0 | 21 / 81B / 0 |
| scale | 3 | 35 / 118B / 13 | 35 / 118B / 13 | 10 / 25B / 0 | 20 / 71B / 0 |
| lcg | 3 | 43 / 153B / 0 | 43 / 153B / 0 | 10 / 30B / 0 | 19 / 73B / 0 |
| classify | 3 | 54 / 173B / 0 | 54 / 173B / 0 | 53 / 153B / 0 | 101 / 290B / 0 |
| classify | s | 52 / 154B / 0 | 54 / 173B / 0 | 53 / 153B / 0 | 101 / 290B / 0 |

wasm32 + simd128:

| 関数 | opt-level | なし | speed | size | none |
|---|---|---|---|---|---|
| sum_squares | 3 | 78 / 146B / 3 | 78 / 146B / 3 | 10 / 18B / 0 | 13 / 32B / 0 |
| scale | 3 | 58 / 109B / 4 | 58 / 109B / 4 | 25 / 44B / 0 | 37 / 74B / 0 |
| lcg | 3 | 70 / 149B / 0 | 70 / 149B / 0 | 43 / 79B / 0 | 73 / 152B / 0 |
| classify | 3 | 107 / 193B / 0 | 107 / 193B / 0 | 109 / 196B / 0 | 180 / 349B / 0 |

成果物のファイルサイズ（debuginfo=0）:

| | opt-level | なし | speed | size | none |
|---|---|---|---|---|---|
| wasm32+simd128 (.wasm) | 3 | 1208B | 1209B | **797B** | 1304B |
| wasm32+simd128 | z | 797B | 799B | 797B | 1304B |
| wasm32 simd128なし | 3 | 1229B | 1230B | **790B** | 1297B |
| x86_64 実行ファイル | 3 | 4,648,208B | 4,648,208B | 4,647,840B | 4,648,240B |

---

## 記事で使える事実（実測・確認済み）

**仕組み**

- `rustc 1.101.0` で `#[optimize(speed)]` / `#[optimize(size)]` / `#[optimize(none)]` が
  feature gate なしで使える。1.100.1 では `error[E0658] ... is an experimental feature` になる。
- LLVM IR で見ると、`speed` は関数から `optsize`/`minsize` を**外す**、`size` は `optsize`+`minsize` を**付ける**、
  `none` は `optnone` を付ける（`noinline` も同時に付く）。`-C opt-level=3` + `speed` は属性なしと完全に同じ。
- `#[optimize(none)]` の関数だけは必ず独立して残る（`optnone` に `noinline` が伴う）。
  `speed`/`size` は呼び出し元に展開されると消える: `-O3` で `#[optimize(size)]` を付けた関数を
  インライン展開させると、呼び出し元の SIMD 命令は38個のまま（属性なしも38個）で、
  関数シンボルも残らない。**効かせたいなら `#[inline(never)]` を併用する必要がある。**

**答え1: 「全体を `-Os`/`-Oz` にして、速くしたい関数に `speed` を足す」**

- 自動ベクトル化で速くなる関数では**戻らない**。x86_64 の `sum_squares` は `-O3`（属性なし）が
  1.83ms / 131B / xmm命令15個なのに対し、`-Os` + `speed` は 4.07ms / 35B / xmm命令0個。
  LLVM の関数属性は `-O3` と同じ `noinline` だけなのに SIMD 命令が出ない。
  `scale` も `-O3` 0.94ms に対し `-Os` + `speed` 3.53ms。
- 自動ベクトル化が関係しない関数では**戻る**。x86_64 の `classify` は
  `-Os` 属性なし 9.30 [8.91–10.90] → `-Os` + `speed` 7.55 [7.46–9.45] で、`-O3` 属性なしの 7.54ms と同じ。
  生成された命令列も `-O3` 属性なしと同一（54命令 / 173B）。`-Oz` でも 8.81 → 7.61。
- wasm でも同様に、部分的に戻る。`scale` は `-Oz` 属性なし 5.07 [4.54–8.26] →
  `-Oz` + `speed` 3.52 [3.47–6.49]（`-Os` 属性なしの 3.57 と同じ）だが、`-O3`（SIMD 4命令）の 1.97 には戻らない。
  バイト数は 44B のまま同じで、ループの形だけが変わっている（`-Oz` は無条件 `br`、`speed` は `br_if` で
  後ろ向きに飛ぶ形。差分は `raw/wasm_scale_oz_diff.txt`）。

**答え2: 「全体を `-O3` にして、小さくしたい関数に `size` を足す」**

- 小さくなる効果は大きい。x86_64 の `sum_squares` 131B → 25B（-81%）、`scale` 118B → 25B（-79%）、
  `lcg` 153B → 30B（-80%）、`classify` 173B → 153B（-12%）。
  wasm+simd128 では `sum_squares` 146B → 18B、`scale` 109B → 44B、`lcg` 149B → 79B。
- 代償は「`-O3` でベクトル化される関数かどうか」でほぼ決まる。
  ベクトル化される `scale` は x86_64 で 0.94 → 4.14ms（4.4倍遅い）、wasm+simd128 で 1.97 → 5.91ms。
  ベクトル化されない `lcg` は 3.23 → 3.23ms で**差なし**なのに 153B → 30B になる（ほぼ無料）。
  `classify` は x86_64 で 7.54 → 9.19ms（最小値 7.47 → 8.03、約7%遅い）。
- wasm のファイル全体でも効く。`-O3` のまま4関数に `size` を付けると 1208B → 797B（-34%）で、
  `-Oz` 全体適用（797B）と同じ大きさになった。ただし `-O3` のままなので、
  `size` を付けていない関数は速度優先のまま残せる。

**答え3: `#[optimize(none)]`**

- 遅くなる幅は関数による。x86_64 で `scale` 0.94 → 13.08ms、`classify` 7.54 → 18.67ms、
  wasm+simd128 で `sum_squares` 6.46 → 27.31ms。
- 一方 `lcg`（前の値に依存する計算）は `-O3` 属性なし 3.23ms に対し `optimize(none)` も 3.23ms で**差なし**。
  計算の依存関係で速さが決まる関数は、最適化を切ってもこの環境では遅くならなかった。
- 命令数は `-O3` 属性なしより増える: x86_64 `classify` 54命令/173B → 101命令/290B。

**その他（記事の脇に置ける観察）**

- wasm で `-C target-feature=+simd128` を付けると必ず速くなるわけではない。
  `sum_squares`（u64 への足し込み）は simd128 あり 6.46 [6.03–14.56] に対し simd128 なし 5.39 [4.01–10.89] で、
  SIMD 版の方が遅かった（simd128 版は `i64x2` 系の SIMD 命令が3個出ている）。
  `scale`（i32 の書き換え）は simd128 あり 1.97、なし 3.09 で SIMD 版が速い。
- x86_64 の実行ファイル全体のサイズは 4.64MB でほとんど変わらない（4関数ぶんの数百バイトは標準ライブラリに埋もれる）。
  サイズの話をするなら wasm や `no_std` のように標準ライブラリが小さい側で見るべき。

---

## 記事で使えるコード

`example/optimize_demo.rs`（44行、`rustc --edition 2021 -C opt-level=3 optimize_demo.rs` でそのまま動く）:

```rust
// Rust 1.101 の #[optimize] の最小例。
// ビルド:
//   rustc --edition 2021 -C opt-level=z -C codegen-units=1 optimize_demo.rs -o demo
//   objdump -d --disassemble=sum_plain demo | grep -c xmm   # 0
//   objdump -d --disassemble=sum_fast  demo | grep -c xmm   # 0（-Oz では速度版でも SIMD にならない）
//   rustc --edition 2021 -C opt-level=3 -C codegen-units=1 optimize_demo.rs -o demo3
//   objdump -d --disassemble=sum_plain demo3 | grep -c xmm  # 15（SIMD になる）
//   objdump -d --disassemble=sum_small demo3 | grep -c xmm  # 0（size を付けると SIMD が消える）

#[inline(never)]
#[no_mangle]
pub fn sum_plain(v: &[u32]) -> u64 {
    // 中身が完全に同じだと4つが1つの関数にまとめられて比べられないので、定数だけ変えてある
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

#[optimize(none)] // 最適化をほぼ行わない（デバッグ用）。noinline も同時に付く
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

実行結果（`raw/example_result.md`、実際の出力）:

```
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

wasm 版のビルドと確認（実行したコマンド）:

```
rustup target add wasm32-unknown-unknown
rustc --edition 2021 -C opt-level=3 -C codegen-units=1 -C debuginfo=0 -C panic=abort \
  --target wasm32-unknown-unknown --crate-type cdylib -C target-feature=+simd128 \
  wasm_lib.rs -o out.wasm
llvm-objdump -d out.wasm | grep -E 'i64x2|i32x4|v128' | head
```

計測一式（36通りのビルドと10回計測）は `raw/matrix.py` + `raw/bench_native.rs` +
`raw/wasm_lib.rs` + `raw/run_wasm.mjs`、集計は `raw/summarize.py`。生データは `raw/timings.json`・`raw/sizes.json`。

---

## 注意点・ハマりどころ

1. **`#[optimize(speed)]`/`#[optimize(size)]` はインライン展開で消える。** `#[inline(never)]` を
   併用しないと、関数が呼び出し元に取り込まれて属性なしと同じコードになる（上の表）。
   `#[optimize(none)]` だけは `noinline` が伴うので消えない。
2. **`#[optimize(speed)]` は「`-O3` でビルドし直す」ことではない。** LLVM の関数属性は `-O3` と同じになるのに、
   `-Os`/`-Oz` では自動ベクトル化が戻らなかった。見立て（確証は取っていない）: 最適化パスの構成は
   モジュール全体の opt-level で決まり、関数ごとの属性を外してもベクトル化のパスは戻らない。
   公式文書でこの理由を書いた記述は見つけられなかったので、記事では「戻らない」という実測事実までにとどめるべき。
3. **ベンチマークが勝手に1回にまとめられる。** 同じ引数で純粋な関数を200回呼ぶと LLVM が1回に畳んだ。
   最初の計測で `sum_squares` が 0.01ms になり、入力を毎回1バイト変えたら 1.83ms になった。
   `std::hint::black_box` を使うか、入力を変える必要がある。
4. **中身が同一の関数はまとめられる。** 最小例で4つの関数の中身を完全に同じにしたら
   1つに統合され、`objdump --disassemble=sum_plain` の命令数が0になった。定数を変えて回避した。
5. **x86_64 の実行ファイルサイズでは差が見えない。** 4.64MB のうち差は数百バイト。サイズ削減の話は wasm で見る。
6. **この環境は計測が揺れる。** 同じ設定の10回で最大値が中央値の2倍になる回がある（4コアの仮想マシン）。
   中央値と最小〜最大を併記し、重なる差は「差なし」とした。
7. **wabt（`wasm-objdump`）は無くても良い。** `llvm-objdump -d out.wasm` で関数名つきに逆アセンブルできる。
8. 結論は**この4関数・この環境の範囲**のもの。他の関数や他の wasm ランタイムでは変わりうる。
9. `#[optimize]` 以外の 1.101 の新機能（`SyncView`、Cargo の `build.profile`・`trim-paths`、
   `String::into_chars` など）は**試していない**。

---

## 参照した一次情報

- Rust 1.101.0 リリースノート（`#[optimize]` の安定化、`-C opt-level=0` では効かないこと、
  あくまでヒントであること）: https://blog.rust-lang.org/2026/12/24/Rust-1.101.0/
- RFC 2412 `optimize` attribute（設計の経緯）: https://rust-lang.github.io/rfcs/2412-optimize-attr.html
- Rust Reference のコード生成属性（`inline` がヒントであることの記述。
  2026-12-31 時点で取得した版には `optimize` の項は無かった）:
  https://doc.rust-lang.org/reference/attributes/codegen.html
- 話題性の出典（Rust 1.101 リリース全体への反応であり、`#[optimize]` だけへの反応ではない）:
  https://news.ycombinator.com/item?id=51037898
  2027-01-01 に Hacker News API（`https://hacker-news.firebaseio.com/v0/item/51037898.json`）で取得した実数:
  `score` 196 / `descendants`（コメント数）38 / title "Rust 1.101"。
  topics.json の「175pt/32コメント」は収集時点の値で、記事には取得日つきの 196 ポイントを書いた。

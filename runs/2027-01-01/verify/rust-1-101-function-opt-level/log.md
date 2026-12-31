# 作業記録 (2026-12-31 実施)

すべて `runs/2027-01-01/verify/rust-1-101-function-opt-level/` の中で実行。
ネットから取得したのは rustup 経由の公式ツールチェインのみ（`rustup update stable`）。

## 1. 環境

```
$ rustc --version          # 更新前
rustc 1.100.1 (20ddd0171 2026-11-25)
$ rustup update stable
info: latest update on 2026-12-24 for version 1.101.0 (4fe83d837 2026-12-22)
  stable-x86_64-unknown-linux-gnu updated - rustc 1.101.0 (4fe83d837 2026-12-22) (from rustc 1.100.1 (20ddd0171 2026-11-25))
$ rustup target list --installed
wasm32-unknown-unknown
x86_64-unknown-linux-gnu
$ node --version
v22.24.0
$ llvm-objdump --version
Ubuntu LLVM version 18.1.3
$ uname -a
Linux vm 6.18.44-fc-v5796 #1 SMP PREEMPT_DYNAMIC @0 x86_64 x86_64 x86_64 GNU/Linux   (4 コア)
```

既定のツールチェインが 1.100.1 だったため更新が必要だった。1.100.1 のままだと
`#[optimize(speed)]` は `error[E0658]: the `#[optimize]` attribute is an experimental feature` になる。

## 2. 用意したもの（すべて raw/ に写し済み）

- `raw/kernels.rs` 計測対象の4関数。属性は `--cfg attr_speed|attr_size|attr_none` で切り替え、
  `#[cfg_attr(force_noinline, inline(never))]` も `--cfg force_noinline` で付け外しできる。
  - `k_sum_squares` u32 配列の二乗和（-O3 で SIMD になる）
  - `k_scale` 配列の書き換え x*3+7（-O3 で SIMD になる）
  - `k_lcg` 前の値に依存する計算（SIMD にならない）
  - `k_classify` 分岐の多いバイト列の処理（SIMD にならない）
- `raw/bench_native.rs` x86_64 用ハーネス。1回の起動で暖機3回＋計測1回。
- `raw/wasm_lib.rs` + `raw/run_wasm.mjs` wasm 用（`no_std` cdylib、Node.js で実行）。
- `raw/matrix.py` 36通り（3プラットフォーム × opt-level 3/s/z × 属性4種）をビルドし、
  大きさを集め、速さを順番を入れ替えて各10回測る。
- `raw/summarize.py` → `raw/summary.md`（記事に使う表）。
- 生データ: `raw/timings.json`（10回分の全サンプル）、`raw/sizes.json`。

## 3. 「呼び出し元に展開されると属性が無効になる」ことの確認

`inline(never)` を付けない状態で opt-level=3 ビルドし、カーネルを呼ぶ側の関数を逆アセンブル。

```
$ # raw/inline_effect.md に出力
none_attr: 呼び出し元の命令数=397 SIMD命令数=38  残った k_* シンボル数=0
attr_size: 呼び出し元の命令数=391 SIMD命令数=38  残った k_* シンボル数=0
attr_speed: 呼び出し元の命令数=397 SIMD命令数=38  残った k_* シンボル数=0
attr_none: 呼び出し元の命令数=118 SIMD命令数=0  残った k_* シンボル数=4
```

→ `#[optimize(size)]` を付けても、呼び出し元に展開されると SIMD 命令が 38 個のまま残り、
属性なしとほぼ同じコードになる。`#[optimize(none)]` だけは関数が独立して残る（後述の LLVM 属性で
`optnone` と同時に `noinline` が付くため）。
以降の計測はすべて `--cfg force_noinline`（＝ `#[inline(never)]` あり）で行った。

## 4. 計測が無効になりかけた点（やり直し）

1回目の計測では x86_64 の `sum_squares` が opt-level=3・属性なしで 0.01ms だった。
13M 要素の処理としてあり得ない値で、同じ引数で200回呼ぶ内側のループが1回にまとめられていた。
ハーネスを直して毎回入力を1バイトだけ変えるようにしたところ 1.83ms になり、
`classify` も 1.54ms → 7.54ms に変わった。記事には直した後の2回目の値だけを使う。

## 5. 本計測

```
$ python3 -I src/matrix.py
builds done in 5.0s
rep 1/10 ... rep 10/10
total 81.8s
```

ビルド36通り 5.0 秒、計測 81.8 秒。合計2分弱で、決定の「30分以内」に収まった。
結果の表は `raw/summary.md`、全サンプルは `raw/timings.json`。

## 6. LLVM の関数属性で仕組みを確認

`--emit=llvm-ir` して `k_sum_squares` に付く属性を見た（`raw/llvm_attrs.txt`）。

```
opt-level=3  （属性なし）      -> noinline
opt-level=s  （属性なし）      -> noinline,optsize
opt-level=z  （属性なし）      -> minsize,noinline,optsize
opt-level=s  --cfg attr_speed -> noinline
opt-level=z  --cfg attr_speed -> noinline
opt-level=3  --cfg attr_size  -> minsize,noinline,optsize
opt-level=s  --cfg attr_none  -> noinline,optnone
```

→ `#[optimize(speed)]` は関数から `optsize`/`minsize` を外し、`#[optimize(size)]` は
`optsize`+`minsize` を付け、`#[optimize(none)]` は `optnone` を付ける（`noinline` が同時に付く）。

## 7. 逆アセンブルの確認（`raw/disasm.txt`）

opt-level=3・属性なしの `k_sum_squares`（x86_64）には `pmuludq`/`paddq` など xmm 命令が15個ある。

```
   17eb0:	f3 0f 7e 1c 87       	movq   (%rdi,%rax,4),%xmm3
   17ebb:	66 0f 62 d9          	punpckldq %xmm1,%xmm3
   17ec3:	66 0f f4 db          	pmuludq %xmm3,%xmm3
   17ec7:	66 0f d4 d3          	paddq  %xmm3,%xmm2
```

wasm 側は `llvm-objdump -d` で関数名つきに逆アセンブルでき、`i64x2.*` などの有無で判定した
（wabt の `wasm-objdump` はこの環境に無い）。

## 8. 記事用の最小例

`example/optimize_demo.rs`（44行）。実行結果は `raw/example_result.md`。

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

最初は4つの関数の中身を完全に同じにしていたため、同一のコードが1つにまとめられて
`objdump --disassemble=sum_plain` の命令数が0になった。定数を関数ごとに変えて回避した。

## 9. 後始末

`build/`（ビルド成果物 54MB）は削除した。`.gitignore` に `build/` を入れてある。

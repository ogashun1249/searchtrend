---
type: explore
series: quiz
title: JITとAOTの違いを5問で確かめる プログラムはいつ機械語になる？
slug: jit-aot-quiz
date: 2026-12-25
description: 書いたコードはいつ機械語になるのか。動かしながら変換するJITと、動かす前に変換するAOTの違いを、4択5問の3分クイズで確かめられます。正解の理由と一次情報の出典付きです。
keyword: JIT AOT 違い
tags: [jit, aot, コンパイラー, クイズ]
sources:
  - https://developer.mozilla.org/en-US/docs/Glossary/Just_In_Time_Compilation
  - https://v8.dev/blog/maglev
  - https://www.graalvm.org/latest/reference-manual/native-image/metadata/Compatibility/
  - https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/
  - https://www.graalvm.org/latest/reference-manual/native-image/optimizations-and-performance/PGO/
  - https://bun.com/bun-aot-how
---

![JIT と AOT の違いを4択5問で確かめるクイズ](widget:quiz)

ここから下には答えが書いてあります。先に上の5問をどうぞ。

## JIT と AOT の違い

どちらもコードを{{機械語|CPU が直接読んで実行できる命令の並び。人が書いたコードを変換して作る}}に変換します。違うのは、変換する時期です。

| | JIT（Just-in-Time） | AOT（Ahead-of-Time） |
|---|---|---|
| 変換する時 | 動かしている最中 | 動かす前 |
| 得意なこと | 実際の動き方に合わせた変換 | 早い起動、少ないメモリ |
| 気をつけること | 本来の速さが出るまで慣らしの時間がかかる | 実行中に増えるコードが苦手 |

表は .NET と GraalVM の文書をもとに、大まかな傾向をまとめたものです。どちらが速いかは、プログラムと動かす時間の長さで変わります。

## 答えと解説

### 1問目 JIT はどこを変換するかをどう決める？

正解は「動かしながら調べ、よく実行される所を選ぶ」です。

変換そのものにも時間がかかります。一度しか通らない所を変換しても、元が取れないことがあります。そこで JIT は普通、何度も実行される所（ホットスポット）を探し、速くなる分が手間を上回る時に変換します（[MDN](https://developer.mozilla.org/en-US/docs/Glossary/Just_In_Time_Compilation)）。

### 2問目 V8 の見込みが外れたら？

正解は「その機械語での実行をやめ、最適化していない実行に戻る」です。

{{V8|Chrome などで JavaScript を動かしているソフト。JIT で機械語も作る}} は、まず{{インタープリター|プログラム全体を先に機械語へ変換せず、読み取りながら動かすソフト}}でコードを動かし、値の形や型を記録します。その記録から「次も同じだろう」と見込んで、専用の速い機械語を作ります。

見込みが外れた時に元の実行へ戻る動きが、脱最適化（deoptimization）です（[V8 のブログ](https://v8.dev/blog/maglev)）。

### 3問目 実行中のコードの読み込みと相性が悪いのは？

正解は「変換する時点で、使うコードが全部分かっている前提だから」です。

{{GraalVM Native Image|Java のプログラムを、動かす前に機械語の実行ファイルへ変換する道具}} は、入口からたどれる処理だけを探して機械語にします。後から新しいコードが来ないという前提は、closed-world assumption（閉じた世界の仮定）と呼ばれます（[GraalVM の互換性ガイド](https://www.graalvm.org/latest/reference-manual/native-image/metadata/Compatibility/)）。

.NET の Native AOT も、動的な読み込みと実行中のコード生成ができないことを制限に挙げています（[Microsoft Learn](https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/)）。

### 4問目 AOT に足りない情報は？

正解は「分岐や関数が、実際に何回使われたかの記録」です。

コードを眺めるだけでは、`if` のどちら側がよく通るかは分かりません。JIT は動かしながら数えられますが、AOT は動かす前に決める必要があります。

{{PGO|Profile-Guided Optimization の略。実際に動かして取った記録を使い、変換の質を上げる方法}} は、試し運転の記録を AOT に渡してこの差を埋めます。本番と違う使い方の記録を渡すと、逆効果になることもあります（[GraalVM の PGO の説明](https://www.graalvm.org/latest/reference-manual/native-image/optimizations-and-performance/PGO/)）。

### 5問目 Bun 1.5 で new Function を使うと？

正解は「動くが、JIT で機械語にはならない」です。

`bun compile` は、JavaScript を事前に機械語へ変換する {{Bun|JavaScript や TypeScript のプログラムを動かすソフト。部品の導入やファイルの結合もできる}} の実験的な機能です。できたファイルに JIT は入っていません。`new Function` で文字列から作った関数は、インタープリターが動かします（[Bun の説明](https://bun.com/bun-aot-how)）。

手元の Bun 1.5.0 で計算のループを測ると 204〜264ms でした。JIT のある通常の Bun では 91〜93ms なので、2倍以上かかっています。1つのループだけの値で、ほかの処理でも同じ比率になるとは限りません。

例外もあります。文字列の中身を変換の時点で計算できる場合は、先に機械語になります。測った環境と、起動が速くなった例は[Bun 1.5の実測 bun compileでExpressの起動が約1/4](/articles/bun-1-5-compile-aot-benchmark)に載せています。

## まとめ

- すぐ終わるコマンドなら、まず起動にかかる時間を測ると AOT が合うか判断しやすくなります。
- AOT を試す前に、実行中にコードを読み込んだり作ったりする所がないか、使っている部品も含めて探してみてください。

## 参考リンク

- [MDN: Just-In-Time Compilation (JIT)](https://developer.mozilla.org/en-US/docs/Glossary/Just_In_Time_Compilation)
- [V8: Maglev - V8’s Fastest Optimizing JIT](https://v8.dev/blog/maglev)
- [GraalVM: Native Image Compatibility Guide](https://www.graalvm.org/latest/reference-manual/native-image/metadata/Compatibility/)
- [Microsoft Learn: Native AOT deployment](https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/)
- [GraalVM: Profile-Guided Optimization](https://www.graalvm.org/latest/reference-manual/native-image/optimizations-and-performance/PGO/)
- [Bun: How Bun's ahead-of-time compiler works](https://bun.com/bun-aot-how)

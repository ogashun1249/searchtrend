# 正解の確認

2026-12-25 号の作成時に、出典6件の本文を取得して読み直した（すべて HTTP 200）。原文は要約で示す。

| 問 | 正解 | 根拠（原文の該当箇所の要約） | 出典 |
|---|---|---|---|
| 1 | 動かしながら調べ、よく実行される所を選ぶ | JIT は普通、実行中のコードを分析し続けて hot spots を見つけ、速くなる分が変換の負担を上回る時に機械語にする | https://developer.mozilla.org/en-US/docs/Glossary/Just_In_Time_Compilation |
| 2 | その機械語での実行をやめ、最適化していない実行に戻る | Deoptimization の節。見込みの情報を実行時に確かめるため、最適化した状態から最適化前の状態へ戻せる必要がある | https://v8.dev/blog/maglev |
| 3 | 変換する時点で、使うコードが全部分かっている前提だから | closed-world assumption は、全コードがビルド時に分かり、実行時に新しいコードを読み込まないという前提 | https://www.graalvm.org/latest/reference-manual/native-image/metadata/Compatibility/ |
| 3（補足） | .NET も同じ種類の制限 | Limitations に No dynamic loading と No runtime code generation がある | https://learn.microsoft.com/en-us/dotnet/core/deploying/native-aot/ |
| 4 | 分岐や関数が、実際に何回使われたかの記録 | profile（分岐や呼び出しの回数）がない AOT は、JIT と同じ質の機械語を作りにくい。PGO がその記録を渡す | https://www.graalvm.org/latest/reference-manual/native-image/optimizations-and-performance/PGO/ |
| 5 | 動くが、JIT で機械語にはならない | 文字列のコードは LLInt（インタープリター）が同じプロセスで動かし、後ろに JIT はない。定数から計算できる文字列だけは事前に変換する。機能は experimental | https://bun.com/bun-aot-how |

## 数値と表

| 本文の記述 | 根拠 |
|---|---|
| 204〜264ms と 91〜93ms（Bun 1.5.0） | runs/2026-12-23/verify/bun-1-5-compile-aot-benchmark/log.md 165 行（hot2.js、各5回）。今回は測り直していない |
| 2倍以上 | 204 / 93 = 2.19、264 / 91 = 2.90 |
| AOT は早い起動、少ないメモリ | Native AOT の文書の冒頭 |
| JIT は慣らしの時間がかかる | GraalVM の PGO の文書（warmup issues） |

# SEO の変更 2026-12-31

Search Console の数値は無い回（metrics_before は null）。直した既存記事は 1 本。

## nextjs-16-5-go-support（新しい記事への入口）

- 何を: 「まとめ」の Bun 1.5 の項目の次に、内部リンクを 1 文追加。title・description・本文のほかの箇所・updated は変えていない。
- なぜ: 新記事 ruby-4-1-zjit-vs-yjit-warmup がどの記事からもリンクされていない。処理を速くする方法という話題が共通。audit の第一候補の typescript-7-1 と bun-1-5 は文字数の残りが 7 字と 14 字で入らない。cooling_down 中だが、入口の追加は対象外。
- before: （なし）
- after: `- Ruby をコードの書き換えなしで速くする方法は、[ZJITとYJITの比較をRuby 4.1で実測 3処理とも差なし](/articles/ruby-4-1-zjit-vs-yjit-warmup)で、2つの JIT を手元で測っています。`

## 変えなかったもの

- kubernetes-1-38-dra-partitionable-devices（孤立、score 2）: 本文は 4981 / 5000 字で、計算ツールへのリンクは入らない。孤立を解くにはほかの記事からのリンクが要るが、関係の深い記事が無い。
- typescript-7-1-vs-7-0-benchmark（リンク 1 本、score 1）: 本文は 4993 / 5000 字で、リンクが入らない。
- sev-snp-min-tcb-go-sev-guest（リンク 0 本、score 1）: 候補の openssh-10-7 と nextjs-16-5 は、この記事の本文との関係が薄い。
- /explore/container-cpu-limit-latency-calculator: 既存記事からの入口は作っていない（上の DRA は文字数の上限、ほかに関係の深い記事が無い）。

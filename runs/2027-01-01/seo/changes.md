# SEO の変更 2027-01-01

Search Console の数値は無い回。既存記事 2 本に内部リンクを1本ずつ追加した。title・description・keyword・updated は変えていない。

## typescript-7-1-vs-7-0-benchmark

- 項目: internal_link（まとめ「活かし方」の末尾）
- 理由: 新記事への入口（コンパイラーと速さの実測が共通）・内部リンク1本
- before: （なし）
- after: Rust で速さとファイルの大きさを関数ごとに選ぶ方法は、[Rust 1.101 の optimize 属性を実測 関数ごとに最適化を選ぶ](/articles/rust-1-101-function-opt-level)で測っています。

## sev-snp-min-tcb-go-sev-guest

- 項目: internal_link（まとめ「活かし方」の末尾）
- 理由: 内部リンク0本・リンク先が孤立（実機なしで確かめる点が共通）
- before: （なし）
- after: GPU の分割割り当てを実機なしで確かめた例は、[Kubernetes 1.38 DRAのGPU分割 実GPUなしで割り当てを実測](/articles/kubernetes-1-38-dra-partitionable-devices)で扱っています。

## 見送り

- ruby-4-1-zjit-vs-yjit-warmup: Rust 記事へのリンクを1文足すと check_article.py が本文の長さ超過（5065 > 5000 文字）で NG になるため、元に戻した。

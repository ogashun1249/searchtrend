# 試してみた 2026-12-25

## トレンド上位5件
1. Claude Opus 5.6 / Sonnet 5.6 の安全策と、構造化出力の保証が外れたという報道への反発（HN 1759pt ほか）
2. anacron に 2025年12月からバックドア（12-24、Google の研究者が oss-security に報告）
3. Neutrino-2: 26B の推論モデルを 4.8GB に量子化（HN 697pt）
4. Linux 7.5 のマージ開始（カーネル内 QUIC の基盤、MGLRU-FG）
5. Rust 1.101.0（12-24、関数ごとの最適化設定）

## 公開
- TypeScript 7.1の速度を実測 7.0の約2倍でメモリは約半分
  - https://qwer.date/articles/typescript-7-1-vs-7-0-benchmark
  - https://qwer.date/en/articles/typescript-7-1-vs-7-0-benchmark
  - 検証 success（zod 4.6.7 の src、4コアの仮想マシン）。4コア・checkers 4・テスト込みで 4.27秒 → 1.81秒、最大メモリ 1470 → 688 MiB。12条件の幅は 1.77〜2.60倍、メモリ -38〜-55%。公式表（1.2〜2.2倍、-27〜-49%）とは対象も機械も違う
  - 審査 2 回目で pass（1回目の must: 出典の無い順位づけ、Go への移植の出典不足、図の注記）

## SEO
- bun-1-5-compile-aot-benchmark: JIT と AOT のクイズへの内部リンク
- nextjs-16-5-go-support: TypeScript 7.1 の記事への内部リンク

## 見送った題材
- sev-snp-min-tcb-go-sev-guest（d-20261221-2）: 同じ回に2本出さない決まり。アジェンダの期限は 12-25 で切れる
- rust-1-101-function-opt-level: 次回の有力候補
- kubernetes-1-38-pod-pid-limits（kubelet での強制が要る）、anacron-backdoor（調査が進行中）、chrome-157-html-in-canvas（12-27 以降に予定）

## 申し送り
- 計画の「zod の src は .ts 456 ファイル」は誤りで、332 が正しい。会議の提案の数字も検証の最初に数え直す
- 記事が文字数の上限（5,000）ぎりぎりだと、あとから内部リンクを足せない。原稿は 4,800 文字以内を目安にするとよい
- kubernetes-1-38-dra-partitionable-devices はほかの記事からのリンクが無いまま（つながる記事が無い）
- 計測の時間の目安を verify_plan に書いたところ、検証は約9分で終わった（前回は約50分）
- html-builder が、390px で表の1列目が1文字ずつ折り返す不具合を直した（scripts/style.css、全ページに効く）
- reddit は RSS が取れず、ダイジェストと HN で代替

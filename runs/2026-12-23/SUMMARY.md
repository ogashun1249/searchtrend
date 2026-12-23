# 試してみた 2026-12-23

## トレンド上位5件
1. Claude Opus 5.6 / Sonnet 5.6 の公開と、安全策による拒否への反発（HN 1282pt ほか）
2. Linux 7.4 リリース（12-20）、2026年の LTS は 7.3 に決定
3. Bun 1.5 の AOT コンパイラ bun compile（Publickey、The New Stack ほか）
4. skills.sh に偽スキルが大量投稿（JFrog、国内3媒体）
5. Git 2.98（HN 264pt）と OpenAI の GPT-Ada / GPT-6.2 Cyber

## 公開
- Bun 1.5の実測 bun compileでExpressの起動が約1/4
  - https://qwer.date/articles/bun-1-5-compile-aot-benchmark
  - https://qwer.date/en/articles/bun-1-5-compile-aot-benchmark
  - 検証 success（Bun 1.5.0、Node.js 26.15.0、4コアの仮想マシン）。Express の起動 70.9 / 57.3 / 18.0ms（Node.js / Bun JIT / bun compile）。暖機後の Express は公式と逆に AOT が速く、原因は未特定。Hono は AOT が約19%遅い
  - 審査 2 回目で pass（1回目の must: Hono も無修正で変換したという誤り、説明のない用語）

## SEO
- nextjs-16-5-go-support: Bun の記事への内部リンク
- git-3-sha256-default-migration: 短縮ハッシュの計算ツールへの内部リンク

## 見送った題材
- typescript-7-1-zod-benchmark（d-20261221-1）、sev-snp-min-tcb-go-sev-guest（d-20261221-2）: 会議の承認題材。どちらも期限は 12-25 なので次回に優先
- claude-opus-5-6（API キーが要る）、linux-7-4（カーネルを起動できない）、git-2-98-history-squash（直近の Git 記事と近い）、chrome-157-html-in-canvas（版の確認が必要）

## 申し送り
- 公式ベンチのソース（GitHub）は取得できず、API は自作した。公式値との比較は傾向として書いた
- verifier の計測が約50分かかった。回数の上限か時間の目安を verify_plan に書くとよい
- 公開前の作業記録を main に push すると、英語版が揃うまで Build check が失敗する。content/ は公開時にまとめて push する
- html-builder が、390px で隠れた用語の吹き出しがページ幅を広げる不具合を直した（全記事に効く。scripts/style.css）。タグ一覧の説明文も直した（scripts/build_site.py）
- reddit は遮断で WebSearch 代替

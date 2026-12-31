# 試してみた 2026-12-31

## トレンド上位5件
1. glibc の26年前からの欠陥で、一般ユーザーが root を取れる（CVE-2026-136270、HN 1,389pt）
2. Ladybird の Windows 版アルファ（HN 808pt）
3. Marlin-4B、2.6GB の小型モデル（HN 594pt。性能は投稿者の主張）
4. Ruby 4.1（12-25、HN 283pt と 230pt）
5. Linux の TCP の遠隔からの欠陥 ConfusedTCP（CVE-2026-157840、HN 277pt）

## 公開
- ZJITとYJITの比較をRuby 4.1で実測 3処理とも差なし
  - https://qwer.date/articles/ruby-4-1-zjit-vs-yjit-warmup
  - https://qwer.date/en/articles/ruby-4-1-zjit-vs-yjit-warmup
  - 検証 success。JIT なしとの比較では、2セットの60組すべてで ZJIT が逆転。ZJIT と YJIT は3処理とも幅が重なり「差なし」。Rails、本番アプリ、Ruby 4.0 との比較は未測定
  - 審査は1回目で pass

## ITを楽しむ
- コンテナの CPU 上限で応答は何ミリ秒遅くなる？ 計算ツール。詳細は explore/SUMMARY.md

## SEO
- nextjs-16-5-go-support: 新しい記事への内部リンク1本

## 見送った題材
- glibc の欠陥: 多くの環境が未修正の間に、権限昇格の再現手順を記事にしない
- rust-1-101-function-opt-level（01-01 を目安）、fastapi-mcp-support（01-03）は会議の順番どおり次回以降
- kubernetes-1-38-api-server-write-throughput: 公式の数値は大規模クラスターが前提
- ladybird-windows-alpha（この環境で動かせない）、lightpanda-1-0（話題が少ない）

## 申し送り
- 記事が上限5,000文字に近く、bun・typescript・kubernetes の3記事に内部リンクを足せなかった（d-20261227-5 でユーザーの回答待ち）
- check_article.py は、コードの中の Liquid の {{ }} も用語の書き崩れとして NG にする。今回は別の書き方で避けた
- 計算ツールの式のブロックは、見出しが「出力」と表示される（実行結果ではない）
- publisher の対象一覧に verify の raw と explore の measure が無く、根拠のデータがコミットから漏れた。今回は手で足した
- GitHub の API と releases は403、Reddit の RSS は取れず、HN などで補った

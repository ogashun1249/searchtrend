# 試してみた 2026-12-27

## トレンド上位5件
1. Claude Opus 5.6 が指示に無い改変をするという利用者の不満（HN 1508pt、904pt ほか）
2. Freenet 1.0（12-25、HN 1372pt）
3. anacron のバックドア（12-24、HN 730pt。修正の配布と調査が続く）
4. Neutrino-2: 26B の推論モデルを 4.8GB に量子化（HN 754pt、はてブでも話題）
5. Ruby 4.1.0（12-25、HN 281pt。ZJIT が本番利用可能に）

## 公開
- SEV-SNPの最小TCBをどの値にするか Mior対策を実機なしで検査
  - https://qwer.date/articles/sev-snp-min-tcb-go-sev-guest
  - https://qwer.date/en/articles/sev-snp-min-tcb-go-sev-guest
  - Confidential Computing の初記事。検証 success（go-sev-guest v0.15.0 の同梱の見本レポートの範囲。実機の SEV-SNP と修正後のファームウェアは未確認）。見本の SNP の値は 5 で、最小値 4・5 は通り、6・0x1F は落ちた。v0.15.0 では修正済みの EPYC 9005 も落ちるため、手順は 7003・8004・9004 に限った
  - 審査 1 回目で pass（should 4件は公開前に直した）

## SEO
- deterministic-torrent-infohash-open-weight-models: 新しい記事への内部リンク
- git-3-sha256-default-migration: GitLab の障害のページへの内部リンク

## 見送った題材
- ruby-4-1-zjit-benchmark: 次回以降の最有力（ZJIT と YJIT の速度・メモリを手元で比べられる）
- chrome-157-html-in-canvas（12-29 に予定）、rust-1-101-function-opt-level（12-31 を目安）
- neutrino-2-cpu（重みを取得できるか未確認）、mold-3-1-linker（話題性が弱い）、anacron-backdoor（調査が継続中）

## 申し送り
- check_article.py の文字数はリンクの URL も数えるため、上限近くの記事に内部リンクを足せない（seo-editor の提案: URL を数えない。scripts/ の変更なのでユーザーの判断が要る）
- kubernetes-1-38-dra-partitionable-devices はリンク元が無いまま
- 検証の補助コード（verify/ の controls/ と layout-synthetic/）は publisher の決まりでコミットの対象外。REPORT.md には名前だけが残る
- GitHub の API と releases は全件 403。リリース情報は公式ブログと Phoronix などで補った
- reddit は RSS が取れず、ダイジェストと HN で代替

# SEO の変更（2026-12-27）

Search Console の数値は無し（has_gsc: false）。title・description・keyword・見出しは変えていない。`updated` も変えていない（内部リンクの追加だけ）。

## deterministic-torrent-infohash-open-weight-models
- なぜ: 新しい記事 sev-snp-min-tcb-go-sev-guest への入口。AI モデルを扱う基盤と、中身の検証という点が共通（関係の強さは中程度）。cooling_down だが、入口の追加は対象外の扱い。
- before: 「まとめ」は3項目の箇条書きで終わり。
- after: 末尾に1文追加「AI の推論に使う機密 VM を受け入れる前の検査は、[SEV-SNPの最小TCBをどの値にするか Mior対策を実機なしで検査](/articles/sev-snp-min-tcb-go-sev-guest)で扱っています。」

## git-3-sha256-default-migration
- なぜ: 新しいページ gitlab-2017-database-outage-replay への入口。Git を預かるサービスの話題が共通（相手のページはこの記事へリンク済み）。cooling_down だが、入口の追加は対象外の扱い。
- before: 「活かし方」は移行の注意の段落で終わり。
- after: 末尾に1文追加「Git を預かるサービスの障害は、[GitLab障害（2017年）を当時の情報だけでたどる 本番データはなぜ消えたのか](/explore/gitlab-2017-database-outage-replay)で体験できます。」

## 変更しなかった候補
- kubernetes-1-38-dra-partitionable-devices の「孤立」（score 2）: link_candidates が空で、関係が深く cooling_down でないリンク元が無いため、今回は解消していない。新記事への入口を置く案も試したが、本文が 5101 文字になり上限 5,000 を超えたので元に戻した。
- sev-snp-min-tcb-go-sev-guest: 公開直後（cooling_down）。本文が上限に近いため触っていない。nextjs-16-5-go-support への候補は、共通点が Go 言語だけなので張らない。
- ほかの記事: score 0 または cooling_down。

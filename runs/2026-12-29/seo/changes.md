# SEO の変更 2026-12-29

Search Console の数値は無い回（gsc.json なし）。過去の変更の効果（past_effects）も無し。
直した既存記事は 1 本。title・description・keyword・見出し・updated は変えていない。

## git-3-sha256-default-migration（新しい記事への入口）
- 何を: まとめ（活かし方）の末尾に内部リンクを1文追加。
- なぜ: 新記事 openssh-10-7-default-key-post-quantum への入口がなく孤立していた。暗号まわりの既定が変わる点が共通。
- before: （なし）
- after: 既定の方式が変わる例は SSH の鍵にもあり、[OpenSSH 10.7の既定の鍵はP-384 旧版との互換を実測](/articles/openssh-10-7-default-key-post-quantum)で新旧の版のログインを確かめています。

## 直さなかった候補
- kubernetes-1-38-dra-partitionable-devices（孤立）: link_candidates が空で、GPU 分割や Kubernetes を扱う記事がほかに無い。関係の薄いリンクは張らなかった。
- typescript-7-1-vs-7-0-benchmark（内部リンク 1 本）: nextjs-16-5-go-support へのリンクを1文足すと本文が 5106 文字になり、check_article.py の上限 5000 を超えるため元に戻した。本文を削ってまで足すことはしなかった。

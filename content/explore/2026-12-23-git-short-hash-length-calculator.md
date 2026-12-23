---
type: explore
series: mini-tools
title: Gitの短縮ハッシュは何桁あれば安全？ コミット数から計算するツール
slug: git-short-hash-length-calculator
date: 2026-12-23
description: Gitの短縮ハッシュが7桁で足りるかを、コミット数と将来の増え方から計算するツールです。必要な桁数、重なる確率、Gitの自動設定が選ぶ桁数を並べて確かめられます。
keyword: Git 短縮ハッシュ 何桁
tags: [git, ハッシュ, バージョン管理, 計算ツール]
stack: [git 2.43.0, JavaScript, Python 3]
sources:
  - https://git-scm.com/docs/git-config
  - https://git-scm.com/docs/git-rev-parse
  - https://git-scm.com/docs/git-count-objects
  - https://git-scm.com/docs/hash-function-transition
  - https://git-scm.com/book/en/v2/Git-Tools-Revision-Selection
  - https://github.com/git/git/commit/e6c587c733b4634030b353f4024794b08bc86892
  - https://raw.githubusercontent.com/git/git/v2.43.0/object-name.c
  - https://lkml.iu.edu/hypermail/linux/kernel/2412.0/07364.html
  - https://people.kernel.org/kees/colliding-with-the-sha-prefix-of-linuxs-initial-git-commit
  - https://en.wikipedia.org/wiki/Birthday_problem
---

![コミット数から、短縮ハッシュに必要な桁数と重なる確率を計算する](widget:calculator)

`git log --oneline` に出る短い ID は、{{ハッシュ|データの中身から計算した、決まった長さの値。Git ではコミットなどの ID に使う}}の先頭だけを切り出したものです。Git は表示する時点で重ならない長さに伸ばすので、今日の画面で困ることはほとんどありません。

困るのは、チケットや手順書に書き写した後です。リポジトリが育つと、昔書いた 7 桁に当てはまるものが 2 つに増えることがあります。

## 答えの選び方

「避けたいこと」で桁数が大きく変わります。

| 避けたいこと | 向いている場面 |
|---|---|
| 1 組でも重なる | 短い ID をスクリプトやデータベースのキーに使う |
| 書いた 1 つが重なる | 人が読むチケットやメモに、ときどき書く |

例の 1 万コミット（2 倍に増える想定）では、1 組も重ならないようにするなら 11 桁です。書いた 1 つだけを見るなら、7 桁でも重なる確率は 0.06% です。

機械に渡すなら、短くせず全桁を使うのが確実です。

## 計算のしかた

数えるのはコミットだけではありません。短い ID は、リポジトリ内のすべての{{オブジェクト|Git が保存するデータの単位。コミット、フォルダー構成（tree）、ファイルの中身（blob）、タグの4種類}}の中で区別できる必要があります。

16 進数で d 桁なら、ID は 16 の d 乗通りあります。オブジェクトが n 個の時、確率は次の近似で出します。いわゆる{{誕生日問題|何人集まれば同じ誕生日の2人がいるか、という確率の問題。直感より少ない人数で重なる}}の式です。

```text
1 組でも重なる確率     = 1 - exp( -n(n-1) / (2 × 16^d) )
書いた 1 つが重なる確率 = 1 - exp( -(n-1) / 16^d )
```

許せる確率を下回る、いちばん小さい d が答えです。7 桁より小さくなった時は 7 桁と表示します。

コミット数を入れた時は、8 倍してオブジェクト数にします。Linus Torvalds 氏が 2024 年 12 月に、Linux カーネルではコミットが全体の約 8 分の 1 だと書いているためです。1 回に触るファイルの数で比率は変わるので、正確に見たい時は `git count-objects -v` の数を入れてください。

## Git の自動設定との違い

`core.abbrev` を設定していなければ、Git は{{パック|多数のオブジェクトを1つにまとめて圧縮したファイル。git gc や clone の時に作られる}}に入ったオブジェクトの概数から桁数を決めます。ソースコードでは、個数を 2 進数で書いた時の桁数を半分にして切り上げ、下限を 7 にしています。

手元の git 2.43.0 で、中身の違うファイルだけを入れたリポジトリを作って確かめました。16,383 個では 7 桁、16,384 個で 8 桁に変わります。30 万個では 10 桁でした。

30 万個のリポジトリで、先頭が同じになる組も数えました。

| 桁数 | 実際に重なった組 | 計算上の期待値 |
|---|---|---|
| 7 | 161 | 167.6 |
| 8 | 9 | 10.5 |
| 9 | 1 | 0.65 |

重なった 7 桁を `git cat-file` に渡すと `short object ID 646cc3b is ambiguous` と出て止まりました。同じものを `git rev-parse --short=7` で出すと、8 桁に伸びて返ってきます。`--short` の数字は「最低でも何桁か」という指定です。

自動設定は今の個数だけを見て、後から増える分は足しません。長く残る場所に書くなら、上のツールの桁数を `--short=11` のように渡すか、`git config core.abbrev 11` で決めておけます。

## 前提と限界

- ハッシュの値が偏りなく散らばるという前提の、確率の計算です。表示された桁数でも、重ならない保証はありません。
- わざと作る重なりは防げません。Kees Cook 氏は 2024 年 12 月、Linux の最初のコミットと先頭 12 桁が同じコミットを、GPU 1 枚で約 6 時間かけて作っています。
- SHA-256 に変えても、同じ桁数に切れば偶然の重なりやすさは同じです。全体が 40 桁から 64 桁に伸びても、使う部分の通り数が変わらないからです。30 万個の ID を SHA-256 で計算し直すと、先頭 7 桁の重なりは 171 組で、SHA-1 の 161 組と近い数でした。移行の話は[Git 3.0のSHA-256既定化を先取り 2.43で互換性と容量を実測](/articles/git-3-sha256-default-migration)に書いています。
- 他の種類のオブジェクトと重なっただけなら、コミットを探している人には区別がつきます。その分、このツールの答えは厳しめです。

## まとめ

- まず `git count-objects -v` で自分のリポジトリの数を見て、上の欄に入れてみてください。
- 人が読む場所では、短い ID にコミットの件名を添えておくと、重なっても後から探せます。

## 参考リンク

- [git-config（core.abbrev）](https://git-scm.com/docs/git-config)
- [git-rev-parse（--short）](https://git-scm.com/docs/git-rev-parse)
- [git-count-objects](https://git-scm.com/docs/git-count-objects)
- [Git hash function transition（SHA-1 は 40 桁、SHA-256 は 64 桁）](https://git-scm.com/docs/hash-function-transition)
- [Pro Git: Revision Selection（短い ID の説明）](https://git-scm.com/book/en/v2/Git-Tools-Revision-Selection)
- [既定の桁数をオブジェクト数から決める変更（git のコミット）](https://github.com/git/git/commit/e6c587c733b4634030b353f4024794b08bc86892)
- [git 2.43.0 の object-name.c（桁数を決める処理）](https://raw.githubusercontent.com/git/git/v2.43.0/object-name.c)
- [Linus Torvalds 氏のメール（2024年12月5日、カーネルの個数と桁数）](https://lkml.iu.edu/hypermail/linux/kernel/2412.0/07364.html)
- [Kees Cook 氏: 12 桁が重なるコミットを作った記録](https://people.kernel.org/kees/colliding-with-the-sha-prefix-of-linuxs-initial-git-commit)
- [Birthday problem（確率の近似式）](https://en.wikipedia.org/wiki/Birthday_problem)

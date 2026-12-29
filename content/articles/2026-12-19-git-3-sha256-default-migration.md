---
title: Git 3.0のSHA-256既定化を先取り 2.43で互換性と容量を実測
keyword: Git SHA-256
slug: git-3-sha256-default-migration
date: 2026-12-19
level: 初級
description: Git 3.0で新規リポジトリの既定がSHA-256になる予定です。Git SHA-256のリポジトリをgit 2.43で作り、IDの長さ、SHA-1側とのfetch/pushの失敗、容量の増え方を実測しました。
category: devtools
tags: [git, sha-256, バージョン管理, セキュリティ]
stack: [git 2.43.0, Linux x86_64, Bash, sha256sum]
sources:
  - https://git-scm.com/docs/BreakingChanges
  - https://phoronix.com/news/Git-2.98-rc0
verify_dir: runs/2026-12-19/verify/git-3-sha256-default-migration
---

> **この記事のポイント**
> - Git 3.0 では、新しく作るリポジトリの{{ハッシュ|データから決まった長さの値を計算する方法。中身が1文字違うと値が大きく変わる}}が SHA-1 から SHA-256 に変わる予定です。
> - 手元の git 2.43 で試すと、**SHA-1 と SHA-256 のリポジトリ間では fetch も push も失敗**しました。
> - 社内の Git サーバーや {{CI|コードを push するたびにビルドやテストを自動で走らせる仕組み}}、Git を内部で使うツールを持つ人は、3.0 の前に 64 桁の ID を扱えるか点検しておくと安心です。

## 解説：Git SHA-256 が新規リポジトリの既定になる

Git の公式文書 BreakingChanges には、Git 3.0 で新規リポジトリの既定を SHA-256 にする予定が書かれています。Git SHA-256 の対応自体は以前からあり、`--object-format=sha256` を付ければ今の版でも作れます。

理由として文書が挙げるのは、NIST による 2011 年の SHA-1 非推奨化と、SHAttered（2017 年）や Shambles（2020 年）といった{{衝突攻撃|中身の違う2つのデータから同じハッシュ値を作り出す攻撃}}です。一方で「sha1 形式を廃止する予定は今のところない」とも明記しています。ライブラリやホスティングサービスの対応が前提条件だとも書かれています。

Phoronix（2026 年 11 月 30 日）によると、2.56 の次の版は 2.98-rc0 で、Git 3.0 の 3 つ前のリリースと位置づけられています。3.0 では既定ブランチ名 main、{{reftable|ブランチやタグの情報をまとめて1つの形式で保存する、Git の新しい参照の保存方式}}の既定化、Rust 必須化も予定されています。

検証には手元の git 2.43.0 を使いました。2.98-rc0 のソースは取得できなかったため、3.0 や 2.98 の実際の既定値や警告文は確かめていません。以下は「3.0 で既定になる SHA-256 リポジトリを、今の Git で作って調べた結果」です。

## 技術のしくみ：中身のハッシュがそのまま ID になる

![同じファイルから SHA-1 では40桁、SHA-256 では64桁の別の ID ができ、形式が違うリポジトリ同士はやり取りできない流れ](fig:how-it-works)

Git はファイルやコミットを{{オブジェクト|Git が .git フォルダーの中に保存するデータの単位。ファイル本体、フォルダー構成、コミット、タグの4種類がある}}として保存します。ファイル本体を入れるオブジェクトは{{blob|ファイルの中身だけを保存する Git のオブジェクト。ファイル名は持たない}}と呼びます。その ID は「型 サイズ\0 中身」をハッシュした値です。

- SHA-1 なら 20 バイト、16 進数で 40 桁。
- SHA-256 なら 32 バイト、16 進数で 64 桁。

ID を先頭だけに短くして書く時の桁数は、[Gitの短縮ハッシュは何桁あれば安全？ コミット数から計算するツール](/explore/git-short-hash-length-calculator)で確かめられます。

ID は中身から計算されるので、同じファイルでも形式が違えば ID はまったく別になります。コミットは親コミットの ID も含むため、履歴全体の ID が変わります。中身のハッシュを ID にする考え方は、[torrentのinfohashを決定的にする仕様 同じAIモデルで値がずれる理由を実測](/articles/deterministic-torrent-infohash-open-weight-models)で扱った infohash と同じ発想です。

![これまでの SHA-1 リポジトリと Git 3.0 で既定になる SHA-256 リポジトリの、.git/config と ID の長さの違い](fig:before-after)

リポジトリがどちらの形式かは `.git/config` に記録されます。SHA-256 では {{repositoryformatversion|リポジトリの形式の版を表す数字。拡張（extensions）を使うと 1 になり、SHA-256 では必ず 1}} が 1 になり、`[extensions]` に `objectformat = sha256` が入ります。

## 実践：SHA-1 と SHA-256 のリポジトリを並べて比べる

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Linux 6.18.44 x86_64 |
| Git | 2.43.0（この版だけで確認） |
| シェル | Bash |
| 比較用 | sha1sum / sha256sum（coreutils） |
| 未検証 | Git 2.98-rc0 / 3.0、GitHub などのホスティング、HTTP/SSH 越しの通信 |

### 手順

1. 比較用のスクリプトを保存します。同じ内容・同じ日時で 2 つのリポジトリを作り、ID と相互のやり取りを確かめます。

```{ .bash title="sha256_demo.sh" }
#!/usr/bin/env bash
# SHA-1 と SHA-256 のリポジトリを作って比べる（git 2.43.0 で確認）
set -u
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1  # 手元の設定（署名など）の影響を除く
D=${1:-/tmp/sha-demo}; rm -rf "$D"; mkdir -p "$D"; cd "$D"
export GIT_AUTHOR_NAME=demo GIT_AUTHOR_EMAIL=demo@example.com
export GIT_COMMITTER_NAME=demo GIT_COMMITTER_EMAIL=demo@example.com
export GIT_AUTHOR_DATE='2026-12-19T08:00:00+09:00' GIT_COMMITTER_DATE='2026-12-19T08:00:00+09:00'

for fmt in sha1 sha256; do
  git init -q --object-format=$fmt -b main repo-$fmt
  echo 'hello git 3.0' > repo-$fmt/README.md
  git -C repo-$fmt add README.md
  git -C repo-$fmt commit -q -m init
done

echo '== 1. objectformat の確認'
for fmt in sha1 sha256; do
  echo "repo-$fmt: rev-parse=$(git -C repo-$fmt rev-parse --show-object-format)"
  grep -A3 '\[core\]' repo-$fmt/.git/config | grep -E 'repositoryformatversion'
  grep -A1 '\[extensions\]' repo-$fmt/.git/config | tail -1
done

echo '== 2. 同じ内容のハッシュ（blob と commit）'
for fmt in sha1 sha256; do
  b=$(git -C repo-$fmt rev-parse HEAD:README.md); c=$(git -C repo-$fmt rev-parse HEAD)
  echo "$fmt blob=$b (${#b}桁)"; echo "$fmt commit=$c (${#c}桁)"
done
echo "手計算 sha256('blob 14\\0...'): $(printf 'blob 14\0hello git 3.0\n' | sha256sum | cut -c1-64)"
echo "手計算 sha1  ('blob 14\\0...'): $(printf 'blob 14\0hello git 3.0\n' | sha1sum | cut -c1-40)"

echo '== 2b. 環境変数で Git 3.0 の既定を先取り'
GIT_DEFAULT_HASH=sha256 git init -q -b main repo-env
echo "GIT_DEFAULT_HASH=sha256 で init: $(git -C repo-env rev-parse --show-object-format)"

echo '== 3. 異なる形式間の fetch / push / clone'
git -C repo-sha1 fetch ../repo-sha256 main 2>&1 | head -3
git -C repo-sha256 push ../repo-sha1 main:other 2>&1 | head -3
git clone -q repo-sha256 clone-of-sha256 2>&1 | head -3
echo "clone-of-sha256: $(git -C clone-of-sha256 rev-parse --show-object-format)"

echo '== 4. 既存リポジトリの形式は init で変えられるか'
git -C repo-sha1 init --object-format=sha256 2>&1 | head -2
```

最初は手元の {{commit.gpgsign|コミットに電子署名を自動で付ける Git の設定。署名がコミットの中身に入る}} が効いて、コミット ID が毎回変わりました。そこで冒頭で個人設定を読まないようにしています。

2. スクリプトを実行します。

```bash
bash sha256_demo.sh /tmp/sha-demo
```

3. 出力を確かめます。

```text
== 1. objectformat の確認
repo-sha1: rev-parse=sha1
	repositoryformatversion = 0
repo-sha256: rev-parse=sha256
	repositoryformatversion = 1
	objectformat = sha256
== 2. 同じ内容のハッシュ（blob と commit）
sha1 blob=4ed453da0530ba585fc1b81792f7c46da956a353 (40桁)
sha1 commit=fd047ea92a1fe8a201851ba9732c5db73b39aa81 (40桁)
sha256 blob=1b689734076468bf371bf7dc8e9f23cf2611eb124e092c08383958e6a68d8f67 (64桁)
sha256 commit=10441118c4a7129166e3ac60f6b2e019c3f9f26840d8a3ea319a5248a6ce816e (64桁)
手計算 sha256('blob 14\0...'): 1b689734076468bf371bf7dc8e9f23cf2611eb124e092c08383958e6a68d8f67
手計算 sha1  ('blob 14\0...'): 4ed453da0530ba585fc1b81792f7c46da956a353
== 2b. 環境変数で Git 3.0 の既定を先取り
GIT_DEFAULT_HASH=sha256 で init: sha256
== 3. 異なる形式間の fetch / push / clone
fatal: mismatched algorithms: client sha1; server sha256
fatal: the receiving end does not support this repository's hash algorithm
fatal: the remote end hung up unexpectedly
clone-of-sha256: sha256
== 4. 既存リポジトリの形式は init で変えられるか
fatal: attempt to reinitialize repository with different hash
```

同じスクリプトを別のフォルダーでもう一度実行し、出力が完全に一致することも確かめました。

4. SHA-1 と SHA-256 を相互に変換する拡張 {{compatObjectFormat|1つのリポジトリで SHA-1 と SHA-256 の両方の ID を扱うための拡張設定}} を、2.43 の SHA-256 リポジトリで設定してみます。

```bash
git config extensions.compatObjectFormat sha1
```

設定のあとにコミットしようとすると、次のエラーで止まりました。

```text
fatal: unknown repository extension found:
	compatobjectformat
```

### 結果

| 確かめたこと | git 2.43.0 での結果 |
|---|---|
| ID の長さ | SHA-1 は 40 桁、SHA-256 は 64 桁 |
| 同じファイルの ID | 形式ごとに別の値。`sha256sum` の手計算と一致 |
| `GIT_DEFAULT_HASH=sha256` | 付けて init すると SHA-256 になる |
| SHA-1 側から SHA-256 を fetch | `mismatched algorithms` で失敗 |
| SHA-256 側から SHA-1 へ push | `does not support this repository's hash algorithm` で失敗 |
| SHA-256 リポジトリの clone | 成功。clone 先も自動で SHA-256 |
| init のやり直しで形式を変える | `attempt to reinitialize repository with different hash` で不可（作り直しによる変換は未検証） |
| compatObjectFormat | 2.43 は拡張を知らず、そのリポジトリで commit も動かなくなった |

compatObjectFormat の件は少し焦りました。設定を消せば戻る見立てですが、戻るかは確かめていません。古い Git が混ざる環境では、この設定を気軽に入れないほうがよさそうです。

容量と速度も比べました。500 バイトのランダムなテキストを 20,000 個（中身の合計は約 10MB、ディスク使用量では 79MB）用意しました。自動の{{gc|不要なデータを片付け、オブジェクトを pack ファイルにまとめる Git のコマンド}}を止めて 3 回測っています。

| 項目 | SHA-1 | SHA-256 | 増え方 |
|---|---|---|---|
| add + commit | 0.934〜0.945 秒 | 0.902〜0.969 秒 | 誤差の範囲 |
| git gc | 1.87〜1.95 秒 | 1.86〜2.03 秒 | 誤差の範囲 |
| {{pack|多数のオブジェクトを圧縮して1つにまとめたファイル}}の .idx | 561,128 B | 801,176 B | +42.8% |
| .git/index | 1,520,069 B | 1,760,093 B | +15.8% |
| .pack 本体 | 5,598,329 B | 5,844,037 B | +4.4% |

この規模では**速度の差は見えず、増えたのは ID を並べて持つファイル**でした。{{.idx|pack ファイルの中でオブジェクトがどこにあるかを ID 順に記録した索引ファイル}} の増分 240,048 B は、20,002 個のオブジェクト × 12 B（32 B − 20 B）と末尾のチェックサム 2 本分の差にぴったり一致します。

## まとめ

- Git 3.0 では新規リポジトリが SHA-256 になる予定で、既存の SHA-1 リポジトリは廃止されません。
- 2.43 では、形式の違うリポジトリ同士の fetch や push はできませんでした。
- 速度の差は見えず、容量は ID を持つファイルが中心に増えました。
- まずは `GIT_DEFAULT_HASH=sha256` で試験用のリポジトリを作り、自分の CI やツールに通してみてください。

### 活かし方

一番すぐ使えるのは、Git を内部で使う社内システムの点検です。CI、デプロイツール、{{静的サイトジェネレーター|Markdown などの原稿から HTML ファイルを一括で作る道具}}、ドキュメント管理などが対象です。コミット ID を 40 桁固定で保存する DB の列や、正規表現での ID チェックは、64 桁で壊れる可能性があります。

点検の手順は、今回のスクリプトで作った SHA-256 リポジトリを各ツールに読ませるだけです。`git rev-parse --show-object-format` で形式を判定できるので、ツール側で分岐を書くのも簡単です。

小さなプロダクトとしては、組織内のリポジトリとツールを走査し「SHA-256 で動かない箇所」を一覧にする点検サービスに使えそうです（未検証）。署名やサプライチェーン検証、監査ログのように、ID の衝突しにくさが価値に直結する用途では、SHA-256 リポジトリへの切り替えを早めに検討する理由になります。既存の SHA-1 リポジトリは残したまま、新しく作る分から SHA-256 に寄せていく形になり、Git 3.0 の既定化を前倒しで取り込めます。ただしホスティングや CI の対応はこの検証の範囲外なので、自分の環境で確かめてから移ってください。

Git を預かるサービスの障害は、[GitLab障害（2017年）を当時の情報だけでたどる 本番データはなぜ消えたのか](/explore/gitlab-2017-database-outage-replay)で体験できます。

既定の方式が変わる例は SSH の鍵にもあり、[OpenSSH 10.7の既定の鍵はP-384 旧版との互換を実測](/articles/openssh-10-7-default-key-post-quantum)で新旧の版のログインを確かめています。

## 参考リンク

- [Git - BreakingChanges](https://git-scm.com/docs/BreakingChanges)
- [Phoronix: Git 2.98-rc0](https://phoronix.com/news/Git-2.98-rc0)

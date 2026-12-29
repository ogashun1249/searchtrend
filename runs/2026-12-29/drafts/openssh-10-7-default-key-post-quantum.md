---
title: OpenSSH 10.7の既定の鍵はP-384 旧版との互換を実測
keyword: OpenSSH 10.7
slug: openssh-10-7-default-key-post-quantum
date: 2026-12-29
level: 初級
description: OpenSSH 10.7のssh-keygenは既定でP-384の鍵を作りますが、耐量子の鍵ではありません。今のEd25519が使えるか、新しい鍵で9.6と10.6に入れるかを45通りのログインで確かめました。
category: security
tags: [openssh, ssh, 耐量子暗号, linux]
stack: [OpenSSH 10.7, OpenSSH 10.6p1, OpenSSH 9.6p1, OpenSSL 3.0.13, Ubuntu 24.04]
sources:
  - https://www.openssh.com/txt/release-10.7
  - https://www.openssh.com/txt/release-10.6
  - https://www.openssh.org/pq.html
  - https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/
verify_dir: runs/2026-12-29/verify/openssh-10-7-default-key-post-quantum
---

> **この記事のポイント**
> - {{ssh-keygen|SSH で使う秘密鍵と公開鍵の組を作るコマンド。秘密鍵は手元に残し、公開鍵はサーバーに登録する}} が何も指定しないときに作る鍵が、{{Ed25519|短くて速い、広く使われてきた署名方式。256ビット級の楕円曲線を使う}}から {{ECDSA P-384|楕円曲線を使う署名方式 ECDSA のうち、384ビットの曲線を使うもの。量子計算機に耐える方式ではない}} に変わりました。
> - **新しい既定の P-384 は、{{耐量子|将来の大きな量子計算機でも破られにくいと考えられている性質}}の鍵ではありません**。耐量子の鍵は種類を指定して作ります。
> - 手元では、今ある Ed25519 の鍵も新しい P-384 の鍵も、9.6・10.6・10.7 のどのサーバーにも入れました。
> - 鍵を作るスクリプトを持つ人は、更新の前に種類とファイル名の指定を見直しておくと安心です。

## 解説：OpenSSH 10.7 で変わった既定の鍵

OpenSSH 10.7 が 2026 年 12 月 28 日に公開されました。OpenSSH は、離れたサーバーに安全にログインする {{SSH|通信を暗号化して、離れたコンピューターを操作するための決まり}} の代表的なソフトです。[リリースノート](https://www.openssh.com/txt/release-10.7)に載っている鍵まわりの変更のうち、主なものを挙げます。

- `ssh-keygen` の既定が Ed25519 から ECDSA P-384 に変わった。
- 耐量子の新しい鍵 `mldsa87-p384` が加わった。
- 公開鍵の署名方式を選ぶ既定の優先順が、耐量子の複合方式を先にする並びに変わった。

開発チームは、耐量子の方式へできるだけ早く移す方針です。すぐ移せない所では、安全の余裕がより大きい従来の方式をつなぎに使います。P-384 はこの「つなぎ」に当たります。

リリースの間隔も当面短くなります。AI が見つけたものを含む、大量のセキュリティの不具合報告を受け、修正を早く届けるためです。

10.7 自体にも、セキュリティ修正が多数入っています。リリースノートは、先頭の3件を除けば影響は限られると説明しています。鍵を作り直すかどうかと、OpenSSH 本体を更新するかどうかは別の話です。修正の中身は、手元では試していません。

配布ファイルは 10.7p1 という名前ですが、`ssh -V` は 10.7p2 と表示します。手元でも 10.7p1 をビルドして、10.7p2 と表示されました。リリースノートによると手違いで、両方の名前で配られているものは同じです。

## 技術のしくみ：鍵の出番は接続の中で3か所

![SSH の接続で、鍵交換・ホスト鍵・ユーザーの鍵がそれぞれどこで使われるか](fig:how-it-works)

「SSH が耐量子か」は、次の3か所に分けて考えます。

| 場所 | 役割 | 10.7 どうしの既定（手元） |
|---|---|---|
| {{鍵交換|通信を暗号化するための使い捨ての鍵を、接続のたびに両者で作る手順}} | 通信の中身を隠す | `mlkem768x25519-sha256`（耐量子） |
| {{ホスト鍵|サーバーが本物だと示すための鍵。サーバー側に置かれる}} | サーバーを確かめる | `ssh-mldsa44-ed25519`（耐量子） |
| ユーザーの鍵 | 利用者を確かめる | P-384（耐量子ではない） |

`ssh-keygen` の既定が関わるのは、3行目だけです。秘密鍵は手元に残し、対になる公開鍵をサーバーに登録して使います。

ホスト鍵の行は、初めてつなぐ相手の場合です。ここには、先ほどの署名の優先順の変更が効いています。同じ 10.7 のサーバーでも、10.6 からつなぐと従来の `ssh-ed25519` が選ばれました。

急ぐ度合いも違います。[公式の説明](https://www.openssh.org/pq.html)によると、鍵交換が破られると、今のうちに保存された通信が将来読まれます。一方、ユーザーの鍵などの{{署名|秘密鍵を持つ本人だと証明する電子的な印。公開鍵で確かめられる}}には、過去の通信がさかのぼって読まれる危険はありません。大きな量子計算機ができる前に、入れ替えを終えればよいという整理です。

![10.6 までと 10.7 で、ssh-keygen が作る鍵の種類とファイル名の違い](fig:before-after)

耐量子の鍵は2種類あります。どちらも、耐量子の {{ML-DSA|米国の標準化機関 NIST が標準にした、量子計算機に耐えるとされる署名方式}} と従来の署名を組み合わせた{{複合署名|2つの方式の署名を1組にしたもの。片方が破られても、もう片方で守る考え方}}です。

- `mldsa44-ed25519`: 10.6 で正式に使えるようになった。
- `mldsa87-p384`: 10.7 で追加。安全の余裕がより大きい。

## 実践：OpenSSH 10.7 で4種類の鍵を作ってログインする

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Ubuntu 24.04.5 LTS（x86_64、4 vCPU） |
| OpenSSH | 10.7p1・10.6p1・9.6p1。3版とも公式ソースから同じ指定でビルド |
| ビルド | gcc 13.3.0、make、OpenSSL 3.0.13（libssl-dev）、zlib1g-dev |
| 接続先 | 同じマシンの中（127.0.0.1）だけ |

ここでの 9.6p1 は公式ソースのままで、Ubuntu のパッケージではありません。Ubuntu の 9.6p1 には独自の修正が入るため、結果が同じとは限りません。

### 手順

普段の SSH には触れず、`~/sshtry` の中だけで試します。筆者は root で実行しました。一般ユーザーでの動作は未確認です。

1. 作業ディレクトリを作って移動します。

```bash
mkdir -p ~/sshtry && cd ~/sshtry
```

2. ソースを取得します（`~/sshtry` で実行）。

```bash
curl -fLO https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/openssh-10.7p1.tar.gz
```

3. ファイルが本物か、{{SHA256|データから256ビットの値を計算する方式。値が一致すれば、中身も同じファイルだと確かめられる}} の値を照合します（`~/sshtry` で実行）。

```bash
openssl dgst -sha256 -binary openssh-10.7p1.tar.gz | base64
```

リリースノートにある次の値と一致すれば進みます。

```text
FvkQB64LlzC6+qLV8uzwheA+gV0sQoPDJbS/uyDRJGA=
```

4. 展開して、中に移動します。

```bash
tar xzf openssh-10.7p1.tar.gz && cd openssh-10.7p1
```

5. 専用の場所に入れる設定をします（`~/sshtry/openssh-10.7p1` で実行）。

```bash
P=~/sshtry/10.7; ./configure --prefix=$P --sysconfdir=$P/etc --with-privsep-path=$P/empty --with-privsep-user=nobody --with-pid-dir=$P/run
```

6. ビルドして入れます。手元のビルドは 44 秒でした。

```bash
make -j4 && make install-nokeys
```

7. 次のスクリプトを `~/sshtry/try-keys.sh` として保存します。鍵は一時的な場所に作り、終わると消えます。

```{ .bash title="~/sshtry/try-keys.sh" }
#!/bin/bash
# OpenSSH の鍵の種類を並べ、localhost の専用 sshd にログインして確かめる
# 使い方: SSH_PREFIX=~/sshtry/10.7 bash try-keys.sh
set -eu
umask 077
P=${SSH_PREFIX:?ビルドした OpenSSH の prefix を指定}
PORT=${PORT:-22222}
D=$(mktemp -d)                     # 鍵は一時ディレクトリに置き、終了時に消す
SSHD_PID=
trap '[ -z "$SSHD_PID" ] || kill "$SSHD_PID"; rm -rf "$D"' EXIT

"$P/bin/ssh" -V
# 1. 種類を指定しないときの既定
"$P/bin/ssh-keygen" -q -N '' -f "$D/default"
echo "既定の鍵: $(cut -d' ' -f1 "$D/default.pub")"

# 2. 種類を指定して作る
types="ed25519 ecdsa mldsa44-ed25519 mldsa87-p384"
for t in $types; do "$P/bin/ssh-keygen" -q -N '' -C test -t "$t" -f "$D/$t"; done
cat "$D"/*.pub > "$D/authorized_keys"

# 3. 127.0.0.1 だけで待つ専用の sshd
"$P/bin/ssh-keygen" -q -N '' -t mldsa87-p384 -f "$D/hostkey"
cat > "$D/sshd_config" <<EOF
Port $PORT
ListenAddress 127.0.0.1
HostKey $D/hostkey
AuthorizedKeysFile $D/authorized_keys
PidFile none
StrictModes no
PasswordAuthentication no
KbdInteractiveAuthentication no
EOF
"$P/sbin/sshd" -D -e -f "$D/sshd_config" 2> "$D/log" &
SSHD_PID=$!
sleep 1

# 4. 大きさ、署名、ログイン
for t in $types; do
  sig=$(echo hello | "$P/bin/ssh-keygen" -Y sign -f "$D/$t" -n file 2>/dev/null | wc -c)
  r=$("$P/bin/ssh" -F /dev/null -p "$PORT" -i "$D/$t" \
    -o IdentitiesOnly=yes -o IdentityAgent=none -o BatchMode=yes \
    -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile="$D/known_hosts" \
    -o LogLevel=ERROR "$(id -un)@127.0.0.1" 'echo OK' || true)
  echo "$t 公開鍵=$(wc -c < "$D/$t.pub") 署名=$sig ログイン=${r:-NG}"
done
grep '^Accepted publickey' "$D/log"
```

8. 実行します。

```bash
cd ~/sshtry && SSH_PREFIX=~/sshtry/10.7 bash try-keys.sh
```

### 結果

```text
OpenSSH_10.7p2, OpenSSL 3.0.13 30 Jan 2024
既定の鍵: ecdsa-sha2-nistp384
ed25519 公開鍵=86 署名=294 ログイン=OK
ecdsa 公開鍵=210 署名=476 ログイン=OK
mldsa44-ed25519 公開鍵=1854 署名=5365 ログイン=OK
mldsa87-p384 公開鍵=3647 署名=10218 ログイン=OK
```

このあとに、サーバー側の記録が4行出ます。大きさの単位はバイトです。`mldsa87-p384` の署名は、回によって数バイト変わりました。

#### 新旧の版でログインできるか

3版のクライアントと3版のサーバーを、{{RSA|大きな数の素因数分解の難しさを使う、古くからある公開鍵暗号}} を含む5種類の鍵で総当たりしました。45 通りのうち 32 通りが成功です。

| 鍵の種類 | ログインできた組み合わせ |
|---|---|
| Ed25519、P-384、RSA 3072 | 9.6・10.6・10.7 のすべて |
| `mldsa44-ed25519` | 両側が 10.6 か 10.7 |
| `mldsa87-p384` | 両側が 10.7 |

9.6 と 10.6 で作った Ed25519 の鍵も、10.7 でそのまま使えました。**この範囲では、更新のために鍵を作り直す必要はありませんでした**。

#### 詰まりやすい所

サーバーが鍵の種類を知らないと、利用者の画面には次の1行しか出ません。この1行だけでは、鍵の登録忘れと見分けがつきません。

```text
root@127.0.0.1: Permission denied (publickey).
```

原因は、サーバー側の {{sshd|SSH の接続を待ち受ける、サーバー側のプログラム}} の記録に出ます。

```text
userauth_pubkey: unsupported public key algorithm: ssh-mldsa87-p384 [preauth]
```

ほかに2つ、気をつけたい点があります。

- 既定のファイル名も `id_ed25519` から `id_ecdsa` に変わります。昔の `id_ecdsa` があると、上書きするか聞かれます。
- 10.6 以前の `-t ecdsa` は 256 ビットの鍵を作ります。版をまたいで P-384 にそろえるなら、`-b 384` も付けます。

#### 速さ

ログイン1回の中央値は、4種類とも 135〜136 ミリ秒でした（各 60 回）。差はばらつきに埋もれ、どれが速いとは言えません。同じマシンの中の計測なので、実際のネットワークでは変わりえます。

増えたのは送信量です。1回のログインで、Ed25519 は 3,088 バイト、`mldsa87-p384` は 13,104 バイトを送りました。

## まとめ

- 使えている Ed25519 の鍵は、慌てて替えなくて済みそうです。
- 本体の更新は、鍵とは分けて考えます。10.7 の[セキュリティ修正の一覧](https://www.openssh.com/txt/release-10.7)で、自分の使い方に当たるものを確かめてください。
- 耐量子の鍵を試すなら、両側の版を確かめ、従来の鍵も残しておきます。
- 量子計算機への強さ、GitHub などの外部サービス、{{FIDO|USB などのセキュリティキーを使って本人確認をするための規格}} の鍵は確かめていません。
- まず次のコマンドで、普段の接続の鍵交換を見てください。`user@host` は自分の接続先に替えます。

```bash
ssh -v user@host true 2>&1 | grep 'kex: algorithm'
```

`mlkem768x25519` か `sntrup761x25519` で始まる名前なら、鍵交換は耐量子です。手元では、古い 9.6 が相手でも後者になりました。

### 活かし方

| 変更点 | 効く製品・運用 | 手元で確かめた出力の有無 |
|---|---|---|
| 既定の鍵とファイル名 | サーバー構築などの自動処理で鍵を作るスクリプト。`-t` と `-f` を明示する | あり（3版で比較） |
| 耐量子のユーザーの鍵 | 両側を更新できる社内サーバーや、社外から入るときの中継サーバー | あり（同じマシンの中のみ） |
| 新旧の鍵の並行登録 | 段階的な移行。{{authorized_keys|ログインを許す公開鍵を1行に1つずつ並べた、サーバー側のファイル}} に両方を書く | あり（9.6 は知らない行を飛ばし、従来の鍵で通した） |
| 次の版での古い鍵交換の無効化 | 古い機器や組み込みの SSH との接続 | なし（予告のみ） |

小さな道具の種としては、各サーバーの sshd の版と `authorized_keys` を読み、耐量子に移せる鍵を一覧にする棚卸しが作れそうです（未検証）。版と鍵の対応は、上の互換表が出発点になります。

暗号の既定が変わる動きは、[Git 3.0のSHA-256既定化](/articles/git-3-sha256-default-migration)とも重なります。SSH では、従来の署名を耐量子の署名へ少しずつ置き換える段階に入りました。

## 参考リンク

- [OpenSSH 10.7 リリースノート](https://www.openssh.com/txt/release-10.7)
- [OpenSSH 10.6 リリースノート](https://www.openssh.com/txt/release-10.6)
- [OpenSSH: Post-Quantum Cryptography](https://www.openssh.org/pq.html)
- [OpenSSH 移植版の配布元](https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/)

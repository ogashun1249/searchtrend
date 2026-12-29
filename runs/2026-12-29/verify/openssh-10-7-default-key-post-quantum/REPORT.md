---
topic: openssh-10-7-default-key-post-quantum
result: success
environment: Ubuntu 24.04.5 LTS（カーネル 6.18.44、x86_64、4 vCPU、Intel Xeon 2.10GHz）、gcc 13.3.0、OpenSSL 3.0.13、OpenSSH 10.7p1（ssh -V の表示は OpenSSH_10.7p2）・10.6p1・9.6p1 を公式ソースからビルド、Python 3.13.18（計測用）、libssl-dev 3.0.13-0ubuntu3.18、zlib1g-dev 1:1.3.dfsg-3.1ubuntu2.3
---
success は「localhost の中で、既定の変更・新しい鍵でのログイン・3つの版の互換を実行できた」という範囲。

## 試したこと
### 実行した
1. 公式配布元から 3 版のソースを取り、SHA256 と PGP 署名を照合して、同じ指定でビルドした（システムには入れていない）。
2. 種類を指定しない `ssh-keygen` が作る鍵を版ごとに比べた。
3. 10.7 で ed25519・ecdsa（P-384）・rsa 3072・mldsa44-ed25519・mldsa87-p384 の鍵を作り、大きさ、署名、時間を測った。
4. 127.0.0.1 に 3 版の sshd を立て、クライアント 3 版 × サーバー 3 版 × 鍵 5 種 = 45 通りのログインを試した。
5. 以前の版で作った Ed25519 の鍵、以前の known_hosts を 10.7 で使った。
6. 鍵交換が耐量子かどうかの確かめ方と、10.7 の警告を試した。

### 実行していない
- 脆弱性の再現、量子計算機への強さの評価、FIDO の鍵、証明書、GitHub などの外部サービスへの接続。
- ディストリビューションのパッケージ（Ubuntu の 9.6p1 は独自の修正が入る。ここの 9.6p1 は公式ソースのまま）。
- 実際のネットワーク越しの時間、ssh-agent 経由、OpenSSH 以外の実装。
- 次の版で予告されている変更（まだ出ていない）。

## 結果
- 既定の変更: 確認した。

| 版 | 種類を指定しない ssh-keygen | 既定のファイル名 | `-t ecdsa` だけのとき |
|---|---|---|---|
| 9.6p1 | ed25519 | id_ed25519 | 256 ビット |
| 10.6p1 | ed25519 | id_ed25519 | 256 ビット |
| 10.7 | ecdsa-sha2-nistp384 | id_ecdsa | 384 ビット |

- 複合署名の鍵での localhost ログイン: 動いた。sshd のログ: `Accepted publickey for root from 127.0.0.1 port 37674 ssh2: MLDSA87-P384 SHA256:...`
- 互換（45 通り中 32 通りが成功、13 通りが失敗）:

| クライアント → サーバー | ed25519 | ecdsa P-384 | rsa 3072 | mldsa44-ed25519 | mldsa87-p384 |
|---|---|---|---|---|---|
| 10.7 → 10.7 | 通る | 通る | 通る | 通る | 通る |
| 10.7 → 10.6 | 通る | 通る | 通る | 通る | 通らない |
| 10.7 → 9.6 | 通る | 通る | 通る | 通らない | 通らない |
| 10.6 → 10.7 | 通る | 通る | 通る | 通る | 通らない |
| 10.6 → 10.6 | 通る | 通る | 通る | 通る | 通らない |
| 10.6 → 9.6 | 通る | 通る | 通る | 通らない | 通らない |
| 9.6 → 10.7 / 10.6 / 9.6 | 通る | 通る | 通る | 通らない | 通らない |

失敗の出方は2つある。
```text
（サーバーが種類を知らない。クライアントに出るのはこの1行だけ）
root@127.0.0.1: Permission denied (publickey).
（そのとき sshd のログ）
userauth_pubkey: unsupported public key algorithm: ssh-mldsa87-p384 [preauth]

（クライアントが鍵を読めない）
Load key "keys/mldsa87": unknown or unsupported key type
root@127.0.0.1: Permission denied (publickey).
```

- 大きさ（バイト。鍵のコメントは `test`、署名は `ssh-keygen -Y sign` が出すファイル）:

| 種類 | 公開鍵の1行 | 秘密鍵ファイル | 署名ファイル | ログイン1回の送信 |
|---|---|---|---|---|
| ed25519 | 86 | 387 | 294 | 3,088 |
| ecdsa P-384 | 210 | 602 | 476 | 3,328 |
| mldsa44-ed25519 | 1,854 | 3,957 | 5,365 | 8,168 |
| mldsa87-p384 | 3,647 | 7,629 | 10,222（別の回は 10,218） | 13,104 |

- 時間（ミリ秒、中央値［5〜95 パーセンタイル］。**プロセスの起動を含む**。署名と検証は各 100 回、ログインは各 60 回、1回目の計測）:

| 種類 | 署名 | 検証 | ログイン（ユーザーの鍵を変える） | ログイン（ホスト鍵を変える） |
|---|---|---|---|---|
| ed25519 | 4.23［3.20–4.79］ | 4.25［3.40–4.83］ | 135.3［130.6–140.4］ | 135.5［130.9–140.7］ |
| ecdsa P-384 | 5.59［4.01–6.72］ | 5.20［3.89–6.02］ | 135.3［130.9–144.8］ | 138.9［134.8–144.0］ |
| mldsa44-ed25519 | 5.08［3.99–5.95］ | 4.52［3.52–5.25］ | 134.8［131.0–142.7］ | 136.4［131.2–144.6］ |
| mldsa87-p384 | 6.95［5.29–8.67］ | 5.87［4.64–6.69］ | 135.9［131.3–141.4］ | 139.6［135.4–148.0］ |

起動だけの目安（`ssh-keygen -lf`）は 3.93［2.94–4.90］。2回目の計測は log.md にある。ログインの差は幅に埋もれていて、鍵の種類で速い遅いとは言えない。

- 鍵交換の警告: 動いた。耐量子の方式を外した sshd に既定の 10.7 クライアントでつなぐと、ログインは通り、次が出た。
```text
** WARNING: connection is not using a post-quantum key exchange algorithm.
** This session may be vulnerable to "store now, decrypt later" attacks.
** The server may need to be upgraded. See https://openssh.com/pq.html
```

## 記事で使える事実（実測・確認済み）
実測:
- 種類を指定しない ssh-keygen は、10.6 までの Ed25519 から、10.7 で ECDSA P-384 に変わった。**新しい既定は耐量子の鍵ではない**。耐量子の鍵は `-t mldsa44-ed25519` か `-t mldsa87-p384` と指定する。
- 10.7 の既定の鍵（P-384）で、9.6p1・10.6p1 の sshd にログインできた。
- 9.6p1・10.6p1 で作った Ed25519 の鍵は、10.7 どうしのログインでそのまま使えた。
- mldsa87-p384 は 10.6p1 の sshd では通らない。mldsa44-ed25519 は 10.6p1 と 10.7 の間で通る。
- authorized_keys の先頭に知らない種類（mldsa）の行があっても、9.6p1 は後ろの行の ed25519・ecdsa・rsa で通した。種類の違う鍵を並べて登録できる。
- known_hosts に Ed25519 のホスト鍵がある相手には、10.7 クライアントもそのまま ssh-ed25519 を使い、警告なくつながった。
- 初めての相手では、10.7 クライアントは ssh-mldsa44-ed25519 を選び、9.6p1 が相手なら ecdsa-sha2-nistp384 を選んだ（10.6 と 9.6 のクライアントは ssh-ed25519）。
- 鍵交換は既定の設定で、10.6・10.7 どうしが `mlkem768x25519-sha256`、片方が 9.6 なら `sntrup761x25519-sha512@openssh.com`。古い 9.6 でも鍵交換は耐量子の方式になった。
- 10.7 の `ssh-keygen -A` は MLDSA44-ED25519 と MLDSA87-P384 のホスト鍵も作る（10.6 は前者だけ）。

リリースノートで確認（実行はしていない）:
- 公開日は 2026-12-28。移植版は手違いで「10.7p2」と名乗る。10.7p1 と 10.7p2 の tarball は同じもので、SHA256 も同じ。
- 方針は「できるだけ早く耐量子へ移す。すぐ移せない所は、余裕の大きい従来方式を当面使う」。P-384 は後者。
- 次の版では、クライアントの有限体 Diffie-Hellman と、サーバーの 384 ビット未満の素体の楕円曲線 Diffie-Hellman を既定で無効にする予定。これは鍵交換の話で、ユーザーの鍵の話ではない。
- 当面、バグ修正を早く届けるためにリリースの回数を増やす。

## 記事で使えるコード
`example/try-keys.sh`（47 行。一時ディレクトリに鍵を作り、127.0.0.1 だけの sshd を立て、終了時に両方消す。10.7 で実行済み。10.6 以前には mldsa87-p384 が無いので途中で止まる）。

実行結果:
```text
OpenSSH_10.7p2, OpenSSL 3.0.13 30 Jan 2024
既定の鍵: ecdsa-sha2-nistp384
ed25519 公開鍵=86 署名=294 ログイン=OK
ecdsa 公開鍵=210 署名=476 ログイン=OK
mldsa44-ed25519 公開鍵=1854 署名=5365 ログイン=OK
mldsa87-p384 公開鍵=3647 署名=10218 ログイン=OK
```

ビルド（システムに入れない）:
```bash
./configure --prefix=$P --sysconfdir=$P/etc --with-privsep-path=$P/empty --with-privsep-user=nobody --with-pid-dir=$P/run
make -j4 && make install-nokeys
```

自分の接続の鍵交換とホスト鍵を見る:
```bash
ssh -v user@host true 2>&1 | grep 'kex: '          # 実際に選ばれた方式
ssh -G host | grep -E '^(kexalgorithms|hostkeyalgorithms)'   # 提案する一覧
```

## 注意点・ハマりどころ
- 既定のファイル名も `id_ecdsa` に変わる。以前の `id_ecdsa` があると上書きの確認が出る。種類や `id_ed25519` の名前を前提にした自動化は、`-t` と `-f` を明示する。
- サーバーが新しい種類を知らないとき、クライアントには `Permission denied (publickey)` しか出ない。sshd のログの `unsupported public key algorithm` で見分ける。
- `KexAlgorithms` をクライアントで明示すると、耐量子でない方式でもクライアントの警告は出なかった（ソースの `sshconnect.c` でも、明示したときは警告しない条件になっている）。sshd のログには警告が残る。
- `ssh -Q kex` は対応している全部の一覧で、既定で使う一覧ではない。既定は `ssh -G` で見る。
- 10.7 の sshd は、`diffie-hellman-group14-sha256` だけを使うクライアントを `no matching key exchange method found` で断った。
- 「mldsa44-ed25519 の署名は ecdsa P-384 より速い」とは書けない。中央値の差は幅に埋もれる。
- ログインの約 135 ミリ秒は、`ssh -vvv` で見ると大半が3か所の待ちだった。暗号の計算の時間ではないという見立て（原因は調べていない）。
- 署名ファイルも古い版では検証できない。9.6p1 は mldsa の2種類とも、10.6p1 は mldsa87-p384 が `unknown or unsupported key type`。
- 次の版の「384 ビット未満の素体の楕円曲線」には、単独の curve25519-sha256 も入るという見立て（名指しはされていない）。複合の mlkem768x25519 は従来方式だけの鍵交換ではないので別。
- 試験は root で行った（作業環境の都合）。手元で試すときは普段のユーザーでよいはずだが、未確認。

## 参照した一次情報
- https://www.openssh.com/txt/release-10.7
- https://www.openssh.com/txt/release-10.6
- https://www.openssh.com/txt/release-9.6
- https://www.openssh.com/portable.html （署名鍵の指紋）
- https://www.openssh.org/pq.html （鍵交換の警告の説明。openssh.com/pq.html から転送）
- https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/

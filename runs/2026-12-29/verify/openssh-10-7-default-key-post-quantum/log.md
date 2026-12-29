# log（2026-12-28 UTC に実行。作業は /tmp/osshv、秘密鍵とバイナリはリポジトリに入れていない）

長い出力は要点だけに縮めた。`$O` は /tmp/osshv/opt。

## 1. 取得と照合
```
$ B=https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable
$ curl -sSLf -O $B/openssh-{10.7p1,10.6p1,9.6p1}.tar.gz（と .asc）
$ curl -sSLf -O https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/RELEASE_KEY.asc
$ openssl dgst -sha256 -binary openssh-<版>.tar.gz | base64
10.7p1 FvkQB64LlzC6+qLV8uzwheA+gV0sQoPDJbS/uyDRJGA=   （release-10.7 の記載と一致）
10.6p1 qdyVZd/+hkD2TYY80poyvEo9vewFZqf8RMXW7nZ9Xzk=   （release-10.6 の記載と一致）
9.6p1  kQIRwHJVqMWtZUORtA7lmABxDdgRndU2LeCThap6d3w=   （release-9.6 の記載と一致）
$ gpg --verify openssh-<版>.tar.gz.asc openssh-<版>.tar.gz    # 3版とも
gpg: Good signature from "Damien Miller <djm@mindrot.org>" [unknown]
Primary key fingerprint: 7168 B983 815A 5EEF 59A4  ADFD 2A3F 414E 7360 60BA
```
指紋は https://www.openssh.com/portable.html に書かれた 7168B983815A5EEF59A4ADFD2A3F414E736060BA と一致。
（最初に portable/RELEASE_KEY.asc を取ろうとして失敗。正しい場所は1つ上の階層）

## 2. ビルド（3版とも同じ指定、各 44 秒、make -j4）
```
$ ./configure --prefix=$P --sysconfdir=$P/etc --with-privsep-path=$P/empty --with-privsep-user=nobody --with-pid-dir=$P/run
$ make -j4 && make install-nokeys
OpenSSH_10.7p2, OpenSSL 3.0.13 30 Jan 2024
OpenSSH_10.6p1, OpenSSL 3.0.13 30 Jan 2024
OpenSSH_9.6p1, OpenSSL 3.0.13 30 Jan 2024
```

## 3. 種類を指定しない ssh-keygen
```
$ printf '/tmp/osshv/keys/def/<版>\n\n\n' | $O/<版>/bin/ssh-keygen
9.6p1 : Generating public/private ed25519 key pair. / Enter file ... (/root/.ssh/id_ed25519)  秘密 399 公開 89 バイト
10.6p1: Generating public/private ed25519 key pair. / Enter file ... (/root/.ssh/id_ed25519)  秘密 399 公開 89 バイト
10.7p1: Generating public/private ecdsa key pair.   / Enter file ... (/root/.ssh/id_ecdsa)    秘密 602 公開 213 バイト（ecdsa-sha2-nistp384）
$ ssh-keygen -t ecdsa（-b なし）のビット数
9.6p1 256 / 10.6p1 256 / 10.7p1 384
$ 既にある id_ecdsa と同じ名前を指定（10.7）
... already exists.
Overwrite (y/n)?
$ ssh-keygen -A
10.6p1: generating new host keys: RSA ECDSA ED25519 MLDSA44-ED25519
10.7p1: generating new host keys: RSA ECDSA ED25519 MLDSA44-ED25519 MLDSA87-P384
```

## 4. 鍵の種類（10.7、コメントは test）
```
$ ssh-keygen -q -N '' -C test -t <種類> -f <名前>; wc -c
ed25519          秘密  387  公開   86
ecdsa -b 384     秘密  602  公開  210
rsa -b 3072      秘密 2578  公開  558
mldsa44-ed25519  秘密 3957  公開 1854
mldsa87-p384     秘密 7629  公開 3647
10.6p1: mldsa44-ed25519 は作れた。mldsa87-p384 は unknown key type mldsa87-p384
9.6p1 : unknown key type mldsa44-ed25519 / unknown key type mldsa87-p384
```

## 5. ログイン（10.7 → 10.7、mldsa87-p384）
```
$ ssh -v -F /dev/null -p 22107 -i keys/mldsa87 -o IdentitiesOnly=yes -o IdentityAgent=none -o BatchMode=yes ... root@127.0.0.1 'echo LOGIN_OK; ...'
debug1: kex: algorithm: mlkem768x25519-sha256
debug1: kex: host key algorithm: ssh-mldsa44-ed25519
debug1: Server accepts key: keys/mldsa87 MLDSA87-P384 SHA256:Uk8bxxP78QM2icRLVlm9/0RdXHwBzv/Qv2L1ol9Qvek explicit
Authenticated to 127.0.0.1 ([127.0.0.1]:22107) using "publickey".
LOGIN_OK
（sshd 側）
Accepted publickey for root from 127.0.0.1 port 37674 ssh2: MLDSA87-P384 SHA256:Uk8bxxP78QM2icRLVlm9/0RdXHwBzv/Qv2L1ol9Qvek
```

## 6. 総当たり（クライアント -> サーバー | 鍵 | 終了コード | LOGIN_OK の数 | kex | ホスト鍵）
known_hosts は毎回空。ホスト鍵は 10.7 が 4 種類、10.6 が 3 種類（mldsa87 なし）、9.6 が 2 種類（ed25519・ecdsa）。
```
10.7p1 -> 10.7p1 | ed25519 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-mldsa44-ed25519
10.7p1 -> 10.7p1 | ecdsa384 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-mldsa44-ed25519
10.7p1 -> 10.7p1 | rsa3072 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-mldsa44-ed25519
10.7p1 -> 10.7p1 | mldsa44 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-mldsa44-ed25519
10.7p1 -> 10.7p1 | mldsa87 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-mldsa44-ed25519
10.7p1 -> 10.6p1 | ed25519 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-mldsa44-ed25519
10.7p1 -> 10.6p1 | ecdsa384 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-mldsa44-ed25519
10.7p1 -> 10.6p1 | rsa3072 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-mldsa44-ed25519
10.7p1 -> 10.6p1 | mldsa44 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-mldsa44-ed25519
10.7p1 -> 10.6p1 | mldsa87 | rc=255 | 0 | kex=mlkem768x25519-sha256 | host=ssh-mldsa44-ed25519
10.7p1 -> 9.6p1 | ed25519 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ecdsa-sha2-nistp384
10.7p1 -> 9.6p1 | ecdsa384 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ecdsa-sha2-nistp384
10.7p1 -> 9.6p1 | rsa3072 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ecdsa-sha2-nistp384
10.7p1 -> 9.6p1 | mldsa44 | rc=255 | 0 | kex=sntrup761x25519-sha512@openssh.com | host=ecdsa-sha2-nistp384
10.7p1 -> 9.6p1 | mldsa87 | rc=255 | 0 | kex=sntrup761x25519-sha512@openssh.com | host=ecdsa-sha2-nistp384
10.6p1 -> 10.7p1 | ed25519 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-ed25519
10.6p1 -> 10.7p1 | ecdsa384 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-ed25519
10.6p1 -> 10.7p1 | rsa3072 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-ed25519
10.6p1 -> 10.7p1 | mldsa44 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-ed25519
10.6p1 -> 10.7p1 | mldsa87 | rc=255 | 0 | kex=mlkem768x25519-sha256 | host=ssh-ed25519
10.6p1 -> 10.6p1 | ed25519 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-ed25519
10.6p1 -> 10.6p1 | ecdsa384 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-ed25519
10.6p1 -> 10.6p1 | rsa3072 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-ed25519
10.6p1 -> 10.6p1 | mldsa44 | rc=0 | 1 | kex=mlkem768x25519-sha256 | host=ssh-ed25519
10.6p1 -> 10.6p1 | mldsa87 | rc=255 | 0 | kex=mlkem768x25519-sha256 | host=ssh-ed25519
10.6p1 -> 9.6p1 | ed25519 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
10.6p1 -> 9.6p1 | ecdsa384 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
10.6p1 -> 9.6p1 | rsa3072 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
10.6p1 -> 9.6p1 | mldsa44 | rc=255 | 0 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
10.6p1 -> 9.6p1 | mldsa87 | rc=255 | 0 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 10.7p1 | ed25519 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 10.7p1 | ecdsa384 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 10.7p1 | rsa3072 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 10.7p1 | mldsa44 | rc=255 | 0 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 10.7p1 | mldsa87 | rc=255 | 0 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 10.6p1 | ed25519 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 10.6p1 | ecdsa384 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 10.6p1 | rsa3072 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 10.6p1 | mldsa44 | rc=255 | 0 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 10.6p1 | mldsa87 | rc=255 | 0 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 9.6p1 | ed25519 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 9.6p1 | ecdsa384 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 9.6p1 | rsa3072 | rc=0 | 1 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 9.6p1 | mldsa44 | rc=255 | 0 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
9.6p1 -> 9.6p1 | mldsa87 | rc=255 | 0 | kex=sntrup761x25519-sha512@openssh.com | host=ssh-ed25519
```
失敗時の出力:
```
（クライアントが鍵を読めない: 9.6 と mldsa44/87、10.6 と mldsa87）
Load key "keys/mldsa87": unknown or unsupported key type
root@127.0.0.1: Permission denied (publickey).
（サーバーが種類を知らない: 10.7 -> 9.6 / 10.6）
root@127.0.0.1: Permission denied (publickey).
  sshd 側: userauth_pubkey: unsupported public key algorithm: ssh-mldsa87-p384 [preauth]
```

## 7. 本物の既定の鍵と、既にある Ed25519 の鍵
```
default-ecdsa384 to 9.6p1 OK / to 10.6p1 OK / to 10.7p1 OK
old ed-9.6p1 to 10.7 OK / old ed-10.6p1 to 10.7 OK
```
known_hosts に ssh-ed25519 だけある状態（9.6 が書いたもの）で 10.7 クライアント（StrictHostKeyChecking=yes）:
サーバー 9.6・10.7 のどちらも `kex: host key algorithm: ssh-ed25519`、LOGIN_OK。

## 8. 署名と時間（scripts/bench.py を2回。プロセスの起動を含む。順番は毎回入れ替え）
```
sig file bytes: {'ed25519': 294, 'ecdsa384': 476, 'mldsa44': 5365, 'mldsa87': 10222}
[1回目]
process only (ssh-keygen -lf)      n=100 median=  3.93 ms  p5-p95=2.94-4.90
sign   ed25519                     n=100 median=  4.23 ms  p5-p95=3.20-4.79
sign   ecdsa384                    n=100 median=  5.59 ms  p5-p95=4.01-6.72
sign   mldsa44                     n=100 median=  5.08 ms  p5-p95=3.99-5.95
sign   mldsa87                     n=100 median=  6.95 ms  p5-p95=5.29-8.67
verify ed25519                     n=100 median=  4.25 ms  p5-p95=3.40-4.83
verify ecdsa384                    n=100 median=  5.20 ms  p5-p95=3.89-6.02
verify mldsa44                     n=100 median=  4.52 ms  p5-p95=3.52-5.25
verify mldsa87                     n=100 median=  5.87 ms  p5-p95=4.64-6.69
login userkey=ed25519              n=60 median=135.32 ms  p5-p95=130.60-140.35
login userkey=ecdsa384             n=60 median=135.30 ms  p5-p95=130.94-144.76
login userkey=mldsa44              n=60 median=134.77 ms  p5-p95=130.97-142.68
login userkey=mldsa87              n=60 median=135.91 ms  p5-p95=131.31-141.43
login hostkey=ssh-ed25519          n=60 median=135.46 ms  p5-p95=130.92-140.70
login hostkey=ecdsa-sha2-nistp384  n=60 median=138.91 ms  p5-p95=134.75-143.95
login hostkey=ssh-mldsa44-ed25519  n=60 median=136.35 ms  p5-p95=131.22-144.64
login hostkey=ssh-mldsa87-p384     n=60 median=139.63 ms  p5-p95=135.43-148.00
[2回目]
process only                       n=100 median=  3.77 ms  p5-p95=2.96-4.56
sign   ed25519 / ecdsa384 / mldsa44 / mldsa87    median= 3.93 / 5.15 / 4.79 / 6.52 ms
verify ed25519 / ecdsa384 / mldsa44 / mldsa87    median= 4.00 / 4.71 / 4.55 / 5.45 ms
login userkey（同じ順）                          median= 135.60 / 135.76 / 135.30 / 136.13 ms
login hostkey（同じ順）                          median= 135.82 / 136.84 / 136.41 / 139.53 ms
```
ログイン1回の通信量（ssh -v の Transferred、ホスト鍵は ed25519 に固定）:
```
ed25519  sent 3088, received 8016 bytes
ecdsa384 sent 3328, received 8112 bytes
mldsa44  sent 8168, received 9344 bytes
mldsa87  sent 13104, received 10688 bytes
```
ssh -vvv の行の間隔（1回だけ）: 5ms を超えた待ちは 52.0 / 42.6 / 16.8 ms の3か所。

署名の検証を古い版で:
```
9.6p1  ed25519・ecdsa384: Good "file" signature
9.6p1  mldsa44・mldsa87 : parse signature object: unknown or unsupported key type
10.6p1 ed25519・ecdsa384・mldsa44: Good "file" signature
10.6p1 mldsa87: parse signature object: unknown or unsupported key type
10.7 で別の内容を検証（ecdsa384・mldsa87）: Signature verification failed: incorrect signature
```

## 9. 鍵交換の確かめ方
```
$ ssh -F /dev/null -G h | grep kexalgorithms     # 実際に提案する一覧（既定）
10.6p1: mlkem768x25519-sha256,sntrup761x25519-sha512,sntrup761x25519-sha512@openssh.com,curve25519-sha256,curve25519-sha256@libssh.org,ecdh-sha2-nistp256,ecdh-sha2-nistp384,ecdh-sha2-nistp521,diffie-hellman-group-exchange-sha256,...
10.7p1: mlkem768x25519-sha256,sntrup761x25519-sha512,sntrup761x25519-sha512@openssh.com,ecdh-sha2-nistp384,ecdh-sha2-nistp521,curve25519-sha256,curve25519-sha256@libssh.org,ecdh-sha2-nistp256,diffie-hellman-group-exchange-sha256,...
$ ssh -Q kex は対応する全部（diffie-hellman-group1-sha1 なども出る）で、既定で使う一覧ではない

$ 耐量子の鍵交換を外した sshd（KexAlgorithms ecdh-sha2-nistp384,curve25519-sha256）に、既定の 10.7 クライアントで接続
** WARNING: connection is not using a post-quantum key exchange algorithm.
** This session may be vulnerable to "store now, decrypt later" attacks.
** The server may need to be upgraded. See https://openssh.com/pq.html
LOGIN_OK
$ クライアントで -o KexAlgorithms=curve25519-sha256 と明示 → LOGIN_OK。クライアントの警告は出ない
  sshd 側: WARNING: connection from 127.0.0.1 port 49882 is not using a post-quantum key exchange algorithm: "curve25519-sha256" [preauth]
$ -o KexAlgorithms=diffie-hellman-group14-sha256（10.7 の sshd へ）
Unable to negotiate with 127.0.0.1 port 22107: no matching key exchange method found.
$ ssh-keyscan -O json -p 22107 -t mldsa87-p384 127.0.0.1
{"host":"127.0.0.1","port":22107,"banner":"SSH-2.0-OpenSSH_10.7","kexinit":{...},"negotiated":{"kex_alg":"mlkem768x25519-sha256","server_host_key_alg":"ssh-mldsa87-p384",...
```

## 10. example/try-keys.sh（10.7）
```
$ SSH_PREFIX=/tmp/osshv/opt/10.7p1 bash example/try-keys.sh
OpenSSH_10.7p2, OpenSSL 3.0.13 30 Jan 2024
既定の鍵: ecdsa-sha2-nistp384
ed25519 公開鍵=86 署名=294 ログイン=OK
ecdsa 公開鍵=210 署名=476 ログイン=OK
mldsa44-ed25519 公開鍵=1854 署名=5365 ログイン=OK
mldsa87-p384 公開鍵=3647 署名=10218 ログイン=OK
Accepted publickey ... ED25519 / ECDSA / MLDSA44-ED25519 / MLDSA87-P384 の4行
```
最後に、自分で起動した sshd だけを、記録した PID で止めた。
10.6p1 で同じ例を実行すると途中で止まる（終了コード 255）: unknown key type mldsa87-p384

計測に使った matrix.sh と bench.py は /tmp/osshv/scripts にあり、リポジトリには入れていない。

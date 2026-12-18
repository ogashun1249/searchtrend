# log: git-3-sha256-default-migration (2026-12-19)

## 0. 環境
$ git --version  -> git version 2.43.0
$ uname -a -> Linux vm 6.18.44-fc-v3140 x86_64

## 1. v2.98.0-rc0 ソース取得の試行（公式ミラー1か所のみ）
$ curl -sS -o t.tgz "https://code.googlesource.com/git/+archive/refs/tags/v2.98.0-rc0.tar.gz"
curl: (56) CONNECT tunnel failed, response 403
$ git ls-remote https://code.googlesource.com/git 'refs/tags/v2.98*'
fatal: unable to access 'https://code.googlesource.com/git/': CONNECT tunnel failed, response 403
[agent-proxy] code.googlesource.com:443 — connect_rejected, HTTP 403 (this session's network settings don't allow this host)
-> プロキシが許可していないホスト。ほかのホストを試し続けることは控え、git 2.43 で検証する（partial）。

## 2. 一次情報の確認（WebFetch 2回）
- https://git-scm.com/docs/BreakingChanges : Git 3.0 で新規リポジトリの既定ハッシュを sha1→sha256、
  "There is no plan to deprecate the "sha1" object format at this point in time." 既定ブランチ main、reftable 既定、Rust 必須など。
- https://phoronix.com/news/Git-2.98-rc0 : 2026-11-30 公開。2.56 の次が 2.98-rc0、"antepenultimate release" before Git 3.0。

## 3. example/sha256_demo.sh 初回
- 1回目: `set -u` 下で同じ export 行の中で $GIT_AUTHOR_DATE を参照して "unbound variable" で停止 -> 日付を直書きに修正。
- 2回目: `git hash-object --object-format=sha256` は 2.43 に無い:
  error: unknown option `object-format=sha256'
  -> sha256sum による手計算での照合に差し替え。
- 手元のグローバル設定（commit.gpgsign=true、SSH 署名）でコミットに `gpgsig-sha256` ヘッダが付き、
  commit ID が再現しなかった -> スクリプトで GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1 を設定。
  （観察: SHA-256 リポジトリでの署名ヘッダ名は gpgsig-sha256）
- グローバル設定 push.negotiate=true のときの push エラー:
  warning: push negotiation failed; proceeding anyway with push
  fatal: the receiving end does not support this repository's hash algorithm

## 4. example/sha256_demo.sh 最終版（設定隔離後）
$ bash example/sha256_demo.sh /tmp/sha-demo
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
$ bash example/sha256_demo.sh /tmp/sha-demo2 ; diff -> IDENTICAL（ID は再現する）

## 5. compatObjectFormat（SHA-1/SHA-256 相互変換の拡張）を 2.43 で試す
$ git init -q --object-format=sha256 compat && git config extensions.compatObjectFormat sha1; git commit ...
fatal: unknown repository extension found:
	compatobjectformat
-> 2.43 はこの拡張を知らず、以後そのリポジトリでコマンドが動かない。

## 6. サイズと速度（ランダムな 500 バイトのテキスト 20,000 ファイル、計 79M、gc.auto=0）
初回は自動 gc がバックグラウンドで走り "fatal: gc is already running" -> gc.auto=0 にして3回測定。
run1 sha1 add+commit=.934469618s gc=1.953290198s idx=561128B pack=5598329B index=1520069B
run1 sha256 add+commit=.901804131s gc=1.911128068s idx=801176B pack=5844037B index=1760093B
run2 sha1 add+commit=.944518711s gc=1.869647393s idx=561128B pack=5598329B index=1520069B
run2 sha256 add+commit=.941791089s gc=1.861575478s idx=801176B pack=5844037B index=1760093B
run3 sha1 add+commit=.944684448s gc=1.931743698s idx=561128B pack=5598329B index=1520069B
run3 sha256 add+commit=.969136396s gc=2.027299249s idx=801176B pack=5844037B index=1760093B
-> 速度差は誤差の範囲。pack .idx は +240,048B（+42.8%）、.git/index は +240,024B（+15.8%）、pack は +245,708B（+4.4%）。
   idx 差 = 20,002 オブジェクト × 12B（32B-20B）+ 末尾チェックサム2本 × 12B。

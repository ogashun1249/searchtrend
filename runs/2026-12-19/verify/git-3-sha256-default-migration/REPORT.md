---
topic: git-3-sha256-default-migration
result: partial
environment: Linux 6.18.44 x86_64、git version 2.43.0（`git --version` で確認）。v2.98.0-rc0 は取得できず未検証
---
## 試したこと
1. 公式ミラー code.googlesource.com から v2.98.0-rc0 のソース取得（1か所のみ試行）→ プロキシ 403 で取得できず。以降は git 2.43.0 で検証。
2. SHA-1 と SHA-256 のリポジトリを同じ内容・同じ日時で作り、objectformat の記録、ID の長さ、ハッシュの違いを比較（example/sha256_demo.sh）。
3. `GIT_DEFAULT_HASH=sha256` で Git 3.0 の既定を先取りできるか。
4. SHA-1 ⇔ SHA-256 リポジトリ間の fetch / push、SHA-256 リポジトリの clone、既存リポジトリの形式変更（init 再実行）。
5. 2.43 で `extensions.compatObjectFormat`（相互変換の拡張）を設定するとどうなるか。
6. 20,000 ファイル（79MB）で add+commit・gc の時間とファイルサイズを3回測定。

## 結果
- v2.98.0-rc0: 取得できなかった。`curl: (56) CONNECT tunnel failed, response 403`（この環境のプロキシが code.googlesource.com を許可していないため）。Git 3.0 / 2.98 の init 既定値・警告文は未確認。
- objectformat: SHA-256 リポジトリは `.git/config` に `repositoryformatversion = 1` と `[extensions] objectformat = sha256` が書かれる。SHA-1 は `repositoryformatversion = 0` で extensions 節なし。`git rev-parse --show-object-format` で `sha1` / `sha256` を表示。
- 同じ内容のハッシュ（README.md = "hello git 3.0\n"）:
  - sha1 blob=4ed453da0530ba585fc1b81792f7c46da956a353（40桁）
  - sha256 blob=1b689734076468bf371bf7dc8e9f23cf2611eb124e092c08383958e6a68d8f67（64桁）
  - `printf 'blob 14\0hello git 3.0\n' | sha256sum` / `sha1sum` の手計算と一致（オブジェクトID＝「型 サイズ\0内容」のハッシュ、をそのまま確認）。
  - commit ID も sha1=fd047ea9…（40桁）、sha256=10441118…（64桁）。設定を隔離すれば2回の実行で完全に同じ出力（diff 一致）。
- `GIT_DEFAULT_HASH=sha256 git init` → `sha256` のリポジトリになる。2.43 でも Git 3.0 の既定を先取りできた。
- 異なる形式間（2.43、ローカルパス経由）:
  - SHA-1 側から SHA-256 を fetch: `fatal: mismatched algorithms: client sha1; server sha256`
  - SHA-256 側から SHA-1 へ push: `fatal: the receiving end does not support this repository's hash algorithm` に続き `fatal: the remote end hung up unexpectedly`（push.negotiate=true の設定下では先に `warning: push negotiation failed; proceeding anyway with push` が出る）
  - SHA-256 リポジトリの clone は成功し、clone 先も自動で sha256 になる（`--object-format` 指定不要）。
  - 既存 SHA-1 リポジトリで `git init --object-format=sha256`: `fatal: attempt to reinitialize repository with different hash`。その場での変換はできない。
- compatObjectFormat: 2.43 では `fatal: unknown repository extension found: compatobjectformat` となり、そのリポジトリで commit も rev-parse も動かなくなった（設定を消せば戻る見立て。未確認）。
- 性能・サイズ（ランダムな 500B テキスト×20,000、gc.auto=0、3回）:
  - add+commit: sha1 0.934/0.945/0.945 秒、sha256 0.902/0.942/0.969 秒 → 差は誤差の範囲
  - gc: sha1 1.95/1.87/1.93 秒、sha256 1.91/1.86/2.03 秒 → 差は誤差の範囲
  - pack .idx: 561,128B → 801,176B（+42.8%）、.git/index: 1,520,069B → 1,760,093B（+15.8%）、.pack: 5,598,329B → 5,844,037B（+4.4%）
  - idx の増分 240,048B ＝ 20,002 オブジェクト×12B（32B−20B）＋チェックサム2本分×12B と一致。

## 記事で使える事実（実測・確認済み）
- git 2.43.0 で `git init --object-format=sha256` または `GIT_DEFAULT_HASH=sha256` で SHA-256 リポジトリを作れる。オブジェクトIDは64桁（SHA-1は40桁）。
- SHA-256 リポジトリは `.git/config` に `repositoryformatversion = 1` と `extensions.objectformat = sha256` が入る。
- 同じファイルでも blob ID は形式ごとに全く異なり、`sha256sum` の手計算で再現できる。
- SHA-1 と SHA-256 のリポジトリ間の fetch/push は 2.43 では失敗する（エラー文は上記）。SHA-256 の clone は形式を引き継ぐ。
- 既存リポジトリは init のやり直しで形式を変えられない（`attempt to reinitialize repository with different hash`）。
- 2.43 は `extensions.compatObjectFormat` を知らず、設定したリポジトリを開けない。
- 20,000 ファイルの例では速度差は見えず、増えるのは主に ID を格納するファイル（.idx +42.8%、index +15.8%、pack +4.4%）。
- 一次情報（BreakingChanges）: Git 3.0 で新規リポジトリの既定ハッシュを sha256 に。理由として NIST の 2011 年の非推奨化と SHAttered（2017）・Shambles（2020）などの攻撃。エコシステム（ライブラリ・アプリ・フォージ）の対応が前提条件。"There is no plan to deprecate the "sha1" object format at this point in time." 同時に既定ブランチ main、reftable 既定、Rust 必須なども予定。
- Phoronix（2026-11-30 公開）: 2.56 の次が 2.98-rc0 で、Git 3.0 の "antepenultimate release"（3つ前）と位置づけ。

## 記事で使えるコード
example/sha256_demo.sh（43行。実行: `bash sha256_demo.sh /tmp/sha-demo`）
```bash
#!/usr/bin/env bash
# SHA-1 と SHA-256 のリポジトリを作って比べる（git 2.29 以降）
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
出力（git 2.43.0）:
```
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

## 注意点・ハマりどころ
- 手元のグローバル設定（commit.gpgsign など）があると commit に署名ヘッダが入り、commit ID が読者の手元と一致しない。デモでは `GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1` で隔離した（観察: SHA-256 リポジトリでの署名ヘッダ名は `gpgsig-sha256`）。
- `git hash-object --object-format=...` は 2.43 には無い（`error: unknown option`）。新しい版で追加された見立て（未確認）。
- 大量ファイルの commit 直後は自動 gc がバックグラウンドで走り、計測中の `git gc` が `fatal: gc is already running` になる。計測時は `gc.auto=0`。
- 検証はローカルパス経由のみ。GitHub などホスティング側の SHA-256 対応や HTTP/SSH 越しの挙動は未検証（github.com はこの環境で到達不可）。
- Git 2.98-rc0 / 3.0 の実際の既定値・移行警告・SHA-1 との相互運用（compatObjectFormat の実装状況）は未確認。記事では「BreakingChanges の予定」として書き、試した内容と区別すること。
- topics.json は Phoronix 記事を「2026-12」としているが、ページ上の公開日は 2026-11-30。
- topics.json の指示どおり、この repo 自体の actions/checkout 失敗の話は出典がないため扱っていない。

## 参照した一次情報
- https://git-scm.com/docs/BreakingChanges
- https://phoronix.com/news/Git-2.98-rc0

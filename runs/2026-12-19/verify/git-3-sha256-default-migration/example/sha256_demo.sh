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

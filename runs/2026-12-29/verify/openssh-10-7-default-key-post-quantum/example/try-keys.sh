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

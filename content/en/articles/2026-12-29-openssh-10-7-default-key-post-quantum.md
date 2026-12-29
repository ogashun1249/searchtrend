---
title: "OpenSSH 10.7 default key is P-384: compatibility tested"
keyword: OpenSSH 10.7
slug: openssh-10-7-default-key-post-quantum
date: 2026-12-29
level: Beginner
description: OpenSSH 10.7 ssh-keygen makes P-384 keys by default, which are not post-quantum. We tested Ed25519 and new keys against 9.6 and 10.6 in 45 logins.
category: security
tags: [openssh, ssh, post-quantum cryptography, linux]
stack: [OpenSSH 10.7, OpenSSH 10.6p1, OpenSSH 9.6p1, OpenSSL 3.0.13, Ubuntu 24.04]
sources:
  - https://www.openssh.com/txt/release-10.7
  - https://www.openssh.com/txt/release-10.6
  - https://www.openssh.org/pq.html
  - https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/
verify_dir: runs/2026-12-29/verify/openssh-10-7-default-key-post-quantum
source_sha: c928e6986e82
---

> **Key points**
> - The key that {{ssh-keygen|The command that creates the private and public key pair used by SSH. You keep the private key and register the public key on the server}} creates when you specify nothing has changed from {{Ed25519|A widely used signature scheme with short keys and fast operation. It uses a 256-bit class elliptic curve}} to {{ECDSA P-384|The ECDSA elliptic-curve signature scheme on a 384-bit curve. It is not designed to withstand quantum computers}}.
> - **The new default, P-384, is not a {{post-quantum|The property of being considered hard to break even with a large future quantum computer}} key**. You get a post-quantum key by naming the type.
> - In our tests, both an existing Ed25519 key and a new P-384 key could log in to 9.6, 10.6 and 10.7 servers.
> - If you have scripts that create keys, review how they set the type and file name before upgrading.

## Overview: The default key changed in OpenSSH 10.7

OpenSSH 10.7 was released on December 28, 2026. OpenSSH is the leading software for {{SSH|A protocol for operating a remote computer over an encrypted connection}}, used to log in to remote servers securely. These are the main key-related changes in the [release notes](https://www.openssh.com/txt/release-10.7).

- The `ssh-keygen` default changed from Ed25519 to ECDSA P-384.
- A new post-quantum key type, `mldsa87-p384`, was added.
- The default preference order for public key signature algorithms now puts post-quantum composite schemes first.

The developers intend to move to post-quantum schemes as quickly as possible. Where an immediate move is not possible, they use classical schemes with a larger security margin as a bridge. P-384 is that bridge.

Releases will also come more often for the time being, to ship fixes sooner in response to a large number of security bug reports, including ones found by AI.

10.7 itself also contains many security fixes. The release notes say that, apart from the first three, their impact is limited. Whether to regenerate keys and whether to upgrade OpenSSH itself are separate questions. We did not test the fixes.

The distribution file is named 10.7p1, but `ssh -V` reports 10.7p2. We built 10.7p1 and it reported 10.7p2. According to the release notes this was a mistake, and what is distributed under both names is identical.

## How it works: Keys appear in three places in a connection

![Where key exchange, the host key and the user key are each used in an SSH connection](fig:how-it-works)

To answer "is SSH post-quantum?", look at three places separately.

| Place | Role | Default between two 10.7 ends (our test) |
|---|---|---|
| {{Key exchange|The step where both sides create a single-use key for encrypting the traffic, on every connection}} | Hides the traffic content | `mlkem768x25519-sha256` (post-quantum) |
| {{Host key|A key, kept on the server, that shows the server is genuine}} | Verifies the server | `ssh-mldsa44-ed25519` (post-quantum) |
| User key | Verifies the user | P-384 (not post-quantum) |

The `ssh-keygen` default affects only the third row. You keep the private key and register the matching public key on the server.

The host key row applies to a server you connect to for the first time. The change in signature preference order matters here. With the same 10.7 server, a connection from 10.6 selected the classical `ssh-ed25519`.

The urgency also differs. According to the [official explanation](https://www.openssh.org/pq.html), if key exchange is broken, traffic recorded today can be read in the future. {{Signatures|A digital mark that proves the signer holds the private key. It can be checked with the public key}}, such as those from user keys, carry no risk of past traffic being read retroactively. The idea is that replacing them before large quantum computers exist is enough.

![The difference between 10.6 and earlier and 10.7 in the type and file name of the key ssh-keygen creates](fig:before-after)

There are two post-quantum key types. Both are {{composite signatures|A pair of signatures from two schemes. The idea is that if one is broken, the other still protects you}} that combine {{ML-DSA|A signature scheme standardized by NIST, the US standards body, and considered resistant to quantum computers}} with a classical signature.

- `mldsa44-ed25519`: officially usable since 10.6.
- `mldsa87-p384`: added in 10.7. It has a larger security margin.

## Hands-on: Create four key types and log in with OpenSSH 10.7

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS | Ubuntu 24.04.5 LTS (x86_64, 4 vCPU) |
| OpenSSH | 10.7p1, 10.6p1 and 9.6p1. All three built from the official sources with the same options |
| Build | gcc 13.3.0, make, OpenSSL 3.0.13 (libssl-dev), zlib1g-dev |
| Connection target | Inside the same machine (127.0.0.1) only |

The 9.6p1 here is the unmodified official source, not the Ubuntu package. Ubuntu's 9.6p1 carries its own patches, so results may differ.

### Steps

Your everyday SSH setup is not touched; everything happens inside `~/sshtry`. We ran it as root and have not checked it as a regular user.

1. Create a working directory and move into it.

```bash
mkdir -p ~/sshtry && cd ~/sshtry
```

2. Download the source (run in `~/sshtry`).

```bash
curl -fLO https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/openssh-10.7p1.tar.gz
```

3. To confirm the file is genuine, compare its {{SHA256|A way to compute a 256-bit value from data. If the values match, you can confirm the files are identical}} value (run in `~/sshtry`).

```bash
openssl dgst -sha256 -binary openssh-10.7p1.tar.gz | base64
```

Continue if it matches this value from the release notes.

```text
FvkQB64LlzC6+qLV8uzwheA+gV0sQoPDJbS/uyDRJGA=
```

4. Extract it and move inside.

```bash
tar xzf openssh-10.7p1.tar.gz && cd openssh-10.7p1
```

5. Configure it to install into its own location (run in `~/sshtry/openssh-10.7p1`).

```bash
P=~/sshtry/10.7; ./configure --prefix=$P --sysconfdir=$P/etc --with-privsep-path=$P/empty --with-privsep-user=nobody --with-pid-dir=$P/run
```

6. Build and install. Our build took 44 seconds.

```bash
make -j4 && make install-nokeys
```

7. Save the following script as `~/sshtry/try-keys.sh`. It creates keys in a temporary location and removes them when it finishes.

```{ .bash title="~/sshtry/try-keys.sh" }
#!/bin/bash
# Make each OpenSSH key type and log in to a dedicated sshd on localhost to check it
# Usage: SSH_PREFIX=~/sshtry/10.7 bash try-keys.sh
set -eu
umask 077
P=${SSH_PREFIX:?set the prefix of the OpenSSH you built}
PORT=${PORT:-22222}
D=$(mktemp -d)                     # keys live in a temporary directory, removed on exit
SSHD_PID=
trap '[ -z "$SSHD_PID" ] || kill "$SSHD_PID"; rm -rf "$D"' EXIT

"$P/bin/ssh" -V
# 1. the default when no type is given
"$P/bin/ssh-keygen" -q -N '' -f "$D/default"
echo "既定の鍵: $(cut -d' ' -f1 "$D/default.pub")"

# 2. create keys of named types
types="ed25519 ecdsa mldsa44-ed25519 mldsa87-p384"
for t in $types; do "$P/bin/ssh-keygen" -q -N '' -C test -t "$t" -f "$D/$t"; done
cat "$D"/*.pub > "$D/authorized_keys"

# 3. a dedicated sshd that listens on 127.0.0.1 only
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

# 4. sizes, signatures, logins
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

8. Run it.

```bash
cd ~/sshtry && SSH_PREFIX=~/sshtry/10.7 bash try-keys.sh
```

### Results

The script prints Japanese labels: `既定の鍵` means default key, `公開鍵` public key, `署名` signature and `ログイン` login.

```text
OpenSSH_10.7p2, OpenSSL 3.0.13 30 Jan 2024
既定の鍵: ecdsa-sha2-nistp384
ed25519 公開鍵=86 署名=294 ログイン=OK
ecdsa 公開鍵=210 署名=476 ログイン=OK
mldsa44-ed25519 公開鍵=1854 署名=5365 ログイン=OK
mldsa87-p384 公開鍵=3647 署名=10218 ログイン=OK
```

After this, four lines of server-side log are printed. Sizes are in bytes. The `mldsa87-p384` signature varied by a few bytes between runs.

#### Can old and new versions log in to each other?

We tried every combination of three client versions and three server versions with five key types, including {{RSA|A long-established public key cryptosystem based on the difficulty of factoring large numbers}}. Of 45 combinations, 32 succeeded.

| Key type | Combinations that could log in |
|---|---|
| Ed25519, P-384, RSA 3072 | All of 9.6, 10.6 and 10.7 |
| `mldsa44-ed25519` | Both ends 10.6 or 10.7 |
| `mldsa87-p384` | Both ends 10.7 |

Ed25519 keys created with 9.6 and 10.6 also worked as they were with 10.7. **Within this range, there was no need to regenerate keys for the upgrade**.

#### Where you can get stuck

If the server does not know the key type, the user sees only the following line. From this line alone, you cannot tell it apart from having forgotten to register the key.

```text
root@127.0.0.1: Permission denied (publickey).
```

The cause appears in the server-side log of {{sshd|The server-side program that waits for SSH connections}}.

```text
userauth_pubkey: unsupported public key algorithm: ssh-mldsa87-p384 [preauth]
```

Two more points to watch.

- The default file name also changes from `id_ed25519` to `id_ecdsa`. If an old `id_ecdsa` exists, you are asked whether to overwrite it.
- `-t ecdsa` on 10.6 and earlier creates a 256-bit key. To get P-384 consistently across versions, add `-b 384` as well.

#### Speed

The median time for one login was 135 to 136 milliseconds for all four types (60 runs each). The differences are lost in the noise, so we cannot say any of them is faster. This was measured inside one machine, so it may differ on a real network.

What increased was the amount of data sent. In one login, Ed25519 sent 3,088 bytes and `mldsa87-p384` sent 13,104 bytes.

## Summary

- There seems to be no need to rush to replace an Ed25519 key that works.
- Treat upgrading OpenSSH itself separately from keys. Check the [list of security fixes](https://www.openssh.com/txt/release-10.7) in 10.7 for those that apply to how you use it.
- If you try post-quantum keys, check the versions on both ends and keep your classical key as well.
- We did not check strength against quantum computers, external services such as GitHub, or {{FIDO|A standard for verifying identity with a security key such as a USB device}} keys.
- First, look at the key exchange of your usual connection with this command. Replace `user@host` with your own destination.

```bash
ssh -v user@host true 2>&1 | grep 'kex: algorithm'
```

If the name starts with `mlkem768x25519` or `sntrup761x25519`, the key exchange is post-quantum. In our test, we got the latter even against the old 9.6.

### Where to apply it

| Change | Products and operations affected | Output checked on our machine |
|---|---|---|
| Default key and file name | Scripts that create keys in automation such as server provisioning. Set `-t` and `-f` explicitly | Yes (compared across three versions) |
| Post-quantum user keys | Internal servers where both ends can be upgraded, or jump hosts used to get in from outside | Yes (within one machine only) |
| Registering old and new keys side by side | Gradual migration. Write both in {{authorized_keys|A server-side file that lists the public keys allowed to log in, one per line}} | Yes (9.6 skipped the line it did not know and accepted the classical key) |
| Old key exchange to be disabled in the next version | Connections with old equipment and embedded SSH | No (announced only) |

As a seed for a small tool, an inventory that reads each server's sshd version and `authorized_keys` and lists the keys that can move to post-quantum looks buildable (untested). The compatibility table above is a starting point for matching versions and keys.

Changes to cryptographic defaults are also happening in [Git 3.0's SHA-256 default](/articles/git-3-sha256-default-migration). SSH has entered a stage of gradually replacing classical signatures with post-quantum ones.

## References

- [OpenSSH 10.7 release notes](https://www.openssh.com/txt/release-10.7)
- [OpenSSH 10.6 release notes](https://www.openssh.com/txt/release-10.6)
- [OpenSSH: Post-Quantum Cryptography](https://www.openssh.org/pq.html)
- [OpenSSH portable downloads](https://cdn.openbsd.org/pub/OpenBSD/OpenSSH/portable/)

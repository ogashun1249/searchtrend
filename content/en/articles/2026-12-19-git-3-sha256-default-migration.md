---
title: "Git SHA-256 default in Git 3.0: compatibility and size on 2.43"
keyword: Git SHA-256
slug: git-3-sha256-default-migration
date: 2026-12-19
level: Beginner
description: Git 3.0 plans SHA-256 as the default for new repositories. With git 2.43 we measured ID length, fetch/push failures against SHA-1, and size growth.
category: devtools
tags: [git, sha-256, version control, security]
stack: [git 2.43.0, Linux x86_64, Bash, sha256sum]
sources:
  - https://git-scm.com/docs/BreakingChanges
  - https://phoronix.com/news/Git-2.98-rc0
verify_dir: runs/2026-12-19/verify/git-3-sha256-default-migration
source_sha: fbf2df5fbcdd
---

> **Key points**
> - In Git 3.0, the {{hash|A way to compute a fixed-length value from data. Changing one character of the input changes the value greatly}} used for newly created repositories is planned to change from SHA-1 to SHA-256.
> - In our tests on git 2.43, **neither fetch nor push worked between a SHA-1 and a SHA-256 repository**.
> - If you run an in-house Git server, a {{CI|A system that automatically builds and tests every time you push code}}, or tools that use Git internally, check before 3.0 that they can handle 64-digit IDs.

## Overview: Git SHA-256 becomes the default for new repositories

Git's official BreakingChanges document says that Git 3.0 plans to make SHA-256 the default for new repositories. SHA-256 support itself has existed for a while, and you can create such a repository with today's versions by adding `--object-format=sha256`.

The document gives these reasons: NIST deprecated SHA-1 in 2011, and there have been {{collision attacks|Attacks that produce the same hash from two different pieces of data}} such as SHAttered (2017) and Shambles (2020). It also states that there is currently no plan to remove the sha1 format, and that support in libraries and hosting services is a precondition.

According to Phoronix (November 30, 2026), the release after 2.56 is 2.98-rc0, which is positioned as three releases before Git 3.0. Git 3.0 is also planned to default the branch name to main, default to {{reftable|Git's new way of storing refs, saving branch and tag information together in one format}}, and require Rust.

We used git 2.43.0 on our machine. We could not obtain the 2.98-rc0 source, so we have not confirmed the actual defaults or warning messages of 3.0 or 2.98. What follows is the result of creating and examining, with today's Git, the SHA-256 repository that is to become the default in 3.0.

## How it works: the hash of the content is the ID

![The same file gets a 40-digit ID with SHA-1 and a different 64-digit ID with SHA-256, and repositories of different formats cannot exchange data](fig:how-it-works)

Git stores files and commits as {{objects|The units of data Git keeps inside the .git folder. There are four kinds: file content, folder structure, commits and tags}}. An object that holds a file's content is called a {{blob|A Git object that stores only the content of a file. It has no file name}}. Its ID is the hash of "type size\0 content".

- With SHA-1, 20 bytes, or 40 hexadecimal digits.
- With SHA-256, 32 bytes, or 64 hexadecimal digits.

To see how many digits to keep when you shorten an ID to its prefix, use [How many digits should a Git short hash have? A commit-count calculator](/explore/git-short-hash-length-calculator).

Because the ID is computed from the content, the same file gets a completely different ID in a different format. A commit also contains its parent commit's ID, so the IDs of the whole history change. Using the hash of the content as the ID is the same idea as the infohash covered in [Deterministic torrent infohash: why values drift, measured](/articles/deterministic-torrent-infohash-open-weight-models).

![The differences in .git/config and ID length between the existing SHA-1 repository and the SHA-256 repository that becomes the default in Git 3.0](fig:before-after)

Which format a repository uses is recorded in `.git/config`. With SHA-256, {{repositoryformatversion|A number for the repository format version. It becomes 1 when extensions are used, and is always 1 with SHA-256}} is 1, and `[extensions]` contains `objectformat = sha256`.

## Hands-on: compare SHA-1 and SHA-256 repositories side by side

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS | Linux 6.18.44 x86_64 |
| Git | 2.43.0 (checked on this version only) |
| Shell | Bash |
| For comparison | sha1sum / sha256sum (coreutils) |
| Not tested | Git 2.98-rc0 / 3.0, hosting services such as GitHub, communication over HTTP/SSH |

### Steps

1. Save the comparison script. It creates two repositories with the same content and the same timestamps, and checks the IDs and exchange between them.

```{ .bash title="sha256_demo.sh" }
#!/usr/bin/env bash
# Create SHA-1 and SHA-256 repositories and compare them (checked with git 2.43.0)
set -u
export GIT_CONFIG_GLOBAL=/dev/null GIT_CONFIG_NOSYSTEM=1  # Ignore local settings (such as signing)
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

At first, our local {{commit.gpgsign|A Git setting that automatically adds a digital signature to commits. The signature becomes part of the commit content}} setting took effect and the commit ID changed every run. So the script starts by not reading personal settings.

2. Run the script.

```bash
bash sha256_demo.sh /tmp/sha-demo
```

3. Check the output.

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

We ran the same script again in a different folder and confirmed that the output matched exactly.

4. Next we tried setting {{compatObjectFormat|An extension setting that lets one repository handle both SHA-1 and SHA-256 IDs}}, an extension that converts between SHA-1 and SHA-256, in a SHA-256 repository on 2.43.

```bash
git config extensions.compatObjectFormat sha1
```

When we tried to commit after setting it, it stopped with this error.

```text
fatal: unknown repository extension found:
	compatobjectformat
```

### Results

| What we checked | Result on git 2.43.0 |
|---|---|
| ID length | 40 digits for SHA-1, 64 digits for SHA-256 |
| ID of the same file | A different value per format. Matches the manual `sha256sum` calculation |
| `GIT_DEFAULT_HASH=sha256` | init with it creates a SHA-256 repository |
| Fetching SHA-256 from the SHA-1 side | Fails with `mismatched algorithms` |
| Pushing from SHA-256 to SHA-1 | Fails with `does not support this repository's hash algorithm` |
| Cloning a SHA-256 repository | Succeeds. The clone is SHA-256 automatically |
| Changing the format by re-running init | Not possible: `attempt to reinitialize repository with different hash` (conversion by recreating is untested) |
| compatObjectFormat | 2.43 does not know the extension, and commit stopped working in that repository |

The compatObjectFormat result was a little alarming. We expect that removing the setting restores things, but we have not confirmed it. In an environment where older Git versions are mixed in, it seems better not to add this setting casually.

We also compared size and speed. We prepared 20,000 random text files of 500 bytes each (about 10MB of content, 79MB of disk usage). We turned off automatic {{gc|A Git command that cleans up unneeded data and bundles objects into pack files}} and measured three times.

| Item | SHA-1 | SHA-256 | Growth |
|---|---|---|---|
| add + commit | 0.934 to 0.945 s | 0.902 to 0.969 s | Within noise |
| git gc | 1.87 to 1.95 s | 1.86 to 2.03 s | Within noise |
| .idx of the {{pack|A single file that compresses and bundles many objects}} | 561,128 B | 801,176 B | +42.8% |
| .git/index | 1,520,069 B | 1,760,093 B | +15.8% |
| .pack itself | 5,598,329 B | 5,844,037 B | +4.4% |

At this scale we saw **no difference in speed, and the growth was in files that hold lists of IDs**. The increase of 240,048 B in the {{.idx|An index file that records, in ID order, where each object is inside a pack file}} matches exactly the difference of 20,002 objects × 12 B (32 B − 20 B) plus two trailing checksums.

## Summary

- Git 3.0 plans to make new repositories SHA-256, and existing SHA-1 repositories will not be removed.
- On 2.43, fetch and push between repositories of different formats did not work.
- We saw no speed difference, and size grew mainly in files that hold IDs.
- Start by creating a test repository with `GIT_DEFAULT_HASH=sha256` and run it through your own CI and tools.

### Where to apply it

The most immediate use is auditing in-house systems that use Git internally. This covers CI, deployment tools, {{static site generators|Tools that build HTML files in bulk from sources such as Markdown}} and document management. A database column that stores commit IDs at a fixed 40 characters, or a regular expression that validates IDs, may break with 64 digits.

The audit is simple: feed the SHA-256 repository made by this script to each tool. `git rev-parse --show-object-format` tells you the format, so branching in a tool is also easy to write.

As a small product, a service that scans an organization's repositories and tools and lists "places that do not work with SHA-256" looks possible (untested). For uses where collision resistance of IDs translates directly into value, such as signing, supply chain verification and audit logs, this is a reason to consider switching to SHA-256 repositories early. You would keep existing SHA-1 repositories and move only newly created ones to SHA-256, which brings in the Git 3.0 default ahead of time. However, support in hosting and CI was outside the scope of this test, so check your own environment before moving.

You can work through an outage at a service that hosts Git in [GitLab's 2017 database outage, replayed with what the team knew](/explore/gitlab-2017-database-outage-replay).

SSH keys are another case of a changing default: [OpenSSH 10.7 default key is P-384: compatibility tested](/articles/openssh-10-7-default-key-post-quantum) checks logins between old and new versions.

## References

- [Git - BreakingChanges](https://git-scm.com/docs/BreakingChanges)
- [Phoronix: Git 2.98-rc0](https://phoronix.com/news/Git-2.98-rc0)

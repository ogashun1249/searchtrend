---
title: "Deterministic torrent infohash: why values drift, measured"
keyword: torrent infohash deterministic
slug: deterministic-torrent-infohash-open-weight-models
date: 2026-12-16
updated: 2026-12-15
level: Beginner
description: We tested the deterministic torrent infohash spec and measured four causes of mismatch in pirateface, torf and libtorrent. Three settings align libtorrent.
category: ai
tags: [pirateface, bittorrent, open-weight models, python, libtorrent]
stack: [pirateface 0.3.2, libtorrent 2.1.3, torf 4.3.1, Python 3.13, uv 0.11.32]
sources:
  - https://github.com/pirateface/pirateface_cli/blob/main/docs/PACKING_SPEC.md
  - https://pypi.org/project/pirateface/
verify_dir: runs/2026-12-16/verify/deterministic-torrent-infohash-open-weight-models
source_sha: de3aad354e38
---

> **Key points**
> - A spec called "Packing Standard v1.1" has been published so that any tool builds the same {{torrent|A torrent file: a small index listing the files to share and a hash for each piece}} from an AI model folder.
> - With default settings, the same 5 files gave a different {{infohash|A hash computed from the info dictionary. It works as the torrent's ID}} in all three tools. After aligning three settings, libtorrent matched pirateface exactly (torf, which only makes v1, does not).
> - Useful if you want to distribute models over torrent, or write a torrent tool and need matching output.

## Overview: what goes wrong when the infohash is not deterministic

{{Open-weight models|AI models whose trained weights (the numbers inside) anyone can download}} are large, and some people want to share them over {{BitTorrent|A system that splits files into small parts that users send to each other}}. But the same folder gets a different infohash depending on the tool, so the result is not deterministic (same input, same output).

When the IDs differ, users split into separate {{swarms|The group of users exchanging a torrent with the same infohash}}. In systems that use a hash as the ID, Git behaves the same way: a different format gives the same file a different ID ([Trying Git 3.0's SHA-256 default early: compatibility and size measured on 2.43](/articles/git-3-sha256-default-migration)).

The pirateface project published the "Packing Standard" to prevent this. The version we fetched is v1.1, and pirateface on PyPI is 0.3.2.

## How it works: from files to an infohash

![How files become an infohash, and the four places where tools disagree](fig:how-it-works)

From left to right in the figure, the steps are:

1. Sort the files in the folder in a fixed order.
2. Add a {{pad file|A filler file of zeros added to line up with piece boundaries (defined in BEP 47)}} after each file.
3. Split everything into {{pieces|Fixed-size chunks of the data. Each piece gets its own hash}} and compute a {{hash|A fixed-length value computed from data. Any small change gives a different value}} for each piece.
4. Put the file list, piece size and hashes into the {{info dictionary|The part of a torrent file describing its content, such as the file list and piece hashes}}.
5. Hash the info dictionary. v1 uses {{SHA-1|A hash method that outputs 160 bits. It is old, and collision attacks are known}} for the btih, and v2 uses {{SHA-256|A hash method that outputs 256 bits. BitTorrent v2 uses it}} for the btmh.

If any value in info differs, it is a different torrent. Things outside info, such as creation order or {{mtime|The time a file was last modified, recorded by the OS}}, have no effect.

Counting the info keys locally, a {{hybrid torrent|A torrent holding both the old v1 data and the new v2 (BEP 52) data}} had six keys including `file tree`, while torf's v1-only torrent had four.

The spec pins down the parts that BEPs (numbered BitTorrent specifications) 47 and 52 leave open.

| Item | How the Packing Standard decides |
|---|---|
| Format | Always a multi-file hybrid torrent, even for a single file |
| File order | Sort paths segment by segment in {{UTF-8 byte order|Comparing the UTF-8 bytes of text as numbers from the start. "." sorts before letters}} |
| Piece size | Chosen from the total size only, from 256 KiB to 256 MiB |
| Padding | With two or more files, align each file's end to a piece boundary |
| Included files | The `pf submit` path drops {{dotfiles|Files whose name starts with a period, such as .gitattributes}} |

## Hands-on: turn the same folder into a torrent with three tools

Nothing went over the network. We did not contact trackers (servers that introduce peers) or seed (act as a sharer).

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS | Linux 6.18.44 (x86_64) |
| Python | 3.13.18 (virtual environment made with uv 0.11.32) |
| pirateface | 0.3.2 (needs Python 3.12 or 3.13) |
| torf | 4.3.1 (Python library that makes v1 torrents) |
| libtorrent | 2.1.3 (installed with pirateface, usable from Python) |
| huggingface-hub | 2.7.0 (installed with pirateface) |

### Steps

1. Create an environment with uv (a Python package manager).

```bash
uv venv -p 3.13 .venv
```

2. Install pirateface and torf.

```bash
uv pip install -p .venv/bin/python pirateface torf
```

3. Prepare a script that makes a dummy model (5 files, 1.9MB in total).

```{ .python title="make_dummy.py" }
"""Make a small dummy model folder. usage: make_dummy.py DIR [--reverse] [--flip]"""
import hashlib, json, os, random, sys
from pathlib import Path

def blob(seed, size):  # reproducible pseudo-random bytes
    out, i = bytearray(), 0
    while len(out) < size:
        out += hashlib.sha256(f"{seed}-{i}".encode()).digest(); i += 1
    return bytes(out[:size])

FILES = {
    "config.json": json.dumps({"model_type": "dummy", "hidden_size": 64}).encode(),
    "tokenizer.json": blob("tok", 40_000),
    "model-00001-of-00002.safetensors": blob("w1", 1_200_000),
    "model-00002-of-00002.safetensors": blob("w2", 700_001),
    ".gitattributes": b"*.safetensors filter=lfs\n",
}
root = Path(sys.argv[1]); root.mkdir(parents=True)
names = sorted(FILES, reverse="--reverse" in sys.argv)  # change creation order
for n in names:
    data = FILES[n]
    if "--flip" in sys.argv and n.startswith("model-00002"):
        data = data[:-1] + bytes([data[-1] ^ 1])  # change only the last byte
    (root / n).write_bytes(data)
    t = random.randint(1_600_000_000, 1_800_000_000)
    os.utime(root / n, (t, t))  # scramble mtimes
```

4. Prepare a script that builds torrents with the three tools.

```{ .python title="pack3.py" }
"""Build torrents of the same folder with three tools and print infohash and info differences (no network).
usage: python pack3.py MODEL_DIR [--show]"""
import sys, warnings
warnings.simplefilter("ignore", DeprecationWarning)  # hide libtorrent 2.1 legacy API warnings
from pathlib import Path
import libtorrent as lt
import torf
from pirateface.seed import hybrid, package

src = Path(sys.argv[1]).resolve()
TR = ["http://tracker.invalid/announce"]  # outside info, so it does not affect the infohash

# 1) pirateface: pass the files chosen by stage to hybrid.build, like pf submit does
paths, skipped = package.stage(src, src)
data, v1, v2 = hybrid.build(src, TR, paths=paths)
out = {"pirateface": (data, v1, v2)}

# 2) torf (v1 only)
t = torf.Torrent(path=src, trackers=TR)
t.generate()
out["torf"] = (t.dump(), t.infohash, "-")

# 3) libtorrent create_torrent (default: v1+v2 hybrid)
fs = lt.file_storage()
lt.add_files(fs, str(src))
ct = lt.create_torrent(fs)
ct.add_tracker(TR[0])
lt.set_piece_hashes(ct, str(src.parent))
ti = lt.torrent_info(ct.generate())
ih = ti.info_hashes()
out["libtorrent"] = (lt.bencode(ct.generate()), str(ih.v1), str(ih.v2) if ih.has_v2() else "-")

for tool, (raw, h1, h2) in out.items():
    info = lt.bdecode(raw)[b"info"]
    files = [("/".join(p.decode() for p in f[b"path"]), f[b"length"], f.get(b"attr", b"").decode())
             for f in info.get(b"files", [])]
    print(f"{tool:11} btih={h1} btmh={h2[:16]}... piece={info[b'piece length']//1024}KiB "
          f"keys={sorted(k.decode() for k in info)}")
    if "--show" in sys.argv:
        for f in files:
            print(f"    {f[0]:40} {f[1]:>9} {f[2]}")
```

5. Create a folder with files written in name order.

```bash
.venv/bin/python make_dummy.py work/a/mymodel
```

6. Create a folder with the creation order reversed.

```bash
.venv/bin/python make_dummy.py work/b/mymodel --reverse
```

7. Create a folder where only the last byte differs.

```bash
.venv/bin/python make_dummy.py work/c/mymodel --flip
```

8. Build torrents from the first folder and print the file list.

```bash
.venv/bin/python pack3.py work/a/mymodel --show
```

9. Build torrents from the reversed folder.

```bash
.venv/bin/python pack3.py work/b/mymodel
```

10. Build torrents from the one-byte-changed folder.

```bash
.venv/bin/python pack3.py work/c/mymodel
```

`pf submit --dry-run` is supposed to be a {{dry run|A mode that tries an operation without actually sending or changing anything}}, yet its code still queries the API. So we called the same internal path directly.

### Results

The key lines of step 8's output (file list and key names trimmed):

```text
pirateface  btih=138323db76cae604258cd375b999df14406e02bc btmh=e75d51391d657b25... piece=256KiB
torf        btih=cc6a608b44605aff3144c80b53a8fe4df89850c3 btmh=-... piece=16KiB
libtorrent  btih=c77268a4f1f1bd3cf1e9060933e0af307db77837 btmh=bfb13ec3c6bf581a... piece=16KiB
```

**The same 5 files gave three different btih values.** There were four differences.

| Tool | Piece | info format | .gitattributes | Pad file name |
|---|---|---|---|---|
| pirateface 0.3.2 | 256 KiB | Hybrid (6 keys) | Excluded | `.pad/<index>-<length>` |
| torf 4.3.1 | 16 KiB | v1 only (4 keys) | Excluded | No pads |
| libtorrent 2.1.3 | 16 KiB | Hybrid (6 keys) | Included | `.pad/<length>` |

| What we tried | Result |
|---|---|
| Change creation order and mtime (work/b) | All three tools gave the same values as work/a |
| Change the last byte (work/c) | All three values changed. pirateface btih `7fab2a9a...` |
| Rename the folder from mymodel to othername | pirateface btih changed to `bc5028d8...` |

Aligning libtorrent's settings with pirateface one at a time gave this.

![How libtorrent's btih changed as it was aligned with pirateface](fig:libtorrent-steps)

| Step | libtorrent btih |
|---|---|
| Defaults (piece 16 KiB) | `c77268a4...` |
| Piece set to 256 KiB | `440bceb7...` |
| Plus dotfiles dropped | `56c17a82...` |
| Plus pads renamed to `.pad/<index>-<length>` | `138323db...` (matches pirateface) |

At step three the piece hashes already matched, and the only remaining difference was the pad names. **The name of a single all-zero filler file changed the infohash.** torf makes v1 only and has no pads, so it does not match even at 256 KiB.

Calling `piece_length()` at the 12 boundaries in the spec's table matched the table every time. We also reproduced the {{test vectors|Pairs of inputs and correct outputs used to check an implementation}} in section 6 of the spec.

We also found a mismatch between the spec's example code and the {{reference implementation|The code the spec's authors offer as the correct answer; here, pirateface's hybrid.py}}. With a first file of exactly 262,144 bytes (no pad needed) and a second file of 5 bytes, the reference implementation produced `.pad/1-262139` while the example code produced `.pad/2-262139`, and the btih values did not match.

One thing slowed us down. If you omit `paths`, `hybrid.build()` includes dotfiles. To get the same value as `pf submit`, pass the result of `package.stage()`.

## Summary

- If you align your own tool, follow the spec's table for piece size and dotfiles, and follow the reference implementation, not the example code, for pad numbering.
- v1-only tools will never match, so use a library that can build hybrid torrents.
- Next, run pack3.py on your own model folder and check whether your usual tool matches pirateface. Seeding uses bandwidth and disk, so decide that separately.

The check to run before accepting a confidential VM for AI inference is covered in [SEV-SNP minimum TCB: checking the Mior fix values without hardware](/articles/sev-snp-min-tcb-go-sev-guest).

## References

- [Packing Standard v1.1 (pirateface_cli / docs/PACKING_SPEC.md)](https://github.com/pirateface/pirateface_cli/blob/main/docs/PACKING_SPEC.md)
- [pirateface (PyPI)](https://pypi.org/project/pirateface/)

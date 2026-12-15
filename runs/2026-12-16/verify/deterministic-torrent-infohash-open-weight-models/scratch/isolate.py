"""原因の切り分け: libtorrent を pirateface と同じ条件(256KiB, dotfile除外)に寄せていく"""
import hashlib, sys, warnings
from pathlib import Path
import libtorrent as lt, torf
from pirateface.seed import hybrid, package
warnings.simplefilter("ignore")
src = Path(sys.argv[1]).resolve()
paths, _ = package.stage(src, src)
data, v1, v2 = hybrid.build(src, ["http://t.invalid/a"], paths=paths)
pf_info = lt.bdecode(data)[b"info"]
print("pirateface           ", v1)

def lt_info(plen, skip_dot):
    fs = lt.file_storage()
    pred = (lambda p: not Path(p).name.startswith(".")) if skip_dot else (lambda p: True)
    lt.add_files(fs, str(src), pred)
    ct = lt.create_torrent(fs, plen)
    lt.set_piece_hashes(ct, str(src.parent))
    return ct.generate()[b"info"]

def ih(info):
    e = lt.bencode(info); return hashlib.sha1(e).hexdigest()

i0 = lt_info(0, False);      print("libtorrent default   ", ih(i0), "piece", i0[b"piece length"])
i1 = lt_info(262144, False); print("lt 256KiB            ", ih(i1))
i2 = lt_info(262144, True);  print("lt 256KiB no-dotfile ", ih(i2))
print("  pieces same as pirateface:", i2[b"pieces"] == pf_info[b"pieces"],
      "/ file tree same:", i2[b"file tree"] == pf_info[b"file tree"],
      "/ files same:", i2[b"files"] == pf_info[b"files"])
n = 0  # pad 名を bare(.pad/<len>) から indexed(.pad/<n>-<len>) へ書き換え
for f in i2[b"files"]:
    if f.get(b"attr") == b"p":
        n += 1; f[b"path"] = [b".pad", f"{n}-{f[b'length']}".encode()]
print("lt + indexed pad name", ih(i2), "== pirateface:", ih(i2) == v1)

t = torf.Torrent(path=src, piece_size=262144); t.generate()
print("torf 256KiB (v1 only)", t.infohash, "keys", sorted(t.metainfo["info"]))

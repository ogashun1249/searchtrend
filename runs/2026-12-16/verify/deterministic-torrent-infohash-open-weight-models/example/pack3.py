"""同じフォルダを3つのツールで torrent 化して infohash と info 辞書の違いを出す（通信なし）。
usage: python pack3.py MODEL_DIR [--show]"""
import sys, warnings
warnings.simplefilter("ignore", DeprecationWarning)  # libtorrent 2.1 の旧API警告を隠す
from pathlib import Path
import libtorrent as lt
import torf
from pirateface.seed import hybrid, package

src = Path(sys.argv[1]).resolve()
TR = ["http://tracker.invalid/announce"]  # info の外なので infohash に影響しない

# 1) pirateface: pf submit と同じく stage で選んだファイルを hybrid.build に渡す
paths, skipped = package.stage(src, src)
data, v1, v2 = hybrid.build(src, TR, paths=paths)
out = {"pirateface": (data, v1, v2)}

# 2) torf (v1 のみ)
t = torf.Torrent(path=src, trackers=TR)
t.generate()
out["torf"] = (t.dump(), t.infohash, "-")

# 3) libtorrent create_torrent (既定: v1+v2 ハイブリッド)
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

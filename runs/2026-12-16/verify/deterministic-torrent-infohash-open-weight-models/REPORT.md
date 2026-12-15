---
topic: deterministic-torrent-infohash-open-weight-models
result: success
environment: Linux 6.18.44 (x86_64), Python 3.13.18 (uv 0.11.32 の venv), pirateface 0.3.2, torf 4.3.1, libtorrent (Python バインディング) 2.1.3.0
---
## 試したこと
1. Packing Standard v1.1 の 6章「Offline verification」のコードをそのまま実行し、同梱の参照実装 `pirateface.seed.hybrid` (0.3.2) と同じ infohash になるか確かめた。
2. ダミーのモデルフォルダ（5ファイル、計 1.9MB）を「作成順」「mtime」を変えて2回作り、pirateface で infohash が同じになるか確かめた。最後の1バイトだけ変えた版も作った。
   - CLI の `pf submit --dry-run` は実行していない。コードを読むと dry-run でも pirateface API に問い合わせる（`check_client_version()` と `hub.licenses_or_fail()`）ため。代わりに dry-run と同じ内部経路 `package.stage()` → `hybrid.build()` を直接呼んだ。
3. 同じフォルダを torf と libtorrent の `create_torrent` でも torrent にし、infohash と info 辞書を比べた。そのあと libtorrent の設定を一つずつ pirateface に合わせて、どの差が infohash を変えているかを切り分けた。
4. `piece_length()` を仕様 4章の表の境界の値で呼び、表どおりか確かめた。pad ファイル名の付け方の端のケースも確かめた。

## 結果
- 仕様のテストベクタ: 再現できた。仕様のコードの assert（info 477 バイト、btih `74315edc8eadb7c1473b4d10134190175f932a36`、btmh `d0ec013e...0815`）はすべて通り、`hybrid.build_from` の出力も同じ値だった。
- 決定性: 動いた。作成順と mtime を変えても pirateface の値は同じだった。
  - btih `138323db76cae604258cd375b999df14406e02bc`
  - btmh `e75d51391d657b25c3686addccfb925a906837c69db7efea73632211873b41f3`
  - torf と libtorrent も、それぞれのツールの中では同じ値になった（このケースではどのツールも作成順や mtime に左右されなかった）。
- 1バイト変更: 3ツールとも infohash が変わった。pirateface は btih が `7fab2a9a...`、btmh が `04d98d80...` になった。
- フォルダ名だけ変更（mymodel → othername）: 中身は同じでも btih が `bc5028d8...` に変わった。pirateface ではフォルダ名が `info.name` になるため。
- ツール間の比較（同じフォルダ）:

| ツール | btih | piece | info の形 | .gitattributes | pad |
|---|---|---|---|---|---|
| pirateface 0.3.2 | 138323db... | 256 KiB | ハイブリッド（6キー） | 除外 | `.pad/<n>-<len>` |
| torf 4.3.1 | cc6a608b... | 16 KiB | v1 のみ（4キー） | 除外 | なし |
| libtorrent 2.1.3 | c77268a4... | 16 KiB | ハイブリッド（6キー） | 含む | `.pad/<len>` |

- 原因の切り分け（libtorrent を pirateface に一つずつ寄せた。scratch/isolate.py）:
  1. libtorrent の既定のまま: `c77268a4...`（piece 16 KiB）
  2. piece を 256 KiB にした: `440bceb7...`
  3. さらに dotfile を除いた: `56c17a82...`。この時点で `pieces` と `file tree` は pirateface と一致し、`files` だけが違った。
  4. さらに pad 名を `.pad/<len>` から `.pad/<n>-<len>` に書き換えた: `138323db...` で、pirateface と完全に一致した。
  - torf を 256 KiB にしても `a6e57780...` で一致しない。v1 だけで pad も `file tree` もないため。
- piece_length: 仕様の表の境界 12 点（0 B、524,288,000/001、…、7,650,410,496,001、70 TB）で、すべて表どおりの値だった。
- 仕様の例コードと参照実装のずれ（見つけた問題）: 1つ目のファイルが 262,144 B ちょうど（pad 不要）、2つ目が 5 B の場合で試した。
  - 参照実装 hybrid.py: pad 名は `.pad/1-262139`、btih は `19161a0b...`
  - 仕様 6章の例コード: `enumerate` のファイル番号を使うため pad 名は `.pad/2-262139`、btih は `ef87f0c6...` で一致しない。
  - 仕様の本文は「n starts at 1」としか書いていない。参照実装は pad の通し番号を使う。6章のテストベクタは全ファイルに pad が付くケースなので、このずれは出ない。

## 記事で使える事実（実測・確認済み）
- 同じ 5 ファイルでも、ツールの既定値のままだと btih は3つとも違った（pirateface `138323db…`、torf `cc6a608b…`、libtorrent `c77268a4…`）。peer は同じ infohash でしか出会わないので、swarm が割れる。この説明の根拠は仕様の Overview。
- 主な違いは4点。piece サイズ（16 KiB と 256 KiB）、v1 だけかハイブリッドか、dotfile を入れるか、pad ファイルの名前。
- libtorrent をピースサイズ・ファイル選択・pad 名の3点で pirateface に合わせると、infohash は完全に一致した。pirateface の docstring には「libtorrent との違いは pad 名だけ」とあり、実測と合う。
- pad 名は中身が 0 バイトの並びでしかないのに、`files` リストが info に入るので infohash を変える。実測で、`pieces` と `file tree` が一致していても `files` の pad 名だけで btih が違った。
- 作成順や mtime は info 辞書に入らないので infohash に影響しない（pirateface・torf・libtorrent のすべてで確認）。
- 中身を1バイト変える、またはフォルダ名を変えると infohash は変わる。
- `piece_length` は総サイズだけで決まり、仕様の表と一致した。500 MiB まで 256 KiB、上限は 256 MiB。
- pirateface のインストールでは libtorrent 2.1.3 と huggingface-hub 2.7.0 も一緒に入る（uv pip の出力）。
- 1.9MB のダミーモデルから作った pirateface の .torrent は 1,506 バイトだった。

## 記事で使えるコード
- `example/make_dummy.py`（26行）: ダミーモデルを作る。`--reverse` で作成順が逆になり、`--flip` で最後の1バイトを変える。mtime はランダム。
- `example/pack3.py`（41行）: 同じフォルダを pirateface、torf、libtorrent で torrent にして infohash を出す。`--show` を付けるとファイルリスト（pad を含む）も出す。

実行手順:
```
uv venv -p 3.13 .venv && uv pip install -p .venv/bin/python pirateface torf
.venv/bin/python example/make_dummy.py work/a/mymodel
.venv/bin/python example/make_dummy.py work/b/mymodel --reverse
.venv/bin/python example/pack3.py work/a/mymodel --show
.venv/bin/python example/pack3.py work/b/mymodel
```

example/pack3.py:
```python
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
```

example/make_dummy.py:
```python
"""小さなダミーのモデルフォルダを作る。usage: make_dummy.py DIR [--reverse] [--flip]"""
import hashlib, json, os, random, sys
from pathlib import Path

def blob(seed, size):  # 再現できる疑似乱数バイト列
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
names = sorted(FILES, reverse="--reverse" in sys.argv)  # 作成順を変える
for n in names:
    data = FILES[n]
    if "--flip" in sys.argv and n.startswith("model-00002"):
        data = data[:-1] + bytes([data[-1] ^ 1])  # 最後の1バイトだけ変える
    (root / n).write_bytes(data)
    t = random.randint(1_600_000_000, 1_800_000_000)
    os.utime(root / n, (t, t))  # mtime をばらばらにする
```

## 注意点・ハマりどころ
- `pf submit --dry-run` は名前に反してオフラインではない（コードを読んだ上での見立て）。torrent を作る前に pirateface API でクライアントのバージョンを確かめ、ライセンス一覧も取りに行く。`--direct` を付けないと HF にも問い合わせる。オフラインで試すなら `pirateface.seed.hybrid.build()` を直接呼ぶ。
- 仕様書と pf の CLI 説明文は `pirateface seed --budget ...` を勧めている。これは帯域とディスクを使って実際に seed する機能なので、今回は実行していない。記事でも、勧められているからといって読者に安易に実行を促さない方がよい。
- `hybrid.build()` は引数 `paths` を省くと dotfile を含めて全ファイルを入れる（unstaged 経路）。`pf submit` と同じ結果にするには `package.stage()` の結果を渡す。そうしないと `.gitattributes` が入って infohash が変わる。仕様 3章にも経路ごとの違いとして書かれている。
- libtorrent 2.1.3 の Python で `lt.add_files` と `create_torrent(file_storage)` を使うと DeprecationWarning が出る（動作はする）。example では警告を抑制した。
- pad 名の番号付けは、仕様 6章の例コードと参照実装でずれる（上記）。pad が不要なファイル（サイズが piece の倍数）が途中にあると、例コードを真似た実装は参照実装と違う infohash になる。
- info.name の規則は v1.0 と v1.1 で違う。v1.1 で repo@revision を pack すると `<org>--<repo>@<commit_12>` になる。ローカルのフォルダを pack するとフォルダ名になる。同じ中身でも名前が違えば別の torrent になる。
- 仕様 6章のライブのテストベクタ（api.pirateface.co から .torrent を取得するもの）は、外部に接続しない方針なので試していない。
- ダミーデータは削除済み（make_dummy.py で再生成できる）。.venv は .gitignore に入れた。

## 参照した一次情報
- https://raw.githubusercontent.com/pirateface/pirateface_cli/main/docs/PACKING_SPEC.md（Packing Standard v1.1。取得した版は scratch/PACKING_SPEC.md に保存）
- https://pypi.org/project/pirateface/（uv pip で 0.3.2 を取得。ページは開いていない）
- pirateface 0.3.2 の同梱ソース: `pirateface/seed/hybrid.py`、`seed/package.py`、`seed/submit/command.py`、`cli.py`（venv 内で読んだ）

---
title: torrent infohashを決定的にする仕様 値がずれる理由を実測
keyword: torrent infohash 決定的
slug: deterministic-torrent-infohash-open-weight-models
date: 2026-12-16
updated: 2026-12-15
level: 初級
description: torrent の infohash を決定的にする仕様を検証し、pirateface 0.3.2、torf、libtorrent でずれる4つの原因を実測しました。libtorrent は3点を合わせると pirateface と一致します。
category: ai
tags: [pirateface, bittorrent, オープンウェイトモデル, python, libtorrent]
stack: [pirateface 0.3.2, libtorrent 2.1.3, torf 4.3.1, Python 3.13, uv 0.11.32]
sources:
  - https://github.com/pirateface/pirateface_cli/blob/main/docs/PACKING_SPEC.md
  - https://pypi.org/project/pirateface/
verify_dir: runs/2026-12-16/verify/deterministic-torrent-infohash-open-weight-models
---

> **この記事のポイント**
> - AI モデルのフォルダから、どのツールでも同じ {{torrent|torrent ファイルのこと。配るファイルの一覧と piece ごとのハッシュを書いた小さな目録ファイル}}を作るための仕様「Packing Standard v1.1」が公開されました。
> - 同じ 5 ファイルでも既定値では {{infohash|info 辞書から計算したハッシュ値。torrent の ID として使われる}} が3ツールとも違い、libtorrent は3点を合わせると pirateface と完全に一致しました（v1 だけの torf は一致しません）。
> - モデルを torrent で配りたい人や、torrent 作成ツールを書く人が、自分の出力をそろえる時に使えます。

## 解説：torrent の infohash が決定的でないと何が困るか

{{オープンウェイトモデル|学習済みの重み（中身の数値）を誰でもダウンロードできる AI モデル}}はファイルが大きく、{{BitTorrent|ファイルを細かく分け、利用者どうしで送り合って配るしくみ}}で配ろうという動きがあります。ところが同じフォルダでも、作るツールによって torrent の infohash が変わり、決定的（同じ入力なら必ず同じ出力）になりません。

ID が違うと、利用者が別の{{swarm|同じ infohash の torrent をやり取りする利用者の集まり}}に分かれます。ハッシュを ID にする仕組みでは、Git でも形式が違えば同じファイルの ID が別になります（[Git 3.0のSHA-256既定化を先取り 2.43で互換性と容量を実測](/articles/git-3-sha256-default-migration)）。

これを防ぐ仕様「Packing Standard」を pirateface プロジェクトが公開しました。筆者が取得した版は v1.1、PyPI の pirateface は 0.3.2 です。

## 技術のしくみ：ファイルから infohash ができるまで

![ファイルから infohash ができる流れと、ツールごとに値がずれる4か所](fig:how-it-works)

図の左から右へ、次の順で作られます。

1. フォルダ内のファイルを決まった順に並べる。
2. 各ファイルの終わりに{{pad ファイル|piece の境目にそろえるために足す、中身がゼロだけの仮のファイル（BEP 47 で定義）}}を足す。
3. 全体を{{piece|ファイルを一定の大きさで区切った単位。piece ごとにハッシュを取る}}に区切り、piece ごとに{{ハッシュ|データから計算する決まった長さの値。中身が少しでも違えば、ほぼ確実に別の値になる}}を取る。
4. ファイル一覧、piece サイズ、ハッシュを{{info 辞書|torrent ファイルの中で、ファイル一覧や piece のハッシュなど中身を表す部分}}にまとめる。
5. info 辞書のハッシュを取る。v1 は {{SHA-1|ハッシュの計算方法の1つ。160 ビットの値を出す古い方式で、衝突を作る攻撃が知られている}} の btih、v2 は {{SHA-256|ハッシュの計算方法の1つ。256 ビットの値を出し、BitTorrent v2 はこれを使う}} の btmh。

info の値が1つでも違えば別の torrent です。作成順や{{mtime|ファイルが最後に書き換えられた日時。OS が記録している}}のように info に入らないものは影響しません。

手元で info のキーを数えると、{{ハイブリッド torrent|旧版 v1 と新版 v2（BEP 52）の両方の情報を1つに入れた torrent}}は `file tree` を含む6つ、v1 だけの torf は4つでした。

BEP（BitTorrent の番号付き仕様書）47 と 52 に残る自由な部分を、仕様は次のように固定しています。

| 項目 | Packing Standard の決め方 |
|---|---|
| 形 | 1ファイルでも、必ず複数ファイル形式のハイブリッド torrent |
| ファイルの順番 | パスを区切りごとに {{UTF-8 のバイト順|文字を UTF-8 で表したバイト列を、先頭から数値として比べる並べ方。「.」は英字より前になる}}で並べる |
| piece サイズ | 合計サイズだけで決める。256 KiB から 256 MiB |
| padding | 2ファイル以上なら、各ファイルの終わりを piece の境目に合わせる |
| 入れるファイル | `pf submit` の経路では{{dotfile|名前がピリオドで始まるファイル。.gitattributes など}}を除く |

## 実践：3つのツールで同じフォルダを torrent にする

通信はせず、トラッカー（利用者どうしを引き合わせるサーバー）への接続や seed（配る側に回ること）もしていません。

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Linux 6.18.44（x86_64） |
| Python | 3.13.18（uv 0.11.32 で作った仮想環境） |
| pirateface | 0.3.2（Python 3.12 または 3.13 が必要） |
| torf | 4.3.1（v1 の torrent を作る Python ライブラリ） |
| libtorrent | 2.1.3（pirateface と一緒に入る。Python から使える） |
| huggingface-hub | 2.7.0（pirateface と一緒に入る） |

### 手順

1. uv（Python のパッケージ管理ツール）で環境を作ります。

```bash
uv venv -p 3.13 .venv
```

2. pirateface と torf を入れます。

```bash
uv pip install -p .venv/bin/python pirateface torf
```

3. ダミーのモデル（5ファイル、計 1.9MB）を作るスクリプトを用意します。

```{ .python title="make_dummy.py" }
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

4. 3つのツールで torrent にするスクリプトを用意します。

```{ .python title="pack3.py" }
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

5. 名前順に作ったフォルダを用意します。

```bash
.venv/bin/python make_dummy.py work/a/mymodel
```

6. 作成順を逆にしたフォルダを作ります。

```bash
.venv/bin/python make_dummy.py work/b/mymodel --reverse
```

7. 最後の1バイトだけ変えたフォルダを作ります。

```bash
.venv/bin/python make_dummy.py work/c/mymodel --flip
```

8. 1つ目を torrent にし、ファイル一覧も出します。

```bash
.venv/bin/python pack3.py work/a/mymodel --show
```

9. 作成順を逆にしたフォルダを torrent にします。

```bash
.venv/bin/python pack3.py work/b/mymodel
```

10. 1バイト変えたフォルダを torrent にします。

```bash
.venv/bin/python pack3.py work/c/mymodel
```

`pf submit --dry-run` は{{dry-run|実際の送信や変更をせずに試す実行モード}}なのに API へ問い合わせるコードでした。そのため、同じ内部経路を直接呼びました。

### 結果

手順 8 の出力の要点です（ファイル一覧と keys の中身は省きました）。

```text
pirateface  btih=138323db76cae604258cd375b999df14406e02bc btmh=e75d51391d657b25... piece=256KiB
torf        btih=cc6a608b44605aff3144c80b53a8fe4df89850c3 btmh=-... piece=16KiB
libtorrent  btih=c77268a4f1f1bd3cf1e9060933e0af307db77837 btmh=bfb13ec3c6bf581a... piece=16KiB
```

**同じ 5 ファイルなのに、btih は3ツールともばらばらでした。**違いは4点です。

| ツール | piece | info の形 | .gitattributes | pad ファイルの名前 |
|---|---|---|---|---|
| pirateface 0.3.2 | 256 KiB | ハイブリッド（6キー） | 入れない | `.pad/<番号>-<長さ>` |
| torf 4.3.1 | 16 KiB | v1 のみ（4キー） | 入れない | pad なし |
| libtorrent 2.1.3 | 16 KiB | ハイブリッド（6キー） | 入れる | `.pad/<長さ>` |

| 試したこと | 結果 |
|---|---|
| 作成順と mtime を変える（work/b） | 3ツールとも work/a と同じ値 |
| 最後の1バイトを変える（work/c） | 3ツールとも値が変わる。pirateface は btih `7fab2a9a...` |
| フォルダ名を mymodel から othername に変える | pirateface の btih が `bc5028d8...` に変わる |

libtorrent の設定を1つずつ pirateface に寄せると、こうなりました。

![libtorrent を pirateface に寄せていった時の btih の変化](fig:libtorrent-steps)

| 段階 | libtorrent の btih |
|---|---|
| 既定のまま（piece 16 KiB） | `c77268a4...` |
| piece を 256 KiB にする | `440bceb7...` |
| さらに dotfile を除く | `56c17a82...` |
| さらに pad 名を `.pad/<番号>-<長さ>` に書き換える | `138323db...`（pirateface と一致） |

3段目で piece のハッシュは一致し、残る差は pad の名前だけでした。**ゼロだけの仮ファイルの名前1つで、infohash が変わりました。**torf は v1 だけで pad もないため、256 KiB にしても一致しません。

仕様の表の境目12か所で `piece_length()` を呼ぶと、すべて表どおりでした。仕様 6章の{{テストベクタ|入力と正しい出力の組。実装の確認に使う}}も再現できました。

一方、仕様の例コードと{{参照実装|仕様の作者が正解として示すコード。ここでは pirateface の hybrid.py}}のずれも見つけました。1つ目がちょうど 262,144 バイト（pad 不要）、2つ目が 5 バイトの場合です。参照実装は `.pad/1-262139`、例コードは `.pad/2-262139` になり、btih が一致しませんでした。

ここで少し詰まりました。`hybrid.build()` は `paths` を省くと dotfile も入れます。`pf submit` と同じ値にするには `package.stage()` の結果を渡します。

## まとめ

- 自作ツールで合わせるなら、piece サイズと dotfile の扱いを仕様の表に、pad の番号付けを例コードではなく参照実装に合わせます。
- v1 だけのツールでは一致しないので、ハイブリッドを作れるライブラリを使います。
- 次は手元のモデルフォルダで pack3.py を動かし、普段のツールの値が pirateface と一致するかを確かめます。seed は帯域とディスクを使うので、別に判断します。

AI の推論に使う機密 VM を受け入れる前の検査は、[SEV-SNPの最小TCBをどの値にするか Mior対策を実機なしで検査](/articles/sev-snp-min-tcb-go-sev-guest)で扱っています。

## 参考リンク

- [Packing Standard v1.1（pirateface_cli / docs/PACKING_SPEC.md）](https://github.com/pirateface/pirateface_cli/blob/main/docs/PACKING_SPEC.md)
- [pirateface（PyPI）](https://pypi.org/project/pirateface/)

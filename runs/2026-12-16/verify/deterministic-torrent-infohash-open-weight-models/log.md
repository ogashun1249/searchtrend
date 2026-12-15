# log: deterministic-torrent-infohash-open-weight-models (2026-12-15 実行)

すべてローカル処理のみ。トラッカー・DHT・pirateface API・HF への接続はしていない。

## 1. 環境
```
$ uv --version            -> uv 0.11.32
$ uv venv -p 3.13 .venv && uv pip install -p .venv/bin/python pirateface torf
 + pirateface==0.3.2  + torf==4.3.1  + libtorrent==2.1.3 (pirateface の依存) + huggingface-hub==2.7.0 ...
$ .venv/bin/python -V     -> Python 3.13.18
$ uname -sr               -> Linux 6.18.44-fc-v1782
```

## 2. 仕様書の取得と 6章 Offline verification の再現
```
$ curl -sS https://raw.githubusercontent.com/pirateface/pirateface_cli/main/docs/PACKING_SPEC.md -o scratch/PACKING_SPEC.md   (244行, "Packing Standard v1.1")
$ .venv/bin/python scratch/spec_vector.py   # 仕様のコードブロックをそのまま抽出
spec vector asserts OK      (len==477, btih 74315edc..., btmh d0ec013e... の assert が全部通る)
$ pirateface.seed.hybrid.build_from(同じ2ファイル, plen=262144)
hybrid.py v1 74315edc8eadb7c1473b4d10134190175f932a36
hybrid.py v2 d0ec013e7d72f63c5e181f81e1d0defffdb2a0343fb1d72621c678af412d0815
```
-> 仕様の例コードと同梱の参照実装 (pirateface 0.3.2) の結果が一致。

## 3. pf submit --dry-run について（実行せず）
コードを読んだ結果: `submit_new()` は dry-run でも先頭で `check_client_version()`（api.min_client_version = pirateface API への問い合わせ）と
`hub.licenses_or_fail()`（ライセンス一覧の取得）を呼ぶ。外部接続を避けるため CLI は使わず、
dry-run と同じ内部経路 `package.stage()` -> `hybrid.build()` を直接呼んだ。

## 4. ダミーモデルで3ツール比較
```
$ python example/make_dummy.py scratch/a/mymodel            # 名前順に作成、mtime ランダム
$ python example/make_dummy.py scratch/b/mymodel --reverse  # 逆順に作成、mtime ランダム
$ python example/make_dummy.py scratch/c/mymodel --flip     # model-00002 の最後の1バイトだけ変更
   (5ファイル: .gitattributes 25B, config.json 42B, model-00001 1,200,000B, model-00002 700,001B, tokenizer.json 40,000B, 計 1.9MB)
$ python example/pack3.py scratch/a/mymodel --show
pirateface  btih=138323db76cae604258cd375b999df14406e02bc btmh=e75d51391d657b25... piece=256KiB keys=['file tree', 'files', 'meta version', 'name', 'piece length', 'pieces']
    config.json 42 / .pad/1-262102 p / model-00001 1200000 / .pad/2-110720 p / model-00002 700001 / .pad/3-86431 p / tokenizer.json 40000 / .pad/4-222144 p
torf        btih=cc6a608b44605aff3144c80b53a8fe4df89850c3 btmh=-... piece=16KiB keys=['files', 'name', 'piece length', 'pieces']
    config.json / model-00001 / model-00002 / tokenizer.json   (pad なし、.gitattributes なし)
libtorrent  btih=c77268a4f1f1bd3cf1e9060933e0af307db77837 btmh=bfb13ec3c6bf581a... piece=16KiB keys=[6キー]
    .gitattributes 25 / .pad/16359 p / config.json / .pad/16342 p / model-00001 / .pad/12416 p / model-00002 / .pad/4511 p / tokenizer.json / .pad/9152 p
$ python example/pack3.py scratch/b/mymodel   -> 3ツールとも a と完全に同じ infohash
$ python example/pack3.py scratch/c/mymodel
pirateface  btih=7fab2a9aba6dcfc7d35d38e6b852eea246459f89 btmh=04d98d8075f40212...
torf        btih=5f5b28c1066282fc8b16b9d66435aedac64df07c
libtorrent  btih=bf5aa25565e841654d1163a758c2472af4f03f20 btmh=63674f4b38040b24...
$ (pirateface 単体, 完全なハッシュ)
a: 138323db76cae604258cd375b999df14406e02bc e75d51391d657b25c3686addccfb925a906837c69db7efea73632211873b41f3 skipped=['.gitattributes'] torrent 1506B
b: 138323db76cae604258cd375b999df14406e02bc e75d51391d657b25c3686addccfb925a906837c69db7efea73632211873b41f3
c: 7fab2a9aba6dcfc7d35d38e6b852eea246459f89 04d98d8075f40212cefce1745e24b3c01d089fdf19ed16c6e9c0e39086658925
$ cp -a scratch/a/mymodel scratch/d/othername && pack3.py   -> pirateface btih=bc5028d8497be6652390b246a59c896ea9c200e3 (フォルダ名=info.name だけで変わる)
```
初回は libtorrent の DeprecationWarning（add_files / create_torrent(file_storage)）が出たので pack3.py で警告を抑制。

## 5. 原因の切り分け (scratch/isolate.py scratch/a/mymodel)
```
pirateface            138323db76cae604258cd375b999df14406e02bc
libtorrent default    c77268a4f1f1bd3cf1e9060933e0af307db77837 piece 16384
lt 256KiB             440bceb744f2677d3a71c0122094a7651ab19661
lt 256KiB no-dotfile  56c17a82dcac4afac2e78e777432e7506b602bff
  pieces same as pirateface: True / file tree same: True / files same: False
lt + indexed pad name 138323db76cae604258cd375b999df14406e02bc == pirateface: True
torf 256KiB (v1 only) a6e57780d10b263c6db2b866492d22c95ff408d8 keys ['files', 'name', 'piece length', 'pieces']
```

## 6. piece_length 境界 & pad 番号 (scratch/plen_and_pad.py, scratch/spec_vector_pad.py)
```
                 0 B ->     256 KiB      524,288,000 -> 256 KiB     524,288,001 -> 512 KiB
     1,048,576,000 -> 512 KiB        1,048,576,001 -> 1,024 KiB     8,388,608,001 -> 8,192 KiB
    67,108,864,000 -> 32,768 KiB    67,108,864,001 -> 65,536 KiB
 3,825,205,248,000 -> 65,536 KiB 3,825,205,248,001 -> 131,072 KiB  7,650,410,496,001 -> 262,144 KiB
70,000,000,000,000 -> 262,144 KiB          (仕様 4章の表と全点一致)
== 1つ目がちょうど 256KiB (pad 不要)、2つ目 5B
hybrid.py:     a.bin 262144 / b.txt 5 / .pad/1-262139   v1 = 19161a0b14705be356cc89727999f0acfafa6d97
仕様6章の例コード(FILES/NAME だけ差し替え): [['a.bin'], ['b.txt'], ['.pad', '2-262139']]  v1 = ef87f0c6517fc4d05020737bdba3deffcc08cdb9
```
-> 参照実装は「pad の通し番号」、仕様の例コードは「ファイルの通し番号」で、pad が不要なファイルがあると一致しない。

## 7. 後片付け
ダミーフォルダ scratch/{a,b,c,d} を削除（example/make_dummy.py で再生成可能）。.venv は .gitignore に追加。

---
type: explore
series: error-finder
title: pip の error: externally-managed-environment の原因は？ 質問で直し方を選ぶ
slug: pip-externally-managed-environment
date: 2026-12-29
description: pip install が error: externally-managed-environment で止まった時に、4つの質問で原因を絞り、最初に試す手順と避けたい対処を確かめるページです。Ubuntu 24.04 で起こした出力も載せています。
keyword: pip externally-managed-environment
tags: [python, pip, venv, エラー, ubuntu]
stack: [Python 3.12.3, pip 24.0, pipx 1.22.0, uv 0.11.32, Ubuntu 24.04]
sources:
  - https://packaging.python.org/en/latest/specifications/externally-managed-environments/
  - https://peps.python.org/pep-0668/
  - https://docs.python.org/3/library/venv.html
  - https://pipx.pypa.io/latest/
  - https://pipx.pypa.io/latest/how-to/install-pipx.html
  - https://www.sudo.ws/docs/man/sudoers.man/
  - https://docs.docker.com/reference/dockerfile/
  - https://github.com/astral-sh/uv/blob/0.11.32/crates/uv-python/src/managed.rs
  - https://docs.astral.sh/uv/pip/environments/
  - https://docs.astral.sh/uv/reference/cli/
  - https://docs.astral.sh/uv/guides/tools/
  - https://pythonspeed.com/articles/activate-virtualenv-dockerfile/
  - https://docs.brew.sh/Language-Runtimes-and-Packages
  - https://github.com/Homebrew/homebrew-core/blob/HEAD/Formula/p/python@3.14.rb
---

![4つの質問に答えて、externally-managed-environment の原因と最初に試す手順を絞り込む](widget:finder)

迷ったら、OS の Python には触らず、{{仮想環境|プロジェクトごとに分けた、Python の部品の置き場。消して作り直しても OS には影響しない}}を作ってそこへ入れます。

## エラー文の意味

「この Python に入れる部品は、pip ではなく別の道具が管理しています」という断りです。pip の故障ではありません。

Ubuntu や Debian では、OS のコマンドの一部も Python で動いています。pip が同じ場所を書き換えると、そのコマンドが壊れることがあります。そこで配布元が `EXTERNALLY-MANAGED` という印のファイルを置き、pip はそれを見て止まります。

止まるのは、次の2つがそろった時です。

- 仮想環境の外で pip を動かしている
- その Python の{{標準ライブラリ|Python に最初から付いてくる部品の集まり}}のフォルダーに、印のファイルがある

仮想環境の中なら、同じ印があっても止まりません。

## 原因と最初の一手

質問の答えは、表の上から順に当てはめています。

| 当てはまる答え | 原因 | 最初に試すこと | 根拠 |
|---|---|---|---|
| 仮想環境を作った | 外の pip が動いている | `.venv/bin/python -m pip install PACKAGE`。`uv venv` で作ったなら `uv pip install PACKAGE` | 手元で再現（コンテナでは未確認） |
| コンテナの中 | コンテナの OS にも印がある | Dockerfile で仮想環境を作り、PATH の先頭に置く | 公式文書の説明 |
| managed by uv と出た | {{uv|Python 本体や部品の導入をまとめて行う道具}} が入れた Python を変えようとした | `uv venv` の後に `uv pip install PACKAGE`。コマンドの道具なら `uv tool install PACKAGE` | 手元で再現 |
| brew install と出た | {{Homebrew|主に macOS で使われる、ソフトを入れるための道具}} の Python を変えようとした | 仮想環境を作って入れる | 公式文書の説明 |
| コマンドの道具を入れたい | OS の Python に入れようとした | {{pipx|Python 製のコマンドを、1つずつ専用の仮想環境に入れる道具}} で入れる | 手元で再現 |
| 上のどれでもない | OS の Python に直接入れようとした | 仮想環境を作って入れる | 手元で再現 |

OS が配っている版で足りるなら、`sudo apt install python3-requests` のように {{apt|Ubuntu や Debian で、OS のソフトを入れるコマンド}} で入れる方法もあります。名前は `python3-` で始まるものが多く、版は PyPI より古いことがあります。

## 手元で起こした結果

2026年12月29日に、Ubuntu 24.04.5 の Python 3.12.3 と pip 24.0 で確かめました。この環境の `python3` は別の版を指すので、`python3.12` と書いて実行しています。

仮想環境の外で実行した時の、最初の部分です。

```text
$ python3.12 -m pip install cowsay
error: externally-managed-environment

× This environment is externally managed
╰─> To install Python packages system-wide, try apt install
    python3-xyz, where xyz is the package you are trying to
    install.
```

`--user` を付けても、同じエラーで止まりました。

紛らわしいのは、仮想環境を作った後にも出る場合です。どの pip が動くかは、`--version` の from の後ろで見分けられます。

```text
$ python3.12 -m pip --version
pip 24.0 from /usr/lib/python3/dist-packages/pip (python 3.12)

$ .venv/bin/python -m pip --version
pip 24.0 from /tmp/pipdemo/.venv/lib/python3.12/site-packages/pip (python 3.12)
```

1つ目は OS 側なので止まり、2つ目では入りました。あるシェルで有効化しても、別に開いたシェルでは OS 側の pip に戻ります。Dockerfile の `RUN` も1つずつ別のシェルなので、有効化は次の `RUN` に続きません。

もう1つ、`uv venv` で作った環境には pip が入っていません。有効化しても、`pip` と打つと外の pip が動いて同じエラーになりました。場所を直接書いても、今度は pip が見つかりません。`uv pip` に変えると入りました。

```text
$ .venv/bin/python -m pip install cowsay
/tmp/fix1/a/.venv/bin/python: No module named pip

$ uv pip install cowsay
 + cowsay==6.1
```

uv が入れた Python では、途中の文が変わります。

```text
╰─> This Python installation is managed by uv and should not be modified.
```

コンテナと Homebrew は手元で起こしていません。部品の中でも「公式文書の説明」と分けています。pipx は apt ではなく、専用の仮想環境に入れた 1.22.0 で確かめました。

## 避けたい対処

エラー文には `--break-system-packages` という抜け道も書かれています。付ければ進みますが、OS のコマンドが使う部品より、後から入れたものが優先して読まれることがあります。仕様も、危険だと伝わる名前にするよう求めています。

印のファイルを消すのも同じです。毎回の確認がなくなる分、気づかずに入れてしまいます。

作り直せるコンテナなら影響は小さめです。それでも PEP 668 の著者は、仮想環境を使うほうがよいと書いています。

## 再発を防ぐ

- プロジェクトを始める時に、最初に `python3 -m venv .venv` を実行します。
- `pip` ではなく `.venv/bin/python -m pip` と書くと、入れる先を取り違えません。手順書やスクリプトにも向いています。
- `uv venv` で作るなら、入れる時も `uv pip install` にそろえます。pip も使いたい時は `uv venv --seed` で作ると、pip 入りになります。
- 使う部品は `requirements.txt` に書いておくと、仮想環境を消しても作り直せます。

uv で仮想環境を作って進める例は、[torrent infohashを決定的にする仕様 値がずれる理由を実測](/articles/deterministic-torrent-infohash-open-weight-models)の手順にあります。

## まとめ

- まず `pip --version` で、どの pip が動いているかを見てください。
- 自分のコードで使うなら仮想環境、コマンドとして使うなら pipx に入れます。

## 参考リンク

- [Externally Managed Environments（Python の仕様）](https://packaging.python.org/en/latest/specifications/externally-managed-environments/)
- [PEP 668](https://peps.python.org/pep-0668/)
- [Python 公式: venv](https://docs.python.org/3/library/venv.html)
- [pipx](https://pipx.pypa.io/latest/)
- [pipx の入れ方](https://pipx.pypa.io/latest/how-to/install-pipx.html)
- [sudoers（secure_path）](https://www.sudo.ws/docs/man/sudoers.man/)
- [Dockerfile の書き方（ENV）](https://docs.docker.com/reference/dockerfile/)
- [uv 0.11.32 のソース（印のファイルの文）](https://github.com/astral-sh/uv/blob/0.11.32/crates/uv-python/src/managed.rs)
- [uv: Python 環境の使い方](https://docs.astral.sh/uv/pip/environments/)
- [uv: コマンド一覧（--break-system-packages、--seed）](https://docs.astral.sh/uv/reference/cli/)
- [uv: 道具の入れ方（uv tool install）](https://docs.astral.sh/uv/guides/tools/)
- [Dockerfile と仮想環境の有効化（Python⇒Speed）](https://pythonspeed.com/articles/activate-virtualenv-dockerfile/)
- [Homebrew: 言語とパッケージ](https://docs.brew.sh/Language-Runtimes-and-Packages)
- [Homebrew の python@3.14（印のファイルの文）](https://github.com/Homebrew/homebrew-core/blob/HEAD/Formula/p/python@3.14.rb)

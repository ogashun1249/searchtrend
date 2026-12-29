# 原因と質問の答えの根拠

確かめた環境: Ubuntu 24.04.5 LTS、Python 3.12.3、pip 24.0、uv 0.11.32、pipx 1.22.0（専用 venv に導入）。実行は 2026-12-28 23:43〜 UTC（日本時間 12-29 朝）。作業場所は /tmp/pipdemo と /tmp/emrepro、審査後の直しの確認は /tmp/fix1（2026-12-28 23:55〜 UTC）。uv の出力からは、この環境だけの UV_NATIVE_TLS の警告を省いた。`python3` は 3.13 を指すため `python3.12` と書いて実行した。最後に `python3.12 -c "import cowsay"` が ModuleNotFoundError になり、システムの Python に入っていないことを確かめた。

## 原因ごとの根拠

| 原因 (key) | 質問の答え | 区分 | 手元の出力、または出典の記述 |
|---|---|---|---|
| lib | venv なし・PC・import する部品・apt install | 再現 | `python3.12 -m pip install cowsay` → `error: externally-managed-environment`（終了コード 1、apt install の案内）。`sys.prefix != sys.base_prefix` → `False`。直し: venv を作り `.venv/bin/python -m pip install cowsay` → `Successfully installed cowsay-6.1` |
| venv | venv を作った | 再現 | .venv がある状態で `python3.12 -m pip --version` → `pip 24.0 from /usr/lib/python3/dist-packages/pip (python 3.12)`、install は同じエラー。`.venv/bin/python -m pip --version` → `/tmp/pipdemo/.venv/...`、`sys.prefix != sys.base_prefix` → `True`、install は成功。有効化したシェルの次に開いたシェルでは `/usr/bin/python3.12` に戻りエラー |
| venv（uv venv で作った） | venv を作った | 再現 | `uv venv --python /usr/bin/python3.12` → `.venv/bin` に pip がない。`.venv/bin/python -m pip install cowsay` → `No module named pip`（終了コード 1）。有効化しても `pip` は外（`/usr/local/bin/pip`）。uv の Python 3.12.13 で作って有効化した場合も `pip` は uv の Python 側で、`pip install cowsay` → managed by uv のエラー（終了コード 1）。直し: `uv pip install cowsay` → `+ cowsay==6.1`（終了コード 0）、`.venv/bin/python` から import できた。`python3.12 -m venv` で作った環境でも `uv pip install` は成功。`uv venv --seed` → `+ pip==26.3.1`、`.venv/bin/python -m pip install cowsay` も成功 |
| app | venv なし・PC・コマンドの道具 | 再現（エラーは lib と同じ操作） | `pipx install --python /usr/bin/python3.12 pycowsay` → `installed package pycowsay 0.0.0.2, installed using Python 3.12.3`、コマンドも動いた。apt / dnf / brew での pipx の導入は pipx 公式の手順で、未実行 |
| uv | managed by uv | 再現 | `uv python install 3.12` で入れた 3.12.13 の `-m pip install cowsay` → `This Python installation is managed by uv and should not be modified.`（終了コード 1）。`uv venv`（その Python を `--python` で指定）→ `uv pip install cowsay` → `+ cowsay==6.1`。文は uv 0.11.32 の managed.rs 292〜293 行と一致。コマンドの道具: `uv tool install --python /usr/bin/python3.12 pycowsay` → `Installed 1 executable: pycowsay`、コマンドも動いた |
| container | コンテナ | 公式文書 | 仕様の「Keep the marker file in container images」。Docker は動かせず未ビルド。venv の bin を PATH の先頭に置くと `pip` が venv 側になることだけ、シェルで確かめた。`ls` の出力例はホストの Ubuntu のもの |
| brew | brew install | 公式文書 | Homebrew 文書「Homebrew marks its current Python as externally managed according to PEP 668」と venv・pipx の手順、pip を上げないという注意。文は python@3.14 の formula。未実行 |

## 部品の動作（期待値は別の Python スクリプトで計算）

判定は venv → container → uv → brew → app → lib の順。「分からない」は全部の答えに広げ、残る原因を並べる。全135通り（3×3×3×5）をブラウザーで選び、主な原因と残る候補が期待値と一致した（不一致 0）。

| venv | 場所 | 入れたいもの | エラー文 | 期待値（主な原因） | 残る候補 |
|---|---|---|---|---|---|
| no | host | lib | apt | lib | なし |
| yes | host | lib | apt | venv | なし |
| yes | host | lib | uv | venv（手順に uv pip install も出る） | なし |
| yes | container | lib | apt | venv（Dockerfile の補足と「コンテナでは未確認」が出る） | なし |
| no | container | app | apt | container | なし |
| no | host | lib | uv | uv | なし |
| no | host | lib | brew | brew | なし |
| no | host | app | other | app | なし |
| 分からない | host | lib | apt | lib | venv |
| 分からない | 分からない | 分からない | 分からない | lib | 他の5つ全部 |

## 本文と「避けたい対処」の根拠

| 記述 | 根拠 |
|---|---|
| 2つの条件がそろうと止まる | 仕様「Marking an interpreter as using an external package manager」 |
| `--user` でも止まる | 手元: `python3.12 -m pip install --user cowsay` → 同じエラー、終了コード 1。pipx の導入手順にも同じ説明 |
| 後から入れたものが優先して読まれる | 仕様「Create separate distro and local directories」（local を distro より前に置く勧め）。手元では --break-system-packages を実行していない |
| 抜け道は危険だと伝わる名前に | 仕様「should carry some connotation that its use is risky」 |
| コンテナでは影響が小さめ、それでも venv を勧める | PEP 668 の Use cases（single-application container image）と著者の見解 |
| sudo は PATH を置き換えることがある | sudoers の secure_path。この作業環境の sudo は PATH を保つ設定なので再現せず、「公式文書の説明」と書いた |
| uv の --break-system-packages は CI 向け | uv の CLI 一覧の WARNING |
| lib と venv の見分け方 | 手元: `ls -d .venv` は venv を作った場所で `.venv`、ない場所で `No such file or directory`（終了コード 2）。`sys.prefix != sys.base_prefix` はどちらも False なので、これだけでは分からない |
| RUN ごとに有効化が切れる | Python⇒Speed の解説「Every RUN line in the Dockerfile is a different process」。手元では `sh -c` を2回に分けて、1回目の有効化が2回目に残らないことだけを確かめた。Docker はデーモンがなく未ビルド |
| python3-full が要る場合 | Ubuntu の印のファイルの文（手元のエラー出力）。venv の失敗そのものは起こしていない |
| apt の python3-requests | `apt-get -s install`（模擬実行）で 2.31.0 が候補に出た。導入はしていない |

## 先行ページの確認

2026-12-28 に日本語と英語で1回ずつ検索した（「質問に答える 診断」「interactive troubleshooter wizard decision tree」）。出てきたのは解説記事、公式文書、フォーラムで、質問で絞る無料ページは見つからなかった。網羅的ではない。

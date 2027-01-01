---
title: TypeScript 7.1の速度を実測 7.0の約2倍でメモリは約半分
keyword: TypeScript 7.1 速度
slug: typescript-7-1-vs-7-0-benchmark
date: 2026-12-25
level: 初級
description: TypeScript 7.1の速度を7.0と比べると、zodの型検査は1.77〜2.60倍速く、最大メモリは38〜55%減りました。checkersを1・2・4に変えた結果と、終了コードの違いも載せます。
category: devtools
tags: [typescript, tsc, 型検査, ci, 性能測定]
stack: [TypeScript 7.1.2, TypeScript 7.0.2, zod 4.6.7, Node.js 22]
sources:
  - https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/
  - https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/
  - https://www.npmjs.com/package/typescript
  - https://www.npmjs.com/package/zod
  - https://www.npmjs.com/package/@vue/content-mapper
verify_dir: runs/2026-12-25/verify/typescript-7-1-vs-7-0-benchmark
---

> **この記事のポイント**
> - {{TypeScript|JavaScript に「この値は数値」といった型の情報を足したプログラミング言語}} 7.1 では、コードの誤りを探す{{型検査|数値を入れる場所に文字を入れていないかなどを、プログラムを動かす前に調べる作業}}が 7.0 より速く、少ないメモリで済みます。
> - {{zod|入力されたデータが決めた形どおりかを調べる、TypeScript 向けの部品集}} のコードを4コアで調べると、4.27 秒が **1.81 秒（2.36倍）** に縮み、最大メモリは 1470MiB から 688MiB に減りました。
> - 7.0 で型検査の待ち時間やメモリ不足に困っている人は、早めに試す価値があります。

## 解説：TypeScript 7.1 の速度は 7.0 からどう変わったか

TypeScript 7.1 の正式版が 2026 年 12 月 17 日に公開されました。

7 系は、TypeScript の検査役である `tsc` コマンドを {{Go|Google が開発したプログラミング言語。複数の処理を同時に進めるプログラムを書きやすい}} で作り直した系統です（[7.0 の公式発表](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/)、2026 年 7 月）。7.1 には、メモリの負担を減らし、ビルドを速くする最適化が多数入りました。

Microsoft の公式ブログの表では、5つのプロジェクトの型検査が 7.0 より 1.2〜2.2 倍速くなりました。ただ、2.2 倍は1つだけで、残りは 1.2〜1.4 倍です。

手元では zod のコードで、7.0.2 と 7.1.2 を比べました。

## 技術のしくみ：checkers が手分けして型を調べる

![tsc が複数の checker で同時に型を調べる流れ](fig:how-it-works)

`tsc` は、型を調べる係（checker）を何人か同時に走らせます。人数は `--checkers` で変えられ、既定は4です。

係を増やすと速くなりますが、メモリも増えます。[7.0 の公式発表](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/)は、係どうしで同じ作業が重なることがあり、増やすとメモリも増えやすいと説明しています。

手元で 7.1.2 が扱った型の数を1回ずつ調べると、1人で 594,330、4人で 902,779 でした。

![7.0.2 と 7.1.2 の時間と最大メモリを比べた棒グラフ](fig:before-after)

意外だったのは、7.1.2 の1人が 7.0.2 の4人に勝ったことです。時間は 3.13 秒対 4.27 秒、メモリは約3分の1で済みました。

## 実践：zod のソースで 7.0 と 7.1 を測り比べる

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Ubuntu 24.04.5 LTS（仮想マシン＝ソフトで作ったコンピューター） |
| CPU / メモリ | Intel Xeon 2.10GHz 4コア / 15GiB |
| Node.js / npm | 22.24.0 / 10.9.9 |
| 比べた版 | TypeScript 7.0.2 と 7.1.2 |
| 検査の対象 | zod 4.6.7 の `src`（332ファイル、88,727行） |
| 計測の道具 | GNU time 1.9、taskset（使うコアを絞るコマンド）、Python 3 |

### 手順

4{{コア|CPU の中で実際に計算をする部分。数が多いほど、同時に進められる作業が増える}}以上の Linux と、Node.js、Python 3 がある前提です。手順 7 だけ `package` に移り、ほかは `ts-bench` フォルダーで作業します。

1. フォルダーを作って移動します。

```bash
mkdir ts-bench && cd ts-bench
```

2. 時間とメモリを測る `time` コマンドを入れます。

```bash
sudo apt-get install -y time
```

3. TypeScript 7.0.2 を {{npm|Node.js に付いてくる、公開された部品（パッケージ）を入れるための道具}} で入れます。

```bash
npm i --ignore-scripts --prefix ts70 typescript@7.0.2
```

4. 7.1.2 を別のフォルダーに入れます。

```bash
npm i --ignore-scripts --prefix ts71 typescript@7.1.2
```

5. zod の配布ファイルを取得します。

```bash
npm pack zod@4.6.7
```

6. 取得したファイルを展開します。`package` フォルダーができます。

```bash
tar xzf zod-4.6.7.tgz
```

7. zod のテストが使う部品を `package` の中に入れ、元のフォルダーに戻ります。

```bash
cd package
npm i --ignore-scripts --save-exact vitest@5.1.2 @types/node@22.20.8 \
  benchmark@2.1.4 @types/benchmark@2.1.5 @web-std/file@3.0.3 recheck@4.6.2 \
  esbuild@0.28.2 @seriousme/openapi-schema-validator@2.12.0
cd ..
```

8. テストを含めて検査する設定ファイルを作ります。

```{ .json title="package/tsconfig.all.json" }
{
  "compilerOptions": {
    "target": "es2022",
    "lib": ["es2023", "dom", "dom.iterable"],
    "module": "nodenext",
    "moduleResolution": "nodenext",
    "customConditions": ["@zod/source"],
    "types": ["node"],
    "strict": true,
    "skipLibCheck": true,
    "noEmit": true
  },
  "include": ["src"]
}
```

配布物に検査用の設定が無いため、これは自作です。面倒だったのは、テストが `zod/v4` という名前で自分自身を読み込む点です。`customConditions` で行き先を `src` に向けました。

9. 本体だけを検査する設定も作ります。

```{ .json title="package/tsconfig.lib.json" }
{
  "extends": "./tsconfig.all.json",
  "exclude": ["src/**/tests/**", "src/v3/benchmarks/**"]
}
```

10. 2つの版を交互に測るスクリプトを作ります。

```{ .bash title="bench.sh" }
#!/usr/bin/env bash
# usage: bench.sh <tsc 7.0> <tsc 7.1> <project dir> <results.csv>   env: TIME=time のパス, CPUS=taskset の CPU 一覧
set -euo pipefail
old=$1 new=$2 proj=$3 csv=$4
TIME=${TIME:-/usr/bin/time} CPUS=${CPUS:-0-3} RUNS=${RUNS:-5} CONFIGS=${CONFIGS:-"all lib"}
tmp=$(mktemp)
[ -s "$csv" ] || echo "cpus,config,checkers,run,version,sec,rss_kb,exit,loadavg1" > "$csv"
cd "$proj"
for cfg in $CONFIGS; do
  for v in "$old" "$new"; do "$v" -p tsconfig.$cfg.json > /dev/null; done   # 1回目は捨てる
  for run in $(seq "$RUNS"); do
    for c in 1 2 4; do
      # 奇数回は 7.0 が先、偶数回は 7.1 が先
      if (( run % 2 )); then order=("$old" "$new"); else order=("$new" "$old"); fi
      for tsc in "${order[@]}"; do
        load=$(cut -d' ' -f1 /proc/loadavg)
        code=0
        taskset -c "$CPUS" "$TIME" -f '%e,%M' -o "$tmp" "$tsc" -p tsconfig.$cfg.json --checkers $c > /dev/null || code=$?
        echo "$CPUS,$cfg,$c,$run,$("$tsc" --version | cut -d' ' -f2),$(tail -1 "$tmp"),$code,$load" >> "$csv"
      done
    done
  done
done
```

11. 集計用のスクリプトを作ります。

```{ .python title="summary.py" }
import csv, statistics as st, sys
from collections import defaultdict
g = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    assert r["exit"] == "0", r
    g[r["cpus"], r["config"], r["checkers"], r["version"]].append((float(r["sec"]), int(r["rss_kb"]) / 1024))
print("| CPU | 対象 | checkers | 7.0.2 秒（最小〜最大） | 7.1.2 秒 | 倍率 | 7.0.2 MiB | 7.1.2 MiB | メモリ差 |\n|" + "---|" * 9)
for cpus, cfg, c in dict.fromkeys(k[:3] for k in g):
    (os, om), (ns, nm) = (list(zip(*g[cpus, cfg, c, v])) for v in ("7.0.2", "7.1.2"))
    s = lambda x, d: f"{st.median(x):.{d}f}（{min(x):.{d}f}〜{max(x):.{d}f}）"
    print(f"| {cpus} | {cfg} | {c} | {s(os,2)} | {s(ns,2)} | {st.median(os)/st.median(ns):.2f}x "
          f"| {s(om,0)} | {s(nm,0)} | {(st.median(nm)/st.median(om)-1)*100:.1f}% |")
```

12. 4コアで測ります。

```bash
bash bench.sh "$PWD/ts70/node_modules/.bin/tsc" "$PWD/ts71/node_modules/.bin/tsc" "$PWD/package" "$PWD/results.csv"
```

13. 使えるコアを2個に絞り、もう一度測ります。手元では、手順 12 と合わせて約6分でした。

```bash
CPUS=0-1 bash bench.sh "$PWD/ts70/node_modules/.bin/tsc" "$PWD/ts71/node_modules/.bin/tsc" "$PWD/package" "$PWD/results.csv"
```

14. 結果を表にします。

```bash
python3 summary.py results.csv
```

出力のうち、4コア・テスト込み・checkers 4 の行です。

```text
| 0-3 | all | 4 | 4.27（4.10〜4.52） | 1.81（1.75〜2.12） | 2.36x | 1470（1417〜1490） | 688（684〜696） | -53.2% |
```

### 結果

以下は各5回の{{中央値|数値を小さい順に並べたとき、ちょうど真ん中に来る値}}です。メモリの単位は {{MiB|メモリの量の単位。1MiB は 1,048,576 バイトで、1MB より少し大きい}} で、検査中に最も多く使った量を表します。

#### 公式の表と並べる

| 指標（7.0 → 7.1） | 公式値（[公式ブログ](https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/)） | 手元値・条件の違い |
|---|---|---|
| 型検査の時間 | 1.2〜2.2倍<br>最大は mui-docs の 19.1秒 → 8.77秒 | 4コアで 1.77〜2.36倍、2コアで 1.89〜2.60倍<br>対象は zod。checkers は 1・2・4 |
| 最大メモリ | 26.6〜49.2% 減<br>最大は mui-docs の 7,043 → 3,580MiB | 4コアで 40.6〜53.5% 減、2コアで 38.2〜54.7% 減<br>time コマンドの値。公式の測り方は未確認 |

公式の条件は checkers 4 と `--noEmit`（ファイルを出力しない）です。対象が違い、測った機械の記載も見つからないので、「公式より速い」とは読めません。

それでも、試した 12 条件のすべてで、**7.1.2 の最も遅い回が 7.0.2 の最も速い回より速い**結果でした。

#### checkers はいくつがよいか

テスト込みの結果です。各欄は「時間 / 最大メモリ」を表します。

| コア数 | checkers | 7.0.2 | 7.1.2 |
|---|---|---|---|
| 4 | 1 | 6.14秒 / 1023MiB | 3.13秒 / 517MiB |
| 4 | 2 | 4.69秒 / 1202MiB | 2.17秒 / 559MiB |
| 4 | 4 | 4.27秒 / 1470MiB | 1.81秒 / 688MiB |
| 2 | 1 | 7.94秒 / 983MiB | 3.71秒 / 527MiB |
| 2 | 2 | 5.64秒 / 1290MiB | 2.46秒 / 584MiB |
| 2 | 4 | 7.43秒 / 1494MiB | 2.86秒 / 717MiB |

4コアでは、多いほど速くなりました。7.1.2 は1から4に増やすと 1.7 倍速くなり、メモリは 33% 増えます。

2コアでは、**既定の4より2の方が速く**、メモリも少なく済みました。ただし 7.1.2 の時間は、2が 2.19〜2.83 秒、4が 2.65〜3.36 秒と一部重なります。

本体だけの検査は、7.1.2 ならどの条件も1秒未満でした。

#### 終了コードが 1 から 2 に変わった

わざと型の誤りを1つ入れると、どちらの版も同じエラーを出しました。ところが `--noEmit` を付けた時の{{終了コード|コマンドが終わる時に返す番号。0 は成功、それ以外は失敗などを表す}}は、7.0.2 が 1、7.1.2 が 2 です。

6.0.3 も 2 でした。公式ブログの本文に、この違いの説明は見つかりませんでした。

#### Vue のファイルも小さな例で検査できた

{{Vue|Web の画面を作るための部品集。画面の部品を .vue という独自形式のファイルに書く}} の `.vue` ファイルを `tsc` で調べる `@vue/content-mapper` も試しました。まだ開発途中の alpha 版です。

自作の2ファイルに入れた誤り2件は、専用コマンド `vue-tsc` 3.4.4 と同じ内容で見つかりました。

- `--runExternalCode` を付けないと TS18068 で止まります。外部の部品のコードを動かす許可なので、信頼できる部品にだけ使います。
- 版を指定せずに入れると古い alpha.0 になります。手元では 4.0.0-alpha.18 を指定しました。

#### 測っていないこと

- エディターの反応、変更した分だけの検査、実際の CI のマシンは未計測です。
- 回ごとの揺れもあります。2コア・checkers 2 の 7.0.2 は 5.37〜7.53 秒でした。
- zod で効果が大きかった理由は調べていません。

## まとめ

- 終了コードが 1 かどうかで失敗を判定しているスクリプトは、上げる前に「0 以外」へ直しておくと安全です。
- 2コアの環境では `--checkers 2` も測ります。
- 自分のプロジェクトで `npx -p typescript@7.1.2 tsc --noEmit --extendedDiagnostics` を動かし、今の版と時間を比べてください。

### 活かし方

取り入れやすいのは {{CI|コードを変更するたびに、検査やテストを専用のマシンで自動実行するしくみ}} での型検査です。実行時間で課金されるサービスなら、費用も減らせそうです（未検証）。

手元の結果（テスト込み）から選ぶなら、4コアは既定の4、2コアは `--checkers 2` が出発点です。メモリが足りない時は `--checkers 1` を試します。7.1.2 の4コアでは、4の時より約25%少なく済みました。

`bench.sh` を土台に、そのマシンに合う checkers を提案するコマンドも作れそうです（未検証）。

TypeScript 7 系は、世界中の Web 開発で使われる検査役を Go で置き換えました。7.1 に上げると、zod と公式の5プロジェクトでは待ち時間もメモリも減りました。

ただし、上げた後に新しい型エラーが出る場合があります。7.1 の公式ブログは、ブラウザー向けの型の変更と、条件で型を切り替える書き方への検査の強化を挙げています。

実行時の速さは、[Bun 1.5の実測 bun compileでExpressの起動が約1/4](/articles/bun-1-5-compile-aot-benchmark) で測っています。

Rust で速さとファイルの大きさを関数ごとに選ぶ方法は、[Rust 1.101 の optimize 属性を実測 関数ごとに最適化を選ぶ](/articles/rust-1-101-function-opt-level)で測っています。

## 参考リンク

- [Announcing TypeScript 7.1（公式ブログ）](https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/)
- [Announcing TypeScript 7.0（公式ブログ）](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/)
- [typescript（npm）](https://www.npmjs.com/package/typescript)
- [zod（npm）](https://www.npmjs.com/package/zod)
- [@vue/content-mapper（npm）](https://www.npmjs.com/package/@vue/content-mapper)

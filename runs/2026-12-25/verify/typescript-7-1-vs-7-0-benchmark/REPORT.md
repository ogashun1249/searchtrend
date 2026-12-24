---
topic: typescript-7-1-vs-7-0-benchmark
result: success
environment: Ubuntu 24.04.5（kernel 6.18.44、VM）、Intel Xeon 2.10GHz 4 vCPU、メモリ 15GiB、Node.js v22.24.0、npm 10.9.9、TypeScript 7.0.2 / 7.1.2（比較用に 6.0.3）、GNU time 1.9
---
## 試したこと
実行した部分
1. typescript@7.0.2 と 7.1.2 を別ディレクトリに入れ、zod 4.6.7 の `src` を自作 tsconfig で型検査。テスト・ベンチ込み（all）と本体だけ（lib）の2条件。
2. `--checkers` 1・2・4 で各5回、GNU time の経過時間と最大 RSS を計測。版の順番は1回ごとに入れ替え、設定ごとに各版1回の空走りをしてから開始。
3. 計画に無い追加: `taskset` で CPU を2個に制限して同じ計測（小さな CI ランナーの近似）。
4. 陰性対照として型エラーを1つ入れ、両版が検出するかを確認。終了コードの違いに気づいたので追加で確認。
5. 副次: `@vue/content-mapper` 4.0.0-alpha.18 を自作の .vue 2ファイルで試し、vue-tsc 3.4.4 と診断を比較。

実行していない部分
- 公式表の5リポジトリ（bluesky、mui-docs、sentry、t3code-server、vscode）での計測。
- エディターの応答、`--build`、`--incremental`、`--watch`、emit。
- 実際の CI ランナー、macOS、Windows。5 コア以上での計測。
- 大きな Vue プロジェクトや Astro・Svelte の content mapper。

## 結果
- 型検査: 動いた。zod の src は両版とも all・lib の両条件でエラー 0、終了コード 0。
- 時間とメモリ（中央値、括弧は最小〜最大、各5回。CPU 0-3 は4個、0-1 は2個に制限）:

| CPU | 対象 | checkers | 7.0.2 秒（最小〜最大） | 7.1.2 秒 | 倍率 | 7.0.2 MiB | 7.1.2 MiB | メモリ差 |
|---|---|---|---|---|---|---|---|---|
| 0-3 | all | 1 | 6.14（5.97〜6.78） | 3.13（2.96〜3.24） | 1.96x | 1023（967〜1041） | 517（505〜524） | -49.5% |
| 0-3 | all | 2 | 4.69（4.21〜5.64） | 2.17（1.91〜2.48） | 2.16x | 1202（1190〜1229） | 559（552〜566） | -53.5% |
| 0-3 | all | 4 | 4.27（4.10〜4.52） | 1.81（1.75〜2.12） | 2.36x | 1470（1417〜1490） | 688（684〜696） | -53.2% |
| 0-3 | lib | 1 | 1.46（1.39〜1.59） | 0.80（0.73〜0.89） | 1.82x | 297（292〜300） | 177（171〜179） | -40.6% |
| 0-3 | lib | 2 | 1.22（1.11〜1.25） | 0.69（0.59〜0.75） | 1.77x | 361（351〜362） | 180（174〜183） | -50.1% |
| 0-3 | lib | 4 | 1.13（1.06〜1.32） | 0.54（0.50〜0.56） | 2.09x | 375（372〜400） | 213（209〜220） | -43.1% |
| 0-1 | all | 1 | 7.94（7.70〜8.50） | 3.71（3.63〜4.19） | 2.14x | 983（976〜1037） | 527（503〜534） | -46.4% |
| 0-1 | all | 2 | 5.64（5.37〜7.53） | 2.46（2.19〜2.83） | 2.29x | 1290（1225〜1315） | 584（570〜596） | -54.7% |
| 0-1 | all | 4 | 7.43（6.79〜8.19） | 2.86（2.65〜3.36） | 2.60x | 1494（1407〜1503） | 717（689〜729） | -52.0% |
| 0-1 | lib | 1 | 1.81（1.76〜1.84） | 0.96（0.94〜0.98） | 1.89x | 291（291〜296） | 180（172〜181） | -38.2% |
| 0-1 | lib | 2 | 1.48（1.36〜1.71） | 0.78（0.76〜0.83） | 1.90x | 372（358〜382） | 183（181〜186） | -50.8% |
| 0-1 | lib | 4 | 1.71（1.59〜1.75） | 0.72（0.69〜0.82） | 2.38x | 379（372〜396） | 216（213〜221） | -43.1% |

- content mapper（alpha）: 小さな例で動いた。検出した2件は、位置・番号・文面とも vue-tsc 3.4.4 と同じ。`--runExternalCode` を付けないと TS18068 で止まる。

## 記事で使える事実（実測・確認済み）
手元の実測
- 4 CPU・`--checkers 4`・テスト込み: 4.27秒 → 1.81秒（2.36倍）、最大メモリ 1470 → 688 MiB（-53.2%）。
- 4 CPU の6条件では 1.77〜2.36倍、メモリ -40.6〜-53.5%。2 CPU の6条件では 1.89〜2.60倍、メモリ -38.2〜-54.7%。
- 全12条件で、7.1.2 の最も遅い回が 7.0.2 の最も速い回より速かった。
- 7.1.2 の checkers 1 と 4（4 CPU、all）: 3.13秒・517 MiB と 1.81秒・688 MiB。1.7倍速くなる代わりにメモリは 33% 増。
- 7.1.2 の `--checkers 1`（3.13秒、517 MiB）は、7.0.2 の `--checkers 4`（4.27秒、1470 MiB）より速く、メモリは約3分の1。
- CPU 2個・all では、両版とも checkers 2 の中央値が最も小さい（7.0.2: 5.64秒、7.1.2: 2.46秒）。4 にすると 7.43秒・2.86秒。7.1.2 は幅が重なる（2.19〜2.83 と 2.65〜3.36）。
- CPU 2個・lib の 7.1.2 は例外で、checkers 4（0.72秒）が 2（0.78秒）より小さい。幅は重なり、差は 0.1秒未満。
- checkers を増やすと検査する型も増える（7.1.2、all: 1 で 594,330、4 で 902,779）。メモリが増える理由と整合する（見立て）。
- 型エラーがあるときの `tsc --noEmit` の終了コードは、7.0.2 が 1、7.1.2 と 6.0.3 が 2。公式記事の本文に "exit code" の記述は見つからなかった。終了コード 1 だけを見る CI スクリプトは要確認。

公式の数値（2026-12-24 に原文の HTML で確認。条件は既定の 4 type-checker threads と `--noEmit`。測定した機械の記載は見つからない）

| 対象 | 7.0 | 7.1 | 倍率 | 時間の削減 | メモリ 7.0 | メモリ 7.1 | 削減 |
|---|---|---|---|---|---|---|---|
| bluesky | 3.97s | 3.3s | 1.2x | 16.9% | 2,036 MiB | 1,466 MiB | 28.0% |
| mui-docs | 19.1s | 8.77s | 2.2x | 54.2% | 7,043 MiB | 3,580 MiB | 49.2% |
| sentry | 17.5s | 12.8s | 1.4x | 26.6% | 6,459 MiB | 4,668 MiB | 27.7% |
| t3code-server | 23s | 16.9s | 1.4x | 26.5% | 6,716 MiB | 4,768 MiB | 29.0% |
| vscode | 19.4s | 14.9s | 1.3x | 23.0% | 8,401 MiB | 6,162 MiB | 26.6% |

- 計画の「1.2〜2.2倍（2.2倍は mui-docs だけ）、メモリ -27〜-49%」は原文と合う。
- 手元の結果は公式表の多く（1.2〜1.4倍）より大きく、mui-docs に近い。対象も機械も違うので「公式より速い」とは書けない。

## 記事で使えるコード
example/tsconfig.all.json
```json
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
example/tsconfig.lib.json
```json
{
  "extends": "./tsconfig.all.json",
  "exclude": ["src/**/tests/**", "src/v3/benchmarks/**"]
}
```
example/bench.sh
```bash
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
example/summary.py
```python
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
副次で使った Vue の tsconfig.json（実行は `npx tsc --runExternalCode`）
```json
{
  "compilerOptions": {
    "target": "es2022",
    "module": "esnext",
    "moduleResolution": "bundler",
    "strict": true,
    "noEmit": true,
    "skipLibCheck": true,
    "types": []
  },
  "include": ["src"],
  "contentMappers": [{ "package": "@vue/content-mapper", "options": { "target": 3.5 } }]
}
```
## 注意点・ハマりどころ
- 計画の「src に .ts 456 ファイル」は誤り。456 はパッケージ全体の数（.d.ts 124 を含む）で、`src` は 332（うち tests 198）、88,727 行。lib 条件で対象になる src は 125。
- zod の公式 tsconfig は npm の配布物に無い。使った設定は自作で、zod の開発で使われている設定とは違う可能性がある。
- テストは `zod/v4` などの自己参照で import する。`customConditions: ["@zod/source"]` を付けて src に向けた。
- all 条件にはテスト用の依存（vitest など。版は log.md）が要る。
- 最大 RSS は GNU time の値で、`--extendedDiagnostics` の Memory used とは別の指標（7.1.2・checkers 4 で 703,404 KB と 542,981 KB）。公式表のメモリがどちらかは確かめていない。
- 共有の可能性がある VM での計測で、回ごとの幅がある（例: 2 CPU・checkers 2 の 7.0.2 は 5.37〜7.53秒）。1秒前後の lib の倍率は誤差の影響が大きい。
- loadavg は計測中 1.09〜2.60。直前の自分の計測の負荷を含むので、他の負荷が無かった証拠にはならない。
- `taskset` は CPU 数だけの制限で、メモリの上限や実際の CI ランナーは再現していない。
- なぜ zod で効果が大きいのかは調べていない。型の計算が多いライブラリだからというのは見立て。
- `@vue/content-mapper` の npm の latest タグは古い 4.0.0-alpha.0。今回は 4.0.0-alpha.18 を版指定で入れた。alpha 版の小さな例での観察なので、互換性の結論には使えない。
- `--runExternalCode` は npm パッケージのコードを実行する許可になる。
- 計測対象は 7.1.2。公式表の「7.1」がどのパッチ版かは確かめていない。

## 参照した一次情報
- https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/
- https://www.npmjs.com/package/typescript （npm レジストリで版を確認）
- https://www.npmjs.com/package/zod （npm pack で取得）
- https://www.npmjs.com/package/@vue/content-mapper （npm レジストリで版を確認）

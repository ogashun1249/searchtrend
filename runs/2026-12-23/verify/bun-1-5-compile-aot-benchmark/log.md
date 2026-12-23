# 検証ログ bun-1-5-compile-aot-benchmark
この log は作業後にまとめて書いた。出力は実行時の表示の写し（`|` は改行）。計測は1つずつ順に実行した。

## 1. 環境と導入
```
$ npm i --save-exact bun@1.5.0 express@5.3.0 hono@5.0.5 @hono/node-server@2.1.13 terser@5.51.4 autocannon@9.0.0
$ npm audit signatures
128 packages have verified registry signatures
9 packages have verified attestations
$ ./node_modules/.bin/bun --version
1.5.0
$ curl -fsSLO https://nodejs.org/dist/v26.15.0/node-v26.15.0-linux-x64.tar.xz ; curl -fsSLO https://nodejs.org/dist/v26.15.0/SHASUMS256.txt
$ grep linux-x64.tar.xz SHASUMS256.txt | sha256sum -c
node-v26.15.0-linux-x64.tar.xz: OK
$ node --version
v26.15.0
```
SHASUMS256.txt の GPG 署名は照合していない（ハッシュの照合だけ）。
その後 npm i --save-exact @types/express @types/node @types/bun を追加（この3つを入れた後の署名照合はしていない）。

## 2. ビルド (app/build.sh)。サイズは ls -l のバイト数
```
bun compile src/express.ts       1981ms  84401104
bun compile --trim src/express.ts 1889ms 63764560
bun compile --no-aot src/express.ts 94ms 162282000
bun compile src/hono-bun.ts       396ms  72519184
bun compile --trim src/hono-bun.ts 338ms 39753808
bun compile --no-aot src/hono-bun.ts 66ms 161192464
bun compile src/http.ts           845ms  74513808
bun compile --trim src/http.ts    954ms  42834000
bun compile --no-aot src/http.ts   80ms  161147408
```
express.ts のコンパイルを後から5回繰り返した時間
```
bun compile express.ts: 2114ms
bun compile express.ts: 2076ms
bun compile express.ts: 2023ms
bun compile express.ts: 1960ms
bun compile express.ts: 2204ms
```
bench/check.py: 全16通りで `/`、`/users/7`、`/users/999`（404）、POST `/echo` の状態コードと本文が同じだった。

## 3. 起動 1回目 (python3 bench/startup.py、31回、順番は毎周シャッフル)
```
express node      median=70.9 q1=61.8 q3=78.0 min=54.8 max=127.8 n=31 ms
express bun-jit   median=57.3 q1=52.9 q3=68.3 min=47.3 max=95.2 n=31 ms
express aot       median=18.0 q1=14.6 q3=22.4 min=13.0 max=55.3 n=31 ms
express aot-trim  median=16.6 q1=14.7 q3=22.7 min=12.8 max=60.0 n=31 ms
express no-aot    median=54.5 q1=49.4 q3=70.0 min=46.1 max=93.1 n=31 ms
express node-raw  median=99.6 q1=87.1 q3=126.5 min=79.5 max=222.2 n=31 ms
hono    node      median=66.5 q1=55.7 q3=82.1 min=51.2 max=104.7 n=31 ms
hono    bun-jit   median=11.8 q1=9.6 q3=14.8 min=8.4 max=21.2 n=31 ms
hono    aot       median=6.0 q1=5.5 q3=7.8 min=4.7 max=15.4 n=31 ms
hono    aot-trim  median=5.7 q1=5.1 q3=7.4 min=4.6 max=17.7 n=31 ms
hono    no-aot    median=11.2 q1=8.7 q3=13.4 min=7.3 max=18.6 n=31 ms
http    node      median=53.4 q1=50.9 q3=76.8 min=43.5 max=128.4 n=31 ms
http    bun-jit   median=23.4 q1=20.3 q3=27.5 min=18.1 max=33.4 n=31 ms
http    aot       median=11.4 q1=7.6 q3=13.3 min=6.7 max=18.8 n=31 ms
http    aot-trim  median=10.0 q1=8.1 q3=15.4 min=7.1 max=30.1 n=31 ms
http    no-aot    median=21.8 q1=18.7 q3=26.9 min=16.7 max=37.9 n=31 ms
```
## 4. 起動 2回目（同じコマンド、負荷試験の後。個々の値は results-startup-run2.json）
```
express node      median=87.0 q1=79.4 q3=97.5 min=62.6 max=134.0 n=31 ms
express bun-jit   median=78.0 q1=62.0 q3=84.6 min=51.1 max=154.9 n=31 ms
express aot       median=23.5 q1=18.6 q3=26.6 min=14.4 max=34.8 n=31 ms
express aot-trim  median=22.6 q1=17.3 q3=25.9 min=13.9 max=32.0 n=31 ms
express no-aot    median=69.8 q1=57.5 q3=80.0 min=49.2 max=92.0 n=31 ms
express node-raw  median=120.4 q1=97.2 q3=135.1 min=79.3 max=164.2 n=31 ms
hono    node      median=79.1 q1=69.4 q3=90.1 min=57.6 max=109.7 n=31 ms
hono    bun-jit   median=13.0 q1=10.9 q3=15.7 min=8.8 max=22.7 n=31 ms
hono    aot       median=7.1 q1=6.4 q3=8.5 min=5.5 max=21.7 n=31 ms
hono    aot-trim  median=7.0 q1=6.1 q3=8.1 min=4.8 max=15.4 n=31 ms
hono    no-aot    median=12.1 q1=10.1 q3=14.0 min=7.7 max=21.4 n=31 ms
http    node      median=66.8 q1=60.0 q3=79.7 min=49.7 max=105.5 n=31 ms
http    bun-jit   median=27.8 q1=22.4 q3=31.5 min=18.6 max=42.7 n=31 ms
http    aot       median=12.7 q1=10.6 q3=16.0 min=7.7 max=23.5 n=31 ms
http    aot-trim  median=12.3 q1=9.7 q3=14.3 min=7.7 max=22.4 n=31 ms
http    no-aot    median=26.9 q1=22.2 q3=30.0 min=18.3 max=33.0 n=31 ms
```
## 5. 負荷 (bench/load.py 0..4、集計 bench/summary.py。中央値[最小-最大])
```
express node n=5 rps=31635.41[28791.66-32897.88] cold_cpu=3.91[3.33-4.24] warm_cpu=3.15[3.00-3.45] hwm_cold=88.90[85.46-89.48] hwm=100.59[97.88-102.57] anon=52.53[50.75-55.27] util=0.99[0.99-1.00]
express bun-jit n=5 rps=45847.44[43229.05-52090.02] cold_cpu=2.42[2.40-2.75] warm_cpu=2.16[1.91-2.31] hwm_cold=65.86[64.43-66.25] hwm=76.39[75.33-79.96] anon=41.87[40.81-42.50] util=0.99[0.99-1.00]
express aot n=5 rps=51823.72[43277.18-62823.97] cold_cpu=2.14[1.56-2.27] warm_cpu=1.93[1.58-2.29] hwm_cold=42.27[41.16-42.41] hwm=50.94[49.78-52.68] anon=22.12[20.28-23.02] util=1.00[0.99-1.00]
hono node n=5 rps=59327.22[52529.18-71465.92] cold_cpu=1.99[1.75-2.21] warm_cpu=1.69[1.39-1.87] hwm_cold=90.17[82.73-92.04] hwm=97.21[89.21-98.21] anon=46.26[39.27-47.79] util=0.99[0.98-1.00]
hono bun-jit n=5 rps=114190.26[96630.05-120079.53] cold_cpu=1.04[0.90-1.64] warm_cpu=0.86[0.82-1.00] hwm_cold=39.75[39.72-39.80] hwm=42.13[40.01-42.31] anon=11.90[11.53-12.08] util=0.98[0.97-0.99]
hono aot n=5 rps=98437.20[86860.05-115190.76] cold_cpu=0.92[0.86-1.35] warm_cpu=1.01[0.86-1.13] hwm_cold=28.71[28.12-28.77] hwm=28.71[28.11-28.77] anon=10.48[10.31-10.48] util=0.98[0.91-0.99]
http node n=5 rps=76350.06[56818.83-83156.73] cold_cpu=1.64[1.40-2.95] warm_cpu=1.30[1.18-1.72] hwm_cold=82.57[80.16-84.60] hwm=89.88[86.89-92.43] anon=39.82[36.29-41.55] util=0.98[0.98-0.99]
http bun-jit n=5 rps=94354.06[62655.43-101338.53] cold_cpu=1.52[1.44-2.43] warm_cpu=1.02[0.95-1.56] hwm_cold=55.67[55.00-56.03] hwm=70.73[65.45-71.57] anon=35.34[34.52-36.00] util=0.97[0.97-0.99]
http aot n=5 rps=109858.80[85244.26-115955.06] cold_cpu=1.20[0.59-1.21] warm_cpu=0.87[0.84-1.08] hwm_cold=35.00[34.27-35.20] hwm=42.50[41.73-44.75] anon=18.81[18.00-22.36] util=0.95[0.92-0.98]
```
## 6. JIT と AOT の対の比較 (bench/pair.py get express 7 / get hono 7 / post express 7)
```
{"mode": "get", "fw": "express", "i": 0, "aot_rps": 65361.8, "aot_warm_cpu": 1.51, "aot_cold_cpu": 1.81, "aot_hwm": 50.51, "bun-jit_rps": 53917.1, "bun-jit_warm_cpu": 1.85, "bun-jit_cold_cpu": 2.83, "bun-jit_hwm": 75.86, "aot_rps_ratio": 1.212}
{"mode": "get", "fw": "express", "i": 1, "bun-jit_rps": 38622.79, "bun-jit_warm_cpu": 2.58, "bun-jit_cold_cpu": 2.27, "bun-jit_hwm": 73.2, "aot_rps": 69206.12, "aot_warm_cpu": 1.42, "aot_cold_cpu": 1.44, "aot_hwm": 50.37, "aot_rps_ratio": 1.792}
{"mode": "get", "fw": "express", "i": 2, "aot_rps": 61533.79, "aot_warm_cpu": 1.61, "aot_cold_cpu": 1.37, "aot_hwm": 51.31, "bun-jit_rps": 55791.89, "bun-jit_warm_cpu": 1.78, "bun-jit_cold_cpu": 2.69, "bun-jit_hwm": 78.53, "aot_rps_ratio": 1.103}
{"mode": "get", "fw": "express", "i": 3, "bun-jit_rps": 46040.4, "bun-jit_warm_cpu": 2.16, "bun-jit_cold_cpu": 2.26, "bun-jit_hwm": 77.23, "aot_rps": 60241.59, "aot_warm_cpu": 1.64, "aot_cold_cpu": 1.64, "aot_hwm": 49.39, "aot_rps_ratio": 1.308}
{"mode": "get", "fw": "express", "i": 4, "aot_rps": 66079.15, "aot_warm_cpu": 1.49, "aot_cold_cpu": 1.97, "aot_hwm": 52.4, "bun-jit_rps": 44462.97, "bun-jit_warm_cpu": 2.23, "bun-jit_cold_cpu": 2.23, "bun-jit_hwm": 77.43, "aot_rps_ratio": 1.486}
{"mode": "get", "fw": "express", "i": 5, "bun-jit_rps": 51460.3, "bun-jit_warm_cpu": 1.93, "bun-jit_cold_cpu": 4.69, "bun-jit_hwm": 81.05, "aot_rps": 56225.59, "aot_warm_cpu": 1.77, "aot_cold_cpu": 1.37, "aot_hwm": 51.07, "aot_rps_ratio": 1.093}
{"mode": "get", "fw": "express", "i": 6, "aot_rps": 57072.69, "aot_warm_cpu": 1.73, "aot_cold_cpu": 1.42, "aot_hwm": 49.35, "bun-jit_rps": 36608.11, "bun-jit_warm_cpu": 2.74, "bun-jit_cold_cpu": 3.76, "bun-jit_hwm": 77.96, "aot_rps_ratio": 1.559}
{"mode": "get", "fw": "hono", "i": 0, "aot_rps": 111662.47, "aot_warm_cpu": 0.85, "aot_cold_cpu": 1.47, "aot_hwm": 28.11, "bun-jit_rps": 115322.85, "bun-jit_warm_cpu": 0.84, "bun-jit_cold_cpu": 0.98, "bun-jit_hwm": 41.75, "aot_rps_ratio": 0.968}
{"mode": "get", "fw": "hono", "i": 1, "bun-jit_rps": 117680.65, "bun-jit_warm_cpu": 0.83, "bun-jit_cold_cpu": 1.07, "bun-jit_hwm": 42.16, "aot_rps": 93152.68, "aot_warm_cpu": 0.99, "aot_cold_cpu": 1.26, "aot_hwm": 28.77, "aot_rps_ratio": 0.792}
{"mode": "get", "fw": "hono", "i": 2, "aot_rps": 90471.7, "aot_warm_cpu": 1.07, "aot_cold_cpu": 1.02, "aot_hwm": 28.75, "bun-jit_rps": 117041.77, "bun-jit_warm_cpu": 0.84, "bun-jit_cold_cpu": 0.95, "bun-jit_hwm": 39.83, "aot_rps_ratio": 0.773}
{"mode": "get", "fw": "hono", "i": 3, "bun-jit_rps": 107323.85, "bun-jit_warm_cpu": 0.88, "bun-jit_cold_cpu": 0.84, "bun-jit_hwm": 42.54, "aot_rps": 123202.75, "aot_warm_cpu": 0.78, "aot_cold_cpu": 0.98, "aot_hwm": 28.75, "aot_rps_ratio": 1.148}
{"mode": "get", "fw": "hono", "i": 4, "aot_rps": 94575.53, "aot_warm_cpu": 1.02, "aot_cold_cpu": 1.0, "aot_hwm": 28.79, "bun-jit_rps": 111247.88, "bun-jit_warm_cpu": 0.87, "bun-jit_cold_cpu": 0.97, "bun-jit_hwm": 41.91, "aot_rps_ratio": 0.85}
{"mode": "get", "fw": "hono", "i": 5, "bun-jit_rps": 124381.67, "bun-jit_warm_cpu": 0.76, "bun-jit_cold_cpu": 0.94, "bun-jit_hwm": 42.19, "aot_rps": 101228.55, "aot_warm_cpu": 0.96, "aot_cold_cpu": 0.72, "aot_hwm": 28.75, "aot_rps_ratio": 0.814}
{"mode": "get", "fw": "hono", "i": 6, "aot_rps": 90920.97, "aot_warm_cpu": 1.05, "aot_cold_cpu": 0.76, "aot_hwm": 28.82, "bun-jit_rps": 119218.7, "bun-jit_warm_cpu": 0.82, "bun-jit_cold_cpu": 1.04, "bun-jit_hwm": 42.5, "aot_rps_ratio": 0.763}
{"mode": "post", "fw": "express", "i": 0, "aot_rps": 43700.5, "aot_warm_cpu": 2.28, "aot_cold_cpu": 2.33, "aot_hwm": 54.25, "bun-jit_rps": 37419.33, "bun-jit_warm_cpu": 2.66, "bun-jit_cold_cpu": 4.06, "bun-jit_hwm": 83.59, "aot_rps_ratio": 1.168}
{"mode": "post", "fw": "express", "i": 1, "bun-jit_rps": 36806.37, "bun-jit_warm_cpu": 2.72, "bun-jit_cold_cpu": 3.09, "bun-jit_hwm": 82.75, "aot_rps": 39954.93, "aot_warm_cpu": 2.47, "aot_cold_cpu": 2.62, "aot_hwm": 52.88, "aot_rps_ratio": 1.086}
{"mode": "post", "fw": "express", "i": 2, "aot_rps": 39496.13, "aot_warm_cpu": 2.53, "aot_cold_cpu": 2.55, "aot_hwm": 52.6, "bun-jit_rps": 33381.27, "bun-jit_warm_cpu": 2.99, "bun-jit_cold_cpu": 3.53, "bun-jit_hwm": 79.96, "aot_rps_ratio": 1.183}
{"mode": "post", "fw": "express", "i": 3, "bun-jit_rps": 35219.48, "bun-jit_warm_cpu": 2.84, "bun-jit_cold_cpu": 3.31, "bun-jit_hwm": 81.73, "aot_rps": 39135.58, "aot_warm_cpu": 2.54, "aot_cold_cpu": 2.54, "aot_hwm": 53.04, "aot_rps_ratio": 1.111}
{"mode": "post", "fw": "express", "i": 4, "aot_rps": 38455.68, "aot_warm_cpu": 2.58, "aot_cold_cpu": 2.51, "aot_hwm": 53.8, "bun-jit_rps": 34908.11, "bun-jit_warm_cpu": 2.86, "bun-jit_cold_cpu": 3.5, "bun-jit_hwm": 82.69, "aot_rps_ratio": 1.102}
{"mode": "post", "fw": "express", "i": 5, "bun-jit_rps": 38049.31, "bun-jit_warm_cpu": 2.62, "bun-jit_cold_cpu": 4.96, "bun-jit_hwm": 83.12, "aot_rps": 34197.0, "aot_warm_cpu": 2.95, "aot_cold_cpu": 2.44, "aot_hwm": 52.24, "aot_rps_ratio": 0.899}
{"mode": "post", "fw": "express", "i": 6, "aot_rps": 22438.78, "aot_warm_cpu": 4.46, "aot_cold_cpu": 3.35, "aot_hwm": 51.15, "bun-jit_rps": 31501.87, "bun-jit_warm_cpu": 3.15, "bun-jit_cold_cpu": 5.3, "bun-jit_hwm": 82.5, "aot_rps_ratio": 0.712}
```
## 7. Terser 5.51.4 (bun compile terser は 2063ms、85990352 バイト。bench/cli.py)
```
--version node median=83.5 q1=65.3 q3=92.2 min=54.9 max=108.5 n=31 ms sha256= {'f425c81ad278688c'}
--version bun-jit median=51.3 q1=42.8 q3=60.4 min=37.2 max=75.9 n=31 ms sha256= {'f425c81ad278688c'}
--version aot median=14.4 q1=12.9 q3=15.5 min=8.4 max=20.1 n=31 ms sha256= {'f425c81ad278688c'}
  出力一致: True 14 bytes
1050行(express response.js) node median=181.8 q1=152.2 q3=245.8 min=148.0 max=304.1 n=15 ms sha256= {'e0843fd161ac33b6'}
1050行(express response.js) bun-jit median=194.9 q1=173.8 q3=235.3 min=163.1 max=313.4 n=15 ms sha256= {'e0843fd161ac33b6'}
1050行(express response.js) aot median=37.8 q1=30.8 q3=45.8 min=27.8 max=53.8 n=15 ms sha256= {'e0843fd161ac33b6'}
  出力一致: True 8124 bytes
35053行(terser bundle) node median=2014.1 q1=1443.8 q3=2449.1 min=1443.8 max=2449.1 n=3 ms sha256= {'7284b7e7d9fd199d'}
35053行(terser bundle) bun-jit median=1949.5 q1=1759.3 q3=2174.6 min=1759.3 max=2174.6 n=3 ms sha256= {'7284b7e7d9fd199d'}
35053行(terser bundle) aot median=989.9 q1=871.2 q3=1029.2 min=871.2 max=1029.2 n=3 ms sha256= {'7284b7e7d9fd199d'}
  出力一致: True 500550 bytes
```
## 8. hello world のサイズ
```
bun build --compile 161147408 (gzip 79814965)
bun build --compile --trim 88788432
bun compile 70385040 (gzip 35205979)
bun compile --trim 19390800 (gzip 8105387)
```
## 9. 制限 (app/lim)
```
$ bun compile ./dyn.ts   -> warn: TS100064（成果物はできる）
$ ./dyn.aot              -> import OK: loaded from disk   （既定値 "./plugin.js" はビルドに取り込まれていた。ファイルを退避しても動く）
$ ./dyn.aot <絶対パス>/plugin.js
import NG: Error Cannot load '<絶対パス>/plugin.js': it isn't in this executable, which only runs code that was compiled into it. Pass the file to bun compile as another entry point, or build with --aot-allow-code-from-disk.
$ bun compile --aot-allow-code-from-disk ./dyn.ts --outfile=./dyn2.aot ; ./dyn2.aot <絶対パス>/plugin.js
import OK: loaded from disk
$ ./evalfn.aot
eval: 3 | new Function: 42
$ bun compile --disallow-code-generation-from-strings ./evalfn.ts --outfile=./ev2.aot ; ./ev2.aot
EvalError: Code generation from strings disallowed for this context   (exit=1)
$ bun run ./proto.js
patched OK [ 1 ]
$ ./proto.aot
patch NG: TypeError Cannot assign to Array.prototype.push because built-in objects are read-only in a compiled executable (bun compile differs from bun run here: https://bun.com/docs/compiler/compatibility)
$ bun run ./typeerr.ts
port 3000
$ bun compile ./typeerr.ts
error: TS2322: Type 'string' is not assignable to type 'number'.   (exit=1)
$ bun compile --target=bun-darwin-arm64 ./evalfn.ts
error: bun compile can't cross-compile. It only builds for the platform it runs on   (exit=1)
```
## 10. 実行時に作るコード（2000万回ループ、5回ずつ）
```
hot.js  new Function の中身が定数: JIT 89〜95ms / AOT 58〜60ms / Node 85ms
hot2.js new Function の中身が実行時に決まる: JIT 91,93,92,92,92ms / AOT 205,264,204,239,204ms / Node 84ms（1回）
hot2.js ふつうの関数: JIT 89〜93ms / AOT 58〜60ms / Node 86ms（1回）
```
## 11. 記事用の例 example/measure.mjs（21回）
```
node  中央値 76.5ms  最小 62.4ms  最大 132.2ms
bun   中央値 64.5ms  最小 59.2ms  最大 122.5ms
aot   中央値 23.0ms  最小 18.5ms  最大 51.4ms
```
## 12. 失敗・できなかったこと
- 公式ベンチのソース（oven-sh/bun の test/aot/servers）を GitHub API で見ようとしたが、このセッションでは許可されておらず取得できなかった。API は自作した。

## 追加確認（記事の手順の通し）
2026-12-23。原稿の「手順」のコードブロックを機械的に抜き出し、新しい一時フォルダー（作業場所内。確認後に削除）で上から1回実行した。
Node.js は公式の node-v26.15.0-linux-x64.tar.xz（`sha256sum -c` で SHASUMS256.txt と一致: `node-v26.15.0-linux-x64.tar.xz: OK`）。npm 11.21.3。性能の計測が目的ではないので、下の時間は参考。
`[exit=…]` と `(作成)` の行は実行用スクリプトが足したもの。それ以外は出力そのまま（端末ではなくファイルに書き出した）。
```
$ mkdir bun-aot && cd bun-aot
[exit=0]
$ npm init -y
Wrote to /home/user/searchtrend/runs/2026-12-23/verify/bun-1-5-compile-aot-benchmark/tmp-steps.ZC87/bun-aot/package.json:

{
  "name": "bun-aot",
  "version": "1.0.0",
  "description": "",
  "main": "index.js",
  "scripts": {
    "test": "echo \"Error: no test specified\" && exit 1"
  },
  "keywords": [],
  "author": "",
  "license": "ISC",
  "type": "commonjs"
}


[exit=0]
$ npm i --save-exact bun@1.5.0 express@5.3.0

added 67 packages, and audited 68 packages in 4s

31 packages are looking for funding
  run `npm fund` for details

found 0 vulnerabilities
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   bun@1.5.0 (postinstall: node install.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
[exit=0]
$ npm i -D @types/express@5.0.6 @types/node@26.6.12 @types/bun@1.5.0

added 13 packages, and audited 81 packages in 2s

31 packages are looking for funding
  run `npm fund` for details

found 0 vulnerabilities
npm warn install-scripts 1 package has install scripts not yet covered by allowScripts:
npm warn install-scripts   bun@1.5.0 (postinstall: node install.js)
npm warn install-scripts
npm warn install-scripts Run `npm install-scripts ls` to review, or `npm install-scripts approve <pkg>` to allow.
[exit=0]
(作成) data.ts
(作成) express.ts
(作成) measure.mjs
$ npx bun build express.ts --target=node --minify --production --outfile=server.node.mjs
Bundled 144 modules in 13ms

  server.node.mjs  0.61 MB  (entry point)

[exit=0]
$ npx bun compile express.ts --outfile=server
32 | 	const supportsColor = require('supports-color');
                                    ^
warn: TS100151: Could not resolve: "supports-color". Maybe you need to "bun install"?
   at /home/user/searchtrend/runs/2026-12-23/verify/bun-1-5-compile-aot-benchmark/tmp-steps.ZC87/bun-aot/node_modules/debug/src/node.js:32:32

81 |     var fn = require(mod).__express
                  ^
warn: TS100064: this import path isn't a constant, so it throws at run time if the file isn't in the executable. Add the file as an entry point, or build with --aot-allow-code-from-disk
   at /home/user/searchtrend/runs/2026-12-23/verify/bun-1-5-compile-aot-benchmark/tmp-steps.ZC87/bun-aot/node_modules/express/lib/view.js:81:14
   [78ms]  bundle  146 modules
  [252ms]   check  21,542 lines
  [1.94s] compile  server  84.4 MB  9.5k lines/s
         build id  607d619717ab187e14519237b5caa99b
[exit=0]
$ node measure.mjs 21 node server.node.mjs
中央値 94.6ms  最小 62.5ms  最大 115.1ms
[exit=0]
$ node measure.mjs 21 ./server
中央値 20.9ms  最小 14.3ms  最大 38.5ms
[exit=0]
-rwxr-xr-x 1 root root 84384720 Dec 23 00:18 server
-rw-r--r-- 1 root root   610350 Dec 23 00:18 server.node.mjs
```
変換したサーバーの応答の確認（手順には無い追加分）
```
$ npx bun --version
1.5.0
$ PORT=3100 ./server（確認用に別に起動）
GET / -> ok [200]
GET /users/7 -> {"id":7,"name":"user-7","tags":["a","b","t0"],"score":60} [200]
GET /users/999 -> {"error":"not found"} [404]
POST /echo -> {"received":{"a":1}} [200]
停止した
```
端末に出す形（`script`）でもう一度コンパイルしたときの末尾（色の制御文字だけ除いた）。同じ警告2件が先に出て、順番も同じだった。
```
  [112ms]  bundle  146 modules
  [298ms]   check  21,542 lines
  [1.21s] compile  server-tty  84.4 MB  13.3k lines/s
         build id  5db7c994d2bd424b5887d226816c6381
```

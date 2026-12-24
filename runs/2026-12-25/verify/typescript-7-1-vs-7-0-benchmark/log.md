# log（2026-12-24 UTC 実行。取得物はすべて /tmp/ts71v）
## 環境
node v22.24.0 / npm 10.9.9 / Ubuntu 24.04.5 / kernel 6.18.44 / Xeon 2.10GHz 4 vCPU / 15GiB（VM）
## 取得と照合
```
$ npm pack zod@4.6.7            # shasum e806cf64a7f4e37635ce9f2f52c04c3766f75e5b（npm の表示。npm が integrity を照合）
$ find package/src -name '*.ts' | wc -l      -> 332（tests/ 198、行数 88,727）
$ find package -name '*.ts' | wc -l          -> 456（うち .d.ts 124）
$ npm i --ignore-scripts typescript@7.0.2 ; npm audit signatures -> 2 packages have verified registry signatures
$ npm i --ignore-scripts typescript@7.1.2 ; npm audit signatures -> 2 packages have verified registry signatures
$ npx tsc --version   -> Version 7.0.2 / Version 7.1.2
$ npm i --ignore-scripts --save-exact vitest @types/node@22 benchmark @types/benchmark @web-std/file recheck esbuild @seriousme/openapi-schema-validator
  -> vitest 5.1.2, @types/node 22.20.8, benchmark 2.1.4, @types/benchmark 2.1.5, @web-std/file 3.0.3, recheck 4.6.2, esbuild 0.28.2, @seriousme/openapi-schema-validator 2.12.0
     95 packages have verified registry signatures
$ apt-get download time ; sha256sum ; dpkg -x   # /usr/bin/time が無かったため。システムには入れず展開のみ
  abe09ee9806b336cc255c013cc726b39cbf9d56ff9dc7c2acff5762ab0f07be8（apt-cache show の SHA256 と一致）
```
## 計測（23:21:25〜23:27:21 UTC、開始前 loadavg 0.86 0.33 0.13）
```
$ example/bench.sh <tsc7.0.2> <tsc7.1.2> <zod/package> results.csv
$ CPUS=0-1 example/bench.sh （同じ引数）
$ python3 example/summary.py results.csv
```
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

## time -v と --extendedDiagnostics（各1回、要点。全文は timev.txt）
```
### tsc 7.0.2 --checkers 1 (all)
Files:              577
Types:           600706
Memory used:    863855K
Check time:      6.201s
Total time:      6.478s
	User time (seconds): 12.18
	Percent of CPU this job got: 175%
	Elapsed (wall clock) time (h:mm:ss or m:ss): 0:07.38
	Maximum resident set size (kbytes): 991816
	Exit status: 0
### tsc 7.0.2 --checkers 4 (all)
Files:               577
Types:            896309
Memory used:    1177122K
Check time:       3.800s
Total time:       4.069s
	User time (seconds): 16.31
	Percent of CPU this job got: 345%
	Elapsed (wall clock) time (h:mm:ss or m:ss): 0:05.23
	Maximum resident set size (kbytes): 1483424
	Exit status: 0
### tsc 7.1.2 --checkers 1 (all)
Files:              577
Types:           594330
Memory used:    411535K
Check time:      2.928s
Total time:      3.080s
	User time (seconds): 5.41
	Percent of CPU this job got: 165%
	Elapsed (wall clock) time (h:mm:ss or m:ss): 0:03.46
	Maximum resident set size (kbytes): 518292
	Exit status: 0
### tsc 7.1.2 --checkers 4 (all)
Files:              577
Types:           902779
Memory used:    542981K
Check time:      1.698s
Total time:      1.835s
	User time (seconds): 7.24
	Percent of CPU this job got: 341%
	Elapsed (wall clock) time (h:mm:ss or m:ss): 0:02.29
	Maximum resident set size (kbytes): 703404
	Exit status: 0
```
## 陰性対照（zod の src に型エラーを1つ足す。後で削除）
```
src/_neg.ts(2,7): error TS2322: Type 'number' is not assignable to type 'string'.   7.0.2: exit 1
src/_neg.ts(2,7): error TS2322: Type 'number' is not assignable to type 'string'.   7.1.2: exit 2
```
## 終了コード（const n: string = 1 の1ファイル、--ignoreConfig --strict）
```
7.0.2 [--noEmit] exit 1            7.1.2 [--noEmit] exit 2            6.0.3 [--noEmit] exit 2
7.0.2 [--outDir] exit 2            7.1.2 [--outDir] exit 2
7.0.2 [--noEmit --noEmitOnError] exit 1    7.1.2 [同] exit 2
```
## @vue/content-mapper 4.0.0-alpha.18（自作の .vue 2ファイル、誤り2か所）
```
$ tsc（7.1.2、フラグなし）
tsconfig.json(12,3): error TS18068: Content mappers require the '--runExternalCode' command line flag to be enabled.   exit 2
$ tsc --runExternalCode（7.1.2。環境変数は PATH と HOME だけを渡した）
src/App.vue(6,11): error TS2322: Type 'string' is not assignable to type 'number'.
src/App.vue(7,15): error TS2551: Property 'toFixed' does not exist on type 'string'. Did you mean 'fixed'?   exit 2
$ vue-tsc（3.4.4 + typescript 6.0.3、contentMappers を除いた同じ設定）
src/App.vue(6,11): error TS2322: Type 'string' is not assignable to type 'number'.
src/App.vue(7,15): error TS2551: Property 'toFixed' does not exist on type 'string'. Did you mean 'fixed'?   exit 2
$ tsc --runExternalCode（label を number に直した後）   exit 0
$ tsc（7.0.2、フラグなし）
src/main.ts(1,17): error TS2307: Cannot find module './App.vue' or its corresponding type declarations.   exit 1
$ tsc --runExternalCode（7.0.2）
error TS5023: Unknown compiler option '--runExternalCode'.   exit 1
```

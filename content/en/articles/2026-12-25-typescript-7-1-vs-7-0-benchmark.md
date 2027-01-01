---
title: "TypeScript 7.1 speed: about 2x faster than 7.0 with half the memory"
keyword: TypeScript 7.1 speed
slug: typescript-7-1-vs-7-0-benchmark
date: 2026-12-25
level: Beginner
description: TypeScript 7.1 type-checked zod 1.77 to 2.60x faster than 7.0 and used 38 to 55% less peak memory. Results for 1, 2 and 4 checkers and an exit code change.
category: devtools
tags: [typescript, tsc, type checking, ci, benchmark]
stack: [TypeScript 7.1.2, TypeScript 7.0.2, zod 4.6.7, Node.js 22]
sources:
  - https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/
  - https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/
  - https://www.npmjs.com/package/typescript
  - https://www.npmjs.com/package/zod
  - https://www.npmjs.com/package/@vue/content-mapper
verify_dir: runs/2026-12-25/verify/typescript-7-1-vs-7-0-benchmark
source_sha: 12d8e5d0c422
---

> **Key points**
> - In {{TypeScript|A programming language that adds type information, such as "this value is a number", to JavaScript}} 7.1, {{type checking|Looking for mistakes before the program runs, such as putting text where a number belongs}} is faster and needs less memory than in 7.0.
> - Checking the code of {{zod|A TypeScript library that verifies input data matches a defined shape}} on 4 cores, the time fell from 4.27 s to **1.81 s (2.36x)**, and peak memory went from 1470MiB to 688MiB.
> - If type-check waits or out-of-memory errors bother you on 7.0, it is worth trying early.

## Overview: how TypeScript 7.1 speed changed from 7.0

The final release of TypeScript 7.1 came out on December 17, 2026.

The 7 series is the line that rebuilt the `tsc` command, TypeScript's checker, in {{Go|A programming language from Google that makes it easy to write programs that do several things at once}} ([the official 7.0 announcement](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/), July 2026). 7.1 added many optimizations that reduce memory pressure and speed up builds.

In the table on Microsoft's official blog, type checking five projects became 1.2 to 2.2 times faster than 7.0. Only one reached 2.2x, though; the rest were 1.2 to 1.4x.

We compared 7.0.2 and 7.1.2 on the zod code on our own machine.

## How it works: checkers split the type checking

![How tsc checks types with several checkers at once](fig:how-it-works)

`tsc` runs several type checkers at the same time. You can change the number with `--checkers`; the default is 4.

More checkers are faster but use more memory. [The official 7.0 announcement](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/) explains that checkers can duplicate work, so memory tends to grow as you add them.

We checked once how many types 7.1.2 handled locally: 594,330 with one checker and 902,779 with four.

![Bar chart comparing the time and peak memory of 7.0.2 and 7.1.2](fig:before-after)

The surprise was that 7.1.2 with one checker beat 7.0.2 with four. It took 3.13 s against 4.27 s, with about a third of the memory.

## Hands-on: benchmark 7.0 and 7.1 on the zod source

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS | Ubuntu 24.04.5 LTS (a virtual machine, a computer made in software) |
| CPU / memory | Intel Xeon 2.10GHz, 4 cores / 15GiB |
| Node.js / npm | 22.24.0 / 10.9.9 |
| Versions compared | TypeScript 7.0.2 and 7.1.2 |
| Code checked | `src` of zod 4.6.7 (332 files, 88,727 lines) |
| Measuring tools | GNU time 1.9, taskset (a command that limits which cores are used), Python 3 |

### Steps

You need Linux with at least 4 {{cores|The parts of a CPU that do the actual computation. More cores can do more work at the same time}}, Node.js and Python 3. Only step 7 moves into `package`; everything else happens in the `ts-bench` folder.

1. Create a folder and move into it.

```bash
mkdir ts-bench && cd ts-bench
```

2. Install the `time` command, which measures time and memory.

```bash
sudo apt-get install -y time
```

3. Install TypeScript 7.0.2 with {{npm|The tool that comes with Node.js for installing published packages}}.

```bash
npm i --ignore-scripts --prefix ts70 typescript@7.0.2
```

4. Install 7.1.2 into a separate folder.

```bash
npm i --ignore-scripts --prefix ts71 typescript@7.1.2
```

5. Download the zod package file.

```bash
npm pack zod@4.6.7
```

6. Extract the file. This creates a `package` folder.

```bash
tar xzf zod-4.6.7.tgz
```

7. Install the packages zod's tests use inside `package`, then go back to the original folder.

```bash
cd package
npm i --ignore-scripts --save-exact vitest@5.1.2 @types/node@22.20.8 \
  benchmark@2.1.4 @types/benchmark@2.1.5 @web-std/file@3.0.3 recheck@4.6.2 \
  esbuild@0.28.2 @seriousme/openapi-schema-validator@2.12.0
cd ..
```

8. Create a config file that checks everything including tests.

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

The distributed package has no config for checking, so we wrote this one. The awkward part was that the tests import the package itself under the name `zod/v4`. We pointed that at `src` with `customConditions`.

9. Also create a config that checks only the library code.

```{ .json title="package/tsconfig.lib.json" }
{
  "extends": "./tsconfig.all.json",
  "exclude": ["src/**/tests/**", "src/v3/benchmarks/**"]
}
```

10. Create a script that measures the two versions alternately.

```{ .bash title="bench.sh" }
#!/usr/bin/env bash
# usage: bench.sh <tsc 7.0> <tsc 7.1> <project dir> <results.csv>   env: TIME=path to time, CPUS=CPU list for taskset
set -euo pipefail
old=$1 new=$2 proj=$3 csv=$4
TIME=${TIME:-/usr/bin/time} CPUS=${CPUS:-0-3} RUNS=${RUNS:-5} CONFIGS=${CONFIGS:-"all lib"}
tmp=$(mktemp)
[ -s "$csv" ] || echo "cpus,config,checkers,run,version,sec,rss_kb,exit,loadavg1" > "$csv"
cd "$proj"
for cfg in $CONFIGS; do
  for v in "$old" "$new"; do "$v" -p tsconfig.$cfg.json > /dev/null; done   # discard the first run
  for run in $(seq "$RUNS"); do
    for c in 1 2 4; do
      # 7.0 first on odd runs, 7.1 first on even runs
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

11. Create a script that summarizes the results.

```{ .python title="summary.py" }
import csv, statistics as st, sys
from collections import defaultdict
g = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    assert r["exit"] == "0", r
    g[r["cpus"], r["config"], r["checkers"], r["version"]].append((float(r["sec"]), int(r["rss_kb"]) / 1024))
print("| CPU | target | checkers | 7.0.2 s (min to max) | 7.1.2 s | ratio | 7.0.2 MiB | 7.1.2 MiB | memory diff |\n|" + "---|" * 9)
for cpus, cfg, c in dict.fromkeys(k[:3] for k in g):
    (os, om), (ns, nm) = (list(zip(*g[cpus, cfg, c, v])) for v in ("7.0.2", "7.1.2"))
    s = lambda x, d: f"{st.median(x):.{d}f}（{min(x):.{d}f}〜{max(x):.{d}f}）"
    print(f"| {cpus} | {cfg} | {c} | {s(os,2)} | {s(ns,2)} | {st.median(os)/st.median(ns):.2f}x "
          f"| {s(om,0)} | {s(nm,0)} | {(st.median(nm)/st.median(om)-1)*100:.1f}% |")
```

12. Measure on 4 cores.

```bash
bash bench.sh "$PWD/ts70/node_modules/.bin/tsc" "$PWD/ts71/node_modules/.bin/tsc" "$PWD/package" "$PWD/results.csv"
```

13. Limit the usable cores to 2 and measure again. Together with step 12 this took about 6 minutes on our machine.

```bash
CPUS=0-1 bash bench.sh "$PWD/ts70/node_modules/.bin/tsc" "$PWD/ts71/node_modules/.bin/tsc" "$PWD/package" "$PWD/results.csv"
```

14. Turn the results into a table.

```bash
python3 summary.py results.csv
```

This is the line of the output for 4 cores, tests included, checkers 4.

```text
| 0-3 | all | 4 | 4.27（4.10〜4.52） | 1.81（1.75〜2.12） | 2.36x | 1470（1417〜1490） | 688（684〜696） | -53.2% |
```

### Results

The figures below are the {{median|The value in the exact middle when numbers are sorted from smallest to largest}} of 5 runs each. Memory is in {{MiB|A unit of memory. 1MiB is 1,048,576 bytes, slightly more than 1MB}} and is the most used at any point during the check.

#### Next to the official table

| Metric (7.0 → 7.1) | Official ([official blog](https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/)) | Our figures and how conditions differ |
|---|---|---|
| Type-check time | 1.2 to 2.2x<br>Largest: mui-docs, 19.1 s → 8.77 s | 1.77 to 2.36x on 4 cores, 1.89 to 2.60x on 2 cores<br>Code checked is zod. checkers 1, 2 and 4 |
| Peak memory | 26.6 to 49.2% less<br>Largest: mui-docs, 7,043 → 3,580MiB | 40.6 to 53.5% less on 4 cores, 38.2 to 54.7% less on 2 cores<br>Values from the time command. The official method is unconfirmed |

The official conditions are checkers 4 and `--noEmit` (no files written). The code checked differs and we found no description of the machine used, so this cannot be read as "faster than the official figures".

Still, in all 12 conditions we tried, **the slowest run of 7.1.2 was faster than the fastest run of 7.0.2**.

#### How many checkers to use

These are the results with tests included. Each cell shows time / peak memory.

| Cores | checkers | 7.0.2 | 7.1.2 |
|---|---|---|---|
| 4 | 1 | 6.14 s / 1023MiB | 3.13 s / 517MiB |
| 4 | 2 | 4.69 s / 1202MiB | 2.17 s / 559MiB |
| 4 | 4 | 4.27 s / 1470MiB | 1.81 s / 688MiB |
| 2 | 1 | 7.94 s / 983MiB | 3.71 s / 527MiB |
| 2 | 2 | 5.64 s / 1290MiB | 2.46 s / 584MiB |
| 2 | 4 | 7.43 s / 1494MiB | 2.86 s / 717MiB |

On 4 cores, more checkers were faster. Going from 1 to 4 made 7.1.2 1.7 times faster and used 33% more memory.

On 2 cores, **2 was faster than the default of 4** and used less memory. However, the 7.1.2 times partly overlap: 2.19 to 2.83 s with 2, and 2.65 to 3.36 s with 4.

Checking only the library code took under 1 second with 7.1.2 in every condition.

#### The exit code changed from 1 to 2

When we added one type error on purpose, both versions reported the same error. With `--noEmit`, however, the {{exit code|The number a command returns when it finishes. 0 means success; other values indicate failure and the like}} was 1 in 7.0.2 and 2 in 7.1.2.

6.0.3 also returned 2. We found no explanation of this difference in the text of the official blog.

#### Vue files could also be checked in a small example

We also tried `@vue/content-mapper`, which lets `tsc` check the `.vue` files of {{Vue|A library for building web user interfaces. Parts of the screen are written in files in its own .vue format}}. It is still an alpha release under development.

The two errors we put into two files of our own were found with the same content as the dedicated `vue-tsc` 3.4.4 command.

- Without `--runExternalCode` it stops with TS18068. The flag permits running code from external packages, so use it only with packages you trust.
- Installing without a version gets the old alpha.0. We specified 4.0.0-alpha.18.

#### What we did not measure

- Editor responsiveness, checking only what changed, and real CI machines were not measured.
- Results also vary between runs. 7.0.2 with 2 cores and checkers 2 ranged from 5.37 to 7.53 s.
- We did not investigate why the effect was large on zod.

## Summary

- Scripts that detect failure by checking for exit code 1 are safer if changed to "not 0" before upgrading.
- In a 2-core environment, also measure `--checkers 2`.
- Run `npx -p typescript@7.1.2 tsc --noEmit --extendedDiagnostics` on your own project and compare the time with your current version.

### Where to apply it

The easiest place to adopt it is type checking in {{CI|A system that automatically runs checks and tests on a dedicated machine every time code changes}}. On services billed by run time, it could also lower costs (untested).

Going by our results (tests included), start with the default of 4 on 4 cores and `--checkers 2` on 2 cores. If memory is short, try `--checkers 1`. With 7.1.2 on 4 cores, it used about 25% less than with 4.

Using `bench.sh` as a base, it also seems possible to build a command that suggests the right number of checkers for a machine (untested).

The TypeScript 7 series replaced, in Go, a checker used in web development around the world. Upgrading to 7.1 reduced both waiting time and memory for zod and the five official projects.

However, new type errors may appear after upgrading. The official 7.1 blog lists changes to types for browsers and stricter checking of the way of writing that switches types by condition.

For run-time speed, we measured it in [Bun 1.5 measured: bun compile cuts Express startup to about 1/4](/articles/bun-1-5-compile-aot-benchmark).

We measured how to choose speed or file size per function in Rust in [Rust 1.101 optimize attribute: per-function speed and size, measured](/articles/rust-1-101-function-opt-level).

## References

- [Announcing TypeScript 7.1 (official blog)](https://devblogs.microsoft.com/typescript/announcing-typescript-7-1/)
- [Announcing TypeScript 7.0 (official blog)](https://devblogs.microsoft.com/typescript/announcing-typescript-7-0/)
- [typescript (npm)](https://www.npmjs.com/package/typescript)
- [zod (npm)](https://www.npmjs.com/package/zod)
- [@vue/content-mapper (npm)](https://www.npmjs.com/package/@vue/content-mapper)

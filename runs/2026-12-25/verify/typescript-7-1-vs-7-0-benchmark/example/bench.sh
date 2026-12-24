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

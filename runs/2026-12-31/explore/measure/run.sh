#!/bin/bash
# cgroup v1 の cpu に自分専用のグループを作り、上限をかけて burn を動かす。終わったら消す。
#   bash run.sh        結果は raw/<条件>.csv、環境は raw/env.txt、最後の cpu.stat は raw/<条件>.stat
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p raw
CG=/sys/fs/cgroup/cpu/searchtrend-explore-20261231; BIN=$(mktemp -d)/burn
gcc -O2 -pthread -o "$BIN" burn.c
mkdir "$CG"; trap 'rmdir "$CG"; rm -rf "$(dirname "$BIN")"' EXIT
{ date -u; uname -a; nproc; lscpu | grep 'Model name'; stat -fc %T /sys/fs/cgroup/
  echo "slice_us $(cat /proc/sys/kernel/sched_cfs_bandwidth_slice_us)"; echo "loadavg(前) $(cat /proc/loadavg)"; } >> raw/env.txt
# 全 CPU の使用率が 3% 未満の秒が 8 回続くまで待つ（ほかの作業と重ねない）
busy(){ awk '/^cpu /{print $2+$3+$4+$7+$8, $5+$6+$2+$3+$4+$7+$8+$9}' /proc/stat; }
quiet(){ local ok=0 a b; while [ $ok -lt 8 ]; do a=$(busy); sleep 1; b=$(busy)
  if echo "$a $b" | awk '{exit !(($3-$1)/($4-$2) < 0.03)}'; then ok=$((ok+1)); else ok=0; fi; done; }
one(){ quiet; [ -s "raw/$1.csv" ] && [ -s "raw/$1.stat" ] && return 0 # 名前 上限(CPU, 0=なし) 周期ms 並列 仕事ms 同時件数 回数
  rmdir "$CG"; mkdir "$CG"
  echo $(($3*1000)) > "$CG/cpu.cfs_period_us"
  if [ "$2" = 0 ]; then echo -1 > "$CG/cpu.cfs_quota_us"; else q=$(awk "BEGIN{printf \"%d\", $2*$3*1000+0.5}"); echo $q > "$CG/cpu.cfs_quota_us"; fi
  echo "$1: quota=$(cat $CG/cpu.cfs_quota_us) period=$(cat $CG/cpu.cfs_period_us) threads=$4 work=$5 concurrent=$6 runs=$7" | tee -a raw/env.txt
  ( echo $BASHPID > "$CG/cgroup.procs"; exec "$BIN" $4 $5 $6 $7 "$CG/cpu.stat" ) > "raw/$1.csv"
  cat "$CG/cpu.stat" > "raw/$1.stat"; sleep 0.3
  # リクエスト中にほかの処理が使った CPU が、4コア分の時間の 3% を超えた回は、条件ごと捨てて測り直す
  if ! awk -F, 'NR>1{o+=$9;t+=$2} END{printf "  others=%.0fms wall=%.0fms\n",o,t; exit !(o<t*4*0.03)}' "raw/$1.csv" >> raw/env.txt; then
    echo "  -> discard $1" | tee -a raw/env.txt; mv "raw/$1.csv" "discarded/$1.$(date +%H%M%S).csv"; rm "raw/$1.stat"; one "$@"; fi
}
N=100
for t in 1 2 4; do one free-t$t 0 100 $t 200 1 20; done
for t in 1 2 4; do one l1-t$t 1 100 $t 200 1 $N; done
for k in 1 2 3; do one same-k$k 1 100 1 200 $k $N; done
one l05-t4-w100 0.5 100 4 100 1 50
one l2-t4-w500  2   100 4 500 1 50
one l1-t4-p20   1   20  4 200 1 50
echo "loadavg(後) $(cat /proc/loadavg)" >> raw/env.txt

#!/bin/bash
# 追加の計測。仮説: 目安を超える回は、仕事量が「1周期の配分のちょうど倍数」に近い時に集まる（わずかなはみ出しで、もう1周期待つ）
# 上限1・周期100ms・並列4 で、仕事量だけを変える。予想: 倍数から離れた 150・180 では外れがほぼ無く、200 に近づくほど増える
set -euo pipefail
cd "$(dirname "$0")"
sed '/^N=100/,$d' run.sh > /tmp/run_lib.sh; sed -i "s#cd \"\$(dirname \"\$0\")\"#cd \"$PWD\"#" /tmp/run_lib.sh
source /tmp/run_lib.sh
for w in 150 180 190 195 198 205; do one w$w-t4 1 100 4 $w 1 50; done
for w in 150 190; do one w$w-t2 1 100 2 $w 1 50; done
echo "loadavg(後) $(cat /proc/loadavg)" >> raw/env.txt

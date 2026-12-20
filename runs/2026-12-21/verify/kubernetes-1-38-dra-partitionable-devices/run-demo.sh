#!/usr/bin/env bash
# start-cp.sh 起動後に実行。Node 登録 → ResourceSlice → claim/Pod を順に作り、割り当てを表示する
export KUBECONFIG=/tmp/k8s138/run/kubeconfig; K=/tmp/k8s138/bin/kubectl
E=$(dirname "$0")/example; G=$E/gen-claim-pod.sh
$K apply -f $E/00-node.yaml
$K patch node node-1 --subresource=status --type=merge -p '{"status":{"allocatable":{"cpu":"8","memory":"32Gi","pods":"110"}}}' >/dev/null
$K taint node node-1 node.kubernetes.io/not-ready:NoSchedule-   # kubelet がいないので手で外す
$K apply -f $E/10-resourceslices.yaml
show() { $K get resourceclaim -o custom-columns='CLAIM:.metadata.name,DEVICE:.status.allocation.devices.results[0].device'; $K get pod -o custom-columns='POD:.metadata.name,NODE:.spec.nodeName'; }
for x in "job-a 20g" "job-b 10g" "job-c 10g" "job-d 20g" "job-e 40g"; do
  set -- $x; $G $1 $2 | $K apply -f - >/dev/null; sleep 3; done
sleep 5; echo "== 5 つの claim を作成後"; show
$K get events --field-selector reason=FailedScheduling -o custom-columns='POD:.involvedObject.name,MSG:.message' | sort -u
echo "== job-b と job-c の Pod を削除（20Gi 解放）"
$K delete pod job-b job-c --force --grace-period=0 2>/dev/null; sleep 15; show

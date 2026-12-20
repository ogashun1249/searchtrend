#!/usr/bin/env bash
# kubelet なしのコントロールプレーン（etcd + apiserver + scheduler + controller-manager）を /tmp で起動する
set -euo pipefail
# 比較用: EXTRA="--emulated-version=kube=1.35" ./start-cp.sh で全コンポーネントを v1.35 の挙動にする
EXTRA=${EXTRA:-}
B=/tmp/k8s138/bin; D=/tmp/k8s138/run; mkdir -p $D/pki
openssl genrsa -out $D/pki/sa.key 2048 2>/dev/null
echo "admin-token,admin,admin,system:masters" > $D/pki/tokens.csv
/tmp/k8s138/etcd --data-dir $D/etcd --listen-client-urls http://127.0.0.1:2379 \
  --advertise-client-urls http://127.0.0.1:2379 --listen-peer-urls http://127.0.0.1:2380 > $D/etcd.log 2>&1 &
sleep 3
$B/kube-apiserver --etcd-servers=http://127.0.0.1:2379 --secure-port=6443 --cert-dir=$D/pki \
  --token-auth-file=$D/pki/tokens.csv --authorization-mode=Node,RBAC \
  --service-account-issuer=https://kubernetes.default.svc --service-account-key-file=$D/pki/sa.key \
  --service-account-signing-key-file=$D/pki/sa.key --service-cluster-ip-range=10.96.0.0/16 $EXTRA > $D/apiserver.log 2>&1 &
cat > $D/kubeconfig <<KC
apiVersion: v1
kind: Config
clusters: [{name: local, cluster: {server: "https://127.0.0.1:6443", insecure-skip-tls-verify: true}}]
users: [{name: admin, user: {token: admin-token}}]
contexts: [{name: local, context: {cluster: local, user: admin}}]
current-context: local
KC
until $B/kubectl --kubeconfig $D/kubeconfig get --raw /readyz >/dev/null 2>&1; do sleep 1; done
$B/kube-scheduler --kubeconfig=$D/kubeconfig --authentication-kubeconfig=$D/kubeconfig \
  --authorization-kubeconfig=$D/kubeconfig --secure-port=10259 $EXTRA > $D/scheduler.log 2>&1 &
$B/kube-controller-manager --kubeconfig=$D/kubeconfig --authentication-kubeconfig=$D/kubeconfig \
  --authorization-kubeconfig=$D/kubeconfig --controllers='*,-node-lifecycle-controller' \
  --use-service-account-credentials=false --service-account-private-key-file=$D/pki/sa.key \
  --secure-port=10257 $EXTRA > $D/controller-manager.log 2>&1 &
echo "control plane started"

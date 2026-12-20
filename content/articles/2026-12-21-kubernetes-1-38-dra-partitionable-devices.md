---
title: Kubernetes 1.38 DRAのGPU分割 実GPUなしで割り当てを実測
keyword: Kubernetes 1.38 DRA
slug: kubernetes-1-38-dra-partitionable-devices
date: 2026-12-21
level: 中級
description: Kubernetes 1.38 DRAで正式版になったGPU分割を、公式バイナリと偽GPUで実測。40GiのGPUに3つ割り当てた時点で残りはPending、旧挙動では100Gi分を過剰に割り当てました。
category: cloud
tags: [kubernetes, dra, gpu, コンテナ]
stack: [Kubernetes v1.38.0, etcd 3.6.6, Go 1.24.7, Ubuntu 24.04]
sources:
  - https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/
  - https://www.kubernetes.dev/resources/keps/4815/
  - https://kubernetes.io/docs/concepts/resource-management/dynamic-resource-allocation/capacity-sharing/
  - https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/
  - https://virtualizationreview.com/articles/2026/12/17/kubernetes-1-38-stabilizes-gpu-sharing-and-pod-resource-resizing.aspx
  - https://www.techzine.com/news/infrastructure/146546/kubernetes-v1-38-allocates-gpus-and-enables-dynamic-pods/
verify_dir: runs/2026-12-21/verify/kubernetes-1-38-dra-partitionable-devices
---

> **この記事のポイント**
> - Kubernetes v1.38 で、1枚の GPU を複数の区切り（partition）に分けて Pod に配る DRA の機能が正式版（Stable）になりました。
> - 40Gi の偽 GPU で試すと、**20g・10g・10g の3つを割り当てた時点で残りの claim は Pending** になりました。
> - GPU を複数のチームや推論サービスで分け合う基盤の担当者が、ドライバー対応を待つ間に API の動きを先に確かめるのに向きます。

## 解説：Kubernetes 1.38 DRA で GPU 分割が Stable に

Kubernetes 1.38 が 2026 年 12 月 16 日に公開されました。DRA の {{KEP|Kubernetes の機能提案の文書。設計と alpha から GA までの段階を記録する}}-4815「Partitionable Devices」が Stable になり、1台の GPU を分割して複数の Pod に割り当てる仕組みが正式版になっています。

{{DRA|Dynamic Resource Allocation。GPU などの機器を、Pod の要求に合わせて Kubernetes が選んで割り当てる仕組み}}のこの機能は、v1.33 で alpha、v1.36 で beta、v1.38 で GA という順に進みました（KEP ページより）。公式ブログによると v1.38 の変更は 69 件で、そのうち 12 件が Stable です。

Virtualization Review や Techzine も Stable 化を報じましたが、割り当ての実出力を載せた記事は見当たりません。

手元では実 GPU も {{kubelet|各ノードで動き、Pod のコンテナを実際に起動・管理するエージェント}} も使わず、公式バイナリの{{コントロールプレーン|API サーバーやスケジューラーなど、クラスター全体を管理する部品の集まり}}だけで割り当てを観察しました。

## 技術のしくみ：共有カウンターで「残り容量」を数える

![ResourceSlice に書いた共有カウンターと partition を、スケジューラーが ResourceClaim と照らして割り当てる流れ](fig:how-it-works)

機器の情報は {{ResourceSlice|ノードにどんな機器があるかを、ドライバーが API サーバーに登録するためのオブジェクト}} に、Pod 側の要求は {{ResourceClaim|Pod が使いたい機器の条件（種類や数）を書いて要求するオブジェクト}} に書きます。

Partitionable Devices で増えたのは次の2つです。

- `sharedCounters`: GPU 1枚が持つ容量（今回は memory 40Gi）を宣言する。
- `consumesCounters`: 各 partition が、その容量をどれだけ使うかを書く。

{{スケジューラー|Pod をどのノードに置くかを決めるコントロールプレーンの部品}}は使用量を足し合わせ、容量が足りなければ未使用の partition があっても割り当てません。

![旧挙動（v1.35 を模擬）では5つすべてを割り当て、v1.38 では3つで止まる違い](fig:before-after)

## 実践：公式バイナリだけで partition の割り当てを見る

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Ubuntu 24.04.5 LTS（x86_64、カーネル 6.18.44） |
| Kubernetes | kube-apiserver / kube-scheduler / kube-controller-manager / kubectl v1.38.0（dl.k8s.io の公式バイナリ） |
| etcd | 3.6.6（Go モジュールからビルド） |
| Go | 1.24.7 |
| 使わなかったもの | kubelet、DRA ドライバー、コンテナランタイム、実 GPU |

### 手順

作業ディレクトリは `/tmp/k8s138` です。start-cp.sh はこのパスを前提にしています。

1. バイナリの置き場所を作って移動します。

```bash
mkdir -p /tmp/k8s138/bin && cd /tmp/k8s138/bin
```

2. 公式バイナリを取得し `.sha256` で照合します（4つとも OK）。

```bash
for b in kube-apiserver kube-scheduler kube-controller-manager kubectl; do curl -sSfLO https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/$b; curl -sSfLO https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/$b.sha256; echo "$(cat $b.sha256)  $b" | sha256sum --check; done
```

```bash
chmod +x kube-apiserver kube-scheduler kube-controller-manager kubectl
```

3. {{etcd|Kubernetes がクラスターの状態をすべて保存するデータベース}} のビルド用ディレクトリに移動します。

```bash
mkdir -p /tmp/k8s138/etcdbuild && cd /tmp/k8s138/etcdbuild
```

4. `etcdmain.Main` を呼ぶだけの main.go を置いてビルドします。

```{ .go title="/tmp/k8s138/etcdbuild/main.go" }
package main

import (
	"os"

	"go.etcd.io/etcd/server/v3/etcdmain"
)

func main() { etcdmain.Main(os.Args) }
```

```bash
go mod init etcdwrap && go get go.etcd.io/etcd/server/v3@v3.6.6 && go mod tidy && go build -o /tmp/k8s138/etcd .
```

5. 作業ディレクトリに戻り、起動スクリプトを置きます。検証で使ったものそのままです。

```bash
cd /tmp/k8s138
```

```{ .bash title="/tmp/k8s138/start-cp.sh" }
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
```

controller-manager の `--controllers='*,-node-lifecycle-controller'` で、ノードを NotReady 扱いする部品を止めています。

```bash
chmod +x start-cp.sh && ./start-cp.sh
```

6. 以降の kubectl が、スクリプトの作った kubeconfig を使うようにします。

```bash
export KUBECONFIG=/tmp/k8s138/run/kubeconfig PATH=/tmp/k8s138/bin:$PATH
```

7. マニフェストの置き場所を作ります。以降のファイルはすべてここに保存します。

```bash
mkdir -p /tmp/k8s138/example
```

8. Node を保存して登録します。

```{ .yaml title="/tmp/k8s138/example/00-node.yaml" }
apiVersion: v1
kind: Node
metadata:
  name: node-1
  labels: {kubernetes.io/hostname: node-1}
```

```bash
kubectl apply -f example/00-node.yaml
```

9. Node の allocatable（置ける量）を手で入れます。kubelet がいないと空のままで、Pod が載りません。

```bash
kubectl patch node node-1 --subresource=status --type=merge -p '{"status":{"allocatable":{"cpu":"8","memory":"32Gi","pods":"110"}}}'
```

10. {{taint|ノードに付ける「この条件の Pod は置かない」という印}} を外します。ここで少し詰まりました。node-lifecycle-controller を止めても、{{admission|API サーバーが保存の前にオブジェクトを確かめたり書き換えたりする仕組み}}が `not-ready` の taint を付けます。

```bash
kubectl taint node node-1 node.kubernetes.io/not-ready:NoSchedule-
```

11. {{DeviceClass|どのドライバーの機器を対象にするかを決める、機器の種類の定義}} と、1枚の偽 GPU（40Gi）を 40g×1・20g×2・10g×2 に分けた ResourceSlice を登録します。

```{ .yaml title="/tmp/k8s138/example/10-resourceslices.yaml" }
# 1枚の偽GPU(40Gi)を、共有カウンター memory を消費する partition に分ける
apiVersion: resource.k8s.io/v1
kind: DeviceClass
metadata: {name: fake-gpu}
spec:
  selectors:
  - cel: {expression: 'device.driver == "gpu.example.com"'}
---
apiVersion: resource.k8s.io/v1
kind: ResourceSlice          # カウンターだけの slice（devices と同居できない）
metadata: {name: node-1-gpu-0-counters}
spec:
  driver: gpu.example.com
  nodeName: node-1
  pool: {name: gpu-0, generation: 1, resourceSliceCount: 2}
  sharedCounters:
  - name: gpu-0
    counters:
      memory: {value: 40Gi}
---
apiVersion: resource.k8s.io/v1
kind: ResourceSlice          # partition（論理デバイス）の slice
metadata: {name: node-1-gpu-0-devices}
spec:
  driver: gpu.example.com
  nodeName: node-1
  pool: {name: gpu-0, generation: 1, resourceSliceCount: 2}
  devices:
  - name: gpu-0-full
    attributes: {profile: {string: "40g"}}
    consumesCounters: [{counterSet: gpu-0, counters: {memory: {value: 40Gi}}}]
  - name: gpu-0-20g-0
    attributes: {profile: {string: "20g"}}
    consumesCounters: [{counterSet: gpu-0, counters: {memory: {value: 20Gi}}}]
  - name: gpu-0-20g-1
    attributes: {profile: {string: "20g"}}
    consumesCounters: [{counterSet: gpu-0, counters: {memory: {value: 20Gi}}}]
  - name: gpu-0-10g-0
    attributes: {profile: {string: "10g"}}
    consumesCounters: [{counterSet: gpu-0, counters: {memory: {value: 10Gi}}}]
  - name: gpu-0-10g-1
    attributes: {profile: {string: "10g"}}
    consumesCounters: [{counterSet: gpu-0, counters: {memory: {value: 10Gi}}}]
```

```bash
kubectl apply -f example/10-resourceslices.yaml
```

カウンターと partition を同じ slice に書くと API が拒否しました。

```text
spec: Invalid value: "": only one of `sharedCounters` or `devices` is allowed
```

12. profile を {{CEL|Kubernetes の設定の中で条件式を書くための小さな式言語}} で指定する ResourceClaim と Pod を出すスクリプトを置きます。

```{ .bash title="/tmp/k8s138/example/gen-claim-pod.sh" }
#!/usr/bin/env bash
# 使い方: gen-claim-pod.sh <名前> <profile>  → ResourceClaim と、それを使う Pod の YAML を出す
N=$1; P=$2
cat <<Y
apiVersion: resource.k8s.io/v1
kind: ResourceClaim
metadata: {name: $N}
spec:
  devices:
    requests:
    - name: gpu
      exactly:
        deviceClassName: fake-gpu
        selectors:
        - cel: {expression: 'device.attributes["gpu.example.com"].profile == "$P"'}
---
apiVersion: v1
kind: Pod
metadata: {name: $N}
spec:
  resourceClaims: [{name: gpu, resourceClaimName: $N}]
  containers:
  - name: app
    image: registry.k8s.io/pause:3.10
    resources: {claims: [{name: gpu}]}
Y
```

```bash
chmod +x example/gen-claim-pod.sh
```

13. 20g・10g・10g・20g・40g の順に5組作ります（検証では3秒おき）。

```bash
for x in "job-a 20g" "job-b 10g" "job-c 10g" "job-d 20g" "job-e 40g"; do set -- $x; ./example/gen-claim-pod.sh $1 $2 | kubectl apply -f -; sleep 3; done
```

14. どの partition が割り当てられたかを表示します。

```bash
kubectl get resourceclaim -o custom-columns='CLAIM:.metadata.name,DEVICE:.status.allocation.devices.results[0].device'
```

### 結果

5つの claim を作った直後の出力です。

```text
CLAIM   DEVICE
job-a   gpu-0-20g-0
job-b   gpu-0-10g-0
job-c   gpu-0-10g-1
job-d   <none>
job-e   <none>
```

job-d と job-e のイベントです。

```text
0/1 nodes are available: 1 cannot allocate all claims. preemption: 0/1 nodes are available: 1 Preemption is not helpful for scheduling.
```

意外だったのは job-d です。`gpu-0-20g-1` は未使用なのに、20+10+10 で 40Gi を使い切ったため割り当てられません。

| 試したこと | 結果（実測） |
|---|---|
| 20g・10g・10g・20g・40g を順に要求 | 3つ割り当て、2つ Pending |
| job-b だけ削除（空き 10Gi） | job-d は Pending のまま |
| job-c も削除（空き 20Gi） | 約15秒以内に job-d に `gpu-0-20g-1` |
| 同じ YAML を `--emulated-version=kube=1.35` で | エラーなく受理、5つすべて割り当て（計 100Gi） |
| {{フィーチャーゲート|機能の有効・無効を切り替える起動オプション}} `DRAPartitionableDevices=false` で起動 | apiserver が exit 1 |

旧挙動の模擬では `sharedCounters` と `consumesCounters` が保存時に黙って消え、**40Gi の GPU に 100Gi 分の partition** を配りました。ゲートがオフの版（v1.35 以前、または明示的に無効化した環境）の API サーバーやスケジューラーが残っていると、同じことが起きえます。v1.37 との混在は試していません。

ドキュメントでは明示指定は無視されるとありますが、v1.38.0 の apiserver は false で起動しませんでした。

```text
cannot set feature gate DRAPartitionableDevices to false, feature is locked to true
```

移行時は設定から `DRAPartitionableDevices=false` を外しておきます。

確かめた範囲です。

| 範囲 | 状態 |
|---|---|
| API 登録、バリデーション、割り当て、claim の解放、Pod の Node 決定 | 実行して確認 |
| kubelet と DRA ドライバーによるコンテナ起動 | 未検証（Pod は Pending のまま） |
| 実 GPU、{{MIG|NVIDIA GPU をハードウェアで複数のインスタンスに分ける機能}} など実デバイスとの対応 | 未検証 |
| ResourceClaimTemplate、複数ノードにまたがる機器 | 未検証 |

## まとめ

- 共有カウンターを超える割り当てはスケジューラーが止めます。確かめたのはコントロールプレーンまでです。
- ゲートがオフの版（v1.35 以前など）はカウンターを黙って捨てます。そうした版が残っていないかは点検が要ります。
- 次は、使っている GPU ドライバーが ResourceSlice に `sharedCounters` を出すかを、`kubectl get resourceslice -o yaml` で確かめてください。

### 活かし方

| 変更点 | 効く製品・運用 | 手元で確かめた出力の有無 |
|---|---|---|
| 共有カウンターで partition を割り当て | GPU クラウドの切り売り、社内 GPU の共有に使えそうです（実 GPU では未検証） | あり（allocation に `gpu-0-20g-0` など） |
| 容量を超える要求は Pending | 推論基盤で1枚に詰め込みすぎるのを防ぐ | あり（FailedScheduling イベント） |
| 解放されると次の claim に再割り当て | バッチと推論で GPU を入れ替える運用 | あり（約15秒以内に `gpu-0-20g-1`） |
| ゲートが true に固定 | ゲートがオフの版（v1.35 以前、無効化した環境）が残っていないかの点検 | あり（false で起動失敗、旧挙動で 100Gi） |
| ドライバーが実デバイスを partition として公開 | MIG のような GPU 分割の自動割り当て | なし（kubelet・ドライバー・GPU なし） |

上の手順は公式バイナリ4つと etcd だけで動くので、GPU の課金や空き容量の可視化ツールは実機の前に claim の動きを試せます。

## 参考リンク

- [Kubernetes v1.38: The Lotus of the Heart（Kubernetes Blog）](https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/)
- [KEP-4815 のページ（kubernetes.dev）](https://www.kubernetes.dev/resources/keps/4815/)
- [DRA の capacity sharing のドキュメント（kubernetes.io）](https://kubernetes.io/docs/concepts/resource-management/dynamic-resource-allocation/capacity-sharing/)
- [Kubernetes v1.38.0 linux/amd64 バイナリ（dl.k8s.io）](https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/)
- [Virtualization Review の報道（2026-12-17）](https://virtualizationreview.com/articles/2026/12/17/kubernetes-1-38-stabilizes-gpu-sharing-and-pod-resource-resizing.aspx)
- [Techzine の報道](https://www.techzine.com/news/infrastructure/146546/kubernetes-v1-38-allocates-gpus-and-enables-dynamic-pods/)

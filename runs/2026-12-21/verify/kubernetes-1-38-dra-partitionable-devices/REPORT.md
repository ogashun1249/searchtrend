---
topic: kubernetes-1-38-dra-partitionable-devices
result: success
environment: Ubuntu 24.04.5 LTS (x86_64, kernel 6.18.44), go1.24.7, kube-apiserver/kube-scheduler/kube-controller-manager/kubectl v1.38.0（dl.k8s.io 公式バイナリ、sha256 照合 OK）, etcd 3.6.6（go1.24.7 でモジュールからビルド）, kubelet なし
---
## 試したこと
実行した部分:
1. dl.k8s.io から v1.38.0 の kube-apiserver・kube-scheduler・kube-controller-manager・kubectl を取得し、同じ場所の .sha256 で照合（4つとも OK）。
2. etcd 3.6.6 を `etcdmain.Main(os.Args)` を呼ぶだけの main.go から `go get` → `go build` で作成（成功）。
3. kubelet なしのコントロールプレーンを起動（`start-cp.sh`、controller-manager は `--controllers='*,-node-lifecycle-controller'`）。Node を kubectl で登録。
4. 1枚の偽 GPU（共有カウンター memory=40Gi）を 40g×1・20g×2・10g×2 の partition に分けた ResourceSlice と DeviceClass を作成。ResourceClaim を直接作って Pod から参照（20g, 10g, 10g, 20g, 40g の順に5つ）。割り当て、カウンター枯渇時の Pending、Pod 削除後の再割り当てを記録。
5. 同じ YAML を `--emulated-version=kube=1.35`（DRAPartitionableDevices が alpha で既定オフの版の模擬）で流し、新旧を比較。
6. フィーチャーゲートのロック（false で起動不可）と、sharedCounters/devices 同居のバリデーションを確認。

実行していない部分（推測で埋めていない）:
- kubelet・DRA ドライバー（kubelet plugin）・コンテナランタイム。Pod は Node に割り当てられる（spec.nodeName が入る）ところまでで、起動はしない（STATUS は Pending のまま）。
- 実 GPU、MIG など実デバイスとの対応。
- ResourceClaimTemplate 経由の claim 生成、複数ホストにまたがるデバイス（PerDeviceNodeSelection / nodeName / allNodes）。
- 対象外と計画で決めたもの: in-place resize（kubelet が要る）、Workload-Aware Scheduling。

## 結果
- partition の割り当て: 動いた。job-a(20g)→`gpu-0-20g-0`、job-b(10g)→`gpu-0-10g-0`、job-c(10g)→`gpu-0-10g-1`。claim の `status.allocation.devices.results` に device/pool/driver、nodeSelector に node-1 が入った。
- カウンター枯渇: 動いた。20+10+10=40Gi 使用後、job-d(20g) は **デバイス `gpu-0-20g-1` 自体は未使用なのに** 割り当てられず Pending。job-e(40g) も同様。イベント: `0/1 nodes are available: 1 cannot allocate all claims. preemption: 0/1 nodes are available: 1 Preemption is not helpful for scheduling.`
- 解放後の再割り当て: 動いた。job-b を消しても（空き10Gi）job-d は Pending のまま、job-c も消すと（空き20Gi）約15秒以内に job-d に `gpu-0-20g-1` が割り当てられた。job-e(40g) は Pending のまま。通し実行（run-demo.sh）でも同じ結果を再現。
- 新旧比較（emulated v1.35）: 同じ YAML がエラーなく受理されたが、`sharedCounters` と `consumesCounters` が保存時に黙って落とされ、5つの claim がすべて割り当てられた（40Gi の GPU に 20+10+10+20+40=100Gi 分）。v1.38 では 3 つだけ割り当て、2 つは Pending。
- フィーチャーゲート: `--feature-gates=DRAPartitionableDevices=false` で kube-apiserver が `cannot set feature gate DRAPartitionableDevices to false, feature is locked to true` で終了（exit 1）。`=true` は `Warning: setting GA feature gate. It will be removed in a future release.` を出して起動。`kube-apiserver -h` のゲート一覧に DRAPartitionableDevices は出ない。
- バリデーション: sharedCounters と devices を同じ ResourceSlice に書くと `only one of \`sharedCounters\` or \`devices\` is allowed` で拒否。

## 記事で使える事実（実測・確認済み）
- `https://dl.k8s.io/release/stable.txt` は 2026-12-20 時点で `v1.38.0`。
- v1.38.0 の resource.k8s.io は v1（DeviceClass, DeviceTaintRule, ResourceClaim, ResourceClaimTemplate, ResourceSlice）。
- DRAPartitionableDevices は v1.38.0 で true にロック。false 指定で apiserver は起動しない。
- 関連する新しいゲート（v1.38.0 の `kube-apiserver -h` より）: DRAPartitionableDevicesType (ALPHA), DRASharedConsumableCapacity (ALPHA), DRAListTypeAttributes (BETA, 既定 true) など。
- カウンター（sharedCounters）は devices と別の ResourceSlice に置く必要がある（API が拒否するのを確認）。同じ pool の slice は `resourceSliceCount: 2` で束ねた。
- 未使用の partition が残っていても、共有カウンターが足りなければスケジューラーは割り当てない（実測）。
- 旧挙動（emulated 1.35）では同じ定義で 40Gi の GPU に 100Gi 分を割り当てた（実測）。
- kubelet も GPU もなしで、公式バイナリ4つ + etcd だけで割り当てまで観察できる。KEP: alpha v1.33 / beta v1.36 / GA v1.38（kubernetes.dev の KEP ページ）。

## 記事で使えるコード
- `example/10-resourceslices.yaml`（43行）: DeviceClass と、カウンター用・デバイス用の2つの ResourceSlice。要点:
```yaml
spec:                       # カウンター側
  pool: {name: gpu-0, generation: 1, resourceSliceCount: 2}
  sharedCounters:
  - name: gpu-0
    counters:
      memory: {value: 40Gi}
---
  devices:                  # デバイス側（抜粋）
  - name: gpu-0-20g-0
    attributes: {profile: {string: "20g"}}
    consumesCounters: [{counterSet: gpu-0, counters: {memory: {value: 20Gi}}}]
```
- `example/gen-claim-pod.sh`（26行）: profile を CEL セレクターで指定する ResourceClaim と、それを `resourceClaimName` で参照する Pod を出力。
- `example/00-node.yaml`（5行）: kubelet なしで登録する Node。
- 起動・通し実行: `start-cp.sh`（コントロールプレーン、`EXTRA=--emulated-version=kube=1.35` で比較用）、`run-demo.sh`（出力は `run-demo.out`）。

## 注意点・ハマりどころ
- kubectl で作った Node には admission により `node.kubernetes.io/not-ready:NoSchedule` が付く。node-lifecycle-controller を外していても付くので、手で taint を外す必要があった。
- kubelet がいないので Pod 削除は `--force --grace-period=0` が必要。削除後、resourceclaim-controller が reservedFor と allocation を外した。
- 旧版（emulated 1.35）ではカウンターのフィールドがエラーなく落とされる。混在クラスターやダウングレードでは過剰割り当てになり得る（emulated で実測。実際の混在クラスターでは試していない）。
- 別 pool のカウンターセット名を参照する device を持つ slice も API では受理された（割り当て時の挙動は試していない）。
- 公式ドキュメント（capacity-sharing ページ）を WebFetch の要約で読んだ際「明示指定は無視される」という趣旨の要約が返ったが、実測では false 指定は起動エラー、true 指定は警告付きで起動。記事では実測を書く。
- etcd は `go install` ではなく、main.go を置いてモジュールとしてビルドする必要がある（計画どおり。go install の失敗は今回は再確認していない）。
- スケジューラーのログに `configmap "extension-apiserver-authentication" not found` が起動直後に出るが、割り当てには影響しなかった。

## 参照した一次情報
- https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/ （v1.38: 69 enhancements, 12 Stable。WebFetch で本文の DRA 部分までは読めなかった）
- https://www.kubernetes.dev/resources/keps/4815/
- https://kubernetes.io/docs/concepts/resource-management/dynamic-resource-allocation/capacity-sharing/ （Stable since v1.38、ゲート DRAPartitionableDevices）
- https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/ （バイナリと .sha256）

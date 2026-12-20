# log: kubernetes-1-38-dra-partitionable-devices（2026-12-20 実行）

大きなバイナリは /tmp/k8s138/ に置いた（作業場所には置いていない）。

## 1. 公式バイナリの取得とチェックサム照合
```
$ cd /tmp/k8s138/downloads
$ for b in kube-apiserver kube-scheduler kube-controller-manager kubectl; do
    curl -sSfLO https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/$b
    curl -sSfLO https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/$b.sha256
    echo "$(cat $b.sha256)  $b" | sha256sum --check; done
kube-apiserver: OK
kube-scheduler: OK
kube-controller-manager: OK
kubectl: OK
$ curl -sS https://dl.k8s.io/release/stable.txt
v1.38.0
$ ./kubectl version --client ; ./kube-apiserver --version
Client Version: v1.38.0
Kubernetes v1.38.0
```
サイズ: kube-apiserver 98,672,800 B / kube-controller-manager 81,514,656 B / kube-scheduler 51,376,288 B / kubectl 60,825,760 B

## 2. etcd 3.6.6 をモジュールからビルド（/tmp/k8s138/etcdbuild）
```
$ cat main.go   # etcdmain.Main(os.Args) を呼ぶだけ
$ go mod init etcdwrap && go get go.etcd.io/etcd/server/v3@v3.6.6 && go mod tidy && go build -o /tmp/k8s138/etcd .
exit=0
$ /tmp/k8s138/etcd --version
etcd Version: 3.6.6
Git SHA: Not provided (use ./build instead of go build)
Go Version: go1.24.7
Go OS/Arch: linux/amd64
```
取得元は proxy.golang.org（go コマンドの既定。go.sum / sum.golang.org による照合は go コマンドが自動で実施）。

## 3. フィーチャーゲートの確認
```
$ ./kube-apiserver -h | grep -c DRAPartitionableDevices=
0          # GA でロックされたゲートは -h の一覧に出ない
$ ./kube-apiserver -h | grep DRA   （抜粋）
kube:DRAPartitionableDevicesType=true|false (ALPHA - default=false)
kube:DRASharedConsumableCapacity=true|false (ALPHA - default=false)
kube:DRAListTypeAttributes=true|false (BETA - default=true)
$ kube-apiserver ... --feature-gates=DRAPartitionableDevices=false
E1220 23:40:50.430689 run.go:72] "command failed" err="cannot set feature gate DRAPartitionableDevices to false, feature is locked to true"
exit=1
$ kube-apiserver ... --feature-gates=DRAPartitionableDevices=true
I1220 23:40:55.328990 feature_gate.go:362] "Warning: setting GA feature gate. It will be removed in a future release." featureGate="DRAPartitionableDevices" value=true
```
kube-controller-manager -h で node lifecycle の正式名を確認: `node-lifecycle-controller`

## 4. コントロールプレーン起動（./start-cp.sh）
```
$ ./start-cp.sh
control plane started
$ kubectl get --raw '/readyz?verbose' | tail -1
readyz check passed
$ kubectl api-resources --api-group=resource.k8s.io
deviceclasses            resource.k8s.io/v1   false   DeviceClass
devicetaintrules         resource.k8s.io/v1   false   DeviceTaintRule
resourceclaims           resource.k8s.io/v1   true    ResourceClaim
resourceclaimtemplates   resource.k8s.io/v1   true    ResourceClaimTemplate
resourceslices           resource.k8s.io/v1   false   ResourceSlice
$ kubectl explain resourceslice.spec.sharedCounters  （抜粋）
    Only one of Devices and SharedCounters can be set in a ResourceSlice.
    The maximum number of counter sets is 8.
```
ハマり: Node を kubectl で作ると admission が `node.kubernetes.io/not-ready:NoSchedule` taint を付ける
（node-lifecycle-controller を外していても付く）。`kubectl taint node node-1 node.kubernetes.io/not-ready:NoSchedule-` で外した。

## 5. 割り当て（1回目、手作業）
```
$ (job-a 20g, job-b 10g, job-c 10g を作成)
NAME    STATE         POOL    RESERVED
job-a   gpu-0-20g-0   gpu-0   job-a
job-b   gpu-0-10g-0   gpu-0   job-b
job-c   gpu-0-10g-1   gpu-0   job-c
$ (job-d 20g を作成) → Pod job-d は NODE <none>、claim の status は {}
Warning   FailedScheduling   0/1 nodes are available: 1 cannot allocate all claims. preemption: 0/1 nodes are available: 1 Preemption is not helpful for scheduling.
$ kubectl get resourceclaim job-a -o yaml | sed -n '/^status:/,$p'
status:
  allocation:
    allocationTimestamp: "2026-12-20T23:37:42Z"
    devices:
      results:
      - device: gpu-0-20g-0
        driver: gpu.example.com
        pool: gpu-0
        request: gpu
    nodeSelector:
      nodeSelectorTerms:
      - matchFields:
        - key: metadata.name
          operator: In
          values:
          - node-1
  reservedFor:
  - name: job-a
    resource: pods
$ (job-e 40g を作成) → Pending（同じ FailedScheduling）
$ kubectl delete pod job-b --force --grace-period=0  → job-b の claim は解放、job-d はまだ Pending（空き 10Gi）
$ kubectl delete pod job-c --force --grace-period=0  → 約15秒後
job-a   gpu-0-20g-0   job-a
job-d   gpu-0-20g-1   job-d
job-e   <none>        <none>
```

## 6. バリデーション
```
$ (sharedCounters と devices を同じ ResourceSlice に書く)
The ResourceSlice "bad-mixed" is invalid: spec: Invalid value: "": only one of `sharedCounters` or `devices` is allowed
$ (別 pool の counterSet 名 gpu-0 を参照する device を持つ slice "bad-flag")
resourceslice.resource.k8s.io/bad-flag created   # API 段階では受理された。割り当て時の挙動は試さず、すぐ削除
```

## 7. 新旧比較: EXTRA="--emulated-version=kube=1.35" ./start-cp.sh（3コンポーネントとも v1.35 を模擬）
```
$ kubectl get --raw /version | grep -E 'emulat|gitVersion'
  "emulationMajor": "1",
  "emulationMinor": "35",
  "gitVersion": "v1.38.0",
$ kubectl apply -f example/10-resourceslices.yaml   → エラーなしで created
$ kubectl get resourceslice node-1-gpu-0-counters -o jsonpath='{.spec}'
{"driver":"gpu.example.com","nodeName":"node-1","pool":{"generation":1,"name":"gpu-0","resourceSliceCount":2}}
   # sharedCounters が黙って落とされた
$ kubectl get resourceslice node-1-gpu-0-devices -o jsonpath='{.spec.devices[1]}'
{"attributes":{"profile":{"string":"20g"}},"name":"gpu-0-20g-0"}
   # consumesCounters も落とされた
$ (同じ 5 つの claim/Pod を作成)
job-a   gpu-0-20g-0   job-a
job-b   gpu-0-10g-0   job-b
job-c   gpu-0-10g-1   job-c
job-d   gpu-0-20g-1   job-d
job-e   gpu-0-full    job-e
   # 5 Pod すべて node-1 に割り当て = 40Gi の GPU に計 100Gi 分の partition を過剰割り当て
```

## 8. 再現用の通し実行（v1.38、新しい etcd）
```
$ rm -rf /tmp/k8s138/run; ./start-cp.sh && sleep 6 && ./run-demo.sh | tee run-demo.out
```
出力は run-demo.out（全文）。要点: 作成後 job-a/b/c に 20g-0/10g-0/10g-1、job-d/e は <none> + FailedScheduling。
job-b,c 削除後 job-d に gpu-0-20g-1、job-e は <none> のまま。1回目と同じ結果。

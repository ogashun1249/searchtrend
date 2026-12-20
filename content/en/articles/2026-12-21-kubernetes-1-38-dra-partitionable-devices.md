---
title: "Kubernetes 1.38 DRA GPU partitioning: measured without a real GPU"
keyword: Kubernetes 1.38 DRA
slug: kubernetes-1-38-dra-partitionable-devices
date: 2026-12-21
level: Intermediate
description: Kubernetes 1.38 DRA makes GPU partitioning stable. With official binaries and a fake GPU, claims went Pending at 40Gi; the old behavior over-allocated 100Gi.
category: cloud
tags: [kubernetes, dra, gpu, containers]
stack: [Kubernetes v1.38.0, etcd 3.6.6, Go 1.24.7, Ubuntu 24.04]
sources:
  - https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/
  - https://www.kubernetes.dev/resources/keps/4815/
  - https://kubernetes.io/docs/concepts/resource-management/dynamic-resource-allocation/capacity-sharing/
  - https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/
  - https://virtualizationreview.com/articles/2026/12/17/kubernetes-1-38-stabilizes-gpu-sharing-and-pod-resource-resizing.aspx
  - https://www.techzine.com/news/infrastructure/146546/kubernetes-v1-38-allocates-gpus-and-enables-dynamic-pods/
verify_dir: runs/2026-12-21/verify/kubernetes-1-38-dra-partitionable-devices
source_sha: 3db1850b9b02
---

> **Key points**
> - In Kubernetes v1.38, the DRA feature that splits one GPU into several partitions and hands them to Pods is now Stable.
> - With a fake 40Gi GPU, **the remaining claims went Pending once 20g, 10g and 10g had been allocated**.
> - It suits platform owners who share GPUs across teams or inference services and want to check the API behavior while they wait for driver support.

## Overview: GPU partitioning in Kubernetes 1.38 DRA is Stable

Kubernetes 1.38 was released on December 16, 2026. DRA's {{KEP|A Kubernetes enhancement proposal document. It records the design and the stages from alpha to GA}}-4815, "Partitionable Devices", is now Stable, so splitting one GPU and assigning the parts to several Pods is a generally available feature.

This feature of {{DRA|Dynamic Resource Allocation. A mechanism where Kubernetes picks and assigns devices such as GPUs to match a Pod's request}} went alpha in v1.33, beta in v1.36 and GA in v1.38 (per the KEP page). According to the official blog, v1.38 has 69 changes, 12 of them Stable.

Virtualization Review and Techzine also reported the Stable promotion, but I found no article that shows real allocation output.

Here I used neither a real GPU nor a {{kubelet|The agent that runs on each node and actually starts and manages the Pod's containers}}. I observed allocation using only the {{control plane|The set of components, such as the API server and scheduler, that manage the whole cluster}} built from the official binaries.

## How it works: counting the remaining capacity with shared counters

![A scheduler matches the shared counters and partitions written in ResourceSlices against ResourceClaims and allocates](fig:how-it-works)

Device information goes into a {{ResourceSlice|An object a driver uses to register with the API server which devices a node has}}, and the Pod's request goes into a {{ResourceClaim|An object in which a Pod states the conditions (type and count) of the device it wants}}.

Partitionable Devices adds two fields.

- `sharedCounters`: declares the capacity one GPU has (here, memory 40Gi).
- `consumesCounters`: states how much of that capacity each partition uses.

The {{scheduler|The control plane component that decides which node a Pod is placed on}} adds up the usage, and if capacity is short it does not allocate, even when an unused partition exists.

![The old behavior (emulating v1.35) allocates all five; v1.38 stops at three](fig:before-after)

## Hands-on: watching partition allocation with official binaries only

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS | Ubuntu 24.04.5 LTS (x86_64, kernel 6.18.44) |
| Kubernetes | kube-apiserver / kube-scheduler / kube-controller-manager / kubectl v1.38.0 (official binaries from dl.k8s.io) |
| etcd | 3.6.6 (built from the Go module) |
| Go | 1.24.7 |
| Not used | kubelet, DRA driver, container runtime, real GPU |

### Steps

The working directory is `/tmp/k8s138`. start-cp.sh assumes this path.

1. Create a directory for the binaries and move into it.

```bash
mkdir -p /tmp/k8s138/bin && cd /tmp/k8s138/bin
```

2. Download the official binaries and verify them against the `.sha256` files (all four report OK).

```bash
for b in kube-apiserver kube-scheduler kube-controller-manager kubectl; do curl -sSfLO https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/$b; curl -sSfLO https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/$b.sha256; echo "$(cat $b.sha256)  $b" | sha256sum --check; done
```

```bash
chmod +x kube-apiserver kube-scheduler kube-controller-manager kubectl
```

3. Move to the build directory for {{etcd|The database in which Kubernetes stores all cluster state}}.

```bash
mkdir -p /tmp/k8s138/etcdbuild && cd /tmp/k8s138/etcdbuild
```

4. Place a main.go that only calls `etcdmain.Main`, and build it.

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

5. Go back to the working directory and place the startup script. It is exactly what I used in the test.

```bash
cd /tmp/k8s138
```

```{ .bash title="/tmp/k8s138/start-cp.sh" }
#!/usr/bin/env bash
# Start a control plane without kubelet (etcd + apiserver + scheduler + controller-manager) under /tmp
set -euo pipefail
# For comparison: EXTRA="--emulated-version=kube=1.35" ./start-cp.sh makes every component behave like v1.35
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

The `--controllers='*,-node-lifecycle-controller'` option on controller-manager turns off the component that treats nodes as NotReady.

```bash
chmod +x start-cp.sh && ./start-cp.sh
```

6. Make the following kubectl commands use the kubeconfig the script created.

```bash
export KUBECONFIG=/tmp/k8s138/run/kubeconfig PATH=/tmp/k8s138/bin:$PATH
```

7. Create a place for the manifests. All the following files are saved here.

```bash
mkdir -p /tmp/k8s138/example
```

8. Save and register a Node.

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

9. Set the Node's allocatable (the amount it can host) by hand. Without a kubelet it stays empty and no Pod can be placed.

```bash
kubectl patch node node-1 --subresource=status --type=merge -p '{"status":{"allocatable":{"cpu":"8","memory":"32Gi","pods":"110"}}}'
```

10. Remove the {{taint|A mark on a node meaning "do not place Pods that do not match this condition here"}}. I got stuck here for a moment. Even with node-lifecycle-controller stopped, {{admission|A mechanism where the API server checks or rewrites an object before saving it}} adds a `not-ready` taint.

```bash
kubectl taint node node-1 node.kubernetes.io/not-ready:NoSchedule-
```

11. Register a {{DeviceClass|A device type definition that decides which driver's devices are targeted}} and ResourceSlices that split one fake GPU (40Gi) into 40g×1, 20g×2 and 10g×2.

```{ .yaml title="/tmp/k8s138/example/10-resourceslices.yaml" }
# Split one fake GPU (40Gi) into partitions that consume the shared counter "memory"
apiVersion: resource.k8s.io/v1
kind: DeviceClass
metadata: {name: fake-gpu}
spec:
  selectors:
  - cel: {expression: 'device.driver == "gpu.example.com"'}
---
apiVersion: resource.k8s.io/v1
kind: ResourceSlice          # counters-only slice (cannot coexist with devices)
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
kind: ResourceSlice          # slice of partitions (logical devices)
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

Writing the counters and the partitions in the same slice was rejected by the API.

```text
spec: Invalid value: "": only one of `sharedCounters` or `devices` is allowed
```

12. Place a script that outputs a ResourceClaim and a Pod, selecting the profile with {{CEL|A small expression language for writing conditions in Kubernetes configuration}}.

```{ .bash title="/tmp/k8s138/example/gen-claim-pod.sh" }
#!/usr/bin/env bash
# Usage: gen-claim-pod.sh <name> <profile>  -> prints YAML for a ResourceClaim and the Pod that uses it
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

13. Create five pairs in the order 20g, 10g, 10g, 20g, 40g (3 seconds apart in the test).

```bash
for x in "job-a 20g" "job-b 10g" "job-c 10g" "job-d 20g" "job-e 40g"; do set -- $x; ./example/gen-claim-pod.sh $1 $2 | kubectl apply -f -; sleep 3; done
```

14. Show which partition was allocated.

```bash
kubectl get resourceclaim -o custom-columns='CLAIM:.metadata.name,DEVICE:.status.allocation.devices.results[0].device'
```

### Results

This is the output right after creating the five claims.

```text
CLAIM   DEVICE
job-a   gpu-0-20g-0
job-b   gpu-0-10g-0
job-c   gpu-0-10g-1
job-d   <none>
job-e   <none>
```

These are the events for job-d and job-e.

```text
0/1 nodes are available: 1 cannot allocate all claims. preemption: 0/1 nodes are available: 1 Preemption is not helpful for scheduling.
```

The surprise was job-d. `gpu-0-20g-1` is unused, but 20+10+10 used up 40Gi, so it is not allocated.

| What I tried | Result (measured) |
|---|---|
| Request 20g, 10g, 10g, 20g, 40g in order | 3 allocated, 2 Pending |
| Delete only job-b (10Gi free) | job-d stays Pending |
| Delete job-c too (20Gi free) | job-d got `gpu-0-20g-1` within about 15 seconds |
| Same YAML with `--emulated-version=kube=1.35` | Accepted without error, all 5 allocated (100Gi total) |
| Start with the {{feature gate|A startup option that turns a feature on or off}} `DRAPartitionableDevices=false` | apiserver exits with code 1 |

In the emulated old behavior, `sharedCounters` and `consumesCounters` were silently dropped on save, and **partitions worth 100Gi were handed out on a 40Gi GPU**. The same can happen if an API server or scheduler from a version with the gate off (v1.35 or earlier, or an environment where it is explicitly disabled) remains. I did not test a mix with v1.37.

The documentation says an explicit setting is ignored, but the v1.38.0 apiserver did not start with false.

```text
cannot set feature gate DRAPartitionableDevices to false, feature is locked to true
```

When migrating, remove `DRAPartitionableDevices=false` from your configuration.

This is what I confirmed.

| Scope | Status |
|---|---|
| API registration, validation, allocation, claim release, deciding the Pod's Node | Run and confirmed |
| Starting containers through kubelet and a DRA driver | Not verified (the Pod stays Pending) |
| Real GPUs and mapping to real devices such as {{MIG|An NVIDIA GPU feature that splits a GPU into several instances in hardware}} | Not verified |
| ResourceClaimTemplate, devices spanning multiple nodes | Not verified |

## Summary

- The scheduler stops allocations that exceed the shared counter. I confirmed this only up to the control plane.
- Versions with the gate off (v1.35 or earlier, for example) silently discard the counters. You need to check that no such versions remain.
- Next, check whether your GPU driver publishes `sharedCounters` in its ResourceSlice with `kubectl get resourceslice -o yaml`.

### Where to apply it

| Change | Products and operations it helps | Output confirmed here? |
|---|---|---|
| Allocate partitions with shared counters | Looks usable for reselling GPUs in the cloud or sharing in-house GPUs (not verified on a real GPU) | Yes (`gpu-0-20g-0` and others in the allocation) |
| Requests over capacity stay Pending | Prevents packing too much onto one GPU in an inference platform | Yes (FailedScheduling event) |
| Re-allocation to the next claim after release | Swapping a GPU between batch and inference | Yes (`gpu-0-20g-1` within about 15 seconds) |
| Gate fixed to true | Checking that no versions with the gate off (v1.35 or earlier, or disabled) remain | Yes (startup fails with false, 100Gi in the old behavior) |
| Drivers expose real devices as partitions | Automatic allocation of GPU slices such as MIG | No (no kubelet, driver or GPU) |

The steps above need only four official binaries and etcd, so GPU billing and free-capacity visualization tools can try claim behavior before they touch real hardware.

## References

- [Kubernetes v1.38: The Lotus of the Heart (Kubernetes Blog)](https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/)
- [KEP-4815 page (kubernetes.dev)](https://www.kubernetes.dev/resources/keps/4815/)
- [DRA capacity sharing documentation (kubernetes.io)](https://kubernetes.io/docs/concepts/resource-management/dynamic-resource-allocation/capacity-sharing/)
- [Kubernetes v1.38.0 linux/amd64 binaries (dl.k8s.io)](https://dl.k8s.io/release/v1.38.0/bin/linux/amd64/)
- [Virtualization Review coverage (2026-12-17)](https://virtualizationreview.com/articles/2026/12/17/kubernetes-1-38-stabilizes-gpu-sharing-and-pod-resource-resizing.aspx)
- [Techzine coverage](https://www.techzine.com/news/infrastructure/146546/kubernetes-v1-38-allocates-gpus-and-enables-dynamic-pods/)

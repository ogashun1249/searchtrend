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

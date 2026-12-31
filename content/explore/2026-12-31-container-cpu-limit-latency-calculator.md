---
type: explore
series: mini-tools
title: コンテナの CPU 上限で応答は何ミリ秒遅くなる？ 計算ツール
slug: container-cpu-limit-latency-calculator
date: 2026-12-31
description: コンテナの CPU 上限で、1件の応答が何ミリ秒待たされるかを計算するツールです。並列数と仕事量から早い時と遅い時の目安を出し、手元の実測と外れた回数、cpu.stat の見方も載せました。
keyword: コンテナ CPU 上限
tags: [kubernetes, コンテナ, cgroup, 計算ツール]
stack: [Linux 6.18, cgroup v1, C, Python 3, JavaScript]
sources:
  - https://docs.kernel.org/scheduler/sched-bwc.html
  - https://docs.kernel.org/admin-guide/cgroup-v2.html
  - https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/
  - https://kubernetes.io/docs/concepts/architecture/cgroups/
  - https://labs.iximiuz.com/courses/kubelings-dbd840c8/module-02/incident-cpu-throttling
---

![CPU の上限、並列数、仕事量から、1件の応答の目安と待たされる時間を計算する](widget:calculator)

平均の CPU 使用率は低いのに、応答だけが遅い。CPU の上限があるコンテナでは、これが両立します。

たとえば 200 ms 分の計算をするリクエストが 1 秒に 1 件なら、上限 1 CPU に対する平均使用率は 20% です。それでも 4 本の{{スレッド|プログラムの中で同時に進む処理の流れ。複数あると、別々の CPU コアで並んで動ける}}で一気に計算すると、最初の 25 ms で配分を使い切り、続く 75 ms を止められたまま過ごすことがあります。

## 計算のしかた

Linux の CPU の上限は、一定の周期ごとに使える CPU 時間を配る仕組みです。周期の既定値は 100 ms で、配分を使い切ったスレッドは次の周期まで動けません。Kubernetes の CPU の上限も、この{{抑制|スロットリング（throttling）。上限に達したコンテナの処理を、カーネルが一時的に止めること}}で守られます。

```text
1周期の配分       = 上限 × 周期                    例: 1 × 100 = 100 ms
使い切るまで      = 配分 ÷ 並列数                  例: 100 ÷ 4 = 25 ms
1回に止まる時間   = 周期 − 使い切るまで            例: 100 − 25 = 75 ms
必要な配分の回数  = 仕事量 ÷ 配分（切り上げ）      例: 200 ÷ 100 = 2 回
早い時 = 仕事量 ÷ 並列数 ＋（回数 − 2）× 止まる時間   例: 50 ms
遅い時 = 仕事量 ÷ 並列数 ＋（回数 − 1）× 止まる時間   例: 125 ms
```

差が出るのは、リクエストが周期のどこで始まるかが毎回違うからです。使い切る瞬間がちょうど周期の境目に重なれば、待たずに次の配分をもらえます。

並列数が上限以下の時と、仕事量が 1 回分の配分に収まる時は止まりません。どちらも「仕事量 ÷ 並列数」がそのまま答えです。

仕事量を配分で割る考え方は、[iximiuz Labs の実習](https://labs.iximiuz.com/courses/kubelings-dbd840c8/module-02/incident-cpu-throttling)にもあります。並列に動くと配分を早く使い切る例も載っています。上のツールで足したのは、始まる位置による幅と、自分の数値を入れて試せることです。

## 手元で測ると、4並列では2割近くが目安を超えた

4 コアの Linux 6.18 で {{cgroup|Linux でプロセスをグループに分け、使える CPU やメモリーの量を管理する仕組み。コンテナの上限もこれで実現される}} v1 に上限をかけ、CPU を使い続ける C のプログラムを動かしました。周期は、書いていない行では 100 ms です。表の「超えた」は、目安の遅い時より 5 ms を超えて遅れた回です。

| 上限・並列・仕事量 | 計算（ms） | 実測（ms） | 超えた回 |
|---|---|---|---|
| 1・1・200 ms | 200 | 200〜220 | 3 / 100 |
| 1・2・200 ms | 100〜150 | 101〜200 | 14 / 100 |
| 1・4・200 ms | 50〜125 | 50〜199 | 19 / 100 |
| 1・4・150 ms | 38〜113 | 38〜118 | 1 / 50 |
| 1・4・195 ms | 49〜124 | 55〜127 | 0 / 50 |
| 2・4・500 ms | 175〜225 | 172〜226 | 0 / 50 |
| 0.5・4・100 ms | 25〜113 | 28〜194 | 14 / 50 |
| 1・4・200 ms（周期 20 ms） | 170〜185 | 167〜199 | 7 / 50 |

外れが目立つのは、仕事量が配分のちょうど整数回分の条件です。周期 20 ms の行は 10 回分、14 回以上超えた 3 行は 2 回分にあたります。わずかにはみ出して、もう 1 周期待ったためと考えられます。周期 100 ms の上限 1・4 並列・200 ms で超えた 19 回は、どれも 2 回止められていました。仕事量を 150 ms や 195 ms にずらすと、外れはほとんど消えました。表に無い 6 条件（2 か 4 並列、150〜205 ms、各 50 回）でも、超えたのは 0〜1 回でした。

そのためツールは、仕事量が配分の整数倍か、整数倍に少しだけ足りない時に、はみ出した場合の時間も出します。「少し」は 1 周期の配分の 4% 以内で、筆者が決めた目安です。1 並列の 3 回は抑制が 0 回で、仮想マシンの外側に CPU を取られた時間が記録されていました。

### 同時に来ると、さらに遅い

1 並列で 200 ms の仕事を同時に始め、全部が終わるまでを 100 回ずつ測りました。

| 同時の件数 | 計算（ms） | 実測（ms） | 超えた回 |
|---|---|---|---|
| 1 件 | 200 | 200〜209 | 1 / 100 |
| 2 件 | 300〜350 | 298〜398 | 13 / 100 |
| 3 件 | 467〜533 | 469〜604 | 29 / 100 |

配分はコンテナ全体で 1 つなので、リクエスト同士で分け合います。表の計算は、仕事量と並列数の両方に件数を掛けてツールに入れた値です。ここでも合計が配分の整数倍なので、超えた回が多く出ました。

## 本当に止められているかを見る

計算が合っているかは、コンテナの `cpu.stat` で確かめられます。項目の名前と単位が版で違います。

| 見るもの | cgroup v2 | cgroup v1 |
|---|---|---|
| ファイル | `/sys/fs/cgroup/cpu.stat` | `/sys/fs/cgroup/cpu/cpu.stat` |
| 周期の数 | `nr_periods` | `nr_periods` |
| 止められた回数 | `nr_throttled` | `nr_throttled` |
| 止められた時間 | `throttled_usec`（マイクロ秒） | `throttled_time`（ナノ秒） |

先ほどの実習は、今の kind・EKS・GKE のノードは v2 だと書いています。Kubernetes は v1.35 で v1 を非推奨にしました。`stat -fc %T /sys/fs/cgroup/` が `cgroup2fs` なら v2、`tmpfs` なら v1 です。

次は v1 での手元の出力です（上限 1、4 並列、200 ms を 100 回）。v2 の列は文書の説明で、手元の出力はありません。

```text
nr_periods 330
nr_throttled 132
throttled_time 19459290294
```

330 周期のうち 132 回、4 割で止められています。時間は約 19.5 秒ですが、100 回の応答の合計は約 11 秒でした。複数のコアで同時に止まった分が足されるようで、この値を応答の遅れとしては読めません。

## 上限をどうするか

| 選ぶこと | 良くなる点 | 引き換え |
|---|---|---|
| 上限を上げる・外す | 待ち時間が減る | 空きがあれば要求した量より多く使えるため、同じノードの処理と CPU を取り合いやすい |
| 上限を残す | 使う量が決まり、見積もりやすい | 瞬間的に並列で動く処理は、平均が低くても待たされる |
| 並列数を減らす | 応答のばらつきが減る | 1 件だけの時は遅くなる。例では 50〜125 ms が 200 ms になる |

どれが合うかは、遅い時の値を許せるかと、同じノードに何が同居しているかで変わります。

## 前提と限界

- 並列数はノードの空きコア数を超えず、仕事が均等に分かれる前提です。
- 配分はコアごとに 5 ms 単位（既定値）で渡されます。その端数、ほかの処理、{{ごみ集め|ガベージコレクション（GC）。使い終わったメモリーを言語の実行環境が自動で回収する処理}}、通信やディスクの待ちは計算に入りません。
- 測ったのは cgroup v1 だけです。v2 と Kubernetes の上では測っていません。

## まとめ

- 応答が遅いコンテナの `cpu.stat` を、少し間を空けて 2 回見てください。`nr_throttled` が増えていれば、上のツールに今の設定を入れて、上限が原因になりそうな大きさかを確かめられます。
- 設定を変える前に、同時に来る件数の分も入れて比べておくと安心です。
- GPU をコンテナで分け合う話は[Kubernetes 1.38 DRAのGPU分割 実GPUなしで割り当てを実測](/articles/kubernetes-1-38-dra-partitionable-devices)に書いています。

## 参考リンク

- [CFS Bandwidth Control（周期、配分、v1 の cpu.stat）](https://docs.kernel.org/scheduler/sched-bwc.html)
- [Control Group v2（v2 の cpu.stat）](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [Kubernetes: Resource Management for Pods and Containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Kubernetes: About cgroup v2（版の見分け方と v1 の非推奨）](https://kubernetes.io/docs/concepts/architecture/cgroups/)
- [iximiuz Labs: CPU throttling: the latency tax nobody sees（実習）](https://labs.iximiuz.com/courses/kubelings-dbd840c8/module-02/incident-cpu-throttling)

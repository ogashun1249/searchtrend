---
type: explore
series: mini-tools
title: "Container CPU limit latency calculator: how many ms slower?"
slug: container-cpu-limit-latency-calculator
date: 2026-12-31
description: Calculate how many milliseconds a container CPU limit delays one request from threads and work. With our measurements, misses and how to read cpu.stat.
keyword: container CPU limit latency
tags: [kubernetes, containers, cgroup, calculator]
stack: [Linux 6.18, cgroup v1, C, Python 3, JavaScript]
sources:
  - https://docs.kernel.org/scheduler/sched-bwc.html
  - https://docs.kernel.org/admin-guide/cgroup-v2.html
  - https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/
  - https://kubernetes.io/docs/concepts/architecture/cgroups/
  - https://labs.iximiuz.com/courses/kubelings-dbd840c8/module-02/incident-cpu-throttling
source_sha: 80d23459cbfa
---

![Calculate the estimated response time of one request and its waiting time from the CPU limit, threads and amount of work](widget:calculator)

Average CPU usage is low, yet responses are slow. In a container with a CPU limit, both can be true.

For example, if one request per second needs 200 ms of computation, average usage against a limit of 1 CPU is 20%. Still, if 4 {{threads|Flows of processing that advance at the same time within a program. With several, they can run side by side on separate CPU cores}} compute it all at once, they can use up the quota in the first 25 ms and then spend the next 75 ms stopped.

## How the calculation works

A Linux CPU limit is a mechanism that hands out usable CPU time every fixed period. The default period is 100 ms, and threads that use up the quota cannot run until the next period. Kubernetes CPU limits are also enforced by this {{throttling|The kernel temporarily stopping the processing of a container that has reached its limit}}.

```text
Quota per period         = limit × period                      e.g. 1 × 100 = 100 ms
Time until used up       = quota ÷ threads                     e.g. 100 ÷ 4 = 25 ms
Stopped time each time   = period − time until used up         e.g. 100 − 25 = 75 ms
Number of quotas needed  = work ÷ quota (round up)             e.g. 200 ÷ 100 = 2
Fast case = work ÷ threads + (number − 2) × stopped time       e.g. 50 ms
Slow case = work ÷ threads + (number − 1) × stopped time       e.g. 125 ms
```

The gap arises because each request starts at a different point within a period. If the moment the quota runs out falls exactly on a period boundary, the next quota arrives without waiting.

Nothing stops when the number of threads is at or below the limit, or when the work fits into one quota. In both cases, "work ÷ threads" is the answer as is.

The idea of dividing work by quota also appears in [an iximiuz Labs exercise](https://labs.iximiuz.com/courses/kubelings-dbd840c8/module-02/incident-cpu-throttling), which includes an example where running in parallel uses up the quota sooner. What the tool above adds is the range caused by the starting position, and the ability to try your own numbers.

## In our tests, nearly 20% exceeded the estimate with 4 threads

On a 4-core Linux 6.18 machine, we set limits with {{cgroup|A Linux mechanism that groups processes and manages how much CPU and memory they can use. Container limits are implemented with it}} v1 and ran a C program that keeps the CPU busy. The period is 100 ms in rows that do not state it. "Exceeded" in the table counts runs more than 5 ms slower than the estimated slow case.

| Limit, threads, work | Calculated (ms) | Measured (ms) | Exceeded |
|---|---|---|---|
| 1, 1, 200 ms | 200 | 200–220 | 3 / 100 |
| 1, 2, 200 ms | 100–150 | 101–200 | 14 / 100 |
| 1, 4, 200 ms | 50–125 | 50–199 | 19 / 100 |
| 1, 4, 150 ms | 38–113 | 38–118 | 1 / 50 |
| 1, 4, 195 ms | 49–124 | 55–127 | 0 / 50 |
| 2, 4, 500 ms | 175–225 | 172–226 | 0 / 50 |
| 0.5, 4, 100 ms | 25–113 | 28–194 | 14 / 50 |
| 1, 4, 200 ms (20 ms period) | 170–185 | 167–199 | 7 / 50 |

Misses stand out where the work is exactly a whole number of quotas. The row with a 20 ms period is 10 quotas, and the 3 rows that exceeded 14 times or more are 2 quotas. This is probably because the work spilled over slightly and waited one more period. All 19 runs that exceeded at limit 1, 4 threads, 200 ms with a 100 ms period had been stopped twice. When we shifted the work to 150 ms or 195 ms, the misses almost disappeared. In 6 conditions not in the table (2 or 4 threads, 150 to 205 ms, 50 runs each), only 0 to 1 runs exceeded.

So when the work is a whole multiple of the quota, or slightly short of one, the tool also shows the time in case it spills over. "Slightly" means within 4% of one period's quota, a threshold we chose ourselves. The 3 runs with 1 thread had zero throttling, and time taken by the CPU outside the virtual machine was recorded.

### Slower still when requests arrive together

We started several 200 ms jobs with 1 thread each at the same time and measured the time until all finished, 100 times for each count.

| Simultaneous requests | Calculated (ms) | Measured (ms) | Exceeded |
|---|---|---|---|
| 1 | 200 | 200–209 | 1 / 100 |
| 2 | 300–350 | 298–398 | 13 / 100 |
| 3 | 467–533 | 469–604 | 29 / 100 |

There is only one quota for the whole container, so requests share it. The calculated values in the table come from entering both the work and the threads multiplied by the number of requests into the tool. Here too the total is a whole multiple of the quota, so many runs exceeded it.

## Check whether you are really being throttled

You can check whether the calculation fits with the container's `cpu.stat`. Item names and units differ between versions.

| What to look at | cgroup v2 | cgroup v1 |
|---|---|---|
| File | `/sys/fs/cgroup/cpu.stat` | `/sys/fs/cgroup/cpu/cpu.stat` |
| Number of periods | `nr_periods` | `nr_periods` |
| Times throttled | `nr_throttled` | `nr_throttled` |
| Time throttled | `throttled_usec` (microseconds) | `throttled_time` (nanoseconds) |

The exercise mentioned earlier says that nodes in current kind, EKS and GKE are on v2. Kubernetes deprecated v1 in v1.35. If `stat -fc %T /sys/fs/cgroup/` says `cgroup2fs`, it is v2; `tmpfs` means v1.

The following is our output on v1 (limit 1, 4 threads, 200 ms, 100 runs). The v2 column is based on the documentation, and we have no output of our own for it.

```text
nr_periods 330
nr_throttled 132
throttled_time 19459290294
```

It was throttled in 132 of 330 periods, or 40%. The time is about 19.5 seconds, but the 100 responses totaled about 11 seconds. It appears that time stopped simultaneously on multiple cores is added up, so you cannot read this value as response delay.

## What to do about the limit

| Choice | What improves | Trade-off |
|---|---|---|
| Raise or remove the limit | Less waiting time | It can use more than it requested when there is spare capacity, so it more easily competes for CPU with other work on the same node |
| Keep the limit | Usage is fixed and easy to estimate | Work that briefly runs in parallel waits even when the average is low |
| Reduce the number of threads | Less variation in response time | A single request gets slower. In the example, 50–125 ms becomes 200 ms |

Which fits depends on whether you can accept the slow-case value and what else runs on the same node.

## Assumptions and limits

- It assumes the number of threads does not exceed the free cores on the node and the work is split evenly.
- The quota is handed to each core in units of 5 ms (default). Those fractions, other processing, {{garbage collection|GC. The process by which a language runtime automatically reclaims memory that is no longer used}}, and waits for network or disk are not included in the calculation.
- We measured cgroup v1 only. We did not measure v2 or on Kubernetes.

## Summary

- For a slow container, look at `cpu.stat` twice with a short interval. If `nr_throttled` has increased, enter your current settings into the tool above to check whether the limit is large enough a factor to be the cause.
- Before changing settings, it is safer to compare with the number of simultaneous requests included too.
- For sharing a GPU between containers, see [Kubernetes 1.38 DRA GPU partitioning: measured without a real GPU](/articles/kubernetes-1-38-dra-partitionable-devices).

## References

- [CFS Bandwidth Control (period, quota, v1 cpu.stat)](https://docs.kernel.org/scheduler/sched-bwc.html)
- [Control Group v2 (v2 cpu.stat)](https://docs.kernel.org/admin-guide/cgroup-v2.html)
- [Kubernetes: Resource Management for Pods and Containers](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/)
- [Kubernetes: About cgroup v2 (telling versions apart and v1 deprecation)](https://kubernetes.io/docs/concepts/architecture/cgroups/)
- [iximiuz Labs: CPU throttling: the latency tax nobody sees (exercise)](https://labs.iximiuz.com/courses/kubelings-dbd840c8/module-02/incident-cpu-throttling)

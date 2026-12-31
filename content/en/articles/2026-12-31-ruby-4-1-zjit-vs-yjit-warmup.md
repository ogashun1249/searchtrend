---
title: "ZJIT vs YJIT on Ruby 4.1: no clear difference in 3 workloads"
keyword: ZJIT vs YJIT
slug: ruby-4-1-zjit-vs-yjit-warmup
date: 2026-12-31
level: Beginner
description: ZJIT vs YJIT measured on Ruby 4.1.0 with three small workloads. Total time showed no clear difference, and both beat running without a JIT. Script included.
category: devtools
tags: [ruby, zjit, yjit, benchmarking]
stack: [Ruby 4.1.0, ZJIT, YJIT, Liquid 5.14.1, Ubuntu 24.04]
sources:
  - https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/
  - https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/
  - https://speakerdeck.com/nao_072/20261030-lt
verify_dir: runs/2026-12-31/verify/ruby-4-1-zjit-vs-yjit-warmup
source_sha: ee605182f4b7
---

> **Key points**
> - In Ruby 4.1, {{ZJIT|A new JIT introduced in Ruby 4.0, developed as the next generation of YJIT}}, which speeds up a program while it runs, is now ready for production use.
> - On three small workloads on our machine, both ZJIT and the existing {{YJIT|The JIT that Ruby has long used in production. Enable it by passing --yjit at startup}} finished sooner than running without them. **ZJIT and YJIT showed "no difference" in all three workloads**.
> - If you have Ruby programs that repeat the same work many times, such as aggregation or template rendering, you can compare the two by changing one startup argument.

## Overview: why Ruby 4.1 calls for a ZJIT vs YJIT comparison

Ruby 4.1.0 was released on December 25, 2026, and there are now more cases where you need to compare ZJIT and YJIT and pick one. The [official announcement](https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/) encourages YJIT users to try ZJIT too and use whichever is faster for their application.

In the official measurements as of December 22, ZJIT was faster than YJIT in 30 of 49 benchmarks, excluding small microbenchmarks, but about 3% slower on average across 16 benchmarks closer to real applications. These are not our measurements, and the workloads and conditions differ from ours.

Both are {{JIT|Short for Just-in-Time. A technique that speeds up a program by converting frequently used parts into machine code while it runs}} compilers. Their weak point is the length of {{warmup|The preparation period until the JIT has found and converted the frequently used parts and reaches its full speed}}.

According to [an article by Shopify's development team](https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/), in the company's app that serves storefront pages, warmup took 35 to 45 minutes with ZJIT and 5 to 10 minutes with YJIT. Once warmed up, their speed was roughly on par.

In Japanese, there is an earlier [slide deck comparing warmup with no JIT, YJIT and ZJIT as of Ruby 4.0](https://speakerdeck.com/nao_072/20261030-lt). We used 4.1.0 and measured where the total time from the start crosses over.

## How it works: conversion takes time before things get faster

![How Ruby code first runs one instruction at a time, then gets faster once ZJIT converts frequently called parts into machine code](fig:how-it-works)

Ruby normally turns your code into internal instructions and runs them with an {{interpreter|A mechanism that reads a program's instructions one by one and executes them on the spot}}. When a JIT is enabled, the parts that are called many times are converted into {{machine code|A sequence of instructions the CPU can read and execute directly, produced by converting code written by people}}.

According to `ruby --help`, ZJIT by default starts converting after 30 calls. Conversion also takes time, so it can lose to no JIT at the beginning.

ZJIT in 4.1 can now inline small methods and the {{block|A chunk of processing passed to a method. In loops such as each, it describes what to do for each item}} passed to them into the caller. The official announcement gives the example of merging `each` and its block into a single loop.

If you start `ruby` with no options, the JIT is disabled. In the 4.1.0 build on our machine, `--jit` means the same as `--yjit`, so write `--zjit` to use ZJIT.

## Hands-on: measuring cumulative time on three workloads

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS | Ubuntu 24.04.5 LTS (virtual machine, x86_64) |
| CPU / memory | Intel Xeon 2.30GHz, 4 cores / 15GiB |
| Ruby | 4.1.0 (built from the official source) |
| Build tools | gcc 13.3.0, {{Rust|A programming language focused on safety and speed. Used to build Ruby including ZJIT}} 1.100.1 (ZJIT requires 1.85.0 or later), libssl-dev, libyaml-dev, zlib1g-dev |
| Additional library | {{Liquid|A Ruby library for filling data into templates such as HTML}} 5.14.1 |

### Steps

1. Create a working directory and move into it. Everything from here starts at `~/jittry`.

```bash
mkdir -p ~/jittry && cd ~/jittry
```

2. Download the official source.

```bash
curl -fLO https://cache.ruby-lang.org/pub/ruby/4.1/ruby-4.1.0.tar.gz
```

3. Check it against the {{SHA-256|A 256-bit value computed from a file's contents. If it matches the official value, you know it is the same file}} value in the official announcement. Continue if it prints `OK`.

```bash
echo "26d71377347b7d8c608b562684ebdcd052737586da1b0891c4766ec65a6be2d3  ruby-4.1.0.tar.gz" | sha256sum -c
```

4. Extract it and move inside.

```bash
tar xzf ruby-4.1.0.tar.gz && cd ruby-4.1.0
```

5. Configure the build (run in `~/jittry/ruby-4.1.0`). In the summary at the end, check that `YJIT support` and `ZJIT support` are `yes`. If ZJIT is not `yes`, check with `rustc --version` that Rust is 1.85.0 or later, fix that and start over.

```bash
./configure --prefix=$HOME/jittry/ruby --disable-install-doc
```

6. Build and install. On our machine it took 3 minutes 11 seconds from configuration to finish.

```bash
make -j4 && make install
```

7. Go back to `~/jittry` and install Liquid.

```bash
cd ~/jittry && ./ruby/bin/gem install liquid -v 5.14.1 --no-document
```

8. Save the measurement script. It measures no JIT, YJIT and ZJIT, starting a fresh process each time while rotating the order. We ran it with Japanese output labels, which are left as they are.

```{ .ruby title="~/jittry/race.rb" }
# Usage: ruby race.rb work_fib.rb [rounds=10] [raw-data-output.jsonl]
# A work file defines COUNT (number of runs) and WORK (one run of the workload)
require "json"
JITS = { "none" => ["--disable-jit"], "yjit" => ["--yjit"], "zjit" => ["--zjit"] }

if ARGV[0] == "--child"
  require File.expand_path(ARGV[1])
  now = -> { Process.clock_gettime(Process::CLOCK_MONOTONIC, :microsecond) }
  cum = Array.new(COUNT, 0)
  last = nil
  start = now.call
  COUNT.times { |i| last = WORK.call; cum[i] = now.call - start }
  rss = File.read("/proc/self/status")[/VmHWM:\s+(\d+)/, 1].to_i if File.exist?("/proc/self/status")
  puts JSON.generate(ruby: RUBY_DESCRIPTION, result: last.to_s.sum, peak_kb: rss, cum_us: cum)
  exit
end

def med(a) = a.sort.then { |s| (s[(s.size - 1) / 2] + s[s.size / 2]) / 2.0 }

# First run where ZJIT's cumulative time drops below the other's and stays there (nil if none)
def crossover(other, zjit)
  behind = zjit.each_index.select { |i| zjit[i] >= other[i] }.last
  return 0 if behind.nil?
  behind + 1 < zjit.size ? behind + 1 : nil
end

work, rounds, save = ARGV[0], (ARGV[1] || 10).to_i, ARGV[2]
runs = Hash.new { |h, k| h[k] = [] }
rounds.times do |r|
  JITS.keys.permutation.to_a[r % 6].each do |jit| # rotate the order every round
    out = IO.popen([RbConfig.ruby, *JITS[jit], __FILE__, "--child", work], &:read)
    abort "#{jit} failed" unless $?.success?
    runs[jit] << JSON.parse(out)
    File.write(save, JSON.generate(work:, round: r + 1, jit:, **runs[jit].last) + "\n", mode: "a") if save
  end
end
abort "結果が一致しない" unless runs.values.flatten.map { |x| x["result"] }.uniq.size == 1

total = runs.transform_values { |rs| rs.map { |x| x["cum_us"].last / 1e6 } }
puts "== #{work} =="
total.each do |jit, t|
  printf("%-4s 累積 %.3f 秒 (%.3f-%.3f)  最大メモリ %.1f MB\n", jit, med(t), *t.minmax,
         med(runs[jit].map { |x| x["peak_kb"].to_i }) / 1024)
end
%w[none yjit].each do |o|
  hits = runs[o].zip(runs["zjit"]).map { |a, z| (i = crossover(a["cum_us"], z["cum_us"])) && [i + 1, z["cum_us"][i] / 1e6] }
  got = hits.compact
  a, z = total[o].minmax, total["zjit"].minmax
  verdict = a[0] <= z[1] && z[0] <= a[1] ? "差なし(幅が重なる)" : (z[1] < a[0] ? "ZJIT が短い" : "#{o} が短い")
  printf("%s→zjit: 最後の累積は %s。入れ替わり %d/%d 回", o, verdict, got.size, hits.size)
  printf("、%g 回目 (%d-%d)、%.4f 秒 (%.4f-%.4f)", med(got.map(&:first)), *got.map(&:first).minmax,
         med(got.map(&:last)), *got.map(&:last).minmax) if got.any?
  puts
end
```

9. Save three workloads. The first is a computation that calls itself repeatedly.

```{ .ruby title="~/jittry/work_fib.rb" }
def fib(n) = n < 2 ? n : fib(n - 1) + fib(n - 2)
COUNT = 2_000
WORK = -> { fib(20) }
```

The second processes an array using many blocks.

```{ .ruby title="~/jittry/work_blocks.rb" }
NUMS = (1..5_000).to_a
COUNT = 1_000
WORK = -> {
  NUMS.map { |x| x * 3 }.select { |x| x.even? }
      .each_with_index.map { |x, i| x + i }
      .reduce(0) { |a, x| a + x % 7 }
}
```

The third turns a 200-row table into HTML.

```{ .ruby title="~/jittry/work_liquid.rb" }
require "liquid"
ROWS = Array.new(200) { |i| { "id" => i, "name" => "item#{i}", "price" => i * 10 } }
# [[ ]] is replaced with Liquid's double curly braces when loaded
TEMPLATE = Liquid::Template.parse(<<~HTML.gsub("[[", "{" * 2).gsub("]]", "}" * 2))
  <table>{% for r in rows %}<tr class="{% cycle 'odd', 'even' %}"><td>[[ r.id ]]</td>
  <td>[[ r.name | upcase | escape ]]</td><td>{% if r.price > 1000 %}<b>[[ r.price ]]</b>{% else %}[[ r.price ]]{% endif %}</td></tr>{% endfor %}</table>
HTML
COUNT = 2_000
WORK = -> { TEMPLATE.render("rows" => ROWS) }
```

10. Run it in `~/jittry`. Run the other two the same way by changing the file name.

```bash
./ruby/bin/ruby race.rb work_fib.rb
```

### Results

This is the output for `work_fib.rb`.

```text
== work_fib.rb ==
none 累積 0.979 秒 (0.888-1.101)  最大メモリ 13.7 MB
yjit 累積 0.145 秒 (0.121-0.225)  最大メモリ 14.2 MB
zjit 累積 0.150 秒 (0.127-0.193)  最大メモリ 14.9 MB
none→zjit: 最後の累積は ZJIT が短い。入れ替わり 10/10 回、2 回目 (2-5)、0.0008 秒 (0.0006-0.0020)
yjit→zjit: 最後の累積は 差なし(幅が重なる)。入れ替わり 6/10 回、46.5 回目 (1-1717)、0.0059 秒 (0.0005-0.1116)
```

In the labels, `累積` (`秒`) is cumulative time in seconds, `最大メモリ` is peak memory, `差なし(幅が重なる)` means no difference (ranges overlap), `ZJIT が短い` means ZJIT is shorter, and `入れ替わり` with `回目` is the number of sets with a crossover and the run where it happened.

Cumulative time was measured from just before the first run of the workload. It does not include Ruby's startup, library loading or data preparation.

The figures below are the {{median|The value in the middle when measurements are sorted from smallest to largest. It is less affected by extreme values}} of 10 rounds, with the minimum to maximum in parentheses. When these ranges overlapped, we called it "no difference".

#### Cumulative time to the end

| Workload | No JIT | YJIT | ZJIT |
|---|---|---|---|
| fib(20), 2,000 times | 0.979 s (0.888–1.101) | 0.145 s (0.121–0.225) | 0.150 s (0.127–0.193) |
| Blocks, 1,000 times | 0.625 s (0.535–0.913) | 0.344 s (0.298–0.450) | 0.323 s (0.282–0.506) |
| Liquid, 2,000 times | 5.019 s (4.201–5.727) | 1.394 s (1.205–1.734) | 1.339 s (1.193–1.668) |

In exchange, peak memory was slightly higher than without a JIT. The difference in medians was about 0.5 to 2 MB for fib and Liquid, and about 6 to 9 MB for blocks.

#### Run number and seconds at the crossover

This is the first run at which ZJIT's cumulative time dropped below the other's and was never overtaken again. One set is one measurement of each of the three configurations, and we compared 10 sets.

| Workload | No JIT to ZJIT | YJIT to ZJIT | What to pick (results in this environment) |
|---|---|---|---|
| fib | Run 2 (2–5), 0.0008 s (0.0006–0.0020). 10/10 sets | No difference (crossover in 6/10 sets) | Enable a JIT. Nothing decides between YJIT and ZJIT |
| Blocks | Run 38 (2–266), 0.020 s (0.002–0.147). 10/10 sets | No difference (7/10 sets) | Same as above |
| Liquid | Run 14.5 (8–55), 0.031 s (0.026–0.124). 10/10 sets | No difference (8/10 sets) | Same as above |

No JIT and ZJIT crossed over in every set in a second batch of measurements too. The medians were almost the same: run 2, run 36 and run 14.5.

The crossover between YJIT and ZJIT, on the other hand, was not stable. The median for fib was run 46.5 in the first batch and run 663 in the second.

Even when comparing a JIT with itself, a "crossover" appeared in 3 to 6 of 10 sets. This run number cannot be used as a criterion for choosing a JIT.

#### A case where no JIT is shorter for a single run

![Cumulative time of the Liquid workload up to run 1, 10, 100 and 2,000 with no JIT, YJIT and ZJIT](fig:liquid-warmup)

Up to the first run, it was 2.3 ms with no JIT, 12.7 ms with YJIT and 20.3 ms with ZJIT. **If you render only once and exit, no JIT was shorter** (excluding startup time).

Up to run 100, it was 239, 95 and 120 ms, so the JIT versions are shorter. YJIT and ZJIT show "no difference" here too.

#### Limits of these results

- This is a shared virtual machine, so the variation is fairly large. "No difference" is not proof that the difference is zero.
- The seconds at the crossover depend on the workload and environment. They do not apply to Shopify's app, where warmup took minutes.
- The earlier slide deck used a different version, machine and workload. The difference in results cannot be called an improvement in 4.1.

## Summary

- If your program repeats the same work, comparing with and without a JIT first will likely make the difference easier to see.
- If YJIT is not causing you trouble, our three workloads gave no reason to switch in a hurry.
- Next, write a file with the run count in `COUNT` and your own workload in `WORK`, and pass it to `race.rb`. Keeping at least the default 10 rounds makes you less likely to be misled by chance differences.

### Where to apply it

| Change | Products and operations it helps | Output checked on our machine |
|---|---|---|
| Start with `--zjit` | Aggregation and conversion with many repetitions | Yes (three small workloads) |
| Compare `--yjit` and `--zjit` | Jobs that generate emails or HTML in bulk | Yes (Liquid table only) |
| Enable ZJIT partway through startup | {{Rails|A standard set of components that serves as the base for building web services in Ruby}} apps | No (from the official announcement only) |

For Rails, the official announcement recommends setting `config.yjit = false` and calling `RubyVM::ZJIT.enable` in a configuration file read at startup (an initializer). This reduces the conversion of code used only at startup. We did not measure Rails.

As a seed for a small tool, you could run `race.rb` automatically on each code change and get notified when it is time to choose a JIT again (untested).

[bun compile in Bun 1.5](/articles/bun-1-5-compile-aot-benchmark), which finishes conversion before execution, does it at the opposite time. With ZJIT, the next generation after YJIT, there is now one more option for speeding up Ruby without rewriting code.

## References

- [Ruby 4.1.0 Released (official announcement)](https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/)
- [Is ZJIT as Fast as YJIT Yet? (Rails at Scale)](https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/)
- [Earlier slide deck comparing JITs on Ruby 4.0 (Speaker Deck, Japanese)](https://speakerdeck.com/nao_072/20261030-lt)

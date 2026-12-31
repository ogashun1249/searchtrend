---
title: "ZJIT vs YJIT: Ruby 4.1 speed-up features measured on 3 workloads"
keyword: ZJIT vs YJIT
slug: ruby-4-1-zjit-vs-yjit-warmup
date: 2026-12-31
level: Beginner
description: "ZJIT vs YJIT on Ruby 4.1.0: no difference on three small workloads, and both beat no JIT. Learn how they work and how to measure your own code."
category: devtools
tags: [ruby, zjit, yjit, benchmarking]
stack: [Ruby 4.1.0, ZJIT, YJIT, Liquid 5.14.1, Ubuntu 24.04]
sources:
  - https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/
  - https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/
  - https://speakerdeck.com/nao_072/20261030-lt
verify_dir: runs/2026-12-31/verify/ruby-4-1-zjit-vs-yjit-warmup
source_sha: 8870a67f7aa3
---

> **Key points**
> - In version 4.1 of the Ruby programming language, a new speed-up feature called {{ZJIT|A new JIT introduced in Ruby 4.0, developed as the next generation of YJIT}} is now ready for production use.
> - On three workloads on our machine, both ZJIT and the existing {{YJIT|The JIT that Ruby has long used in production. You enable it by passing --yjit at startup}} finished sooner than running without them. **Between ZJIT and YJIT, all three showed "no difference"**.
> - If you have a Ruby program that repeats the same work, you can compare them by changing one startup option.

## Overview: why Ruby 4.1 calls for a ZJIT vs YJIT comparison

Ruby is a programming language used to build web services, among other things. Ruby 4.1.0 was released on December 25, 2026, and there are now more situations where you compare ZJIT and YJIT and choose between them.

### Why can Ruby be slow?

The CPU, the part of a computer that does the calculating, cannot read the Ruby code people write. Ruby turns the code into small instructions and reads them one by one as it runs them. When a program passes through the same place many times, that overhead adds up.

So the frequently used parts are converted into a form the CPU can read directly. This is called {{JIT|Short for Just-in-Time. A technique that speeds up a program by converting frequently used parts into machine code while it runs}} compilation.

Think of a recipe in a foreign language. Ordinary Ruby is a cook who translates it line by line every time. A JIT writes down the translation of dishes that are cooked often. Writing it down takes time, but from then on you can cook without translating.

Unlike in the analogy, the conversion is not done for a whole dish at once. It is done for each part that is called often.

### How YJIT and ZJIT are related

Both are JITs that come with Ruby. YJIT has been used in production for some time, and ZJIT is its next generation. The [official announcement](https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/) encourages YJIT users to try ZJIT too and use whichever is faster.

However, on 16 performance tests close to real applications, ZJIT was about 3% slower on average on one date (December 22, official announcement) and about 2% faster on another (the 25th, [developers' article](https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/)).

## How it works: conversion takes time before things get faster

![How Ruby code runs one instruction at a time, and ZJIT turns frequently called parts into machine code](fig:how-it-works)

Without a JIT, everything stays on the upper path in the figure. An {{interpreter|A mechanism that reads a program's instructions one by one and executes them on the spot}} runs the instructions one at a time.

With a JIT, code also starts on the upper path. Only the parts called many times move to the lower path, where they become {{machine code|A sequence of instructions the CPU can read and execute directly, produced by converting code written by people}}. According to `ruby --help`, ZJIT by default starts converting after 30 calls.

### Warmup: the preparation before full speed

Conversion takes time too, so a JIT can lose at the start. The period until conversion has progressed and full speed is reached is called "warmup".

In the developers' article, for Shopify's app that serves storefront pages, warmup took 35 to 45 minutes with ZJIT and 5 to 10 minutes with YJIT.

### Cumulative time: compare the total from the start

Cumulative time is the total from the start of the first run to the end of a given run. The numbers below are made up for explanation.

| Method | Cumulative to run 3 | Cumulative to run 10 |
|---|---|---|
| No preparation. 5 s every run | 15 s | 50 s |
| With preparation. 20 s first, then 1 s | 22 s | 29 s |

For the speed of one run, "1 s" wins. But if the job ends after three runs, the method with no preparation finishes first. That is why we compared cumulative time.

## Hands-on: measuring cumulative time on three workloads

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS | Ubuntu 24.04.5 LTS (x86_64) |
| CPU / memory | Intel Xeon 2.30GHz, 4 cores / 15GiB |
| Ruby | 4.1.0 (built from the official source) |
| gcc | 13.3.0. A tool that turns C code into a runnable form |
| {{Rust|A programming language focused on safety and speed. Used to build Ruby including ZJIT}} | 1.100.1. Including ZJIT requires 1.85.0 or later |
| libssl-dev, libyaml-dev, zlib1g-dev | Components for, in order, encrypted communication, reading and writing YAML (a format used for configuration files and more), and compression |
| Additional library | {{Liquid|A Ruby library for filling data into templates such as HTML}} 5.14.1 |

Assembling source (the original code) into a runnable form is called a build. The three rows starting with gcc are the tools for that.

### Steps

1. Install the build tools. Type this in a terminal (a screen where you enter commands as text). `sudo` means run as an administrator. It succeeded if it finishes without any line starting with `E:`.

```bash
sudo apt-get update && sudo apt-get install -y build-essential curl libssl-dev libyaml-dev zlib1g-dev
```

gcc is included in `build-essential`. We ran this as an administrator without `sudo`. We have not checked it on a clean Ubuntu install.

Install Rust by following [the official installation page](https://www.rust-lang.org/tools/install). The default Rust on Ubuntu 24.04 is 1.75, which is too old for ZJIT. After installing, reopen the terminal. It succeeded if `rustc --version` shows 1.85.0 or later.

2. Create a working folder (directory) for the files and move into it. It succeeded if nothing is printed.

```bash
mkdir -p ~/jittry && cd ~/jittry
```

3. In `~/jittry`, download the Ruby 4.1.0 source. It succeeded if you have `ruby-4.1.0.tar.gz`.

```bash
curl -fLO https://cache.ruby-lang.org/pub/ruby/4.1/ruby-4.1.0.tar.gz
```

4. To make sure it is the right file, check it against the {{SHA-256|A 256-bit value computed from a file's contents. If it matches the official value, you know it is the same file}} value in the official announcement. It succeeded if it prints `OK`. If not, go back to step 3.

```bash
echo "26d71377347b7d8c608b562684ebdcd052737586da1b0891c4766ec65a6be2d3  ruby-4.1.0.tar.gz" | sha256sum -c
```

5. Unpack the compressed file and move inside. It succeeded if nothing is printed.

```bash
tar xzf ruby-4.1.0.tar.gz && cd ruby-4.1.0
```

6. In `~/jittry/ruby-4.1.0`, configure the build. `--prefix` sets where to install. It succeeded if `YJIT support` and `ZJIT support` show `yes` at the end. If not, check Rust from step 1. If it is missing or old, install it again and rerun the configuration.

```bash
./configure --prefix=$HOME/jittry/ruby --disable-install-doc
```

7. Build and install in the same place. On our machine it took 3 minutes 11 seconds including configuration. It succeeded if `ruby` appears in `~/jittry/ruby/bin`.

```bash
make -j4 && make install
```

8. Go back to `~/jittry` and install Liquid, used by one of the workloads. It succeeded if it prints `Successfully installed liquid-5.14.1`.

```bash
cd ~/jittry && ./ruby/bin/gem install liquid -v 5.14.1 --no-document
```

9. Save the measurement program as `~/jittry/race.rb`. It does four things.

- Starts a fresh Ruby for each of no JIT, YJIT and ZJIT
- Repeats the same work and records the cumulative time after each run
- Measures 10 times while changing the order, and reports the middle value and the range
- Looks for the run where ZJIT overtakes the others

The `JITS` line defines how each one is started, and the `COUNT.times` line records cumulative time. The program prints its labels in Japanese, and they are left as they are.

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

10. Save three workloads of different kinds in `~/jittry`. `COUNT` is the number of repetitions and `WORK` is one run of the work.

The first is a calculation that calls itself many times.

```{ .ruby title="~/jittry/work_fib.rb" }
def fib(n) = n < 2 ? n : fib(n - 1) + fib(n - 2)
COUNT = 2_000
WORK = -> { fib(20) }
```

The second converts, filters and sums 5,000 numbers. The `{ |x| ... }` part is called a {{block|A chunk of processing passed to a method. In loops such as each, it describes what to do for each item}}.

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

11. Run the measurement in `~/jittry`. It succeeded if you see output like the one under Results. For the other two, change the file name.

```bash
./ruby/bin/ruby race.rb work_fib.rb
```

### Results

This is the output for `work_fib.rb`. `none` means no JIT. First, look at the `累積` (cumulative) values in the top three lines.

```text
== work_fib.rb ==
none 累積 0.979 秒 (0.888-1.101)  最大メモリ 13.7 MB
yjit 累積 0.145 秒 (0.121-0.225)  最大メモリ 14.2 MB
zjit 累積 0.150 秒 (0.127-0.193)  最大メモリ 14.9 MB
none→zjit: 最後の累積は ZJIT が短い。入れ替わり 10/10 回、2 回目 (2-5)、0.0008 秒 (0.0006-0.0020)
yjit→zjit: 最後の累積は 差なし(幅が重なる)。入れ替わり 6/10 回、46.5 回目 (1-1717)、0.0059 秒 (0.0005-0.1116)
```

In these labels, `累積` is cumulative time, `秒` is seconds, `最大メモリ` is peak memory, `差なし(幅が重なる)` means no difference (ranges overlap), `ZJIT が短い` means ZJIT is shorter, `入れ替わり` is the number of sets in which ZJIT overtook the other, and `回目` marks the run where it did.

Time is measured from just before the first run of the work. It does not include starting Ruby or preparation.

#### Cumulative time to the end

Times vary a little with each measurement, so we measured 10 times and took the {{median|The value in the middle when measurements are sorted from smallest to largest. It is less affected by extreme values}}. The parentheses show minimum to maximum.

If the ranges overlap, the ranking could change, so we call it "no difference". Read the table across.

| Workload | No JIT | YJIT | ZJIT |
|---|---|---|---|
| fib(20), 2,000 times | 0.979 s (0.888–1.101) | 0.145 s (0.121–0.225) | 0.150 s (0.127–0.193) |
| Blocks, 1,000 times | 0.625 s (0.535–0.913) | 0.344 s (0.298–0.450) | 0.323 s (0.282–0.506) |
| Liquid, 2,000 times | 5.019 s (4.201–5.727) | 1.394 s (1.205–1.734) | 1.339 s (1.193–1.668) |

In short, the effect of a JIT showed up in all three. We cannot say that either YJIT or ZJIT is faster. A second set of measurements led to the same conclusion. The numbers shown, including those in the figure, are from the first set.

#### At which run does ZJIT overtake?

This is the run where ZJIT's cumulative time became shorter than with no JIT and stayed that way. It is the point where the time spent converting has been won back.

The median was run 2 for fib (0.0008 s), run 38 for blocks (0.020 s) and run 14.5 for Liquid (0.031 s). The 14.5 is the average of the two middle values.

Between YJIT and ZJIT, the run is not stable. When we compared two recordings of YJIT with each other, or of ZJIT with each other, an "overtake" appeared in 3 to 6 of 10 pairs. It happens from variation alone, so it cannot be used as a basis for choosing.

#### With Liquid, no JIT is shorter for a single run

![Cumulative time of the Liquid workload compared across no JIT, YJIT and ZJIT](fig:liquid-warmup)

Compare "up to run 1" with "up to run 100". Up to run 1, it was 2.3 ms with no JIT, 12.7 ms with YJIT and 20.3 ms with ZJIT. Up to run 100, it was 239, 95 and 120 ms, so the JIT versions are shorter.

In other words, **if you run the Liquid work only once and exit, no JIT was shorter**. For the first run of fib, the three ranges overlap, so there is "no difference".

We measured on a shared virtual machine, so the variation is fairly large. "No difference" is not proof that the difference is zero, and the number of seconds before overtaking also changes with the workload and environment.

## Summary

- Comparing with and without a JIT first will likely make the difference easy to see.
- If YJIT is not causing you trouble, there seems to be no reason to switch in a hurry.
- Next, make a file with the number of runs in `COUNT` and your own work in `WORK`, and pass it to `race.rb`.

### Where to apply it

If you start `ruby` with no options, the JIT is disabled. Use ZJIT with `ruby --zjit filename`. `--jit` means YJIT.

It looks usable for aggregation with many repetitions, or for generating HTML in bulk (not verified in real work).

We did not measure apps built with {{Rails|A standard set of components that serves as the base for building web services in Ruby}}. The official announcement recommends setting `config.yjit = false` and calling `RubyVM::ZJIT.enable` in a configuration file read at startup.

[bun compile in Bun 1.5](/articles/bun-1-5-compile-aot-benchmark), which converts before execution, does the conversion at the opposite time.

## References

- [Ruby 4.1.0 Released (official announcement)](https://www.ruby-lang.org/en/news/2026/12/25/ruby-4-1-0-released/)
- [Is ZJIT as Fast as YJIT Yet? (Rails at Scale)](https://railsatscale.com/2026-12-22-is-zjit-as-fast-as-yjit-yet/)
- [Earlier slide deck on Ruby 4.0 (Speaker Deck, Japanese)](https://speakerdeck.com/nao_072/20261030-lt)

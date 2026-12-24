---
title: "Bun 1.5 measured: bun compile cuts Express startup to about 1/4"
keyword: Bun 1.5
slug: bun-1-5-compile-aot-benchmark
date: 2026-12-23
level: Beginner
description: With Bun 1.5 bun compile, the same Express API started in about 1/4 the time of Node.js and used half the peak memory. Includes Hono slowdowns and failures.
category: devtools
tags: [bun, node.js, typescript, express, benchmarking]
stack: [Bun 1.5.0, Node.js 26.15.0, Express 5.3.0, Hono 5.0.5, Terser 5.51.4]
sources:
  - https://bun.com/blog/bun-v1.5
  - https://bun.com/docs/compiler/aot
  - https://bun.com/docs/compiler/troubleshooting
  - https://www.publickey1.jp/blog/26/bun_15javascripttypescriptaot.html
verify_dir: runs/2026-12-23/verify/bun-1-5-compile-aot-benchmark
source_sha: 205013f845fc
---

> **Key points**
> - With `bun compile` in {{Bun|Software that runs JavaScript and TypeScript programs. It can also install packages and bundle files}} 1.5, you can now convert a whole JavaScript or {{TypeScript|A language that adds type information, such as "this value is a number", to JavaScript}} program into {{machine code|The sequence of instructions a CPU can read and execute directly. It is made by converting code written by people}} before running it.
> - In our small {{Express|A long-established set of components for building servers with Node.js}} {{API|The point of contact through which programs exchange data}}, startup dropped from 70.9ms on {{Node.js|The standard software for running JavaScript outside the browser, for example on a server}} to **18.0ms (about 1/4)**, and peak memory was about half.
> - It suits commands and servers that are started again and again. Some long-running servers got slower, so measure before you decide.

## Overview: what bun compile in Bun 1.5 is

Bun 1.5 was announced on December 18, 2026. The headline is `bun compile`, an {{AOT|Short for Ahead-of-Time. The conversion to machine code is finished before the program runs}} compiler that converts code to machine code before execution.

The official blog says Claude Code cut CPU and memory use by 40% by switching to AOT (we have not verified this). In Japan, Publickey reported on it on December 21.

Our Express server compiled with the same code we run on Node.js. With {{Hono|A set of components for building servers, known for being small and light}}, the API logic is shared and only the startup part differs between Node.js and Bun. We compiled the Bun version.

The official documentation, however, calls this feature experimental.

## How it works: machine code conversion finishes before the run

![bun compile bundles express.ts and packages, checks types, converts to machine code and produces one executable](fig:how-it-works)

Node.js and earlier Bun use a {{JIT|Short for Just-in-Time. Frequently used parts are converted to machine code while the program runs}}. `bun compile` does this conversion up front and produces a single file that can run right away.

![Startup work and time to first response compared for Node.js, the Bun JIT and bun compile](fig:before-after)

The trade-off is that it handles code poorly when the contents are not known at compile time.

You can test yourself on this difference with the quiz [JIT vs AOT quiz: 5 questions](/explore/jit-aot-quiz).

## Hands-on: compile an Express API with bun compile and measure it

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS | Ubuntu 24.04.5 LTS (running in a virtual machine, a separate computer created by software) |
| CPU / memory | Intel Xeon 2.30GHz, 4 cores / 15GiB |
| Bun | 1.5.0 |
| Node.js | 26.15.0 (the same version as the official measurement) |
| Server components | Express 5.3.0, Hono 5.0.5, @hono/node-server 2.1.13 |

For performance measurements we also used {{autocannon|A tool that sends a large number of requests to a server and measures how many per second it can handle}} 9.0.0. The other test subject is {{Terser|A compression tool that shrinks JavaScript files by removing things such as whitespace}} 5.51.4.

### Steps

Assuming Node.js 26.15.0 is installed, these steps reproduce the Express startup time comparison. All work happens inside the `bun-aot` folder.

1. Create the folder and move into it.

```bash
mkdir bun-aot && cd bun-aot
```

2. Create the settings file for {{npm|The tool that comes with Node.js for installing published components (packages)}}.

```bash
npm init -y
```

3. Install Bun and Express with pinned versions. This step and the next print `npm warn install-scripts`, but we just continued (npm 11.21.3).

```bash
npm i --save-exact bun@1.5.0 express@5.3.0
```

4. Add the type information. `bun compile` checks types before converting.

```bash
npm i -D @types/express@5.0.6 @types/node@26.6.12 @types/bun@1.5.0
```

5. Create the file with the data used in responses.

```{ .ts title="data.ts" }
export type User = { id: number; name: string; tags: string[] };
export const users: User[] = Array.from({ length: 100 }, (_, i) => ({
  id: i,
  name: `user-${i}`,
  tags: ["a", "b", `t${i % 7}`],
}));
export const port = Number(process.env.PORT ?? 3000);
```

6. Create the server itself.

```{ .ts title="express.ts" }
import express from "express";
import { users, port } from "./data";

const app = express();
app.use(express.json());
app.get("/", (_req, res) => {
  res.type("text").send("ok");
});
app.get("/users/:id", (req, res) => {
  const user = users[Number(req.params.id)];
  if (!user) {
    res.status(404).json({ error: "not found" });
    return;
  }
  res.json({ ...user, score: user.name.length * 10 });
});
app.post("/echo", (req, res) => {
  res.json({ received: req.body });
});
app.listen(port, "127.0.0.1");
```

7. Create the script that measures the time from startup to the first response. The labels `中央値`, `最小` and `最大` in its output are Japanese for median, minimum and maximum.

```{ .js title="measure.mjs" }
// Measure time from startup to first response: node measure.mjs <runs> <command> [args...]
import { spawn } from "node:child_process";
import { setTimeout as sleep } from "node:timers/promises";
const [n, cmd, ...args] = process.argv.slice(2);
const url = "http://127.0.0.1:3100/users/7", times = [];
for (let i = 0; i < Number(n); i++) {
  const t = performance.now();
  const p = spawn(cmd, args, { env: { ...process.env, PORT: "3100", NODE_ENV: "production" } });
  for (;;) {
    try { await (await fetch(url, { headers: { connection: "close" } })).text(); break; }
    catch { await sleep(1); }
  }
  times.push(performance.now() - t);
  p.kill("SIGKILL");
  await new Promise((r) => p.once("exit", r));
}
times.sort((a, b) => a - b);
console.log(`中央値 ${times[times.length >> 1].toFixed(1)}ms  最小 ${times[0].toFixed(1)}ms  最大 ${times.at(-1).toFixed(1)}ms`);
```

8. For comparison, {{bundle|To combine your own code and the components it uses into one file}} the Node.js version into a single file.

```bash
npx bun build express.ts --target=node --minify --production --outfile=server.node.mjs
```

9. Convert the same `express.ts` to machine code. Warnings appear about Express components, but the file `server` is created.

```bash
npx bun compile express.ts --outfile=server
```

10. Measure the startup of the Node.js version 21 times.

```bash
node measure.mjs 21 node server.node.mjs
```

```text
中央値 76.5ms  最小 62.4ms  最大 132.2ms
```

11. Measure the compiled version the same number of times.

```bash
node measure.mjs 21 ./server
```

```text
中央値 23.0ms  最小 18.5ms  最大 51.4ms
```

### Results

The table below uses values taken with a measurement script separate from the steps. It lists the {{median|The value exactly in the middle when numbers are sorted from smallest to largest}} of 31 runs for startup and 5 runs for memory and throughput. Values are in the order "Node.js / Bun JIT / `bun compile`". For throughput, the server was pinned to one core and measured with 64 connections.

We could not obtain the official benchmark programs, so the APIs are our own. The official CPU is 2.5GHz and ours is 2.3GHz, so read differences as trends.

| Measured | Official (official blog) | Our values and differences in conditions |
|---|---|---|
| Startup Express (ms) | 112 / 78 / 22 | 70.9 / 57.3 / 18.0<br>Re-run 87.0 / 78.0 / 23.5 |
| Startup Hono (ms) | 104 / 22 / 9 | 66.5 / 11.8 / 6.0<br>Re-run 79.1 / 13.0 / 7.1<br>Node.js uses @hono/node-server, Bun uses Bun.serve (same as official) |
| Startup Terser (ms) | 87 / 54 / 15 | 83.5 / 51.3 / 14.4<br>Ours is the time of `--version`. The official method is not confirmed |
| Peak memory Express (MiB) | 98 / 88 / 53 | 100.6 / 76.4 / 50.9<br>Maximum after applying load |
| Peak memory Hono (MiB) | 173 / 56 / 36 | 97.2 / 42.1 / 28.7<br>Same as above. Startup part differs as in the startup row |
| Warmed-up throughput Express | AOT is 11% slower than JIT in 1-second throughput (CPU time: JIT 4.8 s, AOT 5.1 s) | 31,635 / 45,847 / 51,824 req/s<br>AOT is faster, the opposite of official |
| Warmed-up throughput Hono | CPU time: JIT 3.4 s, AOT 3.7 s (about 9% gap; the official post treats under 10% as noise) | 59,327 / 114,190 / 98,437 req/s<br>AOT is slower |

#### Startup and memory follow the official trend

`bun compile` started fastest in every case. In the re-runs of Express and Hono, the ranking was the same. Still, the median for the same setup moved **about 10 to 40% between the first and second run**, so small differences cannot be read.

Express peak memory was about 49% lower than Node.js and about 33% lower than the Bun JIT.

#### Long-running servers are not necessarily faster

A JIT gets faster as it runs. So we added seven comparisons that measure JIT and AOT back to back after a 20-second warm-up.

- For Express, AOT was 1.31 times JIT and ahead in all 7 runs. For data-sending POST requests it was 1.10 times, ahead in 5 of 7.
- For Hono it was 0.81 times. **AOT was about 19% slower** and came out ahead only once in 7.

We have not isolated why Express came out opposite to the official result. The ratio also varied widely, from 1.09 to 1.79.

#### It also helps command-line tools

Compressing 1,050 lines with Terser took 37.8ms versus 181.8ms on Node.js (median of 15 runs). The compressed output was identical across all three.

#### Files get smaller but are still large

- For a program that only prints "hello world", `bun build --compile`, which bundles the JIT, was 161.1MB and `bun compile` was 70.4MB. Adding `--trim`, which removes Bun and Node.js features the program does not use, brought it down to 19.4MB.
- The Express server was 84.4MB, and 63.8MB remained even with `--trim`. Compiling took about 2 seconds.

#### Code that fails or slows down

- `import()` loads code from another file while the program is running. If it reads a file that was not included at compile time, compilation succeeds but it fails at run time. Adding `--aot-allow-code-from-disk`, which allows loading at run time, made it work.
- Replacing `Array.prototype.push` (the standard feature that adds a value to an array) with your own function causes a run-time error (TypeError).
- A type error such as `const port: number = "3000"` stops compilation. This code ran under `bun run`.
- `eval` and `new Function`, which build code from strings, worked. But a loop over `new Function` whose contents are decided at run time took 204 to 264ms, more than twice the JIT (91 to 93ms).
- You cannot build a macOS file on Linux (compilation stops).

For the first two, only a warning appears at compile time and the file is still produced.

## Summary

- If throughput is the goal, compare against the JIT using warmed-up values.
- For features that trigger compile warnings, run them and confirm they work.
- First run one small command you have through `npx bun compile` and check startup time and errors.

### Where to apply it

The easiest place to adopt it is command-line tools distributed inside a company. The shorter the task, the more the startup difference matters. You can hand over a single file, but you must compile for each recipient's OS.

It may also help with the first-call delay in {{serverless|A way of using the cloud where the provider manages the servers and your program runs only when called}} and with savings in environments billed by memory. A service that cheaply hosts small APIs that are stopped when idle is another possibility (both untested).

Another way to speed things up is to write the processing in another language ([Trying Go support in Next.js 16.5: route.go and real benchmarks](/articles/nextjs-16-5-go-support)). With `bun compile`, you can improve startup and memory while keeping your JavaScript code.

## References

- [Bun 1.5 (official blog)](https://bun.com/blog/bun-v1.5)
- [bun compile AOT (official docs)](https://bun.com/docs/compiler/aot)
- [bun compile troubleshooting (official docs)](https://bun.com/docs/compiler/troubleshooting)
- [Publickey article (Japanese)](https://www.publickey1.jp/blog/26/bun_15javascripttypescriptaot.html)

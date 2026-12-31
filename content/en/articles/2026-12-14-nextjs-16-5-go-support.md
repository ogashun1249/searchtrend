---
title: "Trying Go support in Next.js 16.5: route.go and real benchmarks"
slug: nextjs-16-5-go-support
date: 2026-12-14
level: Beginner
keyword: Next.js 16.5 Go
description: We ran the Go Route Handler in Next.js 16.5 locally: how to write route.go, build time, speed vs TypeScript, and the build failure without Go and its fix.
category: web
tags: [next.js, go, typescript, backend]
stack: [Next.js 16.5.1, Go 1.24.7, Node.js 22, Turbopack, autocannon 9]
updated: 2026-12-15
sources:
  - https://nextjs.org/blog/next-16-5
  - https://nextjs.org/docs/app/api-reference/file-conventions/route-go
  - https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html
verify_dir: runs/2026-W51/verify/nextjs-16-5-go-support
source_sha: 9847d5cfde54
---

> **Key points**
> - In {{Next.js|A React-based framework for web apps. You write pages and server logic in one project}} 16.5, putting a `route.go` file in place lets you write an API (an endpoint that returns data) in {{Go|A programming language from Google. It compiles into a single executable}}.
> - In a quick local test, the Go version handled about 3.3 to 3.7 times as many requests as the {{TypeScript|JavaScript with type information added. The standard way to write Next.js}} version.
> - A {{build|Turning source code into a form that can run as-is}} needs Go, and without it the build crashes with a panic.
> - It is ready for side projects and experiments, not production.

## Overview: write Next.js server logic in Go

Next.js 16.5 added a way to write {{route handlers|Files that hold server-side logic for a URL, such as route.ts inside the app folder}} in Go. It was announced on the official blog on December 2, 2026. The feature is experimental and not recommended for production. We tested 16.5.1, the latest version as of December 14.

Publickey (December 7) cited Vercel's figure that CPU load is about one fifth of TypeScript. We have not verified that number.

To our surprise, the Go {{SDK|A set of code packages and tools a vendor ships for its service}} (`nextjs.org/go`) is bundled with `next` and lives in `node_modules/next/go/`.

## How it works: Go becomes an executable at build time

![How next build packs route.go into one executable, which then runs as a separate process under next start](fig:how-it-works)

1. Turn on `experimental.goRoutes` in `next.config.ts`.
2. {{next dev|The command that starts the development server. Saved changes apply right away}} and {{next build|The command that converts the app for production and writes it to the .next folder}} compile the Go code with Go 1.24 or later into an {{executable|A program converted into a form that can start directly. In Go it is one file}}. {{Turbopack|The bundler built into Next.js that converts source code for the build}} is required.
3. All Go routes end up in one executable, `.next/server/go-routes-<hash>`.
4. Each route gets a `route.native.json` that says which executable to use.
5. Under {{next start|The command that starts the production server from the next build output}}, the Go code runs in a separate {{process|One running program on the OS, with its own memory}} from the Next.js server (`next-server`), which runs on {{Node.js|A runtime that runs JavaScript outside the browser, such as on servers}}.

In the output, both `route.native.json` files pointed to the same executable and contained `"goos":"linux"`. The binary only works on the OS and CPU of the machine that built it.

## Hands-on: build route.go and compare it with TypeScript

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS | Linux x86_64 (4 cores) |
| Node.js / npm | v22.23.5 / 10.9.9 |
| Next.js | v16.5.1 |
| react / react-dom | 19.3.1 |
| Go | 1.24.7 (linux/amd64) |
| Load test | autocannon v9.0.0 |

### Steps

1. Create an empty folder.

```bash
mkdir app-go
```

2. Move into it.

```bash
cd app-go
```

3. Create a {{package.json|A file listing the project name and the packages it uses, with versions}} with {{npm|The tool that installs and manages packages for Node.js}}.

```bash
npm init -y
```

4. Install Next.js and {{React|A JavaScript library that builds screens from components. The base of Next.js}}. Together with step 3 this took about 11 seconds.

```bash
npm i next@16.5.1 react@latest react-dom@latest
```

5. Turn on Go routes in the config file.

```{ .ts title="next.config.ts" }
import type { NextConfig } from 'next'

const nextConfig: NextConfig = {
  experimental: { goRoutes: true },
}

export default nextConfig
```

6. Create a Go route that answers {{GET|The HTTP method for asking to fetch data}} and {{POST|The HTTP method for sending data, for example to create something}}. It returns {{JSON|A text format for data that pairs names with values, like "name":"Taro"}}. The first line is `package route`.

```{ .go title="app/api/hello/route.go" }
package route

import (
	"encoding/json"
	"net/http"
	"runtime"
)

func GET(w http.ResponseWriter, r *http.Request) {
	w.Header().Set("Content-Type", "application/json")
	json.NewEncoder(w).Encode(map[string]string{
		"message": "Hello from Go!",
		"go":      runtime.Version(),
		"name":    r.URL.Query().Get("name"),
	})
}

func POST(w http.ResponseWriter, r *http.Request) {
	var body struct {
		Name string `json:"name"`
	}
	r.Body = http.MaxBytesReader(w, r.Body, 1<<20)
	if err := json.NewDecoder(r.Body).Decode(&body); err != nil {
		http.Error(w, "Invalid request body", http.StatusBadRequest)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(http.StatusCreated)
	json.NewEncoder(w).Encode(map[string]string{"hello": body.Name})
}
```

It is plain {{net/http|The package in Go's standard library for building HTTP servers and clients}} code.

7. Create a route that reads part of the URL (`[slug]`) with `r.PathValue("slug")`.

```{ .go title="app/api/items/[slug]/route.go" }
package route

import (
	"fmt"
	"net/http"
)

func GET(w http.ResponseWriter, r *http.Request) {
	fmt.Fprintf(w, "Item %s\n", r.PathValue("slug"))
}
```

8. For comparison, write the same logic as step 6 in TypeScript.

```{ .ts title="app/api/hello-ts/route.ts" }
export async function GET(request: Request) {
  const name = new URL(request.url).searchParams.get('name') ?? ''
  return Response.json({ message: 'Hello from TypeScript!', node: process.version, name })
}

export async function POST(request: Request) {
  const body = await request.json().catch(() => null)
  if (!body) return new Response('Invalid request body', { status: 400 })
  return Response.json({ hello: body.name }, { status: 201 })
}
```

9. Add Go to your {{PATH|The list of folders the OS searches when you run a command by name}} and build. `/usr/local/go/bin` is where Go lives on our machine (`which go` tells you yours). If Go is already on PATH, `npx next build` is enough.

```bash
PATH=/usr/local/go/bin:$PATH npx next build
```

```text
▲ Next.js 16.5.1 (Turbopack)
- Experiments (use with caution):
  ✓ goRoutes
✓ Compiled successfully in 20.2s
… (automatic install of @types definitions; 2 lines omitted)
Route (app)
┌ ○ /
├ ○ /_not-found
├ ƒ /api/hello
├ ƒ /api/hello-ts
└ ƒ /api/items/[slug]
```

The first run also installed the @types type definitions and took 25.3 seconds. In the route list, Go and TypeScript routes both show as `ƒ`, so you can't tell them apart.

10. To see whether it runs without Go, start the server with Go removed from PATH. `<node-bin>` is your Node.js folder.

```bash
PATH=/usr/bin:/bin:<node-bin> npx next start -p 3456
```

11. From another {{terminal|A screen where you type commands to operate the computer}}, call it with {{curl|A command-line tool that sends a request to a URL and prints the response}}.

```bash
curl -i 'localhost:3456/api/hello?name=Taro'
```

12. Send a POST as well. We also tried other methods with `-X`.

```bash
curl -i -X POST -H 'content-type: application/json' -d '{"name":"Hanako"}' localhost:3456/api/hello
```

### Results

Without Go, the server started with `✓ Ready in 116ms` and every route responded. **`next start` alone did not need Go installed.** We did not move the build to another machine; we checked on the same machine with Go removed from PATH.

The numbers in the responses are {{status codes|Three-digit numbers a server returns for the outcome. 2xx is success, 4xx is a client error}}. 201 means created, 204 means success with no body, and 405 means the method is not allowed. We did not write {{OPTIONS|The HTTP method that asks which methods a URL supports}} or {{DELETE|The HTTP method that asks to delete data}} handlers, yet they were answered automatically.

| Request | Response |
|---|---|
| `GET /api/hello?name=Taro` | 200 `{"go":"go1.24.7",…,"name":"Taro"}` |
| `POST /api/hello` (JSON) | 201 `{"hello":"Hanako"}` |
| `POST /api/hello` (bad body) | 400 `Invalid request body` |
| `GET /api/items/abc` | 200 `Item abc` |
| `OPTIONS /api/hello` | 204, `allow: GET, HEAD, OPTIONS, POST` |
| `DELETE /api/hello` | 405 |

We compared build times against the same project with route.go removed. For the first run we cleared the {{cache|Saved results of earlier work that make the next run faster}}.

| | First run | Second run |
|---|---|---|
| With Go | 14.76 s (Compiled 12.2s) | 2.58 s (Compiled 407ms) |
| Without Go | 4.16 s (Compiled 1735ms) | 2.37 s (Compiled 118ms) |

Only the first build got about 10 seconds longer; on the second run the gap was about 0.2 seconds.

We measured speed with {{autocannon|A Node.js tool that floods an HTTP server with requests to measure throughput and latency}} (20 connections, 10 seconds), twice each. The table compares {{req/s|Requests handled per second. Higher means more throughput}} and {{p50|The middle value when response times are sorted (the median)}}.

| Route | Run 1 | Run 2 | p50 |
|---|---|---|---|
| Go | 4,658.7 req/s | 5,029.64 req/s | 3ms |
| TypeScript | 1,262.28 req/s | 1,506.1 req/s | 12–15ms |

**Go handled about 3.3 to 3.7 times as many requests as TypeScript (about 3.5 times on average).** The load generator ran on the same machine and the logic is trivial, so treat this as a rough reference.

- The `.next/server/go-routes-…` executable was a 8,559,445-byte Linux binary.
- Our route.go does not import the SDK, so no {{go.mod|The file that lists the external packages a Go project uses, with versions}} was needed, and none was created after the build.
- The whole `.next` folder was 44MB with Go and 22MB without.
- Resident memory (Next.js server / Go process) was 122,292KB / 6,216KB right after start and 285,636KB / 12,296KB after the load test.

Under `next dev`, edits took effect from the next request. Responses took 1055ms the first time, 13ms the second, and 28ms after an edit. When we broke the code on purpose, we got a 500 and an error with the line and column.

```text
⨯ ./app/api/items/[slug]/route.go:9:17
Error: Go compiler error: undefined: undefinedVar
```

The first `next dev` start also created an AGENTS.md file for AI coding agents.

Where we got stuck most was `next build` with Go missing from PATH. It crashed with a panic and even left a log in /tmp. The figure shows when Go is needed and when it is not.

![Go is needed only for next dev and next build; next start ran on the same machine with Go removed from PATH](fig:build-vs-start)

Here is the actual error.

```text
FATAL: An unexpected Turbopack error occurred. A panic log has been written to /tmp/next-panic-....log
TurbopackInternalError: Go not found on PATH; install Go 1.24 or newer or use --go
```

Passing Go's location in `TURBOPACK_GO=` made the build pass.

```bash
PATH=/usr/bin:/bin:<node-bin> TURBOPACK_GO=/usr/local/go/bin/go npx next build
```

We did not try {{deploying|Putting a finished app on a public server so people can use it}} to Vercel.

## Summary

- Add `TURBOPACK_GO` to the build steps of your {{CI|A system that automatically builds and tests every code change}}.
- Build and run on the same OS and CPU.
- Wait for the stable release before production. Start by adding one `route.go` locally and running it with `next dev`.
- For a new web feature, [Trying the Web Install API: navigator.install conditions and errors](/articles/web-install-api-navigator-install) checks Chromium 158's `navigator.install()` by hand in the same way.
- To go faster while staying in JavaScript or TypeScript, [Bun 1.5 measured: bun compile cuts Express startup to about 1/4](/articles/bun-1-5-compile-aot-benchmark) measures the startup time and memory of an Express API on our machine.
- To speed up Ruby without rewriting code, [ZJIT vs YJIT: Ruby 4.1 speed-up features measured on 3 workloads](/articles/ruby-4-1-zjit-vs-yjit-warmup) measures the two JITs on our machine.
- Go is also used in the rebuild of TypeScript's `tsc` command; [TypeScript 7.1 speed: about 2x faster than 7.0 with half the memory](/articles/typescript-7-1-vs-7-0-benchmark) measures how fast its type checking is.

## References

- [Next.js 16.5 (official blog)](https://nextjs.org/blog/next-16-5)
- [route.go (official docs)](https://nextjs.org/docs/app/api-reference/file-conventions/route-go)
- [Publickey article (Japanese)](https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html)

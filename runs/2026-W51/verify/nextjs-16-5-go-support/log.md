# 検証ログ: nextjs-16-5-go-support（2026-12-14）

## 0. 環境確認
```
$ npm view next@latest version   → 16.5.1（time.modified 2026-12-13T23:59:40Z）
$ node --version                 → v22.23.5
$ npm --version                  → 10.9.9
$ go version                     → go version go1.24.7 linux/amd64
$ uname -a                       → Linux x86_64 / nproc = 4
```

## 1. インストール（app-go/）
```
$ npm init -y && npm i next@16.5.1 react@latest react-dom@latest   # real 0m11.3s
→ next ^16.5.1, react ^19.3.1, react-dom ^19.3.1
$ npx next --version → Next.js v16.5.1
$ cat node_modules/next/go/go.mod
module nextjs.org/go
// ... Next.js itself requires a Go 1.24 toolchain.
go 1.21
$ ls node_modules/next/go → go.mod README.md proxy/ (proxy.go config.go proxy_test.go)
```
Go SDK（nextjs.org/go）は next の npm パッケージに同梱されていた。

## 2. ファイル作成
- next.config.ts: `experimental: { goRoutes: true }`
- app/api/hello/route.go（GET/POST）, app/api/items/[slug]/route.go（GET, r.PathValue）
- 比較用 app/api/hello-ts/route.ts（同じ GET/POST を TypeScript で）
- go.mod は作らなかった（SDK を import しないので不要。ビルド後も go.mod は生成されなかった）

## 3. next build（1回目, TypeScript 型パッケージ自動インストール込み）
```
$ PATH=/usr/local/go/bin:$PATH npx next build    # exit=0 wall=25.3s
▲ Next.js 16.5.1 (Turbopack)
- Experiments (use with caution):
  ✓ goRoutes
✓ Compiled successfully in 20.2s
It looks like you're trying to use TypeScript but do not have the required package(s) installed.
Installing devDependencies (npm): @types/react @types/node
Route (app)
┌ ○ /
├ ○ /_not-found
├ ƒ /api/hello
├ ƒ /api/hello-ts
└ ƒ /api/items/[slug]
```

## 4. 生成物
```
$ find .next/server -type f -perm -u+x
.next/server/go-routes-ab8be931b778691f6575f018ed2e9924   (8,559,445 bytes)
$ file ... → ELF 64-bit LSB executable, x86-64, statically linked, with debug_info, not stripped
$ go version .next/server/go-routes-... → go1.24.7
$ cat .next/server/app/api/hello/route.native.json
{"executable":"go-routes-ab8be931b778691f6575f018ed2e9924","goos":"linux","goarch":"amd64","config":{},"route":"/api/hello"}
$ cat .next/server/app/api/hello/route.native.json.nft.json
{"version":1,"files":["../../../go-routes-ab8be931b778691f6575f018ed2e9924"]}
$ ls .next/server/app/api/hello-ts/ → route.js route.js.map route.js.nft.json ...（TS 側は従来通り JS）
$ du -sh .next → 44M
```
2つの Go ルートが 1 つの実行ファイルにまとまっている（両方の native.json が同じ executable を指す）。

## 5. ビルド時間（コールド/ウォーム）
Go あり（app-go）: `rm -rf .next && go clean -cache` 後に build → 2回目はそのまま再 build
```
cold exit=0 wall=14.76s   ✓ Compiled successfully in 12.2s   Finished TypeScript in 1295ms
warm exit=0 wall=2.58s    ✓ Compiled successfully in 407ms    Finished TypeScript in 1067ms
```
Go なし（app-ts: 同じ構成から route.go 2つを削除）
```
cold exit=0 wall=4.16s    ✓ Compiled successfully in 1735ms   Finished TypeScript in 1376ms
warm exit=0 wall=2.37s    ✓ Compiled successfully in 118ms    Finished TypeScript in 1130ms
$ du -sh app-ts/.next → 22M
```
注: `go clean -cache` は既定の GOCACHE（ワークスペース外、~/.cache/go-build）を消去した。コールド計測のためだが本来は GOCACHE をワークスペース内に向けるべきだった。

## 6. next start（Go を PATH から外して起動）
```
$ PATH=/usr/bin:/bin:<nodeのbin> npx next start -p 3456
✓ Ready in 116ms
$ curl -i 'localhost:3456/api/hello?name=Taro'
HTTP/1.1 200 OK
content-type: application/json
{"go":"go1.24.7","message":"Hello from Go!","name":"Taro"}
$ curl -i 'localhost:3456/api/hello-ts?name=Taro'
HTTP/1.1 200 OK
{"message":"Hello from TypeScript!","node":"v22.23.5","name":"Taro"}
$ curl -i localhost:3456/api/items/abc
HTTP/1.1 200 OK   content-type: text/plain; charset=utf-8
Item abc
$ curl -i -X POST -H 'content-type: application/json' -d '{"name":"Hanako"}' localhost:3456/api/hello
HTTP/1.1 201 Created
{"hello":"Hanako"}
$ curl -i -X POST -d 'xx' localhost:3456/api/hello
HTTP/1.1 400 Bad Request
Invalid request body
$ curl -i -X OPTIONS localhost:3456/api/hello
HTTP/1.1 204 No Content
allow: GET, HEAD, OPTIONS, POST
$ curl -i -X DELETE localhost:3456/api/hello
HTTP/1.1 405 Method Not Allowed
$ ps  → next-server (v16.5.1) RSS 122,292KB / .next/server/go-routes-... RSS 6,216KB（別プロセス）
```

## 7. 簡易ベンチ（autocannon v9.0.0, -c 20 -d 10, 同一マシン 4 コア, next start）
```
/api/hello    (Go) #1 req/s avg 4658.7  p50 3ms  p99 12ms  non2xx 0
/api/hello    (Go) #2 req/s avg 5029.64 p50 3ms  p99 7ms   non2xx 0
/api/hello-ts (TS) #1 req/s avg 1262.28 p50 15ms p99 30ms  non2xx 0
/api/hello-ts (TS) #2 req/s avg 1506.1  p50 12ms p99 25ms  non2xx 0
ベンチ後 RSS: next-server 285,636KB / go-routes 12,296KB
```
負荷生成（autocannon）も同じマシンで動いているため、絶対値は参考値。

## 8. next dev（再コンパイルとコンパイルエラー）
```
$ PATH=/usr/local/go/bin:$PATH npx next dev -p 3457
1st  GET /api/items/abc → "Item abc" 200 (curl 1055ms)
2nd  GET /api/items/abc → 200 (13ms)
route.go を "Edited item %s" に編集 → "Edited item abc" 200 (28ms)
未定義変数を入れて壊す →
  HTTP 500 (864ms)
  ⨯ ./app/api/items/[slug]/route.go:9:17
  Error: Go compiler error: undefined: undefinedVar
  > 9 | 	fmt.Fprintf(w, undefinedVar, "Edited item %s\n", r.PathValue("slug"))
      |                ^
元に戻す → "Item abc" 200 (26ms)
```
dev 起動時に「✓ Generated AGENTS.md for AI agents」と出て、プロジェクト直下に AGENTS.md が作られた。

## 9. Go が PATH に無い状態で next build
```
$ PATH=/usr/bin:/bin:<nodeのbin> npx next build   # exit=1
FATAL: An unexpected Turbopack error occurred. A panic log has been written to /tmp/next-panic-....log
> Build error occurred
TurbopackInternalError: Go not found on PATH; install Go 1.24 or newer or use --go
- Execution of <GoEndpoint as Endpoint>::output failed
```
（Turbopack の「内部エラー/パニック」として出る。panic ログは /tmp に書かれた）

## 10. TURBOPACK_GO で Go の場所を指定
```
$ PATH=/usr/bin:/bin:<nodeのbin> TURBOPACK_GO=/usr/local/go/bin/go npx next build  # exit=0
✓ Compiled successfully in 1966ms
.next/server/go-routes-ab8be931b778691f6575f018ed2e9924
```

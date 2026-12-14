---
topic: nextjs-16-5-go-support
result: success
environment: Linux x86_64 (4 cores), Node.js v22.23.5, npm 10.9.9, Next.js v16.5.1 (`npx next --version`), react/react-dom 19.3.1, Go go1.24.7 linux/amd64 (`go version`), autocannon v9.0.0
---
## 試したこと
1. npm で next@16.5.1 を手動で入れ、`experimental.goRoutes: true` を有効にした。`app/api/hello/route.go`（GET/POST）と `app/api/items/[slug]/route.go`（動的セグメント）を作り、比較用に同じ処理の `route.ts` も置いた。
2. `next build` のあと `next start`（Go を PATH から外した状態）で curl の応答を確かめた。生成物とビルド時間を記録し、Go ルートあり/なしで比べた。autocannon で Go/TS ルートの簡易スループットも測った。
3. `next dev` で route.go を編集したときの自動再コンパイルと、コンパイルエラーの表示を確かめた。Go が PATH に無いときの build 失敗と、`TURBOPACK_GO` での回避も確かめた。

## 結果
- Go Route Handler（build/start）: 動いた。
  - `GET /api/hello?name=Taro` → `200 {"go":"go1.24.7","message":"Hello from Go!","name":"Taro"}`
  - `POST` → `201 {"hello":"Hanako"}`、不正なボディ → `400`
  - `/api/items/abc` → `Item abc`
- メソッドの自動処理: 動いた。`OPTIONS` → `204` と `allow: GET, HEAD, OPTIONS, POST`、定義していない `DELETE` → `405`。
- next start は Go ツールチェーンなしで動いた。PATH から go を外して起動し、全ルートが応答した。
- next dev: 動いた。
  - 編集すると、次のリクエストから新しい出力に変わった。
  - 壊したときは HTTP 500 と `Error: Go compiler error: undefined: undefinedVar`（ファイル:行:列とコード枠つき）が出た。
  - 直すと 200 に戻った。
- Go が PATH に無い build: 想定通り失敗した。
  - メッセージは `TurbopackInternalError: Go not found on PATH; install Go 1.24 or newer or use --go` で、Turbopack の「FATAL / panic」として出る。
  - `TURBOPACK_GO=/usr/local/go/bin/go` を指定すると成功した。

## 記事で使える事実（実測・確認済み）
- 有効にするのは `next.config.ts` の `experimental: { goRoutes: true }` だけ。build ログに `- Experiments (use with caution): ✓ goRoutes` と出る。
- Go 用 SDK（`module nextjs.org/go`、`go 1.21`）は npm の `next` パッケージ内 `node_modules/next/go/`（proxy パッケージ）に同梱されている。SDK を import しない route.go だけなら go.mod は不要で、build 後も go.mod は作られなかった。
- route.go の書き方:
  - パッケージは `package route`。
  - 関数は `func GET(w http.ResponseWriter, r *http.Request)`。
  - 普通の net/http の書き方そのまま。
- build のルート一覧では、Go ルートも TS ルートも同じ `ƒ (Dynamic)` として並ぶ。
- 生成物:
  - 全 Go ルートが 1 つの実行ファイル `.next/server/go-routes-<hash>` にまとまる。8,559,445 バイト、静的リンクの ELF、debug_info つき、go1.24.7 でビルドされたもの。
  - 各ルートには `route.native.json` が置かれる。中身は `{"executable":"go-routes-…","goos":"linux","goarch":"amd64","config":{},"route":"/api/hello"}`。
- `.next` のサイズは Go ルートあり 44M、なし 22M（同じアプリから route.go 2 つを除いたもの）。
- ビルド時間（このマシン、wall）:

| | cold | warm |
|---|---|---|
| Go あり | 14.76s（Compiled 12.2s） | 2.58s（Compiled 407ms） |
| Go なし | 4.16s（Compiled 1735ms） | 2.37s（Compiled 118ms） |

  - cold は `.next` 削除と `go clean -cache` のあとに測った。
  - cold の差は Go 標準ライブラリのコンパイル分と見立てる。
- next start 時のプロセス:
  - `next-server` と `go-routes-<hash>` が別プロセスで動く。
  - RSS は起動直後 122,292KB / 6,216KB、ベンチ後 285,636KB / 12,296KB（いずれも next-server / go-routes の順）。
- 簡易ベンチ（autocannon -c 20 -d 10、同一 4 コアマシン、各 2 回）:
  - Go: 4,658.7 / 5,029.64 req/s（p50 3ms）
  - TS: 1,262.28 / 1,506.1 req/s（p50 12〜15ms）
  - この環境では Go ルートが約 3.3〜4 倍。負荷生成も同じマシンなので参考値。
- dev の応答時間（curl で計測）: 初回リクエスト 1055ms、2 回目 13ms、編集後 28ms。

## 記事で使えるコード
- example/next.config.ts（7 行）: `experimental: { goRoutes: true }`
- example/app/api/hello/route.go（30 行）
- example/app/api/hello-ts/route.ts（10 行、比較用の TS 版）
- example/app/api/items/[slug]/route.go（10 行）: `fmt.Fprintf(w, "Item %s\n", r.PathValue("slug"))`

書き方の違い:
- TS は `Request` を受けて `Response` を返す。Go は `w` に書き込み、戻り値はない。
- ステータスは TS が `{ status: 201 }`、Go が `w.WriteHeader(http.StatusCreated)`。
- 動的セグメントは Go では `r.PathValue("slug")`。

## 注意点・ハマりどころ
- 実験的機能で、公式ドキュメントは本番利用を勧めていない。Turbopack 必須で、webpack は非対応。
- `next dev` / `next build` には Go 1.24 以上が必要。
  - PATH に無いと、Turbopack の内部エラー（panic 扱い、/tmp に panic ログ）で落ちる。
  - PATH を変えられない CI では、`TURBOPACK_GO` で場所を指定できる（確認済み）。
- `next start` に Go は要らない（確認済み）。
  - ただし生成物はビルドしたマシンの OS/アーキテクチャ向けになる（native.json に goos/goarch が記録される）。
  - クロスコンパイルは非対応（公式ドキュメント）。
- Go ルートは常に動的に実行される。ISR、generateStaticParams、revalidate などは効かない（公式ドキュメント、未検証）。
- 全 Go ルートが 1 プロセスに同居するため、init やグローバル状態は共有される（公式ドキュメント）。
- 依存モジュールはビルド時にダウンロードされず、module cache に事前に入れておく必要がある（公式ドキュメント。今回は外部依存なしなので未検証）。
- @types が無いと、初回 build で @types/react と @types/node が自動インストールされる。そのため初回は 25.3s かかった。上の時間比較は、インストール後に測り直した値。
- `next dev` を初めて起動すると、プロジェクト直下に AGENTS.md が自動生成される。
- Publickey が伝える「CPU 時間が TS の約 1/5」（Vercel の数値）は、今回は測っていない。
- Vercel へのデプロイ、proxy.go、streaming は試していない。

## 参照した一次情報
- https://nextjs.org/blog/next-16-5
- https://nextjs.org/docs/app/api-reference/file-conventions/route-go
- https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html
- npm registry: `npm view next@latest`（16.5.1、2026-12-13 更新）

---
title: Next.js 16.5のGoサポートを試した：route.goと性能の実測
slug: nextjs-16-5-go-support
date: 2026-12-14
level: 初級
keyword: Next.js 16.5 Go
description: Next.js 16.5のGo Route Handlerを手元のLinuxで動かした記録です。route.goの書き方、ビルド時間、TypeScript版との速度差、Goが無い環境のビルド失敗と回避方法をまとめました。
category: web
tags: [next.js, go, typescript, バックエンド]
stack: [Next.js 16.5.1, Go 1.24.7, Node.js 22, Turbopack, autocannon 9]
updated: 2026-12-15
sources:
  - https://nextjs.org/blog/next-16-5
  - https://nextjs.org/docs/app/api-reference/file-conventions/route-go
  - https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html
verify_dir: runs/2026-W51/verify/nextjs-16-5-go-support
---

> **この記事のポイント**
> - {{Next.js|React を土台にした Web アプリ用のフレームワーク。画面とサーバー処理を1つのプロジェクトで書ける}} 16.5 では `route.go` を置くと、API（データを返す窓口）を {{Go|Google が開発したプログラミング言語。1つの実行ファイルにコンパイルして動かす}} で書けます。
> - 手元の簡易測定で、Go 版は {{TypeScript|JavaScript に型の情報を足した言語。Next.js で標準的に使われる書き方}} 版の約 3.3〜3.7 倍をさばきました。
> - {{ビルド|ソースコードを、そのまま動かせる形に変換してまとめる作業}}には Go が必要で、無いと panic（異常停止）で落ちます。
> - 個人開発や検証で触る段階です。

## 解説：Next.js のサーバー処理を Go で書ける

Next.js 16.5 で、{{ルートハンドラー|URL ごとにサーバー側の処理を書くファイル。app フォルダー内に置く route.ts など}}を Go で書ける機能が入りました。2026年12月2日に公式ブログで発表され、実験的機能で、本番利用は非推奨です。試したのは 12月14日時点の最新版 16.5.1 です。

Publickey（12月7日）は、CPU 負担が TypeScript の 5 分の 1 程度という Vercel（開発元）の数値を紹介しています。この値は未検証です。

意外にも、Go 用の {{SDK|開発元が配る、そのサービス向けのプログラム部品と道具のまとまり}}（`nextjs.org/go`）は `next` に同梱され、`node_modules/next/go/` にありました。

## 技術のしくみ：ビルド時に Go を実行ファイルにする

![next build が route.go を1つの実行ファイルにまとめ、next start で別プロセスとして動くまで](fig:how-it-works)

1. `next.config.ts` の `experimental.goRoutes` を有効にする。
2. {{next dev|開発用のサーバーを起動するコマンド。ファイルを保存すると変更がすぐ反映される}} と {{next build|本番用にアプリを変換し、.next フォルダーに出力するコマンド}} が Go 1.24 以上でコンパイル（{{実行ファイル|そのまま起動できる形に変換されたプログラム。Go では1つのファイルにまとまる}}に変換）する。{{Turbopack|Next.js に入っている、ソースコードをまとめて変換するビルド用の道具}}が必須。
3. 全 Go ルートが 1 つの実行ファイル `.next/server/go-routes-<hash>` にまとまる。
4. 各ルートには `route.native.json` が置かれ、どの実行ファイルを使うかが書かれる。
5. {{next start|next build の出力を使って、本番用のサーバーを起動するコマンド}} では、{{Node.js|JavaScript をブラウザーの外（サーバーなど）で動かすための実行環境}} で動く Next.js 本体（`next-server`）と別の{{プロセス|OS 上で動いているプログラム1つ分。メモリは別々に管理される}}で動く。

生成物では、2 本の `route.native.json` が同じ実行ファイルを指し、`"goos":"linux"` とありました。ビルドした機械の OS と CPU 専用です。

## 実践：route.go を作って TypeScript と比べる

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Linux x86_64（4 コア） |
| Node.js / npm | v22.23.5 / 10.9.9 |
| Next.js | v16.5.1 |
| react / react-dom | 19.3.1 |
| Go | 1.24.7（linux/amd64） |
| 負荷テスト | autocannon v9.0.0 |

### 手順

1. 空のフォルダーを作ります。

```bash
mkdir app-go
```

2. 作ったフォルダーに移動します。

```bash
cd app-go
```

3. {{npm|Node.js 用の部品（パッケージ）を入れて管理する道具}} で {{package.json|プロジェクトの名前や、使う部品とその版を書いておくファイル}} を作ります。

```bash
npm init -y
```

4. Next.js と {{React|画面を部品に分けて組み立てる JavaScript のライブラリ。Next.js の土台}} を入れます。手順 3 と合わせて約 11 秒です。

```bash
npm i next@16.5.1 react@latest react-dom@latest
```

5. 設定ファイルで Go のルートをオンにします。

```{ .ts title="next.config.ts" }
import type { NextConfig } from 'next'

const nextConfig: NextConfig = {
  experimental: { goRoutes: true },
}

export default nextConfig
```

6. {{GET|データの取得を頼むときの HTTP のメソッド（操作の種類）}} と {{POST|データを送って作成などを頼むときの HTTP のメソッド}} に応える Go のルートを作ります。結果は {{JSON|データを文字で表す書き方。"name":"Taro" のように名前と値を組にして並べる}} で返します。1 行目は `package route` です。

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

普段の {{net/http|Go の標準ライブラリにある、HTTP サーバーとクライアントを作るためのパッケージ}}の書き方そのままです。

7. URL の一部（`[slug]`）を `r.PathValue("slug")` で取り出すルートを作ります。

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

8. 比較用に、手順 6 と同じ処理を TypeScript で書きます。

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

9. Go の場所を {{PATH|コマンド名だけで実行したとき、OS がプログラムを探すフォルダーの一覧}}に足してビルドします。`/usr/local/go/bin` は筆者の Go の場所です（`which go` で分かります）。Go が PATH にあれば `npx next build` だけで済みます。

```bash
PATH=/usr/local/go/bin:$PATH npx next build
```

```text
▲ Next.js 16.5.1 (Turbopack)
- Experiments (use with caution):
  ✓ goRoutes
✓ Compiled successfully in 20.2s
…（型定義 @types の自動インストール。2 行省略）
Route (app)
┌ ○ /
├ ○ /_not-found
├ ƒ /api/hello
├ ƒ /api/hello-ts
└ ƒ /api/items/[slug]
```

初回は型定義 @types の導入も走り、25.3 秒でした。一覧では Go も TypeScript も同じ `ƒ` で区別できません。

10. Go 無しで動くか見るため、PATH から Go を外して起動します。`<nodeのbin>` は Node.js のフォルダーです。

```bash
PATH=/usr/bin:/bin:<nodeのbin> npx next start -p 3456
```

11. 別の{{ターミナル|文字でコマンドを入力して、コンピューターを操作する画面}}から {{curl|コマンドラインから URL にリクエストを送り、応答を表示する道具}}で呼びます。

```bash
curl -i 'localhost:3456/api/hello?name=Taro'
```

12. POST も送ります。ほかの種類も `-X` で指定しました。

```bash
curl -i -X POST -H 'content-type: application/json' -d '{"name":"Hanako"}' localhost:3456/api/hello
```

### 結果

Go が無いまま `✓ Ready in 116ms` で起動し、全ルートが応答しました。**`next start` だけなら Go のインストールは要りませんでした。** 別の機械には移さず、同じ機械で PATH から Go を外して確かめています。

応答の数字は{{ステータスコード|サーバーが処理の結果を表す3けたの数字。2xx は成功、4xx は依頼側の誤り}}です。201 は作成の成功、204 は中身なしの成功、405 はその操作を受け付けないという意味です。{{OPTIONS|そのURLで使えるメソッドを問い合わせる HTTP のメソッド}} と {{DELETE|データの削除を頼む HTTP のメソッド}} は書いていませんが、自動で応答しました。

| リクエスト | 応答 |
|---|---|
| `GET /api/hello?name=Taro` | 200 `{"go":"go1.24.7",…,"name":"Taro"}` |
| `POST /api/hello`（JSON） | 201 `{"hello":"Hanako"}` |
| `POST /api/hello`（不正な本文） | 400 `Invalid request body` |
| `GET /api/items/abc` | 200 `Item abc` |
| `OPTIONS /api/hello` | 204、`allow: GET, HEAD, OPTIONS, POST` |
| `DELETE /api/hello` | 405 |

ビルド時間は route.go を消した場合と比べました。初回は{{キャッシュ|前回の処理結果を保存して、次回の処理を速くするためのデータ}}を消しています。

| | 初回 | 2 回目 |
|---|---|---|
| Go あり | 14.76 秒（Compiled 12.2s） | 2.58 秒（Compiled 407ms） |
| Go なし | 4.16 秒（Compiled 1735ms） | 2.37 秒（Compiled 118ms） |

初回だけ約 10 秒延び、2 回目の差は 0.2 秒ほどでした。

速さは {{autocannon|HTTP サーバーに大量のリクエストを送り、さばける量と応答時間を測る Node.js 製の道具}}（同時接続 20、10 秒）で 2 回ずつ測りました。表の {{req/s|1 秒あたりにさばけたリクエストの数。大きいほど多くの処理をこなせる}} と {{p50|応答時間を短い順に並べたときの真ん中の値（中央値）}} で比べます。

| ルート | 1 回目 | 2 回目 | p50 |
|---|---|---|---|
| Go | 4,658.7 req/s | 5,029.64 req/s | 3ms |
| TypeScript | 1,262.28 req/s | 1,506.1 req/s | 12〜15ms |

**Go が TypeScript の約 3.3〜3.7 倍（平均で約 3.5 倍）をさばきました。** 負荷をかける側も同じ機械で、処理も単純な参考値です。

- `.next/server/go-routes-…` の実行ファイルは 8,559,445 バイトの Linux 用でした。
- SDK を読み込まない今回の route.go では {{go.mod|Go のプロジェクトが使う外部の部品と、その版を書いておくファイル}} は不要で、ビルド後も作られませんでした。
- `.next` 全体は Go ありで 44MB、なしで 22MB でした。
- 実メモリ（本体 / Go 側）は起動直後 122,292KB / 6,216KB、負荷テスト後 285,636KB / 12,296KB でした。

`next dev` では編集が次のリクエストから反映されました。応答は初回 1055ms、2 回目 13ms、編集後 28ms。わざと壊すと 500 と行・列つきのエラーが返りました。

```text
⨯ ./app/api/items/[slug]/route.go:9:17
Error: Go compiler error: undefined: undefinedVar
```

`next dev` の初回起動では、AI エージェント向けの AGENTS.md も作られました。

一番詰まったのは、Go が PATH に無いときの `next build` です。panic で落ち、/tmp にログまで残りました。Go が要る場面と要らない場面を図にまとめます。

![Go が要るのは next dev と next build だけで、同じ機械で PATH から Go を外しても next start は動いたことを示す図](fig:build-vs-start)

実際のエラーはこうです。

```text
FATAL: An unexpected Turbopack error occurred. A panic log has been written to /tmp/next-panic-....log
TurbopackInternalError: Go not found on PATH; install Go 1.24 or newer or use --go
```

`TURBOPACK_GO=` で Go の場所を渡すと通りました。

```bash
PATH=/usr/bin:/bin:<nodeのbin> TURBOPACK_GO=/usr/local/go/bin/go npx next build
```

Vercel への{{デプロイ|作ったアプリを公開用のサーバーに置き、使える状態にすること}}は試していません。

## まとめ

- {{CI|コードの変更ごとに、ビルドやテストを自動で実行するしくみ}}のビルド手順に `TURBOPACK_GO` を入れておきます。
- ビルドする機械と動かす機械の OS・CPU はそろえます。
- 本番は正式版を待ち、まず手元に `route.go` を 1 つ置いて `next dev` で動かします。
- Web 側の新機能では、[Web Install APIを試す 使える条件とエラーを実測](/articles/web-install-api-navigator-install)で、Chromium 158 の `navigator.install()` を同じように手元で確かめています。
- JavaScript や TypeScript のまま速くする方法としては、[Bun 1.5の実測 bun compileでExpressの起動が約1/4](/articles/bun-1-5-compile-aot-benchmark)で、Express の API の起動時間とメモリを手元で測っています。
- Ruby をコードの書き換えなしで速くする方法は、[ZJITとYJITを比較 Ruby 4.1を速くする機能を3つの処理で実測](/articles/ruby-4-1-zjit-vs-yjit-warmup)で、2つの JIT を手元で測っています。
- Go は TypeScript の `tsc` コマンドの作り直しにも使われていて、[TypeScript 7.1の速度を実測 7.0の約2倍でメモリは約半分](/articles/typescript-7-1-vs-7-0-benchmark)で型検査の速さを測っています。

## 参考リンク

- [Next.js 16.5（公式ブログ）](https://nextjs.org/blog/next-16-5)
- [route.go（公式ドキュメント）](https://nextjs.org/docs/app/api-reference/file-conventions/route-go)
- [Publickey の記事](https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html)

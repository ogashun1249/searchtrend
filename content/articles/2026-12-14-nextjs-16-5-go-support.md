---
title: Next.js 16.5のGoサポートを試した：route.goと性能の実測
slug: nextjs-16-5-go-support
date: 2026-12-14
level: 初級
keyword: Next.js 16.5 Go
description: Next.js 16.5の実験的機能「Go Route Handler」を手元のLinuxで動かした記録です。route.goの書き方、ビルド時間と生成物、TypeScript版との速度差、Goが無い環境で起きたビルド失敗と回避方法をまとめました。
category: web
tags: [next.js, go, typescript, バックエンド]
sources:
  - https://nextjs.org/blog/next-16-5
  - https://nextjs.org/docs/app/api-reference/file-conventions/route-go
  - https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html
verify_dir: runs/2026-W51/verify/nextjs-16-5-go-support
---

> **この記事のポイント**
> - Next.js 16.5 では `route.go` を置くと、API（データを返す窓口）を Go で書けます。
> - 手元の簡易測定で、Go 版は TypeScript 版の約 3.3〜3.7 倍をさばきました。
> - ビルドには Go が必要で、無いと panic（異常停止）で落ちます。
> - 個人開発や検証で触る段階です。

## 解説：Next.js のサーバー処理を Go で書ける

Next.js 16.5 で、ルートハンドラーを Go で書ける機能が入りました。2026年12月2日に公式ブログで発表され、実験的機能で、本番利用は非推奨です。試したのは 12月14日時点の最新版 16.5.1 です。

Publickey（12月7日）は、CPU 負担が TypeScript の 5 分の 1 程度という Vercel（開発元）の数値を紹介しています。この値は未検証です。

意外にも、Go 用の SDK（`nextjs.org/go`）は `next` に同梱され、`node_modules/next/go/` にありました。

## 技術のしくみ：ビルド時に Go を実行ファイルにする

| 用語 | 意味 |
|---|---|
| Go | Google が作ったプログラミング言語 |
| TypeScript | 型を付けた JavaScript |
| Node.js / React | JavaScript の実行環境 / 画面を作る部品 |
| ルートハンドラー | URL ごとの処理を書くファイル |
| SDK | 公式が配る開発用の部品集 |
| Turbopack | Next.js のコードをまとめる道具 |
| ビルド | ソースコードを動かせる形に変換すること |
| 実行ファイル | そのまま起動できるプログラム |
| プロセス | 動いているプログラム 1 つ分 |
| net/http | Go 標準の Web サーバー用部品 |
| GET / POST / OPTIONS / DELETE | 取得 / 送信 / 使える種類の確認 / 削除のリクエスト |
| JSON | データをやり取りする文字の書き方 |
| ステータス番号 | 200 成功、201 作成、204 中身なしで成功、400 内容が不正、405 受け付けない操作、500 サーバーの失敗 |
| ターミナル | コマンドを打つ画面 |
| curl | コマンドで URL を呼ぶ道具 |
| PATH | コマンドを探しに行く場所の一覧 |
| npm / package.json | 部品を入れる道具 / 一覧 |
| next dev / build / start | 開発用サーバー / ビルド / 公開用サーバー |
| キャッシュ | 前回の結果を使い回す保存データ |
| go.mod | Go の依存関係を書くファイル |
| CI | コードを自動でビルド・テストする仕組み |
| デプロイ | アプリを公開先のサーバーに置くこと |
| req/s / p50 | 1 秒あたりの処理数 / 応答時間の中央値 |

1. `next.config.ts` の `experimental.goRoutes` を有効にする。
2. `next dev` と `next build` が Go 1.24 以上でコンパイル（実行ファイルに変換）する。Turbopack が必須。
3. 全 Go ルートが 1 つの実行ファイルにまとまる。
4. `next start` では、Next.js 本体と別プロセスで動く。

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

3. package.json を作ります。

```bash
npm init -y
```

4. Next.js と React を入れます。手順 3 と合わせて約 11 秒です。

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

6. GET と POST に応える Go のルートを作ります。1 行目は `package route` です。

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

普段の net/http の書き方そのままです。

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

9. Go の場所を PATH に足してビルドします。`/usr/local/go/bin` は筆者の Go の場所です（`which go` で分かります）。Go が PATH にあれば `npx next build` だけで済みます。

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

11. 別のターミナルから curl で呼びます。

```bash
curl -i 'localhost:3456/api/hello?name=Taro'
```

12. POST も送ります。ほかの種類も `-X` で指定しました。

```bash
curl -i -X POST -H 'content-type: application/json' -d '{"name":"Hanako"}' localhost:3456/api/hello
```

### 結果

Go が無いまま `✓ Ready in 116ms` で起動し、全ルートが応答しました。**`next start` だけなら Go のインストールは要りませんでした。**

| リクエスト | 応答 |
|---|---|
| `GET /api/hello?name=Taro` | 200 `{"go":"go1.24.7",…,"name":"Taro"}` |
| `POST /api/hello`（JSON） | 201 `{"hello":"Hanako"}` |
| `POST /api/hello`（不正な本文） | 400 `Invalid request body` |
| `GET /api/items/abc` | 200 `Item abc` |
| `OPTIONS /api/hello` | 204、`allow: GET, HEAD, OPTIONS, POST` |
| `DELETE /api/hello` | 405 |

OPTIONS と DELETE は書いていませんが、自動で応答しました。

ビルド時間は route.go を消した場合と比べました。初回はキャッシュを消しています。

| | 初回 | 2 回目 |
|---|---|---|
| Go あり | 14.76 秒（Compiled 12.2s） | 2.58 秒（Compiled 407ms） |
| Go なし | 4.16 秒（Compiled 1735ms） | 2.37 秒（Compiled 118ms） |

初回だけ約 10 秒延び、2 回目の差は 0.2 秒ほどでした。

速さは autocannon（同時接続 20、10 秒）で 2 回ずつ測りました。

| ルート | 1 回目 | 2 回目 | p50 |
|---|---|---|---|
| Go | 4,658.7 req/s | 5,029.64 req/s | 3ms |
| TypeScript | 1,262.28 req/s | 1,506.1 req/s | 12〜15ms |

**Go が TypeScript の約 3.3〜3.7 倍（平均で約 3.5 倍）をさばきました。** 負荷をかける側も同じ機械で、処理も単純な参考値です。

- `.next/server/go-routes-…` の実行ファイルは 8,559,445 バイトの Linux 用でした。
- SDK を読み込まない今回の route.go では go.mod は不要で、ビルド後も作られませんでした。
- `.next` 全体は Go ありで 44MB、なしで 22MB でした。
- 実メモリ（本体 / Go 側）は起動直後 122,292KB / 6,216KB、負荷テスト後 285,636KB / 12,296KB でした。

`next dev` では編集が次のリクエストから反映されました。応答は初回 1055ms、2 回目 13ms、編集後 28ms。わざと壊すと 500 と行・列つきのエラーが返りました。

```text
⨯ ./app/api/items/[slug]/route.go:9:17
Error: Go compiler error: undefined: undefinedVar
```

`next dev` の初回起動では、AI エージェント向けの AGENTS.md も作られました。

一番詰まったのは、Go が PATH に無いときの `next build` です。panic で落ち、/tmp にログまで残りました。

```text
FATAL: An unexpected Turbopack error occurred. A panic log has been written to /tmp/next-panic-....log
TurbopackInternalError: Go not found on PATH; install Go 1.24 or newer or use --go
```

`TURBOPACK_GO=` で Go の場所を渡すと通りました。

```bash
PATH=/usr/bin:/bin:<nodeのbin> TURBOPACK_GO=/usr/local/go/bin/go npx next build
```

Vercel へのデプロイは試していません。

## まとめ

- CI のビルド手順に `TURBOPACK_GO` を入れておきます。
- ビルドする機械と動かす機械の OS・CPU はそろえます。
- 本番は正式版を待ち、まず手元に `route.go` を 1 つ置いて `next dev` で動かします。

## 参考リンク

- [Next.js 16.5（公式ブログ）](https://nextjs.org/blog/next-16-5)
- [route.go（公式ドキュメント）](https://nextjs.org/docs/app/api-reference/file-conventions/route-go)
- [Publickey の記事](https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html)

---
title: Next.js 16.5のGoサポートを試した：route.goと性能の実測
slug: nextjs-16-5-go-support
date: 2026-12-14
level: 初級
description: Next.js 16.5の実験的機能「Go Route Handler」を実際に動かし、route.goの書き方、ビルド時間と生成物、TypeScript版との速度差、Goが無い環境でのハマりどころを初心者向けにやさしく解説します。
category: web
tags: [next.js, go, typescript, バックエンド]
sources:
  - https://nextjs.org/blog/next-16-5
  - https://nextjs.org/docs/app/api-reference/file-conventions/route-go
  - https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html
verify_dir: runs/2026-W51/verify/nextjs-16-5-go-support
---

> **この記事のポイント**
> - **何ができる**: Next.js 16.5 では `route.go` を置くと、API（データを返す窓口）を Go で書けます。
> - **結論**: 手元の簡易測定で、Go 版は TypeScript 版の約 3.3〜3.7 倍のリクエストをさばきました。
> - **対象**: 個人開発や検証で試す段階です。本番での利用は公式も勧めていません。

## 解説：Next.js のサーバー処理を Go で書ける

Next.js 16.5 で、ルートハンドラーを Go で書ける機能が入りました。ファイル名は `route.go` です。公式ブログでの発表は 2026年12月2日で、機能は実験的（experimental、まだお試し中）な扱いです。

npm（JavaScript の部品を配る仕組み）の最新版は、2026年12月14日時点で 16.5.1 です。

国内では Publickey（IT ニュースサイト）が 2026年12月7日に報じ、計算の負担が TypeScript の 5 分の 1 程度という Vercel（開発元）の数値も紹介しました。この値は今回測っていません。

## 技術のしくみ：ビルド時に Go を実行ファイルにする

| 用語 | 意味 |
|---|---|
| ルートハンドラー | URL ごとの処理を書くファイル |
| TypeScript | JavaScript に型（値の種類のルール）を足した言語。Next.js の標準 |
| Turbopack | コードをまとめる道具（バンドラー）。webpack も同じ種類の道具 |
| net/http | Go の標準ライブラリにある Web サーバー用の部品 |
| PATH | コマンドを探しに行く場所の一覧 |
| Go | Google が作ったプログラミング言語 |
| GET / POST など | リクエストの種類。GET は取得、POST は送信、OPTIONS は使える種類の問い合わせ、DELETE は削除 |
| JSON | データをやり取りするための文字の書き方 |
| curl | コマンドで Web にリクエストを送る道具 |
| ターミナル | コマンドを打ち込む画面 |
| next dev / build / start | 開発用サーバー / 公開用に変換 / 公開用サーバー |
| req/s | 1 秒あたりにさばいたリクエスト数 |
| 200 / 400 など | 応答の結果を表す番号（HTTP ステータス） |
| p50 / RSS | 応答時間の中央値 / 実際に使っているメモリ量 |
| 負荷テスト | たくさんのリクエストを送って速さを測ること |

- 設定ファイル `next.config.ts` の `experimental.goRoutes` を有効にして使います。
- Turbopack が必須で、webpack には対応しません。
- `next dev` と `next build` には Go 1.24 以上が必要です。
- ビルド時に、全 Go ルートが 1 つの実行ファイルにまとめられます。
- `next start` では Next.js 本体と Go の実行ファイルが別々に動きます。
- 実行ファイルはビルドしたマシンの OS（Linux など）と CPU 専用です。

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

3. プロジェクトの設定ファイル（package.json）を作ります。

```bash
npm init -y
```

4. Next.js と React（画面を作る部品）を入れます（手順 3 と合わせて約 11 秒）。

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

6. GET と POST に応える Go のルートを作ります。1 行目は `package route`、関数名は `GET` や `POST` にします。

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

7. URL の一部（`[slug]`）を取り出すルートを作ります。Go では `r.PathValue("slug")` で取れます。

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

9. ビルドします。`npx` は入れた道具を動かすコマンドです。Go の場所は PATH に足しました。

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

初回は部品の自動インストールも入り、全体で 25.3 秒でした。

10. Go を PATH から外した状態で、公開用サーバーを起動します。`<nodeのbin>` は Node.js（JavaScript を動かすソフト）のあるフォルダーです。

```bash
PATH=/usr/bin:/bin:<nodeのbin> npx next start -p 3456
```

11. 別のターミナルから curl で呼びます。

```bash
curl -i 'localhost:3456/api/hello?name=Taro'
```

### 結果

`next start` は `✓ Ready in 116ms` で起動し、全ルートが応答しました。**`next start` には Go が要りません。**

| リクエスト | 応答 |
|---|---|
| `GET /api/hello?name=Taro` | 200 `{"go":"go1.24.7","message":"Hello from Go!","name":"Taro"}` |
| `POST /api/hello`（JSON） | 201 `{"hello":"Hanako"}` |
| `POST /api/hello`（不正な本文） | 400 `Invalid request body` |
| `GET /api/items/abc` | 200 `Item abc` |
| `OPTIONS /api/hello` | 204、`allow: GET, HEAD, OPTIONS, POST` |
| `DELETE /api/hello` | 405 |

書いていない `OPTIONS` と `DELETE` には Next.js が自動で応答しました。405 は「使えない種類」の意味です。

ビルド時間です。初回は前回のビルド結果を消してから、2 回目はそのまま再ビルドしました。

| | 初回 | 2 回目 |
|---|---|---|
| Go あり | 14.76 秒（Compiled 12.2s） | 2.58 秒（Compiled 407ms） |
| Go なし | 4.16 秒（Compiled 1735ms） | 2.37 秒（Compiled 118ms） |

初回は約 10 秒延び、2 回目以降はほぼ差がありません。

速さは autocannon（同時接続 20・10 秒）で 2 回ずつ測りました。

| ルート | 1 回目 | 2 回目 | p50 |
|---|---|---|---|
| Go | 4,658.7 req/s | 5,029.64 req/s | 3ms |
| TypeScript | 1,262.28 req/s | 1,506.1 req/s | 12〜15ms |

**Go が TypeScript の約 3.3〜3.7 倍（平均で約 3.5 倍）をさばきました。** 負荷をかける側も同じマシンで、処理も単純なので参考値です。

生成物とメモリの実測です。

- ビルド結果のフォルダー `.next/server/` にできた `go-routes-` で始まる実行ファイルは 8,559,445 バイトでした。ほかのファイルに頼らず動く Linux 用です。
- 追加の部品を使わない今回のコードでは、Go の部品一覧ファイル（go.mod）は不要でした。
- `.next` 全体は Go ルートありで 44MB、なしで 22MB でした。
- 負荷テスト後の使用メモリ（RSS）は、Next.js 本体が 285,636KB、Go の実行ファイルが 12,296KB でした。

`next dev` では、`route.go` を書き換えると次のリクエストから反映されました。応答は初回 1055ms、2 回目 13ms、編集後 28ms です。壊すと HTTP 500 とファイル名・行・列つきのエラーが出ました。

```text
⨯ ./app/api/items/[slug]/route.go:9:17
Error: Go compiler error: undefined: undefinedVar
```

うまくいかなかった点もあります。Go が PATH に無いと `next build` は失敗し、Turbopack の異常停止（panic）として出ました。

```text
FATAL: An unexpected Turbopack error occurred. A panic log has been written to /tmp/next-panic-....log
TurbopackInternalError: Go not found on PATH; install Go 1.24 or newer or use --go
```

原因は Go が見つからないだけです。`TURBOPACK_GO=` の後に Go の場所を書くと成功しました。

```bash
PATH=/usr/bin:/bin:<nodeのbin> TURBOPACK_GO=/usr/local/go/bin/go npx next build
```

Vercel のサービス上で動かすことは試していません。

## まとめ

- `experimental.goRoutes` を有効にすると、net/http と同じ書き方の `route.go` で API を書けます。
- Go ルートは 1 つの実行ファイルになり、`next start` に Go は不要です。ただしビルドしたマシンの OS と CPU 専用です。
- 簡易測定では Go が TypeScript の約 3.3〜3.7 倍のリクエストをさばき、初回ビルドは約 10 秒延びました。
- 本番は正式版を待ち、まずは手元の小さなプロジェクトで `route.go` を 1 つ置いて試してください。

## 参考リンク

- [Next.js 16.5（Next.js 公式ブログ）](https://nextjs.org/blog/next-16-5)
- [route.go（Next.js 公式ドキュメント）](https://nextjs.org/docs/app/api-reference/file-conventions/route-go)
- [Publickey の Next.js 16.5 Go サポートの記事](https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html)

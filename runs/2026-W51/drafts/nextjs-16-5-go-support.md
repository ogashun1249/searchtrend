---
title: Next.js 16.5のGoサポートを試した：route.goと性能の実測
slug: nextjs-16-5-go-support
date: 2026-12-14
description: Next.js 16.5の実験的機能「Go Route Handler」を実際に動かし、route.goの書き方、ビルド時間と生成物、TypeScript版との速度差、Goが無い環境でのハマりどころを初心者向けにやさしく解説します。
category: web
tags: [next.js, go, typescript, バックエンド]
sources:
  - https://nextjs.org/blog/next-16-5
  - https://nextjs.org/docs/app/api-reference/file-conventions/route-go
  - https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html
verify_dir: runs/2026-W51/verify/nextjs-16-5-go-support
---

Next.js（Web アプリを作るための土台）16.5 で、サーバー（データを返す側のコンピューター）の処理の一部を Go という言語で書けるようになりました。Next.js を学び始めた人にも、新しい技術を早く試したいエンジニアにも関係する変更です。この記事では、実際に手元で動かして、書き方・速さ・つまずく点を確かめた結果をまとめます。用語はできるだけ一言ずつ説明しながら進めます。

> **この記事でわかること**
> - Next.js 16.5 では `route.go` というファイルを置くと、API（データを返す窓口）を Go で書けるようになった（実験的機能＝まだお試し中）
> - 手元の簡易測定では、Go 版が TypeScript（Next.js でふだん使う言語）版の約 3.3〜3.7 倍のリクエスト（サーバーへの「お願い」）をさばいた
> - 今は個人開発や検証で試す段階。本番での利用は公式も勧めていない

## まず、ひとことで言うと

Next.js は、Web サイトを作るための「キッチン」のようなものです。これまでこのキッチンでは、JavaScript という一つの言葉を話す料理人だけが働けました。Next.js 16.5 からは、Go という別の言葉を話す料理人も、一部の料理を担当できるようになりました。しかも Go の料理人の料理は開店前に作り置きできるので、お店を開けてからは Go 用の道具を置いておかなくても出せます。まだ「お試し営業」の段階なので、大事なお客さん向けに使うのは早い、という位置づけです。

## 何が起きたか

まず、登場する言葉を整理します。

- **Next.js**: Web サイトや Web アプリを作るためのフレームワーク（よく使う機能をまとめた土台）です。
- **TypeScript**: JavaScript に「型」（値の種類のルール）を足した言語です。Next.js では普通これで書きます。
- **Go**: サーバーの処理などに使われるプログラミング言語です。
- **ルートハンドラー（Route Handler）**: URL ごとの処理を書く場所です。`app/api/hello/route.ts` のように、ファイルの場所がそのまま URL になります。
- **API**: 画面ではなく、データ（JSON という形式の文字など）を返す窓口のことです。

Next.js 16.5 では、このルートハンドラーを Go で書ける機能が入りました。ファイル名は `route.go` です。公式ブログとドキュメントでは、この機能は実験的（experimental、まだお試し中）な扱いです。

公式ブログで Next.js 16.5 が発表されたのは 2026年12月2日です。国内では Publickey が 2026年12月7日に、Next.js 16.5 で Go を使った Web アプリ開発ができるようになったことを報じました。npm（JavaScript の部品を配る仕組み）で公開されている `next` の最新版は、2026年12月14日の時点で 16.5.1 です。更新は 2026年12月14日 08:59（日本時間）でした。

公式ドキュメントに書かれている主な前提は次のとおりです。

- `next.config.ts`（Next.js の設定ファイル）の `experimental.goRoutes` を有効にして使う
- Turbopack が必須で、webpack には対応しない（どちらもコードをまとめる道具「バンドラー」です）
- `next dev`（開発用の起動）と `next build`（公開用の準備）には Go 1.24 以上が必要
- 本番環境での利用は勧めていない
- クロスコンパイル（別の OS や CPU 向けに作ること）には対応しない

### もう一歩くわしく

Go のルートは常に動的に実行（アクセスのたびにその場で処理すること）されます。ドキュメントによると、ISR（一定時間ごとにページを作り直す仕組み）は効きません。上級者向けの `generateStaticParams`（前もってページを作る URL を決める関数）や `revalidate`（作り直す間隔の設定）も同じです。この点は今回は確かめていません。

## なぜ話題になっているか

Next.js はこれまで、サーバー側のコードも JavaScript か TypeScript で書くのが前提でした。そこに Go という別の言語が公式に加わります。筆者は、Next.js にとって大きな方向転換だと見ています。

Publickey は、Next.js が今後 Go のようなコンパイル言語（実行前に機械向けの形へ変換しておく言語）も支える方向に進化していく見通しだと伝えています。また、Vercel（Next.js の開発元）が示した数値も紹介しています。200 回のリクエストで使った CPU 時間（計算に使った時間）が、Go では TypeScript の 5 分の 1 程度だった、というものです。ただし、これは Vercel 側の数字です。今回の検証では CPU 時間は測らず、代わりに応答の速さを手元で測りました。

一方、今週集めた Qiita の上位記事と Reddit（r/ClaudeAI）の上位投稿には、この話題を扱ったものは入っていませんでした。日本語で動かした記録がまだ少ない、新しい話題です。

## 実際に試してみた

### 環境

- Linux x86_64（4 コア）
- Node.js v22.23.5、npm 10.9.9
- Next.js v16.5.1、react / react-dom 19.3.1
- Go 1.24.7（linux/amd64）
- 負荷テストツール autocannon v9.0.0

### 手順

create-next-app（ひな形を作るコマンド）は使わず、npm（JavaScript の部品を入れる道具）で一つずつ用意しました。作業用のフォルダー（今回は `app-go`）の中で、次の順に進めます。

1. 空のプロジェクトを作ります。次のコマンドは、設定ファイル `package.json` をひな形のまま作るものです。

   ```bash
   npm init -y
   ```

2. Next.js と、画面の部品を作る React を入れます。

   ```bash
   npm i next@16.5.1 react@latest react-dom@latest
   ```

   next 16.5.1 と react / react-dom 19.3.1 が入りました。手順 1 と合わせて約 11 秒でした。

3. 入ったバージョンを確かめます。

   ```bash
   npx next --version
   ```

   `Next.js v16.5.1` と表示されました。

4. 設定ファイル `next.config.ts` を作ります。次の中身は、Go のルートを使う機能をオンにするものです。

   ```ts
   // next.config.ts
   import type { NextConfig } from 'next'

   const nextConfig: NextConfig = {
     experimental: { goRoutes: true },
   }

   export default nextConfig
   ```

5. `app/api/hello/route.go` を作ります。次のコードは、GET（データを取りに来る）と POST（データを送ってくる）の 2 種類のリクエストに応えるものです。

   ```go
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

   決まりは 2 つだけです。1 行目は `package route` にします。関数名は `GET` や `POST` のように、受けたいリクエストの種類にします。

6. `app/api/items/[slug]/route.go` を作ります。次のコードは、URL の中で変わる部分（動的セグメント。ここでは `[slug]`）を取り出して返すものです。

   ```go
   // app/api/items/[slug]/route.go
   package route

   import (
   	"fmt"
   	"net/http"
   )

   func GET(w http.ResponseWriter, r *http.Request) {
   	fmt.Fprintf(w, "Item %s\n", r.PathValue("slug"))
   }
   ```

   Go では `r.PathValue("slug")` で取り出します。10 行で済みました。

7. 比べるために、手順 5 と同じ処理を TypeScript で `app/api/hello-ts/route.ts` に書きます。

   ```ts
   // app/api/hello-ts/route.ts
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

8. ビルド（書いたコードを公開できる形に変換する作業）をします。今回は Go を `/usr/local/go/bin` に入れていたので、その場所を PATH（コマンドを探す場所の一覧）に足して実行しました。Go がふだんから使える状態なら `npx next build` だけで構いません。

   ```bash
   PATH=/usr/local/go/bin:$PATH npx next build
   ```

   ログには次のように表示されました。

   ```text
   ▲ Next.js 16.5.1 (Turbopack)
   - Experiments (use with caution):
     ✓ goRoutes
   ✓ Compiled successfully in 20.2s
   Route (app)
   ┌ ○ /
   ├ ○ /_not-found
   ├ ƒ /api/hello
   ├ ƒ /api/hello-ts
   └ ƒ /api/items/[slug]
   ```

   `goRoutes` の行は「実験的機能を使っています」という表示です。Go のルートも TypeScript のルートも、同じ `ƒ (Dynamic)` として並びました。

9. 公開用のサーバーを、ポート（窓口の番号）3456 で起動します。

   ```bash
   npx next start -p 3456
   ```

   `✓ Ready in 116ms` と表示され、すぐに使える状態になりました。

10. 別のターミナルで、curl（コマンドで URL にアクセスする道具）を使って Go のルートを呼びます。

    ```bash
    curl -i 'localhost:3456/api/hello?name=Taro'
    ```

    `HTTP/1.1 200 OK`（200 は「成功」の番号）と、`{"go":"go1.24.7","message":"Hello from Go!","name":"Taro"}` が返りました。

Go の SDK（Go から Next.js の機能を使うための部品）は、npm の `next` パッケージの中（`node_modules/next/go/`）に入っていました。SDK を使わない `route.go` だけなら、`go.mod`（Go のプロジェクト設定ファイル）は要りません。実際に `go.mod` なしでビルドでき、ビルド後も作られませんでした。

### ほかの呼び方の結果

手順 10 と同じように、ほかの呼び方も試しました。ヘッダー（応答に付く付帯情報）は一部を省略しています。

```text
$ curl -i -X POST -H 'content-type: application/json' -d '{"name":"Hanako"}' localhost:3456/api/hello
HTTP/1.1 201 Created
{"hello":"Hanako"}

$ curl -i -X POST -d 'xx' localhost:3456/api/hello
HTTP/1.1 400 Bad Request
Invalid request body

$ curl -i localhost:3456/api/items/abc
HTTP/1.1 200 OK
Item abc

$ curl -i 'localhost:3456/api/hello-ts?name=Taro'
HTTP/1.1 200 OK
{"message":"Hello from TypeScript!","node":"v22.23.5","name":"Taro"}

$ curl -i -X OPTIONS localhost:3456/api/hello
HTTP/1.1 204 No Content
allow: GET, HEAD, OPTIONS, POST

$ curl -i -X DELETE localhost:3456/api/hello
HTTP/1.1 405 Method Not Allowed
```

すべてのルートが期待どおりに応答しました。`OPTIONS`（使える種類を問い合わせる）には自動で `204` と `allow` ヘッダーが返りました。書いていない `DELETE` には `405`（その種類は受け付けない）が返ります。

Go と TypeScript の書き方の違いは次の 3 点です。

- TypeScript は `Request` を受け取り `Response` を返します。Go は `w` に書き込み、戻り値はありません。
- ステータスコード（結果を表す番号。201 は「作成した」）の指定は、TypeScript が `{ status: 201 }`、Go が `w.WriteHeader(http.StatusCreated)` です。
- 関数の形は Go の標準ライブラリ net/http（Web サーバー用の部品）と同じです。Go で Web サーバーを書いたことがある人なら、新しく覚えることはほとんどありません。

### 補足：Go 無しでも動くか確かめた方法

検証のため、手順 9 の起動は Go を PATH から外した状態で行いました。`<nodeのbin>` は Node.js が入っているフォルダーです。

```bash
PATH=/usr/bin:/bin:<nodeのbin> npx next start -p 3456
```

この状態でも、上の結果はすべて同じでした。つまり、**`next start` には Go が要りません**。Go のコードはビルドのときに実行ファイル（そのまま動くプログラム）になっています。そのため、公開するサーバーに Go を入れる必要はありません。

#### もう一歩くわしく：生成物の中身

ビルド後の `.next/server` には、`go-routes-<ハッシュ>`（ハッシュは中身から作る識別用の文字列）という実行ファイルが 1 つできていました。

- サイズは 8,559,445 バイト（約 8.2MB）
- 静的リンク（必要な部品をすべて中に含んだ形）の ELF（Linux の実行ファイル形式）で、デバッグ情報つき
- go1.24.7 でビルドされたもの

2 つの Go ルートは、この 1 つの実行ファイルにまとめられていました。各ルートのフォルダーには `route.native.json` が置かれ、どの実行ファイルを使うかが書かれています。

```json
{"executable":"go-routes-ab8be931b778691f6575f018ed2e9924","goos":"linux","goarch":"amd64","config":{},"route":"/api/hello"}
```

`goos` と `goarch` のとおり、実行ファイルはビルドしたマシンの OS と CPU 向けです。Mac でビルドして Linux サーバーに置く、といった使い方はできないと考えてください。

`next start` で動かすと、`next-server` と `go-routes-<ハッシュ>` は別のプロセス（動いているプログラムの単位）になっていました。RSS（実際に使っているメモリの量）は次のとおりです。

| | next-server | go-routes |
|---|---|---|
| 起動直後 | 122,292KB | 6,216KB |
| ベンチ後 | 285,636KB | 12,296KB |

Go のルートを使っても `next-server` は無くなりません。`next-server` は TypeScript のルートを処理するほか、Go へのリクエストも中継しています。なお、TypeScript だけの構成のメモリは測っていないので、Go と TypeScript のメモリの比較はできていません。

`.next` フォルダー全体は、Go ルートありで 44MB でした。同じアプリから `route.go` を 2 つ消すと 22MB です。増えた 22MB のうち約 8.6MB は `.next/server` の増加（13MB 対 4.4MB）で、ほぼ Go の実行ファイルの分です。残りは `.next/cache` の増加（31MB 対 17MB）でした。つまり、デプロイ（作ったアプリを公開用のサーバーに置くこと）する側で増えるのは主に実行ファイルの分（`.next/server` で約 8.6MB）で、残りはビルドキャッシュ（再ビルドを速くするための保存データ）の分です。

### 結果 1: ビルド時間

`.next` と Go のビルドキャッシュを消した「cold（初回相当）」と、そのまま再ビルドした「warm（2 回目以降）」を測りました。

| | cold | warm |
|---|---|---|
| Go あり | 14.76 秒（Compiled 12.2s） | 2.58 秒（Compiled 407ms） |
| Go なし | 4.16 秒（Compiled 1735ms） | 2.37 秒（Compiled 118ms） |

初回は約 10 秒の差が出ました。Go の標準ライブラリのコンパイル（変換）分と見ています。2 回目以降はキャッシュが効くので、差はほとんどなくなります。

CI（コードを自動でビルド・テストする仕組み）で毎回キャッシュが空になる構成だと、この 10 秒前後が毎回かかります。

### 結果 2: 速さの比較

autocannon で、同時接続 20、10 秒の負荷を 2 回ずつかけました（`-c 20 -d 10`）。req/s は「1 秒あたりにさばいたリクエストの数」で、大きいほど速いという意味です。

| ルート | 1 回目 | 2 回目 | p50（中央値） |
|---|---|---|---|
| Go（/api/hello） | 4,658.7 req/s | 5,029.64 req/s | 3ms |
| TypeScript（/api/hello-ts） | 1,262.28 req/s | 1,506.1 req/s | 12〜15ms |

この環境では、Go のルートが TypeScript の約 3.3〜3.7 倍（平均どうしで約 3.5 倍）のリクエストをさばきました。p50 は「半分のリクエストがこの時間以内に返った」という値です。

#### もう一歩くわしく：数字の読み方

負荷をかける側も、同じ 4 コアのマシンで動いています。処理も JSON を返すだけの単純なものです。実際のアプリでの差を示すものではなく、参考値として見てください。

### 結果 3: 開発中の使い心地

`next dev` で `route.go` を書き換えると、次のリクエストから新しいコードの結果に変わりました。応答時間は、初回リクエストが 1055ms、2 回目が 13ms、編集後が 28ms でした。

わざと未定義の変数を入れてコードを壊すと、HTTP 500（サーバー側でエラーが起きたという番号）とともに、ファイル名・行・列つきのエラーが出ました。

```text
⨯ ./app/api/items/[slug]/route.go:9:17
Error: Go compiler error: undefined: undefinedVar
> 9 | 	fmt.Fprintf(w, undefinedVar, "Edited item %s\n", r.PathValue("slug"))
    |                ^
```

TypeScript のエラーと同じようにコード枠で表示されるので、どこが悪いかはすぐ分かります。元に戻すと 200 に戻りました。

### うまくいかなかった点：Go が PATH に無いと build が panic（異常停止）する

Go を PATH から外して `next build` を実行すると、ビルドは失敗しました。失敗すること自体は想定どおりです。ただ、エラーの出方が分かりにくいものでした。

```text
FATAL: An unexpected Turbopack error occurred. A panic log has been written to /tmp/next-panic-....log
> Build error occurred
TurbopackInternalError: Go not found on PATH; install Go 1.24 or newer or use --go
```

「FATAL」「panic（プログラムが異常停止すること）」と出るので、一見 Next.js 自体の不具合に見えます。実際は「Go が見つからない」という設定の問題です。CI でこのログを見たら、まず Go が入っているかを疑ってください。

PATH を変えにくい環境では、環境変数（コマンドに渡す設定値）`TURBOPACK_GO` で Go の場所を指定できました。次のコマンドは、Go を PATH から外したまま、Go の場所だけを教えてビルドするものです。

```bash
PATH=/usr/bin:/bin:<nodeのbin> TURBOPACK_GO=/usr/local/go/bin/go npx next build   # 成功
```

この指定で、ビルドは成功しました。

### そのほか気づいた点

- 型定義パッケージが無い状態で初めて build すると、`@types/react` と `@types/node` が自動で入り、25.3 秒かかりました。上のビルド時間の表は、そのあとに測り直した値です。
- `next dev` を初めて起動すると、プロジェクト直下に `AGENTS.md`（AI エージェント向けの説明ファイル）が自動で作られました。

## 使いどころと注意点

**今すぐ試してよい人**は、次のような人です。

- 個人開発や検証用のプロジェクトで、Go の処理を Next.js の API として出したい人
- すでに持っている Go の知識を、Next.js の中でそのまま使いたい人
- 重い処理を Go に置き換えたときの効果を、自分の環境で測りたい人

書き方は net/http そのままなので、学ぶ手間は小さいです。今回の単純な処理では、応答の速さにはっきり差が出ました。

**本番での利用は待つべき**です。理由は次のとおりです。

- 実験的機能で、公式ドキュメントも本番利用を勧めていません。
- Turbopack 必須で、webpack を使っているプロジェクトでは使えません。
- ビルドしたマシンと同じ OS・CPU でしか動きません。クロスコンパイルには非対応です。

#### もう一歩くわしく：公式ドキュメントにある制約

- Go のルートは常に動的実行で、ISR や `revalidate` は効きません（未検証）。
- すべての Go ルートが 1 つのプロセスで動きます。そのため `init` 関数（起動時に一度だけ動く関数）やグローバル変数（どこからでも使える変数）は全ルートで共有されます。
- 外部の Go モジュール（他の人が作った Go の部品）はビルド時にダウンロードされません。事前にモジュールキャッシュ（手元に保存した部品置き場）に入れておく必要があります（今回は外部依存がなく未検証）。

CI に組み込むなら、Go 1.24 以上を入れるステップと、Go のビルドキャッシュを残す設定をセットで考えるとよいでしょう。今回は、Vercel へのデプロイ、`proxy.go`（今回扱っていない別の機能）、ストリーミング応答（データを少しずつ送る返し方）は試していません。Vercel 上での動き方は、公式ブログとドキュメントで確認してください。

### よくある疑問

**Q. TypeScript をやめて、全部 Go で書く必要がありますか？**
A. いいえ。今回のように、Go のルートと TypeScript のルートは同じアプリの中に並べられます。必要な所だけ Go にできます。

**Q. 公開するサーバーにも Go を入れる必要がありますか？**
A. `next start` には不要でした。Go が必要なのは `next dev` と `next build` のときです。ただし、ビルドしたマシンと同じ OS・CPU のサーバーで動かす必要があります。

**Q. 「FATAL」「panic」と出てビルドが止まりました。壊れていますか？**
A. Go が見つからないだけのことがあります。メッセージに `Go not found on PATH` があれば、Go 1.24 以上を入れるか、`TURBOPACK_GO` で場所を指定してください。

## まとめ

- Next.js 16.5 では `experimental.goRoutes` を有効にすると、`route.go` で API を書けます。書き方は Go 標準の net/http と同じです。
- 全 Go ルートは 1 つの実行ファイルにまとまり、`next start` には Go が要りません。ただし実行ファイルはビルドしたマシンの OS・CPU 専用です。
- 手元の簡易測定では、Go のルートが TypeScript の約 3.3〜3.7 倍（平均で約 3.5 倍）のリクエストをさばきました。一方、初回ビルドは約 10 秒延びました。
- Go が PATH に無いと Turbopack の panic としてビルドが落ちます。`TURBOPACK_GO` で場所を指定できます。
- 実験的機能なので、今は検証用にとどめ、本番での利用は正式版を待つのが無難です。

## 参考リンク

- [Next.js 16.5（Next.js 公式ブログ）](https://nextjs.org/blog/next-16-5)
- [route.go（Next.js 公式ドキュメント）](https://nextjs.org/docs/app/api-reference/file-conventions/route-go)
- [Publickey の Next.js 16.5 Go サポートの記事](https://www.publickey1.jp/blog/26/nextjs_165gowebaijsts.html)

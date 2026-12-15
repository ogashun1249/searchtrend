---
title: Web Install API を Chromium 158 で試す｜navigator.install とエラー条件
slug: web-install-api-chrome-158
date: 2026-12-16
level: 初級
description: Chromium 158 で Web Install API の navigator.install() と <install> 要素を動かし、インストール成功までの手順と、DataError など失敗時の例外の条件を実測でまとめました。
category: web
tags: [web-install-api, pwa, chrome, javascript]
sources:
  - https://blogs.windows.com/msedgedev/2026/12/10/making-the-web-a-better-place-to-discover-and-install-apps/
  - https://www.publickey1.jp/blog/26/webweb_install_apichromeedge.html
  - https://developer.mozilla.org/docs/Web/API/Navigator/install
  - https://developer.chrome.com/docs/modern-web-guidance/guides/pwa/install-web-app
verify_dir: runs/2026-12-16/verify/web-install-api-chrome-158
---

> **この記事のポイント**
> - Web サイトに「アプリとしてインストール」ボタンを、JavaScript 1行か `<install>` タグで置けるようになりました。
> - Chromium 158 ではフラグなしで動き、ボタンから呼ぶとインストールまで完了しました。失敗理由は例外名で区別できます。
> - 自分のサイトを PWA として配っている人が、独自のインストール案内を作るときに使えます。

## 解説：Web サイトから直接「インストール」を呼べる API

Web Install API は、Web サイトをパソコンのアプリのようにインストールさせるための API です。Microsoft Edge の公式ブログが 2026年12月10日に発表し、Edge と Chrome の 158 以降で既定で有効になったと伝えました。Publickey も12月15日に取り上げています。

使い方は2通りあります。JavaScript から `navigator.install()` を呼ぶ方法と、HTML に `<install>` 要素を置く方法です。

筆者は Playwright 同梱の Chromium 158.0.8127.88 で試しました。追加のフラグなしで、どちらの方法も使えました。

## 技術のしくみ：manifest の id とユーザー操作が条件

| 用語 | 意味 |
|---|---|
| PWA | インストールしてアプリのように使える Web サイト |
| Web App Manifest | アプリ名やアイコンを書いた JSON ファイル |
| manifest の `id` | アプリを見分けるための名前。manifest に書く |
| secure context | HTTPS か localhost で開いたページ |
| ユーザー操作（user activation） | クリックやキー入力の直後の状態 |
| Promise / reject | 結果を後で返すしくみ / 失敗として返すこと |
| オリジン | `http://localhost:8001` のような「方式＋ホスト＋ポート」の組 |
| iframe | ページの中に埋め込んだ別のページ |
| Playwright | ブラウザを自動で操作するテストツール |
| headless / headed | 画面を出さずに / 出してブラウザを動かすこと |
| Xvfb | 画面のない Linux で使う仮想ディスプレイ |
| 永続プロファイル | 閉じても中身が残る通常のブラウザ設定 |
| E2E テスト | 画面操作を自動で再現する通しのテスト |
| リダイレクト | アクセスした URL から別の URL へ転送されること |
| Content-Type | サーバーが返すファイルの種類の表示 |
| Permissions-Policy | ページで使える機能をサーバー側で制限する設定 |

手元で見た流れは次の通りです。

1. ボタンのクリックなど、ユーザー操作の直後に `navigator.install()` を呼ぶ
2. ブラウザがページの manifest を読み、`id` があるか確かめる
3. 「Install app」ダイアログが出る
4. Install を押すと Promise が成功で返り、キャンセルすると `AbortError` で返る

筆者の Chromium 158 では、失敗はすべて Promise の reject で返ってきました。一方 MDN には、`InvalidStateError` などは同期的に throw されると書かれています。`try` / `catch` の中で `await` すれば、どちらでも捕まえられます。

| 例外名 | 起きた条件（実測） |
|---|---|
| `NotAllowedError` | クリックなしで呼んだ（ページ読み込み時など） |
| `DataError` | manifest に `id` がない、manifest がない、manifest の URL が 404 |
| `TypeError` | 引数の形が不正（`install({})` など）。0〜1ms で即座に返る |
| `InvalidStateError` | iframe の中から呼んだ |
| `AbortError` | ダイアログでキャンセルした |

## 実践：localhost でインストールボタンを動かす

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Linux 6.18.44 |
| ブラウザ | Chromium 158.0.8127.88（Playwright 1.63.0 同梱） |
| Node.js | v22.23.5（配信用サーバー） |
| 画面 | Xvfb（xvfb-run）上で headed 実行 |
| その他 | Python 3.13.18（ダイアログ操作の自動化だけに使用） |

Edge と Chrome 本体では試していません。Edge ブログによれば Chrome も 158 以降で既定で有効です。手元ではシークレット扱いだとインストールできなかったので、通常ウィンドウで開いてください。

### 手順

1. アイコン用に 192x192 の PNG を `public/icon.png` として置きます。

2. manifest を作ります。`id` を必ず入れます。

```{ .json title="public/manifest.json" }
{ "id": "/", "name": "Install Demo", "start_url": "/", "display": "standalone",
  "icons": [{ "src": "/icon.png", "sizes": "192x192", "type": "image/png" }] }
```

3. ページを作ります。機能があるときだけボタンを見せ、結果を画面に出します。

```{ .html title="public/index.html" }
<!doctype html><meta charset="utf-8"><title>Install Demo</title>
<link rel="manifest" href="/manifest.json">
<button id="btn" hidden>アプリをインストール</button>
<install id="el">この環境では install 要素が使えません</install>
<pre id="log"></pre>
<script>
const log = (m) => (document.querySelector('#log').textContent += m + '\n');
if (typeof Navigator.prototype.install === 'function') {
  const btn = document.querySelector('#btn');
  btn.hidden = false;
  btn.addEventListener('click', async () => {
    try {
      await navigator.install();            // 現在のページ(manifest の id 必須)をインストール
      log('installed');
    } catch (e) {
      log(`${e.name}: ${e.message}`);       // AbortError / DataError / NotAllowedError ...
    }
  });
}
document.querySelector('#el').addEventListener('installresult', (e) => log('installresult: ' + e.result));
</script>
```

4. 配信用の小さなサーバーを作ります。8002 番は別オリジンの確認用です。

```{ .js title="server.js" }
// node server.js : 8001(本体) と 8002(別オリジン) で同じファイルを配信
const http = require('http'), fs = require('fs'), path = require('path');
const types = { '.html': 'text/html', '.json': 'application/manifest+json', '.png': 'image/png' };
for (const port of [8001, 8002]) {
  http.createServer((req, res) => {
    const p = path.join(__dirname, 'public', new URL(req.url, 'http://x').pathname.replace(/\/$/, '/index.html'));
    fs.readFile(p, (e, buf) => {
      if (e) { res.writeHead(404); return res.end('not found'); }
      res.writeHead(200, { 'Content-Type': types[path.extname(p)] || 'application/octet-stream' });
      res.end(buf);
    });
  }).listen(port, () => console.log('listening', port));
}
```

5. サーバーを起動します。

```bash
node server.js
```

6. ブラウザで `http://localhost:8001` を開き、「アプリをインストール」ボタンを押します。localhost は HTTP でも secure context です。

7. 別サイトのアプリを入れるなら、クリック処理の中で次のように呼びます。

```js
await navigator.install({ manifest: 'http://127.0.0.1:8002/manifest.json' });
```

### 結果

| 試したこと | 結果 |
|---|---|
| 機能検出 | `'install' in navigator` が true。`<install>` は `HTMLInstallElement` |
| ボタン → Install を押す | Promise が成功し `installed`。押してから **289ms で完了**（1回の実測） |
| ボタン → Escape | `AbortError: The user aborted a request.` |
| インストール済みで再実行 | 「Select an app to open」ダイアログが出た |
| `<install>` → Escape | `installresult` イベントの `result` が `"aborted"` |
| 別オリジン（127.0.0.1:8002） | 先に「Be able to install web apps」の許可プロンプト。Allow 後に「from: localhost:8001」付きのダイアログ |
| iframe 内から | `InvalidStateError` |

`<install>` は子要素のテキストが出ず、102x39px の標準ボタン「Install」になりました。

ここで少し詰まりました。`<install>` は表示直後のクリックを無視します。手元では 0ms と 200ms 後のクリックは反応せず、500ms 後からダイアログが開きました。誤クリック防止の待ち時間と見ていますが、境界は詰めていません。

自動テストではもっと詰まりました。

- Playwright 既定の `newContext()` はシークレット扱いで、「Web app installs aren't supported in Incognito mode」と出ます。`launchPersistentContext` が必要でした。
- headless では **ダイアログが見えないまま Promise が返りません**。`DataError` のはずのケースも8秒以上 pending で、`TypeError` だけが返りました。
- ダイアログは Playwright から押せないので、Xvfb 上で OS レベルのクリックを送りました。

HTTPS での別オリジン指定、リダイレクト時、Permissions-Policy で禁止したときの挙動は未確認です。Chrome の公式ガイドには、別オリジンの manifest は HTTPS でリダイレクトなし、JSON の Content-Type が条件とあります。

## まとめ

- 既存の PWA に組み込むなら、`catch` で `e.name` を見て案内文を分けておくと親切です。
- E2E テストを書くなら、headed と永続プロファイル、それにタイムアウトを最初から用意してください。
- まずは自分の manifest に `id` があるか確かめ、手順1〜6をなぞって、Chrome 158 以降の通常ウィンドウでボタンを押してみてください。

## 参考リンク

- [Microsoft Edge Blog（2026-12-10）](https://blogs.windows.com/msedgedev/2026/12/10/making-the-web-a-better-place-to-discover-and-install-apps/)
- [Publickey の記事（2026-12-15）](https://www.publickey1.jp/blog/26/webweb_install_apichromeedge.html)
- [MDN: Navigator.install()](https://developer.mozilla.org/docs/Web/API/Navigator/install)
- [Chrome for Developers: install-web-app ガイド](https://developer.chrome.com/docs/modern-web-guidance/guides/pwa/install-web-app)

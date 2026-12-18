---
title: Web Install APIを試す 使える条件とエラーを実測
keyword: Web Install API
slug: web-install-api-navigator-install
date: 2026-12-15
updated: 2026-12-15
level: 初級
description: Chrome/Edge 158 で既定有効になった Web Install API を Chromium 158 で動かし、使える条件、エラーの種類、beforeinstallprompt との違いを実測で確かめました。
category: web
tags: [web install api, pwa, chrome, edge, javascript]
stack: [Web Install API, Chromium 158, Web App Manifest, Node.js 22, Playwright 1.63]
sources:
  - https://blogs.windows.com/msedgedev/2026/12/10/making-the-web-a-better-place-to-discover-and-install-apps/
  - https://www.publickey1.jp/blog/26/webweb_install_apichromeedge.html
  - https://developer.mozilla.org/docs/Web/API/Navigator/install
  - https://developer.mozilla.org/docs/Web/API/Window/beforeinstallprompt_event
verify_dir: runs/2026-12-15/verify/web-install-api-navigator-install
---

> **この記事のポイント**
> - ボタンのクリック処理から `navigator.install()` を呼ぶだけで、{{PWA|インストールしてアプリのように使える Web サイト}} のインストール確認を出せるようになりました。
> - Chromium 158.0.8127.88 では{{フラグ|試験中の機能を手動で有効にするブラウザの設定。chrome://flags などで切り替える}}なしで動き、成功時は `{}`、キャンセル時は `AbortError` が返りました。
> - PWA に「インストール」ボタンを置きたい開発者が、今すぐ試せます。

## 解説：ボタン1つで PWA をインストールできる API

Microsoft Edge の開発者ブログが 2026年12月10日、Web Install API が Chrome と Edge の 158 以降で既定で有効になったと発表しました。Publickey も日本語で報じています。

これまでサイト側は {{beforeinstallprompt|インストール可能になると届く従来のイベント}} が来るのを待つしかありませんでした。新しい API なら、ボタンを押した時点で確認ダイアログを出せます。

筆者は {{Playwright|ブラウザをプログラムから操作するツール}} 同梱の Chromium 158 で、使える条件とエラーの出方を一通り確かめました。Edge と Windows/macOS では試していません。

## 技術のしくみ：呼べる条件と返ってくるもの

![ボタンのクリックから Install ダイアログまでに、ブラウザが判定する条件と返る結果](fig:how-it-works)

ページは {{Web App Manifest|アプリ名、アイコン、id を書いた JSON ファイル}} を持ち、ボタンの処理から呼びます。条件を満たせば {{Promise|あとで成功か失敗が決まる非同期処理の結果}} が {{resolve|Promise が成功の値を持って終わること}} し、満たさなければ失敗で終わります。

呼び出し方は2通りです。

- 引数なし `navigator.install()` で、いま開いているページ自身をインストールする
- `{ manifest, manifestId }` を渡すと、別{{オリジン|URL のプロトコル、ホスト名、ポート番号の組み合わせ}}のアプリもインストールできる

手元で確かめた条件とエラーです。{{secure context|HTTPS か localhost で開いたページ}} で、直前に{{ユーザー操作|クリックなど、人が直前に行った操作}}がある時だけ使えました。{{about:blank|中身のない空のページ。新しいタブが最初に開く URL}} や localhost 以外の http では、`navigator.install` 自体がありません。

{{iframe|ページの中に別のページを埋め込む枠。HTML の iframe 要素で作る}} の中からは、クリックの有無に関係なく `InvalidStateError` でした。条件を調べる順番そのものは確かめていません。

| 状況 | 結果 |
|---|---|
| localhost 以外の http（検証では http://demo.test）、about:blank | `navigator.install` が `undefined` |
| 読み込み直後（クリックなし） | `NotAllowedError` |
| iframe の中 | `InvalidStateError` |
| `install({})` | `TypeError`（manifest が必須） |
| 壊れた manifest、id の不一致 | `DataError` |
| ダイアログで Cancel | `AbortError` |
| ダイアログで Install | `{}` で resolve |

意外だったのは、MDN が「同期的に投げる」としている `NotAllowedError` と `InvalidStateError` です。実測では同期の例外ではなく、Promise の {{reject|Promise が失敗で終わること}} で返りました。`await` を {{try/catch|エラーを受け止めて処理を続けるための JavaScript の構文}} で囲めば、どちらでも拾えます。

![従来の beforeinstallprompt と navigator.install の、インストールを始めるきっかけの違い](fig:before-after)

権限の扱いも2つで違います。自ページなら確認ダイアログ1回だけでした。別オリジンを指定すると「Be able to install web apps」という権限プロンプトが先に出ます。許可した後は `navigator.permissions.query({name:'web-app-installation'})` が `granted` になりました。

## 実践：manifest 付きページからインストールする

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Linux 6.18.44 x86_64 |
| ブラウザ | Google Chrome for Testing 158.0.8127.88（Playwright 同梱） |
| Node.js | v22.23.5（静的サーバー用） |
| Playwright | 1.63.0（自動確認用） |

### 手順

1. アプリ名とアイコンを書いた manifest を作ります。同じフォルダーに 192x192 の `icon.png` も置きます。手元の PNG を 192x192 に縮小すれば足ります。

```{ .json title="manifest.webmanifest" }
{
  "id": "/",
  "name": "Web Install Demo",
  "start_url": "/",
  "display": "standalone",
  "icons": [{ "src": "/icon.png", "sizes": "192x192", "type": "image/png" }]
}
```

2. ボタンと `<install>` 要素を置いたページを作ります。比較のため `beforeinstallprompt` も受け取ります。

```{ .html title="index.html" }
<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <title>Web Install API demo</title>
  <link rel="manifest" href="/manifest.webmanifest">
</head>
<body>
  <button id="btn">このアプリをインストール</button>
  <install id="el">非対応ブラウザ向けの代替表示</install>
  <pre id="log"></pre>
  <script>
    const log = (m) => (document.getElementById('log').textContent += m + '\n');
    log('navigator.install: ' + typeof navigator.install);
    document.getElementById('btn').addEventListener('click', async () => {
      if (!('install' in navigator)) return log('非対応');
      try {
        await navigator.install(); // 引数なし = いま開いているページ自身
        log('installed');
      } catch (e) {
        log(`${e.name}: ${e.message}`); // DataError / AbortError / NotAllowedError
      }
    });
    // 従来方式: ブラウザが条件を満たしたと判断したときだけ届くイベントを待つ
    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      log('beforeinstallprompt fired');
    });
  </script>
</body>
</html>
```

3. localhost で配信するサーバーを用意します。検証で使ったものを、ローカル確認専用として安全側に直しました。公開サーバーには使わないでください。

```{ .js title="serve.js" }
// ローカル確認専用。公開サーバーには使わない
const http = require('http'), fs = require('fs'), path = require('path');
const root = __dirname;
const types = { '.html': 'text/html', '.webmanifest': 'application/manifest+json', '.png': 'image/png' };
http.createServer((req, rsp) => {
  try {
    let p = decodeURIComponent(req.url.split('?')[0]); if (p === '/') p = '/index.html';
    const f = path.normalize(path.join(root, p));
    if (!f.startsWith(root + path.sep)) { rsp.writeHead(403); return rsp.end('forbidden'); }
    if (!fs.existsSync(f) || !fs.statSync(f).isFile()) { rsp.writeHead(404); return rsp.end('not found'); }
    rsp.writeHead(200, { 'content-type': types[path.extname(f)] || 'text/plain', 'access-control-allow-origin': '*' });
    fs.createReadStream(f).on('error', () => rsp.destroy()).pipe(rsp);
  } catch (e) {
    if (!rsp.headersSent) rsp.writeHead(400);
    rsp.end('bad request');
  }
}).listen(8123, '127.0.0.1');
```

元の版は、`..` を含む生のリクエストでフォルダーの外が読め、`/..` でサーバーが落ちました。上の版は {{127.0.0.1|自分の PC だけを指す IP アドレス。外の機械からは届かない}} だけで待ち受け、外は 403、ファイル以外は 404 を返します。

4. サーバーを起動します。

```bash
node serve.js
```

5. Chrome か Edge の 158 以降で http://localhost:8123/ を開き、ボタンを押します。

6. 別オリジンのアプリを入れる場合は、manifest の URL と id を渡します。検証では 8124 番ポートに同じアプリを置いて呼びました。

```js
await navigator.install({
  manifest: 'http://127.0.0.1:8124/manifest.webmanifest',
  manifestId: 'http://127.0.0.1:8124/',
});
```

### 結果

ページを開いたときのログです。新旧の仕組みが共存しています。

```text
navigator.install: function
beforeinstallprompt fired
```

| 操作 | 実際の表示と戻り値 |
|---|---|
| ボタン → Install | 「Install app」ダイアログ → **成功時は `{}` で resolve** |
| ボタン → Cancel | `AbortError: The user aborted a request.` |
| `<install>` をクリック | 同じ「Install app」ダイアログ |
| 別オリジン指定 | 権限プロンプト → Allow → 「from: localhost:8123」付きのダイアログ → `{}` |

`<install>` 要素は、JavaScript なしでブラウザ描画のボタンになり、`lang="ja"` では「インストール」と表示されました。中に書いた代替テキストは対応ブラウザでは出ません。非対応ブラウザでの見え方は未確認です。

自動テストでは少し詰まりました。

- Playwright の `newContext()` は{{シークレットモード|履歴を残さない窓。英語では Incognito}}扱いで、「Web app installs aren't supported in Incognito mode」が出て Promise が解決しません。`launchPersistentContext()` を使います。
- 既定の `chromium.launch()` は {{headless|画面を出さずにブラウザを動かすこと}} shell を起動します。この場合は `DataError` さえ返らず、Promise が保留のままでした。`headless: false` と `xvfb-run`（{{Xvfb|画面のない環境で使う仮想ディスプレイ}}の起動コマンド）で解決しました。
- ブラウザのダイアログは Playwright のキー操作では閉じられません。Xvfb 上で画面座標をクリックしました。

デスクトップのショートカットやアプリ窓など、OS 側への登録は確認していません。確認できたのは、プロファイルに `Web Applications/Manifest Resources` が作られたところまでです。

## まとめ

- Chromium 158 では、クリック処理から `navigator.install()` を呼ぶだけでインストール確認が出ました。
- `beforeinstallprompt` を待つ必要はありませんが、158 でも従来のイベントは届きます。
- 機能検出は `'install' in navigator` で済み、HTTPS か localhost でないと使えません。
- まずは既存の PWA に try/catch 付きのボタンを1つ足し、`AbortError` と `DataError` の扱いを決めておきましょう。
- 同じ Web 開発の話題として、[Next.js 16.5のGoサポートを試した：route.goと性能の実測](/articles/nextjs-16-5-go-support)も手元で動かして確かめています。

## 参考リンク

- [Making the web a better place to discover and install apps（Microsoft Edge Blog）](https://blogs.windows.com/msedgedev/2026/12/10/making-the-web-a-better-place-to-discover-and-install-apps/)
- [Web Install API の Chrome/Edge 対応（Publickey）](https://www.publickey1.jp/blog/26/webweb_install_apichromeedge.html)
- [Navigator: install() method（MDN）](https://developer.mozilla.org/docs/Web/API/Navigator/install)
- [Window: beforeinstallprompt event（MDN）](https://developer.mozilla.org/docs/Web/API/Window/beforeinstallprompt_event)

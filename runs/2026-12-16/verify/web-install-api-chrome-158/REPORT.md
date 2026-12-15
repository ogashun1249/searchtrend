---
topic: web-install-api-chrome-158
result: partial
environment: Linux 6.18.44 / Node.js v22.23.5 / Playwright 1.63.0 / Chromium 158.0.8127.88（Playwright 同梱、UA で確認）/ Xvfb（xvfb-run）/ Python 3.13.18（XTest 入力送信用）
---
## 試したこと
1. manifest（`id` あり）付きの小さな PWA を `http://localhost:8001`（別オリジン用に `:8002` も）で配信（example/server.js）
2. 機能検出: `navigator.install` と `<install>` 要素の DOM インターフェース（headless）
3. ユーザー操作なし（load 時）／クリックからの `navigator.install()` 呼び出し
4. manifest の不備（id なし、manifest なし、存在しない URL、manifestId 不一致、options の不正）での例外
5. 別オリジン manifest を渡す形、iframe 内からの呼び出し
6. headless / headed（Xvfb）・通常コンテキスト / headed・永続プロファイル の3通りで同じテスト（run.js）
7. headed＋永続プロファイルで、XTest（OS レベルのキー/クリック）を使ってダイアログを Cancel / Install し、実際にインストール完了まで確認（probe2.js）
8. `<install>` 要素をページ読み込み直後にクリックした場合と、待ってからクリックした場合の比較（probe3.js）

## 結果
- 機能検出: 動いた。`'install' in navigator === true`、`typeof Navigator.prototype.install === "function"`、`<install>` は `HTMLInstallElement`（HTMLUnknownElement ではない）。プロトタイプのプロパティは `manifestId, manifest, isValid, invalidReason, onvalidationstatuschange`。フォールバックの子テキストは描画されず（innerText ""）、102x39px のブラウザ標準ボタン「Install」が描画された。`navigator.permissions.query({name:'web-app-installation'})` は `prompt`。
- ユーザー操作なし: load イベント内で呼ぶと Promise が reject。出力:
  `NotAllowedError: Failed to execute 'install' on 'Navigator': Unable to install app. This API can only be called shortly after a user activation.`
  （同期 throw ではなく reject として返った）
- クリックから呼ぶ（id あり）:
  - headless: ダイアログは見えず、Promise は 8 秒以上 pending のまま。id なし・manifest なしの場合も pending（DataError が返らない）。
  - headed＋Playwright 既定のコンテキスト: 「Web app installs aren't supported in Incognito mode」ダイアログが出る（DevTools の installability も `in-incognito`）。
  - headed＋永続プロファイル: 「Install app / Access this site in a dedicated window on your computer」ダイアログが出た。Escape で `AbortError: The user aborted a request.`、Install クリックで resolve（ログに `installed`）→「Successfully installed」ダイアログ。Install クリックから resolve まで 289ms（1回の実測）。
  - インストール済みで再度呼ぶと「Select an app to open」が出た。Escape で AbortError。
- manifest の不備（headed で実測、headless では TypeError 以外は pending）:
  - id なし manifest のページで `navigator.install()` → `DataError: The data provided does not meet requirements.`
  - manifest なしのページ → 同じ DataError
  - `{manifest:"/nope.json"}`（404）→ DataError
  - id なし manifest＋manifestId なし → DataError、manifestId 不一致 → DataError、manifestId 一致（start_url 由来の `/noid.html`）→ ダイアログが出て pending（成功経路に進む）
  - `install({})` → `TypeError: ... Failed to read the 'manifest' property from 'InstallParams': Required member is undefined.`（headless でも同じ）
  - `install({manifest:""})` → `TypeError: Invalid manifest url`（headless でも同じ）
- 別オリジン（`http://127.0.0.1:8002/manifest.json` を localhost:8001 から）: まずアドレスバーに「http://localhost:8001 wants to / Be able to install web apps」の権限プロンプト（Block / Allow）。Allow 後は「Install app / from: localhost:8001」で 127.0.0.1:8002 のアプリが表示された。権限状態は `granted` に変化。CORS ヘッダーなしで manifest は読めた。キャンセルで AbortError。
- iframe 内から呼ぶ: `InvalidStateError: ... API is only supported in primary top-level browsing contexts.`（reject）
- `<install>` 要素: クリックでダイアログが開き、Escape で `installresult` イベントの `event.result === "aborted"`。ただし読み込み直後のクリックは無視された（遷移＋DOM 操作後 0ms / 200ms 待ち → 何も起きない、500ms 以上待ち → ダイアログ）。Install を押して成功させるケースは `<install>` では試していない。

## 記事で使える事実（実測・確認済み）
- Chromium 158.0.8127.88 では追加フラグなしで `navigator.install` と `HTMLInstallElement` が使える（localhost の http は secure context 扱い）。
- ユーザー操作なしだと `NotAllowedError`（同期例外ではなく Promise の reject。try/catch＋await で捕まえられる）。
- 現在のページのインストールには manifest の `id` が必要。無いと `DataError`。manifest 自体が無くても `DataError`。
- options の形が不正なら `TypeError`（ダイアログを出す前に即座に reject。0〜1ms）。
- iframe 内からは `InvalidStateError`。
- 別オリジンのアプリを入れる形では、インストールダイアログの前に「アプリのインストール」権限プロンプトが出る。
- ユーザーのキャンセルは `AbortError`、`<install>` では `installresult` の `result: "aborted"`。
- インストール済みで再度呼ぶと「Select an app to open」が出る（成功と「開く」の区別は API からはつかない、と公式ガイドにある）。
- シークレット（Playwright の既定コンテキスト）ではインストールできない旨のダイアログが出る。
- headless Chromium ではダイアログ待ちのまま Promise が解決しない（DataError になるはずのケースも pending）。E2E テストは headed＋永続プロファイルが必要だった。

## 記事で使えるコード
example/public/manifest.json
```json
{ "id": "/", "name": "Install Demo", "start_url": "/", "display": "standalone",
  "icons": [{ "src": "/icon.png", "sizes": "192x192", "type": "image/png" }] }
```
example/public/index.html
```html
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
example/server.js（13行、8001/8002 で public/ を配信。manifest は `application/manifest+json`）。
noid.html / nomanifest.html / manifest-noid.json はエラー確認用の派生ファイル。icon.png は 192x192 の単色 PNG。
別オリジン指定の形: `navigator.install({ manifest: 'http://127.0.0.1:8002/manifest.json' })`、id なし manifest は `{ manifest, manifestId: '<start_url 由来の URL>' }`。

検証用スクリプト（記事には載せない）: run.js（全ケース、MODE=headless|headed|headed-persistent）、probe2.js（ダイアログ操作）、probe3.js（クリックタイミング）、xinput.py（XTest でキー/クリック送信）。

## 注意点・ハマりどころ
- Playwright の `page.evaluate` は user gesture 付きで実行されるため、evaluate から呼ぶと NotAllowedError にならずダイアログ待ちになる。「操作なし」の確認は `addInitScript` で load 時に呼んで行った。
- headless では DataError も返らず pending のまま（見立て: エラー判定より前にブラウザ UI 側の処理に入り、headless ではそこで止まる）。テストにタイムアウトを必ず付けること。
- `chromium.launch()` + `newContext()` はシークレット扱いでインストール不可。`launchPersistentContext` が必要。
- `<install>` 要素は表示直後（実測で 200ms 以内）のクリックを無視した。見立て: クリックジャッキング対策の表示時間条件。500ms 待てば反応した。境界値（200〜500ms の間）は詰めていない。
- ブラウザのダイアログは Playwright から操作できないため、Xvfb 上で XTest（libXtst）を使い座標クリック/Escape を送った。座標は 1280x800 の画面・ウィンドウ位置 0,0 前提の固定値。
- `getInstalledRelatedApps()` はインストール後も `[]`（related_applications を manifest に書いていないため。見立て）。タブ内の `display-mode: standalone` は false。インストール後のアプリウィンドウ自体は開いて確かめていない。
- http://localhost / 127.0.0.1 で試したので、公式ガイドにある「別オリジンの manifest は HTTPS・リダイレクトなし・JSON Content-Type」という条件の HTTPS 部分や、リダイレクト時の DataError は確認していない。Permissions-Policy `web-app-installation=()` による SecurityError も未確認。
- Edge では未確認（Chromium のみ）。
- 実行中、Chromium が www.google.com へ接続しようとしてプロキシで拒否されたログが出たが、結果には影響なかった。

## 参照した一次情報
- https://developer.mozilla.org/docs/Web/API/Navigator/install
- https://developer.chrome.com/docs/modern-web-guidance/guides/pwa/install-web-app
- https://blogs.windows.com/msedgedev/2026/12/10/making-the-web-a-better-place-to-discover-and-install-apps/ （topics.json の evidence。今回は本文を読んでいない）

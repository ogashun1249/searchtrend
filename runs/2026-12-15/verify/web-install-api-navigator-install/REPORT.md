---
topic: web-install-api-navigator-install
result: success
environment: Linux 6.18.44 x86_64 / Google Chrome for Testing 158.0.8127.88（Playwright 同梱、/opt/pw-browsers）/ Playwright 1.63.0 / Node.js v22.23.5 / Python 3.13.18 / xvfb-run + ImageMagick import
---
## 試したこと
1. about:blank、http://demo.test（非 secure、--host-resolver-rules で 127.0.0.1 に割当て）、http://localhost（secure context）での `typeof navigator.install` と `<install>` 要素の正体
2. ユーザー操作なし（読み込み直後）/ クリック内での `navigator.install()` 呼び出し、iframe 内からの呼び出し
3. 異常系: `install({})`、壊れた manifest、manifestId 不一致（DataError）、他オリジン（127.0.0.1:8124）の manifest 指定
4. headless shell / headful(Xvfb) / シークレット相当コンテキスト / 永続プロファイルの違い。Xvfb 上でブラウザのダイアログを XTest で実際にクリックして Install / Cancel / Allow を操作
5. `<install>` 要素のクリック、従来の `beforeinstallprompt` が同じページで発火するか

## 結果
- 公開範囲: secure context でのみ有効。about:blank と http://demo.test は `isSecureContext:false` で `typeof navigator.install === "undefined"`、http://localhost は `true` で `"function"`。`<install>` 要素は 3 つとも `HTMLInstallElement`（非 secure でも要素クラス自体は存在）。
- ユーザー操作なし: `NotAllowedError: Failed to execute 'install' on 'Navigator': Unable to install app. This API can only be called shortly after a user activation.`
- iframe 内: `InvalidStateError: ... API is only supported in primary top-level browsing contexts.`
- `install({})`: `TypeError: ... Failed to read the 'manifest' property from 'InstallParams': Required member is undefined.`
- 壊れた manifest / manifestId 不一致: headful で `DataError: The data provided does not meet requirements.`（headless shell では 4 秒待っても Promise 未解決のまま）
- 引数なし（自ページ）: 「Install app」ダイアログが出た。Install をクリック → Promise が `{}` で resolve、「Successfully installed [Close][Open tab in app]」。Cancel をクリック → `AbortError: The user aborted a request.`
- 他オリジン manifest: まず「http://localhost:8123 wants to / Be able to install web apps [Block][Allow]」の権限プロンプト → Allow 後に「Install app / from: localhost:8123 / Web Install Demo 127.0.0.1:8124」→ Install で `{}` resolve。以後 `navigator.permissions.query({name:'web-app-installation'})` は `granted`（自ページのインストールだけではずっと `prompt` のまま）。
- `<install>` 要素: ブラウザが描画するボタン（アイコン + ページの lang に合わせた「インストール」/「Install」ラベル）になり、中に書いた代替テキストは表示されなかった。クリックすると同じ「Install app」ダイアログが出た。プロトタイプのプロパティは `manifestId, manifest, isValid, invalidReason, onvalidationstatuschange`。
- `beforeinstallprompt`: 同じページ（永続プロファイル、headful）でも発火した。両方の仕組みが共存している。
- 失敗・ハマり: (a) Playwright の `browser.newContext()` はシークレット扱いで「Web app installs aren't supported in Incognito mode」ダイアログが出て Promise が未解決のまま。(b) 既定の `chromium.launch()` は headless shell を使い、ダイアログ系は何も起きず Promise は保留のまま。(c) Playwright のキーボード操作はページ側に送られ、ブラウザのダイアログは操作できない（XTest で画面座標をクリックして回避）。(d) 同じページで install を連続で呼んだら Playwright 側でページが閉じられた（原因は未特定）。

## 記事で使える事実（実測・確認済み）
- Chromium 158.0.8127.88 では、フラグなしで `navigator.install` が使えた（localhost の secure context で `typeof` が `"function"`）。
- 非 secure context（http://任意ホスト、about:blank）では `navigator.install` は undefined。機能検出は `'install' in navigator` で済む。
- MDN では NotAllowedError / InvalidStateError は「同期的に投げる」とされているが、実測では同期 throw ではなく Promise の reject で返った。try/catch で `await` していれば両方とも拾える。
- 自ページのインストールでは追加の権限プロンプトは出ず、確認ダイアログ 1 回だけ。他オリジンの manifest を指定すると「Webアプリのインストール」権限プロンプトが先に出る（権限名 `web-app-installation`）。
- 成功時の戻り値は空オブジェクト `{}`。ユーザーがキャンセルすると `AbortError`。
- `beforeinstallprompt` のように「ブラウザがインストール可能と判断するのを待つ」必要がなく、クリックハンドラから直接呼べる。ただし Chrome 158 では beforeinstallprompt も引き続き発火する。
- `<install>` 要素は JS なしで、ブラウザ描画のボタンとして表示される（158 でフラグなし）。

## 記事で使えるコード
`example/index.html`（31 行）+ `example/manifest.webmanifest`（7 行）+ `example/icon.png`（192x192）。localhost か HTTPS で配信して開く。

example/manifest.webmanifest
```json
{
  "id": "/",
  "name": "Web Install Demo",
  "start_url": "/",
  "display": "standalone",
  "icons": [{ "src": "/icon.png", "sizes": "192x192", "type": "image/png" }]
}
```

example/index.html
```html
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

他オリジンのアプリをインストールする呼び方（実測で resolve した引数）:
```js
await navigator.install({
  manifest: 'http://127.0.0.1:8124/manifest.webmanifest',
  manifestId: 'http://127.0.0.1:8124/',
});
```

検証用スクリプト（記事には載せない）: `probe/probe.js`（各ケース）、`probe/accept.js`（XTest でダイアログをクリック）、`probe/extra.js`（beforeinstallprompt と `<install>`）、`probe/xclick.py`。スクリーンショット: `probe/acc-current-dialog.png`、`probe/acc-current-end.png`、`probe/acc-cross-perm.png`、`probe/acc-cross-dialog.png`、`probe/shot-incognito.png`、`probe/extra-install-element.png`。

## 注意点・ハマりどころ
- Playwright で確かめるなら `launchPersistentContext()` を使う。`newContext()` はシークレット扱いでインストール不可（ダイアログで拒否され、Promise は解決しない）。
- 既定の `chromium.launch()`（headless shell）では DataError さえ返らず Promise が保留のままになる。`headless:false` + `xvfb-run` で確かめた。`--enable-features` などのフラグは不要だった（試したのはフラグなしの状態だけ）。
- ブラウザのダイアログは Playwright で操作できない。今回は Xvfb 上で libXtst（ctypes 経由）を使い、画面座標をクリックした。
- 環境変数のプロキシがあると、独自ホスト名（demo.test）へのアクセスがプロキシに流れる可能性がある。`--no-proxy-server` を付けた（見立て）。
- manifestId が manifest の `id` と合わないと DataError（MDN の記述どおり）。
- `<install>` の中の代替テキストは対応ブラウザでは表示されない。非対応ブラウザでの表示は試していない。
- 実際の OS 統合（デスクトップのショートカットやアプリ窓）は確認していない。プロファイルに `Web Applications/Manifest Resources` ができたことだけを確認した。Windows/macOS では試していない。
- Edge は試していない（Chromium のみ）。

## 参照した一次情報
- https://developer.mozilla.org/docs/Web/API/Navigator/install
- https://blogs.windows.com/msedgedev/2026/12/10/making-the-web-a-better-place-to-discover-and-install-apps/

## 追加検証: 原稿の serve.js
result: success（原稿の手順どおり `node serve.js` で配信したページから、ボタン押下→インストール成功まで確認）

### やったこと
1. 原稿 `runs/2026-12-15/drafts/web-install-api-navigator-install.md` の title 付きコードブロック（manifest.webmanifest / index.html / serve.js）を、スクリプト `draft-check/runner/extract.py` で手を加えずに `draft-check/app/` に書き出した。原稿にファイルが載っていない `icon.png`（192x192）だけ `example/` からコピーした。
2. `cd draft-check/app && node serve.js` で起動し、curl で各ファイルの配信を確かめた。
3. 前回と同じ方法（`launchPersistentContext`、`headless:false`、`xvfb-run`、`--no-proxy-server`、XTest でダイアログをクリック）で `http://localhost:8123/` を開いた。`#btn` をクリックしてから、ダイアログの Install（画面座標 700,371）をクリックし、`#log` を読んだ。スクリプトは `draft-check/runner/run.js` と `xclick.py`（probe/ からコピー）。

### 結果（生出力）
```
$ python3 -I runner/extract.py ../../../drafts/web-install-api-navigator-install.md app
wrote manifest.webmanifest 7 lines
wrote index.html 31 lines
wrote serve.js 10 lines
$ diff example/index.html app/index.html                       -> identical
$ diff example/manifest.webmanifest app/manifest.webmanifest   -> identical

$ curl（各パス）
/ 200 text/html 1141
/manifest.webmanifest 200 application/manifest+json 171
/icon.png 200 image/png 735
/serve.js 200 text/plain 579
/nope 404  2

$ CLICKS="700,371" xvfb-run -a -s "-screen 0 1280x800x24" node runner/run.js
typeof navigator.install = function
log(onload) = "navigator.install: function\nbeforeinstallprompt fired\n"
log(after) = "navigator.install: function\nbeforeinstallprompt fired\ninstalled\n"
exit=0
$ ls "profile/Default/Web Applications"
Manifest Resources
Temp
```
- スクリーンショット: `draft-check/dc-dialog.png`（「Install app / Web Install Demo localhost:8123」、Cancel・Install ボタン）、`draft-check/dc-end.png`（「Successfully installed」、Close・Open tab in app ボタン、ページのログに `installed`）。
- 原稿「結果」節のログ（`navigator.install: function` / `beforeinstallprompt fired`）と同じ出力になった。

### 原稿のコードと検証で使ったコードの違い
- index.html と manifest.webmanifest: 原稿と `example/` はバイト単位で同じ（diff で差分なし）。
- serve.js: 前回の検証で使った `probe/server.js` とは別物。違いは3点。(1) 配信ルートが `../example` ではなく `__dirname`、(2) ルートに無いファイルを `probe/` から探す処理（probe.html などの配信用）がない、(3) `module.exports` で関数として出していたのをやめ、`listen(8123)` を直接呼んでいる。原稿の説明（「配信元と起動部分だけ変えた」）と合っている。今回の追加検証で、原稿の serve.js そのままで動くことを確かめた。
- 原稿の手順1に「同じフォルダーに 192x192 の icon.png も置きます」とあるが、icon.png の作り方は書かれていない。今回は example/icon.png を使った。

### 注意点（今回見つけたこと。記事の動作には影響しない）
- serve.js は自分自身を含め、同じフォルダーの全ファイルを配信する（`/serve.js` が 200 になる）。
- `curl --path-as-is` で `..` を含むパスを送ると、配信ルートの外にあるファイルが読めた（`/../runner/xclick.py` → 200）。また `/..` を送るとディレクトリを読もうとして、`Error: EISDIR: illegal operation on a directory, read`（unhandled 'error' event）でサーバーが止まった。ブラウザや普通の curl はパスを正規化するので、`/../runner/xclick.py` は 404 になる。ローカルでのデモ用としては問題ないが、記事で「ローカル確認専用」と一言添えるのがよい（見立て）。
- Chrome の翻訳バー（Japanese / English）がダイアログの右上に重なって出たが、インストール操作には影響しなかった。
- 確認したのは Linux の Chrome for Testing 158.0.8127.88、Node v22.23.5、Playwright 1.63.0 だけ（前回と同じ環境）。Edge と手でブラウザを操作する場合は試していない。作業用のプロファイル（draft-check/profile）は確認後に削除した。

## 追加検証2: 修正後の serve.js
result: success（(1) インストール成功、(2) `..` 系はすべて 403・不正エンコードは 400・存在しないパスは 404 で、サーバーは最後まで落ちなかった、(3) 127.0.0.1 以外のアドレスからは接続できなかった）

### やったこと
1. 修正後の原稿の title 付きコードブロック（manifest.webmanifest / index.html / serve.js）を `draft-check/runner/extract.py`（`draft-check2/runner/` にコピー）で手を加えずに `draft-check2/app/` に書き出した。icon.png は `example/` からコピーした。原稿は書き換えていない。
2. `cd draft-check2/app && node serve.js`（PID 3607）で起動し、前回と同じ方法（`launchPersistentContext`、`headless:false`、`xvfb-run`、`--no-proxy-server`、XTest でダイアログの Install（700,371）をクリック）で `http://localhost:8123/` を開いた。
3. 同じサーバープロセスに対して `curl --path-as-is --noproxy '*'` で `..` パス、`/..`、`/%2e%2e/`、不正な % エンコード、存在しないパスなどを送った。
4. `lsof` と `/proc/net/tcp` で待ち受けアドレスを調べ、このマシンの別アドレス（192.0.2.2）から接続を試した（`ss` はこの環境に入っていなかった）。

### 結果（生出力）
```
$ python3 -I runner/extract.py ../../../drafts/web-install-api-navigator-install.md app
wrote manifest.webmanifest 7 lines
wrote index.html 31 lines
wrote serve.js 17 lines
$ diff ../example/index.html app/index.html && diff ../example/manifest.webmanifest app/manifest.webmanifest && echo identical
identical

$ CLICKS="700,371" timeout 120 xvfb-run -a -s "-screen 0 1280x800x24" node runner/run.js
typeof navigator.install = function
log(onload) = "navigator.install: function\nbeforeinstallprompt fired\n"
log(after) = "navigator.install: function\nbeforeinstallprompt fired\ninstalled\n"
exit=0
$ ls "profile/Default/Web Applications"
Manifest Resources
Temp
```
スクリーンショット: `draft-check2/dc-dialog.png`、`draft-check2/dc-end.png`（「Successfully installed / Web Install Demo localhost:8123」、ページのログに `installed`）。

```
$ curl -s --noproxy '*' --path-as-is -o body -w '%{http_code} %{content_type}' http://127.0.0.1:8123<パス>
/                                200 text/html                  <!doctype html>
/index.html                      200 text/html
/manifest.webmanifest            200 application/manifest+json
/icon.png                        200 image/png
/serve.js                        200 text/plain                 // ローカル確…
/nope                            404  not found
/../REPORT.md                    403  forbidden
/../runner/xclick.py             403  forbidden
/..                              403  forbidden
/../                             403  forbidden
/%2e%2e/                         403  forbidden
/%2e%2e/REPORT.md                403  forbidden
/%2e%2e%2fREPORT.md              403  forbidden
/..%2fREPORT.md                  403  forbidden
/%2e%2e%2f%2e%2e%2fREPORT.md     403  forbidden
/%E0%A4%A                        400  bad request
/%zz                             400  bad request
/%ff                             400  bad request
/app                             404  not found
/.                               403  forbidden
/index.html?x=1                  200 text/html
/..\REPORT.md                    404  not found
//etc/passwd                     404
/%00                             404
/index.html%00.png               404
/%2e%2e%5cREPORT.md              404
$ pgrep -af 'node serve.js'
3607 node serve.js            <- 全リクエストの後も同じ PID で動作中
$ cat server.log              <- 空（例外の出力なし）
```

```
$ lsof -nP -iTCP:8123 -sTCP:LISTEN
COMMAND  PID USER   FD   TYPE DEVICE SIZE/OFF NODE NAME
node    3607 root   21u  IPv4  21761      0t0  TCP 127.0.0.1:8123 (LISTEN)
$ awk 'NR==1||$2~/:1FBB$/' /proc/net/tcp     (LISTEN 行のみ抜粋)
   2: 0100007F:1FBB 00000000:0000 0A ...      <- 0100007F = 127.0.0.1、st 0A = LISTEN
$ hostname -I
192.0.2.2
$ curl -s --noproxy '*' -m 5 -o /dev/null -w '%{http_code}' http://192.0.2.2:8123/ ; echo " exit=$?"
000 exit=7                                    <- curl exit 7 = 接続できない
$ curl ... http://127.0.0.1:8123/  -> 200 exit=0
$ curl ... http://localhost:8123/  -> 200 exit=0
$ getent hosts localhost
127.0.0.1       localhost
```

### 分かったこと・注意点
- 前回見つけた2つの問題（`/../runner/xclick.py` が 200 で読める、`/..` で EISDIR によりサーバーが落ちる）は、どちらも直っていた。今は 403 を返す。
- `/serve.js` は今も 200 で配信される（同じフォルダーの全ファイルが配信対象）。ローカル確認専用なら問題ない（見立て）。
- `/.` はルートそのものになり、`root + path.sep` で始まらないので 404 ではなく 403 になる。原稿の「外は 403、ファイル以外は 404」という説明とは少しずれるが、害はない。
- `\` を含むパス（`/..\REPORT.md`、`%5c`）は Linux ではファイル名の一部として扱われるので 404 になった。Windows では試していない（Windows では `\` が区切り文字になるが、normalize と startsWith の判定で 403 になるはず。見立て）。
- `localhost` はこの環境では 127.0.0.1 だけに解決される。`localhost` が先に `::1` に解決される環境では、Chrome は IPv4 に切り替えて接続するはずだが、確かめていない（見立て。この環境には IPv6（/proc/net/tcp6）がない）。
- 環境は前回と同じ（Chrome for Testing 158.0.8127.88、Node v22.23.5、Playwright 1.63.0、Linux）。サーバーは確認後に停止し、作業用プロファイル（draft-check2/profile）は削除した。

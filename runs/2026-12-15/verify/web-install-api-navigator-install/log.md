# log: web-install-api-navigator-install (2026-12-15)

## 環境確認
```
$ /opt/pw-browsers/chromium-1243/chrome-linux64/chrome --version
Google Chrome for Testing 158.0.8127.88
$ node --version            -> v22.23.5
$ node -e "console.log(require('playwright/package.json').version)" -> 1.63.0
$ python3 --version         -> Python 3.13.18
$ which xvfb-run import     -> /usr/bin/xvfb-run /usr/bin/import (ImageMagick)
$ uname -a -> Linux 6.18.44 x86_64
```

## 1回目: probe.js (headless) — 失敗（出力なしでハング扱い）
`timeout 300 node probe.js | head -60` が 120s 以内に何も出さずバックグラウンド化、その後 exit 144。
見立て: console.log がパイプでバッファされたまま kill された + `demo.test` へのアクセスが環境変数のプロキシ経由になった可能性。
対処: `--no-proxy-server` を追加、出力を console.error（非バッファ）に、ファイルへリダイレクト。
DEBUG=pw:api で確認すると `chromium.launch()` は headless shell
（/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell）を起動していた。

## 2回目: probe.js (headless) — 同じページで連続呼び出し
```
(1) about:blank {"isSecureContext":false,"install":"undefined","el":"HTMLInstallElement",...}
(1) http://demo.test:8123/probe.html {"isSecureContext":false,"install":"undefined",...}
(1) http://localhost:8123/probe.html {"isSecureContext":true,"install":"function",...}
(perm) web-app-installation = prompt
(4) <install> element {"ctor":"HTMLInstallElement",...,"props":["manifestId","manifest","isValid","invalidReason","onvalidationstatuschange","constructor"]}
(eval) navigator.install() via page.evaluate: evaluate error page.evaluate: Target page, context or browser has been closed
```
同一ページに連続でクリックした後にページが閉じられた。原因は未特定（見立て: 保留中の install 要求が重なった影響）。→ ケースごとに新しいページを使う形に変更。

## 3回目: probe.js headless（ケースごとに新ページ）  out-headless.txt
```
onload-no-activation  rejected NotAllowedError: Failed to execute 'install' on 'Navigator': Unable to install app. This API can only be called shortly after a user activation.
click-empty-options   rejected TypeError: ... Failed to read the 'manifest' property from 'InstallParams': Required member is undefined.
click-bad-manifest    returned Promise（4秒待っても未解決）
click-manifestId-mismatch returned Promise（未解決）
click-cross-origin    returned Promise（未解決）
click-current-document returned Promise（未解決）
iframe (onload/click) rejected InvalidStateError: ... API is only supported in primary top-level browsing contexts.
```
※ NotAllowedError / InvalidStateError は同期 throw ではなく Promise の reject として返った（"sync":"returned Promise" の後に rejected）。

## 4回目: HEADFUL=1 WAIT=6000 xvfb-run -a node probe.js  out-headful-xvfb.txt
```
click-empty-options       rejected TypeError: ...Required member is undefined.
click-bad-manifest        rejected DataError: The data provided does not meet requirements.
click-manifestId-mismatch rejected DataError: The data provided does not meet requirements.
click-cross-origin        returned Promise（未解決）
click-current-document    returned Promise（未解決）
iframe-click              rejected InvalidStateError: ...primary top-level browsing contexts.
```
→ headless shell では DataError も返らず保留のまま。headful では DataError が返る。

## 5回目: shot.js（headful + xvfb、browser.newContext()）  out-shot.txt / shot-incognito.png
Promise は未解決のまま。画面全体を `import -window root` で撮ると
「Web app installs aren't supported in Incognito mode」ダイアログが出ていた。
→ Playwright の newContext() はシークレット（off-the-record）扱いなのでインストール不可。

## 6回目: shot.js（launchPersistentContext）  out-shot-persistent.txt / shot-current.png / shot-cross-origin.png
- 引数なし: 「Install app / Access this site in a dedicated window on your computer / Web Install Demo localhost:8123」ダイアログ
- 他オリジン manifest: まず「http://localhost:8123 wants to / Be able to install web apps [Block][Allow]」の権限プロンプト
- Playwright の keyboard.press('Escape') はページ側に送られ、ダイアログは閉じない（Promise 未解決のまま）

## 7回目: accept.js（XTest でブラウザUIのボタンを実クリック）  out-accept.txt
```
cancel [{"case":"cancel","sync":"returned Promise"},{"case":"cancel","rejected":"AbortError: The user aborted a request."}]
  web-app-installation permission = prompt
current [{"case":"current","sync":"returned Promise"},{"case":"current","resolved":"{}"}]
  web-app-installation permission = prompt
cross [{"case":"cross","sync":"returned Promise"},{"case":"cross","resolved":"{}"}]
  web-app-installation permission = granted
```
スクリーンショット: acc-current-end.png「Successfully installed [Close][Open tab in app]」、
acc-cross-dialog.png「Install app / from: localhost:8123 / Web Install Demo 127.0.0.1:8124」。
プロファイルに "Web Applications/Manifest Resources" ディレクトリが作られた。

## 8回目: extra.js（example/index.html, 永続プロファイル, headful）  out-extra.txt / extra-install-element.png
```
(a) log: "navigator.install: function\nbeforeinstallprompt fired\n"
(b) <install> 要素を page.click → 同じ「Install app」ダイアログが表示（スクリーンショット）
```
<install> は lang="ja" のページで「インストール」ラベルのボタンとして描画され、中の代替テキストは表示されなかった。

## 9回目（追加検証）: 原稿の serve.js をそのまま使う  draft-check/
原稿 drafts/web-install-api-navigator-install.md の title 付きコードブロック3つを draft-check/runner/extract.py で
draft-check/app/ にそのまま書き出し、icon.png だけ example/ からコピー。
```
wrote manifest.webmanifest 7 lines / wrote index.html 31 lines / wrote serve.js 10 lines
diff example/index.html app/index.html            -> identical
diff example/manifest.webmanifest app/manifest... -> identical
$ cd draft-check/app && node serve.js &
/ 200 text/html 1141 | /manifest.webmanifest 200 application/manifest+json 171 | /icon.png 200 image/png 735
/serve.js 200 text/plain 579 | /nope 404
$ CLICKS="700,371" xvfb-run -a -s "-screen 0 1280x800x24" node runner/run.js   (exit=0)
typeof navigator.install = function
log(onload) = "navigator.install: function\nbeforeinstallprompt fired\n"
log(after) = "navigator.install: function\nbeforeinstallprompt fired\ninstalled\n"
profile/Default/Web Applications/ -> Manifest Resources, Temp
```
スクリーンショット: draft-check/dc-dialog.png（Install app ダイアログ）、dc-end.png（Successfully installed）。
付随確認（curl --path-as-is）:
```
/../runner/xclick.py -> 200（配信ルート外のファイルが読めた。通常の curl/ブラウザは正規化して 404）
/..                  -> 000、サーバーは EISDIR の unhandled 'error' で終了（server.log）
```

## 追加検証2（修正後の serve.js、draft-check2/）
- extract.py で原稿から app/ に書き出し（serve.js 17 lines）、icon.png は example/ から。
- node serve.js (PID 3607) + xvfb-run headful run.js -> typeof navigator.install = function、log(after) に installed、exit=0
- curl --path-as-is: `..` 系・/%2e%2e/・/. は 403、/%zz /%ff /%E0%A4%A は 400、/nope /app //etc/passwd /%00 は 404。全リクエスト後もサーバー稼働、server.log 空。
- lsof: TCP 127.0.0.1:8123 (LISTEN)。http://192.0.2.2:8123/ -> curl exit=7（接続不可）。ss は未導入。
- 詳細は REPORT.md「追加検証2」節。

# log: web-install-api-chrome-158 (2026-12-15 実行)

## 0. 準備
```
$ node --version  -> v22.23.5
$ node -e "require(\"playwright/package.json\").version" -> 1.63.0
$ uname -sr -> Linux 6.18.44-fc-v1782
$ python3 --version -> Python 3.13.18
$ node example/server.js &   # 8001 と 8002 で example/public を配信
```

## 1. headless (MODE=headless node run.js)
```
mode: headless
UA: Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) HeadlessChrome/158.0.8127.88 Safari/537.36

## (1) 機能検出
{
 "isSecureContext": true,
 "inNavigator": true,
 "typeof": "function",
 "installCtor": "HTMLInstallElement",
 "isUnknown": false,
 "HTMLInstallElement": "function",
  "manifestId",
  "manifest",
  "isValid",
  "invalidReason",
  "onvalidationstatuschange",
  "constructor"
 ],
 "rect": [
  102,
  39
 ],
 "innerText": "",
 "btnHidden": false,
 "policyAllows": true
}
permissions.query: prompt

## (2) ユーザー操作なしで呼ぶ (ページ読み込み時のスクリプトから)
load 時 -> rejected NotAllowedError: Failed to execute 'install' on 'Navigator': Unable to install app. This API can only be called shortly after a user activation.
(参考) page.evaluate から呼ぶ -> pending after 5000ms

## (3) クリックから呼ぶ (index.html, id あり)
log: ""
<install> 要素クリック:
log: ""

## (4) manifest の不備
/noid.html -> pending after 8000ms
/nomanifest.html -> pending after 8000ms
```

## 2. headed, 通常コンテキスト = シークレット扱い (MODE=headed xvfb-run -a node run.js) 要点
```
## (2) ユーザー操作なしで呼ぶ (ページ読み込み時のスクリプトから)
load 時 -> rejected NotAllowedError: Failed to execute 'install' on 'Navigator': Unable to install app. This API can only be called shortly after a user activation.
(参考) page.evaluate から呼ぶ -> pending after 5000ms

## (3) クリックから呼ぶ (index.html, id あり)
screen saved
log: ""
<install> 要素クリック:
log: ""

## (4) manifest の不備
/noid.html -> rejected DataError: The data provided does not meet requirements. (22ms)
/nomanifest.html -> rejected DataError: The data provided does not meet requirements. (15ms)
options に manifest なし -> rejected TypeError: Failed to execute 'install' on 'Navigator': Failed to read the 'manifest' property from 'InstallParams': Required member is undefined. (0ms)
manifest が空文字 -> rejected TypeError: Invalid manifest url (1ms)
存在しない manifest -> rejected DataError: The data provided does not meet requirements. (9ms)
id なし manifest + manifestId なし -> rejected DataError: The data provided does not meet requirements. (52ms)
id なし manifest + manifestId 不一致 -> rejected DataError: The data provided does not meet requirements. (50ms)
id なし manifest + manifestId 一致 -> pending after 8000ms
(5) 別オリジン localhost:8002 -> pending after 8000ms
(5) 別オリジン 127.0.0.1:8002 -> pending after 8000ms
(5) 別オリジン manifestId 付き -> pending after 8000ms

## iframe 内から呼ぶ
iframe -> rejected InvalidStateError: Failed to execute 'install' on 'Navigator': API is only supported in primary top-level browsing contexts. (0ms)
```
スクリーンショット screen-headed-btn.png: 「Web app installs aren't supported in Incognito mode」ダイアログ

## 3. headed, 永続プロファイル (MODE=headed-persistent xvfb-run -a node run.js) 要点
```
## (4) manifest の不備
/noid.html -> rejected DataError: The data provided does not meet requirements. (14ms)
/nomanifest.html -> rejected DataError: The data provided does not meet requirements. (10ms)
options に manifest なし -> rejected TypeError: Failed to execute 'install' on 'Navigator': Failed to read the 'manifest' property from 'InstallParams': Required member is undefined. (0ms)
manifest が空文字 -> rejected TypeError: Invalid manifest url (0ms)
存在しない manifest -> rejected DataError: The data provided does not meet requirements. (14ms)
id なし manifest + manifestId なし -> rejected DataError: The data provided does not meet requirements. (25ms)
id なし manifest + manifestId 不一致 -> rejected DataError: The data provided does not meet requirements. (30ms)
id なし manifest + manifestId 一致 -> pending after 8000ms
(5) 別オリジン localhost:8002 -> pending after 8000ms
(5) 別オリジン 127.0.0.1:8002 -> pending after 8000ms
(5) 別オリジン manifestId 付き -> pending after 8000ms

## iframe 内から呼ぶ
iframe -> rejected InvalidStateError: Failed to execute 'install' on 'Navigator': API is only supported in primary top-level browsing contexts. (0ms)
```
screen-headed-persistent-btn.png: 「Install app」ダイアログ表示。pending はダイアログ待ちの状態。

## 4. headed + 永続プロファイル + XTest でダイアログ操作 (xvfb-run -a node probe2.js)
```
install element: {"isValid":true,"invalidReason":"","manifest":"","manifestId":""}

## A: ボタン -> ダイアログで Escape
log: "AbortError: The user aborted a request.\n"

## B0: <install> 要素を Playwright の page.click でクリック
log: "AbortError: The user aborted a request.\n"

## B: <install> 要素を OS レベルでクリック
el box {"x":164.09375,"y":8,"width":101.59375,"height":38.796875} offset [ 0, 87 ]
log: "AbortError: The user aborted a request.\ninstallresult: aborted\n"

## C: 別オリジン manifest (127.0.0.1:8002)
result: rejected AbortError: The user aborted a request.
permission state after Allow: granted

## D: ボタン -> ダイアログで Install をクリック
screen saved D-dialog.png (Install ボタン座標は画像で確認)
Install クリックから resolve まで(実測, 目安): 289 ms
log: "installed\n"

## E: インストール済みでもう一度
getInstalledRelatedApps: []
display-mode standalone (tab): false
log: "AbortError: The user aborted a request.\n"
```
注: B0 の page.click で <install> のダイアログが開いていた (B0-playwright-click.png)。B の OS クリックはモーダル中で効かず、B の Escape で閉じたのは B0 のダイアログ。installresult: aborted は B0 のもの。
画像: D-dialog.png(Install app), D-after.png(Successfully installed), C-cross-origin.png(権限プロンプト), C2-after-allow.png(from: localhost:8001 表記の Install app), E-again.png(Select an app to open)

## 5. <install> 要素のクリックタイミング (xvfb-run -a node probe3.js)
```
wait 0ms -> ""
wait 200ms -> ""
wait 500ms -> "installresult: aborted\n"
wait 1000ms -> "installresult: aborted\n"
wait 1500ms -> "installresult: aborted\n"
```

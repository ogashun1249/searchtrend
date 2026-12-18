---
title: "Trying the Web Install API: conditions and errors, measured"
keyword: Web Install API
slug: web-install-api-navigator-install
date: 2026-12-15
updated: 2026-12-15
level: Beginner
description: We ran the Web Install API, on by default in Chrome/Edge 158, and measured when it works, which errors it throws, and how it differs from beforeinstallprompt.
category: web
tags: [web install api, pwa, chrome, edge, javascript]
stack: [Web Install API, Chromium 158, Web App Manifest, Node.js 22, Playwright 1.63]
sources:
  - https://blogs.windows.com/msedgedev/2026/12/10/making-the-web-a-better-place-to-discover-and-install-apps/
  - https://www.publickey1.jp/blog/26/webweb_install_apichromeedge.html
  - https://developer.mozilla.org/docs/Web/API/Navigator/install
  - https://developer.mozilla.org/docs/Web/API/Window/beforeinstallprompt_event
verify_dir: runs/2026-12-15/verify/web-install-api-navigator-install
source_sha: 0e00c7e0504a
---

> **Key points**
> - Calling `navigator.install()` from a button's click handler is now enough to show the install prompt for a {{PWA|A website you can install and use like an app}}.
> - On Chromium 158.0.8127.88 it worked without any {{flag|A browser setting that turns on experimental features by hand, for example in chrome://flags}}. It resolved with `{}` on success and rejected with `AbortError` on cancel.
> - Developers who want an "Install" button in their PWA can try it today.

## Overview: an API to install a PWA with one button

On December 10, 2026, the Microsoft Edge developer blog announced that the Web Install API is enabled by default in Chrome and Edge 158 and later. Publickey covered it in Japanese.

Until now, sites had to wait for the {{beforeinstallprompt|The older event that fires once the app becomes installable}} event. With the new API, the confirmation dialog can appear the moment a button is pressed.

We used the Chromium 158 bundled with {{Playwright|A tool that drives browsers from code}} and went through the conditions and error behaviour. We did not test Edge, Windows or macOS.

## How it works: when you can call it and what comes back

![Conditions the browser checks between a button click and the Install dialog, and the results](fig:how-it-works)

The page has a {{Web App Manifest|A JSON file listing the app name, icons and id}} and calls the API from a button handler. If the conditions hold, the {{Promise|The result of async work that later turns into success or failure}} {{resolves|When a Promise finishes with a success value}}; otherwise it ends in failure.

There are two ways to call it.

- `navigator.install()` with no arguments installs the page you are on
- Passing `{ manifest, manifestId }` installs an app from another {{origin|The combination of protocol, host name and port in a URL}}

Here are the conditions and errors we confirmed. It only worked in a {{secure context|A page opened over HTTPS or on localhost}} and right after a {{user action|Something a person just did, such as a click}}. On {{about:blank|An empty page; the URL a new tab opens first}} or on plain http other than localhost, `navigator.install` does not exist at all.

Inside an {{iframe|A frame that embeds another page inside a page, made with the HTML iframe element}} we got `InvalidStateError` whether or not there was a click. We did not determine the order in which the conditions are checked.

| Situation | Result |
|---|---|
| Plain http other than localhost (http://demo.test in our test), about:blank | `navigator.install` is `undefined` |
| Right after load (no click) | `NotAllowedError` |
| Inside an iframe | `InvalidStateError` |
| `install({})` | `TypeError` (manifest is required) |
| Broken manifest, mismatched id | `DataError` |
| Cancel in the dialog | `AbortError` |
| Install in the dialog | Resolves with `{}` |

The surprise was `NotAllowedError` and `InvalidStateError`, which MDN says are thrown synchronously. In our tests they were not synchronous exceptions; they came back as a Promise {{rejection|When a Promise finishes with a failure}}. Wrapping `await` in {{try/catch|JavaScript syntax that catches an error so the code can continue}} catches both.

![What starts the install: the old beforeinstallprompt vs navigator.install](fig:before-after)

Permissions also differ between the two forms. For the current page there was just one confirmation dialog. With another origin, a permission prompt called "Be able to install web apps" appears first. After allowing it, `navigator.permissions.query({name:'web-app-installation'})` returned `granted`.

## Hands-on: install from a page with a manifest

### Environment and dependencies

| Item | Version / details |
|---|---|
| OS | Linux 6.18.44 x86_64 |
| Browser | Google Chrome for Testing 158.0.8127.88 (bundled with Playwright) |
| Node.js | v22.23.5 (for the static server) |
| Playwright | 1.63.0 (for automated checks) |

### Steps

1. Create a manifest with the app name and icon. Put a 192x192 `icon.png` in the same folder; shrinking any PNG to 192x192 is enough.

```{ .json title="manifest.webmanifest" }
{
  "id": "/",
  "name": "Web Install Demo",
  "start_url": "/",
  "display": "standalone",
  "icons": [{ "src": "/icon.png", "sizes": "192x192", "type": "image/png" }]
}
```

2. Create a page with a button and an `<install>` element. For comparison it also listens for `beforeinstallprompt`. (The page we tested used Japanese labels and `lang="ja"`; the labels are translated here.)

```{ .html title="index.html" }
<!doctype html>
<html lang="ja">
<head>
  <meta charset="utf-8">
  <title>Web Install API demo</title>
  <link rel="manifest" href="/manifest.webmanifest">
</head>
<body>
  <button id="btn">Install this app</button>
  <install id="el">Fallback text for unsupported browsers</install>
  <pre id="log"></pre>
  <script>
    const log = (m) => (document.getElementById('log').textContent += m + '\n');
    log('navigator.install: ' + typeof navigator.install);
    document.getElementById('btn').addEventListener('click', async () => {
      if (!('install' in navigator)) return log('not supported');
      try {
        await navigator.install(); // no arguments = the page you are on
        log('installed');
      } catch (e) {
        log(`${e.name}: ${e.message}`); // DataError / AbortError / NotAllowedError
      }
    });
    // Old way: wait for an event that only fires once the browser decides the app qualifies
    window.addEventListener('beforeinstallprompt', (e) => {
      e.preventDefault();
      log('beforeinstallprompt fired');
    });
  </script>
</body>
</html>
```

3. Prepare a server for localhost. This is the one we used for testing, hardened for local use only. Do not use it as a public server.

```{ .js title="serve.js" }
// Local testing only. Do not use as a public server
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

Our original version could read outside the folder with raw requests containing `..`, and `/..` crashed it. The version above only listens on {{127.0.0.1|The IP address that points to your own PC; other machines can't reach it}}, returns 403 outside the folder, and 404 for anything that is not a file.

4. Start the server.

```bash
node serve.js
```

5. Open http://localhost:8123/ in Chrome or Edge 158 or later and press the button.

6. To install an app from another origin, pass the manifest URL and id. In our test we served the same app on port 8124 and called it like this.

```js
await navigator.install({
  manifest: 'http://127.0.0.1:8124/manifest.webmanifest',
  manifestId: 'http://127.0.0.1:8124/',
});
```

### Results

The log when the page opens. The old and new mechanisms coexist.

```text
navigator.install: function
beforeinstallprompt fired
```

| Action | What appeared and what was returned |
|---|---|
| Button → Install | "Install app" dialog → **resolves with `{}` on success** |
| Button → Cancel | `AbortError: The user aborted a request.` |
| Click `<install>` | The same "Install app" dialog |
| Another origin | Permission prompt → Allow → dialog with "from: localhost:8123" → `{}` |

The `<install>` element became a browser-drawn button with no JavaScript, and with `lang="ja"` it showed the Japanese label for "Install". The fallback text inside it does not show in supporting browsers. We did not check how it looks in unsupported browsers.

Automated testing tripped us up a little.

- Playwright's `newContext()` counts as {{Incognito|A browser window that keeps no history}}, so "Web app installs aren't supported in Incognito mode" appears and the Promise never settles. Use `launchPersistentContext()`.
- The default `chromium.launch()` starts the {{headless|Running a browser without showing a window}} shell. There, not even `DataError` came back; the Promise just stayed pending. `headless: false` plus `xvfb-run` (the launcher for {{Xvfb|A virtual display for environments with no screen}}) fixed it.
- Playwright's key presses can't close the browser's dialog. We clicked screen coordinates on Xvfb instead.

We did not check OS-level registration such as desktop shortcuts or app windows. What we confirmed is that `Web Applications/Manifest Resources` was created in the profile.

## Summary

- On Chromium 158, calling `navigator.install()` from a click handler was enough to show the install prompt.
- You no longer need to wait for `beforeinstallprompt`, although the old event still fires in 158.
- Feature detection is just `'install' in navigator`, and it only works on HTTPS or localhost.
- Start by adding one button with try/catch to an existing PWA, and decide how to handle `AbortError` and `DataError`.
- On a related web development topic, we also ran [Trying Go support in Next.js 16.5: route.go and real benchmarks](/articles/nextjs-16-5-go-support) by hand.

## References

- [Making the web a better place to discover and install apps (Microsoft Edge Blog)](https://blogs.windows.com/msedgedev/2026/12/10/making-the-web-a-better-place-to-discover-and-install-apps/)
- [Web Install API in Chrome/Edge (Publickey, Japanese)](https://www.publickey1.jp/blog/26/webweb_install_apichromeedge.html)
- [Navigator: install() method (MDN)](https://developer.mozilla.org/docs/Web/API/Navigator/install)
- [Window: beforeinstallprompt event (MDN)](https://developer.mozilla.org/docs/Web/API/Window/beforeinstallprompt_event)

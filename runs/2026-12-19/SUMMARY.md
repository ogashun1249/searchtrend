# 試してみた 2026-12-19

## 今日のトレンド上位5件
1. Kubernetes v1.38（in-place Pod resize・GPU 分割が Stable、Workload-Aware Scheduling がベータ）
2. Git 2.98-rc0、Git 3.0（SHA-256 既定化）が目前
3. Mistral 5 Nano / Flash（HN 1544pt）
4. v4.20 以降の全 Linux カーネルに影響する権限昇格（HN 661pt）
5. Anthropic の Claude Conjectures、Model Hardware Standard の Arm との拡張

## 公開した記事
- 日本語: https://qwer.date/articles/git-3-sha256-default-migration
- 英語: https://qwer.date/en/articles/git-3-sha256-default-migration
- 「Git 3.0のSHA-256既定化を先取り 2.43で互換性と容量を実測」。検証は git 2.43.0（v2.98.0-rc0 はソースを取得できず partial）。fact-checker は2回目で pass。
- commit 9efe685、GitHub Actions の Build check は success。qwer.date はこの環境から読めず、公開後の表示は未確認。

## SEO で直した記事
- deterministic-torrent-infohash-open-weight-models: title 短縮、description 修正、新記事への内部リンク
- nextjs-16-5-go-support: description 短縮、Web Install API 記事への内部リンク
- web-install-api-navigator-install: title 短縮、Next.js 記事への内部リンク

## 見送った題材
- Kubernetes v1.38: kind・k3s・etcd の配布元（GitHub 等）がブロックされ、docker デーモンも無くクラスターを立てられない
- Firefox 161 の CSS random()・Chrome 157 の HTML-in-canvas: 対応ブラウザを取得できない
- Mistral 5 Nano: huggingface.co がブロック
- Linux 権限昇格: 再現は題材にしない
- Linux 7.4: 正式版は 12/20 予定

## 申し送り
- qiita.com・zenn.dev・b.hatena.ne.jp・Reddit・GitHub API・kernel.org・googlesource・HN Algolia が 403。qiita/reddit は 0 件。日本の反応と GitHub のリリースが見えない状態が続いている（ネットワーク許可の見直しはユーザー判断）。
- Kubernetes のような基盤 OSS を検証するには、コンテナ実行環境か GitHub への接続が必要。
- run_state.py は UTC の日付を使うため、定期実行（08:00 JST）では TZ=Asia/Tokyo を付けないと前日のフォルダになる。

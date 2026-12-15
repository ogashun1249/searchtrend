# 2026-12-15 実行まとめ

## 今日のトレンド上位5件
1. Web Install API（navigator.install）が Chrome/Edge 158 で既定有効に（Edge 公式ブログ、Publickey、HN）
2. DeepSeek-v4.1-Flash-1214 の公開（HN best 首位。API キーが必要で検証対象外）
3. Grafana Labs のオープンウェイト可観測性モデル O11y-1 Flash（27B）
4. Zed が GPUI を単独リポジトリとして公開
5. GitHub Copilot の decision models（copilot -p --decision）パブリックプレビュー

## 公開した記事
- https://qwer.date/articles/web-install-api-navigator-install
  （commit 3120f8c。Chromium 158 で実際にインストール成功、エラー条件、<install> 要素、安全にした配信スクリプトまで検証。ファクトチェックは2回目で pass）

## 見送った題材と理由
- Zed GPUI: GPU/ディスプレイが必要で headless 検証が難しい
- Copilot decision models: Qiita に実践記事あり、Copilot 認証が必要
- Grafana O11y-1 Flash: CPU のみの環境では 27B が重い
- pirateface_cli（決定的 BitTorrent infohash）: 初心者向けに遠い
- safe-c: プロジェクトの実体と日付が未確認

## 次回への申し送り
- Reddit: RSS が WebFetch で全件 SITE_BLOCKED。代替手段（old.reddit の .json や別経路）を検討したい。
- OSS リリース: GitHub API が 403 で 24 リポジトリ全滅。fetch スクリプトに gh api（認証付き）を使う案。
- 公開確認: このセッションのプロキシが qwer.date を 403 で拒否し、記事ページを開けなかった。ネットワーク許可に qwer.date を追加したい。
- GitHub Actions の Build check が push 直後に checkout の「couldn't find remote ref」で失敗した。再実行しても同じで、SHA-256 リポジトリで actions/checkout が使えない既知の問題（PR #1 で git clone 方式に直す案あり）。記事のビルド自体はローカルで成功。
- fact-checker の should（未反映・軽微）: 手順6の別オリジン用 8124 番サーバーの用意手順がない、まとめの1つ目が要点の言い直し、`/.` が 403 になる点の説明ずれ。
- main の build_site.py はまだ .html 付き URL を出力している（SEO 用の拡張子なし URL は PR #1 側）。

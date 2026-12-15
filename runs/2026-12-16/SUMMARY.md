# 2026-12-16 分（12-15 に前倒し実行）

## トレンド上位5件
1. DeepSeek-v4.1-Flash-1214 公開（HN 最上位）
2. Web Install API が Chrome / Edge 158 で既定有効に（Edge 公式ブログ 12/10、Publickey 12/15）
3. safe-c-project: Clang ベースで C/C++ のメモリ安全性をコンパイル時に検査
4. オープンウェイトモデルを BitTorrent で配るための決定的 infohash 仕様（pirateface Packing Standard v1.1）
5. Grafana O11y-1 Flash: オブザーバビリティ特化のオープンウェイトモデル

## 公開した記事
- torrent の infohash を決定的にする仕様 同じAIモデルで値がずれる理由を実測
  https://qwer.date/articles/deterministic-torrent-infohash-open-weight-models （commit a351f54）

## 見送った題材
- Web Install API（web-install-api-chrome-158）: 検証・原稿・ファクトチェック pass まで済んだが、12-15 分が同じ題材を先に公開したため取り下げ。記録は runs/2026-12-16/verify と drafts に残した。
- safe-c-project: github.com のリリース取得が 403 で検証できず。
- Grafana O11y-1 Flash: huggingface.co へ接続できず、27B は CPU 環境では重い。
- DeepSeek-v4.1-Flash: API キーが必要。
- ty 1.x: 日本語の解説が既に複数ある。

## 申し送り
- reddit は RSS がすべて SITE_BLOCKED で 0 件。GitHub API も全件失敗し、WebFetch は古い保存コピーを返すことが多い。収集は PyPI / npm レジストリの直接参照が確実だった。
- この環境からは qwer.date に接続できず、公開の表示確認はできていない。GitHub Actions の Build check は actions/checkout の段階で連続して失敗している（記事の中身とは無関係。リポジトリが SHA-256 である件が原因の可能性）。
- 同日に2本のスレッドが走ると題材が重なる。select の時点で topics.json を先に push して題材を予約する手順があると防げる。
- 検証で分かった仕様の不一致（v1.1 6章の例コードと参照実装で pad 名が変わるケース）は、上流への報告候補。

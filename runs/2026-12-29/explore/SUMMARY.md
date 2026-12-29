# ITを楽しむ 2026-12-29

## 公開
- エラー原因さがし（error-finder）の1本目: pip の error: externally-managed-environment
  - https://qwer.date/explore/pip-externally-managed-environment
  - https://qwer.date/en/explore/pip-externally-managed-environment
  - 原因6個。4個は手元で直し方まで動かし、2個（コンテナ、Homebrew）は公式文書の説明。質問の全135通りの判定を確認し、日英で一致
  - 審査は1回目 revise（must 1: uv venv の環境に pip が無く、最初の手順が失敗する）、2回目で pass

## 見送った題材
- コンテナの CPU 上限の道具（12-31 を目安）、Confidential Computing のクイズ（01-01 を目安）

## 申し送り
- Docker のデーモンが無く、Dockerfile の手順は未ビルド（部品に明記）
- 審査役が仮想環境の外の pip3 で install を誤って実行した。システムに残ったものは無いことを確認済み。再現の依頼文には「仮想環境の中だけ」と書く

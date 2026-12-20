# 事業アイデア 2026-12-21

## 公開
- ミナライ（small）: 正解データだけで社内専用の推論モデルを作る（Google Research GARL の事業化）
  - https://qwer.date/ideas/commitment-tuning-small-reasoning-model
  - https://qwer.date/en/ideas/commitment-tuning-small-reasoning-model
  - 審査 2 回目で pass（1回目の must: ラベル誤り実験の試行回数の誤記、検討メモだけを根拠にした応用先）

## no-go・見送り
- magnetar-hash-based-zkvm（Microsoft Research）: no-go。公式コード・ライセンス未公開、資金のある OSS zkVM（SP1・RISC Zero・Jolt）が取り込める位置、日本で払う顧客を示せず
- riken-room-temp-nano-acf（理研）: no-go。研究室デモ段階（接続抵抗・信頼性・量産が未開示）、狙える市場の規模の出典なし、POSTECH の近い米国特許
- boric-acid-lignin-pulping（Nature, EPFL/UBC）: no-go。1L のラボ規模で TEA/LCA なし、実証にパルプ工場規模の設備が要る
- 選考で外した: iceberg2・meridian・algopilot（過去に扱い済み）、NTT 3件（NTT 自身が製品化・時期未定）、tokeneconomizer（無償OSS多数）ほか

## 読めなかった情報源
- WebFetch の共有上限（100回/時）で、Anthropic・OpenAI・Meta・NVIDIA・IBM・DeepMind・Confidential Computing・DARPA・DOE・NSF・NIH・Stanford・Berkeley・CMU・NEDO・NEC・日立・東芝・ソニーが未取得。Nature 個別ページは client_error

## 申し送り
- scout 5 本 + collector 6 本 + analyst 4 本が同じ1時間に重なると WebFetch 上限を使い切る。scout の一覧取得を group あたり 6 回にしても足りず、collector 3 グループが 0 件になった（取り直しで回復）。scout と collect の時間をずらすか、上限の割り当てを決める
- small は 1 本出た。large は今回も 0 本（lignin は成熟度で no-go）

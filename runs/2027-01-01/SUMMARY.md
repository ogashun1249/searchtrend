# 試してみた 2027-01-01

## トレンド上位5件
1. glibc の26年前からの欠陥で一般ユーザーが root を取れる（CVE-2026-136270、HN 1,430pt）
2. Google のテスト環境からの不正なデータ持ち出し（HN 1,778pt）
3. Ladybird の Windows 版アルファ（HN 1,264pt）
4. ChatGPT Desktop が学習・解析を切っても手元のコードを送っていた（HN 1,239pt）
5. NIST の暗号アルゴリズム移行の期限（P-256 はいつまで使えるか、HN 694pt）

## 公開
- Rust 1.101 の #[optimize] を x86_64 と WebAssembly で実測
  - https://qwer.date/articles/rust-1-101-function-opt-level
  - https://qwer.date/en/articles/rust-1-101-function-opt-level
  - 検証 success。4関数 × opt-level 3種 × 属性4通り × 3環境の36ビルドを計測（2分弱）。属性はインライン展開されると消える（#[inline(never)] が要る）、-Os に speed を足しても自動ベクトル化は戻らない、-O3 に size を足すとベクトル化されない関数ではほぼ無料で wasm が 1208B→797B
  - 審査は3回目で pass（1回目: HN のポイント数と wasm の数値の取り違え、2回目: 図の命令数）

## ITを楽しむ
- Confidential Computing の3分クイズ。詳細は explore/SUMMARY.md

## SEO
- typescript-7-1-vs-7-0-benchmark: 新しい記事への内部リンク1本
- sev-snp-min-tcb-go-sev-guest: 孤立していた kubernetes-1-38-dra-partitionable-devices へのリンク1本
- ruby-4-1-zjit-vs-yjit-warmup はリンクを足すと本文が上限 5000 文字を超えるため見送り（会議からユーザーへの質問にした）

## 見送った題材
- ansible-galaxy の改ざん検知（d-20261231-1）: 第三者の配布物の改ざんを模擬する工程があり、今回は着手しなかった。会議で closed にし、模擬サーバーを立てない形（d-20270101-1）に書き直して 01-03 の回へ
- glibc の欠陥: 多くの環境が未修正の間に権限昇格の再現手順を記事にしない
- NIST の暗号移行: 手元で測れるのが鍵生成の時間程度で切り口が弱い
- fastapi-mcp-support（01-05 目安）は会議の順番どおり次回以降

## 申し送り
- 記事の本文が上限 5000 文字に張り付き、公開後に内部リンクを足せない。会議がユーザーに4択で質問した（上限を上げる／冗長な1文を削ってよいことにする／writer の 1800〜4500 文字を守らせる／何もしない）
- topics.json の HN のポイント数は収集時点の値で、執筆時には増えている。本文に書く時は取得日を添えるか取り直す
- GitHub の API と releases は403、Reddit の RSS は取れず、HN などで補った

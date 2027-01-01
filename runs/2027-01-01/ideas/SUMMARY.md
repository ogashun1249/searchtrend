# 事業アイデア 2027-01-01

## 公開
- スクナヨミ（small、/ideas/small-data-molecule-screening-saas）
  - https://qwer.date/ideas/small-data-molecule-screening-saas
  - https://qwer.date/en/ideas/small-data-molecule-screening-saas
  - MIT（Green 研究室）と BASF の研究者が公開した CheMeleon。実測データが数十〜数百件しかない分子の物性予測で、Polaris 28 ベンチマークの勝率 75%（Random Forest 68%、Chemprop 32%）、MoleculeACE 30 アッセイで 97%（同 50%）
  - 審査は1回目で pass。記事には、評価が創薬寄りで素材・化粧品の物性は含まれないこと、学習済み重み（Zenodo）の利用条件が未確認なこと、狙う国内中小研究部門の痛みを直接示す出典が無いことを明記した

## no-go（3件）
- xvr-patient-specific-xray-ct-registration（MIT、large）: 「競合と差別化」が ×。術前 CT と術中 X 線の位置合わせは Augmedics（2024）と Cydar（2021）が米国で認可済み。市販品との比較が論文に無く、既存品では足りない顧客を出典で示せない。MIT の「サブミリ」は骨盤データの 40.9% で、大腿骨の誤差の中央値は 8.0mm
- robotic-optics-bench-assembly（MIT、small に再判定）: 「収益性」が ×。組み立てから復旧までを行う製品は見つからず技術の空白はあるが、払う顧客と単価を出典で示せない。量子企業の支出は調整済みモジュールへ、量産は専用機へ向かっている
- kyoto-vhf-wisun-drone-live-video（京都大学、large、demand 由来）: 「規制・法務」が ×。VHF-IoT を商用で使う制度が未整備（総務省の計画案で令和8年度中が目途）。飛行中のドローンからの伝送は約50mまでしか確かめられていない。参入の余地はあるので 2027年4月以降に見直す価値がある

## 選考で外した研究
- selected.json の rejected に12件と理由（次点は東芝のリアルタイムブラックボックス最適化と Sakana AI の SAIL）

## demand（初回）
- 候補1件（DARPA STTR SCOPE の公募から京都大学の VHF 映像伝送へ）。analyze まで進んだが規制で no-go。demand_analyzed=1、demand_moat_x=0（競合と差別化は △ だった）

## 読めなかった情報源
- nature.com は robots.txt で ClaudeBot を断っているため papers の一覧が読めない（config/idea_sources.json の見直しを申し送り）
- zenodo.org はこの環境から 429/403 を返す。businesswire.com・citrine.io・fenwick.com も curl では読めない

## 申し送り
- 今回の go は us_public（MIT News）から。demand は1件にとどまり、効果の判定はまだ早い
- 学習済み重みのライセンス確認（Zenodo）は、この題材で事業化を進めるなら最初に済ませる必要がある

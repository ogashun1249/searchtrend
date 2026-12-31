# 金属の熱処理条件を無人で探す自動実験ラボ（東北大学・NIMS）の検討

判定: **no-go**（規模: large）

バルク金属の熱処理・X線回折・衝撃試験を無人でつなぎ週150条件以上を処理した点は新しく、国内で同じ一貫自動化を売る企業は見つからなかった。しかし、鉄鋼業の社外支出研究費は2025年度で41億円と小さく、公的機関の試験単価を当てはめると装置1台が満杯でも週100万円程度(自前の試算)にとどまり、近い先行企業の Deep Material は受託型から離れている。第三者に対価を払う国内の顧客を出典で確かめられず、採算の筋道を示せないため「収益性」を×とし no-go。

## 1. 研究の中身

東北大学金属材料研究所、NIMS、LaboRobo の研究チームが、板状の金属の熱処理、X線回折による構造解析、微小衝撃試験を、ロボットアームでつないで自動化した（https://www.tohoku.ac.jp/japanese/2026/10/press20261002-03-AI.html）。

- 新しい点: 液体・粉末・薄膜で進んでいた自動実験を、扱いにくい塊の金属に広げた。研究チームは、熱処理条件を探索できる自動実験システムはこれまでなかったと説明する（https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv-press20261002_03web_AI.pdf）。
- 速度: 人手では速くても週15条件だったのに対し、週150条件以上（https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv-press20261002_03web_AI.pdf）。
- 速度の読み方: 試料の搬送・処理・回収は1個あたり約13分で、熱処理の時間は含まない（https://www.selectscience.net/article/automated-platform-accelerates-research-on-metallic-materials）。週150条件は、24時間7日動かすと1条件あたり約67分にあたる（自前の計算）。長時間の熱処理では、この速度は出ない可能性がある。
- 大きさ: システム本体は約2 m²に収まる（https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv-press20261002_03web_AI.pdf）。
- AI の役割: 今回ベイズ最適化を使ったのは、炉の温度制御の調整。次の熱処理条件を AI が提案する閉ループは今後の課題（https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv-press20261002_03web_AI.pdf）。
- 近い先行研究: NIMS は2025年7月に、1つの超合金試料から数千件のデータを13日で作るシステムを発表している。温度に傾斜をつけた炉と、電子顕微鏡、微小な押し込み試験を使う別の方法である（https://www.nims.go.jp/eng/press/2025/07/202507070.html）。
- ライセンス: 論文は CC BY 4.0（https://api.crossref.org/works/10.1080/27660400.2026.2735657）。使われたソフト NIMO は MIT License（https://github.com/NIMS-DA/nimo）。装置の設計や制御ソフトの提供条件と、特許の有無は確認できなかった。
- 確認の限界: 論文本文は出版社のサイトが取得を拒否したため読めていない。以下は、大学が公開した詳しい発表資料と報道にもとづく。

### 評価実験の中身

**1. 自動実験と人手の実験の比較(処理速度と力学特性の精度)**

- 問題: 40×4×1.5 mm³の金属の板を入力し、熱処理、X線回折、微小衝撃試験を行って、相の割合、回折ピーク幅、荷重-変位曲線(曲げ強度、破壊吸収エネルギー)を測る。速度は1週間に処理できる条件数で比べる。
- 比べた条件: 実験のやり方を変えた。人手は速くても15条件/週(研究チームが示す従来の速度)、自動システムは150条件/週以上。精度は、人が測った硬さと、自動システムが測った曲げ強度の相関を見た(R²=0.975)。同じ物性を同じ試験で測り比べたものではない。
- 原文: 「人が測定した硬さと本システムによる自動実験で得られる曲げ強度は、高い直線相関（R²=0.975）を示し」（https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv-press20261002_03web_AI.pdf）
- 用途との一致: partial。小片の熱処理条件を多数評価する作業は同じだが、顧客が合否判定に使う規格の引張試験やシャルピー試験の値との一致は示されていない。大学の発表資料(PDF)で確認し、論文本文は開けていない。

**2. 低合金鋼の1段焼戻しと2段焼戻しの探索**

- 問題: 低合金鋼の小片に焼戻し条件を与え、得られた強度を測って条件どうしを比べる。
- 比べた条件: 焼戻しの手順を変えた。従来型の1段焼戻しと、非従来型の2段焼戻し。温度・時間の範囲、試料数は発表資料に書かれていない。
- 原文: 「非従来型 2 段焼戻しでは 1 段焼戻しを上回る高い強度が見られ」（https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv-press20261002_03web_AI.pdf）
- 用途との一致: partial。熱処理条件を探す作業は同じだが、低合金鋼の小片だけの結果で、AI が次の条件を選ぶ閉ループも、実部品や量産炉での再現も試していない。大学の発表資料(PDF)で確認し、論文本文は開けていない。

10倍という数字は、人手の速度の目安との比較であり、同じ条件の組を人と機械に処理させた競争ではない（少なくとも発表資料にその記載はない）。

## 2. 市場

| 範囲 | 数字 | 出典 |
|---|---|---|
| 国内の鉄鋼業の企業が社内で使った研究費(熱処理以外もすべて含む) | 2025年度 1257億円(前年度比10.5%減) | https://www.stat.go.jp/data/kagaku/kekka/kekkagai/pdf/2026ke_gai.pdf |
| 国内企業の社外支出研究費(分野を問わない総額) | 2025年度 鉄鋼業41億円、非鉄金属製造業89億円、金属製品製造業53億円 | https://www.stat.go.jp/data/kagaku/kekka/kekkagai/pdf/2026ke_gai.pdf |
| 世界の材料試験(装置とサービス、金属以外も含む。Mordor Intelligence) | 2026年 639.9億ドル、2031年予測 903.4億ドル、年平均7.14%成長 | https://www.mordorintelligence.com/industry-reports/material-testing-market |
| 世界の金属材料試験サービス(機械・化学・組織・非破壊などを含む。GlobalInfoResearch) | 2032年予測 398億ドル、2026〜2032年に年平均8.8%成長 | https://www.marketresearch.com/GlobalInfoResearch-v4117/Global-Metal-Material-Testing-Service-43313092 |
| 世界のラボ自動化(創薬・診断が主な需要。MarketsandMarkets) | 2026年 66.0億ドル、2031年予測 86.2億ドル、年平均6.6%成長 | https://www.marketsandmarkets.com/Market-Reports/lab-automation-market-1158.html |
| 世界のラボ自動化と自律実験室(最大の用途は創薬。Astute Analytica) | 2025年 60億ドル、2035年予測 200億ドル、年平均12.8%成長 | https://www.astuteanalytica.com/industry-report/lab-automation-and-self-driving-lab-market |
| 世界の外部提供マテリアルズ・インフォマティクス(IDTechEx) | 2037年予測 6.05億ドル、2027年比で年平均5.3%成長 | https://www.idtechex.com/ja/research-report/materials-informatics/1183 |

調査会社の数字は範囲が違うため、直接は比べられない。材料試験やラボ自動化の市場の大半は、この研究の対象ではない。

研究がそのまま取れる市場（SAM）は、鉄鋼・自動車部品・積層造形などのメーカーが、小さな試験片で熱処理条件をふるい分ける実験のうち、社外に出せるものに限られる。この範囲の金額を示す出典は見つからなかった。手がかりになる社外支出研究費は、鉄鋼業で41億円、非鉄金属で89億円、金属製品で53億円しかない（2025年度、https://www.stat.go.jp/data/kagaku/kekka/kekkagai/pdf/2026ke_gai.pdf）。これは分野を問わない総額なので、対象はさらに小さい。ただし試験の外注費が別の費目に入る場合があり、上限とは言い切れない。産業分類は企業の再編で変わるため、前年度比にも注意が要る（https://www.stat.go.jp/data/kagaku/kekka/kekkagai/pdf/2026ke_gai.pdf）。

## 3. 競合と実装例

- **JFEテクノリサーチ(日本)**（https://www.jfe-tec.co.jp/download/pdf/3S4J-037-00.pdf）: 小さな試験片で実工程の熱履歴を再現し、熱処理条件の最適化を支援する受託。高周波加熱とガス冷却も共通する。資料には多数条件の無人処理や衝撃試験までの一貫自動化の記載がなく、研究の違いは条件数の多さと工程のつながり。
- **FAST Center(Scot Forge、米国)**（https://www.scotforge.com/fast）: 熱処理と、ASTM 規格の引張・シャルピー・硬さ試験を大量に回す自動化ラボ。規格試験に対応する点では研究より実用に近い。米国の産業基盤と国防総省の研究を支えるための施設で、X線回折を一連の自動工程に含むという記載は見当たらない。
- **Deep Material(創材深造、中国)**（https://eu.36kr.com/en/p/3985466314587140）: 金属向けの自動ハイスループット実験室 M-Lab と AI を持ち、実験室の一式を大学や研究機関に販売する。2026年9月に約1億元を調達した。材料の量産まで手がけ、研究より事業化が進んでいる。
- **Texas A&M ARM-MIP(米国)**（https://news.engineering.tamu.edu/news/2026/08/03/texas-am-to-build-first-national-self-driving-laboratory-for-metals-open-to-researchers-nationwide/）: NSF の2490万ドルで作る金属の自律実験施設。学術利用は無料、企業は商用条件で使える。合金の探索が中心で、日本国内の拠点ではない。
- **TsubameLab(日本)**（https://tsubame-lab-website.pages.dev/）: 研究の共著者の稲川氏が CAIO を務めるラボ自動化の企業。数百万円からの導入支援を行うが、公開ページの対応操作は分注・秤量など製薬・化学向けが中心。研究の知見に最も近く、後発が優位を取りにくい。
- **ZwickRoell roboTest(ドイツ)**（https://zwickroell.com/products/automated-testing-systems/robotest-i-robotic-testing-system）: 衝撃試験や引張試験を自動化する市販装置。1〜2年で投資を回収できるのが一般的と説明する。熱処理とX線回折は含まず、研究はその前工程までつなぐ。
- **Radical AI(米国)**（https://pulse2.com/radical-ai-55-million-series-seed-raised-for-advancing-materials-research）: AI と自動実験で新材料を開発する企業で、5500万ドルを調達した。研究は新組成ではなく、既存の鋼の熱処理条件に向く。

**参入の余地はあるか。** 既存のものがあるだけでは no-go にしない。候補になる顧客は、国内で多数の熱処理条件を試したいが自動化設備を持たない鋼材・部品メーカーである。FAST Center は米国の産業基盤と国防総省の研究を支える施設で（https://www.scotforge.com/fast）、JFEテクノリサーチの資料には多数条件の無人処理の記載がない（https://www.jfe-tec.co.jp/download/pdf/3S4J-037-00.pdf）。この点で隙間はありうるので「競合と差別化」は△とした。ただし、その顧客が今のサービスに不満を持ち、対価を払うことを示す出典は見つからなかった。「見つからなかった」ことは「競合がいない」証明でもない。

## 4. ビジネスモデル

- **受託の試験・条件最適化**（JFEテクノリサーチ、https://www.jfe-tec.co.jp/download/pdf/3S4J-037-00.pdf）: メーカーの材料開発部門が案件ごとに払う。価格は資料に書かれていない。
- **自動実験室の販売と材料の供給**（Deep Material、https://eu.36kr.com/en/p/3985466314587140）: 実験室の一式を大学や研究機関が購入し、材料は配合、工程の条件、部品、長期供給やライセンスの形で企業に渡す。創業者の方針で、2023年以降は受託型の開発から離れ、自社主導の材料開発に切り替えた（https://36kr.jp/373962/）。
- **導入支援と月額制のクラウドラボ**（TsubameLab、https://tsubame-lab-website.pages.dev/）: 導入支援は数百万円から、納期は2〜6か月。クラウドラボは提供予定。

**粗利の試算（自前の計算）**: 高知県の公設試験所では衝撃試験が1件2350円（県外企業は2倍、https://www.pref.kochi.lg.jp/_files/00138819/R7seisan_iraishiken.pdf）、東北大学のX線回折は成果非公開の学外利用で1時間4400円（2023年4月の料金表、https://www.cints.tohoku.ac.jp/wp-content/uploads/2023/09/分析コア料金表202304.pdf）。1条件に衝撃試験1件とX線回折1時間を当てると6750円、週150条件で約101万円になる。これは稼働率100%の売上で、熱処理の料金は含まない。装置の償却、人件費、試験片の加工費もここから出す。試験の単価で売る限り、採算の余地は小さい。

始めるとすれば、(1) 1社の過去データで小片と規格試験の換算を確かめる、(2) 有償の試行契約、(3) 装置の設置と保守、の順になる。

## 5. 提供の形

- 受託の自動実験: 鋼材・自動車部品メーカーの材料開発者が素材を送り、熱処理条件と構造・力学特性の対応表を受け取る。
- 装置の設置: メーカーの研究所に約2 m²の自動実験セルを置き、保守と条件提案ソフトを継続契約で提供する。
- 既存装置へのソフト提供: 手持ちの炉や試験機のデータを集めて次の条件を提案する。装置を持たずに始められるが、この研究の強みであるハードの統合は使わない。

## 6. 技術スタック

- 高周波誘導加熱炉(ガス冷却つき)と PID 制御
- 6軸ロボットアーム、試料の自動供給・回収
- X線回折装置と自動解析
- 微小衝撃試験機(荷重-変位曲線)
- NIMO / PHYSBO によるベイズ最適化(Python)
- 工程・構造・特性を階層で持つデータベース
- 規格試験(引張・シャルピー)との換算モデル

## 7. 規模の分類

**large**。炉、X線回折装置、試験機、ロボットを統合した専用設備と、材料・装置・制御の専門家がそろって必要になる。近い例の投資額も大きい（ARM-MIP は6年で2490万ドル、https://news.engineering.tamu.edu/news/2026/08/03/texas-am-to-build-first-national-self-driving-laboratory-for-metals-open-to-researchers-nationwide/）。装置そのものの価格は公表されていない。

## 8. 参入の検証

| 項目 | 判定 | 理由 | 出典 |
|---|---|---|---|
| 顧客の課題の強さ | △ | JFEテクノリサーチは、熱処理条件の決定には実工程での繰り返し試験が必要で、時間と費用がかかると説明する。ただし売り手と研究者の説明であり、週150条件もの探索に対価を払う顧客の声は見つからなかった。 | https://www.jfe-tec.co.jp/download/pdf/3S4J-037-00.pdf |
| 市場規模と成長 | △ | 材料試験の世界市場は伸びる予測だが、国内の鉄鋼業の研究費は2025年度に10.5%減った。熱処理条件の探索だけを切り出した金額は見つからなかった。 | https://www.stat.go.jp/data/kagaku/kekka/kekkagai/pdf/2026ke_gai.pdf |
| 競合と差別化 | △ | 国内で熱処理から構造解析、力学試験までの一貫自動化を売る企業は見つからず、余地はありうる。一方で米国と中国には近い自動化ラボがあり、国内には同じ目的の受託がある。 | https://www.scotforge.com/fast |
| 技術の成熟度 | △ | 一体の試作機が動いた段階で、TRL は4〜5程度と見る(筆者の判断)。AI が次の条件を選ぶ閉ループ、組織写真の自動取得は今後の課題。 | https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv-press20261002_03web_AI.pdf |
| 必要な資金と期間 | △ | 装置の価格は公表されていない。近い例では ARM-MIP が6年で2490万ドル、Deep Material が約1億元を調達しており、大きな先行投資が前提になる。 | https://news.engineering.tamu.edu/news/2026/08/03/texas-am-to-build-first-national-self-driving-laboratory-for-metals-open-to-researchers-nationwide/ |
| 規制・法務 | △ | X線装置の使用にはエックス線作業主任者の選任が原則必要(外側に管理区域が生じない構造なら不要な場合がある)。50Wを超える高周波利用設備は許可の対象だが、2026年11月に制度が改正されており、最新の区分の確認が要る。 | https://www.mhlw.go.jp/content/11201250/001280684.pdf |
| 知財とライセンス | △ | 論文は CC BY 4.0、NIMO は MIT License。装置の設計や制御ソフトの提供条件、特許の有無は確認できなかった。 | https://api.crossref.org/works/10.1080/27660400.2026.2735657 |
| 販売チャネル | △ | 材料メーカーの研究所や試験会社への直販が考えられるが、鉄鋼業の社外支出研究費は41億円で、外に出る予算が小さい。 | https://www.stat.go.jp/data/kagaku/kekka/kekkagai/pdf/2026ke_gai.pdf |
| 収益性 | × | 公的機関の単価(衝撃試験2350円、X線回折1時間4400円)を週150条件に当てはめても週約101万円で、装置・人件費・保守をまかなえる根拠がない。成果に応じた高い単価を払う国内の顧客も確かめられず、Deep Material は2023年以降、受託型の開発から離れた。 | https://36kr.jp/373962/ |
| 主なリスクと打ち手 | △ | 小片の結果が規格試験や量産炉と合わないリスクが大きい。装置を作る前に、1社の過去データと規格試験で換算の精度を確かめ、有償の試行契約を取る必要がある。 | https://www.tohoku.ac.jp/japanese/newimg/pressimg/tohokuuniv-press20261002_03web_AI.pdf |

高周波利用設備の許可の条件は総務省の案内による（https://www.soumu.go.jp/soutsu/kyushu/other/high.html）。

### 判定が変わる条件

次の3つが確かめられれば、go を検討し直せる。

1. 国内の鋼材・部品メーカーが、試験の単価ではなく条件探索の成果に対して払った契約の例。
2. 小片の結果が、規格の引張試験・シャルピー試験や量産炉の結果を予測できるという実証。
3. 東北大学・TsubameLab からの技術の提供条件。

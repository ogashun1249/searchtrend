# 事業アイデア 2026-12-19

## 公開した記事
なし（0本）。4件を事業性検討し、すべて no-go。数合わせはしない方針のため見送り。

## 検討して no-go になった研究
- lars-ondevice-llm-finetune（MIT CSAIL、small）: 端末上の LoRA 微調整は Unsloth・QVAC Fabric など無料 OSS で既にでき、LARS は後から組み込める一機能にとどまる（競合と差別化 ×）。コードとライセンスも未確認。論文初版は 2026-04 で、12-17 は MIT News の日付。
- communitykv-long-context-decoding（Amazon Science、small）: 手法が公開済みで、TensorRT-LLM・kvpress・vLLM が無償で取り込める立場。小さな事業が続けて課金できる差別化が言えない（競合と差別化 ×、収益性 ×）。
- ucl-iodine-aqueous-battery（UCL、Nature、large）: TRL 3〜4 程度。定置用 LFP パックが 70ドル/kWh（BNEF 2025）まで下がり、亜鉛系の先行企業も苦戦（×4）。
- radio-sleep-antidepressant-adherence（MIT CSAIL ほか、large）: Katabi 教授の Emerald Innovations が同じセンサーを治験向けに提供済み。後ろ向き研究で実臨床の準備ができていない（×4）。

## 選ばなかった候補
- commitment-tuning-garl: コード公開不明、LARS と領域が重複
- magnetar-pq-zkvm: RISC Zero・SP1 など先行が多い
- fujitsu-kozuchi-photon、NTT 系3件: 当事者自身が製品化中、または通信事業者の設備前提
- 産総研の電池材料2件: 一次情報 URL が 403 で読めず
- UC Davis 室温 MEMS 赤外センサー: lookback 超過

## 読めなかった情報源
- JST・NEDO・産総研・理研・NIST・Stanford・CMU・research.google・research.ibm.com・sakana.ai・arXiv API・optics.org がプロキシで 403 または空応答。WebFetch の上限で Nature・Science の一覧、日立・NEC・PFN も未取得。

## 次回への申し送り
- 候補が少なく、AI 系の研究は既存 OSS に取り込まれやすく差別化が出にくい。「OSS に取り込まれても残る価値（データ・運用・規制対応・業界特化）」がある研究を狙う切り口を会議で検討したい。
- 研究機関の一次サイトが多く 403。読める出典（MIT News、amazon.science、group.ntt、ucl.ac.uk）を優先するよう scout の探し先を見直すとよい。

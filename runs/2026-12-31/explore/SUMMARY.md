# ITを楽しむ 2026-12-31

## 公開
- ミニツール（mini-tools）の2本目: コンテナの CPU 上限で応答は何ミリ秒遅くなる？ 計算ツール
  - https://qwer.date/explore/container-cpu-limit-latency-calculator
  - https://qwer.date/en/explore/container-cpu-limit-latency-calculator
  - 計算は212組で別の計算と一致。実測は上限ありの17条件で、仕事量が配分のちょうど整数倍の時は目安を超える回が多い（上限1・200ms の4並列で100回中19回）。外れも載せた
  - cgroup v1 での計測。cgroup v2 と Kubernetes の上では未測定
  - 審査は1回目 revise（must 2: 整数倍の注意の判定、実習の説明の誤り）、2回目で pass

## 見送った題材
- Confidential Computing のクイズ（01-01 を目安）

## 申し送り
- 計測する工程どうしは並べない。別の工程のビルドと重なり、最初の計測を捨てて約20分かかった
- 整数倍の注意を出す境目（配分の4%）は、配分2回分での計測だけが根拠

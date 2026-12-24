---
title: Bun 1.5の実測 bun compileでExpressの起動が約1/4
keyword: Bun 1.5
slug: bun-1-5-compile-aot-benchmark
date: 2026-12-23
level: 初級
description: Bun 1.5のbun compileで同じExpressのAPIを動かすと、起動はNode.jsの約1/4、最大メモリは約半分でした。公式値との比較、Honoで遅くなった例、動かないコードも載せます。
category: devtools
tags: [bun, node.js, typescript, express, 性能測定]
stack: [Bun 1.5.0, Node.js 26.15.0, Express 5.3.0, Hono 5.0.5, Terser 5.51.4]
sources:
  - https://bun.com/blog/bun-v1.5
  - https://bun.com/docs/compiler/aot
  - https://bun.com/docs/compiler/troubleshooting
  - https://www.publickey1.jp/blog/26/bun_15javascripttypescriptaot.html
verify_dir: runs/2026-12-23/verify/bun-1-5-compile-aot-benchmark
---

> **この記事のポイント**
> - {{Bun|JavaScript や TypeScript のプログラムを動かすソフト。部品の導入やファイルの結合もできる}} 1.5 の `bun compile` で、JavaScript や {{TypeScript|JavaScript に「この値は数値」といった型の情報を足した言語}} のプログラムを、実行前に丸ごと{{機械語|CPU が直接読んで実行できる命令の並び。人が書いたコードを変換して作る}}へ変換できるようになりました。
> - 自作の小さな {{Express|Node.js で古くから使われている、サーバーを作るための部品集}} の {{API|プログラムどうしがデータをやり取りするための窓口}} では、起動が {{Node.js|JavaScript をブラウザーの外、たとえばサーバーで動かすための定番のソフト}} の 70.9ms から **18.0ms（約1/4）** に縮み、最大メモリも約半分でした。
> - 何度も起動し直すコマンドやサーバーに向きます。動かし続けるサーバーでは遅くなる例もあり、測ってから決めるのが安全です。

## 解説：Bun 1.5 に入った bun compile とは

Bun 1.5 が 2026 年 12 月 18 日に発表されました。話題の中心は、コードを実行前に機械語へ変換する {{AOT|Ahead-of-Time の略。プログラムを動かす前に、機械語への変換を済ませておく方式}} コンパイラー `bun compile` です。

公式ブログは、Claude Code が AOT に切り替えて CPU とメモリの使用を 40% 減らしたと発表しています（手元では未検証です）。国内では Publickey が 12 月 21 日に報じました。

手元の Express のサーバーは、Node.js で動かすのと同じコードのまま変換できました。{{Hono|小さく軽いことが特徴の、サーバーを作るための部品集}} は、API の処理は共通で、起動部分だけ Node.js 用と Bun 用に分けています。変換したのは Bun 用です。

ただし公式ドキュメントは、この機能を実験的（experimental）としています。

## 技術のしくみ：機械語への変換を実行前に済ませる

![express.ts と部品を bun compile がまとめ、型を調べ、機械語に変換して1つの実行ファイルにする流れ](fig:how-it-works)

Node.js やこれまでの Bun は {{JIT|Just-in-Time の略。プログラムを動かしながら、よく使う所を機械語に変換する方式}} です。`bun compile` はこの変換を先に済ませ、すぐ動かせるファイルを1つ作ります。

![Node.js、Bun の JIT、bun compile の3通りで、起動時に行う作業と最初の応答までの時間を比べた図](fig:before-after)

引き換えに、変換の時点で中身が決まらないコードは苦手です。

この違いは[JITとAOTの違いを5問で確かめる](/explore/jit-aot-quiz)クイズで試せます。

## 実践：Express の API を bun compile で変換して測る

### 環境と依存関係

| 項目 | バージョン・内容 |
|---|---|
| OS | Ubuntu 24.04.5 LTS（仮想マシン＝ソフトで作った別のコンピューターの中で動作） |
| CPU / メモリ | Intel Xeon 2.30GHz 4コア / 15GiB |
| Bun | 1.5.0 |
| Node.js | 26.15.0（公式の測定と同じ版） |
| サーバーの部品 | Express 5.3.0、Hono 5.0.5、@hono/node-server 2.1.13 |

性能の測定には {{autocannon|サーバーに大量のリクエストを送り、1秒に何件さばけるかを測る道具}} 9.0.0 も使いました。もう1つの題材は {{Terser|JavaScript のファイルから空白などを削って小さくする、圧縮用の道具}} 5.51.4 です。

### 手順

Node.js 26.15.0 が入っている前提で、Express の起動時間を比べるところまでを再現します。作業はすべて `bun-aot` フォルダーの中で行います。

1. フォルダーを作って移動します。

```bash
mkdir bun-aot && cd bun-aot
```

2. {{npm|Node.js に付いてくる、公開された部品（パッケージ）を入れる道具}} の設定ファイルを作ります。

```bash
npm init -y
```

3. Bun と Express を、版を固定して入れます。ここと次の手順で `npm warn install-scripts` と出ますが、手元ではそのまま進めました（npm 11.21.3）。

```bash
npm i --save-exact bun@1.5.0 express@5.3.0
```

4. 型の情報を入れます。`bun compile` は変換の前に型を調べます。

```bash
npm i -D @types/express@5.0.6 @types/node@26.6.12 @types/bun@1.5.0
```

5. 応答に使うデータのファイルを作ります。

```{ .ts title="data.ts" }
export type User = { id: number; name: string; tags: string[] };
export const users: User[] = Array.from({ length: 100 }, (_, i) => ({
  id: i,
  name: `user-${i}`,
  tags: ["a", "b", `t${i % 7}`],
}));
export const port = Number(process.env.PORT ?? 3000);
```

6. サーバー本体を作ります。

```{ .ts title="express.ts" }
import express from "express";
import { users, port } from "./data";

const app = express();
app.use(express.json());
app.get("/", (_req, res) => {
  res.type("text").send("ok");
});
app.get("/users/:id", (req, res) => {
  const user = users[Number(req.params.id)];
  if (!user) {
    res.status(404).json({ error: "not found" });
    return;
  }
  res.json({ ...user, score: user.name.length * 10 });
});
app.post("/echo", (req, res) => {
  res.json({ received: req.body });
});
app.listen(port, "127.0.0.1");
```

7. 起動から最初の応答までを測るスクリプトを作ります。

```{ .js title="measure.mjs" }
// 起動してから最初の応答までの時間を測る: node measure.mjs <回数> <コマンド> [引数...]
import { spawn } from "node:child_process";
import { setTimeout as sleep } from "node:timers/promises";
const [n, cmd, ...args] = process.argv.slice(2);
const url = "http://127.0.0.1:3100/users/7", times = [];
for (let i = 0; i < Number(n); i++) {
  const t = performance.now();
  const p = spawn(cmd, args, { env: { ...process.env, PORT: "3100", NODE_ENV: "production" } });
  for (;;) {
    try { await (await fetch(url, { headers: { connection: "close" } })).text(); break; }
    catch { await sleep(1); }
  }
  times.push(performance.now() - t);
  p.kill("SIGKILL");
  await new Promise((r) => p.once("exit", r));
}
times.sort((a, b) => a - b);
console.log(`中央値 ${times[times.length >> 1].toFixed(1)}ms  最小 ${times[0].toFixed(1)}ms  最大 ${times.at(-1).toFixed(1)}ms`);
```

8. 比較用に、Node.js で動かす版を1ファイルに{{バンドル|自分のコードと使っている部品を、1つのファイルにまとめる作業}}します。

```bash
npx bun build express.ts --target=node --minify --production --outfile=server.node.mjs
```

9. 同じ `express.ts` を機械語に変換します。Express の部品について警告が出ますが、`server` というファイルはできます。

```bash
npx bun compile express.ts --outfile=server
```

10. Node.js 版の起動を 21 回測ります。

```bash
node measure.mjs 21 node server.node.mjs
```

```text
中央値 76.5ms  最小 62.4ms  最大 132.2ms
```

11. 変換した版も同じ回数だけ測ります。

```bash
node measure.mjs 21 ./server
```

```text
中央値 23.0ms  最小 18.5ms  最大 51.4ms
```

### 結果

下の表は、手順とは別の測定スクリプトで取った値です。起動は各31回、メモリと処理量は各5回の{{中央値|数値を小さい順に並べたとき、ちょうど真ん中に来る値}}を載せました。値は「Node.js / Bun の JIT / `bun compile`」の順です。処理量はサーバーを1コアに固定し、64接続で測りました。

公式の測定プログラムは入手できず、API は自作です。CPU も公式は 2.5GHz、手元は 2.3GHz なので、差は傾向として読んでください。

| 測ったもの | 公式値（公式ブログ） | 手元値・条件の違い |
|---|---|---|
| 起動 Express（ms） | 112 / 78 / 22 | 70.9 / 57.3 / 18.0<br>測り直し 87.0 / 78.0 / 23.5 |
| 起動 Hono（ms） | 104 / 22 / 9 | 66.5 / 11.8 / 6.0<br>測り直し 79.1 / 13.0 / 7.1<br>Node.js は @hono/node-server、Bun は Bun.serve（公式と同じ） |
| 起動 Terser（ms） | 87 / 54 / 15 | 83.5 / 51.3 / 14.4<br>手元は `--version` の時間。公式の測り方は未確認 |
| 最大メモリ Express（MiB） | 98 / 88 / 53 | 100.6 / 76.4 / 50.9<br>負荷をかけた後の最大値 |
| 最大メモリ Hono（MiB） | 173 / 56 / 36 | 97.2 / 42.1 / 28.7<br>同上。起動部分の違いは起動の行と同じ |
| 慣らし運転後の処理量 Express | 1秒の処理量で、AOT は JIT より 11% 遅い（CPU が計算に使った時間では JIT 4.8 秒、AOT 5.1 秒） | 31,635 / 45,847 / 51,824 件/秒<br>AOT の方が速く、公式と逆 |
| 慣らし運転後の処理量 Hono | CPU が計算に使った時間は JIT 3.4 秒、AOT 3.7 秒（差は約9%。公式は10%未満を誤差としている） | 59,327 / 114,190 / 98,437 件/秒<br>AOT の方が遅い |

#### 起動とメモリは公式と同じ傾向

起動はどれも `bun compile` が最速でした。測り直した Express と Hono では、順位も同じでした。ただ、同じ構成でも中央値が **1回目と2回目で約1〜4割** 動いたので、細かい差は読めません。

Express の最大メモリは Node.js より約 49%、Bun の JIT より約 33% 減りました。

#### 動かし続けると、速いとは限らない

JIT は動かすうちに速くなります。そこで 20 秒の慣らし運転の後、JIT と AOT を続けて測る比較を7回ずつ加えました。

- Express は、AOT が JIT の 1.31 倍で、7回とも上でした。データを送る POST では 1.10 倍で、上だったのは7回中5回です。
- Hono は 0.81 倍でした。**AOT の方が約 19% 遅く**、上回ったのは7回中1回だけです。

Express が公式と逆になった原因は切り分けていません。比も 1.09〜1.79 倍と幅がありました。

#### コマンドラインの道具でも効く

Terser で 1,050 行を圧縮すると、Node.js の 181.8ms に対して 37.8ms でした（15回の中央値）。圧縮した中身は3通りとも同じです。

#### ファイルは小さくなるが、まだ大きい

- 「hello world」を表示するだけの場合、JIT を同梱する `bun build --compile` は 161.1MB、`bun compile` は 70.4MB でした。プログラムが使わない Bun や Node.js の機能を取り除く `--trim` を付けると、19.4MB まで減りました。
- Express のサーバーは 84.4MB で、`--trim` でも 63.8MB 残りました。変換にかかった時間は約 2 秒です。

#### 動かない・遅くなるコード

- `import()` は、動いている途中で別のファイルのコードを読み込む書き方です。変換時に含めていないファイルを読むと、変換は通るのに実行時に失敗します。実行時の読み込みを許可する `--aot-allow-code-from-disk` を付けると動きました。
- `Array.prototype.push`（配列に値を足す標準の機能）を自作の処理に差し替えると、実行時にエラー（TypeError）になります。
- `const port: number = "3000"` のような型の誤りがあると、変換が止まります。`bun run` では動いていたコードです。
- 文字列からコードを作る `eval` と `new Function` は動きました。ただ、中身が実行時に決まる `new Function` のループは 204〜264ms で、JIT（91〜93ms）の2倍以上かかりました。
- Linux で macOS 向けのファイルは作れません（変換が止まります）。

最初の2つは、変換時に警告が出るだけでファイルはできてしまいます。

## まとめ

- 処理量が目的なら、慣らし運転後の値で JIT と比べます。
- 変換時の警告が出た機能は、実際に動かして確かめます。
- まず手元の小さなコマンドを1つ `npx bun compile` にかけ、起動時間とエラーの有無を見てください。

### 活かし方

取り入れやすいのは、社内で配るコマンドラインの道具です。短い処理ほど起動の差が効きます。ファイル1つで渡せますが、相手の OS ごとに変換が必要です。

{{サーバーレス|サーバーの管理を任せ、呼ばれた時だけプログラムを動かすクラウドの使い方}}の初回の待ち時間や、メモリ量で課金される環境の節約にも使えそうです。使わない間は止めておく小さな API を、安く提供するサービスも考えられます（どちらも未検証）。

処理を別の言語で書いて速くする方法もあります（[Next.js 16.5のGoサポートを試した：route.goと性能の実測](/articles/nextjs-16-5-go-support)）。`bun compile` なら、JavaScript のコードを残したまま起動とメモリを改善できます。

## 参考リンク

- [Bun 1.5（公式ブログ）](https://bun.com/blog/bun-v1.5)
- [bun compile の AOT（公式ドキュメント）](https://bun.com/docs/compiler/aot)
- [bun compile の困ったとき（公式ドキュメント）](https://bun.com/docs/compiler/troubleshooting)
- [Publickey の記事](https://www.publickey1.jp/blog/26/bun_15javascripttypescriptaot.html)

---
topic: bun-1-5-compile-aot-benchmark
result: success
environment: Ubuntu 24.04.5 LTS (Linux 6.18.44, KVM の仮想マシン), Intel Xeon 2.30GHz 4コア, メモリ15GiB, Bun 1.5.0, Node.js 26.15.0（公式と同じ版）, Express 5.3.0, Hono 5.0.5, @hono/node-server 2.1.13, Terser 5.51.4, autocannon 9.0.0
---
## 試したこと
1. 同じ小さな API（GET 2本、POST 1本）を Express・Hono・node:http で書き、Node.js / Bun(JIT) / `bun compile`(AOT) で動かした。全構成で応答の状態コードと本文が同じことを確認。
   Node と Bun(JIT) には `bun build --minify` で1ファイルにまとめたものを渡した。Express だけは、まとめない「ふつうの Node」も測った。
2. 起動（プロセス開始から最初の応答まで）: 各31回、順番は毎周シャッフル。全体を2回実施。
3. 負荷: サーバーを1コアに固定、autocannon は別の3コア、64接続、応答本文を照合。最初の10万件、その後20秒暖機、8秒計測。各5回。
4. 暖機後の JIT と AOT を続けて測る対の比較: Express GET、Hono GET、Express POST を各7回。
5. Terser 5.51.4 を `bun compile terser` でコンパイルし、起動・処理時間と出力の一致を確認。
6. 制限: 動的 import、eval / new Function、組み込みの書き換え、型エラー、クロスコンパイル。

試していないこと: Claude Code の40%減、Fastify、Prettier、macOS / Windows / Arm、公式ベンチのサーバー（test/aot/servers）、実際のサーバーレス環境、OpenTelemetry など個別パッケージ、バイナリの安全性。

## 結果
### 起動（ms、中央値。手元は「1回目 / 2回目」）
| | Node.js | Bun JIT | bun compile | 公式（Node / JIT / AOT） |
|---|---|---|---|---|
| Express | 70.9 / 87.0 | 57.3 / 78.0 | 18.0 / 23.5 | 112 / 78 / 22 |
| Hono | 66.5 / 79.1 | 11.8 / 13.0 | 6.0 / 7.1 | 104 / 22 / 9 |
| node:http | 53.4 / 66.8 | 23.4 / 27.8 | 11.4 / 12.7 | 67 / 35 / 12 |

- まとめずに動かした Express + Node.js は 99.6 / 120.4 ms。
- AOT が最速という順位は2回とも同じ。同じ構成でも1回目と2回目で中央値が約1〜4割動く環境なので、細かい差は読まない。

### 最大メモリ（VmHWM、暖機と計測の後、MiB、5回の中央値）
| | Node.js | Bun JIT | bun compile | 公式（Node / JIT / AOT） |
|---|---|---|---|---|
| Express | 100.6 | 76.4 | 50.9 | 98 / 88 / 53 |
| Hono | 97.2 | 42.1 | 28.7 | 173 / 56 / 36 |
| node:http | 89.9 | 70.7 | 42.5 | 89 / 74 / 46 |

### 暖機後の処理量（1コア）
5回の中央値と範囲（リクエスト/秒）
| | Node.js | Bun JIT | bun compile |
|---|---|---|---|
| Express | 31,635 (28,792〜32,898) | 45,847 (43,229〜52,090) | 51,824 (43,277〜62,824) |
| Hono | 59,327 (52,529〜71,466) | 114,190 (96,630〜120,080) | 98,437 (86,860〜115,191) |
| node:http | 76,350 (56,819〜83,157) | 94,354 (62,655〜101,339) | 109,859 (85,244〜115,955) |

対の比較（別に7回ずつ。AOT ÷ JIT の比の中央値）
| | 比 | AOT が速かった回 |
|---|---|---|
| Express GET | 1.31 | 7/7 |
| Express POST | 1.10 | 5/7 |
| Hono GET | 0.81 | 1/7 |

- **公式と合わない点**: 公式は「暖機後の Express は AOT が JIT より11%遅い」。手元の小さな API では逆に AOT の方が速かった。
- AOT が JIT に負ける場面は Hono で確認（約19%遅い）。公式の CPU 時間の表でも Hono は AOT 3.7s、JIT 3.4s で、向きは同じ。
- 見立て: 公式とは API の中身が違う（手元の Express は10万件あたり CPU 約2秒、公式は約5秒）。原因は切り分けていない。

### Terser 5.51.4（ms、中央値）
| | 回数 | Node.js | Bun JIT | bun compile |
|---|---|---|---|---|
| `--version` | 31 | 83.5 | 51.3 | 14.4 |
| 1,050行を圧縮 | 15 | 181.8 | 194.9 | 37.8 |
| 35,053行を圧縮 | 3 | 2014 | 1950 | 990 |

- 公式の起動は 87 / 54 / 15 ms で、`--version` の値と近い。ただし公式が何を起動として測ったかは確かめていない。
- 圧縮した出力は3通りともハッシュが同じ。35,053行は3回だけで、ばらつきも大きい（Node.js 1444〜2449 ms）。

### サイズとコンパイル時間（MB = 100万バイト）
| | `--no-aot`（JIT同梱） | `bun compile` | `--trim` 付き | コンパイル時間 |
|---|---|---|---|---|
| hello world | 161.1（`bun build --compile`） | 70.4 | 19.4 | 計測なし |
| Express | 162.3 | 84.4 | 63.8 | 約2.0秒（6回、1.96〜2.20秒） |
| Hono | 161.2 | 72.5 | 39.8 | 0.40秒（1回） |
| node:http | 161.1 | 74.5 | 42.8 | 0.85秒（1回） |
| Terser | 計測なし | 86.0 | 計測なし | 2.06秒（1回） |

- hello world は公式の数字（160.5 / 69.5 / 19.4 MB）とほぼ同じ。
- Express は `--trim` でも63.8 MB 残る。`--trim` の出力は、動的なパスの import() / require() が depd と express/lib/view.js にあると示した。

### 制限
| 試したこと | `bun run` | `bun compile` |
|---|---|---|
| ビルドに含めていないファイルを実行時に import() | 動く | 警告つきでビルドでき、実行時に `Cannot load ... it isn't in this executable`。`--aot-allow-code-from-disk` で動いた |
| `Array.prototype.push` の書き換え | 動く | 警告つきでビルドでき、実行時に TypeError |
| `const port: number = "3000"` | 動く（3000 と表示） | TS2322 でビルドが止まる |
| `eval`、`new Function` | 動く | **動く**。`--disallow-code-generation-from-strings` を付けると EvalError |
| macOS 向けの `--target` | 試していない | `can't cross-compile` でビルドが止まる |

- 実行時まで中身が決まらない `new Function` のループは AOT 204〜264 ms、JIT 91〜93 ms で、AOT が2倍以上遅い。同じループをふつうの関数で書くと AOT 58〜60 ms、JIT 89〜93 ms で AOT が速い。
- `new Function` に定数の文字列を渡した場合は AOT でも遅くならなかった（58〜60 ms）。見立て: ビルド時にコンパイルされている。

## 記事で使える事実（実測・確認済み）
- Express の起動は、同じ1ファイルを動かした Node.js の約1/4（18.0 対 70.9 ms、2回目 23.5 対 87.0 ms）。
- Express の最大メモリは Node.js 100.6 → 50.9 MiB（約49%減）、Bun JIT 76.4 → 50.9 MiB（約33%減）。公式の JIT 比39%減より小さい。
- コードの書き換えなしで Express・Hono・node:http・Terser がコンパイルでき、試した範囲の出力は Node.js と同じだった。
- 暖機後は一律に速い・遅いとは言えない。Express は AOT、Hono は JIT が速かった。
- 公式ドキュメントは `bun compile` を experimental（実験的）と書いている。

## 記事で使えるコード
`example/data.ts`、`example/express.ts`（サーバー）、`example/measure.mjs`（起動時間を測る）。3つで45行。
```bash
npm i --save-exact bun@1.5.0 express@5.3.0
npm i -D @types/express @types/node @types/bun
npx bun build express.ts --target=node --minify --production --outfile=server.node.mjs
npx bun compile express.ts --outfile=server
node measure.mjs 21 node server.node.mjs
node measure.mjs 21 ./server
```
measure.mjs の手元の結果（21回の中央値）: Node.js 76.5 ms、Bun JIT 64.5 ms、bun compile 23.0 ms。上のコマンドはファイル名を記事用に短くしたもの。実際に打った形は `app/build.sh` と log.md にある。

express.ts
```ts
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
## 注意点・ハマりどころ
- 公式ベンチのソースは取得できず（GitHub へのアクセスがこのセッションで許可されていない）、API は自作。公式値との比較は「似た条件での傾向」として書く。
- 起動の測定は Python から起動し、約0.2 ms 間隔で接続を試して最初の200応答まで。example の measure.mjs は別の測り方なので値が少し違う。
- メモリの VmHWM には、ファイルから読み込まれた分（実行ファイル自体など）も含む。
- 仮想マシンでばらつきが大きい。対の比較でも Express GET の比は 1.09〜1.79 と幅がある。
- node:http と Hono の一部では、サーバーのコアの使用率が 91〜98% で、負荷をかける側が少し足りていない可能性がある。
- 起動1回目の個々の値は2回目の実行で上書きした。残っているのは log.md の集計行だけ。
- Node.js の tarball は SHASUMS256.txt のハッシュと一致。GPG 署名は照合していない。npm は `npm audit signatures` で128パッケージの署名を確認（後から足した @types の3つは未確認）。
- node_modules・バイナリ・Node.js 本体は削除済み。再実行するときは `app/` で `npm ci`、Node.js 26.15.0 を `downloads/node26` から呼べるように置き、`bash build.sh`、`npx bun compile terser --outfile=dist/terser.aot`、`python3 bench/*.py`。
## 参照した一次情報
- https://bun.com/blog/bun-v1.5
- https://bun.com/docs/compiler/aot
- https://bun.com/docs/compiler/troubleshooting
- https://nodejs.org/dist/v26.15.0/SHASUMS256.txt

## 追加確認（記事の手順の通し）
- 原稿の手順 1〜11 を新しいフォルダーで上から1回実行し、最後まで通った（全コマンド exit=0。変換した `server` の GET 3件・POST 1件の応答も正常）。
- コンパイル時の警告は2件。Express の `lib/view.js`（TS100064）と、Express が使う部品 debug の `supports-color` が見つからない件（TS100151）。表示の順番は bundle → check → compile。
- 原稿に書かれていない表示: `npm i` の2回で、bun の postinstall について `npm warn install-scripts` が出る（npm 11.21.3。そのままで動いた）。

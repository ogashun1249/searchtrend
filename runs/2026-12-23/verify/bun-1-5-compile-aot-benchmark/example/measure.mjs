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

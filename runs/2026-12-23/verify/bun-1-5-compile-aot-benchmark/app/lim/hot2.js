// new Function で作った関数と、型のない普通の関数を、暖めてから同じ計算で比べる
const body = `let s = 0; for (let i = 0; i < n; i++) s = (s * ${process.argv[2]} + i) % 1000003; return s;`; // 実行時まで中身が決まらない
const gen = new Function("n", body);
function plain(n) { let s = 0; for (let i = 0; i < n; i++) s = (s * 31 + i) % 1000003; return s; }
for (const [name, f] of [["new Function", gen], ["ふつうの関数", plain]]) {
  for (let i = 0; i < 20; i++) f(100000);
  const t = performance.now(); const r = f(20000000);
  console.log(name, (performance.now() - t).toFixed(0) + "ms", r);
}

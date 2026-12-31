// Node.js で wasm を動かす計測ハーネス。1回の起動で「暖機3回 + 計測1回」。
import { readFileSync } from 'node:fs';

const [, , file, kernel] = process.argv;
const N_ARR = 65536, REP_ARR = 200;
const N_LCG = 2000000;
const N_BYTES = 262144, REP_BYTES = 5;

const mod = new WebAssembly.Module(readFileSync(file));
const inst = new WebAssembly.Instance(mod, {});
const e = inst.exports;
const mem = e.memory.buffer;
const base = e.buf_ptr();

function fillU32() {
  const u32 = new Uint32Array(mem, base, N_ARR);
  let x = 12345 >>> 0;
  for (let i = 0; i < N_ARR; i++) {
    x = (Math.imul(x, 1664525) + 1013904223) >>> 0;
    u32[i] = x >>> 8;
  }
}
function fillBytes() {
  const table = 'abcdefghijklmnopqrstuvwxyz ABC 0123456789 ,.;:"\\\n\t!?-';
  const u8 = new Uint8Array(mem, base, N_BYTES);
  let x = 999 >>> 0;
  for (let i = 0; i < N_BYTES; i++) {
    x = (Math.imul(x, 1103515245) + 12345) >>> 0;
    u8[i] = table.charCodeAt((x >>> 16) % table.length);
  }
}

let acc = 0n;
let run;
if (kernel === 'sum_squares') {
  fillU32();
  const u32 = new Uint32Array(mem, base, 64);
  run = () => { for (let r = 0; r < REP_ARR; r++) { u32[r & 63] ^= 1; acc = BigInt.asUintN(64, acc + e.k_sum_squares(base, N_ARR)); } };
} else if (kernel === 'scale') {
  fillU32();
  run = () => { for (let r = 0; r < REP_ARR; r++) e.k_scale(base, N_ARR); acc += BigInt(new Int32Array(mem, base, 1)[0]); };
} else if (kernel === 'lcg') {
  run = () => { acc += BigInt(e.k_lcg(7, N_LCG) >>> 0); };
} else if (kernel === 'classify') {
  fillBytes();
  const u8b = new Uint8Array(mem, base, 64);
  run = () => { for (let r = 0; r < REP_BYTES; r++) { u8b[r & 63] ^= 1; acc += BigInt(e.k_classify(base, N_BYTES) >>> 0); } };
} else {
  throw new Error('unknown kernel');
}

for (let i = 0; i < 3; i++) run();
const t = process.hrtime.bigint();
run();
const ms = Number(process.hrtime.bigint() - t) / 1e6;
console.log(ms.toFixed(4) + ' ' + acc.toString());

#!/usr/bin/env python3
import json, os, statistics as st
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw")
t = json.load(open(os.path.join(RAW, "timings.json")))
s = json.load(open(os.path.join(RAW, "sizes.json")))
OPTS = ["3", "s", "z"]; ATTRS = ["none", "speed", "size", "noopt"]
KERNELS = ["sum_squares", "scale", "lcg", "classify"]
PLATFORMS = ["native", "wasm_simd", "wasm_nosimd"]
out = []
for p in PLATFORMS:
    out.append(f"\n### {p} — 速さ ms（中央値 [最小–最大] / 10回）")
    out.append("kernel | opt | " + " | ".join(ATTRS))
    out.append("---|---|" + "---|" * len(ATTRS))
    for k in KERNELS:
        for o in OPTS:
            row = [k, "-C opt-level=" + o]
            for a in ATTRS:
                v = [x for x in t["samples"][f"{p}/{o}/{a}/{k}"] if x is not None]
                row.append(f"{st.median(v):.2f} [{min(v):.2f}–{max(v):.2f}]")
            out.append(" | ".join(row))
for p in PLATFORMS:
    out.append(f"\n### {p} — 関数ごとの大きさ（命令数 / バイト数 / うち SIMD 命令数）")
    out.append("kernel | opt | " + " | ".join(ATTRS))
    out.append("---|---|" + "---|" * len(ATTRS))
    for k in KERNELS:
        for o in OPTS:
            row = [k, "-C opt-level=" + o]
            for a in ATTRS:
                d = s[f"{p}/{o}/{a}"][k]
                row.append(f"{d['instrs']} / {d.get('bytes','?')}B / simd {d['simd']}")
            out.append(" | ".join(row))
out.append("\n### 成果物のファイルサイズ（バイト、debuginfo=0）")
out.append("platform | opt | " + " | ".join(ATTRS))
out.append("---|---|" + "---|" * len(ATTRS))
for p in PLATFORMS:
    for o in OPTS:
        out.append(" | ".join([p, "-C opt-level=" + o] +
                              [str(s[f"{p}/{o}/{a}"]["_file_bytes"]) for a in ATTRS]))
bad = {k: v for k, v in t["checks"].items() if len(v) != 1}
out.append("\n### 検算値が設定間でそろっているか")
for k in KERNELS:
    vals = set()
    for p in PLATFORMS:
        for o in OPTS:
            for a in ATTRS:
                vals |= set(t["checks"][f"{p}/{o}/{a}/{k}"])
    out.append(f"- {k}: 異なる検算値 {len(vals)} 種類 -> {sorted(vals)[:4]}")
out.append(f"- 同一設定内で検算値がぶれた組: {len(bad)}")
print("\n".join(out))

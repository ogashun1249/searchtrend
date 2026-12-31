#!/usr/bin/env python3
# 36通りのビルドを作り、関数ごとの命令数・SIMD命令数・ファイルサイズを集め、
# 速さを順番を入れ替えて各10回測る。結果は raw/ に JSON で残す。
import json, os, re, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BUILD = os.path.join(ROOT, "build")
RAW = os.path.join(ROOT, "raw")
os.makedirs(BUILD, exist_ok=True)
os.makedirs(RAW, exist_ok=True)

OPTS = ["3", "s", "z"]
ATTRS = [("none", []), ("speed", ["--cfg", "attr_speed"]),
         ("size", ["--cfg", "attr_size"]), ("noopt", ["--cfg", "attr_none"])]
KERNELS = ["sum_squares", "scale", "lcg", "classify"]
PLATFORMS = ["native", "wasm_simd", "wasm_nosimd"]
REPS = 10

def sh(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print("FAILED:", " ".join(cmd), file=sys.stderr)
        print(r.stderr[:2000], file=sys.stderr)
        raise SystemExit(1)
    return r.stdout

def build(platform, opt, attr_flags):
    tag = f"{platform}_O{opt}_{attr_flags[0]}"
    flags = attr_flags[1]
    if platform == "native":
        out = os.path.join(BUILD, tag)
        sh(["rustc", "--edition", "2021", "-C", f"opt-level={opt}", "-C", "codegen-units=1",
            "-C", "debuginfo=0", "--cfg", "force_noinline"] + flags +
           [os.path.join(HERE, "bench_native.rs"), "-o", out])
    else:
        out = os.path.join(BUILD, tag + ".wasm")
        extra = ["-C", "target-feature=+simd128"] if platform == "wasm_simd" else []
        sh(["rustc", "--edition", "2021", "-C", f"opt-level={opt}", "-C", "codegen-units=1",
            "-C", "debuginfo=0", "-C", "panic=abort", "--target", "wasm32-unknown-unknown",
            "--crate-type", "cdylib", "--cfg", "force_noinline"] + extra + flags +
           [os.path.join(HERE, "wasm_lib.rs"), "-o", out])
    return out

SIMD_NATIVE = re.compile(r"%(x|y|z)mm")
SIMD_WASM = re.compile(r"\b(v128|i8x16|i16x8|i32x4|i64x2|f32x4|f64x2)\S*")

def analyze(path, platform):
    """関数ごとの命令数・SIMD命令数・バイト数"""
    res = {}
    if platform == "native":
        for k in KERNELS:
            sym = "k_" + k
            txt = subprocess.run(["objdump", "-d", f"--disassemble={sym}", path],
                                 capture_output=True, text=True).stdout
            lines = [l for l in txt.splitlines() if re.match(r"^\s+[0-9a-f]+:", l)]
            nsimd = sum(1 for l in lines if SIMD_NATIVE.search(l))
            res[k] = {"instrs": len(lines), "simd": nsimd}
        out = subprocess.run(["objdump", "-t", path], capture_output=True, text=True).stdout
        for l in out.splitlines():
            m = re.match(r"^([0-9a-f]+)\s.*\s([0-9a-f]+)\s+(k_\w+)$", l.strip())
            if m and m.group(3)[2:] in res:
                res[m.group(3)[2:]]["bytes"] = int(m.group(2), 16)
    else:
        txt = subprocess.run(["llvm-objdump", "-d", path], capture_output=True, text=True).stdout
        cur, start, last_end = None, None, None
        acc = {}
        for l in txt.splitlines():
            m = re.match(r"^[0-9a-f]{8} <([^>]+)>:", l)
            if m:
                cur = m.group(1)
                acc.setdefault(cur, {"instrs": 0, "simd": 0, "bytes": 0})
                continue
            m2 = re.match(r"^\s+([0-9a-f]+): ((?:[0-9a-f]{2} )+)\s*\t\s*(\S+)", l)
            if m2 and cur:
                acc[cur]["instrs"] += 1
                acc[cur]["bytes"] += len(m2.group(2).split())
                if SIMD_WASM.search(m2.group(3)):
                    acc[cur]["simd"] += 1
        for k in KERNELS:
            res[k] = acc.get("k_" + k, {"instrs": 0, "simd": 0, "bytes": 0})
    res["_file_bytes"] = os.path.getsize(path)
    return res

def measure(path, platform, kernel):
    if platform == "native":
        cmd = [path, kernel]
    else:
        cmd = ["node", os.path.join(HERE, "run_wasm.mjs"), path, kernel]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return None, r.stderr[:200]
    ms, chk = r.stdout.split()
    return float(ms), chk

def main():
    t0 = time.time()
    builds = {}
    sizes = {}
    for p in PLATFORMS:
        for o in OPTS:
            for a in ATTRS:
                tag = (p, o, a[0])
                path = build(p, o, a)
                builds[tag] = path
                sizes["/".join(tag)] = analyze(path, p)
    print(f"builds done in {time.time()-t0:.1f}s", file=sys.stderr)
    json.dump(sizes, open(os.path.join(RAW, "sizes.json"), "w"), indent=1)

    combos = [(p, o, a[0], k) for p in PLATFORMS for o in OPTS for a in ATTRS for k in KERNELS]
    samples = {"/".join(c): [] for c in combos}
    checks = {}
    for rep in range(REPS):
        order = combos[rep::] + combos[:rep]  # 回ごとに順番をずらす
        if rep % 2 == 1:
            order = list(reversed(order))
        for c in order:
            ms, chk = measure(builds[c[:3]], c[0], c[3])
            if ms is None:
                samples["/".join(c)].append(None)
            else:
                samples["/".join(c)].append(ms)
                checks.setdefault("/".join(c), set()).add(chk)
        print(f"rep {rep+1}/{REPS} t={time.time()-t0:.0f}s", file=sys.stderr)
    json.dump({"samples": samples,
               "checks": {k: sorted(v) for k, v in checks.items()}},
              open(os.path.join(RAW, "timings.json"), "w"), indent=1)
    print(f"total {time.time()-t0:.1f}s", file=sys.stderr)

main()

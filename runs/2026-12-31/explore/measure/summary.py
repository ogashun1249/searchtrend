# raw/*.csv を集計し、計算上の目安（開始位置を 0.01ms ずつずらした素朴なシミュレーション）と並べる
import csv, statistics as st
from pathlib import Path
D = Path(__file__).parent / "raw"
def finish(L, N, W, P, s):
    q, t, left = L * P, s, W; end = P
    while True:
        run = min(end - t, q / N, left / N); left -= run * N
        if left <= 1e-9: return t + run - s
        t, end = end, end + P
def model(L, N, W, P):
    v = [finish(L, N, W, P, i / 100) for i in range(int(P * 100))]
    return min(v), max(v)
C = {f"l1-t{t}": (1, t, 200, 100) for t in (1, 2, 4)} | {"l05-t4-w100": (.5, 4, 100, 100), "l2-t4-w500": (2, 4, 500, 100), "l1-t4-p20": (1, 4, 200, 20)}
C |= {f"w{w}-t4": (1, 4, w, 100) for w in (150, 180, 190, 195, 198, 205)} | {f"w{w}-t2": (1, 2, w, 100) for w in (150, 190)}
# 同時に k 件は「仕事量 200k、並列 k」とみなした計算と並べる
C |= {f"same-k{k}": (1, k, 200 * k, 100) for k in (1, 2, 3)}
def rows(n): return list(csv.DictReader(open(D / f"{n}.csv")))
if __name__ == "__main__":
    for f in sorted(D.glob("*.csv")):
        r = rows(f.stem); v = sorted(float(x["all_ms"]) for x in r)
        s = f"{f.stem}: n={len(v)} 最小 {v[0]} 中央 {st.median(v):.1f} 最大 {v[-1]}"
        if f.stem in C:
            lo, hi = model(*C[f.stem])
            out = [x for x in r if not lo - 5 <= float(x["all_ms"]) <= hi + 5]
            s += f" | 計算 {lo:.1f}〜{hi:.1f} | 目安±5ms の外 {len(out)} 回"
            for x in out: s += f"\n    #{x['run']} {x['all_ms']}ms throttled+{x['d_throttled']} ({x['d_throttled_ms']}ms) cpu {x['cpus_start']} -> {x['cpus_end']} ほかの処理 {x['other_ms']}ms steal {x['steal_ms']}ms"
        print(s)

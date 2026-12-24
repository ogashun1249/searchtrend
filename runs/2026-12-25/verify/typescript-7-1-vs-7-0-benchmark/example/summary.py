import csv, statistics as st, sys
from collections import defaultdict
g = defaultdict(list)
for r in csv.DictReader(open(sys.argv[1])):
    assert r["exit"] == "0", r
    g[r["cpus"], r["config"], r["checkers"], r["version"]].append((float(r["sec"]), int(r["rss_kb"]) / 1024))
print("| CPU | 対象 | checkers | 7.0.2 秒（最小〜最大） | 7.1.2 秒 | 倍率 | 7.0.2 MiB | 7.1.2 MiB | メモリ差 |\n|" + "---|" * 9)
for cpus, cfg, c in dict.fromkeys(k[:3] for k in g):
    (os, om), (ns, nm) = (list(zip(*g[cpus, cfg, c, v])) for v in ("7.0.2", "7.1.2"))
    s = lambda x, d: f"{st.median(x):.{d}f}（{min(x):.{d}f}〜{max(x):.{d}f}）"
    print(f"| {cpus} | {cfg} | {c} | {s(os,2)} | {s(ns,2)} | {st.median(os)/st.median(ns):.2f}x "
          f"| {s(om,0)} | {s(nm,0)} | {(st.median(nm)/st.median(om)-1)*100:.1f}% |")

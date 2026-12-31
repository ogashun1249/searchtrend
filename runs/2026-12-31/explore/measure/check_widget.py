# 部品の表示を、式を使わない別の計算（開始位置を細かくずらして周期を1つずつ進める）と比べる
import json, os, random, re, subprocess, sys
from pathlib import Path
from summary import finish
ROOT = Path(__file__).resolve().parents[4]
W = ROOT / "content/widgets/container-cpu-limit-latency-calculator/calculator.html"
def sweep(L, N, w, P, steps=4000):
    if N <= L: return w / N, w / N
    s = [P * i / steps for i in range(steps)] + [P - L * P / N]
    v = [finish(L, N, w, P, x) for x in s if x < P]
    return min(v), max(v)
random.seed(1)
named = [(1,4,200,100),(1,2,200,100),(1,1,200,100),(.5,4,100,100),(2,4,500,100),(1,4,200,20),(1,4,205,100),(1,4,90,100),(4,4,200,100),(2,4,200,100),(.5,1,80,100),(1,3,600,100)]
rnd = [(round(random.uniform(.05,4),2), random.randint(1,16), round(random.uniform(5,900),1), random.choice([10,20,50,100,250])) for _ in range(200)]
rnd = [c for c in rnd if c[0]*c[3] >= 1]
bad = [("",4,200,100),(0,4,200,100),(-1,4,200,100),("abc",4,200,100),(1,2.5,200,100),(1,0,200,100),(1,4,1e9,100),(1,4,200,5000),(.005,4,200,100),("500m",4,100,100),("１",4,"２００",100),(.01,1024,600000,1000),(.01,4,600000,100)]
def probe(cs):
    r = subprocess.run(["node", str(Path(__file__).with_name("widget_probe.js")), str(W)], input=json.dumps(cs), capture_output=True, text=True, cwd=ROOT, env=os.environ | {"NODE_PATH": subprocess.run(["npm","root","-g"],capture_output=True,text=True).stdout.strip()})
    if r.returncode: sys.exit(r.stderr)
    d = json.loads(r.stdout); assert not d["errs"], d["errs"]; return d["out"]
# 整数倍の注意: 不足分が 1 周期の配分の 4% 以内の時だけ出る（分数で計算し、部品の式は使わない）
from fractions import Fraction as F
edges = [("0.1",4,"505",100),("0.1",4,"655",100),("0.2",2,"1010",100),("1",4,"1050",20),("0.1",4,"500",100),("0.1",4,"499.7",100),("0.1",4,"499.5",100),("1",4,"200",100),("1",4,"198",100),("1",4,"196",100),("1",4,"195",100),("1",4,"201",100),("1",4,"200",20),("0.01",4,"600000",100),("4",4,"400",100)]
eng = 0
for c, o in zip(edges, probe([(float(a), b, float(w), p) for a, b, w, p in edges])):
    x = F(c[2]) / (F(c[0]) * c[3]); short = -(-x // 1) - x
    want = c[1] > F(c[0]) and short <= F(4, 100); ok = want == bool(o["edge"]); eng += not ok
    print("注意", c, f"{float(x):g} 回分", "出る" if want else "出ない", "/", o["edge"] or "（なし）", "一致" if ok else "NG")
print(f"注意 {len(edges)} 組中 不一致 {eng}")
ng = 0
for i, (c, o) in enumerate(zip(named + rnd, probe(named + rnd))):
    lo, hi = sweep(*c); v = [float(x.replace(",", "")) for x in re.findall(r"[\d,.]+", o["value"])]
    ok = abs(v[0]-lo) <= .11 and abs(v[-1]-hi) <= max(.11, c[3]/4000*1.01); ng += not ok
    if i < len(named) or not ok: print(c, f"{lo:.2f}〜{hi:.2f}", o["value"], "一致" if ok else "NG", "|", o["edge"])
print(f"{len(named)+len(rnd)} 組中 不一致 {ng}")
for c, o in zip(bad, probe(bad)): print(c, "=>", o["value"], "/", o["detail"], "/", o["edge"], "/", o["chart"][:160])

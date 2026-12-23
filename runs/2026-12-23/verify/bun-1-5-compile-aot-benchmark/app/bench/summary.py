from common import *; import json,collections
d=collections.defaultdict(list)
for l in open(W+'/results-load.jsonl'): r=json.loads(l); d[r['fw'],r['k']].append(r)
for k,v in d.items(): print(*k,f'n={len(v)}',*(f"{m}={st.median([x[m] for x in v]):.2f}[{min(x[m] for x in v):.2f}-{max(x[m] for x in v):.2f}]" for m in('rps','cold_cpu','warm_cpu','hwm_cold','hwm','anon','util')))

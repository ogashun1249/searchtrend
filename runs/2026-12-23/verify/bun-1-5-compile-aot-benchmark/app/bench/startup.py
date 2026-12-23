from common import *; import json,random,sys
N=31; jobs=[(fw,k) for fw in S for k in S[fw]]; R={j:[] for j in jobs}; random.seed(1)
for i in range(N+1):
    random.shuffle(jobs)
    for j in jobs:
        p,ms=start(S[j[0]][j[1]]); stop(p)
        if i: R[j].append(ms)   # 1周目はディスクキャッシュを温めるだけ
for fw in S:
    for k in S[fw]: print(f'{fw:8}{k:9}',summ(R[(fw,k)]),'ms')
json.dump({'/'.join(k):v for k,v in R.items()},open(W+'/results-startup.json','w'))

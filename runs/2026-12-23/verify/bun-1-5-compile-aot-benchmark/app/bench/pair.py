# 同じ回の中で JIT と AOT を続けて測り、比をとる（順番は毎回入れ替え）
from common import *; import json,sys
import load
mode,fw,N=sys.argv[1],sys.argv[2],int(sys.argv[3])
if mode=='post':
    B='{"items":[1,2,3],"name":"abc"}'; exp='{"received":'+B+'}'
    def cannon(*a):
        o=subprocess.run(['taskset','-c','1-3',NODE,A+'/node_modules/autocannon/autocannon.js','-c','64','-w','2','-j','-n','-m','POST','-H','content-type=application/json','-b',B,'--expectBody',exp,*a,f'http://127.0.0.1:{PORT}/echo'],capture_output=True,text=True)
        j=json.loads(o.stdout[o.stdout.index('{'):]); assert j['2xx']>0 and not(j['errors'] or j['timeouts'] or j['non2xx'] or j['mismatches']),j; return j
    load.cannon=cannon
for i in range(N):
    r={k:load.one(S[fw][k]) for k in (('bun-jit','aot') if i%2 else ('aot','bun-jit'))}
    d=dict(mode=mode,fw=fw,i=i,**{k+'_'+m:round(r[k][m],2) for k in r for m in('rps','warm_cpu','cold_cpu','hwm')},aot_rps_ratio=round(r['aot']['rps']/r['bun-jit']['rps'],3))
    open(W+'/results-pair.jsonl','a').write(json.dumps(d)+'\n'); print(d,flush=True)

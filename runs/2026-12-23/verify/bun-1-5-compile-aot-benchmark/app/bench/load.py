from common import *; import json,sys
# サーバーはコア0、autocannon はコア1-3。64接続。応答本文は全件照合
BODY='{"id":7,"name":"user-7","tags":["a","b","t0"],"score":60}'
def cannon(*a):
    o=subprocess.run(['taskset','-c','1-3',NODE,A+'/node_modules/autocannon/autocannon.js','-c','64','-w','2','-j','-n','--expectBody',BODY,*a,f'http://127.0.0.1:{PORT}/users/7'],capture_output=True,text=True)
    j=json.loads(o.stdout[o.stdout.index('{'):]); assert not(j['errors'] or j['timeouts'] or j['non2xx'] or j['mismatches']),j; return j
def one(cmd,warm=20):
    p,_=start(cmd,'0')
    def run(*a):
        c0=cpu(p.pid);t=time.time();j=cannon(*a);w=time.time()-t;c=cpu(p.pid)-c0;n=j['2xx']
        return j,c/n*1e5,c/j['duration']
    j,cold,_=run('-a','100000'); cold=cpu(p.pid)/j['2xx']*1e5; m1=mem(p.pid)
    run('-d',str(warm)); j,wcpu,util=run('-d','8'); m=mem(p.pid); stop(p)
    return dict(rps=j['2xx']/j['duration'],util=util,cold_cpu=cold,warm_cpu=wcpu,p99=j['latency']['p99'],hwm_cold=m1['VmHWM'],hwm=m['VmHWM'],anon=m['RssAnon'],n=j['2xx'])
if __name__=='__main__':
    rep=int(sys.argv[1]); jobs=[(f,k) for f in S for k in('node','bun-jit','aot')]
    jobs=jobs[rep%9:]+jobs[:rep%9]
    for f,k in jobs:
        r=one(S[f][k]); r.update(fw=f,k=k,rep=rep)
        open(W+'/results-load.jsonl','a').write(json.dumps(r)+'\n'); print(f,k,{a:(round(b,2) if isinstance(b,float) else b) for a,b in r.items()},flush=True)

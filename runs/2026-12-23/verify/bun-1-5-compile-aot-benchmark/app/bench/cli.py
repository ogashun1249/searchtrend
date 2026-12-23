from common import *; import hashlib,random
T=A+'/node_modules/terser/bin/terser'
V={'node':[NODE,T],'bun-jit':[BUN,T],'aot':[A+'/dist/terser.aot']}
def run(c,args):
    t=time.perf_counter(); r=subprocess.run(c+args,capture_output=True,env={'PATH':'/usr/bin:/bin','HOME':'/tmp','NODE_ENV':'production'}); d=(time.perf_counter()-t)*1000
    assert r.returncode==0,r.stderr; return d,r.stdout
F={'--version':(['--version'],31),'1050行(express response.js)':([A+'/node_modules/express/lib/response.js','-c','-m'],15),'35053行(terser bundle)':([A+'/node_modules/terser/dist/bundle.min.js','-c','-m'],3)}
for n,(a,N) in F.items():
    R={k:[] for k in V}; H={}; ks=list(V)
    for i in range(N+1):
        random.shuffle(ks)
        for k in ks:
            d,o=run(V[k],a); H.setdefault(k,set()).add(hashlib.sha256(o).hexdigest()[:16])
            if i: R[k].append(d)
    for k in V: print(n,k,summ(R[k]) ,'ms sha256=',H[k])
    print('  出力一致:',len(set.union(*H.values()))==1,len(o),'bytes')

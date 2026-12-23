import os, socket, subprocess, time, statistics as st, re
W=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
A=W+'/app'; BUN=A+'/node_modules/.bin/bun'; NODE=W+'/downloads/node26'
S={}
for fw,n,b in (('express','express','express'),('hono','hono-node','hono-bun'),('http','http','http')):
    S[fw]={'node':[NODE,f'{A}/dist/{n}.node.mjs'],'bun-jit':[BUN,f'{A}/dist/{b}.bun.js'],
           'aot':[f'{A}/dist/{b}.aot'],'aot-trim':[f'{A}/dist/{b}.trim'],'no-aot':[f'{A}/dist/{b}.noaot']}
S['express']['node-raw']=[NODE,f'{A}/src/express-raw.mjs']
PORT=34567
def req(path='/users/7',body=None):
    s=socket.create_connection(('127.0.0.1',PORT),timeout=5)
    h=f"{'POST' if body else 'GET'} {path} HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n"
    if body: h+=f"Content-Type: application/json\r\nContent-Length: {len(body)}\r\n"
    s.sendall((h+'\r\n'+(body or '')).encode()); r=b''
    while (d:=s.recv(65536)): r+=d
    s.close(); return r.decode()
def start(cmd,cpus=None):
    env={'PATH':'/usr/bin:/bin','HOME':'/tmp','PORT':str(PORT),'NODE_ENV':'production'}
    t=time.perf_counter()
    p=subprocess.Popen((['taskset','-c',cpus] if cpus else [])+cmd,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    while True:
        try: r=req(); break
        except OSError:
            if p.poll() is not None: raise SystemExit(p.stderr.read().decode())
            time.sleep(0.0002)
    ms=(time.perf_counter()-t)*1000
    assert ' 200 ' in r and '"score":60' in r, r
    return p,ms
def stop(p): p.kill(); p.wait()
def mem(pid):
    s=open(f'/proc/{pid}/status').read()
    return {k:int(re.search(k+r':\s+(\d+)',s)[1])/1024 for k in('VmHWM','VmRSS','RssAnon','RssFile')}
def cpu(pid):
    f=open(f'/proc/{pid}/stat').read().rsplit(')',1)[1].split(); return (int(f[11])+int(f[12]))/os.sysconf('SC_CLK_TCK')
def summ(x):
    q=st.quantiles(x,n=4); return f'median={st.median(x):.1f} q1={q[0]:.1f} q3={q[2]:.1f} min={min(x):.1f} max={max(x):.1f} n={len(x)}'

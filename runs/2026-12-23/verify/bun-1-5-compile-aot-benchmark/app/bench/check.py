from common import *
for fw,v in S.items():
    for k,c in v.items():
        p,_=start(c); o=[]
        for a in(('/',),('/users/7',),('/users/999',),('/echo','{"a":[1,"あ"]}'.encode().decode('latin1') and '{"a":[1,"x"]}')):
            r=req(*a); o.append(r.split(' ')[1]+' '+r.split('\r\n\r\n',1)[1].replace('\r\n','|'))
        print(fw,k,o,{a:round(b,1) for a,b in mem(p.pid).items()}); stop(p)

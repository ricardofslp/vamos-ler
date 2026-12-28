from lib import *
import glob
S={}
for l in (l for f in glob.glob('scan_small_*.jsonl') for l in open(f)): r=json.loads(l);S[(r['g'],r['k'])]=r['h']
T=[json.loads(l) for f in glob.glob('scan_turbo_*.jsonl') for l in open(f)]
A=[];B=[]
for r in T:
    k=r['k'];s=spoken(k);sm=S[(r['g'],k)]
    n=lambda t:nn(t).replace(' ','')
    if n(s)==n(r['h']) or ph(s)==ph(r['h']): B.append((lev(n(s),n(sm)),r['g'],s,sm))
    else: A.append((r['g'],s,sm,r['h']))
print('ambos erram',len(A)); [print(*a,sep=' | ') for a in sorted(A)]
print('so small',len(B)); [print(round(b[0],2),*b[1:],sep=' | ') for b in sorted(B,reverse=True)[:60]]

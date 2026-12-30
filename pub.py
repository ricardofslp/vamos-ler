import json,re,hashlib,base64
H='/home/user/ler/'
C=json.load(open(H+'cand.json'));RD=json.load(open(H+'redo_done.json'));c=json.load(open(H+'kore_cache.json'))
if 'T|bu' not in c: c['T|bu']=C['T|bu'][-1][0]
K=json.load(open(H+'keys_ler.json'))
for k,v in RD.items():
    if k in c: c[k]=v
json.dump(c,open(H+'kore_cache.json','w'))
miss=[k for k in K if k not in c]; print(len(miss),'com candidato',[ (k,len(C[k])) for k in miss if k in C],'sem',[k for k in miss if k not in C])
for r in ('conta-comigo','vamos-brincar'):
    p=f'/home/user/{r}/audio/pt.json'; raw=open(p,encoding='utf8').read(); s=json.loads(raw); n=dict(s); ch=[]
    for k,v in RD.items():
        if k in n: n[k]=v; ch.append(k)
    out=json.dumps(n,ensure_ascii=False,separators=(',',':')); 
    assert json.dumps(s,ensure_ascii=False,separators=(',',':'))==raw.strip()
    open(p,'w',encoding='utf8').write(out)
    f=f'/home/user/{r}/sw.js'; w=open(f).read(); w2=re.sub(r"(const CACHE = '[a-z-]+-)[0-9a-f]{10}'",lambda m:m[1]+hashlib.sha256(out.encode()).hexdigest()[:10]+"'",w); assert w2!=w; open(f,'w').write(w2); print(r,ch)

import json,re,hashlib,shutil
H='/home/user/ler/';R='/home/user/vamos-ler/'
c=json.load(open(H+'kore_cache.json'));C=json.load(open(H+'cand.json'));p={}
if 1:
    for k in ('T|zu','T|pei','T|xis'):
        if k not in c: p[k]=C[k][-1][0]
rd=json.load(open(H+'redo_done.json'))
for k,v in rd.items():
    if k in c: c[k]=v
json.dump(c,open(H+'kore_cache.json','w')); json.dump({**p,'T|u':c['T|u'],'T|tê':c['T|tê']},open(H+'pending_review.json','w'))
K=json.load(open(H+'keys_ler.json')); a={**c,**p}
old=json.load(open(R+'audio/pt.json')); print('velhas',len(old),'novas',len(K),'só velhas',[k for k in old if k not in K][:12])
out=json.dumps({k:a[k] for k in K},ensure_ascii=False,separators=(',',':'))
open(R+'audio/pt.json','w',encoding='utf8').write(out); shutil.copy(H+'ler-index.html',R+'index.html')
f=R+'sw.js'; w=open(f).read(); h=hashlib.sha256(out.encode()+open(R+'index.html','rb').read()).hexdigest()[:10]
open(f,'w').write(re.sub(r"(const CACHE = '[a-z-]+-)[0-9a-f]{10}'",lambda m:m[1]+h+"'",w)); print(len(out)/1e6)

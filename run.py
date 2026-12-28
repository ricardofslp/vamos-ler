import sys, json, random, time
from lib import *
N=int(sys.argv[1])
PEND=set(json.load(open(os.path.join(HERE,'pending_review.json')))) if os.path.exists(os.path.join(HERE,'pending_review.json')) else set()
K=[k for k in json.load(open(os.path.join(HERE,'keys_ler.json'))) if k not in cache and k not in PEND]
def kind(k):
    if k.startswith('J|'): return 'J'
    s=spoken(k)
    if ' ' in s.strip() or not k.startswith('T|'): return 'S'
    return 'D' if len(plain(s))<=4 and sum(c in 'aeiou' for c in plain(s))<=2 and not re.search('[aeiou][^aeiou]+[aeiou]',plain(s)) else 'W'
G={}
for k in K: G.setdefault(kind(k),[]).append(k)
for g in G.values(): random.shuffle(g)
print('faltam',len(K),{g:len(v) for g,v in G.items()},flush=True)
plan=[]
FILL=['T|pão','T|céu','T|flor','T|mel','T|rio','T|mão','T|pé','T|nó']
for g,bs in [('J',16),('S',8),('W',8),('D',6)]:
    v=G.get(g,[])
    for i in range(0,len(v),bs):
        bt=v[i:i+bs]
        if g=='D': bt=bt[:3]+[random.choice(FILL)]+bt[3:]+[random.choice(FILL)]
        plan.append((g,bt))
done=0
for r,(g,bt) in enumerate(plan[:N]):
    if r: time.sleep(25)
    try:
        n=dup(bt) if g=='D' else forced(bt); done+=n; print(f'lote {r+1} {g}: {n}/{len(bt)}',flush=True)
    except Exception as e:
        print('ERRO',str(e)[:120],flush=True)
        if '429' in str(e):
            fails429=globals().get('fails429',0)+1; globals()['fails429']=fails429
            if fails429>=3: print('LIMITE (3x 429 seguidos)',flush=True); break
            time.sleep(70); continue
    globals()['fails429']=0
print('total gravadas hoje',done,'| no cache',sum(k in cache for k in json.load(open(os.path.join(HERE,'keys_ler.json')))),flush=True)

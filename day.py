import sys,random
from lib import *
import lib, sherpa_onnx
d='/home/user/work/asrm/sherpa-onnx-whisper-turbo/turbo-'
T=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='pt',task='transcribe',num_threads=4)
def asrT(x): s=T.create_stream(); s.accept_waveform(16000,x); T.decode_stream(s); return s.result.text.strip()
RD=json.load(open('redo_done.json')) if os.path.exists('redo_done.json') else {}
CAND=json.load(open('cand.json')) if os.path.exists('cand.json') else {}
def keep(): save(); json.dump(RD,open('redo_done.json','w')); json.dump(CAND,open('cand.json','w'))
NAT="Lê cada linha a um ritmo natural e alegre, completa e bem articulada. Faz uma pausa longa, de três segundos, entre linhas."
def eq(s,w):
    a=nn(s).replace(' ','')
    return a==nn(w).replace(' ','') or a==nn(' '.join(toks(w,LN))).replace(' ','')
def phr(keys):
    x=tts('\n'.join(text_of(k) for k in keys),NAT+RULES); n=0
    for k,(a,b) in zip(keys,forced_split(x,len(keys))):
        y=x[a:b]; w=asr(to16(y)); t=asrT(to16(y)); s=spoken(k); g=eq(s,w) or eq(s,t)
        print('OK ' if g else '-- ',k,'|',w,'|',t,flush=True)
        m=mp3(master(y)); CAND.setdefault(k,[]).append([m,w,t])
        if g: RD[k]=m; n+=1
    keep(); return n
def syl(keys):
    x=tts("\n".join(f'{SAY.get(k,k[2:])}… {SAY.get(k,k[2:])}.' for k in keys),EX_DUP); n=0
    for k,(a,b) in zip(keys,forced_split(x,len(keys))):
        y=x[a:b]; w=asr(to16(y)); t=asrT(to16(y)); s2=SAY.get(k,k[2:]); g=okdup(s2,w) or okdup(s2,t)
        a2,b2=forced_split(y,2)[1]; m=mp3(master(y[a2:b2]))
        print('OK ' if g else '-- ',k,'|',w,'|',t,flush=True)
        if k in cache: continue
        CAND.setdefault(k,[]).append([m,w,t])
        if g: cache[k]=m; n+=1
    keep(); return n
FILL=['T|pão','T|céu','T|flor','T|mel','T|rio','T|mão','T|pé','T|nó']
def plan():
    r=[k for k in json.load(open('redo.json')) if k not in RD]; m=[k for k in json.load(open('keys_ler.json')) if k not in cache]; random.shuffle(m)
    P=[('F',r[i:i+8]) for i in range(0,len(r),8)]
    for i in range(0,len(m),6): b=m[i:i+6]; P.append(('S',b[:3]+[random.choice(FILL)]+b[3:]+[random.choice(FILL)]))
    return P
end=time.time()+float(sys.argv[1]); f=0; first=True
while time.time()<end:
    P=plan()
    if not P: print('TUDO'); break
    for g,b in P:
        if time.time()>end: break
        if not first: time.sleep(22)
        first=False
        try: n=phr(b) if g=='F' else syl(b); f=0; print('lote',g,n,flush=True)
        except Exception as e:
            print('ERRO',str(e)[:90],re.findall('retry in \S+',str(e)),flush=True)
            if '429' in str(e):
                f+=1
                if f>=3: print('LIMITE'); end=0; break
                time.sleep(45)
print('faltam',sum(k not in cache for k in json.load(open('keys_ler.json'))),'redo',len(RD))

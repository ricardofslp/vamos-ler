# scan.py <model small|turbo> <part> <nparts> <keysfile>
import sys,json,base64,subprocess as sp,numpy as np,time,sherpa_onnx
m,p,n,kf=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
d=f'/home/user/work/asrm/sherpa-onnx-whisper-{m}/{m}-'
r=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='pt',task='transcribe',num_threads=1)
items=json.load(open(kf)); out=open(f'/home/user/ler/scan_{m}_{p}.jsonl','a'); done={json.loads(l)['id'] for l in open(out.name)}
src={g:json.load(open(f)) for g,f in dict(contar='/home/user/conta-comigo/audio/pt.json',brincar='/home/user/vamos-brincar/audio/pt.json',ler='/home/user/ler/kore_cache.json').items()}
for i,(g,k) in list(enumerate(items))[p::n]:
    if i in done: continue
    b=sp.run(['ffmpeg','-v','error','-i','-','-f','f32le','-ar','16000','-ac','1','-'],input=base64.b64decode(src[g][k]),capture_output=True).stdout
    x=np.frombuffer(b,np.float32); s=r.create_stream(); s.accept_waveform(16000,x); r.decode_stream(s)
    out.write(json.dumps({'id':i,'g':g,'k':k,'h':s.result.text.strip()},ensure_ascii=False)+'\n'); out.flush()

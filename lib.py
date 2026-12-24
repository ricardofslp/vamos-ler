# Gravação com a voz Kore (Gemini TTS) + verificação com Whisper (sherpa-onnx)
import json, base64, urllib.request, urllib.error, io, os, re, time, subprocess as sp, unicodedata
import numpy as np, soundfile as sf, pyloudnorm as pyln
import scipy.signal as ss

HERE = os.path.dirname(os.path.abspath(__file__))
KEY = open(os.path.join(HERE, '.gemini_key')).read().strip()
MODEL = 'gemini-3.1-flash-tts-preview'; VOICE = 'Kore'
SR = 24000
CACHE = os.path.join(HERE, 'kore_cache.json')
cache = json.load(open(CACHE)) if os.path.exists(CACHE) else {}
def save(): json.dump(cache, open(CACHE, 'w'))

BASE = ("Fala em português europeu de Lisboa (Portugal), nunca com sotaque brasileiro. És a Lia, uma educadora de infância "
        "carinhosa a falar com uma criança de 5 anos: dicção muito clara, ritmo calmo, tom alegre e caloroso.")
RULES = " Não acrescentes, não alteres, não repitas nem saltes nenhuma palavra ou linha. Usa sempre o imperativo de Portugal (tenta, toca, põe, encontra)."

def tts(text, extra=''):
    prompt = f"{BASE} {extra}\nDiz exatamente isto, e mais nada:\n{text}"
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["AUDIO"], "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOICE}}}}}
    r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent",
                               data=json.dumps(body).encode(), headers={"x-goog-api-key": KEY, "Content-Type": "application/json"})
    try: d = json.load(urllib.request.urlopen(r, timeout=180))
    except urllib.error.HTTPError as e:
        raise RuntimeError(f'HTTP {e.code}: ' + e.read().decode()[:1500])
    try: p = d['candidates'][0]['content']['parts'][0]['inlineData']
    except Exception: raise RuntimeError('sem audio: ' + json.dumps(d)[:300])
    b = base64.b64decode(p['data'])
    if b[:4] == b'RIFF': x, sr = sf.read(io.BytesIO(b), dtype='float32')
    else: x, sr = np.frombuffer(b, np.int16).astype(np.float32) / 32768, 24000
    if sr != SR: x = ss.resample_poly(x, SR, sr).astype(np.float32)
    os.makedirs(os.path.join(HERE, 'raw'), exist_ok=True)
    sf.write(os.path.join(HERE, 'raw', f'{int(time.time())}.wav'), x, SR)
    return x

_meter = pyln.Meter(SR)
def master(x):
    x = np.asarray(x, np.float32)
    e = np.abs(x); thr = 10 ** (-45 / 20) * max(e.max(), 1e-6)
    idx = np.where(e > thr)[0]
    if len(idx): x = x[max(0, idx[0] - int(.01 * SR)): idx[-1] + int(.03 * SR)]
    if len(x) > SR * 0.4:
        try: x = pyln.normalize.loudness(x, _meter.integrated_loudness(x), -18.0)
        except Exception: pass
    x = np.clip(x, -0.99, 0.99).astype(np.float32)
    f1, f2 = int(.01 * SR), int(.03 * SR)
    if len(x) > f1 + f2: x[:f1] *= np.linspace(0, 1, f1); x[-f2:] *= np.linspace(1, 0, f2)
    return x

def mp3(x):
    sf.write('/tmp/_m.wav', x, SR)
    sp.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_m.wav', '-ac', '1', '-ar', '24000', '-b:a', '64k', '/tmp/_m.mp3'], check=True)
    return base64.b64encode(open('/tmp/_m.mp3', 'rb').read()).decode()

_rec = None
def asr(x16):
    global _rec
    import sherpa_onnx
    if _rec is None:
        d = '/home/claude/asrm/sherpa-onnx-whisper-small/'
        _rec = sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d + 'small-encoder.int8.onnx', decoder=d + 'small-decoder.int8.onnx',
                                                          tokens=d + 'small-tokens.txt', language='pt', task='transcribe', num_threads=2)
    s = _rec.create_stream(); s.accept_waveform(16000, x16); _rec.decode_stream(s); return s.result.text.strip()
def to16(x): return ss.resample_poly(x, 2, 3).astype(np.float32)

def norm(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return ' '.join(re.sub(r'[^a-z0-9 ]', ' ', t).split())
NUMW = 'zero um dois tres quatro cinco seis sete oito nove dez onze doze treze catorze quinze dezasseis dezassete dezoito dezanove vinte'.split()
NUM = {w: str(i) for i, w in enumerate(NUMW)}; NUM['uma'] = '1'; NUM['duas'] = '2'
def nn(t):
    t = re.sub(r'\d+', lambda m: ' ' + (NUMW[int(m.group())] if int(m.group()) <= 20 else m.group()) + ' ', t)
    return ' '.join(NUM.get(w, w) for w in norm(t).split())
def lev(a, b):
    d = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        p = d[:]; d[0] = i
        for j, cb in enumerate(b, 1): d[j] = min(p[j] + 1, d[j - 1] + 1, p[j - 1] + (ca != cb))
    return d[-1] / max(1, len(a))
def ncer(r, h): return lev(nn(r).replace(' ', ''), nn(h).replace(' ', ''))
def digits(q): return [z for z in nn(q).split() if z.isdigit()]
def brazil(orig, hyp):
    h = set(norm(hyp).split())
    return any(w.endswith('a') and len(w) > 3 and (w[:-1] + 'e') in h and w not in h for w in norm(orig).split())

def spoken(k):
    if k.startswith('J|'): _, pre, w = k.split('|', 2); return pre + ' ' + w
    return k[2:] if k.startswith('T|') else k
def text_of(k):
    if k.startswith('J|'): _, pre, w = k.split('|', 2); return f'{pre} {w}.'
    return k[2:] if k.startswith('T|') else k

def forced_split(x, n):
    fr = 240; e = np.array([np.sqrt(np.mean(x[i:i + fr] ** 2)) for i in range(0, len(x) - fr, fr)])
    on = e > max(0.006, np.percentile(e, 95) * 0.03)
    idx = np.where(on)[0]; st, en = idx[0], idx[-1]
    gaps = []; i = st
    while i <= en:
        if not on[i]:
            j = i
            while j <= en and not on[j]: j += 1
            gaps.append((j - i, i, j)); i = j
        else: i += 1
    cut = sorted(sorted(gaps, reverse=True)[:n - 1], key=lambda g: g[1])
    b = [st] + [c for g in cut for c in (g[1], g[2])] + [en + 1]
    return [(max(0, b[2 * k] * fr - int(.06 * SR)), min(len(x), b[2 * k + 1] * fr + int(.12 * SR))) for k in range(n)]

# ---------- frases e palavras (uma vez cada, pausas longas, divisão forçada) ----------
EX_LINES = "Lê cada linha pela ordem, inteira e de seguida, sem pausas dentro da linha; diz a última palavra devagar e bem articulada. Faz uma pausa longa, de três segundos, entre linhas."
def forced(keys, extra=EX_LINES, log=print):
    x = tts("\n".join(text_of(k) for k in keys), extra + RULES)
    segs = forced_split(x, len(keys)); n = 0
    for k, (a, b) in zip(keys, segs):
        w = asr(to16(x[a:b])); s = spoken(k)
        wl = ' '.join(toks(w, LN))
        good = min(ncer(s, w), ncer(s, wl)) <= 0.35 and digits(w) == digits(s) and not brazil(s, w)
        log(f'{"OK " if good else "-- "}{k} | {w}')
        if good: cache[k] = mp3(master(x[a:b])); n += 1
    save(); return n

# ---------- sílabas (cada uma dita duas vezes, guarda a 2.ª) ----------
def plain(t): return ''.join(c for c in unicodedata.normalize('NFD', t.lower().replace('ç', 'ß')) if c.isalpha() and unicodedata.category(c) != 'Mn').replace('ß', 'ç')
def ph(t):
    t = plain(t)
    for a, b in [('ch', 'x'), ('qu', 'k'), ('lh', 'L'), ('nh', 'N'), ('ss', 's'), ('rr', 'R'), ('ç', 's')]: t = t.replace(a, b)
    t = re.sub('c(?=[ei])', 's', t); t = t.replace('c', 'k'); t = re.sub('g(?=[ei])', 'j', t)
    if len(t) > 2: t = t.replace('gu', 'g')
    t = t.replace('sh', 'x').replace('ow', 'o'); t = t.replace('h', ''); t = t.replace('ou', 'o')
    return t
LN = {'b': 'be', 'c': 'ce', 'd': 'de', 'f': 'efe', 'g': 'ge', 'j': 'jota', 'k': 'capa', 'l': 'ele', 'm': 'eme', 'n': 'ene', 'p': 'pe', 'q': 'que', 'r': 'erre', 's': 'esse', 't': 'te', 'v': 've', 'w': 'dablio', 'x': 'xis', 'z': 'ze', 'y': 'ipsilon', 'h': 'aga'}
LE = {'b': 'bi', 'c': 'si', 'd': 'di', 'e': 'i', 'g': 'ji', 'p': 'pi', 't': 'ti', 'v': 'vi', 'z': 'zi'}
def toks(q, m): return [m.get(w, w) for w in re.split(r'[^\wçãõáéíóúâêôà]+', q.lower()) if w]
def okdup(s, q):
    for m in (LN, LE):
        tk = toks(q, m)
        if not tk: continue
        if ph(tk[-1]) == ph(s) or (len(tk) >= 2 and ph(tk[-2] + tk[-1]) == ph(s)) or ph(''.join(tk)) == ph(s + s): return True
    return False
SAY = {'T|nou': 'nô'}
EX_DUP = "Cada linha é uma sílaba dita duas vezes, como uma educadora a ensinar a ler: diz a sílaba, faz uma pequena pausa, e repete-a igual. Devagar e bem articulada. Pausa longa, de três segundos, entre linhas."
def dup(keys, log=print):
    x = tts("\n".join(f'{SAY.get(k, k[2:])}… {SAY.get(k, k[2:])}.' for k in keys), EX_DUP)
    segs = forced_split(x, len(keys)); n = 0
    for k, (a, b) in zip(keys, segs):
        y = x[a:b]; w = asr(to16(y)); s2 = SAY.get(k, k[2:])
        good = okdup(s2, w)
        log(f'{"OK " if good else "-- "}{k} | {w}')
        if good:
            a2, b2 = forced_split(y, 2)[1]; cache[k] = mp3(master(y[a2:b2])); n += 1
    save(); return n

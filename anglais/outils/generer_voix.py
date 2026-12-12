# Génère les fichiers audio naturels (Kokoro, licence Apache-2.0) pour toutes les phrases fixes d'ITALKING.
# usage : python3 outils/generer_voix.py <dossier_modele_kokoro> <voix> <lang>   -> audio/<voix>/ + audio/<voix>/index.json
import json, sys, os, hashlib, subprocess, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
md, voix, lang = sys.argv[1], sys.argv[2], sys.argv[3]
ici = os.path.dirname(os.path.abspath(__file__)); out = os.path.join(ici, '..', 'audio', voix); os.makedirs(out, exist_ok=True)
T = json.load(open(os.path.join(ici, 'textes.json')))
k = Kokoro(os.path.join(md, 'kokoro-v1.0.int8.onnx'), os.path.join(md, 'voices-v1.0.bin'))
idx_path = os.path.join(out, 'index.json'); idx = json.load(open(idx_path)) if os.path.exists(idx_path) else {'n': {}, 'l': {}}
def gen(txt, speed, nom):
    f = os.path.join(out, nom)
    if os.path.exists(f): return
    a, sr = k.create(txt, voice=voix, speed=speed, lang=lang)
    nz = np.where(np.abs(a) > 0.01)[0]
    if len(nz): a = a[max(0, nz[0] - int(0.03 * sr)): nz[-1] + int(0.12 * sr)]
    sf.write('/tmp/_k.wav' if os.access('/tmp', os.W_OK) else 'k.wav', a, sr)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', '/tmp/_k.wav', '-ac', '1', '-b:a', '40k', f], check=True)
h = lambda s: hashlib.md5(s.encode()).hexdigest()[:10]
for i, t in enumerate(T['normales']):
    nom = 'n_' + h(t) + '.mp3'; gen(t, 0.95, nom); idx['n'][t] = nom
    if i % 20 == 0: print('phrases', i, flush=True)
for i, w in enumerate(T['lentes']):
    key = w.lower(); nom = 'l_' + h(key) + '.mp3'; gen(w, 0.72, nom); idx['l'][key] = nom
    if i % 50 == 0: print('mots', i, flush=True)
json.dump(idx, open(idx_path, 'w'), ensure_ascii=False)
print('OK', voix, len(idx['n']), len(idx['l']))

"""Repères des prises (durée, mots/min, hauteur, silences) + transcription. usage : analyse_prises.py a b"""
import json, sys, subprocess, numpy as np, concurrent.futures as cf
def un(k):
    f = f'audio/prise_{k}.mp3'; j = f'audio/stt_{k}.json'
    open(j, 'wb').write(subprocess.run(['curl', '-s', 'https://api.elevenlabs.io/v1/speech-to-text', '-H', 'xi-api-key: dummy', '-F', 'model_id=scribe_v1', '-F', 'language_code=en', '-F', 'tag_audio_events=false', '-F', f'file=@{f}'], capture_output=True).stdout)
    d = json.load(open(j)); W = [w for w in d['words'] if w['type'] == 'word']; SR = 16000
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); F = []
    for i in range(0, len(x) - 800, 320):
        s = x[i:i + 800]
        if np.sqrt(np.mean(s ** 2)) < .03: continue
        s = s - s.mean(); c = np.correlate(s, s, 'full')[799:]; a, b = SR // 300, SR // 70; p = a + int(np.argmax(c[a:b]))
        if c[p] > .5 * c[0]: F.append(SR / p)
    F = np.array(F); P = [(W[i]['text'], W[i]['end'], round(W[i + 1]['start'] - W[i]['end'], 2)) for i in range(len(W) - 1)]
    return k, f"{k} : {len(x)/SR:.1f} s, {len(W)} mots, {len(W)/(W[-1]['end']-W[0]['start'])*60:.0f} mots/min, hauteur {np.median(F):.0f} Hz (10-90 % : {np.percentile(F,10):.0f}-{np.percentile(F,90):.0f})\n  silences : " + ' '.join(f"{w}@{t:.2f}:{g}" for w, t, g in P if g > .18) + '\n  ' + d['text']
with cf.ThreadPoolExecutor() as e:
    for k, s in e.map(un, sys.argv[1:]): print(s)

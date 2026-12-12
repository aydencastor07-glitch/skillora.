import soundfile as sf, numpy as np, sys
from kokoro_onnx import Kokoro
k = Kokoro('kokoro-v1.0.int8.onnx', 'voices-v1.0.bin')
txt = "Nice to meet you. Where are you from? ... Wait. Say: from. The full sentence is: I am from Haiti. Your turn."
for v, lang in [('af_heart','en-us'), ('am_michael','en-us'), ('bm_george','en-gb'), ('bf_emma','en-gb')]:
    a, sr = k.create(txt, voice=v, speed=0.95, lang=lang)
    sf.write(f'demo_{v}.wav', a, sr); print(v, len(a)/sr)

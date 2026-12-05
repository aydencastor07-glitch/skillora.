#!/usr/bin/env python3
"""Calcule plans.json à partir de cues.json + mots_horodates.json (repère chaque phrase dans l'ordre)."""
import json, re, sys
d = sys.argv[1]
mots = [m for m in json.load(open(d + '/mots_horodates.json'))['words'] if m['type'] == 'word']
norm = lambda s: re.sub(r"[^a-z']", '', s.lower().replace('’', "'"))
W = [norm(m['text']) for m in mots]
cues = json.load(open(d + '/cues.json')); plans = []; pos = 0
for phrase, img, fx, crop in cues:
    seq = [norm(x) for x in phrase.split()]
    for i in range(pos, len(W)):
        if W[i:i + len(seq)] == seq: break
    else:
        print('INTROUVABLE :', phrase); continue
    p = {'img': img, 't': round(mots[i]['start'] if plans else 0.0, 2)}
    if fx: p['fx'] = fx
    if crop: p['crop'] = crop
    plans.append(p); pos = i + len(seq)
json.dump(plans, open(d + '/plans.json', 'w'), indent=0)
print(len(plans), 'plans')

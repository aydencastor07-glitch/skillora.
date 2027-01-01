# assemble moteur/ayala.html (début + scènes + fin) et moteur/ayala_plans.json (calé sur la voix)
import json, os, sys
R = os.path.dirname(os.path.abspath(__file__)); M = R + '/../moteur/'
open(M + 'ayala.html', 'w').write(''.join(open(f'{R}/moteur/{n}').read() for n in ('debut.html', 'scenes.js', 'fin.html')))
# plan : premier mot du plan (mot attendu, heure approximative)
D = [('enrique', 'This', 11.6), ('dixhuit', "He's", 13.0), ('drogue', 'He', 14.1), ('detruit', 'His', 15.4), ('pousse', 'He', 17.0), ('appel', 'So', 17.9), ('arrive', 'The', 19.5), ('saisit', 'They', 20.6), ('glisse', 'He', 21.5), ('couteau', 'And', 23.1), ('un', 'One', 24.6), ('deux', 'Then', 26.0), ('trois', 'Then', 26.8), ('taser', 'They', 28.0), ('arrache', 'It', 29.1), ('fenetre', 'He', 30.4), ('voiture', 'Outside', 32.3), ('volant', 'A', 33.6), ('enfant', 'And', 34.9), ('poignee', 'He', 36.4), ('vitre', 'Police', 37.9), ('quart', 'They', 40.4), ('survivent', 'All', 42.3), ('juge', 'The', 44.3), ('menottes', 'In', 46.4), ('sourire', 'And', 47.5), ('@reel', 'The', 48.6), ('perpete', 'He', 57.9), ('mere', 'His', 59.7), ('pouce', 'So', 61.4), ('fils', 'on', 62.9)]
mots = json.load(open(R + '/audio/mots.json')); FIN = json.load(open(R + '/audio/reperes.json'))['fin']; d = []
for n, m, h in D:
    w, a, b = min((x for x in mots if x[0].strip('.,?') == m), key=lambda x: abs(x[1] - h)); assert abs(a - h) < .35, (n, m, a); d.append((n, round((a - .08) * 30) / 30))
d.append(('@fin', round(FIN * 30) / 30)); P = [[n, round(a, 4), round(b - a, 4)] for (n, a), (_, b) in zip(d, d[1:]) if n[0] != '@']
json.dump(P, open(M + 'ayala_plans.json', 'w'))
if len(sys.argv) < 2: print(*[(n, round(a, 2), round(x, 2)) for n, a, x in P])
else: # vignettes : nom:fraction → instants
    Q = {n: (a, x) for n, a, x in P}; print(','.join(f'{Q[n][0] + float(f) * Q[n][1]:.3f}'.rstrip('0').rstrip('.') for n, f in (x.split(':') for x in sys.argv[1:])))

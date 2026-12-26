"""Découpage 3D (début en temps vidéo). Écrit moteur/boone_plans.json"""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__)); FIN = json.load(open(ICI + '/audio/reperes.json'))['fin']
P3D = [('rayon', 8.78), ('zippe', 12.28), ('flics', 14.22), ('tel', 16.52), ('lui', 19.06), ('elle', 21.18), ('floride', 23.15), ('cache', 24.78), ('entre', 27.32), ('ferme', 28.20), ('filme', 29.48), ('etouffe', 30.64), ('rit', 32.24),
       ('onze', 33.36), ('appelle', 35.60), ('lit', 37.28), ('matin', 39.05), ('accident', 41.56), ('fouille', 43.32), ('oui', 45.32), ('offre', 46.60), ('non', 48.52), ('avoue', 49.72), ('main', 52.08), ('batte', 53.64), ('recule', 55.32),
       ('coupable', 57.10), ('cellule', 57.86), ('preuve', 59.04)]
D3 = [round((P3D[i + 1][1] if i + 1 < len(P3D) else FIN) - p[1], 3) for i, p in enumerate(P3D)]
if __name__ == '__main__': json.dump([[p[0], d] for p, d in zip(P3D, D3)], open(ICI + '/../moteur/boone_plans.json', 'w')); print(sum(D3))

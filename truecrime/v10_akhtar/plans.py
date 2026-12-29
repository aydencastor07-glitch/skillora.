#!/usr/bin/env python3
"""Découpage de la v10 (temps absolus, calés sur audio/mots.json). r_* = vraies images ; le reste = 3D (moteur/akhtar.html)."""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__)); FIN = 65.18
P = [('r_hook', 0), ('plan', 5.80), ('palais', 6.62), ('rue', 8.92), ('r_selfie', 10.20), ('cam', 11.93), ('qui', 13.40), ('r_mug1', 15.05), ('achat', 16.50), ('colis', 18.50), ('visage', 19.60), ('gardes', 21.70), ('ecole', 22.43), ('superm', 23.22), ('avion', 24.30), ('parl', 26.55),
     ('caserne', 28.40), ('lames', 30.60), ('demi', 31.66), ('r_garde', 32.70), ('avoue', 35.00), ('briquet', 37.20), ('eglise', 39.28), ('sac', 40.65), ('foule', 41.60), ('glace', 43.00), ('filme', 44.40), ('r_feux', 45.10),
     ('mai', 46.05), ('marche', 47.30), ('centre', 48.10), ('explose', 50.20), ('led', 51.30), ('pov', 52.35), ('mur', 53.30), ('oper', 54.40), ('police', 55.40), ('preuves', 57.00), ('cellule', 59.30), ('barreaux', 60.75), ('r_fin', 62.20)]
F = [round(t * 30) for _, t in P] + [int(FIN * 30)]
PLANS = [(n, F[i] / 30, (F[i + 1] - F[i]) / 30) for i, (n, _) in enumerate(P)]          # nom, début, durée (images entières)
D = {n: a for n, a, _ in PLANS}; DUR = {n: d for n, _, d in PLANS}
if __name__ == '__main__':
    json.dump([[n, round(a, 5), round(d, 5)] for n, a, d in PLANS], open(os.path.join(ICI, '..', 'moteur', 'akhtar_plans.json'), 'w')); print(len(PLANS), sum(d for n, _, d in PLANS if n[:2] == 'r_'), sum(d for n, _, d in PLANS if n[:2] != 'r_'))

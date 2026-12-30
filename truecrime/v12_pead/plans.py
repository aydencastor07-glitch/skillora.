"""Découpage 3D (début en temps vidéo, calé sur les mots de la voix). Écrit moteur/pead2_plans.json"""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__)); FIN = 64.95
P3D = [('ambul', 11.50), ('paselle', 12.90), ('pourlui', 13.95), ('kevin', 14.75), ('lisa', 16.05), ('crack', 17.60), ('magasin', 18.85), ('chez', 20.10), ('porte', 21.40), ('ombre', 22.50), ('horl35', 24.05), ('sort', 25.45), ('mains', 26.55),
       ('aide', 27.48), ('rentre', 28.58), ('horl50', 29.75), ('ressort', 30.95), ('couvert', 31.92), ('voisine', 33.25), ('appel', 34.45), ('arrive', 36.05), ('lui', 37.46), ('aveu', 38.15), ('encore', 39.48), ('ou', 40.80), ('maison', 42.80), ('main', 45.18),
       ('police', 46.15), ('hopital', 47.80), ('plat', 48.96), ('tribunal', 49.85), ('jure', 51.38), ('sous', 53.17), ('traces', 54.30), ('coupable', 56.40), ('cellule', 57.12), ('batons', 58.22), ('dessin', 60.12), ('photos', 62.20), ('fin', 64.18)]
D3 = [round((P3D[i + 1][1] if i + 1 < len(P3D) else FIN) - p[1], 3) for i, p in enumerate(P3D)]
if __name__ == '__main__': json.dump([[p[0], round(p[1] - P3D[0][1], 3), d] for p, d in zip(P3D, D3)], open(ICI + '/../moteur/pead2_plans.json', 'w')); print(sum(D3), len(D3))

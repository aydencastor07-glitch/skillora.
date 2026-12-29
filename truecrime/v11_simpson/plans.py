"""Découpage 3D (début en temps vidéo). Écrit moteur/simpson_plans.json"""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__)); FIN = json.load(open(ICI + '/audio/reperes.json'))['fin']
P3D = [('regret', 8.90), ('raison', 10.72), ('verifie', 12.25), ('angela', 13.90), ('terry', 15.18), ('manette', 16.72), ('roule', 17.85), ('quitte', 19.12), ('promet', 21.28), ('suit', 23.12), ('porte', 24.36), ('garde', 25.50), ('jours', 26.82),
       ('frappe', 28.20), ('dents', 29.22), ('poignarde', 30.82), ('pire', 33.33), ('miroir', 34.38), ('regarde', 36.05), ('eglise', 38.18), ('poubelle', 39.70), ('dedans', 40.82), ('prison', 42.65), ('deja', 44.42), ('raconte', 45.63), ('aime', 47.36),
       ('pourquoi', 49.44), ('balance', 50.98), ('cherche', 52.75), ('rien', 54.10), ('jamais', 54.78), ('faux', 56.83), ('perpete', 59.33), ('dehors', 60.52), ('fin', 62.08)]
D3 = [round((P3D[i + 1][1] if i + 1 < len(P3D) else FIN) - p[1], 3) for i, p in enumerate(P3D)]
if __name__ == '__main__': json.dump([[p[0], round(p[1] - P3D[0][1], 3), d] for p, d in zip(P3D, D3)], open(ICI + '/../moteur/simpson_plans.json', 'w')); print(sum(D3), len(D3))

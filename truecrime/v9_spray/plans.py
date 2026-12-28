"""Découpage 3D (début en temps vidéo). Écrit moteur/spray_plans.json"""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__)); FIN = json.load(open(ICI + '/audio/reperes.json'))['fin']
P3D = [('cri1', 9.10), ('cri2', 10.86), ('cri3', 12.20), ('ionut', 14.62), ('ombres', 15.98), ('poing', 17.60), ('arrive', 18.54), ('deux', 19.58), ('frappe', 21.32), ('ouvre', 22.20), ('main', 23.00), ('vide', 24.92), ('visage', 25.92),
       ('hurle', 27.12), ('voitrien', 28.34), ('brule', 29.58), ('respire', 30.98), ('acide', 32.02), ('mollyprend', 33.88), ('peau', 35.02), ('lache', 36.40), ('nettoie', 37.82), ('rue', 39.88), ('breathe', 41.72), ('know', 43.22),
       ('pourquoi', 45.10), ('aider', 46.50), ('tete', 48.54), ('quoi', 50.62), ('pasacide', 52.28), ('memespray', 53.02), ('chance', 54.94), ('travail', 56.94), ('lui', 58.10), ('prison', 59.54), ('deuxans', 60.84), ('fin', 62.42)]
D3 = [round((P3D[i + 1][1] if i + 1 < len(P3D) else FIN) - p[1], 3) for i, p in enumerate(P3D)]
if __name__ == '__main__': json.dump([[p[0], d] for p, d in zip(P3D, D3)], open(ICI + '/../moteur/spray_plans.json', 'w')); print(round(sum(D3), 3), len(D3))

"""Découpage 3D (début en temps vidéo). Écrit moteur/wuornos_plans.json"""
import json, os
ICI = os.path.dirname(os.path.abspath(__file__)); FIN = json.load(open(ICI + '/audio/reperes.json'))['fin']
P3D = [('laisse', 10.30), ('faux', 11.67), ('combine', 13.00), ('vrai', 14.95), ('aileen', 16.00), ('floride', 18.00), ('lift', 19.88), ('bois', 21.68), ('douille', 23.00), ('autre1', 23.62), ('autre2', 24.46), ('sept', 25.45),
       ('crash', 27.05), ('marchent', 28.40), ('proprio', 29.78), ('poignee', 31.35), ('paume', 32.50), ('bar', 34.23), ('veulent', 35.22), ('autrefemme', 36.62), ('tyria', 38.25), ('ensemble', 39.02), ('telephone', 40.40), ('enregistre', 41.70), ('tyriadit', 43.34),
       ('aileendit', 45.55), ('jail', 46.60), ('avoue', 49.02), ('proces', 50.74), ('coupable', 52.42), ('mallory', 54.05), ('cellule', 55.85), ('couloir', 57.72), ('executee', 58.86), ('protege', 60.06), ('fin', 61.70)]
D3 = [round((P3D[i + 1][1] if i + 1 < len(P3D) else FIN) - p[1], 3) for i, p in enumerate(P3D)]
if __name__ == '__main__': json.dump([[p[0], d] for p, d in zip(P3D, D3)], open(ICI + '/../moteur/wuornos_plans.json', 'w')); print(sum(D3), len(D3))

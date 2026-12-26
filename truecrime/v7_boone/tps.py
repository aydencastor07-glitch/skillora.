"""tps.py scene:fraction ... -> temps du rendu 3D (pour les aperçus)"""
import sys; from plans import P3D, D3
o = []
for a in sys.argv[1:]:
    n, f = a.split(':'); i = [p[0] for p in P3D].index(n); o.append('%.2f' % (sum(D3[:i]) + D3[i] * float(f)))
print(','.join(o))

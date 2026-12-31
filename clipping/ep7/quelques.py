"""python3 quelques.py clipX sortie.jpg t1 t2 ... : images du clip aux temps SOURCE donnés"""
import sys,importlib; from moteur import *
c=importlib.import_module(sys.argv[1]).c; print(sys.argv[1],round(c.dur,2)); coupes(c); I=[cv2.resize(c.frame(min(c.N-1,int(c.T(float(t))*FPS+.5))),(324,576),interpolation=cv2.INTER_AREA) for t in sys.argv[3:]]
cv2.imwrite(sys.argv[2],np.hstack(I))

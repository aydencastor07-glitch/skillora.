import numpy as np
N=629;x=np.load('xb.npy');c=np.load('cc.npy')
# lissage robuste de la correction (ponderee par la qualite)
w=np.clip((c[:,0]-.15)/.5,0,1)**2
from scipy.sparse import diags;from scipy.sparse.linalg import spsolve
y=x.copy()
for k,l in enumerate((1.,1.,6,20)):
    ww=w.copy()
    for _ in range(12):
        D=diags([-np.ones(N-1),np.ones(N-1)],[0,1],shape=(N-1,N)).tocsr();D2=diags([-np.ones(N-2),np.ones(N-2)],[0,1],shape=(N-2,N-1)).tocsr()@D
        y[:,k]=spsolve((diags(ww+1e-6)+l*.3*(D2.T@D2)+l*.05*(D.T@D)).tocsc(),ww*x[:,k])
        ww=w/(1+((x[:,k]-y[:,k])/3)**2)
np.save('xs.npy',y);v=c[:,0]>=0
print('corr',np.median(c[v,0]),'avant',np.median(c[v,1]),'ecart lisse',np.median(np.abs(x-y)[v],0).round(2),np.percentile(np.abs(x-y)[v],95,axis=0).round(1))
print(y[::30].round(1).tolist())

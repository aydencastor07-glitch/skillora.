import sys,importlib,os,subprocess,time
from concurrent.futures import ProcessPoolExecutor
from moteur import *
def boulot(a): n,i,j,p=a; segment(importlib.import_module(n).c,i,j,p); return p
def vig(n,t):
    f=cv2.resize(importlib.import_module(n).c.frame(int(round(t*FPS))),(360,640),interpolation=cv2.INTER_AREA); cv2.putText(f,f'{t:.2f}',(6,632),0,.6,(0,0,255),2); return f
if __name__=='__main__':
    n=sys.argv[1]; c=importlib.import_module(n).c; mode=sys.argv[2]
    if mode=='planche':
        T=[float(x) for x in sys.argv[4:]]; 
        from multiprocessing import Pool
        with Pool(int(os.environ.get("NP","4"))) as P: I=P.starmap(vig,[(n,t) for t in T],1)
        while len(I)%6: I.append(I[-1]*0)
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[i:i+6]) for i in range(0,len(I),6)]))
    else:
        t0=time.time(); os.makedirs('out',exist_ok=True); N=int(round(c.dur*FPS)); d=TMP+'/seg_'+n; os.makedirs(d,exist_ok=True); pas=24; J=[(n,i,min(N,i+pas),f'{d}/{i:05d}.mp4') for i in range(0,N,pas)]
        Z=[tuple(map(float,z.split('-'))) for z in os.environ.get('SEUL','').split(',') if z]  # SEUL=20-22,25-27 : ne refait que ces secondes
        F=[q for q in J if not Z or not os.path.exists(q[3]) or any(q[1]/FPS<b and q[2]/FPS>a for a,b in Z)]
        with ProcessPoolExecutor(4) as P: list(P.map(boulot,F))
        L=[q[3] for q in J]
        open(d+'/l.txt','w').write(''.join(f"file '{p}'\n" for p in L)); c.audio(d+'/a.wav')
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',d+'/l.txt','-i',d+'/a.wav','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart','-shortest',f'out/{c.nom}.mp4'],check=True); print('OK',c.nom,N,'images',round(time.time()-t0),'s')

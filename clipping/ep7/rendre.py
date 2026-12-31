"""python3 rendre.py clipX planche out.jpg [pas]   |   python3 rendre.py clipX video"""
import sys,importlib,subprocess,time
from multiprocessing import Pool
from moteur import *
def c_(n): return importlib.import_module(n).c
def vig(a): n,k=a; f=cv2.resize(c_(n).frame(k),(270,480),interpolation=cv2.INTER_AREA); cv2.putText(f,f'{k/FPS:.1f}',(4,472),0,.55,(0,0,255),2); return f
def seg_(a):
    n,i,j,p=a; c=c_(n); q=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','24000/1001','-i','-','-c:v','libx264','-preset','veryfast','-crf','12','-threads','1','-pix_fmt','yuv420p',p],stdin=subprocess.PIPE)
    for k in range(i,j): q.stdin.write(c.frame(k).tobytes())
    q.stdin.close(); q.wait(); return p
if __name__=='__main__':
    n=sys.argv[1]; c=c_(n); print(n,round(c.dur,2),'s',c.N,flush=True); coupes(c)
    if sys.argv[2]=='planche':
        pas=float(sys.argv[4]) if len(sys.argv)>4 else .8
        with Pool(int(os.environ.get("NP","4"))) as P: I=P.map(vig,[(n,min(c.N-1,int(k*pas*FPS+2))) for k in range(int(c.dur/pas)+1)],4)
        while len(I)%10: I.append(I[-1]*0)
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(I[k:k+10]) for k in range(0,len(I),10)]))
    else:
        t0=time.time(); d=TMP+'/seg_'+n; os.makedirs(d,exist_ok=True); J=[(n,i,min(c.N,i+45),f'{d}/{i:05d}.mp4') for i in range(0,c.N,45)]
        with Pool(4) as P: r=P.map_async(seg_,J,1); c.audio(d+'/a.wav'); r.get()
        open(d+'/l.txt','w').write(''.join(f"file '{q[3]}'\n" for q in J)); os.makedirs('out',exist_ok=True)
        subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',d+'/l.txt','-i',d+'/a.wav','-map','0:v','-map','1:a','-vf','setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'out/{c.nom}.mp4'],check=True); print('FINI',round(time.time()-t0),flush=True)

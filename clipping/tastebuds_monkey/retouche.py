# refait seulement les morceaux i.. d'un clip déjà rendu, puis remonte la vidéo
import sys; sys.path.insert(0,'.')
from rendre import *
n=sys.argv[1]; c=c_(n); d=TMP+'/seg_'+n
for i in map(int,sys.argv[2:]): seg_((n,i,min(c.N,i+45),f'{d}/{i:05d}.mp4'))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',d+'/l.txt','-i',d+'/a.wav','-map','0:v','-map','1:a','-vf','setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-preset','medium','-crf','18','-maxrate','14M','-bufsize','20M','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',f'out/{c.nom}.mp4'],check=True)

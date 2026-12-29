import sys,os,subprocess; sys.path[:0]=['/home/user/skillora./histozy','/home/user/skillora./histozy/v5_berceau']
import montage as m, voix_claire as c
_r=subprocess.run
def run(a,**k):
    if '-filter_complex' not in a: return _r(a,**k)
    i=a.index('-filter_complex'); f=a[i+1].split(';')
    out=[]
    for p in f:
        if p.startswith('[0:v]') or p.startswith('[b]'): continue
        if p.startswith('[2:a]'): p=p.replace('loudnorm=I=-15:TP=-2,aresample=48000',c.VOIX)
        if p.startswith('[fx][cle]'): p='[fx]'+c.FX_AVANT+'[fx2];[fx2][cle]'+c.FX_CLE+'[fxd]'
        if p.startswith('[voix][fxd]'): p=p[:p.index('loudnorm')]+c.MASTER+'[a]'
        out.append(p)
    inp=a[4:i]; j=[x for x in range(len(inp)) if inp[x]=='-i']
    _r(['ffmpeg','-loglevel','error','-y']+inp+['-filter_complex',';'.join(out),'-map','[a]','-t','%.2f'%m.FIN,'-c:a','aac','-b:a','256k','-ar','48000',sys.argv[1]],check=True)
subprocess.run=run; m.mixage()

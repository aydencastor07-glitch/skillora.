"""Compare les voix off « criminals » : débit, hauteur, écart entre phrases, absence du narrateur."""
import json,subprocess,sys,numpy as np
R='/home/user/skillora./truecrime/'
def lire(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
def pauses(x,seuil,dmin=.2):
    h=160; e=np.array([np.sqrt(np.mean(x[i:i+h]**2)) for i in range(0,len(x)-h,h)]); m=e<seuil*np.percentile(e,90); o=[];i=0
    while i<len(m):
        if m[i]:
            j=i
            while j<len(m) and m[j]: j+=1
            if (j-i)/100>=dmin: o.append((i/100,(j-i)/100))
            i=j
        else: i+=1
    return o
def f0(x):
    o=[]
    for i in range(0,len(x)-800,320):
        s=x[i:i+800]*np.hanning(800)
        if np.sqrt(np.mean(s**2))<.02: continue
        a=np.correlate(s,s,'full')[799:]; k=50+int(np.argmax(a[50:230])); 
        if a[k]>.45*a[0]: o.append(16000/k)
    return np.array(o)
def st(f): m=np.median(f); return round(m),round(float(np.std(12*np.log2(f/m))),1)
for n,excl in ((('v8_wuornos',['aileen']),('v9_spray',['cri','molly'])) if len(sys.argv)<2 else [(v,[]) for v in sys.argv[1:]]):  # ex. : analyse_voix.py v10_akhtar
    x=lire(R+n+'/audio/voix.wav'); r=json.load(open(R+n+'/audio/reperes.json')); M=json.load(open(R+n+'/audio/mots.json')); d=r['narration']
    Z=[tuple(r[k]) if isinstance(r[k],list) else (r[k],r[k]+2.3) for k in excl]; W=[m for m in M if m[1]>=d-.05 and not any(a-.02<=m[1]<b for a,b in Z)]
    T=len(x)/16000-d-sum(b-a for a,b in Z); mask=np.ones(len(x),bool); mask[:int(d*16000)]=0
    for a,b in Z: mask[int(a*16000):int(b*16000)]=0
    print(n,'narrateur seul: mots',len(W),'durée',round(T,1),'débit',round(len(W)/T*60),'F0/var',st(f0(x[mask])),'narrateur absent (s):',round(sum(b-a for a,b in Z),1))
    # par phrase
    ph=[];cur=[]
    for w in W:
        cur.append(w)
        if w[0][-1] in '.?!"' : ph.append(cur);cur=[]
    L=[(round(p[0][1],1),len(p),*st(f0(x[int(p[0][1]*16000):int(p[-1][2]*16000)])),p[0][0]+' '+(p[1][0] if len(p)>1 else '')) for p in ph if len(f0(x[int(p[0][1]*16000):int(p[-1][2]*16000)]))>3]
    print(' phrases',len(ph),'mots/phrase',round(len(W)/len(ph),1),'écart entre phrases (Hz)',round(np.std([l[2] for l in L]))); print(' ',[(l[0],l[2],l[4]) for l in L])

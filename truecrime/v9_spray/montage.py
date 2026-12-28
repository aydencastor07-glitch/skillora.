#!/usr/bin/env python3
"""True crime v9 (Ionut, spray) : vraie vidéo en miroir sans pause avec les vraies voix -> le geste repassé au ralenti (cercle + flèche) -> 3D (moteur/spray.html).
Sous-titres mot par mot, bruitages ElevenLabs, pas de musique (ajoutée par l'utilisateur).
usage : voix_montage.py ; prep.py ; replay.py ; plans.py ; (rendu 3D -> anim3d.mp4) ; montage.py [son] [st]"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a)
sys.path.insert(0, P('..', '..', 'voiture', 'tools'))
import soustitres_pro as ST
from plans import P3D
W, H, FPS = 1080, 1920, 30
REP = json.load(open(P('audio', 'reperes.json'))); NARR = json.load(open(P('audio', 'mots.json'))); FIN = REP['fin']; N = int(FIN * FPS); FIN = N / FPS
T3 = P3D[0][1]; TR = REP['fin_crochet']

def etiquettes():
    """question du crochet et mention « voix générée par IA » (images transparentes)"""
    F = lambda n, s: ImageFont.truetype('/usr/share/fonts/opentype/inter/' + n + '.otf', s)
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = F('InterDisplay-Black', 74); t = 'WHAT DID HE SPRAY?'; w = d.textlength(t, font=f)
    c = Image.new('RGBA', (int(w) + 56, 112), (226, 27, 36, 255)); ImageDraw.Draw(c).text((28, 56), t, font=f, fill='white', anchor='lm'); c = c.rotate(2, expand=True, resample=Image.BICUBIC); im.alpha_composite(c, ((W - c.width) // 2, 1075 - c.height // 2)); im.save(P('tmp', 'question.png'))
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); f = F('Inter-Bold', 34); t = 'AI-GENERATED VOICE'; w = d.textlength(t, font=f)
    d.rounded_rectangle((W / 2 - w / 2 - 24, 1402, W / 2 + w / 2 + 24, 1462), 14, fill=(0, 0, 0, 165)); d.text((W / 2, 1432), t, font=f, fill='white', anchor='mm'); im.save(P('tmp', 'ia.png'))

def video():
    """un seul montage image par image : crochet (déjà sans pause), ralenti, 3D"""
    n0 = round(TR * FPS); nr = round(T3 * FPS) - n0; n3 = N - n0 - nr; print('images', n0, nr, n3)
    c = lambda i, n, f, o: f"[{i}:v]fps={FPS},tpad=stop_mode=clone:stop_duration=1,trim=end_frame={n},setpts=PTS-STARTPTS,{f}format=yuv420p,setsar=1[{o}]"
    fc = [c(0, n0, f'scale={W}:{H}:flags=lanczos,unsharp=5:5:0.5,eq=contrast=1.05:saturation=1.05,', 'h'), c(1, nr, '', 'r'), c(2, n3, '', 'a'), '[h][r][a]concat=n=3:v=1[v]']
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', P('tmp', 'clean.mp4'), '-i', P('tmp', 'replay.mp4'), '-i', P('anim3d.mp4'), '-filter_complex', ';'.join(fc), '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', P('tmp', 'video.mp4')], check=True)

CLES = {'BREATHE', 'SEE', 'POLICEWOMAN', 'CRY', 'EYES', 'AAAH', 'IONUT', 'BEATEN', 'POLICE', 'WOMEN', 'HOLLIE', 'MOLLY', 'KNOCK', 'SPRAY', 'ALREADY', 'EMPTIES', 'FACE', 'SCREAMS', 'BURNING', "CAN'T", 'ACID', 'HIT', 'SKIN', 'HELP', 'WHY', 'YOU', 'LUCKY', 'EYESIGHT', 'GUILTY', 'TWO', 'YEARS', 'PRISON', 'THAT', 'NOT'}
CLES |= {c + p for c in CLES for p in '.,?!'}
S1, S2, S6, S7, S8, C2, S = P('..', 'v1_collins', 'sfx'), P('..', 'v2_magasin', 'sfx'), P('..', 'v6_pead', 'sfx'), P('..', 'v7_boone', 'sfx'), P('..', 'v8_wuornos', 'sfx'), P('..', '..', 'clipping', 'ep2', 'sfx'), P('sfx')
D = dict(P3D)
def sfx():
    """(dossier, nom, début, volume, durée, décalage dans le son) — tout vient d'ElevenLabs"""
    w = lambda n, v=.3: (S1, 'whoosh', D[n] - .1, v, .55, 0); r = TR
    return [(S7, 'rembobine', r, .6, .3, 0), (S1, 'impact', r + 1.35, .35, .8, 0), (S, 'jet', r + 2.75, .3, .5, 0), (S7, 'rembobine', r + 3.2, .45, .2, 0), (S, 'jet', r + 3.4, .35, .8, 0),
            (S1, 'impact', D['cri1'], .45, .9, 0), (S, 'acouphene', D['cri1'] + .1, .13, 4.6, 0), (C2, 'coeur', D['cri2'], .5, 2.6, 0),
            (S1, 'boom', D['ionut'] - .1, .3, 1.2, 0), (S1, 'impact', 15.16, .5, .8, 0), w('ombres'), (S, 'bagarre', D['ombres'] + .1, 2.4, 2.4, 0), (S1, 'impact', D['poing'] + .4, .5, .8, 0),
            (S1, 'sirene', D['arrive'] - .1, .55, 1.0, .5), (S1, 'portiere', D['deux'], .14, .8, 0), (S1, 'shutter', 20.26, .3, .4, 0), (S1, 'shutter', 20.91, .3, .4, 0), (S, 'toque', D['frappe'] + .1, 3, 1.0, 0),
            (S, 'porte', D['ouvre'] + .05, 1.1, 1.0, 0), (S1, 'boom', D['main'] - .05, .28, 1.3, 0), (C2, 'riser', D['main'] + .7, .11, 1.2, 0), (S, 'jet', D['vide'], .75, 1.0, 0), (S, 'jet', D['visage'], .42, 1.2, 0), (S1, 'impact', D['visage'], .3, .9, 0),
            (S, 'tousse', D['hurle'] + .1, .25, 1.0, 0), (S, 'acouphene', D['voitrien'], .2, 1.3, 0), (C2, 'coeur', D['voitrien'], .7, 1.3, 0), (S, 'brule', D['brule'], 9, 1.4, 0), (S, 'tousse', D['respire'], .4, 1.1, 0), (S1, 'boom', D['acide'], .35, 1.0, 0), (S1, 'impact', 33.24, .6, .8, 0), (S, 'brule', 33.2, 8, .7, 0),
            (S, 'jet', D['mollyprend'], .6, .9, 0), (S, 'brule', D['peau'], 9, 1.4, 0), w('lache', .35), (S, 'eau', D['nettoie'], 2, 2.0, 0), (S, 'rue', D['rue'], 3.5, 5.0, 0), w('rue', .35), (S, 'eau', D['breathe'], .8, 2.6, .3),
            (S1, 'boom', D['pourquoi'] - .1, .28, 1.2, 0), (S1, 'impact', 45.53, .25, .8, 0), (S1, 'porte', D['aider'], .3, 1.1, 0), w('tete'), (C2, 'coeur', D['tete'] + .2, .7, 1.9, 0),
            (S1, 'whoosh', D['quoi'] - .1, .4, .6, 0), (S1, 'impact', 51.7, .45, .8, 0), (S1, 'impact', 52.45, .6, .8, 0), (S, 'radio', D['memespray'], .9, 1.2, 0), (S1, 'shutter', 54.29, .35, .4, 0),
            w('chance'), (S1, 'impact', 56.6, .12, .7, 0), (S, 'radio', D['travail'], .7, 1.0, .2), (S1, 'boom', D['lui'], .4, 1.1, 0), (S6, 'marteau', 59.08, 1.0, .9, 0), (S6, 'cellule', D['prison'] + .25, .9, 1.4, 0), (S1, 'impact', D['deuxans'], .35, .9, 0),
            (S1, 'boom', D['fin'] - .1, .28, 1.0, 0)]
# décalage vertical des sous-titres (px) quand un visage occupe leur place
ZONES = [(D['brule'], D['respire'], 240), (D['pourquoi'], D['aider'], 130), (D['tete'], D['quoi'], 130)]
DEC = '0'
for a, b, y in ZONES: DEC = 'if(between(t\\,%.3f\\,%.3f)\\,%d\\,%s)' % (a, b - .01, y, DEC)

def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('audio', 'voix.wav'), '-i', P('tmp', 'question.png'), '-i', P('tmp', 'ia.png')]; ia = '+'.join('between(t,%.3f,%.3f)' % tuple(REP[c]) for c in ('cri', 'molly'))
    fc = ["[0:v][3:v]overlay=0:0:enable='between(t,0.1,%.3f)'[q];[q][4:v]overlay=0:0:enable='%s'[w];[w][1:v]overlay=0:%s:format=auto,format=yuv420p[v]" % (TR - .02, ia, DEC), '[2:a]aresample=48000,aformat=channel_layouts=mono,volume=2dB,apad,atrim=0:%.3f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, off) in enumerate(sfx(), start=5):
        ins += ['-i', os.path.join(dos, nom + '.mp3')]
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=%.2f:d=0.2,volume=%.2f,alimiter=limit=0.8:level=disabled,adelay=%d:all=1[s%d]' % (k, off, off + dm, max(0, dm - 0.2), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)), '[fx][cle]sidechaincompress=threshold=0.04:ratio=3:attack=10:release=220[fxd]',
           '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.04,loudnorm=I=-14:TP=-2:LRA=11,volume=%sdB,alimiter=limit=0.78:level=disabled[a]' % (FIN, FIN - 0.04, os.environ.get('GAIN', '1.5'))]
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '21', '-maxrate', '7M', '-bufsize', '14M', '-preset', 'fast', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % FIN, '-movflags', '+faststart', P('spray_final.mp4')], check=True)

if __name__ == '__main__':
    etiquettes()
    if 'son' not in sys.argv: video()
    if not os.path.exists(P('tmp', 'st.mov')) or 'st' in sys.argv: ST.rendre([list(x) for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.665, cles=CLES)
    mixage(); print('OK', FIN)

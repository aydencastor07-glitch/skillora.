#!/usr/bin/env python3
"""True crime v13 (Kyaron Mitchell) : accroche réelle en miroir (tmp/clean.mp4, vrai son) + sa photo + 3D (moteur/mitchell.html → anim3d.mp4) + voix, sous-titres mot par mot, bruitages ElevenLabs. Pas de musique.
usage : voix_montage.py ; prep.py [photo] ; rendu 3D ; montage.py [son] [st]"""
import json, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(ICI, *a)
sys.path.insert(0, P('..', '..', 'voiture', 'tools'))
sys.path.insert(0, P('..', '..', 'histozy'))
import soustitres_pro as ST, voix_claire as VC
W, H, FPS = 1080, 1920, 30
REP = json.load(open(P('audio', 'reperes.json'))); NARR = json.load(open(P('audio', 'mots.json'))); N = round(REP['fin'] * FPS) + 1; FIN = N / FPS; S0, S1 = REP['src']; PLANS = json.load(open(P('..', 'moteur', 'mitchell_plans.json'))); D = {n: a for n, a, d in PLANS}
NH = round(REP['t0'] * FPS); N3 = round(PLANS[0][1] * FPS)      # fin de l'accroche, début de la 3D
def mots_reels():
    """les vraies paroles de l'accroche (transcription), recalées sur le montage"""
    M = [[w['text'], w['start'] - S0, w['end'] - S0] for w in json.load(open(P('audio', 'accroche_mots.json')))]; cor = {'tased.': 'TASERED.'}
    return [[cor.get(a, a).rstrip('-'), b, c] for a, b, c in M]
def photo():
    """sa vraie photo (miroir), zoom lent, prénom"""
    im = Image.open(P('photo_propre.png')).convert('RGB').transpose(Image.FLIP_LEFT_RIGHT); bf = ImageFont.truetype(P('..', '..', 'temu', 'fonts', 'BebasNeue-Regular.ttf'), 84); f = ImageFont.truetype(P('..', 'moteur', 'fonts', 'InterDisplay-Black.otf'), 200); n = N3 - NH
    p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', P('tmp', 'photo.mp4')], stdin=subprocess.PIPE)
    for i in range(n):
        k = i / 30; z = 1.0 + 0.055 * (i / n) + 0.10 * max(0, 1 - k / 0.16) ** 2; w, h = W / z, H / z; cx, cy = 700, 560; x0, y0 = cx - cx / z, cy - cy / z; a = im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h)); d = ImageDraw.Draw(a); r = (W - 494, 216, W - 154, 498); d.rectangle(r, fill=(8, 8, 8)); q = bf.getbbox('CRIMINALS'); d.text(((r[0] + r[2] - q[2] - q[0]) / 2, (r[1] + r[3] - q[3] - q[1]) / 2), 'CRIMINALS', font=bf, fill=(255, 255, 255))
        e = min(1, max(0, (k - (24.44 - NH / 30)) / 0.13)); e = e * e * (3 - 2 * e)
        if e > 0:
            q = f.getbbox('KYARON'); tw, th = q[2] - q[0], q[3] - q[1]; L = Image.new('RGBA', (tw + 60, 252)); g = ImageDraw.Draw(L); g.rectangle((0, 0, tw + 60, 252), fill=(224, 27, 36, 255)); g.text((30 - q[0], (252 - th) / 2 - q[1]), 'KYARON', font=f, fill=(255, 255, 255, 255)); s = 1 + 0.6 * (1 - e) ** 2; L = L.resize((int(L.width * s), int(L.height * s)), Image.LANCZOS).rotate(1.4, expand=True, resample=Image.BICUBIC); L.putalpha(L.getchannel('A').point(lambda v: int(v * e))); a.paste(L, ((W - L.width) // 2, 1545 - L.height // 2), L)
        fl = max(0, 1 - k / 0.12) * 0.45
        if fl: a = Image.blend(a, Image.new('RGB', (W, H), (255, 255, 255)), fl)
        p.stdin.write(a.tobytes())
    p.stdin.close(); p.wait()
def video():
    photo(); v = 'fps=30,tpad=stop_mode=clone:stop_duration=1,trim=end_frame=%d,setpts=PTS-STARTPTS,format=yuv420p,setsar=1'
    fc = [f'[0:v]{v % NH},unsharp=5:5:0.5,eq=contrast=1.04:saturation=1.04[h]', f'[1:v]{v % (N3 - NH)}[p]', f'[2:v]{v % (N - N3)}[a]', '[h][p][a]concat=n=3:v=1[v]']; print('images', NH, N3 - NH, N - N3)
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', P('tmp', 'clean.mp4'), '-i', P('tmp', 'photo.mp4'), '-i', P('anim3d.mp4'), '-filter_complex', ';'.join(fc), '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', P('tmp', 'video.mp4')], check=True)
def voix():
    """vrai son de l'accroche (bruit de fond un peu réduit, niveau égalisé) puis narrateur"""
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '%.3f' % S0, '-t', '%.3f' % REP['t0'], '-i', P('ref', 'source.mp4'), '-i', P('audio', 'voix.wav'), '-filter_complex', ('[0:a]aresample=48000,aformat=channel_layouts=mono,highpass=f=90,acompressor=threshold=-24dB:ratio=3:attack=8:release=160,equalizer=f=2600:t=o:w=1.4:g=2,loudnorm=I=-15:TP=-3:LRA=7,aresample=48000,afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.06,apad[h];[1:a]atrim=start=%.3f,asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=mono,'+VC.VOIX+',adelay=%d:all=1[v];[h][v]amix=inputs=2:normalize=0:duration=shortest[a]') % (REP['t0'] - .06, REP['t0'], round(REP['t0'] * 1000)), '-map', '[a]', P('tmp', 'voix.wav')], check=True)

CLES = {'TASER', 'HANDS', 'GROUND', 'RESIST', 'FRONT', 'TASERED', 'ARREST', 'ARSON', 'ENDANGER', 'LIFE', 'KYARON', 'NIGHT', 'FIRE', 'MATTRESS', 'HOUSE', 'FLAMES', 'POLICE', 'WHO', 'VIDEO', 'BEFORE', 'SPOT', 'RUNS', 'LOCK', 'LATE', 'SEARCH', 'HEROIN', 'CANNABIS', 'KNIFE', 'COURT', 'DRUGS', 'FOUR', 'YEARS', 'PRISON', 'NOT', 'ADMITTED', 'THINK', 'HIM'}
CLES |= {c + p for c in CLES for p in '.,?!'}
V = lambda n: P('..', n, 'sfx'); HZ = lambda n: P('..', '..', 'histozy', n, 'sfx'); S1, S2, S6, S7, S8, S9, SA, SB = V('v1_collins'), V('v2_magasin'), V('v6_pead'), V('v7_boone'), V('v8_wuornos'), V('v9_spray'), V('v10_akhtar'), V('v11_simpson'); H3, H5, C2 = HZ('v3_remplacant'), HZ('v5_berceau'), P('..', '..', 'clipping', 'ep2', 'sfx')
def sfx():
    """(dossier, nom, début, volume, durée, décalage dans le son) — tout vient d'ElevenLabs"""
    w = lambda n, v=.25: (S1, 'whoosh', D[n] - .1, v, .55, 0); b = lambda n, v=.3, d=1.2: (S1, 'boom', D[n] - .05, v, d, 0); i = lambda t, v=.4: (S1, 'impact', t, v, .8, 0)
    return [(S1, 'shutter', NH / 30 - .02, .45, .4, 0), i(24.46, .45), b('nuit', .35, 1.6), (SA, 'briquet', D['briquet'] + .1, .75, 1.6, 0), i(D['briquet'] + .55, .25), (H5, 'feu', D['matelas'] - .1, .45, 3.1, 1.0), (H5, 'feu', D['flammes'] - .1, .65, 1.9, 4.0), b('flammes', .35),
        (S6, 'sirene', D['police'] - .05, .45, 1.3, .2), (S8, 'voiture_arret', D['police'] + .05, .35, 1.1, 0), i(D['qui'] + .10, .40), (S6, 'pas', D['passant'], .40, 1.1, .2), i(D['passant'] + 1.10, .30), (S7, 'bip', D['video'] + .85, .35, .3, 0), (S2, 'glitch', D['homme'] - .05, .28, .4, 0), (S7, 'feutre', D['homme'] + .42, .45, .6, 0), i(D['avant'] + .12, .35), i(D['avant'] + .74, .35), (S7, 'feutre', D['cestlui'] + .42, .40, .6, 0), i(D['cestlui'] + .28, .50),
        (S6, 'pas', D['repere'], .35, .8, .2), w('repere', .2), i(D['repere'] + .80, .50), (C2, 'coeur', D['repere'] + .85, .40, 1.0, 0), (H3, 'course', D['court'] - .05, .60, 1.7, .2), i(D['court'] + .10, .35), (S6, 'police', D['court'], .30, .85, 0), (SB, 'verrou', D['verrou'] + .10, .50, .55, 0), (SB, 'verrou', D['verrou'] + .70, .65, .60, .3), (S2, 'porte_claque', D['tard'] + .02, .85, .8, 0), i(D['tard'] + .10, .45),
        (S7, 'frotte', D['fouille'], .45, .9, .5), i(D['heroin'] + .03, .45), i(D['cannabis'] + .04, .45), i(D['knife'] + .24, .50), (S2, 'lame', D['knife'] + .10, .35, .5, .1), b('tribunal', .30), i(D['tribunal'] + .78, .30), i(D['avoue'] + .04, .35), i(D['avoue'] + 1.10, .35), (S6, 'cellule', D['quatre'] + .02, .65, 1.4, 1.2), (H5, 'feu', D['feu'] - .05, .40, .70, 5.0), i(D['feu'] + .30, .40)] + \
        [(S7, 'feutre', D['feuille'] + .04 + .20 * k, .16, .22, .05) for k in range(3)] + [i(D['feuille'] + .86, .50), (C2, 'coeur', D['pensez'], .50, 2.5, 0), (H5, 'feu', D['pensez'], .30, 2.6, 7.0), i(D['pensez'] + .42, .30), i(D['fin'] + .06, .40), i(D['fin'] + .78, .45)]
DEC = '0'   # décalage des sous-titres (px) quand un visage ou une main occupe leur place
ZONES = [(NH / 30, 23.92, 2500), (23.92, N3 / 30, 455), (D['feuille'] + .02, D['pensez'], 440), (D['fin'], FIN + 1, 520)]
for a, b_, y in ZONES: DEC = 'if(between(t\\,%.3f\\,%.3f)\\,%d\\,%s)' % (a, b_ - .01, y, DEC)

def niveau(f, off, dm):   # niveau max (fenêtres de 0,1 s) de l'extrait, en dB
    x = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(off), '-t', str(dm), '-i', f, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); return max([20 * np.log10(np.sqrt(np.mean(x[i:i + 1600] ** 2)) + 1e-5) for i in range(0, max(1, len(x) - 1600), 800)])
def mixage():
    ins = ['-i', P('tmp', 'video.mp4'), '-i', P('tmp', 'st.mov'), '-i', P('tmp', 'voix.wav')]; fc = ['[0:v][1:v]overlay=0:%s:format=auto,format=yuv420p[v]' % DEC, '[2:a]aresample=48000,aformat=channel_layouts=mono,volume=2dB,apad,atrim=0:%.3f,asplit[voix][cle]' % FIN]; sx = []
    for k, (dos, nom, t, vol, dm, off) in enumerate(sfx(), start=3):
        f = os.path.join(dos, nom + '.mp3'); assert os.path.exists(f), f; ins += ['-i', f]; t = max(0, t); dm = min(dm, FIN - t); vol = min(60, vol / .4 * 10 ** ((-19 - niveau(f, off, dm)) / 20))   # tous les bruitages au même niveau de départ, puis « volume » les dose
        fc.append('[%d:a]aresample=48000,aformat=channel_layouts=mono,atrim=%.2f:%.2f,asetpts=PTS-STARTPTS,afade=t=in:d=0.01,afade=t=out:st=%.2f:d=0.2,volume=%.3f,alimiter=limit=0.8:level=disabled,adelay=%d:all=1[s%d]' % (k, off, off + dm, max(0, dm - 0.2), vol, int(t * 1000), k)); sx.append('[s%d]' % k)
    fc += ['%samix=inputs=%d:normalize=0[fx]' % (''.join(sx), len(sx)), '[fx]'+VC.FX_AVANT+'[fxe];[fxe][cle]sidechaincompress=threshold=0.03:ratio=5:attack=6:release=230[fxd]', '[voix][fxd]amix=inputs=2:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.04,loudnorm=I=-14:TP=-2:LRA=11,volume=%sdB,alimiter=limit=0.78:level=disabled[a]' % (FIN, FIN - 0.04, os.environ.get('GAIN', '2.8'))]
    if 'fx' in sys.argv: subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc[1:-1]).replace('asplit[voix][cle]', 'asplit[vv][cle];[vv]anullsink'), '-map', '[fxd]', '-t', str(FIN), P('tmp', 'fx.wav')], check=True); return
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '20', '-maxrate', '7M', '-bufsize', '14M', '-preset', 'fast', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', '%.3f' % FIN, '-movflags', '+faststart', P('mitchell_final.mp4')], check=True)
if __name__ == '__main__':
    if 'son' not in sys.argv: video()
    if not os.path.exists(P('tmp', 'st.mov')) or 'st' in sys.argv: ST.rendre(mots_reels() + [list(x) for x in NARR], FIN, P('tmp', 'st.mov'), 'mot', y=0.665, cles=CLES)
    voix(); mixage(); print('OK', FIN)

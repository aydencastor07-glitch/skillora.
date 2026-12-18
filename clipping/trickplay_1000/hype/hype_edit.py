#!/usr/bin/env python3
"""Hype edit Coach RAC (9:16 plein écran) : zooms, ralentis, flashs, textes,
musique + SFX générés avec ElevenLabs (dossier hype/). Usage : python3 hype_edit.py"""
import os, subprocess

ICI = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ICI, '..', 'src', 'source.mp4')
TMP = os.path.join(ICI, 'tmp'); os.makedirs(TMP, exist_ok=True)
OUT = os.path.join(ICI, 'hype_coach_rac.mp4')
FPS = 30

# (src_debut, src_fin, vitesse, cx0, cx1, zoom0, zoom1, effet)
# cx = centre horizontal du recadrage 9:16 (fraction de la largeur source)
SHOTS = [
    (0.30, 1.90, 1.0, .50, .50, 1.00, 1.12, ''),            # A RAC + cash « In my hands is $1,000 »
    (1.90, 2.90, 1.0, .50, .50, 1.05, 1.12, ''),            # B1 RAC + cash
    (7.90, 9.30, 1.0, .55, .55, 1.05, 1.15, ''),            # B2 RAC + cash
    (1058.6, 1059.6, 0.4, .50, .50, 1.10, 1.25, 'aura'),    # C DROP : selfie casque (ralenti, aura)
    (907.7, 909.6, 1.0, .45, .45, 1.10, 1.18, 'shake'),     # D selfie lunettes vertes
    (634.0, 635.1, 1.0, .47, .47, 1.30, 1.38, ''),          # E au bâton
    (635.6, 636.4, 0.3, .45, .45, 1.20, 1.45, ''),          # F swing ralenti
    (636.6, 637.8, 1.0, .62, .72, 1.05, 1.05, ''),          # G court vers la 1re base
    (930.0, 932.93, 1.0, .45, .45, 1.08, 1.20, 'shake'),   # H selfie lunettes vertes (son : « RAC! RAC! »)
    (1418.8, 1420.0, 0.5, .40, .40, 1.15, 1.30, ''),        # I attrape le pop (ralenti) = égalise le record
    (1420.0, 1422.1, 1.0, .42, .45, 1.15, 1.15, ''),        # I2 tip throw
    (1577.3, 1579.3, 1.0, .45, .45, 1.00, 1.10, ''),        # J 23e trick play = record
    (1446.2, 1448.7, 0.7, .45, .45, 1.00, 1.15, 'outro'),   # K selfie de nuit, lumières du stade
]

# voix d'origine posées sur la timeline : (debut_timeline, src_debut, src_fin, volume)
VOIX = [(0.00, 0.30, 1.90, 1.0), (1.60, 5.60, 8.00, 1.0), (12.20, 641.5, 643.0, 0.9),
        (13.37, 934.6, 937.53, 1.0), (16.90, 1419.3, 1424.16, 1.0)]
VOIX_FIN = (1599.15, 1599.82)          # « We done did it. » (dernier mot = fin de la vidéo)

# effets sonores ElevenLabs : (fichier, debut_timeline, volume)
SFX = [('cash', 0.95, .8), ('riser', 0.97, .7), ('boom', 4.0, 1.0), ('shutter', 4.0, .8),
       ('whoosh', 6.40, .6), ('whoosh', 8.30, .6), ('bat', 10.83, 1.0), ('boom', 10.83, .6),
       ('whoosh', 12.10, .5), ('whoosh', 13.30, .5), ('boom', 16.30, 1.0), ('shutter', 16.30, .8),
       ('whoosh', 20.75, .6), ('crowd', 20.80, .55), ('shutter', 22.80, .7)]
FLASH = [(4.0, .28), (10.83, .15), (16.30, .28), (22.80, .15)]

# textes (debut, fin, texte, taille, y, style pop)
TEXTES = [
    (0.10, 3.95, "$1,000 OF HIS\\NOWN MONEY", 96, 600),
    (4.00, 6.45, "COACH RAC", 190, 1350),
    (8.40, 9.45, "ROBERT ANTHONY CRUZ\\N#15", 78, 1350),
    (10.83, 12.15, "OPPO DOUBLE", 150, 1350),
    (17.00, 20.75, "TIES THE\\NRECORD", 150, 1350),
    (20.80, 22.75, "23 TRICK PLAYS\\NNEW RECORD", 120, 960),
    (22.80, 99, "COACH RAC", 170, 1350),
]


def run(cmd):
    subprocess.run(cmd, check=True)


def rendu_plans():
    fichiers, t = [], 0.0
    for i, (a, b, v, cx0, cx1, z0, z1, eff) in enumerate(SHOTS):
        dur = (b - a) / v
        n = max(1, round(dur * FPS))
        cw = 405  # 720 * 9/16
        xexpr = "max(0,min(1280-%d,(%f+(%f-%f)*t/%f)*1280-%d))" % (cw, cx0, cx1, cx0, max(b - a, .01), cw // 2)
        f = []
        f.append("crop=%d:720:'%s':0" % (cw, xexpr))
        if v < 1:
            f.append("setpts=PTS/%f" % v)
            f.append("minterpolate=fps=%d:mi_mode=mci:mc_mode=aobmc:vsbmc=1" % FPS)
        else:
            f.append("fps=%d" % FPS)
        f.append("scale=1080:1920:flags=lanczos")
        sh = "+sin(on*1.9)*14+cos(on*2.7)*9" if eff == 'shake' else ''
        shy = "+cos(on*2.3)*12" if eff == 'shake' else ''
        f.append("zoompan=z='%f+(%f-%f)*on/%d':x='iw/2-(iw/zoom/2)%s':y='ih/2-(ih/zoom/2)%s':d=1:s=1080x1920:fps=%d"
                 % (z0, z1, z0, n, sh, shy, FPS))
        if eff == 'aura':
            f.append("eq=saturation=0.25:contrast=1.25:brightness=-0.03")
        if eff == 'outro':
            f.append("eq=saturation=0.75:contrast=1.15,vignette=PI/4")
        f.append("unsharp=5:5:0.7")
        f.append("trim=end_frame=%d,setpts=PTS-STARTPTS" % n)
        sortie = os.path.join(TMP, 'p%02d.mp4' % i)
        run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', '%.3f' % a, '-t', '%.3f' % (b - a + 0.3), '-i', SRC,
             '-vf', ','.join(f), '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '16', '-pix_fmt', 'yuv420p', sortie])
        fichiers.append(sortie)
        print('plan %d  %.2f -> %.2f' % (i, t, t + n / FPS)); t += n / FPS
    return fichiers, t


def ass(total):
    l = []
    for a, b, txt, fs, y in TEXTES:
        b = min(b, total)
        pop = "{\\an5\\pos(540,%d)\\fscx135\\fscy135\\t(0,140,\\fscx100\\fscy100)}" % y
        l.append("Dialogue: 0,%s,%s,T,,0,0,0,,{\\fs%d}%s%s" % (ts(a), ts(b), fs, pop, txt))
    return """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: T,Inter Black,100,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,2,0,1,8,5,5,30,30,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(l) + '\n'


def ts(t):
    return '%d:%02d:%02d.%02d' % (t // 3600, t % 3600 // 60, int(t % 60), int(round((t % 1) * 100)) % 100)


def main():
    fichiers, total = rendu_plans()
    liste = os.path.join(TMP, 'liste.txt')
    open(liste, 'w').write(''.join("file '%s'\n" % f for f in fichiers))
    video = os.path.join(TMP, 'video.mp4')
    run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', liste, '-c', 'copy', video])
    fass = os.path.join(TMP, 'textes.ass'); open(fass, 'w').write(ass(total))

    # ---- audio : musique (drop à 4,0 s, raccord à 16,3 s sur un 2e drop) + voix + SFX
    musique = os.path.join(ICI, 'musique.mp3')
    ins = ['-i', video, '-i', musique, '-i', musique]
    fc = ["[1:a]atrim=9.6:25.9,asetpts=PTS-STARTPTS,afade=t=out:st=16.22:d=0.08[m1]",
          "[2:a]atrim=13.6:%.3f,asetpts=PTS-STARTPTS,afade=t=in:d=0.04,adelay=16300:all=1[m2]" % (13.6 + total - 16.3 + 0.5),
          "[m1][m2]amix=inputs=2:normalize=0,aresample=48000,volume=0.55[mus]"]
    k = 3; voix = []
    fin_a = total - (VOIX_FIN[1] - VOIX_FIN[0])
    for (t0, a, b, vol) in VOIX + [(fin_a, VOIX_FIN[0], VOIX_FIN[1], 1.1)]:
        ins += ['-ss', '%.3f' % a, '-t', '%.3f' % (b - a), '-i', SRC]
        fc.append("[%d:a]aresample=48000,volume=%.2f,afade=t=in:d=0.03,afade=t=out:st=%.3f:d=0.05,adelay=%d:all=1[v%d]"
                  % (k, vol, max(0, b - a - 0.05), int(t0 * 1000), k)); voix.append('[v%d]' % k); k += 1
    sfx = []
    for nom, t0, vol in SFX:
        ins += ['-i', os.path.join(ICI, 'sfx', nom + '.mp3')]
        fc.append("[%d:a]aresample=48000,volume=%.2f,adelay=%d:all=1[s%d]" % (k, vol, int(t0 * 1000), k)); sfx.append('[s%d]' % k); k += 1
    fc.append("%samix=inputs=%d:normalize=0[vx]" % (''.join(voix), len(voix)))
    fc.append("[vx]asplit[vx1][vx2]")
    fc.append("[mus][vx2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=300[mduck]")
    fc.append("%samix=inputs=%d:normalize=0,volume=0.7[fx]" % (''.join(sfx), len(sfx)))
    fc.append("[mduck][vx1][fx]amix=inputs=3:normalize=0,atrim=0:%.3f,afade=t=out:st=%.3f:d=0.06,loudnorm=I=-13:TP=-1:LRA=9[aout]"
              % (total, total - 0.06))
    flashs = ','.join("drawbox=x=0:y=0:w=iw:h=ih:color=white@0.85:t=fill:enable='between(t,%.2f,%.2f)'" % (t, t + d / 2) +
                      ",drawbox=x=0:y=0:w=iw:h=ih:color=white@0.4:t=fill:enable='between(t,%.2f,%.2f)'" % (t + d / 2, t + d)
                      for t, d in FLASH)
    fc.append("[0:v]%s,ass='%s'[vout]" % (flashs, fass))
    run(['ffmpeg', '-loglevel', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
         '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
         '-t', '%.3f' % total, '-movflags', '+faststart', OUT])
    print('OK', OUT, '%.2f s' % total)


if __name__ == '__main__':
    main()

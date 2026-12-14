# Tiere DE v1 « Kätzchen » : reprend les plans de la vidéo source (sous-titres d'origine effacés en douceur, pas de noir),
# recalés sur la voix allemande, + sous-titres allemands mot par mot au même endroit. usage : python3 montage.py source.mp4
import json, subprocess, sys
SRC = sys.argv[1]
W, H = 1080, 1920
# (début voix DE, fin voix DE, début dans la source)
SEG = [(0.0, 6.52, 0.0), (6.52, 9.96, 6.5), (9.96, 14.76, 13.0), (14.76, 19.78, 18.2), (19.78, 24.04, 23.2),
       (24.04, 30.44, 27.3), (30.44, 33.36, 41.1), (33.36, 36.76, 46.2), (36.76, 39.75, 52.3)]
# effacement des sous-titres d'origine (coordonnées source 576x1024) : interpolation + flou, bords adoucis
EFF = "delogo=x=100:y=732:w=376:h=72,split[a][b];[b]crop=420:110:78:712,boxblur=14:2,format=yuva420p,geq=lum='p(X,Y)':a='255*min(1,min(min(X,W-X),min(Y,H-Y))/18)'[bl];[a][bl]overlay=78:712"
parts = []
for i, (a, b, s) in enumerate(SEG):
    out = f'_seg{i}.mp4'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(s), '-t', f'{b - a:.3f}', '-i', SRC, '-an',
                    '-filter_complex', f'[0]{EFF},scale={W}:{H}:flags=lanczos,setsar=1,fps=30[v]', '-map', '[v]',
                    '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], check=True)
    parts.append(out)
open('_liste.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', '_liste.txt', '-c', 'copy', '_images.mp4'], check=True)
# sous-titres : un mot à la fois, blanc contour noir, au même endroit que l'original (≈ 75 % de la hauteur)
w = [x for x in json.load(open('mots_horodates.json'))['words'] if x['type'] == 'word']
def ts(t): h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60; return f'{h}:{m:02d}:{s:05.2f}'
ass = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}', '', '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: Mot,Inter,64,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,0,5,40,40,0,1', '', '[Events]',
       'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for k, x in enumerate(w):
    fin = w[k + 1]['start'] if k + 1 < len(w) else x['end'] + 0.15
    txt = x['text'].strip('„“"')
    ass.append(f"Dialogue: 0,{ts(x['start'])},{ts(fin)},Mot,,0,0,0,,{{\\pos(540,1435)}}{txt}")
open('_sous_titres.ass', 'w').write('\n'.join(ass) + '\n')
fin = w[-1]['end'] + 0.1
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', '_images.mp4', '-i', 'voix.mp3', '-filter_complex',
                '[0]ass=_sous_titres.ass[v];[1]loudnorm=I=-14:TP=-1.5:LRA=11[a]', '-map', '[v]', '-map', '[a]', '-t', f'{fin:.2f}',
                '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', 'video_finale.mp4'], check=True)
print('OK', fin)

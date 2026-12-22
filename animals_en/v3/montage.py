# Animals EN v3 « lémurien au soleil » : hook = début de la source (sous-titres effacés mot par mot), puis nos clips EN MIROIR ; sous-titres un peu plus haut.
# + clips ajoutés (sans effacement), recalés sur la voix anglaise ; sous-titres anglais mot par mot au même endroit.
import json, subprocess
W, H = 1080, 1920
# (début voix, fin voix, fichier, début dans le fichier)
SEG = [(0.0, 5.7, 'S', 0.0), (5.7, 8.0, 'clips/canal.mp4', 3.0), (8.0, 11.4, 'clips/m1.mp4', 0.0), (11.4, 16.0, 'clips/fife.mp4', 0.0),
       (16.0, 17.5, 'clips/m1.mp4', 11.0), (17.5, 20.0, 'clips/m3.mp4', 0.0), (20.0, 23.2, 'clips/m2.mp4', 0.0), (23.2, 26.6, 'clips/m3.mp4', 9.0),
       (26.6, 29.8, 'clips/canal.mp4', 12.0), (29.8, 32.9, 'clips/fife.mp4', 12.0), (32.9, 37.5, 'clips/lincoln.mp4', 2.0),
       (37.5, 39.3, 'clips/lincoln.mp4', 16.0), (39.3, 41.75, 'clips/m2.mp4', 9.5)]
# effacement des sous-titres de la source uniquement : un rectangle à la taille de chaque mot, pendant que ce mot est affiché
src_w = [x for x in json.load(open('ref_transcription.json'))['words'] if x['type'] == 'word' and x['start'] < 6.6]
f = []
for k, x in enumerate(src_w):
    a0 = max(0, x['start'] - 0.06); a1 = (src_w[k + 1]['start'] if k + 1 < len(src_w) else x['end'] + 1.0) + 0.06
    lw = int(25 * len(x['text']) + 40); lx = max(1, 360 - lw // 2)
    f.append(f"delogo=x={lx}:y=926:w={min(lw, 717 - lx)}:h=64:enable='between(t,{a0:.2f},{a1:.2f})'")
open('_efface.txt', 'w').write(',\n'.join(f))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', 'source.mp4', '-an', '-filter_complex_script', '_efface.txt',
                '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '_propre.mp4'], check=True)
parts = []
for i, (a, b, fic, s) in enumerate(SEG):
    out = f'_seg{i}.mp4'; src = '_propre.mp4' if fic == 'S' else fic
    vf = ('' if fic == 'S' else 'hflip,') + f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps=30'
    subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', str(s), '-t', f'{b - a:.3f}', '-i', src, '-an', '-vf', vf,
                    '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], check=True)
    parts.append(out)
open('_liste.txt', 'w').write(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', '_liste.txt', '-c', 'copy', '_images.mp4'], check=True)
w = [x for x in json.load(open('mots_horodates.json'))['words'] if x['type'] == 'word']
def ts(t): return f'{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}'
ass = ['[Script Info]', 'ScriptType: v4.00+', f'PlayResX: {W}', f'PlayResY: {H}', '', '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: Mot,Inter,70,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,-1,0,0,100,100,0,0,1,5,0,5,40,40,0,1', '', '[Events]',
       'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for k, x in enumerate(w):
    fin = w[k + 1]['start'] if k + 1 < len(w) else x['end'] + 0.15
    ass.append(f"Dialogue: 0,{ts(x['start'])},{ts(fin)},Mot,,0,0,0,,{{\\pos(540,1330)}}{x['text'].upper().strip('.,!?:;')}")
open('_sous_titres.ass', 'w').write('\n'.join(ass) + '\n')
fin = w[-1]['end'] + 0.1
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', '_images.mp4', '-i', 'voix_complete.flac', '-filter_complex',
                '[0]ass=_sous_titres.ass[v];[1]loudnorm=I=-14:TP=-1.5:LRA=11[a]', '-map', '[v]', '-map', '[a]', '-t', f'{fin:.2f}',
                '-c:v', 'libx264', '-crf', '19', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', 'video_finale.mp4'], check=True)
print('OK', fin)

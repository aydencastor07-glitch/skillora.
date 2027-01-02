"""Mesure du son seul (sans rendu d'image) : montage audio → niveaux « normal » et « téléphone » (passe-haut 500 Hz)."""
import subprocess, montage as M, re
vrai = subprocess.run
def faux(c, **k):
    if '-filter_complex' not in c: return vrai(c, **k)
    i = c.index('-filter_complex'); fc = c[i + 1].split(';')[2:]
    return vrai(c[:4] + ['-f', 'lavfi', '-i', 'color=s=16x16:d=1', '-f', 'lavfi', '-i', 'color=s=16x16:d=1'] + c[8:i] + ['-filter_complex', ';'.join(fc), '-map', '[a]', '-t', '%.2f' % M.FIN, M.P('tmp', 'son.wav')], check=True)
M.subprocess.run = faux; M.mixage(); M.subprocess.run = vrai
def lufs(f, af=''): r = vrai(['ffmpeg', '-hide_banner', '-i', f, '-af', af + 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; return re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1], re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1]
print('normal', lufs(M.P('tmp', 'son.wav')), 'téléphone', lufs(M.P('tmp', 'son.wav'), 'highpass=f=500:p=2,'))

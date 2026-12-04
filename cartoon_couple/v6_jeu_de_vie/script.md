# V6 – « Never buy your girlfriend a PC » (jeu de simulation de vie) – ~40 s
Copie raccourcie de la vidéo de référence (88 s → ~40 s). Narration 1re personne, mots simples + gros mots.
Voix clonée → p1.txt (309 car.) + p2.txt (340 car.). Pas de nom de marque du jeu (« a life-sim game »).
Images : Nano Banana 2.1 1K, réf. DUO (53f42e2a…) + salon (plan 1, job f68e64ba…) ; plans « jeu » réf. maison (plan 4, job 6f981b60…).
Dynamisme : zooms lents alternés + « punch » sur les chutes (porte supprimée, frigo, pipi, échelle, Faucheuse, « Is that me? », œil ouvert).

## Images (4 déc.) — 22 images, toutes dans la sandbox ~/v6/images (01.jpg…22.jpg)
Jobs : 01 f68e64ba · 02 88f6b7d2 · 03 e87f1abe · 04 6f981b60 · 05 93e94c0d · 06 aa541dda · 07 943ff0b9 · 08 c501c317 · 09 ec122a14 · 10 54342b9d · 11 45050d3e (refait : cheveux gris) · 12 a6224a81 · 13 e1894061 · 14 0d6b3509 · 15 bc996655 · 16 24757eff · 17 9b06bed6 · 18 7de63156 · 19 7ce1d708 · 20 9ad88c5c · 21 980fff7e · 22 baa6c3d6

## Montage quand la voix arrive
1. voix_partie1.mp3 + voix_partie2.mp3 → voix_complete.flac (concat), STT ElevenLabs → mots_horodates.json.
2. `python3 prep_plans.py .` (cues.json → plans.json, phrases repérées dans l'ordre).
3. `FONT=…/InterDisplay-Black.otf python3 compose_cartoon.py .` dans la sandbox (outil servi sur /laws/x/cartoon/).

## Rendu (4 déc.)
Vidéo finale (45,2 s, -14,6 LUFS, 25 plans) : https://d2ol7oe51mr4n9.cloudfront.net/user_39MSSSD01xwgIELb5AoUmQYOE1q/0f4d23cd-cbee-472f-b70c-2d38c5e1e5c4.mp4

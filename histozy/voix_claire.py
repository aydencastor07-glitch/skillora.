"""Réglage « voix claire » (demande de l'utilisateur, 29 déc. 2026 : « le son de la voix est trop petit, pas très clair »).
Moins de graves sourds, plus de présence (1,5-5 kHz), niveau plus fort et régulier, bruitages plus bas quand la voix parle.
Dans un montage.py : [voix] = VOIX ; [fx] = FX(entrée fx, clé) ; mélange final = MASTER."""
VOIX = ('highpass=f=85,equalizer=f=170:t=o:w=1.3:g=-3.5,equalizer=f=360:t=o:w=1.1:g=-3.5,equalizer=f=1700:t=o:w=1.2:g=3,equalizer=f=3300:t=o:w=1.2:g=5.5,highshelf=f=8500:g=1.5,'
        'deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-24dB:ratio=3.2:attack=4:release=90:makeup=2.2:knee=5,loudnorm=I=-13:TP=-1.5:LRA=6,aresample=48000')
FX_AVANT = 'equalizer=f=2600:t=o:w=1.8:g=-4'          # laisse la place des consonnes à la voix
FX_CLE = 'sidechaincompress=threshold=0.022:ratio=8:attack=5:release=240,volume=0.55'
MASTER = 'loudnorm=I=-12:TP=-1.5:LRA=7,aresample=48000,volume=1.2dB,alimiter=limit=0.79:level=disabled:attack=3:release=60'

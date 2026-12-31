#!/bin/bash
# bash verif.sh out/x.mp4 planche.jpg : durée, format, volume, noir / image figée, planche de la vidéo finie
f=$1; echo "== $f"; ffprobe -v error -show_entries stream=codec_type,width,height,duration -show_entries format=duration,size -of csv=p=0 "$f" | tr '\n' ' '; echo
ffmpeg -hide_banner -nostats -threads 2 -i "$f" -vf "scale=270:-2,blackdetect=d=0.15:pix_th=0.05,freezedetect=n=0.0005:d=0.7" -af ebur128=peak=true -f null - 2>&1 | grep -E "black_start|freeze_start|freeze_dur|I:  |Peak:" | tail -12
ffmpeg -v error -y -threads 2 -i "$f" -vf "fps=1,scale=200:-2,tile=15x4" -frames:v 1 -q:v 3 "$2"

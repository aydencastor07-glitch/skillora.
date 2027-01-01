#!/bin/bash
# vignettes.sh sortie colonnes largeur nom:fraction… : images d'essai (deux moteurs en parallèle)
cd "$(dirname "$0")"; out=$1; col=$2; l=$3; shift 3; T=$(python3 assemble.py "$@"); cd ../moteur
A=$(echo $T | tr , '\n' | awk 'NR%2==1' | paste -sd,); B=$(echo $T | tr , '\n' | awk 'NR%2==0' | paste -sd,)
PREVIEW=$A LOG=1 node render.js ayala.html ../v14_ayala/tmp/v.mp4 2>&1 | grep -v "Driver\|^$" | sort | uniq -c | head -8 &
[ -n "$B" ] && PREVIEW=$B node render.js ayala.html ../v14_ayala/tmp/v.mp4 2>&1 | tail -2
wait; python3 ../v14_ayala/planche.py ../v14_ayala/tmp/v $col $l $T ../v14_ayala/tmp/$out

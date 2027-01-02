#!/bin/bash
# rendu par morceaux (2 processus au plus) : rendre.sh début fin (numéros d'image), morceaux de 87 images (2,9 s)
cd "$(dirname "$0")"; V=$PWD; cd ../../truecrime/moteur
for ((i=$1; i<$2; i+=87)); do n=$(( $2-i < 87 ? $2-i : 87 )); f=$V/tmp/m/$(printf %04d $i).mp4; [ -f $f ] && continue
START=$(python3 -c "print($i/30)") node render.js etouffement.html $f.part.mp4 $(python3 -c "print($n/30)") 30 2>&1 | grep -v "GL Driver" | tail -2; mv $f.part.mp4 $f; date +"%T $i"; done

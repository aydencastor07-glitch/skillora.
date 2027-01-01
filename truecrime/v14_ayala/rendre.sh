#!/bin/bash
# rendre.sh nom… : rend les plans un par un (tmp/p/nom.mp4). Deux processus au plus en même temps.
cd "$(dirname "$0")"; V=$PWD; mkdir -p tmp/p; cd ../moteur
for p in "$@"; do f=$V/tmp/p/$p.mp4; [ -f $f ] && continue; read a d < <(python3 -c "
import json
P={n:(a,d) for n,a,d in json.load(open('ayala_plans.json'))}; print(round(P['$p'][0]*30)/30, round(P['$p'][1]*30)/30)")
START=$a node render.js ayala.html $f.part.mp4 $d 30 2>&1 | grep -v "GL Driver" | tail -2; mv $f.part.mp4 $f; date +"%T $p"; done

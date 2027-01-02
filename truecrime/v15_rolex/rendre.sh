#!/bin/bash
# rendre.sh nom… : rend les plans un par un (tmp/p/nom.mp4). Deux processus au plus en même temps.
cd "$(dirname "$0")"; V=$PWD; mkdir -p tmp/p; cd ../moteur
for p in "$@"; do f=$V/tmp/p/$p.mp4; [ -f $f ] && continue; read a d l < <(python3 -c "
import json
P={n:(a,d,l) for n,a,d,l in json.load(open('rolex_plans.json'))}; a,d,l=P['$p']; print(round(a*30)/30, round(d*30)/30, l)")
QUERY="s=$l" START=$a node render.js rolex.html $f.part.mp4 $d 30 2>&1 | grep -v "GL Driver" | tail -2; mv $f.part.mp4 $f; date +"%T $p"; done

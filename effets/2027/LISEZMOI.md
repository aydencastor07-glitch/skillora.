# Enseigne LED « 2027 » posée à l'horizon dans une vraie vidéo de nuit
Ordre : images extraites dans `f/`, puis `suivi.py` (mouvement image à image) → `raffine.py 1450 r1450.npy` (sans dérive) → `direct.py` / `direct2.py` (calage sur les lumières lointaines) → `lisse.py` → `enseigne.py` (dessin LED + crête de colline devant) → `rendu.py video`.
Les images 566 à 573 ont été recalées à la main (saut du suivi). Son d'origine copié sans changement.

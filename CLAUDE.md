# Règles de l'utilisateur pour les vidéos (à respecter TOUJOURS)

## Voix off : découpage du script
- **Le compte allemand MONÉTISÉ** (explications techniques : téléphones, machines, fours, pneus, ampoules… dossier `tiktok_de/v*_…`, moteurs `explain_*.py`) **et le nouveau compte américain qui le copie** (dossier `tiktok_us/`, même voix clonée) :
  voix copiée qui demande un abonnement → chaque partie fait **500 caractères MAXIMUM**. Au-delà, couper en plusieurs parties (ex. 400 + 100).
- **Tous les autres comptes** (compte philosophie allemand « Gesetz », compte américain `en_explained/`, compte allemand animation 3D couple `anim3d/` (voix ElevenLabs normale, pas clonée), etc.) :
  **le script en UNE SEULE partie**, à copier-coller tel quel. Ne jamais le découper.

## Écran
- Jamais de texte dans les **bandes noires** (haut / bas) de la vidéo : tout texte reste dans la partie centrale, là où sont les images et les textes habituels.
  (Gesetz 13 : « Das Buch: Link in Bio » écrit dans la bande noire → 10 vues.)
- Dire « Der Link ist in der Bio » dans la voix est OK.
- Fin des vidéos (Gesetz / Law / toutes) : la vidéo s'arrête NET juste après le dernier mot (« … Bio. »), sans 1-2 s de plus (sinon les gens scrollent avant la fin → mauvais signal). Dans gesetz.py : `"tail": 0.1`.

## Scripts
- Ne jamais changer un script déjà donné sans le dire clairement.
- Citations : uniquement de vraies citations, introduites par « X sagte: ».
- Quand l'utilisateur demande le script en français d'abord : donner le français, puis l'allemand seulement après validation.
- Dès que la voix off est finie (script déjà validé) : lancer directement les animations et le montage, sans redemander de validation, à chaque fois (demande de l'utilisateur, 30 déc.).
- Pour le livre : dire « ce livre / dieses Buch », jamais « mon livre ».

## Temu (code alq393258)
- Le code, les titres, le $0 et le logo Temu sont toujours posés par Claude, jamais générés dans les images IA.

- Carrousels / vidéos Temu : le bloc du code (« Search code … for Gifts at 0€/$0 in TEMU app ») doit rester bien lisible MAIS changer de place d'une image à l'autre (haut, milieu, bas — pas toujours en bas), avec des styles de bloc différents. La carte finale du code ne doit pas toujours être la dernière ni toujours la même : la mettre parfois en 1er, au milieu ou à la fin, avec un dessin et une hauteur différents (outil `temu/tools/posterv7.py`).

## Sons (compte philosophie)
- Bibliothèque des sons fournis : `tiktok_de/sons/` (voir LISEZMOI.md). Les réutiliser et en changer d'une vidéo à l'autre ; si l'utilisateur envoie un son pour une vidéo, l'utiliser et l'ajouter à la bibliothèque.

## Prompts d'images IA (Temu et autres) : réalisme + Google Flow
- Doit avoir l'air d'une vraie photo de téléphone, PAS d'une image IA : **arrière-plan net (pas de flou, pas de bokeh)**, maison ordinaire et un peu en désordre (pas une déco de magazine), visages normaux (pores, petits boutons, peau irrégulière, pas lisse), lumière plate du quotidien, cadrage un peu de travers, pas de look « cinéma ».
- VARIER à chaque fois (demande de l'utilisateur) : pas toujours « un homme puis des femmes ». Mélanger hommes, femmes, couples, familles, personnes âgées, amis, enfants (scènes de famille), animaux ; varier les angles (selfie miroir, vue du dessus, POV, mains seules). Les montages aussi : copier les styles approuvés mais changer mises en page, ordre, couleurs, titres.
- Doit passer les règles de Google Flow : enfants seulement dans des scènes de famille (prévoir une variante adulte si Flow refuse), tout le monde toujours habillé (pas de serviette / douche / épaules nues), pas de vraies marques ni logos (préciser « no brand logos on the shoes / clothes »), pas de célébrités, pas de mots violents ou médicaux forts.
- Bloc de fin à utiliser : voir `temu/prompt_realiste.md`. NE PLUS ajouter « Vertical 9:16. No text, no letters, no numbers, no logos, no brand names, no watermark. » à la fin des prompts (demande de l'utilisateur).

## Vidéos horreur 3D (retour sur « Ich bin's. Mach auf. »)
- Sous-titres SANS fond noir derrière le texte.
- Les cartes de choix « 1 / 2 » ne doivent pas ressembler au style générique des vidéos faites par IA. NOUVEAU (partie 5) : ne plus changer de style à chaque fois → garder le style de texte de la PARTIE 3 (chiffres écrits au doigt dans la buée, `horreur/tools/compose_papa6.py`), c'est la vidéo qui a eu le plus de commentaires.
- Sous-titres mot par mot classiques : blanc, mot prononcé en jaune.
- Téléphone : il ne colle pas à l'oreille (petit espace, la main le tient et il bouge) ; on voit la main le monter de la main à l'oreille et le redescendre. Les objets restent à leur place.
- Caméra qui bouge : tourne autour, passe devant / derrière, vue d'en haut, vue de côté.
- Musique : si l'utilisateur envoie un son, l'utiliser (le prolonger en boucle calée sur le temps si trop court) et suivre son rythme.
- Toujours bien montrer le personnage quand la voix parle de lui (pas de plan où on devrait le voir mais où il est caché).

## Vidéos cartoon homme/femme (compte couple)
- NE JAMAIS ajouter de musique ou de son de fond sans que l'utilisateur le demande.
- Ne jamais couper la voix mot par mot (fins de mots coupées) : si trop longue, accélérer en bloc ou demander.
- Le script commence par « Your girlfriend… ».

## Vidéos ZetaStory (Roblox)
- La musique de fond doit bien s'entendre (retour : « on n'entend presque pas »). Ne jamais baisser la musique avec un simple volume fixe : `roblox_zetastory/tools/compose_zeta.py` règle la musique à un niveau fixe (`MUS_LUFS`, -21 LUFS par défaut, voix ≈ -14). Avant de livrer, vérifier le niveau de la musique dans la vidéo finale.

## Compte allemand animation 3D couple (`anim3d/`) : ce qui marche
- V5 « Camping » (hook de V1 « Traum » + nouveau corps, ~40 s, décor qui change, personnages qui bougent tout le temps, rêve, pluie) : >1500 vues en une nuit, commentaires, partages, sauvegardes. → GARDER CE STYLE.
- Flops : V2 « Story » et V3 « Raum » (≈1 min+, sujets pas assez captivants, 4 % de rétention).
- Règles : ≈35-40 s, accroche immédiate (situation absurde « toi » + lui), conflit drôle et exagéré, rebondissement à la fin ; plans courts (≈1,5 s), caméra qui bouge, décors variés ; voix Emily (eleven_v4, voice_id I592VybgtSQDGgm2P1db) via le connecteur ElevenLabs, répliques de l'homme rendues un peu graves (rubberband pitch 0.8).

## Vidéos virales (toutes les vidéos sauf cartes de codes Temu)
- Lire et appliquer `GUIDE_VIRAL.md` avant chaque script et chaque montage : ne jamais montrer/dire le résultat avant la fin, accroche = question, relance toutes les ~10 s, paiement à la fin, > 60 s si l'objectif est le Creator Rewards TikTok.

## Clips (clipping de vlogs / sport, dossier `clipping/`) — retour utilisateur
- Texte à l'écran : JAMAIS sur le visage du personnage ; il disparaît au bout de 3 secondes maximum.
- Sous-titres professionnels : une seule ligne, taille modeste, sur le torse (pas de gros texte qui prend l'écran).
- Le personnage principal doit rester bien visible : ne pas remplacer toute la vidéo par des animations.
- Beaucoup d'animations stylées FUSIONNÉES avec la vraie vidéo : balle 3D qui part de la vraie balle, caméra qui la suit, vitesse affichée, ralentis, objets 3D derrière / devant lui, animations qui illustrent ce qu'il dit pendant qu'il parle. Moteur : `clipping/ep2/moteur.py`.
- Beast Games / MrBeast (demande du 31 déc.) : ouvrir sur MrBeast (très connu) qui explique le défi, puis montrer l'action du défi ; durées variées (20, 30, 40, 50 s) ; uniquement des moments à potentiel viral. Règles de la campagne : `clipping/ep7/PUBLICATION.md`.
- Clips de 20 s minimum (≈ 30 s), 5 par vidéo, moments à fort potentiel viral. Chiffres absents de la source (vitesse, hauteur) = toujours marqués « EST. ».

## Vidéos recréées à partir d'une vidéo TikTok (true crime et autres) : pas de flou
- Si la vidéo originale ne floute pas le visage du personnage, NE PAS le flouter non plus (retour sur la vidéo Pead : visage flouté sans demander). Les vidéos choisies par l'utilisateur ont déjà fait des millions de vues.
- Ne jamais ajouter une autre retouche de ce genre (cacher, assombrir, censurer) sans demander AVANT le montage.

## Vidéos true crime « criminals » : hook demandé par l'utilisateur (v7 Boone)
- Hook = vraie vidéo + vraies voix en MIROIR. Quand elles finissent de parler : couper le son, repasser une partie de la même vidéo avec un indicateur (cercle rouge, flèche, zoom) pendant que la voix off dit « Tu vois cette… ? », puis les animations 3D et la présentation des personnes (« This is him… And her? »).
- Durée : 1:00 à 1:04 maximum.
- Retour après publication de la v7 (Boone) : il manquait le niveau d'animation et de personnages du compte Histozy. Si la vidéo ne marche pas, passer les prochaines « criminals » au niveau Histozy (personnages, gestes, décors, bouches).
- Retour du 28 déc. (compte criminals) : dernière vidéo ≈ 4 000 vues, des commentaires et des sauvegardes → garder un sujet qui divise (coupable ou non ?, la police a-t-elle eu raison ?). La vidéo à refaire est choisie par l'utilisateur.

- Extrait réel du hook : retirer les pauses / images figées ajoutées par la vidéo d'origine, l'action s'enchaîne sans arrêt. Voix off avec des mots bruts, forts (mais vrais).
- Après le hook, entrer BRUT dans l'histoire : « Lui, c'est [prénom] », puis direct ce qui s'est passé et pourquoi. Pas d'âge, de ville, de « ce jour-là la police reçoit un appel ». Phrases très courtes, mots de tous les jours, compris par tout le monde. Pas de détail sorti de nulle part.
- Personnages « criminals » : réalisme au moins au niveau Histozy (vraie peau, vrais cheveux, uniformes détaillés) ; chaque plan doit capter l'attention (caméra qui bouge, gros plans, vision du personnage, objets, mots-clés animés) et avoir une belle image.
- Cri / pleurs : voix ElevenLabs v4 pleine d'émotion, son de caméra (pas propre comme une voix off). Si la phrase n'est pas un vrai enregistrement, écrire « AI-GENERATED VOICE » à l'écran pendant la phrase (accord de l'utilisateur).
- Voix off « criminals » (retour du 29 déc. : v8 Aileen > 30 000 vues, voix aimée ; v9 spray ≈ 1 000 vues, voix jugée bizarre avec de longues pauses). Même voix ElevenLabs dans les deux, mais jeu différent. → TOUJOURS le réglage de la v8 : UNE seule consigne au début (« [serious, gripping true crime narrator, speaking directly to the viewer, brisk and tense] »), 2 prises puis choisir ; JAMAIS plusieurs consignes d'émotion ([intense], [curious]…), pas de mots en MAJUSCULES, pas d'accélération. Repères : ≈ 170 mots/min (v9 : 211), hauteur ≈ 120 Hz stable (v9 : 148, phrases de 88 à 254 Hz), 0,29 s entre les phrases et ≈ 0,42 s entre les parties. Le narrateur ne disparaît pas plus de 2-3 s d'affilée (v9 : cri de 5,4 s + 3 s). Contrôler ces chiffres avant de livrer.

## Compte Histozy (UK, dossier `histozy/`)
- Vidéo 1 « Le cœur » validée (« franchement, c'était du lourd ») → GARDER CE NIVEAU d'animation, ce style et cette méthode pour toutes les prochaines (`histozy/v1_coeur/`, `truecrime/moteur/coeur.html`).
- Histoires racontées à la 1re personne, animation 3D réaliste, 40 s maximum, voix britannique, script en UNE seule partie.
- À partir de la vidéo 2 : histoires ORIGINALES écrites par nous (pas de vidéo de référence), captivantes dès la 1re seconde, 40 s maximum.
- Quand on part d'une histoire qui a déjà marché : garder l'accroche, raccourcir et rendre le corps plus captivant ; copier le style d'animation et l'ambiance, mais avec NOS personnages et NOS vêtements.
- Les répliques des personnages sont dites par LE PERSONNAGE (sa propre voix, bouche synchronisée mot par mot : `truecrime/moteur/levres.js` + `histozy/v1_coeur/voix_montage.py`) ; quand le narrateur parle, les bouches restent calmes.
- À moto : casque intégral à visière noire (visage caché). Il l'enlève à l'écran quand il descend, et ne le porte plus à pied.
- Réalisme des décors et objets poussé au maximum (ciel, sols, arbres = vraies photos CC0 dans `truecrime/moteur/img/hz/`), animation très soignée.
- Retour du 28 déc. : dernière histoire = plus de 13 000 vues en moins de 24 h → le STYLE marche, le garder. Mais presque aucun commentaire car l'histoire n'était pas assez claire. → Prochaines histoires : on comprend qui fait quoi et POURQUOI dès la 1re écoute (la fin explique la raison), peu de personnages, et un choix ou un doute qui pousse à commenter.
- Retour du 29 déc. (v5 pompier) : premier casque « très mal fait », uniforme « ne ressemble pas du tout à un uniforme de pompier ». → Pour tout uniforme, casque, véhicule ou objet de métier : chercher d'abord de VRAIES photos (l'API Pexels marche ici), copier formes, matières et détails, comparer côte à côte AVANT de faire les plans. Tenue de pompier validable : `truecrime/moteur/pompier_tenue.js` ; flammes réalistes : `truecrime/moteur/berceau_decor.js`.
- Retour du 29 déc. : « Le remplaçant » (examen, mot sous la porte) = plus de 25 000 vues → recopier cette formule dans d'autres situations à l'école.
- Retour du 30 déc. : « La cantine » (v6) = plus de 33 000 vues, encore mieux → le style ÉCOLE est la formule du compte, continuer (prochaine : v7 « L'alarme »).
- Retour du 31 déc. sur les VOIX DES PERSONNAGES (policiers, directeur, hommes…) : jamais de voix bizarre (trop grave, déformée, robotique, caricaturale). Voix d'acteur naturelle, adaptée à l'âge et au métier, avec de vraies EXPRESSIONS (ferme, gêné, voix qui se brise…). Écouter / contrôler plusieurs prises avant de choisir.
- Retour du 29 déc. sur le SON : la voix est bonne mais trop faible et pas claire. → Toujours utiliser le réglage `histozy/voix_claire.py` (moins de graves, plus de présence 1,5-5 kHz, voix plus forte, bruitages plus bas) et mesurer comme sur un téléphone (passe-haut 500 Hz : ≈ -15,5 LUFS, avant -18,4).

- **NOUVEAU (1er janv. 2027) : le compte Histozy (+ 40 000 abonnés, > 100 000 vues depuis la relance) est de nouveau ACCEPTÉ dans le programme de rémunération TikTok. → Toutes les prochaines vidéos Histozy durent PLUS D'UNE MINUTE (viser 1:04 à 1:08, jamais moins de 1:02), cela remplace la règle des 40 s.** Même style école (dernière vidéo : plus de 24 000 vues et ça continue). Histoires toujours originales. Prévoir 2 retournements pour tenir la minute.

- Retour du 1er janv. (v9 « Le bus ») : quand un personnage tient, tire ou porte quelqu'un, ses mains doivent VRAIMENT toucher le corps (« sa main ne touche pratiquement pas… tout détail compte »). → Calculer la prise sur la vraie surface du vêtement (`surface()` et `traine()` dans `truecrime/moteur/bus.html`), vérifier en gros plan chaque contact (mains, objets, sol) avant le rendu final.

- **Retour du 1er janv. (soir) sur la v9 « Le bus » : « très mauvais »** — personnages robotiques et sans vie, marche « catastrophe », voitures pas assez réalistes, doigts qui traversent le téléphone, pas dynamique. À partir de la v10 :
  - **Le moins de coupures possible** : la vidéo copiée (« human heart ») a ≈ 10 plans en 77 s, la v9 en avait ≈ 60 en 69 s. Viser 8 à 12 longs plans ; la caméra vole, tourne et s'approche du visage SANS couper (flou de mouvement pour passer d'un lieu à l'autre).
  - Marche et gestes : vraie capture de mouvement (CMU) pour TOUT le corps, bras compris, avec départs, arrêts et demi-tours ; pieds qui ne glissent pas ; personne ne reste figé (regard, sourcils, respiration, poids du corps, mains).
  - Objets tenus (téléphone, etc.) : vérifier en gros plan qu'aucun doigt ne traverse l'objet.
  - Voitures : copier de vraies photos, comparer côte à côte avant les plans.
  - Voix : le réglage `VOIX` déformait la voix (aigus trop forts, voix écrasée) → utiliser `VOIX_DOUCE` dans `histozy/voix_claire.py`. Voix de référence : plus grave (≈ 122-131 Hz), débit ≈ 240 mots/min, presque aucune pause.
  - Références reçues le 2 janv. (file à la cantine 34 s / 0 coupure, remise des diplômes 34 s / 3 coupures, « papa loué » 112 s / 2 coupures) → à copier : caméra PRÈS des visages (buste, légèrement d'en bas), passage d'un lieu à l'autre par balayage rapide flou sans couper ; un geste clair par phrase (montrer du doigt, baisser la tête, se retourner) ; visages très expressifs (sourcils, bouche, regard), cheveux qui bougent ; image claire et colorée ; objets lisibles en gros plan (horloge, liste, écran) ; sous-titres blancs de 1 à 3 mots, sans fond.

- Retour du 2 janv. : nouvelle animation (longs plans, vrais mouvements d'acteurs) « franchement pas mal » → GARDER ce style. Sujet du téléphone du directeur refusé (« j'aime pas le sujet »). L'accroche doit être CLAIRE : on comprend la situation dès la 1re phrase. Exemple validé : v10 « Le plafond » (`histozy/v10_plafond/`).

## Nouveau compte « corps humain / survie » (demande du 1er janv. 2027)
- Fusion de deux vidéos données par l'utilisateur : rendu beau, lumineux et TRÈS dynamique de la vidéo 1 (« wooden leg » : un problème → une solution → un nouveau problème, tout se transforme à l'écran, le personnage ne s'arrête jamais, 9 coupes en 55 s, 185 mots/min) + sujets et effets de la vidéo 2 (« nosebleed » : « If you…, don't… », corps transparent, organes, étiquettes ✗ / ✓, étapes numérotées, chrono, 41 coupes en 73 s, 172 mots/min, phrase de fin qui retourne le début).
- Langue : anglais UK (999, A&E). Durée : 40 s MAXIMUM tant que le compte est nouveau (demande du 1er janv.). Script en français d'abord, puis anglais après validation.
- La vidéo 2 n'est pas assez dynamique pour l'utilisateur → toujours pousser le mouvement.
- Faits médicaux toujours vérifiés (sources sérieuses) avant le script ; pas de sang qui gicle ni de plaie ouverte (corps transparent à la place).

## Effets sonores (TOUTES les vidéos)
- Toujours générer les bruitages avec ElevenLabs. Ne plus jamais utiliser de bruitages fabriqués maison.

## Proposer des idées d'histoires (demande du 30 déc.)
- Donner seulement des idées COURTES : l'accroche + la fin (1-2 lignes chacune). Pas de script complet avant que l'utilisateur ait choisi un numéro.
- Histozy école : l'accroche commence par « J'étais… », et l'histoire concerne TOUTE la classe ou TOUTE l'école (pas seulement le héros).

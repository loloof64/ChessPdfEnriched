# 2 janv. 2027 : À REPRENDRE - coups rouges d’Analyse de parties (lot 1)
- TourContreTour : 0 illégal, installé dans la bibliothèque. Pas de passe complète depuis ses nouvelles règles (à faire avant une prochaine régénération, demander).
- Laurent a demandé de consigner le reste pour plus tard. Illégaux bibliothèque -> code actuel (essai, non installé) : Set2/1 4->0 (installable), Set2/4 24->14, Set2/6 12->11, Set1/3 19->18 ; inchangés : Set2/7 16, Set2/3 9, Set1/10 8, Set1/6 7, Set1/5 4, Set1/4 3, Set1/11 1.
- Variantes imbriquées sur 4-5 niveaux : commencer par Set2/7 p6. Set1/3 avait été validé par Laurent malgré ses illégaux : à élucider.
- Set2/7 p6 examinée : 15 des 16 rouges viennent du PDF abîmé (zone blanche en bas de la 1re colonne : « ] 29...Tg8 » et « 30.Tf2 » effacés), pas de l'imbrication ; avec le texte rétabli à la main, 0 illégal. Le 16e (liste « (15...Cxcd7, 24.Tg2, 27.Rf2) » jouée comme variante) est corrigé dans `moves.py` (pas de passe complète, livre non régénéré). Avant de toucher l'analyse sur les autres livres, regarder l'image de la page.
- Set2/4 : 14 -> 0 rouges au test (diagrammes tous concordants). 4 causes corrigées dans `moves.py` (« cxd4FM » collé, « Voir commentaires sous variante 12...Fd7 » joué, « ] » ignoré après une « ( » jamais fermée, « ] » perdu). Comparaison texte seul sur 863 pages en cache : 10 mieux, 0 pire. Puis commité (2ed1dc4) et installé dans la bibliothèque.
- Set2/3 : 9 -> 0 au test. Causes : paragraphe ouvrant sur un coup classé « vision_footnote » et jeté (aussi dans Set1/5 p4, Set1/7 p2, Set1/10 p2, Set2/2 p3 : réessayés, Set1/10 8 -> 2, Set1/5 4 -> 3 (les deux installés, commit ae75a45), Set1/7 et Set2/2 inchangés), « 0-0-0FM » lu petit roque, « 0- 0- 0-1 » lu comme un coup.
- Set1/5 : 3 -> 1 au test (reste « 3....Fg5 » dans l'encadré, erreur du livre) ; Set1/10 : 2 -> 0. Causes : « axf3 » lu pour gxf3, coup noir isolé avant un commentaire citant « 15...De7 », « Tc11? » pour « Tc1!? », « que 21. Ca5 par exemple ». Installés et commités. Position critique 1 reconvertie : identique. Lecteur : page mémorisée par livre.

# 1 janv. 2027 : bibliothèque déplacée
- Les 119 livres de Fabrice sont dans `~/Documents/Echecs/chessbooks/De_Fabrice/` (même arborescence) ; `regen_all.sh` y écrit.
- Vérifications d’après la 0.3.0 terminées ; passe de contrôle `out_full18` sans recul, 11 livres améliorés et régénérés.

# 31 déc. 2026 (nuit) : bibliothèque régénérée (119 livres)
- Les 2 échecs (Championnat du monde 2024, 1 et 2) : PaddleOCR gardait la mémoire GPU ; libérée par `Ocr.release()` (2 min par livre). Les 2 livres sont régénérés.
- Vérifications remises à plus tard par Laurent : Top 12 p2 d4 (dame b6), AnalyseParties Set1 3/7/8/9, Matériel différencié, livres 07-10.

# 31 déc. 2026 (fin) : temps de réflexion imprimés après les coups (Top 12 féminin 2025)
- `moves._blank_clock` efface ces temps (souvent collés au coup par l'OCR). Test sur le livre : 345 coups, 0 illégal (252 / 8 avant). Pas de passe complète depuis (dans out_full17, seules des pages de Top 12 sont concernées).
- Diagrammes restant faux au test : p2 d4 (dame b6 absente, déjà sans ce changement ; le livre livré l'a), p8 d4 (fou au lieu du pion b7).
- Le livre livré a des erreurs que la régénération corrige : p2 d6 (dame au lieu du cavalier d1), p8 d4 (pion h7 en trop, pion au lieu de la tour e3).
- Release 0.3.0 publiée. Ensuite : demander la permission puis régénérer les livres livrés (~4-5 h) ; revérifier après coup Top 12 p2 d4 (dame b6) et p8 d4 (pion b7), puis les livres 07-10.

# À FAIRE à la prochaine conversation (31 déc. 2026, fin de session)

1. Laurent corrige à la main, dans le lecteur, le livre « Top 12 féminin 2025 » (dame noire b6 : pages 2 d4, 7 d1, 8 d3) et m'envoie un rapport. Il l'a fait sur le livre actuel de la bibliothèque (`corrections.json` est conservé à la régénération).
2. Je regarde son rapport (aussi les coups de la page 7, qui partent de la lecture fausse) et j'apporte les corrections de code éventuelles.
3. Ensuite, demander la permission puis régénérer TOUS les livres livrés (~4-5 h) avec le code commité (874f2f8), et refaire contrôler les livres 07-10 par Laurent, puis les autres livres par lots de 10.
4. Décidé par Laurent : PAS de réentraînement du modèle sans bénéfice réel mesuré.
5. Vocabulaire : dire « test sur un livre » pour un essai dans un dossier temporaire, et « génération » seulement pour les livres livrés.

# 31 déc. 2026 (nuit) : passe complète faite sur les corrections des livres 07-10

Passe `out_full17` (98 livres, 117 min). Les 6 erreurs des livres 07-10 sont corrigées, et la plupart des autres livres s'améliorent (beaucoup de pages passent à 0 coup illégal). Une régression trouvée et corrigée : « Top 12 féminin 2025 » p8 et p10, causée par la coupure sur les sauts de numéros (un numéro collé à un numéro de page, « 36027... »). Les numéros de 150 et plus sont maintenant ignorés. Reste connu, dans « Top 12 féminin 2025 » : la même position (dame noire sur b6, case hachurée) est lue SANS la dame par le modèle aux pages 7 (d1), 8 (d3) et 2 (d4). Cause : le modèle fine-tuné rate cette dame ; la partie de la page 7 part de cette lecture fausse, donc la position sans dame entre dans `known` et les autres diagrammes s'y accrochent. Une règle « une dame manquante par rapport à une position de partie » a été essayée puis retirée : elle ne sert à rien tant que la position fausse est déjà dans `known`. Pistes : réentraîner avec des dames sur cases hachurées, ou correction manuelle. Total illégaux : 30 (full16) -> 41 avant correction, les 11 de plus viennent de ce livre p8/p10 surtout. À refaire : régénérer les livres livrés (~4-5 h, demander d'abord), refaire contrôler 07-10.

# 31 déc. 2026 (soir) : 6 erreurs des livres 07-10 corrigées dans le code, NON contrôlées par une passe complète
**REPRENDRE ICI** : retours de Laurent sur 07-10 (07 p5 dame noire g8 absente du diagramme ; 08 p10 « 2 dames » ; 09 p4 et p5 un coup illégal ; 10 p5 et p9) : tous corrigés à la racine, les 4 livres régénérés dans un dossier de travail (scratchpad, temporaire) : 0 illégal (330/216/339/540 coups). Les .chessbook livrés ne sont PAS mis à jour.
- `moves.py` : « sinon Dd5+ » = menace, pas un coup ; `future()` s'arrête à un saut de numérotation (>3 coups en avant : autre exercice, sinon une lecture décalée d'un autre diagramme gagnait) ; « 1. Cg5 qui… » isolé en milieu de partie = remarque ; réponse noire en début de phrase : les coups cités dans le commentaire ne comptent plus avant le prochain numéro.
- `wordboxes.fill_letters` (appelé après `fill_replies`) : le 2e OCR lit le coup avec UNE lettre de plus (« Td1 » -> « Tdg1 », « Cf5 » -> « Cfh5 ») : repris.
- Autotests (moves, wordboxes, make_chessbook_cli --check) OK.
- À FAIRE (demander à Laurent d'abord) : passe complète `work/frame/regress.py work/frame/out_full17 work/fenify-ft.pt` (~2 h, CUDA_LAUNCH_BLOCKING=1, stdout seul redirigé), la comparer à full16 (surtout pages en recul), puis régénérer les livres livrés (~4-5 h, demander) et faire revérifier 07-10 par Laurent. Ensuite les livres restants par tranches de 10.

---

# 31 déc. 2026 : passe complète full16 faite et commitée (ececde7) ; 4 nouveaux livres générés
**REPRENDRE ICI** : les livres 07 à 10 (Strategie/AttaqueRoi/Methodes/Tome1) sont générés dans ~/Documents/Echecs/chessbooks/... (07 : 329 coups/1 illégal ; 08 : 212/1 ; 09 : 338/2 ; 10 : 517/6), PAS encore vérifiés. Laurent les regarde (livre 7 d'abord) et signale coups rouges / manquants / diagrammes faux, dans une nouvelle discussion. Ensuite : régénération complète des 112 livres (demander d'abord, ~4-5 h), puis les livres restants par tranches de 10. Passe full16 : 94 livres, 0 plantage final (Championnat_monde_2024_2 relancé seul, plantage mémoire GPU passager), 76 illégaux.

---

# 15 déc. 2026 (fin) : passe terminée, 2 correctifs NON commités, nouvelle passe complète à faire la prochaine fois
**REPRENDRE ICI** : la passe full15 (94 livres, 0 plantage, `work/frame/regress_full15.txt`, sortie `out_full15`) est finie. 3 pages en recul examinées : PC5 p5 (pion b7 lu fou : `base_kinds` refuse maintenant un type dépassant le jeu de départ, `make_chessbook_cli.py`, test dans --check) ; Tour matériel différencié p8 (« 7.Rxg4+- » plus reconnu comme coup déjà joué : comparaisons `raw.rstrip("!?+#")` dans `moves.py`) ; Tour matériel p6 : fausse réparation « Rb1 » disparue, pas une vraie régression.
Corrigés et vérifiés sur ces pages seulement. Convenu avec Laurent : **relancer une passe complète la prochaine fois** (lui demander ; ~2 h, `work/frame/regress.py work/frame/out_full16 work/fenify-ft.pt`, CUDA_LAUNCH_BLOCKING=1, rien d'autre sur le GPU), comparer à full15, vérifier à l'œil les diagrammes changés, puis commit sans tag (ce fichier, make_chessbook_cli.py, moves.py), régénération (demander), puis les 4 nouveaux livres 07-10.

---

# 15 déc. 2026 : passe complète INTERROMPUE à Laurent's demande (59 livres faits)
**REPRENDRE ICI** : passe `regress.py` arrêtée volontairement au livre 60/94 (calcul_variantes_3, fichier partiel supprimé). 59 livres faits, 0 plantage, ~226 min (Championnat_monde_2024_1 et _2 : ~20 min chacun). Sortie : `work/frame/out_full15`, résultats `work/frame/regress_full15.txt` (pas encore analysés/comparés).
Reprise (seulement les livres restants, 38 noms dans `work/frame/resume_full15.txt`, séquentiel, rien d'autre sur le GPU) :
`cd pipeline && CUDA_LAUNCH_BLOCKING=1 .venv/bin/python work/frame/regress.py work/frame/out_full15 work/fenify-ft.pt $(cat work/frame/resume_full15.txt) >> work/frame/regress_full15.txt` (stdout seulement redirigé : la progression [i/n] reste à l'écran).
Ensuite : lire regress_full15.txt, vérifier à l'œil les diagrammes/pages changés, commit sans tag, régénération (demander d'abord), puis les 4 nouveaux livres 07-10.

---

# 13 déc. 2026 : ordre convenu avec Laurent
**REPRENDRE ICI** : corrections commitées (7c095e4, sans tag ni push). Réorganisation de Strategie/AttaqueRoi faite (13 déc., PDF préfixés 01_…, caches work/ renommés, regress.py adapté ; .chessbook livrés déplacés aux nouveaux noms et emplacements). Avec l'accord de Laurent : passe complète, commit, régénération, son retour. Ensuite les 8 « Comment réfléchir » de zéro, puis les livres restants par tranches de 10.
Fin de session 13 déc. : les 8 « Comment réfléchir » sont TOUS validés par Laurent. Prochaine session : passe complète (lui demander avant de lancer), puis les 4 nouveaux livres 07-10 et le reste.
13 déc. fin de soirée : pages de résumé (« Dans la partie : » ≥ 2) sans coups, livre 8 validé avec ce correctif. Reste : passe complète (avec accord de Laurent), livre 7 à vérifier.
Commité le 13 déc. au soir, PAS ENCORE contrôlé par une passe complète : moves.py (« ] » lu « 1 » ; « de/pour jouer X » = idée) ; make_chessbook_cli.py (diagramme pâle entre 2,0 et 2,5 accepté si plausible, non découpé). Validés par Laurent : Comment réfléchir 2 et 6.
13 déc. soir : blocage aléatoire de l'OCR (1re page, boucle sans fin) supprimé par CUDA_LAUNCH_BLOCKING=1 (make_chessbook_cli.py, non commité ; 0/6 sans, 6/6 avec ; cause profonde inconnue). Les 8 « Comment réfléchir » sont générés, en attente du retour de Laurent.
Corrigé (make_chessbook_cli.py `drop_stale_cache`) : le cache de comment_reflechir_2 et 6 venait d'un autre PDF (caches mis de côté en work/*.stale, à supprimer après vérification) ; Laurent doit regénérer 2 et 6.
Passe du 13 déc. faite (work/frame/regress_reorg.txt) : nette amélioration. garde « image trop petite » dans autocrop.py (plantait botvinik_1, maroczy_1). Restent : relancer botvinik_1, maroczy_1, Championnat_monde_2024_1 (bloqué 2 fois, boucle probable) et _2 (erreur cuDNN) ; vérifier à l'œil les diagrammes modifiés ; pages en recul PC1 p6, PC5 p5, Tour matériel différencié p8, comment_reflechir_5 p6 (Cc4+ perdu). Laurent génère les 8 « Comment réfléchir » : ne pas occuper le GPU pendant ce temps.
4 livres ajoutés le 13 déc. (jamais lus, à générer puis faire vérifier) : Strategie/AttaqueRoi/Methodes/Tome1/07_SeptiemeRangee, 08_FousCouleursOpposees, 09_Fianchetto, 10_TrioDameCavalierFou.
Toutes les corrections notées d'abord ; ensuite seulement génération, check, retour de Laurent ; puis les livres restants (non vérifiés ensemble) par tranches de 10.
- Fait : PC12 p6 « 16...Te8?! » et p7 « 20...Fd6 » de nouveau cliquables (`wordboxes.block_stream`, self-check OK).
- Fait : F5 p8, 3 diagrammes justes (`framed` : découpe sur le cadre quand il est étiré de 1,1 à 1,6 ; repli sur l'image entière sinon). Vérifié sur 11 images témoins seulement : la passe complète reste à faire. L'essai « retirer les marges » est abandonné (cassait 7 diagrammes justes).
- Fait : PC12 p12 « 21.Tf6. » (coup numéroté en fin de phrase, ajouté seulement comme alternative au dernier coup). Comparaison texte seul sur les livres : +2 coups, aucun illégal de plus.
- Fait : PC12 p13 (`_recall` : un coup rappelé ne fait plus revenir en arrière ; 59 coups, 0 illégal). Texte seul sur les livres : 4 pages changées, aucune pire.
- Fait : PC12 p5 (13 coups, 0 illégal ; livre entier 173 coups, 0 illégal). Texte seul sur les livres : 11 pages changées, +142 coups, -10 illégaux ; à surveiller : livre « 9 » p5 (26/5 -> 25/4).
- Fait : Capablanca 1 p4/p5/p7 lus (6 diagrammes contrôlés à l'œil ; tour g5 p7 corrigée par la position de partie). p4 corrigé aussi : « exd5 » ÉTAIT imprimé, sauté par l'OCR (ma note était fausse ; toujours vérifier sur l'image), `wordboxes.fill_replies` ; 0 illégal dans le livre.
- Fait : Capablanca 1 p6 (capture d'écran) : 53 coups, 0 illégal, tous cliquables, 3 diagrammes (`screenshot_page`). Les autres pages de ce type (38 comptées, non vérifiées) sont prises automatiquement à la régénération : à contrôler.
- Fait : Zone sensible G4 : 0 illégal. F5 : p1 : diagrammes style bois + flèches toujours à vérifier. `read_diagram` ne garde la lecture découpée sur le cadre que si elle diffère de plus de 2 cases (sinon F5 p2 : cavalier lu pion).
- Fait : Maroczy 2 (0 illégal, 1053 coups ; `wordboxes.fill_brackets`) et PC12 p9 (« 16...Cd5 ou 16...Cb6 », notée par erreur sous Maroczy 2).
- Fait : F5 p7 « 19...dxe5 » (« ) » perdue ; ma note « impossible » était fausse). Les 5 livres retraités : 0 illégal.
- Ensuite (Laurent) : les 8 « Comment réfléchir », PDF au contenu et à l'ordre CHANGÉS : refaire de zéro, sans cache ni comparaison avec les anciens.
- Fait : Position critique 9 (666 coups, 0 illégal, 8 diagrammes vérifiés).
- Fait : Réti 1 (366 coups, 0 illégal, 5 diagrammes changés vérifiés) et Roi au centre (392 coups, 0 illégal).
- Fait : Capablanca 2 (742 coups, 0 illégal ; p3/p4/p5 : 5 diagrammes désormais lus, contrôlés à l'œil ; p6 « d6+ » réglé). Aucun code modifié pour ce livre.
- Fait : F5 p1, cavalier e6 lu pion sur 3 diagrammes (`base_kinds` / BASE_SURE) ; les 12 diagrammes modifiés du livre contrôlés à l'œil, 667 coups, 0 illégal. La règle est nouvelle et vérifiée sur F5 seulement : regarder les diagrammes qu'elle change à la passe complète.
- Reste : la passe complète, avec l'accord de Laurent. Réorganisation faite le 13 déc.

---

# 13 déc. 2026 : Zone sensible F5 p8, essais (aucun code modifié)
- Seuil 1,15 dans `unstretch` : ne corrige qu'un des 3 diagrammes (d2) ; inutile de lancer `mid_ratio.py`.
- Cause : ces images ne sont pas vraiment étirées ; le point « trait aux Noirs » et les marges trompent `find_board`. Forcer la compression lit juste les 3, mais le score de damier ne permet pas de le décider.
- Piste : retirer les bandes étroites séparées par un blanc avant lecture : d2 et d3 justes, d1 inchangé, d4 rejeté (None). À mesurer sur tous les caches avant de toucher au code (plus de 10 min).

---

# REPRENDRE ICI (arrêt du 12 déc. 2026)

Fait, NON commité (`moves.py`, `make_chessbook_cli.py`, `CHANGELOG.md`, ce fichier) ; self-checks des deux scripts OK ; aucune régénération :
- lecture du texte (détail plus bas, « Correctif lecture du texte ») ;
- diagrammes étirés : `MAX_RATIO` 1,3 -> 1,6 + `WIDE_FILL` 0,7. Sur les caches : 67 diagrammes de plus lus (contrôlés à l'œil), 2 faux (loupe, Attaque de la minorité 3 p7/p10) écartés. Deux lectures Réti 1 p2 restent fausses (pièce blanche perdue, échiquier hachuré).

À faire, dans l'ordre :
1. Zone sensible F5 p8 (d2-d4, rapport 1,19, colonnes décalées) : mesurer l'effet de la compression dès 1,15 au lieu de 1,2 dans `unstretch` :
   `cd pipeline && .venv/bin/python work/frame/mid_ratio.py /tmp/mid.pkl` (progression [i/113], plus de 10 min ; arrêtée à ~10/113). Vérifier à l'œil chaque lecture changée.
2. Pages « capture d'écran » : VÉRIFIER le tableau ci-dessous avant toute correction.
3. Pièces blanches perdues sur échiquiers hachurés (sans doute un réentraînement) ; crochets perdus par l'OCR ; restes PC12, Capablanca 2 p6 « d6+ ».
4. Avec l'accord de Laurent : passe complète `work/frame/regress.py` (~1 h 30, séquentielle), puis commit sans tag et régénération.
Demande lecteur (plus tard) : afficher le nombre de diagrammes détectés sur la page.

---

# Erreurs signalées par Laurent (12 déc. 2026) : Position critique 12 (pas encore corrigées)

- p5 : coups manquants ou rouges : seuls g4 (juste), Tg1 et Cc6 (illégaux) ; absents : 1...fxg4 2.Fg2 Cc6 3.d5 (bloc OCR `vision_footnote`), 1...Cc6 2.gxf5, 1..Fb7 (deux points).
- p6 « 16...Te8?! » et p7 « 20...Fd6 » : le coup est juste dans les données mais n'a PAS de rectangle (`rects`) : non cliquable dans le lecteur. Cause non cherchée (localisation du mot sur la page).
- p12 « 21.Tf6 » (cité après « Coup proposé 21.Cb1!? ») absent ; seul Cb1 est enregistré. Probablement le même défaut que p9 (second coup cité depuis le même diagramme), pas vérifié.
- p13 : à partir de « 21.Tf6/ Rh7!? » (rappel en prose puis coup principal 22...Rh7) la position est fausse (tour en f6, pion e4, 2 cavaliers d2/e2, sans doute « Cc3-e2-f4 » ou le rappel rejoués) : toute la suite de la partie est sur un mauvais échiquier, coups marqués justes ; 36.e4 rejoué b4, 40.f7 rouge, 41.f8D+ absent.
- p13 variantes (Laurent dit « page 12 ») : ligne B « 23.dxe5 Dc8 24.Dh4 » non comprise (dxe5 sans position) ; « 24...b5! » est bien raccordé (confusion levée avec « 22...b5! » plus bas) ; mais 22...Rh7, 22...e5 et 22...b5 sont accrochés au rappel « 21.Tf6/ » au lieu de 22.exf6 ; « 25.gxh5 e2 » : e2 absent. La numérotation de l'auteur est cohérente.
- Capablanca 1 (signalé le 12 déc. ; p2 et p8 validées) : p4 « 21.Cxd7+- » lu « Cxd7+ » (le + de l'évaluation « +- » pris pour un échec) -> rouge ; p4 (colonne droite), p5, p7 : vrais plateaux non lus, rapport 1,31-1,34 > `MAX_RATIO` 1,3 (essayer 1,35, puis passe complète) ; p6 : 0 coup (page capture d'écran, voir plus bas).
- Zone sensible F5 (signalé le 12 déc.) : p1 4 diagrammes style bois + flèches : cavalier e6 lu pion (d8 fou lu dame sur d1) ; « 1.Fxh6 » (exercice depuis d1) rejoué depuis le début -> rouge. p5 : variante [7.0-0...] non refermée -> 10.0-0-0 et suite rouges. p6 : i1/i2 non lus, rapport 1,30/1,33 > MAX_RATIO 1,3. p7 : « dxe5 » rouge (pas analysé). p8 : « 14.Tael » (OCR : l pour 1) -> Tae1 et Tad8 absents ; diagrammes p8_d2/d3/d4 faux (colonnes décalées, plateaux étirés 1,19 non comprimés ; identiques avant le correctif, confirmés par Laurent ; p8_d4 a en plus d'autres erreurs de pièces).
- Zone sensible G4 (signalé le 12 déc., p5 validée) : p2 OCR « 2. Cf 3. Fc6 » au lieu de « 2.Cf3 Cc6 » (image nette) -> tout ce qui suit rouge. p6 « 41.Teal » = « 41.Tea1 » (l pour 1, comme F5 p8) -> T1a6 et suite rouges. p3 : liste numérotée « 1. Cd4 possible » de la prose et variante [11.Fe3 ...] mal branchée (hypothèse, pas prouvée).
- Position critique 9 (signalé le 12 déc.) : p4/p5/p6 plateaux non lus, rapport 1,35 à 1,47 -> MAX_RATIO 1,35 ne suffit pas, il faut ~1,5 (vérifier les faux avec une passe complète). p4 « Txe4 » rouge : le « ] » imprimé dans la marge est perdu par l'OCR, variante [26...Tb1 non refermée. p10 : « f5 » sans numéro après un commentaire (dans [14.h3!? ... f5 ... 15.De3]) absent -> De3, e4, Fxf3 rouges.
- Réti 1 (signalé le 12 déc.) : p2 diagramme de départ non lu (rapport 1,307) -> « 1.Rg7 » et la suite rouges ; 3e diagramme non lu (1,32) ; p2_d1 lu FAUX (pion blanc c6 perdu, plateau retourné). p3 : « ) » imprimé dans la marge perdu par l'OCR (comme PC9 « ] ») ; diagrammes p3_d1/d2 faux, pièces BLANCHES perdues (pion c6, dame c8) -> « 6.c7 » rouge.
- Roi au centre (signalé le 12 déc., reste OK) : p4 « ] » dans la marge perdu (comme PC9) -> Cf3, Dxe5+, Fxd5+, Dg5 rouges. p6 : solutions d'exercices « {#} » dont le diagramme est sur une autre page, rejouées à la suite les unes des autres + OCR « fx66 »/« fx5 » au lieu de fxe6/fxe5.
- DEMANDE (plus tard, lecteur) : afficher le nombre de diagrammes détectés sur la page en cours.
- Capablanca 2 (signalé le 12 déc., reste OK) : p3/p4/p5 plateaux non lus, rapport 1,31 à 1,36 (MAX_RATIO). p6 : coup noir sans numéro après un commentaire absent (« e5!= » avant 44.d5 ; « Rh4 » avant 58.d6+), comme PC9 p10 « f5 » -> d5 et d6+ rouges.
- Sacrifice 4 (signalé le 12 déc., reste OK) : p3 le plan en prose « g3-Fg2-Ff4 » est lu comme des coups : « Fg2 » joué à la place de « 8...Fe6 » (fou en g4) -> Fxc4, Cd6, Fe6 rouges. Même famille que PC12 p13 « Cc3-e2-f4 ».
- Maroczy 2 (signalé le 12 déc., reste OK) : p7 coups rouges. L'OCR a perdu deux crochets : le « [ » avant « 13.Cd5 » et le second « ] » après « 2011 [7]] ». Le « ] » orphelin fait croire à `moves._stray_close` que le « ] » après « rapidement. » était trop tôt, et il l'ignore : 11.Dd2 reste dans la variante. Vérifié : en rajoutant les deux crochets au texte, la relecture donne 158 coups, 0 illégal (sans diagrammes). Piste : ne pas neutraliser un « ] » suivi d'un numéro qui reprend exactement la ligne principale.
- p9 « 16...Cd5 ou 16...Cb6 » : Cd5 rejoué comme 17e coup BLANC après Cxe5 (devrait être une alternative noire à Cxe5), Cb6 absent.

**Correctif lecture du texte (12 déc., `moves.py`, non commité, pas de passe complète ni de régénération)** : « l » lu pour « 1 » ; plans à tirets (« g3-Fg2-Ff4 ») ignorés ; « e5!= » reconnu ; réponse noire sans numéro entre deux commentaires ; `_stray_close` n'ignore plus un « ] » après lequel la numérotation recule. Comparaison texte seul (sans diagrammes) sur les chessbooks livrés : 28 pages changées, coups jouables 1669 -> 2299, illégaux 76 -> 29. Réglés : Sacrifice 4 p3, PC9 p10, G4 p6, F5 p8. Restent : crochets perdus par l'OCR (réglés depuis, voir en haut), « d6+ » Capablanca 2 p6, PC12, G4 p2/p3. Capablanca 1 p4 « 21.Cxd7+- » n'est PAS un bug de lecture : le 20e coup noir n'est pas imprimé.

---

# À faire plus tard (consigne du 12 déc. 2026) : pages avec capture d'écran non lue : VÉRIFIER l'analyse avant de corriger

Cause vue sur AnalyseParties/Set1/1 p2 : la page a une couche texte (encadrés), la partie est une image jamais envoyée à l'OCR -> 0 coup.
Comptage NON vérifié page par page (critère : couche texte + image > 30 % de la page + 0 coup) : 38 pages, 17 livres :
Set1/1 [2,3,4], Set1/2 [2-6], Set1/3 [2,4,6,7], Set1/4 [2,4,6,8,10,11], Set1/5 [2,4,7], Set1/6 [8], Set1/7 [2,3,5,7], Set1/8 [2], Set2/1 [3], Set2/2 [2,4], Set2/5 [3,4],
calcul_variantes_1 [6], PositionCritique_4 [4], PositionCritique_8 [5], Capablanca_1 [6], Championnat_monde_2024_1 et _2 [1].
1. D'abord vérifier ce tableau (regarder chaque page : y a-t-il vraiment des coups à lire ?).
2. Ensuite seulement, et avec l'accord de Laurent : OCR de la grande image en plus du texte, d'abord sur Set1/1 p2 (coups + affichage dans le lecteur).

---

# 12 déc. 2026 : correctif « étirés » vérifié sur les 92 livres, committé

Passe complète faite (`work/frame/regress_ratio.txt` + `regress_ratio2.txt`, sorties `work/frame/out_ratio`) : 0 plantage. Faux diagramme trouvé (dessin de Calcul de variantes 1 p1 et 2 p9) : la règle anti-logo
ne voyait que la première lecture, elle s'applique maintenant aussi à la lecture finale (revérifié sur ces deux livres et le 12, pas sur les 92).
Vérifié à l'oeil : 12 p4, Roi au centre p10, Zone sensible G4 p5, F5 p5 d1, Capablanca 1 p6/p8. Committé le 12 déc.
Défaut distinct, non traité : Zone sensible F5 p5, après la variante `[7.0-0 ...]` la lecture continue depuis la variante, 10.0-0-0 illégal.

---

# Reprise (11 déc. 2026, 20 h 21) : regress.py arrêtée au livre 52/92, correctif « étirés » NON committé

Correctif final (non committé, `make_chessbook_cli.py`) : `.15`->`.12` dans `board_zones`, `MAX_RATIO = 1.3`, et `unstretch` comprime dès que le score ne baisse pas si largeur/hauteur >= 1,2 (ou <= 1/1,2). Capablanca 1 p6 : les 3 plateaux sont justes ; p8 juste aussi.
Passe en cours : `work/frame/out_ratio` (51 livres faits, résultats dans `regress_ratio.txt`, référence avant correctif `regress_regen_before.txt`). 0 plantage. Reprendre les 41 livres restants (à partir de ZoneSensibleG4) :
`.venv/bin/python work/frame/regress.py work/frame/out_ratio work/fenify-ft.pt NOM1 NOM2 ... >> work/frame/regress_ratio.txt` (noms = dossiers `work/<nom>/blocks` non encore dans out_ratio ; séquentiel).
À vérifier à l'oeil : livre 12 p4_d1, Roi au centre p10_d2, Zone sensible F5 p5_d1 (48 -> 50 coups, coups changés), Réti 1 p2 (10 -> 15 coups) ; les autres sont de nouveaux diagrammes (avant : aucun). Puis committer sans tag.

---

# (ancien) Capablanca 1 p6 : diagrammes étirés

regress.py des 92 livres fait (95 min) : 0 plantage, 31 144 coups, 205 illégaux ; seules différences : Capablanca 1 p6_d1 (faux avant et après) et Maroczy 2 p2 (0 -> 4 coups légaux).
Cause pour Capablanca 1 p6 : plateaux dessinés étirés (largeur/hauteur ~1,26) : `board_zones` exigeait un petit côté >= 15 % (manque 2-3 px) et `_read_diagram`/`unstretch` rejetaient > 1,25.
Modifs dans `make_chessbook_cli.py` (non committées) : `.15` -> `.12` dans `board_zones`, constante `MAX_RATIO = 1.3`. Résultat : 3 plateaux lus, p6_d3 juste, p6_d1/d2 décalés d'une colonne (à corriger),
et p2_d2, p2_d3, p4_d1, p8_d4 nouveaux, p8_d3 changé (pas vérifiés à l'oeil). Reste : corriger le décalage, vérifier ces lectures, puis regress.py complet (1 h 35, séquentiel) avant de committer.

---

# Prochaine session : comparer les livres régénérés avec regress.py, depuis zéro (10 déc. 2026, nuit)

**État** : les 112 livres sont régénérés dans `~/Documents/Echecs/chessbooks/` (fin à 22 h 15, 262 min ; avec l'arbre des parties). Navigation des coups terminée et committée.
Blocage intermittent de l'OCR (page 1) : encore vu sur Capablanca 2 (arrêté par PID, le 2e essai a fini en 3 min) et Zone sensible F6 (refait seul, 4 min). Cause toujours inconnue.

**regress.py : à refaire depuis zéro, EN SÉQUENTIEL** (92 livres en cache, ~1 min/livre, ~1 h 30) :
`.venv/bin/python work/frame/regress.py work/frame/out_regen work/fenify-ft.pt > work/frame/regress_regen.txt` (la progression [i/92] s'affiche à l'écran).
- NE PAS lancer plusieurs processus en parallèle : la carte graphique (12 Go) sature et les livres plantent (Sacrifice 3 et 4, Position critique 8 : fausses alarmes, « out of memory on GPU »).
- Si on arrête : les `make_chessbook_cli.py` enfants restent orphelins, les tuer par PID (pas de `pkill -f`).
- Résultat partiel d'aujourd'hui (14 premiers livres seulement) : une seule différence, Capablanca 1 p6_d1, position retournée de 180°
  (`8/8/8/8/8/8/k7/2QQ3K` -> `K3QQ2/7k/8/8/8/8/8/8`) ; lequel des deux sens est juste : pas vérifié.
- Les fichiers `work/frame/out_regen*`, `regress_w*.txt`, `regress_x*.txt` sont des restes partiels : à supprimer.

---

# Prochaine session : boutons de navigation (arbre des parties), puis relance des 112 livres

# Régénération des 112 livres : arrêtée volontairement au livre 55 (9 déc. 2026, 19h31)

Livres 1 à 55 faits (avec l'arbre). **Reprendre avec** `cd pipeline && START=56 nohup bash regen_all.sh > work/regen_progress.txt 2>&1 &` (garder `work/regen_failures.txt`).
Les deux échecs (comment_reflechir_3, RoquesOpposes_1) ne sont PAS une boucle : seuls, ils finissent en 4 et 2 min. Blocage intermittent en passe longue, cause non trouvée ; leurs livres ont été faits à la main et copiés dans chessbooks/. regen_all.sh réessaie maintenant une fois.


# À lire en tout premier (9 déc. 2026, soir)

1. **Exécuter le plan** `docs/superpowers/plans/2026-12-09-move-navigation.md` (spec approuvée : `docs/superpowers/specs/2026-12-09-move-navigation-design.md`).
   Laurent a choisi : tout faire soi-même, dans cette session (« native »), 5 tâches, commit sans tag. Ne pas relancer de régénération complète avant la fin du plan.
2. **Relance des 112 livres** : arrêtée au livre 43/112 (ExtractionRoi) pour que les livres contiennent l'arbre. Les 42 premiers dans `~/Documents/Echecs/chessbooks/` n'ont pas l'arbre.
   `pipeline/regen_all.sh` : plus de filtre « cache seulement » ; `START=n` reprend au livre n (et garde `work/regen_failures.txt`) ; limite 10 min + 1 min/page par livre (`timeout`).
   TODO promis : option `--cached` (seulement les livres avec cache) et un motif de dossier. Laurent lance lui-même ; ~5 min/livre sans cache (≈8-9 h pour 112).
   Ne pas utiliser `pkill -f` ni `pgrep -f` + kill dans une commande Bash (ça tue le shell) : tuer par PID.
3. **Livres qui bouclent** (à corriger, pas seulement à contourner) : `AnalyseParties/Set2/9.pdf` (5 p, bloqué au début de l'OCR 2 h 23),
   `Methode/CommentReflechir/comment_reflechir_3.pdf` (bloqué dès la page 1), `comment_reflechir_4.pdf` (OCR fini en 3 min puis bloqué 17 min dans une étape suivante). Voir `work/regen_failures.txt` et `regen_failures_prev.txt`.
4. Plan de Laurent : générer tous les livres, adapter algorithme et tests, rapport, puis éventuellement un 2e cycle. Il réorganisera peut-être les dossiers entre deux cycles
   (le cache est par nom de fichier, ou par chemin si le nom existe en double : un livre déplacé est recalculé). Les erreurs attendues : mauvaises lectures de coups et de diagrammes des nouveaux livres scannés
   (on corrige l'algorithme et les tests, pas d'écran de correction manuelle pour l'instant).

---

Archive :

# À lire en tout premier (9 déc. 2026, fin de session) : release 0.2.3 posée, relance complète des 112 livres à venir

État : `skip_one` committé (`29f9c21`) après la passe des 37 livres (0 plantage, 12 116 coups, 2 illégaux = PC8 p8 « d5 » voulu + Petit centre p5 « 19...f5 » d'origine ;
seul changement contre `work/frame/out_p5` : PC8 p8). Scripts committés (`384716f`) : `pipeline/run_skip.sh` (passe de contrôle) et `pipeline/regen_all.sh`
(régénère dans `~/Documents/Echecs/chessbooks/` en gardant l'arborescence de `Ebooks/DeFabrice`, scans compris, `[i/N]` à l'écran, échecs dans `work/regen_failures.txt`).
`chessbooks/` a été vidé puis rempli par `regen_all.sh` avec les 37 livres en cache ; `regress.py` compare aux livres de `chessbooks/` (il plante si un livre manque).
Tag 0.2.3 posé par Laurent.

À faire :
1. **Relance complète des 112 PDF** de `DeFabrice` (3 à 5 h, estimation incertaine : ~1,5 min/livre avec cache, OCR des ~74 autres jamais chronométré) :
   retirer dans `regen_all.sh` le filtre « seulement les PDF ayant un cache `work/<nom>/blocks` ». Les noms 1.pdf à 10.pdf existent dans plusieurs dossiers (cache séparé, déjà géré).
   Laurent lance lui-même ; ne pas toucher aux dossiers de PDF pendant ce temps (un déplacement a fait planter 21 livres de la passe du 9 déc.).
2. Laurent a une **idée de traitement** à soumettre (nouvelle conversation), qui motive cette relance complète.
3. Position critique 9 à 12 (`Strategie/PositionCritique/`), un par un, vérifiés.

Archive de la session du 9 déc. :

1. **Passe du correctif des flèches : faite le 8 déc. par Laurent, validée.** 36 livres, 11 832 coups, 1 illégal, 0 plantage (comme le 6 déc.).
   Contre la passe du 5 déc. (`work/frame/out_base`, les fichiers du 6 déc. étaient dans le dossier temporaire, perdus) : 5 diagrammes changés, tous
   devenus justes (Attaque de la minorité 1 p2_d5, Attaque de la minorité 2 p2_d1/d4/d6, Tour contre pion p7_d3), 0 abîmé. Sortie : `work/frame/out_arrows`.
2. **Hérisson 2 : `fill_twins` appliqué et validé** (2e passe faite le 8 déc. par Laurent : 36 livres, 11 832 coups, 1 illégal, 0 plantage ;
   contre `out_arrows` une seule différence, Hérisson 2 p1_d1 désormais juste). Sortie de référence pour la prochaine passe : `work/frame/out_twins`.
   Commande (progression à l'écran) : `.venv/bin/python work/frame/regress.py work/frame/out_X work/fenify-ft.pt > work/frame/regress_X.txt`
3. Position critique 7 régénéré par Laurent (GUI) le 8 déc. et validé par lui (p3_d1 cavalier, p5_d1/d2 sans dame fantôme).
4. **Position critique 8 (8 déc., retours de Laurent)**.
   - Committé (`211fc71`) : p9, `dedupe` ne coupe plus un bloc sur une phrase que l'auteur répète (`difflib` >= 0,6 sur le début du bloc suivant).
   - Committé le 9 déc. après la passe des 36 livres (12 116 coups, 1 illégal = Petit centre p5 « 19...f5 » comme à l'origine ; sortie de référence
     désormais `work/frame/out_p5`). Changements constatés, tous meilleurs : PC8 p5 3/3 ; Finale dame contre pion p3, Réseau de mats 1 p9/p11 et
     Réseau de mats 2 p3 repartent d'un vrai diagramme (les mats sont maintenant des mats) ; PC4 p4 cadrages justes. PC2/3/4/8 p2_i1 (un morceau
     de l'illustration de la balance, gardé comme image non lue) a bougé : faux avant comme après :
     * règle du « passe » (coup nul) RETIRÉE à la demande de Laurent : « 14...d5 » sans coup blanc 14 peut rester illégal, ne pas sur-interpréter.
     * `replay(..., mains=)` : une lecture décalée d'une case (`alt_readings`) ne bat la lecture principale d'un diagramme que de 2 coups (p8 : 13...e6
       était perdu). Reste : 14...d5 est rejoué depuis le diagramme (sans e6), pas marqué illégal ; Laurent prévenu.
     * p5 (3 tests empilés) : `board_zones` (découpe XY sur les bandes blanches, cadre et traits > 50 % retirés, zone carrée >= 15 % du côté,
       `find_board(zone, .75)` >= `ZONE_BOARD_SCORE` 2,0) passe avant les quarts de `split_boards` (si >= 2 plateaux). Et une image intégrée qui n'est
       pas à l'échelle de la page est découpée sur la page rendue (bug : les cadrages, en pixels de l'image, étaient reportés tels quels sur la page,
       d'où p5_d3 lu à l'envers). Vérifié : PC8 p5 3/3 justes ; PC4 p4 identique au livre validé ; Petit centre p5 et Calcul variantes 2 p2 inchangés.
   - p8 contient aussi un faux diagramme (p8_d2, dans le tableau « Position des rois… ») : non traité.
   Position critique 8 régénéré et validé par Laurent le 9 déc. Puis Laurent juge « embarrassant » que 14...d5 (p8) soit rejoué depuis le diagramme
   sans e6 : `replay` ne repart plus d'un diagramme, quand le numéro saute exactement un coup adverse d'une ligne en cours, que s'il explique >= 3 coups
   (`skip_one`). p8 : e6 juste, d5 illégal. Test dans `moves.selfcheck`. **NON committé : passe des 36 livres à faire** (sortie `work/frame/out_skip`,
   à comparer à `work/frame/out_p5`), puis Laurent régénère Position critique 8.
5. **Suivant : convertir Position critique 9 à 12** (`~/Documents/Echecs/Ebooks/DeFabrice/Strategie/PositionCritique/`), un par un, vérifiés.

## Hérisson 2 (résolu le 8 déc.)
Tour noire e8 perdue : le modèle lit vide une tour dessinée à l'identique de celle de c8 (petit diagramme, 27 px par case). `fill_twins` : une case lue
vide dont l'image est la jumelle d'une case de même couleur lue pièce (corrélation > 0,95 ET 4 fois plus proche d'elle que de toute case vide, en
différence de pixels) prend cette pièce. Sur 15 060 cases lues vides, seule celle-ci remplit la condition (suivante : 0,927 / 3,3, case vide de Comment
réfléchir 1) : un seul exemple, d'où les deux conditions. Essais sans effet : relire sur l'image aplatie (`flatten`) au même cadrage.

## Fait le 7 déc. (non validé par la passe des 36 livres)
- `make_chessbook_cli.clear_arrows` : une case traversée par une flèche ou une surbrillance (`arrow_shares` > `ARROW_SQUARE` = 1 %, pixels vifs
  OU rouge foncé à vert ≈ bleu, le bois ayant plus de vert que de bleu) et que le modèle affiné lit autrement sur l'image `neutralize`-ée prend
  cette seconde lecture. Mesure : 7 faux → 2, 0 abîmé ; seuils .005 à .03 équivalents, .001 abîme 7 diagrammes. Mesurer avec la part de pixels
  modifiés par `neutralize` à la place abîme 12 diagrammes (neutralize retouche aussi des pièces) : ne pas refaire.
- Hérisson 1 p1_d1 : décision de Laurent, l'ajout du roi blanc absent (`add_missing_king`) est voulu. `eval_diagrams.py` applique la même règle à la
  référence : il ne reste qu'UN diagramme faux (Hérisson 2).

# Archive : 6 déc. 2026, continuer sur les 7 diagrammes

Consigne de Laurent : « il faudra poursuivre sur les 7 diagrammes ». Priorité absolue : ne pas cumuler d'erreurs (chaque changement se mesure, rien ne casse).
Condition posée par Laurent avant la notation anglaise : tous les livres français doivent passer du premier coup, anciens compris.

## Outil de mesure (nouveau, commité `ae8cda0`)
- `pipeline/eval_diagrams.py` : lit 362 diagrammes de position connue (dossier `pipeline/truth/`, hors git, se reconstruit avec `--build` depuis les
  `.chessbook` livrés + `HAND` de `finetune_real.py`) et imprime FIXED / BROKEN / CHANGED / wrong contre le passage précédent (`truth/last.json`).
  Lecture « vision pure » : pas de positions de parties vers lesquelles s'aligner, orientation prise de la référence.
- Durée : **~2,5 min** avec le cache des plateaux (`truth/autocrop_cache`). Le premier passage, ou tout passage après avoir MODIFIÉ `autocrop.py`
  (son hachage vide le cache), prend ~22 min. C'est pour cela que `parity.py` est un fichier à part : ne pas toucher `autocrop.py` sans raison.
- Lancer depuis `pipeline/` : `.venv/bin/python eval_diagrams.py --jobs 6` (6 processus ; ne pas lancer deux copies).
- PIÈGE : la référence vient en partie des livres livrés (`matches_move`), donc circulaire quand la lecture avait été ramenée de force à une position de la
  partie : Tour contre pion p5_d1 et p7_d9 étaient faux dans la référence (corrigés dans `HAND`, `9715b90`). Si un « wrong » paraît absurde, regarder
  l'image avant d'accuser le lecteur.

## Correctif fait (commité `ee5fb8d`)
`parity.py` : un plateau imprimé a ses coins bas-gauche et haut-droite SOMBRES (a1 et h8). Un cadrage dont le bas-gauche est clair est décalé d'une case :
`_read_diagram` l'écarte (`first_off` rend la lecture « faible », la recherche fine ne regarde que les cadrages de bonne couleur). Mesure : 20 faux → 9 → **7**
(après correction de la référence), 0 diagramme abîmé. Passe des 36 livres : 11 832 coups, 1 illégal, identique à avant.

## Les 7 diagrammes faux restants (une case chacune, `eval_diagrams.py` les liste « wrong »)
1. Pièce INVENTÉE sous une flèche / surbrillance : Position critique 7 p5_d1 (dame fantôme d2, départ de flèche jaune), Position critique 7 p5_d2 (idem d2),
   Position critique 1 p7_d2 (pion b4), Attaque de la minorité 2 p2_d6 (tour a5, case surlignée).
2. Mauvais TYPE : Position critique 7 p3_d1 (cavalier noir d3 lu pion ; le cavalier porte une flèche rouge).
3. Pièce PERDUE sur plateau hachuré : Hérisson 1 p1_d1 (roi e1) et Hérisson 2 p1_d1 (tour e8).
Essais déjà faits, NE PAS refaire : tester si la case contient de l'encre (cases lues « pièce » mais vides) ne sépare pas les fantômes des vraies pièces
blanches (traits fins) ; choisir le cadrage par la marge (anneau extérieur sans damier) ou par la confiance seule abîme ~100 diagrammes ; réentraîner
(5 déc.) répare ces cas mais en abîme d'autres.
Piste à essayer (mesurer d'abord) : relire la case douteuse sur l'image où `neutralize.py` a effacé flèches et surbrillances (`eval_fen.py` et
`work/try_neutralize.py` contiennent un essai ancien : relire son verdict avant) ; ou retenir la lecture sur image neutralisée seulement pour les cases
où les deux lectures divergent ET où la zone touche une couleur vive (`vivid_share`). Critère de succès : `eval_diagrams.py` sans BROKEN, puis passe
des 36 livres (`work/frame/regress.py`, ~30 min) identique ou meilleure.

## Position critique 7 (converti le 6 déc., fichier livré non régénéré)
`~/Documents/Echecs/chessbooks/strategie/methode/PositionCritique/position_critique_7.chessbook` (titre réel « Master Class : Échange des dames (tome 2) »,
8 pages). Coups parfaits (168 + 109, 0 illégal). Diagrammes faux dans le fichier livré : p3_d1 (cavalier d3 lu pion) et p5_d1 (dame fantôme d2).
À régénérer APRÈS correction des 7 diagrammes (même chemin et même nom, avec les images de pages). Les tomes 8 à 12 existent dans
`~/Documents/Echecs/Ebooks/DeFabrice/Strategie/PositionCritique/` et ne sont pas convertis.

## Passes de vérification
Faite le 6 déc. (avant et après le correctif) : 36 livres, 11 832 coups, 1 illégal, 0 plantage. Laurent avait donné le feu vert pour ces passes ;
il demande d'être prévenu de la fin.

# État au 5 déc. 2026 : à lire en premier

Tout est committé, aucun tag posé par Claude (Laurent tague lui-même). Les sections plus bas sont l'historique des
étapes (nov. 2026) : utiles pour comprendre un module, pas pour savoir où on en est.

## Poids des diagrammes
- Release **`weights-5`** publiée par Laurent ; `fetch_weights.py` la télécharge (SHA vérifié, pas de remplacement automatique, `--force` sinon).
- Recette de réentraînement : ajouter le diagramme à `HAND` dans `finetune_real.py` (stem du livre, id), puis
  `finetune_real.py --weights work/fenify-ft.v1.pt --out work/fenify-ftN.pt` (toujours depuis v1 = weights-1, pas depuis les poids courants ; ~35-40 min,
  autocrop sur CPU, pas de ligne de progression avant « N train »). Copier vers `work/fenify-ft.pt`, Laurent publie `weights-N`, puis mettre à jour
  URL + SHA dans `fetch_weights.py`, README et CHANGELOG.
- Pourquoi réentraîner plutôt qu'une règle : sur un plateau hachuré, le modèle ft lit un cavalier blanc contouré comme noir à 0,992 (> TRUSTED 0,99,
  donc le modèle de base n'est pas consulté). Les tests d'encre / de creux ne séparent pas les couleurs sur plateau hachuré (essayés, abandonnés).

## Livres validés par Laurent
Najdorf t1/t2, Hérisson t1/t2, Benoni t1/t2, Centre classique, Lutte pour les majorités, Petit centre, Position critique 1-4 (PC5 : p5 confirmée
corrigée, livre pas validé en entier), Calcul de variantes 1-4, Française t1-t3, Tour contre pion, Comment réfléchir t1/t5, Dame contre pion,
Attaque de la minorité 1-3.

## Correctifs génériques récents (tous committés)
- `plausibility.add_missing_king` : un diagramme où un seul camp est présent reçoit l'autre roi sur une case d'arrière-rangée libre, non attaquée,
  la plus proche de la colonne e.
- `moves.py` : un coup numéroté qu'une ligne englobante aurait pu jouer à la place de son dernier coup (`[6...d6 ... 7.g3 6...Fb4]`) est un frère,
  même suivi d'un `]` ; un bloc court qui revient plus tard (« ... des Dames. Rc7 ») ne coupe plus un bloc sauf s'il le termine.
- Pages : `column_order` coupe les colonnes au milieu de l'étendue du texte (pas de la page) ; un bloc OCR « algorithm » est du texte.
- Diagrammes : une image vide est remplacée par la page, une image contenant plusieurs plateaux est découpée en quarts (calés sur le cadre).

## Passe de confirmation faite le 5 déc. 2026 (code `f8edf56`)
35 livres, 28 min, aucun plantage : 11 549 coups, 2 illégaux (Position critique 1 p9 « 20. a4 !? », Petit centre p5 « f5 », déjà illégal
dans le livre livré). Script de comparaison : par page, coups, coups illégaux et FEN des diagrammes contre `~/Documents/Echecs/chessbooks`.
Pièges : `pkill -f` tue sa propre commande ; un script détaché doit utiliser `setsid nohup`.

## Problèmes ouverts (à proposer à Laurent)
- Corrigés le 5 déc. (`7489545`) : coups cités seuls sous un diagramme (Position critique 1 p8-p10, 4 p5/p7/p11), trait de Française t1 p6 et t2 p1.
  Les « coups perdus » de Najdorf t1 p2/p3 étaient de faux coups pris dans la prose : rien à corriger.
- Diagrammes mal lus par `weights-5` : Attaque de la minorité 2 p2_d6, Hérisson t2 p1_d1, Tour contre pion p7_d3 (ajoutés à `HAND`).
- Réentraînement du 5 déc. REJETÉ (graine 0 puis `--seed 1/2/3`, TOTAL 28/25/27/27 contre 28 pour `weights-5` sur les mêmes 337 diagrammes).
  La passe des 35 livres sur les graines 0 et 1 corrige les trois diagrammes mais en abîme d'autres : garder `weights-5`.
  Le TOTAL de `finetune_real.py` ne suffit donc pas à juger un essai.

- Position critique 6 p6_d1 : diagramme lu décalé (lecture juste : `8/6rk/3Qb1r1/Pp1p1p2/1P3R1P/4qBP1/6RK/8`).
- Pourquoi les réentraînements abîment des diagrammes : les 9 dégradés examinés ne sont pas dans les exemples étiquetés, et l'autocrop se trompe souvent
  sur ces images ; le choix du cadrage repose alors sur la confiance moyenne (~0,95-0,99 pour un mauvais cadrage), qui bascule d'un poids à l'autre.
- Essai REJETÉ (5 déc.) : détecter le cadre imprimé (`work/frame/frame.py`, trouvé sur 302/352 diagrammes). Lu en premier, il répare 1 diagramme et en
  abîme 6 ; seulement quand il contredit l'autocrop, il en répare 1 et en abîme 3 : un cadrage cadre juste et confiant coupe la recherche fine qui
  trouvait mieux. Piste : le cadre comme candidat noté parmi les autres, jamais comme arrêt de la recherche.

## Suite (ordre de Laurent)
1. Convertir d'autres livres de Fabrice (notation française). Objectif : sortie sans erreur dès la première passe ; si c'est le cas, passer à l'étape 2.
2. Plus tard : livres en notation textuelle ANGLAISE (`--lang en`, jamais testé sur un vrai livre).

## Méthode qui marche
- Laurent signale « livre X, page N : diag erroné / coup rouge / manquant / trait faux ». Reproduire HORS LIGNE depuis les caches
  (`work/<livre>/blocks`, `ppocr`, `diagrams`, `pages`), trouver la cause racine, écrire d'abord l'auto-test `--check` qui échoue
  (moves.py / wordboxes.py / plausibility.py / trait.py / make_chessbook_cli.py), corriger, puis comparer ancien/nouveau sur TOUS les livres en cache
  avant de proposer un commit (a attrapé plusieurs régressions).
- Régression : `make_chessbook_cli.py` sur les livres en cache avec `--no-scans -o <scratch>`, comparer les coups illégaux par page aux
  chessbooks livrés (`~/Documents/Echecs/chessbooks/...`, quelques minutes en tout).
- Une seule page : `make_chessbook_cli.py --pages N -o <scratch> --weights work/fenify-ft.pt` (~20 s).
- Annoncer la durée avant tout long calcul ; ne pas régénérer un livre ni lancer tous les livres sans demande.

## Limites connues, pas traitées
- Départ des passages : seulement depuis les diagrammes à ±2 pages ; un passage d'un seul coup exige qu'un seul diagramme de la page le rende légal.
- Erreurs du modèle de lecture (pièce fantôme) ; notation en figurines non gérée par le pipeline principal.
- RISQUE à surveiller (noté le 24 nov. 2026) : `missed_boards` (make_chessbook_cli.py) accepte un candidat dès que son damier score >= `MISSED_BOARD_SCORE` = 2,0
  (abaissé de 2,5 pour le plateau hachuré de PC6 p6, qui score 2,49). Garde-fous : lecture plausible d'au moins 4 pièces, pas de chevauchement (> 30 %) avec une figure
  déjà trouvée, candidat non plateau retiré du livre. Faux positifs rencontrés et écartés : cadre de flowchart (PC1 p1), logo rond (Réseau de mat 1 p1).
  Risque restant : un logo ou un schéma lu comme >= 4 pièces plausibles apparaîtrait comme un faux diagramme. Si un livre en montre un : relever le seuil, ou exiger
  les coordonnées imprimées (a-h / 1-8 lues par l'OCR classique) autour du candidat. Les autres seuils posés : `WEAK_BOARD_SCORE` = 3,0 (squeeze des images presque carrées),
  `unstretch` ne s'applique plus de .95 à 1.05.
- Refusé par Laurent : resserrer le redémarrage d'ancre en milieu de page ; correction manuelle de SAN dans le lecteur.
- Profil `cpu` non testé (installation, vitesse de PaddleOCR-VL sans GPU).
- Cache `~/.cache/uv` de 42 Go (disque `/home` presque plein) : `uv cache prune` à sa demande seulement.
- Espagnol : textes d'interface à relire par un natif.

## Consignes de travail de Laurent
- Corriger à la racine pour tous les livres (pas de rapport livre par livre) ; commiter quand il le demande, sans tag, petits commits avec une
  ligne CHANGELOG sous Unreleased ; code et commentaires en anglais, discussion en français.
- Préférer les preuves directes de l'image (coordonnées imprimées, pièces pleines/contourées, le point de trait) aux heuristiques :
  plusieurs bugs venaient de mes propres heuristiques. Les vrais livres sont incohérents : une récupération doit être unique et confirmée par la suite.

# Historique (nov. 2026)

## État
- OCR : `ocr_page.py` (PaddleOCR-VL-1.6, GPU OK) donne type de bloc + bbox. Diagramme = bloc `image`.
- FEN : `read_fen.py` + poids fenify (`work/fenify-gpu.pt`, release v2023-07-10 de notnil/fenify, MIT,
  à retélécharger si `work/` est vide). Sortie du modèle = probabilités par case (13 classes), pas des logits.
- `work/` est ignoré par git (poids, images, essais).

## Résultats mesurés (`attaque_minorite_1.pdf` p2, 6 diagrammes extraits avec `pdfimages -png`)
- Recadrer l'intérieur du plateau est indispensable (sans cadre ni coordonnées). Essai : proportions
  (0.059w, 0.058h, 0.946w, 0.936h), valables pour ce livre seulement.
- Erreurs = uniquement des pièces fantômes (surtout des fous noirs) sur cases surlignées jaune/rouge ou
  sous les flèches. Aucune pièce manquante, aucune couleur inversée (vérifié sur 4 diagrammes sur 6).
- Un seuil de confiance ne sépare pas : fantômes de 0,56 à 0,97.
- Diagrammes avec noirs en bas (coordonnées H→A) : fenify lit l'affichage, FEN à pivoter de 180°.
  Pivotement vérifié exact sur le diagramme 2 gauche.
- `PartiesFischer.pdf` p3 : diagramme noir et blanc scanné, 64 cases justes (FEN
  `2r1r1k1/pb5p/1pn1p1p1/1N3pN1/3q1n1P/P3Q3/1PB2PP1/2R1R1K1`).

## Étape 1 : essai `neutralize.py` (surlignages/flèches)
- Principe : couleur claire/foncée de référence = médiane par parité de case ; pixels saturés, assez lumineux
  et loin de la couleur attendue remplacés par elle (+ franges anti-crénelage). Test : `work/try_neutralize.py`.
- Un premier essai sans critère de luminosité détruisait les pièces (reflets crème/bruns) : ne pas dilater librement.
- Mesure (`eval_fen.py`, FEN de référence écrites par Claude, 6 diagrammes, 87 pièces) :
  brut = 7 fantômes + 1 pièce fausse ; nettoyé = 6 fantômes + 0 fausse. Gain réel faible.
  Par diagramme (fantômes brut -> nettoyé) : 004 3->4, 005 1->0, 006 0->0, 007 2->1, 008 1->1 (+1 fausse -> 0), 009 0->0.
  (L'affirmation précédente « 006 et 009 améliorés » était fausse : ils étaient déjà justes en brut.)
- Diagnostic des fantômes restants (clean) : tous sont des fous noirs (classe 9) sur des cases foncées VIDES et
  SANS surlignage (004 : c1, c7, f8 ; 007 : c1 ; 008 : b4), plus un roi blanc à confiance 0,5 en h6 (004).
  Ce n'est donc ni le nettoyage ni le recadrage : c'est une faiblesse du modèle fenify sur cases foncées.
  Le nettoyage en retire certains (c'est son seul gain) mais en fait apparaître d'autres (004 c1, h6).
- Conclusion : le nettoyage seul ne suffit pas. Prochaine piste : classifieur de cases fine-tuné (surlignages
  synthétiques, cases foncées vides en négatifs), ou filtre de plausibilité (fous noirs sur case foncée
  isolés, un seul roi par camp) pour alimenter la liste « à revoir ».
- Piste suivante : classifieur de case ou vérifier le recadrage avant de resserrer les seuils.

## À faire, par priorité
1. Neutraliser surlignages et flèches avant l'inférence. Piège : le rouge des surlignages est proche du
   marron des cases foncées. Piste : estimer pour chaque case sa couleur de fond (claire ou foncée du
   plateau) et remplacer les pixels jaune/rouge saturés par cette couleur. Si ça échoue : fine-tuning de
   fenify, ou classifieur de cases (13 classes) entraîné avec des surlignages synthétiques.
2. Détection d'orientation (lire A–H / 1–8 imprimés, ou heuristique rois/pions) puis pivotement de la FEN.
3. Recadrage automatique du plateau (détecter le quadrillage), au lieu de proportions fixes.
4. Jeu de test : Claude écrit lui-même les FEN de référence en lisant les images (pas de FEN à fournir
   par Laurent, trop pénible à produire à la main) : les 6 diagrammes de `attaque_minorite_1.pdf` p2
   (3 gauche/droite pas encore vérifiés) + quelques dizaines d'autres, puis mesure du taux d'erreurs par
   case. Laurent ne relit que les cas douteux.
   Ajouter des contrôles de plausibilité sur chaque FEN lue (un seul roi par camp, <= 8 pions, <= 16
   pièces, pas de pion en 1re/8e rangée) pour alimenter la liste « à revoir » du lecteur.
5. Ensuite seulement : correction des figurines (OCR confond ♘ ♗ ♖ ♕, voir `ocr_page.py` sur
   `PartiesFischer.pdf` p3), puis format `.chessbook` et lecteur Flutter.

## Rappels
- Laurent : chat en français, code et commentaires en anglais.
- `PartiesFischer.pdf` est en notation figurine (Laurent le déplace dans `notation_figurine/`).
- Venv : `pipeline/.venv` (Python 3.13). Lancer avec `.venv/bin/python`.

## Filtre de plausibilité (`plausibility.py`, fait)
- `issues(board)` : drapeaux python-chess (rois, pions en 1re/8e rangée, >16 pièces...) + pièces promues <= pions manquants.
- Sur le jeu de test : ne signale que 1 lecture fautive sur 5 (004 nettoyé : deux rois blancs). Aucun faux positif.
  Les fous noirs fantômes sont légaux (peu de pions => fous en plus plausibles) : il faut le classifieur de cases.

## Étape 4.5 : fine-tuning sur données synthétiques (`synth.py`, `finetune.py`, fait)
- `synth.py` : planches synthétiques = fonds de bois du livre (cases vides de img-004/005) ou planches chessground,
  40 jeux de pièces chessground (tous types), surlignages et flèches aléatoires, flou de scan, jitter de recadrage,
  + glyphes réels du livre (pions/rois de img-004/005, 19 tuiles). `finetune.py N` : Adam 3e-5, batch 8 (OOM à 32),
  ~3000 pas ≈ 10 min sur la 3060, écrit `work/fenify-ft.pt` (ignoré par git).
- Résultats sur le jeu de test (fantômes/manquantes/fausses) : brut (7,0,1) ; nettoyé (6,0,0) ;
  fine-tuné sans glyphes réels (0,1,12) (pions lus comme autres pièces : jeux de pièces trop différents) ;
  **fine-tuné avec glyphes réels (0,0,1)** : seul g4 de img-008 (pion noir lu dame), non signalé par le filtre.
- Limites : les 4 diagrammes de test (006-009) sont du même livre et contiennent seulement pions et rois ;
  fous/cavaliers/tours/dames de CE livre ne sont pas testés (ni vus à l'entraînement). Le gain réel hors livre est inconnu.
  Fonds pris sur 004/005 uniquement ; `neutralize.py` n'est plus nécessaire avec ce modèle (non mesuré ensemble).
- `read_fen.py` prend déjà le modèle en argument : rien à brancher, passer `work/fenify-ft.pt`.
- Test hors livre : `PartiesFischer.pdf` p3 (noir et blanc scanné, toutes les pièces, crop manuel (225,1275,545,1595)
  sur `pdfimages -png -f 3 -l 3`) : base ET fine-tuné donnent 0 erreur. Pas de régression, mais un seul diagramme.
- `My 60 Memorable Games - Bobby Fischer.pdf` (scan, pages 12-40 : `pdfimages -png -f 12 -l 40`, pages entières) :
  `work/find_boards.py` (contours carrés ~320 px) trouve 15 diagrammes, `work/f60_run.py` les lit avec base et ft.
  Les deux modèles donnent la MÊME FEN sur les 15 ; 3 vérifiés à l'oeil (b03, b04, b13) : exacts, toutes pièces.
  Ces diagrammes sont propres (pas de surlignage), donc ne départagent pas base et ft : les deux marchent.
- Faux positif corrigé : `opposite_check` (b03, trait aux noirs) est maintenant ignoré, le trait étant inconnu.
- Laurent n'a pas d'autre livre : le gain hors livre du fine-tuning restera non mesuré tant qu'il n'y a pas de diagrammes surlignés.

## Régénérer `work/fenify-ft.pt` (poids ignorés par git, tout est reproductible)
Depuis `pipeline/`, avec `.venv/bin/python` :
1. Poids de base `work/fenify-gpu.pt` : release v2023-07-10 de notnil/fenify (voir « État » en haut).
2. Images des diagrammes de référence dans `work/am1/` (noms `img-004.png`... utilisés par `eval_fen.py` et `synth.py`) :
   `mkdir -p work/am1 && pdfimages -png ~/Documents/Echecs/Ebooks/DeFabrice/attaque_minorite_1.pdf -f 2 -l 2 work/am1/img`
   (page 2 ; vérifier que img-004..009 sont bien les 6 diagrammes, sinon ajuster `TRUTH` dans `eval_fen.py`).
3. Jeux de pièces et planches : dossier `assets/` du package pub `chessground-11.0.0`
   (`~/.pub-cache/hosted/pub.dev/`, chemin en dur dans `synth.py`) ; `flutter pub get` le recrée si absent.
4. `.venv/bin/python finetune.py 3000` (~10 min, GPU libre : batch 8, OOM au-dessus) -> `work/fenify-ft.pt`.
   Les lignes `REAL ...` donnent l'erreur sur les diagrammes réels ; attendu : `(0, 0, 1)` au total.
Dépendances non déclarées dans `pyproject.toml` (venues avec paddleocr) : numpy, scipy, opencv, pillow.

## Orientation (`orientation.py`, fait)
- Heuristique géométrique : écart de rang moyen entre l'armée noire et la blanche (pions inclus). `orient(board)` renvoie
  (plateau blancs en bas, pivoté ?, sûr ?). Seuil 2,0 ; en dessous : à revoir.
- Mesure sur 22 diagrammes (18 blancs en bas, 4 noirs en bas) : 20 sûrs et justes ; 1 juste mais « à revoir » (score 1,75) ;
  1 faux et « à revoir » (finale de pions avancés, score -1,67). Aucune erreur sûre.
- Pas testé : diagrammes avec coordonnées imprimées (les lire serait fiable) ; indices de texte (« trait aux noirs »).

## Recadrage automatique (`autocrop.py`, fait, ne plus y toucher sauf besoin)
- `find_board(img)` cherche le carré dont les 64 cases suivent un damier (patchs de coin de case). ~4 s/image (non optimisé).
- Sur les 6 diagrammes am1 : brut ghost/miss/wrong base (2,0,1) vs proportions fixes (7,0,1) ; ft (0,0,1) dans les deux cas.
  Décalage de ~5 px par rapport au vrai plateau, sans effet sur la lecture. Fischer (scan) : trouve le plateau entier.
- PRIORITÉ (consigne de Laurent) : la fonction principale est la reconnaissance des COUPS ; les diagrammes sont auxiliaires.
  Prochaine étape = figurines / coups (point 5 de « À faire »), pas d'autre polissage des diagrammes.

## Figurines : mesure sur `PartiesFischer.pdf` p3 (OCR PaddleOCR-VL, `work/pf-3.json`)
- Pas de couche texte (scan). Figurines de l'OCR inutilisables : 1er tableau = toutes LAISSÉES de côté (`d3`, `b7`, `g5`,
  `fe1`, `e8` au lieu de Qd3, Bb7, Bg5, Rfe1, Re8) ; 2e tableau = symboles parasites cohérents pour T (☰) mais ♂/♀ pour
  deux cavaliers ; texte courant : même symbole ♠ pour un cavalier ET un fou (`18 ♠c3 ♠xg5`) ; `�`, `w`, `☑` ailleurs.
- Conclusion : l'identité de la pièce ne peut pas venir du texte OCR. Il faut lire les glyphes de figurine eux-mêmes.
- Plan proposé : (1) localiser par CV les glyphes figurine (composantes connexes à gauche d'un mot SAN, dans les blocs
  table/text de l'OCR) ; (2) classer en K/Q/R/B/N, soit classifieur entraîné (`~/Documents/Programmation/entrainement_ocr_echecs/
  {6class,glyphs}` existe), soit clustering par livre + vote de légalité (rejeu des coups depuis le diagramme) ;
  (3) injecter la lettre dans le SAN, valider par rejeu python-chess.

## Test du classifieur `6class` sur les figurines de PartiesFischer p3 (sonde `work/fig_probe.py`, jetable)
- Jeu `entrainement_ocr_echecs/6class` (6 classes K Q R B N NotAFigurine, ~10 000 glyphes 20x22 par classe) + RandomForest
  sur pixels 20x24 : sur les 13 premières figurines de la page (cellules des 4 tableaux) il répond NotAFigurine (0,5-0,9) pour
  12 sur 13 ; une seule dame trouvée. Il ne transfère donc PAS à ce livre (polices de figurines différentes).
- Les figurines sont des composantes connexes uniques (~28-36 px de large, 33-35 de haut, la tour est plus étroite : 20x29),
  donc la localisation par composantes à gauche d'un mot SAN est faisable ; seule la classification pose problème.
- Décision : regroupement par livre (k-means sur les glyphes candidats, 5 classes) + étiquetage par légalité des coups
  rejoués. Pas d'entraînement global.

## Regroupement de figurines par livre (spike `work/fig_cluster.py`, jetable) : ça marche
- Données : `PartiesFischer.pdf` 8 pages, 200 dpi (`pdftoppm -r 200`), OCR de toutes les pages (`work/ocr_all.py`, ~3 min,
  JSON dans `work/pfall/`). Candidats = premier glyphe de chaque cellule de coup des blocs `table` ; filtre : hauteur >= 30 px et
  encre < 45 % (les lettres sont grasses et denses) ; k-means k=5 sur pixels 40x48.
- Résultat : clusters PURS à l'oeil : fous (2), cavaliers (7), tours (8), « couronne simple » (5, sans doute rois),
  dames (7 dont 2 intrus : un `6` et un `b` passés dans le filtre). Total 29 candidats sur 58 (filtre un peu strict).
- Reste à faire : (1) localiser aussi les figurines des blocs `text` (coups en ligne, plus petits) ; (2) rejeter les lettres
  (intrus) ; (3) étiqueter chaque cluster K/Q/R/B/N par vote de légalité (rejeu depuis le diagramme) ; (4) injecter dans le SAN.

## Figurines dans les tableaux (`figurines.py`, fait pour les blocs `table`)
- `table_cells` : fenêtre de 40 px à gauche de chaque cellule de coup, tronquée au premier blob d'encre (`first_blob`, pour
  qu'une lettre voisine ne décale pas la distance). Pas de composante connexe seule : fragile si figurine collée à la lettre.
- Classification par EXEMPLES choisis par un humain une fois par livre (`work/picks.json` : `{"Q": [[page, "texte OCR"]], ...,
  "": [exemples de coups de pion/roque]}`), plus proche exemplaire (distance euclidienne sur pixels 40x48), refus > 11.
  Le k-means non supervisé a été abandonné : mélange les classes rares (fou avec roi) sur ~45 échantillons.
  Les pions sont des exemples négatifs : sans eux, les `d` ressemblent à des fous.
- Mesure sur PartiesFischer (8 pages, 45 cellules) : p1 `Nf6 Nc3`, p2 `Nc6 Bd3`, p3 (12/12 : Qd3 Bb7 Bg5 Rfe1 Re8 Rc8 Rac1 Nd5
  Ne4), p5 `Rxa7 Ne4 Ra6 Rd8 Rd3 Rxb6` plausibles. Seul manque connu : p8 `d2+` (Qd2+ lu comme pion, distance 13,5 ; les autres
  `Qd3+ Qc3+ Qb2+` sont justes). Pas d'exemple de ROI dans les tableaux : classe K jamais testée.
- Pièges : zsh ne découpe pas `$args` (utiliser bash -c). Usage : `figurines.py picks.json p-1.png p-1.json ...`.
- À faire : (1) rejeu python-chess qui corrige les cas comme `d2+` (pion illégal => pièce qui peut aller en d2 avec échec) ;
  (2) assembler la partie principale (tableaux + titres + texte courant) ; (3) blocs `text` (variantes en ligne) ; (4) `.chessbook`.

## Assemblage de la partie principale : constat (PartiesFischer, pages 1-8), rien d'implémenté
- Les coups de la ligne principale sont répartis entre : blocs `table` (coups bien alignés), blocs `text` en 2 colonnes
  (x~500 : numéros + coups blancs, x~1020 : coups noirs, ex. p4 `22 fx e3 23 xg2 24 e4!` / `xg2! d4 dis.+`), `paragraph_title`
  (`29 ©7+`) et fragments isolés (`xd5`, `e7`, `f6`, `c5`). Les figurines y sont perdues ou garbled, et il n'y a pas de cellules.
- Les variantes en ligne (`7...cxd4 8 exd4 ☠e7 ...`) forment la majorité des coups du livre : c'est là que la valeur se joue.
- Il faut donc un lecteur de lignes au niveau glyphe, indépendant de la structure `table` : (1) segmenter les lignes d'un bloc
  (projection horizontale), (2) segmenter les mots (écarts), (3) classer le premier glyphe de chaque mot par exemplaires
  (figurine / lettre / chiffre), (4) aligner avec les mots SAN du texte OCR, (5) rejeu python-chess. Les glyphes
  `~/Documents/Programmation/entrainement_ocr_echecs/glyphs/{digit,lowercase,uppercase,punctuation}` pourraient servir à lire
  les coups sans l'OCR (non testé).

## Figurines en ligne (`inline.py`, spike, rendement faible)
- Chaîne : lignes (projection horizontale, ligne >12 px) -> mots (écart >9 px à 200 dpi) -> premier blob du mot -> boîte
  serrée redimensionnée 32x40 -> plus proche exemplaire (mêmes `picks.json` que `figurines.py`, coupure 14) ; puis les
  symboles parasites de l'OCR (`GARBAGE_MOVE`) sont remplacés dans l'ordre par les lettres trouvées ; si les nombres
  diffèrent le bloc reste inchangé (REV).
- Vérifié juste à l'oeil sur 3 lignes de p2 (`Bc4 Be7 Re1 Nxd5 Bb5`, 5/5 sans faux positif) ; sur les 8 pages ~7 blocs de coups
  récupérés (p2 `7 Bc4 ... 12 Bb5`, p3/p4 `Position after ... Nb5!/Be4!`, p4 `Nd6`, p5 `33 Rc2`, p7 `47 Rg8 Rxa6 ... 48...Bb6`
  (dernier suspect : `Bb6` plutôt `Rb6`)) ; la grande majorité reste REV.
- Causes (diag `work/inline_diag.py`) : (a) faux positifs dans le texte sans coups (lettres capitales B/F/W/E... à distance <14 :
  `Prematurely forceful`, `Fairly typical` donnent 1-3 « figurines ») ; (b) rappel faible dans les blocs de variantes (p4 : 30 trouvées
  pour 44 symboles OCR ; p6 11/20 ; p7 8/17), car exemplars issus des seuls tableaux (taille/graisse différentes) ;
  (c) l'OCR omet parfois le symbole (`22 fx e3 23 xg2` : zéro symbole).
- Pistes : auto-apprentissage des exemplaires en ligne à partir des blocs OK ; rejeter les capitales par le contexte
  (un coup suit un numéro de coup) ; alignement par mot plutôt que par bloc ; filtre de légalité python-chess (le plus
  discriminant : `Bb6` illégal si aucun fou ne peut aller en b6).

## Filtre de légalité (`legality.py`, fait, testé sur cas synthétiques + 3 séquences réelles de PartiesFischer)
- `decode(board, [(lettre, texte)])` : lettre = classe devinée par le classifieur (`KQRBN`), `?` = figurine vue, classe inconnue,
  `""` = pas de figurine. Statuts : `ok`, `fixed` (lettre illégale, une seule autre pièce légale), `ambiguous` (plusieurs lectures
  légales : la plus fréquente N>B>R>Q>K est jouée, les autres listées), `illegal` (arrêt de la séquence). Un `+` imprimé doit
  réellement donner échec (`Kd2+` écarté devant `Qd2+`).
- Mesure : avec les lettres exactes du classifieur, les 3 séquences réelles (début de partie 1-10 du livre, variante `5 e4 Nxc3 ...
  Bb4+` de p1, variante `7 Bc4 ... 10 Re1` de p2) passent `ok`. Avec la classe INCONNUE (`?`) la légalité seule ne tranche pas :
  `xd5` = Nxd5/Qxd5, `e7` = Be7/Ne7/Qe7 -> `ambiguous`. La légalité sert donc de VETO/réparation sur les lettres du classifieur, pas
  de substitut. Et `f3` sans figurine vue reste pion : un cavalier oublié (`7 f3` = Nf3) n'est détectable que par l'image.
- Il manque encore : assembler les jetons (tableaux + blocs texte + fragments de colonnes) en séquences avec leur position de
  départ (diagrammes ou début de partie) ; c'est le travail suivant (`mainline.py`).

## PDF de Fabrice (`attaque_minorite_1.pdf`) : décodé + lecteur (nov. 2026)
- Le PDF est un document Word : texte réel seulement page 1 ; pages 2 = 6 diagrammes (déjà utilisés), pages 3-6 = CAPTURES d'écran
  d'un cours (coups en français `1.d4 Cf6 ... Tab1`, diagrammes minuscules à coordonnées inversées). Extraction : `pdfimages -png -p`
  puis agrandissement x2 (PaddleOCR-VL lit alors le français très proprement, `work/ocr_fab.py`).
- `french_moves.py` : C F T D R -> N B R Q K, variantes `[ ... ; ... ]` (pile + `;` = frère), rejeu depuis la position de départ.
  Les cases en prose (`pions a4 et b4`) sont ignorées : coup nu accepté seulement dans une suite avec numéro, ou avec `x`/pièce/
  roque/`!?`. Résultat : p3 77 coups 0 illégal (partie jusqu'à 33.Txc6), p6 66 coups 0 illégal (partie complète 1.e4...0-1),
  p5 122 coups 1 illégal (fin de texte). p4 : commence au coup 16 sans position de départ -> pas de coups (à lire sur un diagramme).
- `export_chessbook.py` écrit `work/fab/attaque_minorite.chessbook` (schéma `schema/chessbook.md` : pages, blocs, coups cliquables avec
  FEN, scans). PAS de diagrammes (`diagrams: []`) : les petits plateaux des captures ne sont pas encore lus.
- Lecteur Flutter (`lib/main.dart`, remplace le gabarit compteur) : `CHESSBOOK=chemin.chessbook flutter run -d linux` ; texte à
  gauche, coups cliquables (rouge = illégal), plateau `StaticChessboard` à droite. Pas de sélecteur de fichier, pas d'éditeur,
  pas de `corrections.json` ; non vérifié visuellement par Claude (pas d'accès à l'écran), seulement analyse + test + lancement.

## Lecteur Flutter : affichage Linux (nov. 2026)
- Après la mise à jour de Flutter 3.50 (même jour), la fenêtre Linux se dessinait décalée/réduite (coin 640x360, reste noir), y compris
  pour une app minimale (un seul `Text`) : défaut du moteur, pas du lecteur. Corrigé par `flutter downgrade` (version d'avant la mise à jour du jour ; ne pas remettre à jour sans vérifier) ;
  essais proposés : `--no-enable-impeller`, `--enable-software-rendering`, `flutter downgrade`.
- Vérifié visuellement par Laurent : texte à gauche, coups cliquables, plateau à droite ; la position après `8...Cf8` est exacte.
- Lecteur : bouton « Ouvrir » (file_picker, zenity sous Linux) ; plus de livre par défaut. Reste : corrections, éditeur, navigation clavier.

## Livre complet de Fabrice (`build_fabrice.py`, nov. 2026)
- `cd pipeline && .venv/bin/python build_fabrice.py` écrit `work/fab/attaque_minorite.chessbook` : p1-2 texte réel (`pdftotext -bbox-layout`),
  p2 : 6 diagrammes lus (autocrop + fenify-ft + orientation, confiance 0,999 ; d1-d2 identiques aux FEN vérifiées, d3-d6 retournés
  car noirs en bas), p3 77 coups, p4 42 coups (départ = position après 16.Te3 de la partie de p6 : même partie), p5 122 (1 illégal), p6 66.
- Les petits diagrammes des captures p3-p6 ne sont PAS lus ; `attaque_minorite_2.pdf` (8 p.) et `_3.pdf` (13 p.) existent aussi.
- Pièges : `pdftohtml` écrit des jpg à côté du PDF (jamais l'utiliser sans `-i`) ; `read_fen` : l'indice de case fenify 0 = a1.
- Lecteur : étiquette `3. Cf3` / `2... d5` (numéro déduit du FEN, texte = coup imprimé), diagrammes cliquables sous le texte.
- Mise en page fidèle (lecteur) : chaque bloc de texte et chaque image est positionné à son `bbox` d'origine (Stack à l'échelle de la page),
  police estimée par l'aire du bloc et la longueur du texte (`sqrt(w*h/(len*0.62))`) : approximatif, peut déborder du cadre.
  Les images vues par l'OCR (petits échiquiers des captures p3-p5, `pN_fK.png`) sont gardées à leur place, FEN non lue (`fen: null`).
  Pas encore : gras/italique/couleurs du livre, filets, numéros de page ; le fac-similé (scan en fond) n'est pas affiché.

## Erreur de lecture p2_d5 (signalée par Laurent)
- Pion noir b5 (case jaune + pointes de flèches) lu DAME à 98,7 % par fenify-ft (2e choix : fou ; le pion n'est pas dans le top 2) : seuil de
  confiance inutile. Corrigé à la main dans `build_fabrice.py` (`CORRECTIONS`, `reviewed: true`). C'est l'erreur (0,0,1) connue du jeu de test (img-008 g4).
- À faire : mécanisme de corrections dans le lecteur (`corrections.json`, clic droit : éditeur de position) ; et entraîner avec des flèches/surlignages
  qui recouvrent la pièce (pointes rouges sur la case voisine) pour corriger la cause plutôt que le symptôme.

## Page 5 de Fabrice : texte mal placé (corrigé)
- Cause : PaddleOCR-VL a mis le texte de la colonne de droite (27...a5 ... 30...axb3) à la FIN du bloc du bas à gauche et laissé le bloc de droite
  VIDE. Les coups étaient lus une fois (rien de perdu) mais le texte était dessiné hors de son cadre. `reocr_empty.py` ré-OCRise les blocs
  `text` vides ET retire le doublon du bloc précédent (sans cette coupe : coups lus deux fois, 2 illégaux). Appliqué à p5 ; p3, p4, p6 sans bloc vide.
- Le petit échiquier de gauche de p5 est un bloc `chart` (pas `image`) : l'export garde maintenant les deux.
- Police du lecteur : démarre à 80 px et réduit jusqu'à tenir dans le cadre (l'ancienne estimation ne faisait que réduire, d'où un texte trop petit).
- À surveiller sur les autres livres : bloc vide = texte déplacé dans le bloc voisin.

## `make_chessbook_cli.py` : programme générique PDF -> .chessbook (nov. 2026)
- Remplace `build_fabrice.py` (supprimé : positions en dur) ; `french_moves.py` renommé `moves.py` (option de langue fr/en). Voir le README
  (installation du venv par `pipeline/setup_venv.sh`, options, reprise, corrections conservées).
- Vérifié sur `attaque_minorite_1.pdf` : coups IDENTIQUES au livre fait à la main sur les 6 pages (p3 77/0 illégal, p4 42 avec départ trouvé seul
  = position de p6 au ply 31, p5 122/1, p6 66/0), diagrammes de p2 identiques (la correction `p2_d5` reste valide). Les plateaux des captures p3-p5
  sont maintenant lus : p4 2/2 et p5 2/2 retrouvés dans la partie (`matches_move`), p3 : d1 à 1 case près (tour a8 lue dame), d2 faux (cadre mal
  aligné par `autocrop` : ambiguïté d'une case sur un damier périodique) : signalés par l'absence de `matches_move`.
- Nettoyage OCR généralisé (`dedupe`) : un bloc qui répète à sa fin le début d'un bloc suivant est coupé ; vu sur p3 à 200 dpi (22.Tb6...33.Txc6 lus
  deux fois -> 2 illégaux) et p5. Blocs `text` vides : ré-OCR sur un recadrage.
- Ids : plateaux `pN_dK`, autres images `pN_iK` (logos, chiffres) ; la numérotation des plateaux ne dépend pas des autres images.
- Pas fait : figurines ; `uv.lock` n'a pas été régénéré (la résolution `uv lock` dépasse 2 min : lancer `uv sync` sur la machine, qui le fait) ;
  autocrop à améliorer (ambiguïté d'une case) ; PDF de Fabrice 2 et 3 non traités avec le programme générique.

## Corrections de rendu (nov. 2026, retours de Laurent)
- p1 de Fabrice : chevauchement = image recadrée dans le RENDU de la page (contient aussi le texte, redessiné par le lecteur). Pages à couche texte :
  l'image intégrée est maintenant extraite du PDF (`image_blocks`, pypdfium2 `get_bitmap(render=True)`, RGBA).
- p5 : `a3=` (signe `=` collé à un coup) n'était pas reconnu : le coup 30...a3 de la variante est lu (123 coups). Regex : `=` autorisé si non suivi d'une lettre/chiffre.
- p5 bas droite : police mesurée avec les coups en GRAS (identique à l'affichage) pour que les blocs riches en coups ne débordent plus.
- Zoom : « Page entière » existe (toute la page visible) ; pas de bouton pour masquer l'échiquier (Laurent : ok pour page entière).

## Règle générique anti-chevauchement (lecteur) + durcissement (nov. 2026)
- Au lieu de rustines par page : la police d'un bloc est la plus grande qui tient dans son cadre ET qui ne dépasse pas le haut de tout bloc/figure
  situé en dessous (même colonne, démarrant dans les 40 % bas du cadre ; sinon c'est une figure habillée par le texte : ignorée). Mesure avec les
  coups en gras. Reste approximatif : un fac-similé (scan en fond + coups cliquables) serait fidèle à coup sûr mais exige les boîtes MOT par MOT,
  que PaddleOCR-VL ne donne pas.
- Revue de sécurité : images intégrées d'un PDF non fiable : taille lue AVANT décodage (`get_px_size`), plafond 40 Mpx et 60 images par page,
  miniature 4000 px, `Image.MAX_IMAGE_PIXELS` explicite. Non traité : page de dimensions énormes (pdftoppm) ; `--dpi` borné par l'utilisateur.

## attaque_minorite_2.pdf (retours de Laurent, nov. 2026) : causes et correctifs
- Pages 4-7 « aucun coup » : (1) p8 contient DEUX parties à la suite, traitées comme une seule -> la 2e perdue ; correctif : un « 1. » suivi d'un coup,
  alors que des coups ont déjà été joués, démarre une nouvelle partie (`moves.replay`). (2) variante donnée SANS crochets dans le commentaire
  (« Si 24.Fxd5 les Noirs ») : le rejeu mourait au 1er coup illégal ; correctif : après un coup numéroté illégal, reprise au prochain numéro de coup
  attendu dont le coup est légal. (3) critère d'acceptation d'une position de départ trop strict (5 % d'erreurs) -> `max(2, bons // 8)`.
- p8 « 26.Td2 » ambigu (deux tours peuvent y aller, le livre ne précise pas) : `_disambiguate` choisit le candidat après lequel les coups suivants
  restent légaux (`Rdd2`). Résultat p8 : 168 coups, 0 illégal (2 parties complètes).
- Pages 1-3 (couche texte) : un bloc par LIGNE (boîte exacte de chaque ligne, donc tailles et positions fidèles) au lieu d'un bloc par paragraphe ;
  p2-p3 n'ont aucun coup (théorie numérotée « 1. Paralyser... ») : l'avertissement « NO START POSITION » était faux (`has_moves`).
- Résultats : p4 43 coups (1 illégal = variante sans crochets), p5 56 (5 illégaux : colonne de droite qui reprend une variante ouverte sur l'autre
  colonne), p6 19, p7 39, p4-p5 diagrammes confirmés par la partie (3/3 et 2/2) ; p6-p7 diagrammes lus mais non retrouvés dans la partie (à vérifier).
- Diagrammes : un recadrage « anneau extérieur » (préférer le carré dont l'extérieur n'alterne pas) a été ESSAYÉ puis retiré : moins bon (confirmés 5 -> 4 sur
  attaque_minorite_2). Retenu : `candidate_boxes` (meilleur carré + 8 décalages d'une case) et choix de celui dont la lecture est une position RÉELLE
  de la partie (positions de tous les coups de toutes les pages). Confirmés : attaque_minorite_2 8/11 (p4 3/3, p5 2/2, p6 1/3, p7 2/3), attaque_minorite_1
  p4 2/2, p5 2/2, p3 0/2 (positions peut-être absentes de la partie). Les non confirmés restent à vérifier à l'oeil (pas de `matches_move`).
- Fichier produit : `pipeline/work/attaque_minorite_2.chessbook` (`make_chessbook_cli.py ... -o work/attaque_minorite_2.chessbook`).

## Fidélité de mise en page des pages à couche texte (nov. 2026, retour de Laurent sur attaque_minorite_2 p1-p3)
- Constat (rendu réel obtenu par `test/render_page_test.dart`, polices Noto chargées : `BOOK=... PAGES=1,2,3 flutter test test/render_page_test.dart --update-goldens`
  puis lire `test/render/pageN.png`) : texte sur fond blanc, sans formes ni couleurs = trop loin de l'original (cadres, boîtes rouges, flèches, ovale).
- Correctif : pour les pages à couche texte, `strip_text` retire les objets texte du PDF (pypdfium2 `remove_obj`) et rend la page SANS texte = fond
  (`backgrounds/pN.png`, clé `background` de la page) ; couleur (`FPDFPageObj_GetFillColor`) et gras (nom de police) de chaque ligne -> `style` du bloc.
  Le lecteur dessine le fond, les images en zones cliquables transparentes, puis le texte par-dessus (centré dans sa boîte de ligne).
- Deux bugs de mesure corrigés au passage : (1) la police était mesurée avec le style du contexte AU-DESSUS du Material (pas celui de l'affichage) ;
  (2) `letterSpacing` du thème (0,25 px, non proportionnel) -> mis à 0, plus 2 % de marge de largeur.
- Pages OCR (captures) : pas de fond (le texte est dans l'image) ; rendu = texte repositionné, sans gras/filets du livre.

## Fac-similé : la page d'origine + zones cliquables (nov. 2026, demande de Laurent : « les livres diffèrent trop des originaux »)
- Chaque coup du `.chessbook` a `rects` = [x, y, w, h] sur `scans/pNNNN.png` (une par ligne couverte). `wordboxes.py` : pages à couche texte = boîtes des mots de
  `pdftotext -bbox-layout` (stockées par ligne : `words`) ; pages scannées = 2e OCR classique (PP-OCRv5, `return_word_box=True`, cache `work/<pdf>/ppocr/pN.json`) dont
  le texte, par bloc, est aligné caractère par caractère (difflib) sur celui de PaddleOCR-VL ; un coup n'a de zone que si >= 60 % de ses caractères sont alignés.
- Mesure : attaque_minorite_2 p4 43/43, p5 49/56, p6 19/19, p7 39/39, p8 168/168 ; attaque_minorite_1 p3 77/77, p4 42/42, p5 123/123, p6 66/66.
  Vérifié à l'oeil sur p4 (rectangles dessinés sur l'image) : exact, y compris variantes entre crochets.
- Lecteur : fac-similé par défaut (bouton page/image pour basculer vers le texte reconstitué) ; fichiers du zip lus à la demande (`Book.file`, cache de 12).
- Reste : coups non localisés (p5 de _2 : 7) restent non cliquables en fac-similé (cliquables en mode texte) ; seule la hauteur d'une ligne est couverte, les
  coups coupés en fin de ligne n'ont pas de zone de continuation précise.

## Diagrammes : recherche fine du recadrage guidée par la partie (nov. 2026, retour : p3 d1 et d2 de attaque_minorite_1 faux)
- Cause : le modèle lisait PARFAITEMENT (0 case fausse) avec le bon recadrage ; l'autocrop était décalé d'une case ET de ~11 px (damier périodique), ce que les décalages
  d'une case entière ne couvraient pas. La position vraie (lue à l'oeil) est celle de la partie après 21...bxc6.
- Correctif générique : si aucun des 9 recadrages (meilleur + décalages d'une case) ne donne une position de la partie, `dense_boxes` (pas d'un tiers de case sur +-1,6 case, 3 tailles)
  est essayé par lots (`read_boxes`, GPU si dispo) ; la 1re lecture qui EST une position de la partie gagne. Sinon la lecture du meilleur carré est conservée.
- Résultat : plateaux retrouvés dans la partie : attaque_minorite_2 p4 3/3, p5 2/2, p6 3/3, p7 3/3 ; attaque_minorite_1 p3 2/2, p4 2/2, p5 2/2.
  Limite : un diagramme qui montre une position absente de toute partie (variante) garde la lecture du meilleur carré, sans confirmation.
- Zones cliquables trop étroites (retour de Laurent) : (1) `span` d'un coup inclut maintenant le numéro de coup collé (`23...Fxd5`, `29.axb3`), comme le gras du livre ;
  (2) le lecteur élargit chaque zone de 0,22 x la hauteur de ligne de chaque côté. Vérifié sur p4 de attaque_minorite_2 (rectangles dessinés sur l'image).

## Page 5 de attaque_minorite_2 : variantes qui ne vont pas au bout (retour de Laurent) + trait des diagrammes (nov. 2026)
- Cause des 5 coups rouges de p5 : (1) l'OCR répétait la fin de la colonne de gauche au début de la colonne de droite avec des espaces différents (« 42.Txc3 » /
  « 42. Txc3 ») : `dedupe` compare maintenant SANS aucun espace ; (2) mentions de coups dans le commentaire (« par Th1 ») : un coup isolé illégal est ignoré, pas rouge ;
  (3) crochet fermant mal placé par l'OCR (« [42.Dd1??] Txe2+ 43.Dxe2 Dxb1 ] ») : un coup illégal juste après un `]` mais légal dans la variante qu'on vient de fermer la rouvre.
  Rouge = coup directement numéroté, ou coup de pièce/prise dans une suite numérotée ; jamais un simple mot de case (« c6 se trouve sous tension »).
  Régression évitée de peu : p3 de attaque_minorite_1 était tombée à 37 coups/4 rouges (règle trop large) ; revenue à 77/0.
- Résultats : am2 p4 43/1, p5 54/0, p6 18/0, p7 39/0, p8 168/0 ; am1 p3 77/0, p4 42/0, p5 123/1, p6 66/0 ; tous les diagrammes d'une partie confirmés par elle.
- Trait des diagrammes : `trait.py`, rond à côté du plateau (hors du cadre OCR : cherché sur la page entière) ; EN HAUT (rang 1) = Blancs, EN BAS (rang 8) = Noirs, creux/plein
  sans importance (anneau fin et pâle). Validé 17/17 sur les diagrammes dont le trait est donné par la partie. La partie prime ; le rond sert pour les autres
  (`side_source`: game | dot). Le lecteur affiche « Trait aux Blancs/Noirs » sous l'échiquier.

## 2 janv. 2027 : encadrés jaunes
- Laurent : les grands encadrés jaunes (titres, « Méthodes », « Conseils ») sont des repères, aucun coup à jouer (`flag_boxes`). Les petites étiquettes jaunes sous les diagrammes restent jouables.
- Au test, 0 rouge : Set1/5, Set2/1, Set2/2, Set2/7 (nouveau PDF intact fourni par Laurent). Installés et commités. Pas de passe complète.
- Restent des rouges : Set1/3 (18), Set2/6 (11), Set1/6 (7), Set1/4 (3), Set1/11 (1).
- Set1/3 : 0 rouge. Deux causes : une ligne écartée par `add_orphans` (1 px de chevauchement avec la précédente), et une ')' en trop dans un crochet. Restent : Set2/6, Set1/6, Set1/4, Set1/11.
- Set2/6 : 1 rouge, erreur du livre (p2 « 17.Fxd3 d5 Te8 »). Causes corrigées : coup cité avec un mauvais numéro, coup blanc perdu dans une colonne lue en tableau. Restent : Set1/6, Set1/4, Set1/11.
- Set1/6 : 0 rouge (idées enchaînées « Dd8 ou Dc7 suivi... » jouées à tort ; « ; » après une variante sans crochets). Restent : Set1/4, Set1/11.
- Set1/4 : 0 rouge (question répétée prise pour un doublon ; « ∓] » lu « 1 »). Reste : Set1/11.
- Set1/11 : 0 rouge (« le coup Rb8 suffisait » joué à tort). Les deux dossiers sont faits ; prochaine étape : passe complète (demander avant). L'anglais seulement si son résultat est correct.

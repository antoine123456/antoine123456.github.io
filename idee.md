## Règles

-> n'oublie pas de mettre à jour les README et les images du README.

-> règle ajoute les modifs de mécanisme à l'aide (retenu : chaque changement de mécanisme met aussi à jour le mode d'emploi, et sa version italienne)

-> classe les idees pending dans les categories suivantes

-> tags : @v1 @v2 @plus-tard = la version (milestone GitHub de l'issue) ; @volet1…4 = le volet de Paul Nation (label GitHub : 1 Comprendre, 2 Produire, 3 Langue, 4 Fluidité) — filtres du kanban

-> Gantt (G dans le kanban) : Claude écrit le plan de chaque demande sous « ## Plan » (une carte par étape, gantt: début-fin en créneaux), passe la carte en [_] avec at: x% puis [X] à mesure ; start = le début de la demande en cours
- agents: claude, toi
- unit: 1 min
- start: 2026-11-27 11:11


## Tags

Les tags du fichier, un par ligne du tableau : ajoute une ligne pour en créer un. F1 → « Tasks: Run Task » → « Tags → snippets » les propose ensuite en tapant @ dans les fichiers Markdown (tags_snippets.py).

| tag | description |
|---|---|
| @v1 | version 1 : l'app actuelle (milestone GitHub v1) |
| @v2 | version 2 : la version servie avec comptes et tableau de bord (milestone v2) |
| @plus-tard | idée gardée, pas pour maintenant |
| @volet1 | Paul Nation, volet 1 : comprendre (input compréhensible) |
| @volet2 | Paul Nation, volet 2 : produire (écrire, parler) |
| @volet3 | Paul Nation, volet 3 : la langue elle-même (vocabulaire, grammaire) |
| @volet4 | Paul Nation, volet 4 : la fluidité (aller vite sur ce qu'on sait) |
| @feature | une fonction nouvelle |
| @bug | quelque chose qui ne marche pas comme prévu |
| @helmoltz | le paquet 🌊 Helmholtz |
| @kanban | l'outil kanban-terminal |
| @mechanic | l'algorithme de révision : notes, intervalles, file des cartes, nouvelles par jour, temps estimé |
| @ankiterm | la version terminal (trainer.py, commande ankiterm) |
| @other | hors de l'app : outils, VS Code, réglages de l'ordinateur |
| @question | une question à laquelle répondre (pas de code) |
| @claude | le travail de Claude (une ligne du Gantt) |
| @toi | ce que tu fais toi-même (une ligne du Gantt) |
| @improve | une amélioration de ce qui existe |
| @monpetitcarnet | tes expressions à toi : l’étiquette 🏷 « mon petit carnet » du Vocabulaire |
create a whole new repo for everything related to campaign 9 (script, results). create a kanban-terminal file

## Idées

- [ ] faire une page de connection login / mot de passe donc il me faudra un serveur (#9) @v2
- [ ] donner acces aux étudiants, moi j'ai un tableau de bords montrant les progres de chacun, peut êter envoi de notifications automatique de réviser (#10, #11) @v2
- [X] toggle type mode (menu ⌨️ Saisie / 🃏 Normal / 🎧 Dictée) @v1
- [ ] pour le moment mettre dans cette version serveur uniquement les arbres (#14) @v2
- [ ] lets create another repo to create the served version call it reconnaissance (#63) @v2
- [ ] where can i host it with a domain name for not so much money ? (#13) @v2
- [ ] that served version would have the same default decks and instead of import json just put the link or the full the apkg (there s online available decks on the anki website) (#12) @v2
- [ ] the added apkg would then be stored on my server, add on the dashboard the possibility to limit that (#12) @v2
- [ ] potentially i would only require a database, what would be the tradeoff with a server? (#13) @v2

- [X] timer pour passer en différent tag de la carte si trop attendu (feature présente dans anki je crois) (#54) @v1 @mechanic

conjugaison:
- [X] integrer un tableau de conjugaison avec les radicaux, les terminaisons en gras ou d'une autre couleur pour comprendre la construction et pour les diférents sujets: (#51, #53 : tableau en overlay en maintenant F1, terminaisons en couleur, personne demandée surlignée ; carte « À revoir » si affiché) @v1 @volet3
laisse moi encore reflechit
futur ser
yo ser e
tu ser as
el ser a
[...]

- Estoy aprendiendo

- [X] avoir les tables de conjugaison dans la partie explorateur de conjugaison (#55) @v1 @volet3

- [X] sliders pour limites journalieres (#56) @v1 @mechanic
- [X] slider pour le nombre de croix acceptables (#56) @v1
- [X] limites de nouveau mot par jour (#56) @v1 @mechanic
- [X] temps de révision par jour (#57) (va avec le timer et peut être calculer un temps esperance par carte donc calculer le nombre de cartes à présenter - par exemple je veux réviser pour 10 minutes, en général je met 40secondes à apprendre une nouvelle et j'oublie tant de cartes (calculer une estimation par carte: si je propose cette carte, elle est souvent oublie ou il prends du temps pour repondre donc prends en compte dans la duree d'entrainement) qui me font perdre 10 secondes donc il faut présenter tant de cartes aujourd'hui à réviser - et moins de cartes si ça fait plusieurs jours sans réviser car on aura les souvenirs moins frais par contre on prendra ainsi plus de temps à apprendre, il faudrait en parler de ce mecanisme dans les presentation de l'application) @v1 @volet4 @mechanic
- [X] afficher un petit timer une minute (#58) (je crois que anki fait ça, afficher en plus de la barre de progression des cartes une barre du temps qui défile pendant le temps de révision demandé) @v1

- [X] faire une liste de nouveautées dans info (changelogs) (#59) @v1

- [ ] pour la version avec base de donnée, laisse moi choisir qui à accès à quel deck (#60) @v2

- [X] dans grammaire, mettre en pause l'affichage des tags apres la reponse (#61) @v1 @volet3
  - en pause : l'affichage des étiquettes après la réponse sur Grammaire — à réactiver paquet par paquet (voir features_par_paquet.csv)

- [X] un mode plein écran (#62) @v1

- [X] de la même manière que les arbres, afficher les tags, pour notemment choisir uniquement des cartes sans phrases par exemple. peut être même créer un deck avec uniquement du vocabulaire et sans phrases ? (#71 : deck « Vocabulaire espagnol ») @v1 @volet1
rendu complet :
- [X] phrases d'exemple pour les mots qui n'en ont pas (≈ 61 %) — en écrire avec mon vocabulaire (à relire) ou attendre de nouvelles cartes-phrases (#68) @v1 @volet1
  - 1394 phrases écrites (vocab_phrases.tsv, fr + it) → 2076 mots sur 2109 ; 🔊 par la voix du navigateur ; à relire avec 📝 Relecture / F6
  - pourquoi certaines cartes n'en ont pas : les phrases viennent uniquement des cartes-phrases du paquet Espagnol (rien d'inventé) ; 682 mots sur 2109 en ont une
- [ ] images pour les mots concrets, vérifiées une par une (#69) @v1 @volet1 @plus-tard
- [ ] pareil pour les images, inspire toi de refold mandarin pour les mots abstraits: je voudrais que toutes les cartes aient une image (#134 : approche à choisir) @v1 @volet1 @plus-tard


- [X] 51. retire "v connu" garde juste "v" (boutton permettant de mettre des parties du maquet en mode "déja appris") (#113) @v1
- [X] 52. ajoute un deck "vocabulaire perso" avec un icône "+" permettant d'ajouter ses propores cartes: fait apparaître un modal avec deux cases pour l'ajout par exemple. (#114) @v1

- [X] combo d'enchaînement avec un affichage et des animations comme dans les jeux de combat japonais (jour d'affilé, mot deviés d'afilée, voir killstreak.png) seulement en affichage ordinateur dans la marge ou en superposition "fuzzy" entre le cadre de la carte et les marges verticales (#117) @v1
- [X] fantôme en lecture seule sur les données d'un utilisateur : `?fantome=chiara` (rien n'est écrit) ; chiara remise à zéro, y compris dans son navigateur (#122) @v2
- [X] calculer selon la place si l'image du verso va à côté ou en dessous du texte (#124) @v1
- [X] plus généralement, éviter tout affichage à moitié caché (bouton à moitié hors de l'écran) — propositions à valider (#124) @v1
- [X] combo des erreurs à droite de la carte (erreurs sur la carte, cartes ratées d'affilée) + tremblement de la carte (#125) @v1
- [X] boutons du bas qui s'illuminent à l'appui de la touche + petite animation (#126) @v1
- [X] animation quand un mot est juste ; le réglage s'appelle « Animations et combos » (#127) @v1
- [X] combo posé à cheval sur le bord de la carte (« fuzzy », capture du 5/11) (#128) @v1
- [X] {délais de transition}: réglage de la durée de transition à la fin (une fois la réponse entrée) d'une carte (choix de mettre "délais auto" corespondant à la fin de l'audio de la carte) -> le délais de transition actuel est parfait pour la relecture des cartes nouvelles: soit mettre une option avec ce nom là qui sera attribué à toutes les cartes, soit attribuer automatiquement ce délais aux nouvelles cartes et passer plus rapidement quand il s'agit d'une carte déja sue (si la carte a été mal répondue alors lui attribuer le délais de transition "nouvelle carte") (#130 : ⚙ « Délai avant la carte suivante » Auto / Toujours lent / Toujours rapide) @v1
- [X] transition des cartes comme des pages d'un ephéméride qui s'arrachent ou des cartes d'un decks qu'on fait tomber (transition avec fade out ou dezoom ?) soit en bas à gauche si c'est "a revoir", en bas à droite pour "correct", en haut à droite pour "facile" en haut à gauche pour "difficile"-> en conséquence inverser les côtés des combos: droite bon gauche mauvais (#133) @v1
- [X] Kanban de idee.md : kanban.py → kanban.html (#129) @v1
- [X] ↳ kanban terminal : un clic sélectionne la carte, un clic sur la carte sélectionnée ouvre le détail @v1
- [X] mode muet : icône 🔊 / 🔇 sur la ligne de ⛶ (#135) @v1
- [X] « type d'entrée » et « complet » déplacés dans ⚙ Réglages, ⚙ aussi pendant la révision (#136) @v1
- [X] volets de Paul Nation en labels GitHub, versions en milestones : chaque issue a les deux (#137) @v1
- [X] ↳ créer les labels volet1…volet4 (#137) @v1
- [X] ↳ issues des milestones « Volet N » → milestone v1 + label voletN (#137) @v1
- [X] ↳ idee.md : @voletN → @v1 @voletN (#137) @v1
- [X] si la carte ne tient pas à l'écran : essayer dans l'ordre l'image à côté, une image plus petite, un texte plus petit (#139, généralise #124) @v1
- [X] ne jamais passer sous la barre du bas : ce qui dépasse défile dans la carte, avec un dégradé en bas qui montre qu'il y a une suite (#140) @v1
- [X] réponse longue : la taille des cases s'ajuste pour que tous les mots tiennent sur une ligne (#141) @v1
- [X] téléphone : la phrase et l'image du verso repliables (« ▸ phrase », « ▸ image ») (#142) @v1
- [X] les temps d'affichage peuvent être "longs" après la réponse mais la transition doit être plus dynamique (fade out rapide) et affichage de la nouvelle carte immédiat avec un effet d'apparition du fond de l'écran de même direction artistique que les combos (#143) @v1
- [X] n'affiche pas "2 jour d'affilé" sur les carte, peu être sur la page principale (#144) @v1
- [ ] automatiser : à l'enregistrement de idee.md (signal -> go), Claude traite les pending tout seul — mis de côté (#145) @plus-tard
- [X] clear chiara s progression — progression seule, paquets gardés (#146) @v2
- [X] fantome test dec should reset after each use (#147) @v1
- [ ] chansons : combos et animations (plus tard) (#152) @v1 @plus-tard
- [X] plusieurs sens au recto : un « / » fixe entre les cases de chaque sens (#154) @v1
- [X] Vocabulaire : davantage de noms communs — animaux, lieux, actions, personnes ; pièges et conjugaison restent dans Grammaire (#156) @v1 @volet1
  - ajoutés : 20 animaux, 15 métiers, la plaza, la panadería, dormir, romper, coser ; lieux et actions courants étaient déjà là
- [X] kanban terminal : suit le thème de VS Code (jour / nuit), T pour basculer @v1
- [X] kanban terminal : @plus-tard l'emporte sur les autres tags, la carte devient discrète @v1
- [X] onglet / fenêtre hors focus : le chronomètre s'arrête (#158) @v1
- [X] vocabulaire pro : graphique de la fréquence d'usage des mots espagnols, puis un paquet jusqu'à une rareté choisie (#161, avec #156) @v1 @volet1
- [X] ↳ « Mots fréquents » n'est pas un paquet à part : ses mots rejoignent les niveaux du Vocabulaire (#170) @v1 @volet1
- [X] ↳ étape 1 : les mots absents jusqu'au rang 3 000 (sans Grammaire, regroupés par mot du dictionnaire), sens fr / it, phrase d'exemple ; notes de changement : comment le paquet est fait (#161) @v1 @volet1
- [X] ↳ Vocabulaire : mots fréquents des rangs 3 001–4 000 (244 mots, niveau 5) (#161) @v1 @volet1
- [X] ↳ Vocabulaire : mots fréquents des rangs 4 001–5 000 (242 mots) (#161) @v1 @volet1
- [X] ↳ Vocabulaire : mots fréquents des rangs 5 001–6 000 (278 mots) (#161) @v1 @volet1
- [X] ↳ Vocabulaire : mots fréquents des rangs 6 001–10 000 (1 077 mots, en 4 tranches) (#161) @v1 @volet1
- [X] ↳ Idées vocabulaire — constructions différentes du français : se + verbe (referirse), soler, haber, inversions, « a … el … » → Grammaire, 28 cartes (#171) @v1 @volet3
  - construction "se [...]" ex: se référer: referirse
  - construire des phrases avec "j'ai l'habitude" : verbe soler
  - construction "avoir l'habitude de.."
  - utiliser: essayer, s'entrainer, apprendre
  - construction "a [...] le ..."
  - utilisation de "haber" : hemos...
  - construction question "tu que crees" (inverser l'ordre ?)
  - construction inversion: nous pouvons toujours parler du temps (siempre podemos hablar del tiempo) (grande qqch -> qqch grand)
  - constructions differentes du francais (por todas partes)
- [X] ↳ Idées vocabulaire — mots utiles : mois, jours, mots de liaison, faux amis, mots très différents du français, paires (ver / mirar, ser / estar) → déjà presque tous dans le Vocabulaire ; ajoutés : mots de liaison, faux amis, ratito, por todas partes ; étiquettes « faux ami » et « mot de liaison » (#171) @v1 @volet1
  - mois, jours de la semaine
  - faux-amis (porpocionar != proportionner, gracioso ...)
  - mots tres differents du francais (descansar -> se reposer, de repente -> soudain, darse cuanta
  - hecho
  - ver/mirar
  - es/esta/estar
  - presumir
  - mots de liaison: entonces ...
  - salir mal
  - darse cuanta
  - ratito
- [X] ↳ « c'est juste » : « solo es » ou « es solo » — les deux sont justes ; « c'est exact » = es correcto / tienes razón (réponse dans la conversation du 9/11) @v1 @volet3
- [X] fiche de paquet avant la révision, comme Anki : nouvelles / à repasser / à réviser, description, objectif, comment il a été fait (#168) @v1
- [X] ↳ un petit graphique sur la fiche des paquets de vocabulaire : pourquoi ces mots (part des mots entendus couverte) (#161) @v1
- [X] ↳ le point « toi » sur ce graphique : ta couverture actuelle ; la ligne « toi » de la page de fréquences est gardée (#169) @v1 @volet1
- [X] mode « nombre de cartes » : temps restant estimé affiché pendant la révision (#162) @v1
- [X] combo : couleur, forme et taille changent à mesure qu'il monte (#164) @v1
- [X] fenêtre « Nouveautés » depuis la dernière ouverture : phrases simples, mots clés en gras, macarons de catégorie, français et italien (#165) @v1
- [X] mode temps : la barre bleue affiche aussi le temps en chiffres (#166) @v1
- [ ] statistiques des combos : hits et erreurs (#160) @plus-tard
- [X] explorateur : progression en couleur, remplissage de gauche à droite (#175) @v1
- [X] explorateur : mode pré-tri par glissement, gauche = jeter, droite = « facile » (#176) @v1 @volet1 @mechanic
- [X] endormir des paquets ; Antoine : tout sauf Grammaire et Vocabulaire (#178) @v1
- [X] téléphone : toucher pour voir la réponse, puis glisser pour noter (gauche à revoir, droite correct, haut facile, bas difficile, avec résistance) (#180) @v1
- [X] garder la séance en cours d'un appareil à l'autre (graine du jour + avancée sauvegardée) (#181) @v1 @mechanic
- [X] téléphone : boutons de note aplatis, compteurs en haut près de la barre, barre fine, toucher gauche/droite du recto = indice/réponse (#182) @v1
- [X] kanban-terminal : x lance Claude sur la carte choisie, X sur Pending (#185) @v1
- [X] fiche du paquet : durée estimée de la séance en mode « nombre de cartes » (#186) @v1
- [X] 📝 relecture : ↑ éditer la carte, ↓ la retirer (#187) @v1
- [X] 🔍 liste : une ligne par carte, clic → relecture, en-tête fixe, tags en menu déroulant (#188) @v1
- [X] ↳ une ligne par carte, mots coupés (…) (#188) @v1
- [X] ↳ clic sur une ligne → relecture, même position liste ↔ carrousel (#188) @v1
- [X] ↳ en-tête fixe en défilant (#188) @v1
- [X] ↳ tags dans un menu déroulant au bout de la recherche, avec sa recherche (#188) @v1
- [X] 🏷 vocabulaire : plus de tags (nature du mot, thèmes : animaux…) (#189) @v1
- [X] 🔍 explorateur : filtrer / trier par niveau de connaissance (#190) @v1
- [X] 🔍 explorateur : tout le haut reste fixe, nom du paquet sur la ligne des boutons (#192) @v1
- [X] 🗂 pré-tri : seulement les cartes jamais triées, changer d'avis, Ctrl/⌘+Z (#193) @v1
- [X] ✏️ modifier la carte : ajouter une photo (#194) @v1
- [X] 🗂 pré-tri : respecter le tag / la recherche choisis (#195) @v1
- [X] 🎉 session terminée : temps estimé et temps effectif (#196) @v1 @mechanic
- [X] ✏️ photos seulement par lien (#197) @v1
- [X] 🏷 vocabulaire : tag « transparent » (pareil qu'en français) (#198) @v1
- [X] 🖼 vocabulaire : images pour les animaux et les parties du corps (#199) @v1
- [X] 🚩 corrections des cartes marquées (más, aquí está, ya no) + réactivation dans Anki (#200) @v1
- [X] 🖼 vocabulaire : image pour la cabeza (#201) @v1
- [X] 🌊 paquet Helmholtz pour antoine (#202) @v1
- [X] 🌊 helmholtz : revoir la façon de demander les réponses, comme un paquet Anki de physique (#209) @v1 @helmoltz
- [X] 🌊 helmholtz : les nombres en chiffres (deux → 2) (#210) @v1 @helmoltz
- [X] 🌊 helmholtz : mode équation (λ = c/f) (#212) @v1 @helmoltz
- [X] 🌊 helmholtz : ordre d'apprentissage, prérequis (Neumann avant les cartes qui l'utilisent) (#213) @v1 @helmoltz @mechanic
- [X] 🌊 helmholtz : une ligne par équation (#214) @v1 @helmoltz
- [X] 🗂 kanban : tags par menu déroulant / autocomplétion, les plus fréquents en haut ; t = menu des tags par groupes (jalons, type, thèmes) (#211) @kanban
- [X] 🐶 vocabulaire : cris des animaux (ladrar…) (#203) @v1
- [X] 📅 accueil : heatmap des révisions à la place du combo des jours (#204) @v1
- [X] 🏷 vocabulaire : tag « objet » et images pour les objets (#205) @v1
- [X] ⌨️ maintenir Espace ne gardait pas le verso (carte ratée, verso simple, Espace enfoncé juste avant) (#207) @v1 @bug
- [X] ➕ raccourci pendant la révision : « ajouter au vocabulaire perso » (#208) @v1 @feature
- [X] 💻 version terminale minimaliste (recto, on tape le verso), branchée sur Firestore ; le nom choisi au 1er lancement (#215) @v1 @feature
- [X] 💻 terminal : vérification simplifiée (bonne réponse = correct, sinon à revoir, trois essais, sans choix de note), sans lien d'image (#216) @v1 @feature @mechanic
- [X] 💻 terminal : sans « encore n essais » ni « review / relearning », texte en retrait (#217) @v1 @feature
- [X] 💻 terminal : une seule des réponses possibles suffit (te → toi / à toi / te), pas de ✗ sur une réponse refusée (#218) @v1 @feature
- [X] 💻 terminal : la réponse d'une carte ratée est effacée (écran + historique) après Entrée, pour ne pas la recopier (#219) @v1 @feature
- [X] 💻 terminal : « ? » affiche la réponse et met la carte à revoir (#220) @v1 @feature @mechanic
- [X] 🇫🇷 → 🇪🇸 vocabulaire : l'inverse français → espagnol, mélangé (une nouvelle carte sur deux, après le mot vu), pas pour les mots transparents (#221) @v1 @feature
- [X] 💻 terminal : commande « ankiterm » (#222) @v1 @feature
- [X] 💻 terminal : dernier paquet par défaut (Entrée), « dump » = liste des cartes restantes, compteurs en haut après une erreur (#223) @v1 @feature
- [X] 💻 terminal et app : même ordre de cartes (même graine), on commence dans l'une et on finit dans l'autre (#224) @v1 @feature @mechanic
- [X] 💻 terminal : paquet par défaut = le dernier révisé, dans l'app ou le terminal (#225) @v1 @bug
- [X] 🔗 l'app à antoine123456.github.io/typeinanki, la racine devient une liste de liens (#226) @v1
- [X] 💻 terminal : après une erreur, « + » ajoute son sens aux réponses possibles de la carte (#227) @v1 @feature
- [X] 💻 terminal : mots clés « stats » (les trois chiffres) et « info » (mots clés + court guide) (#228) @v1 @feature
- [X] 💻 terminal : guide « info » en lignes courtes, mot clé « save » (#229) @v1 @feature
- [X] « après-midi » masculin ou féminin : « cette après-midi » accepté (app et terminal) (#230) @v1 @bug
- [X] 📖 vocabulaire : alguna vez = une fois / déjà (pas jamais), tanto = tellement / tant (#231) @v1
- [X] 💻 terminal : « + » demande confirmation avant d'ajouter un sens (#232) @v1 @feature
- [X] 🔗 page d'accueil : liens vers kanban-terminal et dirstat (vers les dépôts, en attendant leurs démos) @v1
- [X] 🔗 démo web de dirstat en ligne (antoine123456.github.io/dirstat/), l'accueil pointe dessus @v1
- [X] 🔗 démo web de kanban-terminal en ligne (antoine123456.github.io/kanban-terminal/, faite dans l'autre chat), l'accueil pointe dessus @v1 @kanban
- [X] ⏱ fiche du paquet : le temps de révision en grand, à droite des trois chiffres (capture IMG_1227 2) (#234) @v1 @feature
- [X] 🏷 section « Tags » dans idee.md (tag + description) et tags_snippets.py : F1 → « Tasks: Run Task » → « Tags → snippets », les tags proposés en tapant @ dans le Markdown, sans Claude (#235) @v1 @feature
- [X] 🐛 trouvé : les cartes du 📝 Vocabulaire perso ne se synchronisaient pas entre appareils (le dernier qui synchronisait gardait seulement les siennes) → corrigé, vérifié avec deux navigateurs (#233) @v1 @bug
- [X] 🗣 Vocabulaire : 25 phrases d'action courantes (te mantendré informado, te aviso, me encargo yo, ahora vuelvo…), tags « actions courantes » + « verbe » (le tag verbe existait déjà), niveau 3, aussi en italien (#237) @v1 @feature
- [X] 🏷 🔍 filtrer par plusieurs tags à la fois (une carte doit les avoir tous) ; tag « es→fr » (« es→it ») sur le sens habituel du Vocabulaire (#238) @v1 @feature
- [X] 🧹 ménage : kanban.py / kanban.html retirés d'ici, remplacés par kanban-terminal (#236) @kanban
- [X] 🏷 kanban-terminal : commande kanban-snippets, le script de snippets dans l'outil (tags des Règles « - @tag: … » ou du tableau « ## Tags »), README avec la tâche VS Code (issue 2 de kanban-terminal) @kanban @feature
- [X] 🗂 kanban-terminal : colonne « Fait », les tâches faites le plus récemment en haut (numéro d'issue, sinon celui de la carte au-dessus dans le fichier), démo web aussi (issue 3 de kanban-terminal) @kanban @feature
- [X] 🐛 trouvé (capture) : le terminal donnait 20 nouvelles cartes, l'app 50 → les réglages ⚙ sont synchronisés dans Firestore (le dernier changé l'emporte entre appareils), le terminal lit la même limite ; vérifié sur un utilisateur jetable puis effacé (#239) @v1 @bug @mechanic
- [X] 🏷 🔍 menu des tags : une seule colonne qui défile vers le bas (sur téléphone, une 2e colonne dépassait sur le côté) (#240) @v1 @bug
- [X] 🧪 kanban-terminal : la vue Tests (U) ne lance plus les tests toute seule, r les lance (issue 4 de kanban-terminal) @kanban @feature
- [X] 💻 terminal : mot-clé « tab » = le tableau de conjugaison du verbe et du temps (Grammaire), comme F1 dans l'app ; la carte passe « à revoir » (#241) @v1 @feature
- [X] 💻 terminal : plus d'écran effacé après une erreur ; la carte ratée revient seulement quand sa réponse est sortie de l'écran (d'autres cartes passent avant) (#242) @v1 @feature @mechanic
- [X] 💻 terminal : la bonne réponse en rouge après une erreur (comme le chiffre « à repasser » qui suit) (#245) @v1 @feature
- [X] 💻 terminal : « + = ajouter « … » » proposé dès la 1re erreur (#245) → mal compris, annulé : de nouveau seulement après la carte ratée (absent si on passe par « ? » sans réponse fausse) ; + marche quand même à chaque essai @v1 @feature
- [X] 💻 terminal : mot-clé « temps » = temps restant ; aussi affiché avec les cartes restantes (« 2 7 58 · ≈ 16 min ») (#245) @v1 @feature
- [ ] idee.md : fichier d'idées séparé, écrire dans le kanban, Claude du kanban en arrière-plan (#206) @plus-tard
- [X] revoir les bases (enfermo, cansado, empapado, enfadado…) → elles existent déjà, Niveaux 3–5, jamais vues ; tag « états et émotions » (43 mots, aussi « adjectif ») pour les filtrer / pré-trier (#248) @v1
- [X] saisie d'un bloc : une seule case, sans découpage en mots (le découpage donne le nombre et la longueur des mots = un indice) (#249) @v1 @feature @mechanic
- [X] ↳ nouvelle carte : d'abord avec découpage, 2e essai sans ; carte déjà vue : d'abord sans, avec découpage si raté (ou indice / réponse) (#249) @v1 @feature @mechanic
- [X] ↳ note automatique : sans découpage du 1er coup = Facile (carte vue avant aujourd'hui), avec découpage = Correct, effort (≥ 2 erreurs, lent, découpage après un raté) = Difficile, réponse vue (indice, révélée) = À revoir — l'inversion proposée écartée : selon Anki / FSRS, réponse vue = À revoir (sinon un mot oublié n'est jamais réappris) (#249) @v1 @feature @mechanic
- [X] 🗣 mots d'état manquants ajoutés : triste, encantado, sentado, agradecido, confundido, acostumbrado, callado, agotado, resfriado, mareado, estresado, despistado, agobiado (25 cartes, « états et émotions ») (#250) @v1 @volet3
- [X] 🏷 kanban : tag @mechanic = ce qui touche à l'algorithme (notes, intervalles, file, nouvelles par jour, temps estimé), posé sur les lignes concernées @kanban
- [X] 📋 fiche du paquet : textes raccourcis, graphique plus bas, tout tient sur une page (1440×900 et plus) ; les boutons du bas toujours visibles (#251) @v1
- [X] case unique : un mot complet tapé (lettres + espace) puis tout effacé = un essai ; Entrée sans rien écrit = passer au découpage (Difficile, « découpage demandé ») (#252) @v1 @mechanic
- [X] découpage : Entrée sans rien écrit = l'indice du mot (#252) @v1 @feature
- [X] cadre de la carte à la couleur de la note (vert Correct, bleu Facile, orange Difficile, rouge À revoir) : il existait en 1 px, maintenant 3 px (#252) @v1 @feature
- [X] après une note auto : les boutons de note (celui choisi éclairé) à la place du bouton « Espace… », et une bulle qui s'évapore avec la raison (trop lent, aide, 3 erreurs…) ; un autre bouton change la note (#252) @v1 @feature @mechanic
- [X] sens ajoutés dans le terminal (+, sin problema → pas de soucis) : ils arrivaient dans l'app mais n'étaient pas acceptés → acceptés dans la case unique et dans les cases (#252) @v1 @mechanic
- [X] 💻 terminal : « + » en réponse à la carte suivante ajoute un sens à la carte précédente, qui passe alors Correct (#253) @v1 @feature @mechanic
- [X] 🐛 kanban-terminal : pas de surbrillance au survol de la 1re ligne d'une colonne (Textual ne dessine pas le survol sur la ligne du curseur, invisible hors focus) (issue 5 de kanban-terminal) @kanban @bug
- [X] ⌫ (retour) directement sur la carte suivante : la carte précédente complète (avec sa note), Espace / Entrée reprennent ; seulement si rien n'a été tapé sur la carte (#255) @v1 @feature
- [X] expliquer les synonymes et nuances (todavía : toujours/encore, mais siempre aussi ; así : comme ça) → 38 groupes (confusables.py), la différence dans la note bleue au verso + « ≠ » et les autres mots, cliquables dans 🔍 (#256) @v1 @volet3
- [X] « la forma » → « forme, manière » mais « la casa » → « la maison » : l'article français / italien d'un nom devient facultatif (« maison », « homme » pour l'homme) ; l'article espagnol reste demandé dans le sens fr→es (le genre) (#257) @v1 @mechanic
- [X] 🐛 trouvé : ⌫ n'était pas dans le message des nouveautés (seulement dans « Quoi de neuf ») → news 61 (#257) @v1 @bug
- [X] 🐛 transitions trop rapides sur PC : l'Entrée qui valide la case unique sautait aussi le verso ; carte connue 0,7 s → 1,4 s, verso simple 1,2 s au moins (#258) @v1 @bug @mechanic
- [X] 🐛 ≠ todavía menait à « para siempre » au lieu de « siempre » : la recherche met le mot exact en premier (#258) @v1 @bug
- [X] 🐛 navigateur de VS Code pas synchro avec Chrome : la remise à zéro du Vocabulaire (#177) rejouée par un appareil neuf effaçait sa progression et celle du cloud → n'efface plus que les révisions d'avant elle, jamais le cloud (#260) @v1 @bug @mechanic
- [X] 💻 ankiterm : temps compté par carte (60 s max), une séance laissée ouverte ne compte plus (#261) @v1 @mechanic
- [X] 💻 ankiterm : mêmes notes que l'app (Facile du 1er coup sur carte déjà vue = ✓ bleu, Correct vert, Difficile 2 erreurs ou lent jaune, À revoir avec le tableau) (#261) @v1 @mechanic
- [X] 💻 ankiterm : mots-clés « :mot » ou 1re lettre (:h :i :t :s :ti :d :q), mots seuls et i / h / t aussi (#261) @v1 @feature
- [X] 💻 ankiterm : Entrée deux fois sans rien = la carte à nouveau (#261) @v1 @feature
- [X] 💻 ankiterm : après un tableau, les autres formes du verbe attendent qu'il soit sorti de l'écran (#261) @v1 @mechanic
- [X] 💻 ankiterm : après une erreur, affichage plus clair (→ réponse, « Entrée = suivante · + · tab ») et « tab » y marche (#261) @v1 @feature
- [X] 💻 ankiterm : « A mí me ___ » accepte « gusta » et « me gusta » (#261) @v1 @bug
- [X] ⚙ réglages VS Code dans un dépôt privé (vscode-settings) : 4 profils, raccourcis F, snippets, extensions, README (barres cachées : centre de commandes = F10), restore.sh ; token Notion retiré @other
- [X] 🗂 kanban-tidy à chaque enregistrement d'idee.md : Pending numéroté (- P1…), tags manquants ajoutés au tableau, snippets (issue 6 de kanban-terminal, tâche VS Code) @kanban @feature
- [X] 💻 ankiterm : page de présentation dans ce dépôt (docs/ankiterm.md), avec une vraie séance en couleurs (SVG), liée depuis le README (#262) @v1 @ankiterm
- [X] 💻 ankiterm : la même réponse ne revient plus juste après (« han » pour la phrase à trous puis pour haber) : elle attend d'être sortie de l'écran (#263) @v1 @ankiterm @mechanic
- [X] 💻 ankiterm : « :p » met le chrono en pause ; chaque attente compte 60 s au plus (le focus du terminal ne se lit pas simplement) (#263) @v1 @ankiterm @mechanic
- [X] 💻 ankiterm : quand la carte reviendra, comme Anki (« Correct (4j) », « À revoir (<1m) ») ; dans l'app c'était déjà sur les boutons de note (#263) @v1 @ankiterm
- [X] 💻 ankiterm : journal de chaque carte (~/.config/espanol-trainer/log.tsv), « :l » = les cartes du jour, vues plusieurs fois en premier (#263) @v1 @ankiterm
- [X] ❓ tener / haber, tener que / deber : répondu, et ajouté aux notes « ≠ » (groupe tener que / deber ; haber dans la note hay / tener) (#256) @question @volet3
- [X] 🐛 kanban-tidy ne tournait pas : la tâche VS Code attend que les tâches automatiques soient autorisées ; lancé à la main en attendant @kanban @bug
- [X] 💻 ankiterm, vu dans l'historique (terminal.txt) : « + = ajouter » proposé aussi en Grammaire → Vocabulaire seulement ; « pas enregistré : timed out » perdait la révision → réessayée ; fin « N réponses, M cartes » (#264) @v1 @ankiterm @bug
- [X] Grammaire : les 4 cartes ver / mirar nomment les deux verbes « (ver / mirar — yo : …) » ; « muy bella / muy linda » acceptés pour « une très belle ville » (#264) @v1 @bug
- [X] 🗑 claude-read-aloud : plugin installé par toi ; enterré @other
- [X] 🐛 « je te tiens au courant » refusé pour te aviso, « quelque » pour algún : seul le 1er sens à taper était accepté → tous les sens écrits sur la carte, terminal et app (#265) @v1 @bug @mechanic
- [X] 🐛 ankiterm : « Entrée = suivante · + = ajouter… » à chaque erreur → seulement à la 1re erreur de la séance, ensuite ↵ (#265) @v1 @ankiterm @bug
- [X] ≠ durante / mientras (40 groupes) (#265) @v1 @volet3
- [X] 💻 ankiterm --defi [tag] : une minute, le plus de mots d'un tag (verbe, adjectif…), record gardé, mots fréquents oubliés proposés (#266) @v1 @ankiterm @feature
- [X] README à jour avec l'app (case unique, notes auto, tous les sens, article facultatif, ⌫, ≠) ; à refaire de temps en temps (#266) @v1
- [X] 💻 ankiterm : à côté de chaque carte, depuis quand elle n'a pas été vue (« vue il y a 3 j », « nouvelle ») (#267) @v1 @ankiterm
- [X] 🗂 Gantt : le plan de chaque demande sous « ## Plan » (gantt: en créneaux de 5 min, [_] + at: x% puis [X]), agents claude / toi dans les Règles @kanban
- [X] 🐛 idee.md réenregistré par l'éditeur pendant le travail : 7 points du Pending déjà faits revenus → retirés à nouveau (rien d'autre de perdu ; le README était intact) @bug
- [X] 🐛 « este esto esta » / « estos estas » : il fallait taper les trois formes — ces cartes de grammaire devaient rester hors du Vocabulaire (EXCLUDE), le sens FR→ES avait perdu ses parenthèses ; plus que dans la Grammaire (#268) @v1 @bug
- [X] ↔ les deux sens d'un mot pas le même jour (así que puis donc) : comme Anki enterre les cartes sœurs, l'autre sens attend le lendemain, app et ankiterm (#269) @v1 @mechanic
- [X] 💻 ankiterm : « ajouter « au lieu de » à « en vez de » ? » nomme la carte ; « + » sur la carte suivante vaut aussi pour une carte trouvée après un essai refusé, n = pour celle-ci (#270) @v1 @ankiterm
- [X] 💻 ankiterm commence directement par les paquets du jour, l'un après l'autre (le dernier révisé d'abord, pas les 💤) ; -l = la liste (#271) @v1 @ankiterm
- [X] 💻 ankiterm « :v mot » / --voir mot : sens, exemple, ≠, où en sont les deux sens, le verbe d'une forme (veo → ver, tenemos → tener · presente · nosotros) (#272) @v1 @ankiterm
- [X] 💻 ankiterm --journal : jour par jour réponses, cartes, nouvelles, ×/carte, 1er coup (Anki vise 85–90 %), intervalles donnés, cartes à venir ; le journal note l'état d'avant (#273) @v1 @ankiterm @mechanic
- [X] « lo que sea » (peu importe), « me pongo a ello » (je m'y mets) étaient déjà là : étiquette 🏷 « mon petit carnet » (#274) @v1
- [X] « manera » : de qué manera = de quelle manière ? / comment ? (pas « dans quel sens ? »), de alguna manera = d'une certaine façon ; ≠ manera / forma / modo, 41 groupes (#275) @v1
- [X] 📴 hors ligne : sw.js garde la page, les paquets, les sons déjà entendus → l'app s'ouvre sans réseau ; ankiterm garde les réponses non envoyées et les envoie au lancement suivant (#276) @v2 @feature
- [X] 🐛 « son, sa, ses » demandait « su sus » : 17 mots en double (su (sus) / su sus, mi (mis), mucho (mucha)…), une seule carte chacun, la forme entre parenthèses acceptée aussi (#277) @v1 @bug
- [X] 💻 ankiterm « :e [mot] » / --dico : petit explorateur du Vocabulaire et de la Grammaire, qui démarre sur une recherche (#278) @v1 @ankiterm
- [X] 🗂 Gantt : ↑↓ (j k) ou un clic éclairent une ligne d'un bout à l'autre (kanban-terminal #7) @kanban
- [X] 🗂 Gantt : l'en-tête donne la fin prévue au rythme réel (« end ≈ 11:17 at this pace (×0.28) ») ; mes estimations en minutes réelles, unit 1 min (kanban-terminal #8) @kanban
- [X] 🐛 progression perdue (terminal.txt) : un onglet de l'app resté ouvert a renvoyé toute sa vieille copie et écrasé 179 cartes du Vocabulaire + 149 de la Grammaire révisées dans le terminal ; l'app lit maintenant le cloud avant d'envoyer et n'envoie que ce qui est plus récent ; tout remis depuis log.tsv (ankiterm --restaurer), compteur de nouvelles du jour aussi (#279) @v1 @bug
- [X] 📄 consignes pour Claude : kanban-terminal/docs/pour-claude.md (modifs ciblées, Pending, issues, plan sur le Gantt), importées par les CLAUDE.md des deux dépôts (kanban-terminal #9, #280) @kanban
- [X] 🐛 grammaire revenue à l'étape 1 (terminal.txt) : mon correctif #279 envoyait « srs: {} », que Firestore prend comme une valeur → toute la progression de chaque paquet vidée à 11:41 ; plus jamais de srs vide (#281) ; remis depuis log.tsv, puis le navigateur a renvoyé sa copie complète (Vocabulaire 1654, Espagnol 974, Grammaire 276) ; les 48 cartes de l'étape 1 refaites comme nouvelles pendant l'effacement retrouvent leur état (15 du journal, 33 connues 20–60 j) → ankiterm repart au passé simple ; sauvegarde complète avant toute intervention, et --restaurer en fait une (#282) @v1 @bug
- [X] commits signés antoine123456 (config locale des 3 dépôts) ; les 11 commits de Claude Desktop sur main déployés @other
- [_] 🎼 apprendre à lire une partition (portée, clé, note → son nom) : en cours dans un autre chat (#259, paquet « 🎼 Partition ») @v1 @feature

## Correction

- [X] en mode ordinateur l'affichage des cartes des arbrees était mieux avant (prendre un maximum de place pour l'image de l'argbre) (#118) @v1
- [X] police des indices : italique, un peu grasse (#121) @v1
- [X] tous les indices montrés : Espace / Entrée ne passaient pas à la suivante → « À revoir » (= F2) et carte suivante (#120) @v1
- [X] relecture 🔍 : le verso répétait la phrase d'exemple du recto (paquets enrichis, dont les italiens) — en révision elle n'apparaît qu'une fois (#128) @v1
- [X] pourquoi y a t il encore des points en dessous de la barre pour le nombre d'erreur, j'avais demandé une coloration progressive en rouge (#131 : la case rougit à chaque erreur) @v1
- [X] le compteur de hit doit se mettre à jour immédiatement après la validation de la bonne réponse: objectif de faire des transitions rapides (#132) @v1
- [X] pourquoi le combo réussi ne s'affiche plus ? le compteur hit se déplace mal avec la transition (testé avec test fantôme) (#148) @v1
- [X] transition des cartes nouvelles : lente seulement au premier passage ; revue juste dans la même séance (après « à revoir ») = transition rapide (#149) @v1
- [X] verso : le sens déjà tapé réapparaît sous les cases (« … mais plus maintenant », vu chez Antoine) (#150) @v1
- [X] ↳ revue de tous les paquets : rien d'affiché deux fois — 148 répétitions → 0 (#150) @v1
- [X] « yahoo ! » n'est pas un vrai mot (¡bien! → « super ! ») (#151) @v1
- [X] réponse fausse : touches désactivées pendant la transition, pas de faux mouvements (#157) @v1
- [X] grammaire : les mots à trous n'ont pas la même écriture que les verbes (#159) @v1
- [X] grammaire : la réponse tapée n'a pas la même écriture pour les verbes et les autres cartes → même police et même graisse partout (#172) @v1
- [X] précisions entre parenthèses (« c'est (permanent) ») : affichées en gris après les cases, pas à taper (#173) @v1
- [X] la carte part parfois vers la gauche (« À revoir ») alors qu'elle est comptée bonne (#163) @v1
- [X] « Difficile » de nouveau en haut à gauche ; lent = temps excessif, proportionnel au temps estimé de la carte (#167) @v1 @mechanic
- [X] cartes affichées en tout petit alors que rien d'autre n'est affiché (todavía) (#153) @v1
- [X] ↳ la carte manque de place : elle s'agrandit quand le verso arrive au lieu de le faire défiler (#153) @v1
- [X] cartes marquées 🚩 : bien, ya no, debería, algún, estos (#155) @v1
- [X] créer des conditions de tests des temps de transition dans un dec special test de fantome car j'ai l'impression que les transition rapide sont lentes (#138) @v1
- [X] ↳ mesurer chaque étape du délai après une réponse (son, lecture, couleur de la note, fondu) (#138) @v1
- [X] ↳ paquet « 🧪 Test transitions » chez le fantôme : cartes sues / nouvelles, avec / sans son, temps affiché après chaque carte (#138) @v1
- [X] ↳ raccourcir ce qui ralentit les transitions rapides (#138) @v1
  - carte sue : 1,9 s → 1,26 s sans son, 2,4 s → 1,9 s avec son (couleur 0,15 s, fondu 0,2 s, les 0,7 s comptés pendant le son)
- [X] tags encore affichés au verso (faux ami…) (#174) @v1
- [X] Antoine : remise à zéro du Vocabulaire (#177) @v1
- [X] le carrousel rame sur téléphone avec beaucoup de cartes (#179) @v1
- [X] téléphone : mots raccourcis (« Comm… ») quand la ligne est trop longue (#183) @v1
- [X] ne plus afficher le macaron « tap to hold » (#184) @v1
- [X] après 3 erreurs la carte ne passe pas toute seule à la suivante (#191) @v1
- [X] 📱 téléphone : glisser pour noter pas fluide, au lâcher la carte revenait au centre avant de partir → elle continue dans le sens du geste et sort, sinon revient en douceur ; suit le doigt image par image (#244) @v1 @bug
- [X] 📱 révélation de la réponse : le texte glissait (barre du bas qui apparaît, mots qui remontent quand la phrase arrive) → la place de la réponse est gardée dès le recto, comme sur ordinateur ; rien ne bouge (mesuré : ≤ 1 px), sur ordinateur aussi (#246) @v1 @bug
- [X] ⚙ changer un réglage ne change plus la carte affichée (Rendu des cartes relançait la séance, Type d'entrée réaffichait la carte, Boutons de note la redimensionnait) : tout vaut à partir de la carte suivante (#247) @v1 @bug
- [X] 🐛 trouvé : ma fusion #243/#244 avait doublé la ligne du dictionnaire italien → fusionnée en une (#247) @v1 @bug
- [X] Entrée sur une carte découpée, indices affichés, rien tapé : passait tout de suite à la suivante → « À revoir » avec le temps de relire (verso, bouton éclairé, bulle « aide ») (#254) @v1 @bug

## Plan

- [X] 🐛 « son, sa, ses » → « su sus » : 17 mots en double (su (sus) / su sus…), une seule carte, l'autre forme acceptée @claude @v1 @bug
  - gantt: 0-4
- [X] ankiterm « :e » / --dico : petit explorateur Vocabulaire + Grammaire, qui démarre sur une recherche @claude @v1 @ankiterm
  - gantt: 4-10
- [X] Gantt : sélectionner une ligne l'éclaire en entier @claude @kanban
  - gantt: 10-15
- [X] Gantt : estimations calées sur le réel (unit 1 min ; la dernière demande : 26 créneaux de 5 min prévus, 13 min réelles) @claude @kanban
  - gantt: 15-16
- [X] README, guide, commits, déploiement @claude @v1
  - gantt: 16-19
- [ ] relire, essayer (:e, --dico, su / sus, Gantt) @toi @v1
  - gantt: 19-23

## Pending

ajouter "ha lo que hecho pecho" à perso de antoine
  → à faire toi-même avec ＋ sur 📝 Vocabulaire perso (« a lo hecho, pecho » = ce qui est fait est fait) : maintenant ça se synchronise (#233)

por lo tanto
  → la carte existe déjà dans Vocabulaire (« par conséquent ») : que fallait-il, ajouter « donc » ?

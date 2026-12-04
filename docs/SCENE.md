# La scène : Longwood, un soir

*[English version](SCENE.en.md)*

Napoléon parle depuis une pièce de Longwood, sa maison d'exil à Sainte-Hélène, au printemps 1821. Ce document
explique comment cette scène est construite, comment elle vit pendant la conversation et comment l'agent la met
en scène.

## 1. Le décor

Le décor s'inspire des pièces de Longwood telles qu'on les visite aujourd'hui :

- un papier peint jaune pâle semé de petits motifs verts ;
- des moulures blanches ;
- du velours vert ;
- un lustre de cristal à bougies ;
- un carrelage clair à médaillons ;
- une fenêtre ouverte sur la mer au crépuscule.

Il est entièrement construit par un script, `scripts/build_longwood_scene.py`, sans modèle, photo ni texture
externe. On peut donc le publier avec le dépôt, contrairement au modèle de Napoléon.

Le script s'exécute dans Blender, en ligne de commande, en trois temps :

1. **Construction.** La pièce et ses meubles sont faits de formes simples. Les matériaux sont procéduraux :
   le motif du papier peint, les médaillons du carrelage et l'usure viennent de motifs calculés.
2. **Lumière précalculée.** Le moteur Cycles calcule une fois pour toutes l'éclairage de la pièce : le lustre,
   le feu de cheminée, la bougie du bureau et le jour finissant par la fenêtre. Il inscrit cet éclairage dans deux
   textures de 4096 px : l'une pour l'enveloppe de la pièce (murs, sol, plafond, rideaux, grandes moulures,
   `longwood`), l'autre pour le mobilier et les objets seuls (`longwood_objets`), nets quand on les regarde de près. Les objets ronds ont deux fois plus de
   facettes (option `--detail`). Les faces jamais vues (dos des murs, dessous du sol) sont retirées avant ce calcul.
   Les murs tapissés sont calculés unis, dans un objet à part (`longwood_murs`) qui garde la position de chaque
   point du mur : l'application y redessine les motifs du papier peint, nets même en gros plan. L'ombre de
   Napoléon n'est pas précalculée, car il pivote : l'application pose une ombre douce sous ses pieds.
3. **Export.** Le script exporte un fichier `web/decor/longwood.glb` d'environ 3,1 Mo. Ce fichier contient aussi
   des repères (le lustre, la bougie, le feu, le ciel) que l'interface lit pour placer ce qui bouge.

```
blender -b --factory-startup -P scripts/build_longwood_scene.py -- --preview   # aperçu au cadrage de l'app
blender -b --factory-startup -P scripts/build_longwood_scene.py -- --bake      # lumière + export (≈ 25 min)
```

Dans l'interface, le décor s'affiche tel quel, sans calcul d'éclairage : il ne coûte presque rien, même sur
téléphone. La pièce a été resserrée pour tenir entière dans le cadre de l'écran large, Napoléon étant cadré en
pied. Si le fichier manque, le fond uni d'origine reste.

## 2. Ce qui vit dans la scène

L'interface (`web/src/avatar.js`, `web/src/decorScene.js`, `web/src/ambience.js`) ajoute ce qu'une lumière
figée ne peut pas rendre.

- **Le feu et les flammes.** Les flammes du lustre et de la bougie vacillent. La lumière de la pièce et celle du
  feu sur Napoléon respirent doucement.
- **Le cristal.** Des éclats scintillent tour à tour dans les pampilles du lustre.
- **Les poussières.** Elles flottent dans la lumière de la fenêtre et autour de la bougie.
- **Le soir qui tombe.** Au fil des réponses, le ciel passe du crépuscule à la nuit étoilée. La pièce et la lumière
  froide de la fenêtre baissent, et les bougies prennent le relais. La nuit est tombée après une dizaine de réponses.
- **La vignette.** Les bords de l'image s'assombrissent, et le regard va à Napoléon.
- **La caméra.** Elle dérive très légèrement, comme une caméra tenue qui respire.
- **Le son.** Le feu crépite, la mer bat au loin, le vent souffle contre la fenêtre et la pendule fait tic-tac.
  - Ces sons sont générés dans le navigateur (Web Audio) à partir de bruit filtré : aucun fichier, aucun droit.
  - Le volume baisse quand Napoléon parle.
  - Le navigateur n'autorise le son qu'après un premier clic ou une première touche.

## 3. La mise en scène par l'agent

L'agent choisit lui-même six éléments de mise en scène.

- **Le plan de caméra.** Le narrateur place des balises dans son texte, comme pour les gestes, et chaque plan
  tombe sur le mot voulu.
  - `[cam:large]` : plan d'ensemble, pour les batailles et les transitions.
  - `[cam:rapproche]` : plan rapproché, pour la conversation.
  - `[cam:visage]` : gros plan, pour un aveu, un regret ou une émotion forte.
  - `[cam:gauche]` : trois-quarts depuis la cheminée, avec le bureau et la carte, pour une campagne ou une lettre.
  - `[cam:droite]` : trois-quarts depuis le bureau, avec la fenêtre et l'échiquier, pour la vie à Longwood.
  - `[cam:plongee]` : vue haute, pour l'exil et la solitude.
  - `[cam:tableau]` : le tableau mural de face, quand Napoléon montre la carte ou l'œuvre épinglée.
  - `[cam:travelling]` : coupe sur le plan d'ensemble, puis lente avancée vers Napoléon (11 s), pour un récit
    qui monte en tension.
  - La caméra rejoint chaque plan par un mouvement chronométré (1,6 à 3,2 s), en arc autour de Napoléon, et
    reste toujours dans la pièce.
  - Quand le tableau mural s'anime (un lieu nommé sur la carte, une œuvre ou des lettres épinglées, pendant
    9 s), les plans serrés (rapproché, visage, travelling) deviennent un plan à deux : Napoléon et ce point du
    tableau ensemble, de trois-quarts. Un trajet qui passerait à travers Napoléon le contourne par le côté.
  - Le visiteur peut regarder de près les objets d'intérêt : la carte, l'œuvre et les lettres du tableau mural,
    la cheminée, le miroir, l'échiquier, la commode et le buste, la fenêtre, le bureau, le lustre. Au survol, le
    curseur change et le nom de l'objet s'affiche ; au clic, la caméra le cadre en entier, sous un angle choisi
    pour chacun (le reste de la scène n'est pas cliquable). Le décor précalculé étant d'un seul tenant, chaque
    objet du décor a une boîte invisible placée d'après le script Blender (`_makeDecorPois` dans
    `web/src/avatar.js`). Un second clic sur l'œuvre l'affiche en plein écran. Le bouton « Revenir à Napoléon »,
    Échap, un clic hors des objets ou la réponse suivante ramènent au plan du récit ; les plans demandés par le
    narrateur pendant ce temps attendent.
  - Napoléon se tourne vers la caméra (jusqu'à 40°) en faisant quelques pas. Les pas viennent des animations
    Mixamo « Left Turn » et « Right Turn », transférées sur son squelette dans `blender/napoleon_complete.blend`
    (`turn_left`, `turn_right`) ; la rotation du bassin y est retirée, et seules les jambes sont jouées pendant
    que l'application fait pivoter le corps. Le narrateur ne peut pas les choisir comme gestes.
  - Le geste `gesture_pointing` (Mixamo « Pointing ») lui sert à désigner un lieu ou une direction.
  - Quatre poses mythiques, construites dans Blender (bras placés par cinématique inverse vers une cible, orientation
    de la main imposée, entrée, tenue de trois secondes, sortie) : `pose_main_dans_le_gilet` (le portrait de David,
    1812), `pose_mains_dans_le_dos`, `pose_main_au_menton`, `pose_main_sur_le_coeur`. Le narrateur les choisit
    comme les autres gestes, d'après leur description (`ANIMATION_DESCRIPTIONS`).
  - `pose_bras_croises` est abandonnée. Avec cet habit épais, elle ne se joue pas proprement : la face de l'habit
    est à z ≈ 0,21 m et une manche a un rayon d'environ 0,065 m, donc l'avant-bras doit passer à z ≥ 0,28 m ; coude
    au flanc, un avant-bras de 0,30 m ne peut alors pas franchir la ligne médiane. Toutes les variantes essayées
    laissaient des manches les unes dans les autres ou dans le buste, ou des poignets tordus. Le clip reste dans le
    `.blend` et le modèle, mais il est retiré des attitudes (`ATTITUDES`, `POSTURES`), exclu du narrateur
    (`EXCLUDED_GESTURES` dans `pipeline/napoleon_agent.py`) ; une demande résiduelle est jouée comme
    `pose_mains_dans_le_dos` (`POSES_REMPLACEES` dans `web/src/avatar.js`).
  - `scripts/avatar_animations.py` reconstruit les clips ajoutés à ce répertoire, dans le `.blend`, et exporte le
    modèle (puis `scripts/compress_avatar.py`). Il peut être relancé : il repart toujours des clips d'origine.
    - Animations Mixamo transférées : `talk_parole_explication` (« Talking »), `gesture_acknowledging`,
      `head_nod_lengthy`, `emotion_cocky_arms_open` (« Being Cocky »). Chaque os reprend l'orientation de l'os
      source ; les bras qui pendent sont écartés du corps pour que les mains ne rentrent pas dans l'habit.
    - Étape `retouches` : les mains de `pose_mains_dans_le_dos` et les doigts de `pose_main_sur_le_coeur`
      rentraient dans l'habit. L'épaule est tournée de quelques degrés (`RETOUCHES`) et, pour les mains dans le
      dos, le bras s'écarte du corps pendant le trajet (`ECART_TRAJET`). Les originaux restent dans le `.blend`
      (`_backup_v1_<pose>`). Il reste un bref contact (environ 0,3 s) de la main gauche avec le dos à l'entrée et à
      la sortie de `pose_mains_dans_le_dos`.
    - L'étape `bras_croises` (essais de reconstruction) n'est plus lancée par défaut.
    - Chaque pose est aussi découpée en trois clips : `<pose>_entree`, `<pose>_tenue` (boucle de 8 s, avec
      respiration) et `<pose>_sortie`.
    - Boucles d'attente calculées : `idle_respiration` (respiration, léger balancement, regard qui erre) et
      `idle_ecoute` (tête penchée, deux lents hochements).
    - Variantes : `talk_speaking_with_gestures_miroir`, `talk_parole_explication_miroir`, `talk_parole_calme`
      (gestes de parole atténués), `gesture_dismiss_wave_off_miroir`, `head_nod_small`.
  - L'interface (`web/src/avatar.js`) choisit l'attitude de fond selon ce que fait Napoléon (`ATTITUDES`) : au
    repos, boucles d'attente et postures toutes les 12 à 22 s ; quand il parle, boucles de parole et postures
    toutes les 6 à 11 s ; pendant la recherche de l'archiviste, postures pensives. Jamais la même attitude deux
    fois de suite. Une posture s'enchaîne entrée, tenue, sortie ; un geste demandé pendant une posture attend que
    les mains en sortent. Un geste qui a des variantes (`VARIANTES`) alterne avec elles. Les fondus enchaînés sont
    pesés à la main pour que la somme des poids reste 1 (sinon le squelette retombe en partie vers sa pose de
    liaison, bras écartés). Les variantes et les morceaux de posture ne sont pas proposés au narrateur.
  - Animations à télécharger sur Mixamo pour aller plus loin : `docs/ANIMATIONS_A_TELECHARGER.md`.
- **Le temps derrière la fenêtre.** L'archiviste le choisit selon le ton du tour (champ `meteo`).
  - Clair pour un récit serein.
  - Brume pour l'exil et les regrets.
  - Pluie pour un deuil.
  - Orage pour une bataille ou un désastre : des éclairs illuminent la pièce, suivis du tonnerre.
  - **Les nuages.** Deux nappes dérivent lentement de gauche à droite derrière la fenêtre (`Weather` dans
    `web/src/decorScene.js`) : des nuages épars, toujours là, et une nappe basse plus sombre et plus rapide qui
    arrive avec la brume, la pluie ou l'orage. Ce sont deux plans posés juste devant le ciel peint, avec une petite
    texture de bruit calculée au chargement (256 × 128, sans fichier) qui boucle en largeur ; à chaque image, seul le
    décalage de la texture avance. Les nuages prennent la lueur du couchant en bas, s'assombrissent à la nuit et
    s'illuminent avec l'éclair. Ils ne sont pas cliquables. Si le visiteur demande moins de mouvement
    (`prefers-reduced-motion`), ils restent immobiles ; l'animation s'arrête avec la page cachée.
    - Réglages : `NUAGES` (vitesse et opacité de chaque nappe ; la nappe haute traverse la fenêtre en une minute
      environ), `couvert` et `vent` dans `WEATHER` (densité de la nappe basse et multiplicateur de vitesse pour
      chaque temps : 1 par temps clair, 3 par orage), et, dans le constructeur, le `seuil` de chaque texture (plus
      haut, moins de nuages).
- **La musique.** L'archiviste choisit un fond musical selon le ton (champ `musique`), ou aucun pour une simple
  conversation. Le site passe d'un morceau à l'autre en fondu, joue l'extrait en boucle, à bas volume sous la
  voix, par-dessus le bruit d'ambiance qui ne s'arrête jamais.

  | Ambiance | Œuvre | Enregistrement | Licence |
  |---|---|---|---|
  | `solennelle` | Haydn, *La Création*, « Représentation du chaos » | St Matthew's Choir, dir. Phiroz Dalal (archive.org) | domaine public |
  | `marseillaise` (rare) | Rouget de Lisle, *La Marseillaise* | Musique de la Garde républicaine | domaine public |
  | `melancolique` | Beethoven, *Symphonie n° 3 « Héroïque »*, II. Marche funèbre | Musopen Symphony | CC0 |
  | `tendre` | Mozart, *Petite musique de nuit* (K. 525), Romance | Musopen | domaine public |
  | `triomphale` | Beethoven, *Symphonie n° 3 « Héroïque »*, I. Allegro con brio | Musopen Symphony | CC0 |

  Les enregistrements viennent de Wikimedia Commons ; `scripts/build_music.py` en tire des extraits de deux
  minutes avec fondus (`web/music/*.mp3`). Les fichiers d'origine restent hors des dépôts (`data/musique_source/`).
- **L'éclairage.** L'archiviste le choisit selon le ton du tour (champ `lumiere`).
  - `normale` pour la conversation et les récits.
  - `penombre` pour une confidence, un regret ou la captivité : la pièce baisse et la lueur du feu prend Napoléon
    de trois-quarts, plus marquée sur les plans forts (visage, travelling, plongée).
  - `projecteur`, rare, pour un moment solennel : la pièce est dans le noir et un cône de lumière tombe sur lui.
- **Le tableau mural.** Un tableau de feutre vert de 3 m remplace la porte, sans utilité dans le récit : la carte
  à gauche, une œuvre au milieu quand l'archiviste en choisit une, les lettres du tour à droite.
  - **Les œuvres** (champ `tableau`) : l'archiviste épingle une œuvre de son catalogue quand elle montre le moment
    raconté, ou `aucun` pour l'enlever. Un cartel donne le titre, le peintre et la date ; un clic sur l'œuvre
    l'affiche en plein écran. Elles viennent de Wikimedia Commons (domaine public ou CC0). Catalogue : `napoleon-corpus/metadata/tableaux.json` ; images réduites par
    `scripts/build_paintings.py` dans `web/decor/tableaux/` (originaux hors dépôt, `data/images_source/`).

  Le catalogue compte 94 œuvres, des tableaux du vivant de Napoléon (David, Gros, Gérard, Lejeune, Appiani) aux
  œuvres du XIXe siècle (Delaroche, Vernet, Meissonier, Gérôme, Goya, Turner) : ses campagnes, de Toulon à Waterloo,
  ses proches et ses maréchaux, Sainte-Hélène et le retour des cendres. Le cartel donne toujours la date de l'œuvre ;
  une œuvre postérieure à 1821 sert au visiteur, Napoléon n'en parle jamais. L'archiviste les cherche avec l'outil
  `tableaux`.

  - À gauche est épinglée une vraie carte de 1815 : *Carte de l'Europe dans son état actuel, comprenant en outre
    une partie de l'Asie, de l'Afrique et la mer Méditerranée*, d'Eustache Hérisson (Paris, Desray et J. Goujon,
    1815). Elle est conservée à la BnF (Cartes et plans, GE C-8218, [Gallica](https://gallica.bnf.fr/ark:/12148/btv1b530930058))
    et versée dans le domaine public sur Wikimedia Commons.
  - Les capitales y sont repérées à l'encre brune. La région de l'épisode (champ `carte` : Italie, Égypte,
    Autriche, Russie, Espagne, Waterloo, Elbe…) s'éclaire, et ses villes et batailles ressortent en rouge.
  - La carte suit la voix : quand Napoléon nomme un lieu de la carte, il s'éclaire et son nom s'affiche en grand,
    au mot près ; les lieux déjà cités restent nommés plus petit. Un nom qui chevaucherait un nom plus important
    n'est pas écrit (il garde son point) : des villes proches, comme Lodi, Arcole et Rivoli, ne se superposent plus.
  - La carte est recadrée et calée par `scripts/build_map_places.py`. Dix villes repères, relevées sur la gravure,
    servent à ajuster la correspondance entre longitude-latitude et position sur l'image. Le script en déduit la
    place des 39 lieux affichés (`web/src/mapPlaces.js`), à 1 % près environ.
  - À droite, les lettres de la réponse sont épinglées : date, destinataire, premiers mots et cachet de cire.
    Elles changent à chaque réponse.

L'API renvoie ces choix dans le champ `scene` de chaque réponse. Une valeur hors de la liste prévue est ignorée.

## 4. Les outils autour

- **`scripts/compress_avatar.py` allège le modèle de Napoléon** (33,6 Mo → 12,8 Mo).
  - Il réencode les textures en JPEG, sans toucher à la géométrie, aux expressions ni aux animations.
  - L'original est gardé dans `data/avatar/avatar.orig.glb`, hors dépôt.
- **`scripts/test_questions.py` pose une série de questions de test** directement à l'API, sans l'interface web.
  - Il couvre la naissance, la mort, les anachronismes (tour Eiffel, téléphone), le hors sujet et des épisodes précis.
  - Pour chaque réponse, il vérifie les faits attendus, l'absence de mots interdits, les lettres sources et leurs
    liens Gallica.
  - Le rapport est écrit dans `data/tests/`.

### Lueurs vivantes du feu et de la bougie

Le décor a son éclairage figé dans la texture : pour faire vivre la lumière, deux halos s'ajoutent par-dessus
(`_addDecorLife` et `_updateDecor` dans `web/src/avatar.js`). La lueur de la cheminée, hors champ à gauche, passe sur
le parquet et le bas du cartonnier ; elle suit un bruit irrégulier avec de petites bouffées au hasard (une bûche qui
s'embrase), et la lumière du feu sur Napoléon suit le même bruit. Un halo large et doux respire autour de la bougie du
bureau. Les deux sont discrets le jour et nettement plus présents la nuit ; immobiles avec `prefers-reduced-motion` ;
transparents aux clics. Réglages : opacités et taille dans `_updateDecor` (bloc `this.lueurs`).

La flamme de la bougie est une goutte dessinée en canvas (pied bleuté, cœur blanc-jaune, pointe orangée) qui pivote
sur la mèche : un petit courant d'air irrégulier la fait pencher (ressort amorti), elle s'étire et se tasse, la mèche
crépite parfois, et un souffle plus fort (toutes les dix secondes environ) la couche puis laisse monter un mince filet
de fumée (huit bouffées grises recyclées). Sa lueur respire avec elle et se déplace un peu avec ses penchants. Flamme
fixe, sans souffle ni fumée, avec `prefers-reduced-motion`. Réglages : `_makeBougie` (forme, taille) et
`_updateBougie` (fréquence des souffles et des crépitements, raideur du balancement, fumée) dans `web/src/avatar.js`.

### Table de bataille : les plans suivent le récit

La table de l'échiquier ne montre que les plans que le récit a atteints : la date de chaque plan est lue dans sa
légende (la plus tardive des dates citées ; `datePlan` dans `web/src/tableBataille.js`), comparée à la lettre la plus
avancée racontée dans l'épisode en cours. Les plans du terrain, sans date, sont toujours montrés ; tant qu'aucune
lettre datée n'est racontée, seul le premier plan daté s'y ajoute. La table s'ouvre sur le plan du moment raconté et
indique combien de plans restent « sous scellés ».

### Un éclairage d'avant l'électricité

Pour éviter l'impression d'une pièce éclairée uniformément, comme à l'électricité : le décor est teinté chaud et un
peu assombri (`ECLAIRAGE_TEINTE` en tête de `web/src/avatar.js`, appliqué dans `_updateDecor`), plus orangé le soir ;
la pièce s'assombrit en s'éloignant de la fenêtre et le plafond reste dans l'ombre (dégradés de `#avatar-canvas::after`
dans `index.html`) ; les chandelles du lustre ne s'allument qu'au soir ; le soir, la lumière de toute la pièce vacille
avec les flammes, et celle qui éclaire Napoléon baisse et se réchauffe (`_updateDrama`). La lumière diffuse sur
Napoléon est réduite, pour plus de relief. Limite : l'éclairage du décor reste celui de la texture précalculée ; une
vraie lumière de fenêtre et de chandelles demanderait un nouveau précalcul dans Blender.

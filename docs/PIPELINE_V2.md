# Pipeline v2 : une base reconstruite une seule fois, sans perte

> **Statut (décembre 2026) : en pause faute de budget ; la base v1 reste en service.** Bilan, coûts mesurés,
> améliorations possibles et étapes restantes : [`V2_NETTOYAGE_BILAN.md`](V2_NETTOYAGE_BILAN.md).

Décision du 1er décembre 2026, après l'audit du corpus (`docs/AUDIT_CORPUS.md`). La base actuelle a été
construite en coupant les lettres en morceaux de 200 mots **avant** de les nettoyer : le modèle a rejeté
10 000 morceaux comme « fragments », et 1 364 lettres ont été perdues ou amputées. Les réparations de novembre
(1 904 parties remises) soignent le symptôme. La v2 supprime la cause.

Principe : **valider chaque étape gratuitement ou pour quelques dollars sur un échantillon de référence, fixer des
critères de réussite chiffrés avant de dépenser, puis faire le traitement payant une seule fois.** La v2 est
construite à côté de la base actuelle ; on ne bascule que si elle est mesurée meilleure.

## 1. Les étapes

| # | Étape | Coût | Sortie |
|---|---|---|---|
| 1 | Découpage des tomes en documents (lettres, ordres, bulletins…) depuis le texte OCR de chaque tome | gratuit (règles) | `v2/documents.jsonl` |
| 2 | Métadonnées d'en-tête : numéro, destinataire, lieu, date écrite | gratuit (règles) | dans les documents |
| 3 | Nettoyage de chaque **document entier** en un appel : correction de l'OCR, notes de l'éditeur mises à part, niveau de source, type de pièce, date | payant (une fois) | `v2/nettoyes.jsonl` |
| 4 | Dates : en-tête + calendrier républicain, contrôle par les numéros voisins, corrections déjà faites (`date_fixes`, `date_arbitrage`) réappliquées par numéro | gratuit | dans les documents |
| 5 | Passages de recherche : document entier s'il fait ≤ 400 mots (≈ 90 % des lettres), sinon coupe aux paragraphes, à défaut aux phrases ; identifiant stable `tome-numéro-passage` | gratuit | `v2/passages.jsonl` |
| 6 | Vecteurs (`text-embedding-3-small`) et base `napoleon_v2.sqlite` | ≈ 0,20 $ | base |
| 7 | Contrôles : audit (pertes, dates, doublons), évaluation par étapes comparée à la base actuelle | gratuit / ≈ 0,30 $ | rapport |
| 8 | Régénération : tables de bataille (par numéro de lettre + phrases, mot pour mot), citations, index | gratuit | |

## 2. Étape 1 : le découpage en documents (la plus importante)

**Règle de base : les scripts découpent, rangent et signalent ; ils ne réécrivent jamais le texte.** Toute
correction (mot, ponctuation, guillemet, mot coupé en fin de page) revient au nettoyage, qui voit le document
entier ; une date lue par règle n'est qu'une proposition, avec sa source notée. `scripts/v2_controle_integrite.py`
le vérifie au caractère près : sur les 32 tomes, 32,3 millions de caractères, **0 absent, 0 ajouté** (pages
préliminaires, en-têtes bruts et numéros de page sont gardés à part, pas jetés).

Tout le reste en dépend : une lettre mal coupée est une lettre fausse. Règles :

- en-têtes numérotés reconnus sous toutes leurs formes (`12871. — NOTE POUR…`, `1. AU COMITÉ…`, numéros mal lus par
  l'OCR : `1T96`, `i5`) ;
- **contrôle par la suite des numéros** : dans un tome, les numéros se suivent ; un trou ou un retour en arrière
  signale un en-tête manqué ou un faux en-tête (un renvoi « voir pièce 12345 » dans le texte) ;
- retrait des en-têtes et pieds de page, numéros de page, signatures d'archives (« D'après la minute. Archives de
  l'Empire ») mis dans un champ à part ;
- **l'index analytique et la table des matières de fin de tome sont écartés**, ainsi que les préfaces ;
- les pièces insérées dans une lettre (une note jointe, une convention) restent dans leur lettre, signalées.

**Critère de réussite** : sur chaque tome, au moins 99 % des numéros attendus trouvés (la numérotation de la
*Correspondance* est continue de 1 à 22 067), aucun document de plus de 15 000 mots sans explication, et 50 lettres
tirées au hasard vérifiées à la main contre Gallica (début et fin exacts).

## 3. Étape 3 : le nettoyage, choisi sur un échantillon de référence

### L'échantillon de référence (gratuit, une fois)
60 documents choisis pour couvrir les cas difficiles : lettres courtes, longues (> 2 000 mots), bulletins, ordres
avec tableaux, proclamations, pièces avec notes de l'éditeur, OCR très abîmé, dates républicaines, tomes 1, 10, 15,
22, 28, 32. Pour chacun, la **version attendue** est établie et relue (texte corrigé, notes séparées, date, niveau
de source). C'est l'étalon qui permet de comparer les modèles objectivement.

### Comparaison des modèles (quelques dollars, une fois)
Chaque modèle candidat nettoie les 60 documents avec la même consigne. On mesure :

| Mesure | Seuil exigé |
|---|---|
| Documents rejetés à tort | 0 |
| Mots ajoutés (absents de l'original) | < 0,5 % |
| Mots perdus (hors notes et en-têtes légitimement retirés) | < 1 % |
| Erreurs d'OCR corrigées (sur une liste repérée à la main) | ≥ 90 % |
| Notes de l'éditeur correctement séparées | ≥ 90 % |
| Date exacte au jour | ≥ 97 % |
| Sortie JSON valide | 100 % |

Candidats : `gpt-5-nano` (réflexion faible et moyenne), `gpt-5-mini`, `gpt-4.1-mini`, et un modèle plus fort
(`gpt-4.1` ou `gpt-5`) comme référence de qualité. **On retient le moins cher qui passe tous les seuils** ; si aucun
ne passe, on corrige la consigne et on recommence sur l'échantillon, jamais sur le corpus.

### Contrôles automatiques sur chaque sortie (pendant le traitement complet)
Le texte nettoyé est comparé à l'original : longueur (± 15 %), mots ajoutés, mots perdus. Un document hors limites
n'est pas jeté : il part dans une file de reprise (autre modèle ou relecture), pour que **rien ne soit perdu
silencieusement**.

## 4. Le coût, fixé avant de lancer

Une fois le modèle choisi, le coût du corpus entier est extrapolé depuis la comparaison (tokens réels de
l'échantillon × nombre de documents), avec un plafond annoncé. Ordre de grandeur pour ≈ 20 000 documents par l'API
Batch : 10 à 40 $ selon le modèle et l'effort de réflexion. Le traitement est soumis en lots par tome : un tome
terminé est contrôlé avant que le suivant parte, pour s'arrêter tôt si quelque chose dérive.

## 5. Ce qui est repris de la v1

- les corrections de dates déjà faites, par numéro de lettre ;
- la consigne de nettoyage (`llm_cleaning_prompt.md`), adaptée aux documents entiers et au niveau de source ;
- les extraits validés des tables de bataille (retrouvés par numéro de lettre et phrases) ;
- le graphe (construit sur les *Œuvres*, inchangé), et la lecture des lettres par le graphe, qui se fera sur la v2.

## 6. Ordre de travail

1. Étapes 1-2 sur les 32 tomes, avec leurs contrôles (gratuit).
2. Échantillon de référence établi et relu.
3. Comparaison des modèles, choix, coût total annoncé → **accord avant le traitement complet**.
4. Traitement complet par tomes, contrôles, base v2, évaluation, bascule.

## 7. Avancement

### Étapes 1-2 faites (1er décembre 2026, gratuit)

Scripts : `scripts/v2_documents.py` (découpage), `scripts/v2_metadonnees.py` (lieu, date), `scripts/v2_structure.py`
(parties de la pièce), `scripts/v2_controle_decoupage.py` (contrôle contre la v1), `scripts/v2_verification_manuelle.py`.
Sorties locales dans `data/v2/`.

**Découpage des tomes 1 à 28 : 21 959 documents, 99,52 % des numéros de 1 à 22 066 retrouvés (105 manquants).**
Règles successives : en-têtes sous leurs trois formes (« 1. » + destinataire, « 12871. — NOTE… », « 21779. ALLOCUTION… »),
numéros abîmés (« 2034G », « •20355 », « 1/i/JOO »), plus longue suite croissante de numéros, table de fin de tome
exclue (« TABLE DES PIÈCES… », « FIN DU … VOLUME »), tomes bornés par leurs voisins ; pièces dont l'OCR a perdu le
numéro retrouvées par le destinataire suivi d'une date, la ligne de provenance (« D'après la minute. Archives de
l'Empire. ») ou la signature, **seulement quand leur nombre égale celui des numéros manquants** (1 577 pièces ainsi
numérotées, marquées `numero_deduit`).

Contrôles indépendants :
- **tables des matières des tomes 1 à 15** (`gallica_pages.json`) : 13 032 pièces sur 13 094 retrouvées (99,53 %),
  un seul numéro v2 absent des tables ;
- **base v1** : même taux de désaccord pour les numéros lus et déduits (4,6 %) ; sur les désaccords examinés, c'est
  la v1 qui a tort (titre d'une lettre collé sur le texte d'une autre) ;
- **vérification manuelle** : 50 pièces à contrôler sur Gallica dans `docs/V2_VERIFICATION_DECOUPAGE.md`.

**Dates : 97,5 % des pièces datées** — calendriers grégorien et républicain (jours complémentaires compris)
confrontés ; en cas de désaccord ou d'année illisible (« i8o3 », « 181 h »), la lecture la plus proche des pièces
voisines (l'édition est chronologique) ; source de chaque date notée, du plus sûr (deux calendriers concordants,
28,5 %) au moins sûr (jour et mois lus, année des voisines, 7,2 %). 28 pièces à plus de 60 jours de leurs voisines,
548 sans date.

**Parties de chaque pièce** séparées sans rien jeter : destinataire, ligne de date, corps (5,16 millions de mots),
signature (60 %), « par ordre » (5 %, pièces écrites sur ordre : à distinguer au niveau de source), provenance (90 %),
notes de l'éditeur.

Reste pour l'étape 1 : les 105 numéros manquants (liste dans `data/v2/decoupage.json`), la relecture manuelle,
les tomes 29-32 (écrits de Sainte-Hélène, structure différente) et les autres sources (bulletins, campagnes, marine,
lettres à Joséphine…).

### Bulletins de la Grande Armée (recueil Pascal) : le complément

La Correspondance de Napoléon III ne contient pas tous les bulletins (le 18e, celui de la Moskova, y manque). Le
recueil Pascal est donc nécessaire, mais il mêle au texte officiel le récit et les notices biographiques de
l'éditeur (ce qui polluait la v1). Règle (`scripts/v2_bulletins.py`) : dans ce recueil, chaque paragraphe du texte
officiel (cité d'après le Moniteur) s'ouvre par « » » ; une pièce va d'un en-tête qui ouvre une pièce (« XVIIIe
BULLETIN », « PROCLAMATION », « ORDRE DU JOUR », « SITUATION AU… », « RAPPORT… ») au suivant, les intertitres
(« COMBAT DE VALOUTINA ») restant à l'intérieur ; seuls les paragraphes cités forment le corps, le reste est rangé
comme texte de l'éditeur. **191 pièces absentes de la Correspondance** (114 000 mots) sont gardées en complément ;
l'auteur probable est noté d'après l'en-tête (7 pièces d'autres auteurs : rapports de Barère, réponses du
Directoire…) et sera confirmé au nettoyage. 122 sans date lue : à dater au nettoyage.

Les bulletins de l'armée d'Espagne (1808), cités sans guillemets chez Pascal, ne sont pas pris ici : ils viennent
du texte relu de Panckoucke (plus bas).

### Recueils de lettres sans numéro

`scripts/v2_recueils.py` : correspondance avec la Marine (2 tomes), avec le commandant de l'artillerie
(lettres « I. », « II. »…, date à la fin), lettres à Joséphine, *Quarante lettres inédites*, adieux à Marie-Louise.
Rythme commun « Lieu, date » — corps — « NAPOLÉON. » (+ P. S.). **138 pièces absentes de la v2** (99 000 mots)
gardées, 155 déjà présentes écartées. 5 pièces de plus de 3 000 mots (rapports ou annexes) marquées `a_revoir`.

### Œuvres de Sainte-Hélène (tomes 29-32)

`scripts/v2_oeuvres.py` : découpage par ouvrages, chapitres et sections, pas par lettres. Chaque tome se termine
par un **sommaire** qui sert de plan et de contrôle : un paragraphe en capitales n'ouvre une pièce que s'il
retrouve un titre du sommaire (ou s'il est un « CHAPITRE », une « … NOTE » numérotée, ou s'il est suivi de la
ligne de résumé « I. … — II. … » : c'est ainsi qu'est retrouvé « ULM. — MOREAU. », illisible à l'OCR). Les
capitales des tableaux (« INFANTERIE. CAVALERIE. », « TOTAL …… 57,845 ») ne coupent rien.

- **143 titres du sommaire retrouvés sur 143**, dans l'ordre ; **0 mot perdu** (mots avant = pièces + titres +
  page de titre, au mot près, pour chaque tome).
- Chaque page est nettoyée sans rien jeter : notes de bas de page à part (appel « ' », « 1 » à « 4 » en fin de
  page ; « 10 », « 40 » sont des « 1° », « 4° » mal lus, pas des notes : 15 000 mots de texte que la première
  version rangeait à tort en notes), phrases coupées par un saut de page recollées, résumé des sous-parties
  dans `sommaire`, référence d'édition des extraits (« (Tome II, pages 111-113.) ») dans `reference`.
- Niveaux : dictées de Sainte-Hélène **niveau 2** (180 pièces, 772 000 mots) ; extraits de Las Cases, O'Meara,
  Montholon, Antommarchi **niveau 3** (61 pièces, 52 000 mots) ; lettres et protestations de la captivité,
  testament **niveau 1** (32 pièces, 33 000 mots) ; rapport et notices de la Commission, pièces signées
  Montholon ou Bertrand (souvent dictées), pièces d'autres auteurs citées : **sans niveau**, marquées (16 pièces).

*Campagnes d'Italie, d'Égypte et de Syrie* (éd. Rousset, 3 tomes) : 95 à 98 % de son texte est celui des
tomes 29-30. Ce n'est pas une source nouvelle mais une **seconde OCR du même texte** : non découpée, gardée pour
départager les leçons au nettoyage.

### Œuvres de Napoléon Bonaparte (Panckoucke, 1821, 5 tomes)

`scripts/v2_panckoucke.py` : texte **relu** (Projet Gutenberg) et balisé (date `droite`, destinataire `milieu`,
signature `droite`) : 1 939 pièces. Chacune est comparée à la v2 par groupes de 4 mots, puis, pour rattraper
l'OCR abîmé, à la lettre v2 de même date (± 2 jours) par la part de mots communs (≥ 70 %).

- 1 644 pièces déjà dans la v2 : gardées dans le fichier comme **texte de référence relu** (mesure du nettoyage).
- **249 pièces absentes de la v2 gardées** (98 000 mots) : notes du *Moniteur*, discours, préambules, bulletins
  de l'armée d'Espagne (1808), lettres à l'impératrice régente (1813-1814), fragments de juin 1815, lettre à
  Buttafoco (1791), *Souper de Beaucaire* (1793).
- **Contrôle de la v2** : 50 de ces pièces sont dans l'OCR brut mais pas dans la v2. Elles viennent presque toutes
  du recueil Pascal, où elles ne sont pas entre guillemets ; la Correspondance découpée ne perd rien (2 cas
  limites au tome 4).
- 69 pièces datées entre les voisines d'un numéro manquant de la Correspondance en sont **candidates**
  (`candidat_numero_manquant`, ex. le 11ᵉ bulletin, Essling, pour les n° 15244-15245) : proposition à vérifier,
  rien n'est fusionné.
- Généalogie, précis chronologique, galerie militaire : de l'éditeur, marqués.

### Opuscules

`scripts/v2_opuscules.py` : 22 pièces (6 600 mots).
- Libri, *Souvenirs de la jeunesse de Napoléon* (1842) : les extraits cités des manuscrits (*Le Masque
  prophète*, Sampiero, note sur le suicide, réfutation de Rousseau) sont des pièces de niveau 1, avec la phrase
  de Libri qui les introduit ; 6 900 mots de commentaire de Libri à part ; une lettre de Dupuy à Napoléon marquée.
- Compilation royaliste de 1815 (*… par l'auteur du Buonapartiana*) : seules les citations absentes ailleurs
  (13), niveau 3, fiabilité faible ; 20 500 mots de récit hostile non retenus.
- *Napoléon de lui-même* : une pièce de niveau 3, origine à établir.
- *Le Souper de Beaucaire*, éd. Driault : couvert à 72 % par le texte relu de Panckoucke (le reste est la
  présentation de Driault) ; non repris.

### Ce que la v2 contient (découpage terminé, avant nettoyage)

| Source | Pièces | Mots |
|---|---|---|
| Correspondance, tomes 1-28 | 21 959 | 5 160 000 |
| Œuvres de Sainte-Hélène, tomes 29-32 | 289 | 875 000 |
| Bulletins (Pascal), complément | 191 | 114 000 |
| Recueils de lettres, complément | 138 | 99 000 |
| Panckoucke, complément | 249 | 98 000 |
| Opuscules | 22 | 7 000 |
| **Total** | **22 848** | **6 353 000** |

### Échantillon de référence (étape 3, préparation ; 2 décembre 2026, gratuit)

`scripts/v2_echantillon.py` tire 62 documents (graine fixe, puis **liste figée** dans
`napoleon-corpus/metadata/v2_echantillon/ids.json` : l'échantillon ne bouge plus quand les étapes 1-2 sont
corrigées, seul le contenu de chaque document est relu à jour). Catégories : OCR très abîmé (6), bulletins (4),
proclamations (4), ordres à chiffres et tableaux (4), notes de l'éditeur (5), dates républicaines (5), « par ordre »
(2), numéros déduits (2), dates douteuses (3), lettres longues (4) et courtes (5), pièces dont Panckoucke donne un
texte relu (4), tomes 22 et 28, Sainte-Hélène (dictées 3, témoins 2, captivité 1), bulletins Pascal (2), recueils
(2), texte déjà propre (1), Libri (1).

L'étalon (`reference.json`) a été établi en lisant chaque document : **328 erreurs d'OCR** avec leur correction
(seulement les certaines ; un chiffre illisible est noté « ne pas deviner »), **24 notes de l'éditeur** à séparer,
la date exacte, le niveau et l'auteur, et pour 4 pièces les **deux voix à séparer** (décision de Napoléon en marge
d'un rapport de Bertrand ; réfutations de Napoléon sur la relation de Leipzig de Schwarzenberg ; bulletins Pascal
mêlés aux notices de l'éditeur). Le texte relu de Panckoucke n'est pas un étalon automatique : c'est une autre
édition (« Serrurier », « huit mille », « franche intrépidité » sont des variantes, pas des fautes).

Ce que la lecture de l'échantillon a fait corriger dans les étapes 1-2 (gratuit, relancé sur tout le corpus) :
- **en-têtes avalés** : numéros abîmés (« 15:88. — », « 15-489. — », « ■9904. — », « 1/1339 » = 14339, « 1418lt »
  = 14184, « l 14183 ») ; 26 lettres retrouvées, **80 numéros manquants au lieu de 105** ;
- **numérotation décalée** : une ligne « À VITORIA. » qui continue l'en-tête était prise pour une nouvelle lettre
  (n° 14183-14185 décalés) ;
- **dates** : « a » lu pour 2 (« a3 avril » = 23 avril ; 149 dates rectifiées) ; lieu coupé avant une date abîmée
  (« Milan, ayaoréal an iv » → « Milan ») ;
- **bulletins Pascal** : paragraphes du bulletin sans guillemet (suite d'une phrase coupée, paragraphe pris entre
  deux citations) rattachés au texte ; le bloc d'origine est gardé dans l'ordre (`bloc_ordre`) pour que le
  nettoyage fasse le partage avec les notices de l'éditeur ; identifiants stables (`bull-5-p01845`).

Mesure de départ, par règles seules : **dates exactes 46/50 (92 %)** sur les lettres de l'échantillon (seuil exigé
après nettoyage : 97 %). Les quatre écarts demandent de lire le texte (ligne de date restée dans le corps, jour
illisible, date d'un rapport cité prise pour celle de la lettre).

### Comparaison des modèles (2 décembre 2026, 4,62 $ sur un plafond de 5 $)

Consigne : `napoleon-corpus/metadata/v2_consigne_nettoyage.md` ; essais : `scripts/v2_nettoyage.py essai` ;
notation : `scripts/v2_evaluer_nettoyage.py` (validée sur deux témoins : copie à l'identique = 0 mot ajouté ou
perdu ; étalon appliqué = 100 % d'OCR corrigée et de dates). Appels directs (résultats en minutes).

| Modèle | Ajoutés (< 0,5 %) | Perdus (< 1 %) | OCR (≥ 90 %) | Notes (≥ 90 %) | Dates (≥ 97 %) | Voix | Coût |
|---|---|---|---|---|---|---|---|
| copie à l'identique | 0 % | 0 % | 0 % | 21 % | 85 % | 53 % | — |
| gpt-5-nano (réflexion moyenne) | 1,9 % | 2,7 % | 58 % | 38 % | 93 % | 40 % | 0,19 $ |
| gpt-4.1-mini | 0,9 % | 2,6 % | 85 % | 42 % | 95 % | 67 % | 0,16 $ |
| gpt-5-mini | 1,3 % | 2,4 % | 87 % | 79 % | 95 % | 40 % | 0,50 $ |
| gpt-4.1 | 0,7 % | 14,5 % | 91 % | 79 % | 95 % | 60 % | 0,78 $ |
| **gpt-5 (réflexion faible), consigne révisée** | **0,65 %** | **0,9 %** | **95 %** | **96 %** | **100 %** | **100 %** | 1,46 $ |

gpt-5-nano à réflexion faible recopie presque tout (18 % d'OCR corrigée) ; gpt-4.1 abrège les pièces longues (14,5 %
de mots perdus). gpt-5 passe tous les seuils sauf les mots ajoutés (0,65 %), dus pour l'essentiel aux deux pièces à
colonnes mêlées (bulletin Pascal, relation de Leipzig) ; sans elles : 0,26 % ajoutés, 0,5 % perdus.

La consigne a été révisée après le premier essai : ne développer aucune abréviation (« Comm. » n'est pas
« Communiqué »), ne moderniser aucun nom propre (« Grætz », « Henry »), n'écrire aucun commentaire hors de
`doutes` et `date_preuve`. L'étalon a été corrigé trois fois sur la foi de gpt-5, preuves à l'appui : 14 frimaire
an XIV = 5 décembre (et non le 4 imprimé), « 9 thermidor an IV (21 juillet) » incompatibles (mois seulement),
« 39 mai » (19 ou 29 : mois seulement).

Extrapolation au corpus (22 877 documents, 6,38 millions de mots), d'après la consommation mesurée (2,7 tokens
d'entrée et 4,5 de sortie, réflexion comprise, par mot) : gpt-5 par l'API Batch ≈ 160 à 180 $ (appel direct :
≈ 360 $). L'échantillon surreprésente les pièces difficiles : c'est plutôt un majorant.

### Méthode par corrections (gpt-5 écarté : trop cher)

Le modèle ne réécrit plus la pièce : il rend des décisions (corrections citées mot pour mot, classement des
paragraphes, date, niveau), que `scripts/v2_corrections.py` applique ; une correction introuvable n'est pas
appliquée et reste notée. Consigne : `napoleon-corpus/metadata/v2_consigne_corrections.md`. Les longues pièces sont
traitées par tranches d'environ 350 mots (sans risque : rien n'est recopié).

| Essai | Ajoutés | Perdus | OCR | Notes | Dates | Coût échantillon | Corpus (Batch) |
|---|---|---|---|---|---|---|---|
| gpt-4.1-mini, pièce entière | 0,16 % | 0,17 % | 32 % | 29 % | 93 % | 0,08 $ | ≈ 10 $ |
| gpt-5-mini réflexion faible, pièce entière | 0,20 % | 0,23 % | 67 % | 71 % | 95 % | 0,20 $ | ≈ 23 $ |
| gpt-5-mini réflexion faible, tranches | 0,71 % | 0,67 % | 77 % | 79 % | 93 % | 0,47 $ | ≈ 55 $ |

Sur 341 corrections hors étalon du dernier essai, la plupart sont de vraies fautes que l'étalon ne listait pas
(« le2 juillet », « Moniteur da », « lieutenanl-colonel ») ; une minorité modernise ou devine (« l'aigle française »
→ « français », « Sezanne » → « Sézanne », « 3 ou 400 » → « 300 ou 400 », « 80,000 » → « 80 000 »). Chaque correction
étant journalisée (avant / après), elle reste réversible. Total des essais : 5,37 $.

Toutes les sources du dossier `napoleon-corpus/sources/` sont traitées. Points ouverts avant le nettoyage :
les 80 numéros manquants (candidats Panckoucke à vérifier), les 548 pièces sans date, la vérification
manuelle des 50 pièces (`docs/V2_VERIFICATION_DECOUPAGE.md`).

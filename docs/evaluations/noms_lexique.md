# Noms propres abîmés par l'OCR : réparation par un lexique daté Wikidata / Wikipédia (sans modèle)

4 décembre 2026. **Étape 1 de la boucle « sources ↔ Wikipédia »**, gratuite : aucun modèle de langue, aucune requête
réseau (tout vient des fichiers déjà en cache). Un nom réparé (« BERTH1ER » → « BERTHIER ») se rattache à sa personne,
qui fournit ensuite ses titres datés pour lire le reste.

Rien n'est écrit dans les bases ni dans le texte source. Ce qui est produit :
- des **listes de corrections** (avant, après, règle, QID, provenance), appliquées à une copie ;
- une **table de variantes à relire**.

| Fichier | Rôle |
|---|---|
| `graphe/scripts/lexique_noms.py` → `graphe/donnees/lexique_noms.json` | lexique daté des noms (personnes, lieux, titres, fonctions) |
| `scripts/v2_corrections_regles.py --noms` | règle « noms » ajoutée au cadre des corrections par règles |
| `scripts/v2_noms_mesures.py` | toutes les mesures ci-dessous, en une lecture du corpus (≈ 45 s) |
| `data/v2/evaluations/noms_lexique.json` | chiffres, listes complètes des corrections par recueil, échantillons |
| `data/v2/essais/regles*_journal.json` | journal des corrections sur l'étalon (trois réglages) |
| `graphe/donnees/variantes_destinataires.json` | destinataires « non trouvés » : variante → forme existante ou personne (**à relire**) |

## 1. Le lexique daté

Il est construit uniquement à partir de fichiers existants, sans table écrite à la main :
- `registre.json` ;
- `appellations_wikipedia.json` : noms en gras, nom de naissance, surnom, titres, fonctions de l'encadré, alias
  Wikidata ;
- `wikidata_lecteur.json` ;
- `destinataires.json` et `destinataires_cache.json` : personnes des formes « sûr » et « contexte », fiches des
  candidats.

Le résultat contient **14 469 formes** et **2 850 entités** :
- 10 719 formes entières et 3 750 mots de nom (« Talleyrand », tiré de « Charles-Maurice de
  Talleyrand-Périgord ») ;
- par type : 6 740 personnes, 5 502 lieux, 212 titres, 555 fonctions, 129 surnoms, 1 757 institutions,
  360 événements.

Chaque forme garde sa provenance (« registre (Wikidata) », « Wikipédia fr », « Wikidata (alias) »…) et sa période de
validité :
- **personne** : de la naissance à la mort. Quand l'année manque partout, elle est lue dans l'introduction Wikipédia
  (« né le … 1764 »).
- **titre** : de sa création, lue dans la page Wikipédia du titre (« créé en 1809 »), à la mort du titulaire. 39 titres
  sont datés ainsi ; les autres prennent la vie du titulaire. Exemples : « duc de Feltre » 1809–1818, « duc de
  Bellune » 1808–1841. L'alias Wikidata identique à un titre est écarté au profit du titre daté.
- **fonction** : dates de l'encadré.
- **lieu** : toujours valable.

## 2. La règle « noms » (scripts/v2_corrections_regles.py)

Elle passe après les règles existantes, sur des jetons de nom. Un jeton commence par une lettre ; il peut contenir les
chiffres et signes que l'OCR met à la place d'une lettre (« Berth1er », « J)aru », « CL\RKE », « TALLEYRANI) »). Un
chiffre final reste un appel de note, géré par la règle « appels ».

Une correction n'est faite que si **toutes** les conditions suivantes tiennent :

1. **La forme lue** :
   - commence par une capitale et a au moins 4 lettres ;
   - est absente du lexique et de Panckoucke (texte Gutenberg, témoin sans OCR) ;
   - n'est jamais écrite en minuscule dans le corpus (sinon c'est un mot commun : « NAPPES ») ;
   - est **rare**. Deux cas sont admis. Rareté absolue : 2 occurrences au plus dans tout le corpus v2, et la forme
     corrigée au moins 10 fois plus fréquente. Rareté relative : une faute répétée qui pèse au plus 1/50 de la forme
     corrigée (« Hivoli » 13 fois, « Rivoli » 643 fois ; même rapport que la règle « lettres »). L'option
     `--noms-strict` ne garde que la rareté absolue.
2. **La distance** :
   - elle est pondérée : une confusion d'OCR connue coûte 0,5, toute autre opération 1. Les confusions connues sont
     celles de `CONFUSIONS`, plus les chiffres et signes pris pour des lettres (1/i/l, 0/o, \|/l, « i) »/d, « \\ »/n),
     x/n, v/y, j/i, u/li, rn/m…
   - plafond : 0,5 sous 6 lettres, 1 sous 8 lettres, 1,5 au-delà, avec au plus 2 opérations ;
   - au plus **une** opération hors confusion connue, et seulement si le mot porte un **indice d'OCR** : un chiffre,
     un signe, ou des capitales mêlées (« NAroLÉoN », « MioUis ») ;
   - la première lettre ne change que par une confusion connue (« LEMPIRE » n'est pas « Empire ») ;
   - jamais un mot seulement allongé ou tronqué (« Léopol », « Lombardi »), jamais la seule voyelle finale
     (« Camillo » n'est pas « Camille »).
3. **La forme corrigée** :
   - est **valable à la date de la pièce**, d'après la date des règles v2 et non celle de l'étalon. Une pièce sans
     date accepte une forme valable à un moment de 1793–1821 ;
   - est attestée au moins 3 fois dans le corpus, avec une capitale dans au moins 80 % des cas.
4. **Une seule forme candidate.** Sinon il n'y a pas de correction, et l'ambiguïté est notée : « Berlhier » →
   Berthier ou Bertier, « Serur1er » → Serurier ou Serrurier, « Lefervre » → Lefebvre ou Lefèvre.
5. **Pas de modernisation.**
   - Une graphie d'époque attestée reste telle quelle. « Davoust » est dans le lexique (forme du registre) et fréquent :
     on n'y touche pas.
   - Une différence d'accents seule n'est jamais corrigée.
   - La forme écrite est **celle que le corpus emploie le plus** (« Kleber », « Castanos » comme l'édition), dans la
     casse de la forme lue.

Chaque correction porte les QID et les sources de la forme (exemple : `Beggio → Reggio`, QID Q156373 Oudinot duc de
Reggio et Q8471, sources « Wikidata (alias) » et « Wikipédia fr (titre) »).

## 3. Mesures

### a. Étalon (62 pièces, 327 fautes d'OCR dans `reference.json`)

| Réglage | Fautes corrigées | Mots ajoutés | Mots perdus | Corrections de nom | dans l'étalon | hors étalon |
|---|---|---|---|---|---|---|
| règles actuelles seules | 45 (13,8 %) | 28 (0,08 %) | 27 (0,07 %) | — | — | — |
| règles + noms, rareté absolue (`--noms-strict`) | 48 (14,7 %) | 29 (0,08 %) | 28 (0,08 %) | 4 | 3 | 1 |
| **règles + noms** (`--noms`) | **51 (15,6 %)** | 34 (0,09 %) | 33 (0,09 %) | 12 | 6 | 6 |

**Gain : +6 fautes corrigées sur 327.** Les 6 corrections justes sont :
- Macerala → Macerata ;
- La6alle → Lasalle ;
- NAroLÉoN → NAPOLÉON ;
- Osterodc → Osterode ;
- BOXAPARTE → BONAPARTE ;
- Beggio → Reggio.

**Les 6 corrections « hors étalon », examinées une par une, sont toutes justes.** Elles viennent toutes de la même
pièce, `bull-6-p01466` (recueil Pascal, 1 636 mots très abîmés), dont l'étalon n'annote que 11 fautes : il ne relève ni
« cbargéle » ni aucun des noms suivants.

| Forme lue | Correction | Contexte |
|---|---|---|
| Hhin | Rhin | « le corps d'armée du général Lecourbe traversa le Hhin » |
| Rbin (2 fois) | Rhin | « Après le passage du Rbin, le général Fournier… » |
| Bertbier | Berthier | « le prince Bertbier, major-général de l'armée » |
| Bluclier | Blücher | « les troupes de Bluclier, qui commençaient à y pénétrer » |
| Ferlé | Ferté | « dans la direction de la Ferlé-Milon » |

D'où deux lectures du seuil « corrections abusives < 3 % » :
- **selon la définition mécanique** (toute correction hors étalon est abusive) : 6/12 = 50 %. Le seuil n'est pas
  tenu, mais seulement parce que l'étalon est incomplet sur cette pièce ;
- **après examen** : 0 abusive sur 12, le seuil est tenu.

Les « mots ajoutés » (0,09 %, seuil 0,5 %) et les « mots perdus » augmentent de 6 pour la même raison : la notation
compte comme ajouté un mot juste absent de l'étalon. **Proposition** : ajouter ces 6 fautes à l'étalon de
`bull-6-p01466` (décision de l'utilisateur).

Fautes de nom de l'étalon que la règle **ne peut pas** réparer :
- forme absente du lexique : Régulus, Cortona, Rimini, Gyulai, Cilli, Albaredo, et Ney (3 lettres) ;
- faute plus fréquente que la bonne forme dans le corpus, donc indécidable sans contexte : « Levai » 60 fois,
  « Leval » 9 fois ; « Aimeras » 18 fois, « Almeras » 9 fois ;
- découpage du mot : « Gê«e» », « Bel-\nlune » ;
- opération hors confusion connue sans indice d'OCR : BONQPARTE, DEPPEK.

La règle des noms est un petit complément. L'essentiel des 327 fautes (chiffres, dates républicaines, ponctuation,
mots communs) reste l'affaire du nettoyage par modèle.

Honnêteté sur la mise au point : le seuil « 0,5 sous 6 lettres » a été posé après deux abus vus sur l'étalon
(« Cicé » → « Nice », « Parth » → « Partha »). Tous les autres garde-fous ont été posés en regardant les sorties sur
les recueils et les destinataires, pas l'étalon :
- les mots communs (« NAPPES ») ;
- la première lettre (« LEMPIRE ») ;
- l'indice d'OCR (« Asperg » → Aspern, « Verdet » → Vernet, « Wirtemberg » → Wurtemberg) ;
- le mot allongé (« Léopol » → Léopold, « Plotsk » → Polotsk) ;
- la voyelle finale (« Camillo » → Camille).

Le second étalon (P1) dira si la règle tient sur des pièces neuves.

### b. Destinataires « non trouvés » (713 formes de `destinataires.json`)

La règle s'applique au nom cherché avec les dates de la première et de la dernière pièce : la forme corrigée doit
valoir sur toute la période. Un chiffre final est d'abord lu comme une lettre (« ARRIGH1 » → Arrighi), sinon retiré
comme appel de note (« GANTEAUME1 »).

Le nom réparé se rattache, dans l'ordre :
1. à une **forme existante rattachée**. Point (a) de la feuille de route D1 : « MARÉCHAL DAVOLT » devient une variante
   de « MARÉCHAL DAVOUT ». La personne de la forme existante doit être adulte et vivante aux dates de la variante. Une
   forme existante « contexte » (à homonymes) laisse la variante ambiguë ;
2. sinon à une **personne du lexique** valable sur toute la période, par son nom : un titre ou une fonction ne suffit
   pas, ils se résolvent par la date dans `destinataires.py --titres`.

| Résultat | Formes | Lettres |
|---|---|---|
| **rattachées** | **97** | 124 |
| — dont nom réparé | 80 | |
| — dont seul un appel de note retiré | 17 | |
| — par une forme existante / par le lexique | 95 / 2 | |
| ambiguës | 7 | |
| — homonymes de la forme existante : Kellermann, Portalis, Lambert | 3 | |
| — plusieurs personnes du lexique : Jérôme, Colli, Lallement | 3 | |
| — plusieurs formes proches : Serur1er | 1 | |
| à revoir : personne de la forme existante morte avant la lettre | 1 | |
| introuvables | 608 | |
| — dont nom réparé mais aucune personne à ces dates | 24 | |

Les 24 noms réparés sans personne sont des lieux, des titres ou des personnes absentes du lexique : Weimar, Espagne,
Pignatelli, Manfredini, Sucy, Peyron, Zajonchek, Caire… Les 584 autres introuvables n'ont pas de faute réparable par
cette règle : vraies personnes absentes de Wikidata, fragments de date pris pour un destinataire (« TROIS HEURES
APRÈS MIDI »), fautes trop lourdes (« TALLEYMNI> »).

À part, sans correction : 55 formes non trouvées sont pourtant connues du lexique telles quelles, dont 34 avec une
seule personne (« GÉNÉRAL BOURCIER », « M. BARBÉ-MARBOIS », « IBRAHIM-BEY »…). C'est une piste pour `destinataires.py`
lui-même, non comptée dans le gain.

**Échantillon de 40 rattachements tirés au hasard** (empreinte md5 de la forme, donc stable), vérifiés à l'œil :

- **lecture du nom : 40 / 40 justes.** Exemples : KJLMAINE → Kilmaine (1796), GLARKE → Clarke (1808), BERTHIEH →
  Berthier, TALLEVRAXD → Talleyrand (1807), RRUEYS → Brueys (1797), ABR1AL → Abrial (1801), J)ARU → Daru (1809),
  GAUTEAUME → Ganteaume (1799), DAVOLLT → Davout (1815), KLERER → Kléber (1798), PRÉAME\EU → Préameneu, ARRIGH1 →
  Arrighi (1813) ;
- **personne : 38 / 40 justes, soit 5 % d'erreur observée.** Les **2 erreurs viennent toutes deux de la forme
  existante « sûre » de `destinataires.json`**, pas de la réparation :
  - « CITOYEN ROSETTI » (1798) est rattaché à Iordache Ruset-Roznovanu, boyard moldave ; en 1798, en Égypte, c'est
    le consul Carlo Rosetti ;
  - « GÉNÉRAL CAFFARELLI » (1798) est rattaché à Joseph de Caffarelli ; en 1798, c'est son frère Maximilien Caffarelli
    du Falga, général du génie en Égypte.

Erreurs de même nature vues pendant la mise au point, à corriger dans la revue de `destinataires.json` :
- « M. MELZI » / « CITOYEN MELZI » → Giacomo Melzi, mort en 1802, au lieu de Francesco Melzi d'Eril. La variante
  « M. MELZL » est mise « à revoir » ;
- « EUGÈNE » → Q2500562, évêque orthodoxe russe, au lieu d'Eugène de Beauharnais. Les variantes « PRINCE ÇUGÈNE »
  et « PRINCE EUGÈKE » en héritent.

### c. Recueils supplémentaires et Correspondance v2 (rien n'est modifié)

La Correspondance est lue dans `documents_struct.jsonl`, les mêmes pièces que `documents.jsonl`, avec leurs dates.

| Source | Pièces | Noms réparés | Formes distinctes | Pièces touchées | Ambiguïtés laissées |
|---|---|---|---|---|---|
| Correspondance v2 | 21 984 | 2 585 | 1 316 | 2 005 | 19 |
| Chuquet | 5 929 | 1 526 | 662 | 1 227 | 15 |
| Picard et Tuetey | 5 414 | 1 814 | 913 | 1 225 | 29 |
| Lecestre | 1 170 | 484 | 279 | 366 | 4 |
| Brotonne | 1 466 | 63 | 58 | 57 | 2 |
| Pélissier | 131 | 25 | 9 | 17 | 0 |
| Pologne | 10 | 20 | 18 | 9 | 1 |

Corrections les plus fréquentes, par source :
- **Correspondance** : NAPOLÉOX → NAPOLÉON (95), BOXAPARTE → BONAPARTE (44), BERTH1ER → BERTHIER (24),
  NELCHÂTEL → NEUCHÂTEL, DECHÈS → DECRÈS, CLAHKE → CLARKE, Beggio → Reggio ;
- **Chuquet** : Fellre → Feltre (143), Davoul → Davout (58), Bcrthier → Berthier ;
- **Picard** : Ctoud → Cloud (122), CL\RKE → CLARKE (27).

**Échantillon de 30 formes réparées de la Correspondance**, tirées au hasard et vérifiées à l'œil : **29 justes,
1 douteuse** (« Dale » → « Bâle », plausible mais non vérifiée dans le contexte). Exemples justes : Kilmainc,
ViJebsk → Vitebsk, Lanucs → Lannes, Bonillerie → Bouillerie, LenchLenberg → Leuchtenberg, SalaInanque → Salamanque,
Hussie → Russie, Mllnich → Munich, Rellune → Bellune, Xaumburg → Naumburg.

Avant les derniers garde-fous (indice d'OCR, voyelle finale), le même tirage donnait 24 justes sur 30 : Wirtemberg,
Camillo, Ferraro, Salehyeh étaient touchés à tort.

## 4. Limites

- **Couverture du lexique** : 2 850 entités, celles que le graphe, le lecteur et les destinataires ont déjà
  rencontrées. Beaucoup de lieux et de personnes secondaires manquent (Rimini, Gyulai, Cilli). Élargir le lexique
  demanderait des requêtes Wikidata, qui ne sont pas faites ici.
- **Une forme, plusieurs entités** : la correction de la forme est sûre (« Rhin »), mais le QID ne l'est pas toujours.
  Les QID listés sont tous ceux qui portent la forme à cette date ; le choix de la personne revient au rattachement
  (destinataires) ou au lecteur du graphe.
- **Dates de vie strictes** : un mort cité après sa mort (« le général Desaix » en 1805) n'est pas une forme valable
  pour une réparation. C'est prudent, mais cela coûte du rappel.
- **Fautes répétées plus fréquentes que la bonne forme** (« Levai ») : indécidables sans contexte, laissées telles
  quelles.
- **Mots de 4–5 lettres** : seule une confusion connue est admise, mais les risques restent (« Toll » → « Tell »,
  « Melk » → « Molk » dans Picard). Toll est un général russe, Melk la graphie moderne de Mölk.
- **Rareté mesurée sur le corpus v2** : pour les recueils supplémentaires, une graphie propre à l'éditeur peut
  paraître rare. La liste complète des corrections par recueil est dans `noms_lexique.json` (clé `toutes`) pour
  relecture.
- **Personnes héritées** : le rattachement d'une variante hérite de la personne de la forme existante. Il hérite donc
  aussi de ses erreurs (Rosetti, Caffarelli 1798, Melzi, Eugène).

## 5. À relire par l'utilisateur

1. `graphe/donnees/variantes_destinataires.json` : 97 rattachements, 7 ambigus, 1 « à revoir ».
2. Les erreurs de `destinataires.json` révélées ici : Rosetti, Caffarelli (1798), Melzi, Eugène.
3. L'ajout des 6 fautes de nom à l'étalon de `bull-6-p01466`.
4. Un coup d'œil sur les corrections de Picard et Chuquet de moins de 6 lettres.

**Suite possible** :
- appliquer la règle aux sorties du nettoyage par modèle, comme garde-fou ou comme complément ;
- variante payante du banc P1 : voir [V2_BASE_FINALE.md](../V2_BASE_FINALE.md), § 3.b.

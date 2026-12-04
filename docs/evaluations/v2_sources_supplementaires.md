# Recueils supplémentaires : découpage par règles (v2, point 0)

Produit par `scripts/v2_sources_supplementaires.py`, sans modèle de langue. Texte OCR d'Internet Archive, jamais corrigé ici. Sources et choix : [SOURCES_SUPPLEMENTAIRES.md](../SOURCES_SUPPLEMENTAIRES.md). Détail par pièce : `data/v2/sources_supplementaires/<recueil>.jsonl` (non versionné).

| Recueil | Pièces | Numéros attendus | Manquants | Date fiable | Date lue malgré l'OCR | Conflits | Écart avec les voisines | Absente | Hors 1785-1821 | Déjà dans le corpus | Mots | Nettoyage v2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Lecestre, Lettres inédites de Napoléon Iᵉʳ (1897) | 1170 | 1225 | 56 | 949 (81 %) | 96 | 6 | 28 | 91 | 3 | 85 (7 %) | 217 666 | ≈ 1,78 $ |
| Chuquet, Ordres et apostilles de Napoléon (1911-1912) | 5929 | 6876 | 947 | 4955 (84 %) | 193 | 80 | 174 | 527 | 8 | 588 (10 %) | 494 568 | ≈ 4,06 $ |
| Pélissier, Le Registre de l'île d'Elbe (1897) | 131 | — | — | 112 (85 %) | 5 | 0 | 3 | 11 | 2 | 0 (0 %) | 36 981 | ≈ 0,30 $ |
| Supplément à la Correspondance : l'Empereur et la Pologne (1908) | 10 | 11 | 1 | 5 (50 %) | 0 | 0 | 4 | 1 | 0 | 0 (0 %) | 7 529 | ≈ 0,06 $ |
| Brotonne, Lettres inédites de Napoléon Iᵉʳ (1898) | 1466 | 1505 | 39 | 1403 (96 %) | 2 | 8 | 12 | 21 | 1 | 135 (9 %) | 95 803 | ≈ 0,79 $ |
| Picard et Tuetey, Correspondance inédite conservée aux Archives de la guerre (1912-1925) | 5414 | 7668 | 2255 | 2979 (55 %) | 130 | 4 | 122 | 2014 | 45 | 241 (4 %) | 1 022 571 | ≈ 8,39 $ |

Total : 1 875 118 mots, soit ≈ 15,38 $ de nettoyage v2 en Batch (8,2 $ par million de mots, coût mesuré sur le pilote 1805).

« Date fiable » : les deux calendriers concordent (± 1 jour) ou un seul est imprimé et lisible. « Déjà dans le corpus » : au moins 30 % des suites de 6 mots de la pièce se retrouvent dans un même passage du corpus actuel (v1), une même pièce v2 ou une pièce d'un autre recueil supplémentaire. Le texte OCR n'étant pas corrigé, ce chiffre est un minimum.

## Lecestre, Lettres inédites de Napoléon Iᵉʳ (1897)

- Pièces : 1170 ; types : lettre 1158, pièce 12.
- Dates : de 1799-12-18 à 1815-06-19 ; fiabilité : un seul calendrier 896, lue malgré l'OCR 95, absente 91, concordent 53, un seul calendrier ; écart avec les voisines 25, conflit 6, lue malgré l'OCR ; écart avec les voisines 2, un calendrier illisible 1, conflit ; écart avec les voisines 1.
- Numéros 1 à 1225 : 56 manquants (en-têtes illisibles ou collés au texte) ; premiers : 9, 40, 50, 53, 83, 116, 141, 175, 269, 284, 294, 314, 341, 345, 374, 487, 493, 495, 497, 510, 517, 543, 607, 616, 694 ….
- Destinataires les plus fréquents : A M. Fouche (39); Au Général Savary, Duc De Rovigo (39); Au General Savary, Duc De Rovigo (39); A M. De Champagny, Duc De Cadore (28); Au Comte Fouché (25); Au Général Clarke, Duc De Feltre (24); A M. Fouché (22); A M. Maret, Duc De Bassano (21); Au Prince De Neuchatel (20); Au Comte Mollien (20); A Joseph Napoléon (18); A M. De Champagny (15); Au Prince Eugène Napoléon (14); A M. Fouché, Duc D'Otrante (14); A Louis Napoleon (13); Au Comte Fouche (12); Au Comte Bigot De Preameneu (12); A Joseph Napoleon (11); Au General Clarke, Duc De Feltre (11); Au Comte Bigot De Préameneu (11).
- Hors 1785-1821 (date mal lue ou pièce d'éditeur) : 3, ex. lecestre-1-00252 (0180-03-25), lecestre-1-00264 (0180-04-18), lecestre-1-00346 (1838-09-06).
- Déjà présentes, exemples : lecestre-1-00008 → v2:pan-3-0213 « Œuvres de Napoléon Bonaparte (Panckoucke » (55 %); lecestre-1-00031 → v1:17663 « 13170. AU VICE-AMIRAL DECRÈS, MINISTRE D » (67 %); lecestre-1-00033 → v1:11150 « 5392. AU GÉNÉRAL BERTHIER, MINISTRE DE L » (70 %); lecestre-1-00048 → v2:corr-07-05618 « AU CITOYEN TALLEYRAND, MINISTRE DES RELA » (50 %); lecestre-1-00051 → v2:corr-07-05886 « AU GÉNÉRAL GOUVION SAINT-CYR, AMBASSADEU » (75 %); lecestre-1-00057 → v2:corr-02-01316 « AU GÉNÉRAL LESPINASSE. » (33 %).

Exemples (début du texte OCR, non corrigé) :

- `lecestre-2-00687` 1810-09-27 (un seul calendrier) — AU  GÉNÉRAL  CLARKE,  DUC  DE  FELTRE — « Donnez ordre qu'on mette aux arrêts pour un mois l'officier du 28° de dragons qui a reçu ordre de fournir 100 … »
- `lecestre-1-00321` 1808-07-16 (un seul calendrier) — A  JOSEPH  NAPOLÉON — « Je VOUS envoie fies lettres que le j^énéral Lefebvre a prises à Catalayud, dans son expédition du 0. Vous y ve… »
- `lecestre-2-00839` sans date (absente) — AU  GKXÉU AL  COMTE  BERTRAND — « Je reçois votre lettre de Laybacli du 1" juillet sur la province de Cattaro. Nonuiicz-y un bon subdéléyué, env… »
- `lecestre-1-00104` 1806-02-21 (lue malgré l'OCR) — AU  PRINCE  EUGÈNE — « Vous trouverez ci-joint une déclaration faite par le général Solignac. Pourvoyez à la rentrée des 5 millions d… »
- `lecestre-1-00156` 1807-05-18 (un seul calendrier) — A  M.  FOUCHE — « Je reçois vos lettres du 8 et du 9. Celle du 8 contient une chose si extraordinaire de Lombez, que ce ne peut … »

## Chuquet, Ordres et apostilles de Napoléon (1911-1912)

- Pièces : 5929 ; types : apostille 5309, ordre 620.
- Dates : de 1785-01-29 à 1815-06-21 ; fiabilité : un seul calendrier 4398, concordent 557, absente 527, lue malgré l'OCR 154, un seul calendrier ; écart avec les voisines 141, conflit 80, un calendrier illisible 39, conflit ; écart avec les voisines 27, lue malgré l'OCR ; écart avec les voisines 5, un calendrier illisible ; écart avec les voisines 1.
- Numéros 1 à 6876 : 947 manquants (en-têtes illisibles ou collés au texte) ; premiers : 37, 41, 52, 54, 63, 92, 93, 98, 105, 106, 108, 109, 116, 117, 123, 124, 127, 131, 132, 137, 140, 143, 153, 156, 167 ….
- Destinataires les plus fréquents : A Berthier (165); A Berlhier (49); A Davout (36); A Davoul (33); A Clarke (27); A Ney (16); A Berihier (14); A Davoui (10); A Davoiit (9); A Decrès (7); A Dejean (5); A Berthicr (5); A Berfhier (5); A Forfait (4); A Berîhier (4); A Bertliier (4); A Mathieu Dumas (4); A Bessières (4); A Talleyrand (3); A De Jean (3).
- Hors 1785-1821 (date mal lue ou pièce d'éditeur) : 8, ex. chuquet-1-00324 (0179-11-12), chuquet-1-00481 (1823-10-09), chuquet-1-00545 (1705-06-13), chuquet-1-00623 (1826-11-01), chuquet-3-04231 (1890-07-20), chuquet-4-05492 (1870-12-12), chuquet-4-05944 (1833-04-03), chuquet-4-06679 (1784-05-03).
- Déjà présentes, exemples : chuquet-1-00014 → v2:corr-16-13437 « AU GÉNÉRAL MOUTON, COMMANDANT LA DIVISIO » (33 %); chuquet-1-00077 → v1:2737 « 4505. AU GÉNÉRAL BERTHIER, MINISTRE DE L » (75 %); chuquet-1-00119 → lecestre-1-00006 « lecestre-1-00006 » (33 %); chuquet-1-00128 → picard-2-02440 « picard-2-02440 » (40 %); chuquet-1-00191 → v1:16361 « 12211. AU GÉNÉRAL CLARKE. » (33 %); chuquet-1-00234 → v2:corr-06-05122 « AU GÉNÉRAL BERNADOTTE, COMMANDANT EN CHE » (50 %).

Exemples (début du texte OCR, non corrigé) :

- `chuquet-3-03110` 1801-11-24 (concordent) — A  B^rihier — « Vous pouvez l'aire passer cent mille francs à Cadix pour les frais de l'expédition.… »
- `chuquet-2-01453` 1807-03-02 (lue malgré l'OCR) — A   Dcjcan — « Je suppose que le général de i)rigadc Préval pourra se rendre à Pontiv3\ pour y connnander la cavalerie. S'il… »
- `chuquet-3-03841` sans date (absente) — 3841.  Vallariolid,  8  janvier  18U9. — « Il y a en général, de rincoiivénienl à déplacer les dé- pôts; la guerre d'Espagne faite. Ions ces dépôts chan-… »
- `chuquet-4-06255` 1813-11-28 (un seul calendrier) — 6255.  —  Paris,  28  novembre  1813. — « L'exportation des pierres à feu à l'étranger est défendue jusqu'à ce qu'il en soit autrement ordonné.… »
- `chuquet-1-00492` 1802-10-31 (concordent) — A   Talleyrand — « Vous ferez toucher, citoyen ministre, au général Ney les appointements qu'avait le citoyen Verninac et ses tra… »

## Pélissier, Le Registre de l'île d'Elbe (1897)

- Pièces : 131 ; types : lettre 125, pièce 6.
- Dates : de 1814-02-22 à 1818-02-20 ; fiabilité : un seul calendrier 112, absente 11, année déduite de la pièce précédente 5, un seul calendrier ; écart avec les voisines 3.
- Destinataires les plus fréquents : Au Grand Maréchal Bertrand (57); Au Général Drouot (45); Au Trésorier Peyrusse (13); Au Gouverneur Drouot (3); Au Grand-Maréchal Bertrand (2); Au Commandant Du Génie Raoul (2); Au Géúnéral Drouot (1); Au Grand Marechal Bertrand (1); Au Trésorier Pevrusse (1).
- Hors 1785-1821 (date mal lue ou pièce d'éditeur) : 2, ex. pelissier-1-00032 (1844-07-30), pelissier-1-00090 (1874-11-20).

Exemples (début du texte OCR, non corrigé) :

- `pelissier-1-00083` 1814-10-30 (un seul calendrier) — AU GÉNÉRAL DROUOT — « Rappel de l'officier et des troupes du génie en garnison à la Pianosa. Faites revenir l'officier du génie qui … »
- `pelissier-1-00039` 1814-08-09 (un seul calendrier) — AU GÉNÉRAL DROUOT — « Déplacements du chebec et autres bàliments, Le chebec L Etoile doit ètre parti pour Lon- gone pour l'évacuatio… »
- `pelissier-1-00102` 1814-12-24 (un seul calendrier) — AU GRAND MARÉCHAL BERTRAND — « celle rue, et présentez-moi un devis de ce qu faudrait pour réparer. le pavé, de manière qu l'eau ni les ordur… »
- `pelissier-1-00013` 1814-07-03 (un seul calendrier) — AU GRAND MARÉCHAL BERTRAND — « Na SE à l'ile d'Elbe, р. 153). rs ЕЕ et les tuiles ; ainsi l'architecte n'aura à traiter que la main d'œuvre. … »
- `pelissier-1-00019` 1814-07-14 (un seul calendrier) — AU GRAND-MARÉCHAL BERTRAND — « Briquetterie de Saint-Martin. Je désirerais que l'établissement du four à briques fùt pris à mon compte, et qu… »

## Supplément à la Correspondance : l'Empereur et la Pologne (1908)

- Pièces : 10 ; types : pièce 8, allocution 2.
- Dates : de 1800-02-10 à 1813-12-18 ; fiabilité : un seul calendrier 5, un seul calendrier ; écart avec les voisines 3, absente 1, lue malgré l'OCR ; écart avec les voisines 1.
- Numéros 1 à 11 : 1 manquants (en-têtes illisibles ou collés au texte) ; premiers : 7.
- Destinataires les plus fréquents : .

Exemples (début du texte OCR, non corrigé) :

- `pologne-1-00006` 1813-04-18 (un seul calendrier) — VI.  —  Décision  concernant  la  garde — « Paris, le ~\ mars 1810 '^ Le ministre ne doit jamais faire aucune pro- position^^ pour ma garde, que je ne la … »
- `pologne-1-00003` 1800-03-13 (un seul calendrier ; écart avec les voisines) — III.  —  Arrêté  concernant  Tcrganisation — « Les Consuls de la République, sur la propo- sition du ministre de la guerre *^ arrêtent: « Article premier. — … »
- `pologne-1-00008` 1813-06-18 (un seul calendrier) — VIII.  —  Décret  concernaut  l'organisation — « Napoléon, empereur des Français, roi d'Italie, protecteur de la Confédération du Rhin, etc., etc. nous avons d… »
- `pologne-1-00011` 1813-12-18 (un seul calendrier) — XI.  —  Décret  concernant  la  réorganisation — « Napoléon, empereur des Français, roi d'Ita- lie, protecteur de la Confédération du Rliin, médiateur de la Conf… »
- `pologne-1-00001` sans date (absente) — I.  —  Lettre  au  ministre  de  la  guerre  (Schérer) — « Le citoyen Zayonchek'^" a servi à rArmée d'I- talie avec beaucoup de zèle. C'est un des compa- gnons de Kosciu… »

## Brotonne, Lettres inédites de Napoléon Iᵉʳ (1898)

- Pièces : 1466 ; types : pièce 944, lettre 522.
- Dates : de 1793-01-11 à 1815-06-11 ; fiabilité : un seul calendrier 1315, concordent 88, absente 21, un seul calendrier ; lue en fin de pièce 18, conflit 8, un seul calendrier ; écart avec les voisines 5, conflit ; écart avec les voisines 4, concordent ; écart avec les voisines 3, concordent ; lue en fin de pièce 2, lue malgré l'OCR 2.
- Numéros 1 à 1505 : 39 manquants (en-têtes illisibles ou collés au texte) ; premiers : 23, 30, 101, 144, 223, 250, 291, 316, 368, 430, 479, 481, 600, 608, 614, 667, 710, 714, 718, 721, 730, 800, 854, 1014, 1056 ….
- Destinataires les plus fréquents : A M. De Champagny, Duc De Cadore, Ministre Des Relations Ext (77); A M. Maret, Duc De Bassano, Ministre Des Relations Extérieur (67); A Alexandre, Prince De Neuchatel Et De Wagram, Major Général (36); A M. Fouché, Ministre De La Police Générale, À Paris (35); A M. Fouché, Duc D'Otrante, Ministre De La Police Générale,  (31); A Alexandre, Prince De Neuchatel, Major Général De L'Armée D (11); A M. Gaudin, Duc De Gaete, Ministre Des Finances, À Paris (11); A M. De Champagny, Ministre Des Relations Extérieures, À Par (10); A M. De Talleyrand, Ministre Des Relations Extérieures, À Pa (8); A M. Gaudin, Ministre Des Finances, À Paris (6); A M. Portalis, Ministre Des Cultes, À Paris (5); A Alexandre, Prince De Neuchatel, Major Général De La Grande (5); A Joachim Napoléon, Roi Des Deux-Siciles, À Naples (5); A M. Régnier, Duc De Massa, Grand-Juge, Ministre De La Justi (4); A M. De Champagny, Duc De Cadore, Intendant Général De La Co (4); A M. Régnier, Grand-Juge, Ministre De La Justice, À Paris (3); A M. Lebrun, Architrésorier De L'Empire, À Gênes (3); A M. De Talleyrand, Prince De Bénévent, Ministre Des Relatio (3); A M. De Champagny, Ministre Des Relations Extérieures (3); A M. De Champagny, Ministre Des Relations Extérieures, À Bay (3).
- Hors 1785-1821 (date mal lue ou pièce d'éditeur) : 1, ex. brotonne-1-01437 (1845-04-28).
- Déjà présentes, exemples : brotonne-1-00019 → chuquet-1-00169 « chuquet-1-00169 » (33 %); brotonne-1-00020 → chuquet-1-00170 « chuquet-1-00170 » (67 %); brotonne-1-00042 → v2:corr-13-11176 « AU MARÉCHAL DAVOUT. » (33 %); brotonne-1-00045 → chuquet-3-03142 « chuquet-3-03142 » (60 %); brotonne-1-00050 → v1:12389 « 6548. AU GÉNÉRAL BERTHIER. » (50 %); brotonne-1-00053 → v2:corr-07-05793 « AU CITOYEN CHAPTAL, MINISTRE DE L'INTÉRI » (33 %).

Exemples (début du texte OCR, non corrigé) :

- `brotonne-1-00680` sans date (absente) — 680. — Au PRINCE LEBRUN, Architrésorier de l'Empire, — « Le roi de Hollande a donné beaucoup de licences, puisqu'il en est arrivé dans nos ports sous le n° 420. Faites… »
- `brotonne-1-00317` 1808-07-01 (un seul calendrier) — 317. — Au COMTE DE CHAMPAONY, Ministre des Relations Extérie — « Monsieur de Champagny, Berlin ne trouve point de blé et en a un pressant besoin. Ecrivez au sieur Bourgoing, à… »
- `brotonne-1-00831` 1811-06-19 (un seul calendrier) — 831. — Au COMTE BIGOT DE PRÉAMENEU, Ministre des Cultes, à P — « Monsieur le Comte Bigot de Préameneu, je vous prie de vous rendre à 7 heures à Saint-Cloud avec le cardinal, l… »
- `brotonne-1-01369` 1815-03-27 (un seul calendrier) — 1369. — Au GÉNÉRAL COMTE DROUOT, Aide-Major Général de la Gr — « Paris, 27 mars 1815: Monsieur le Comte Drouot, tous les officiers à la suite ou à demi-solde qui m'ont suivi à… »
- `brotonne-1-00102` 1805-08-15 (concordent) — A M. LEBRUN, Architrésorier de l'Empire, à Gênes — « Mon Cousin, je suis instruit qu'on vexe les habitants de Gênes pour les logements. Il est convenable que les o… »

## Picard et Tuetey, Correspondance inédite conservée aux Archives de la guerre (1912-1925)

- Pièces : 5414 ; types : pièce 3193, lettre 2221.
- Dates : de 1790-01-01 à 1819-06-30 ; fiabilité : un seul calendrier 2943, absente 2014, un seul calendrier ; lue en fin de pièce 162, lue malgré l'OCR 129, un seul calendrier ; écart avec les voisines 107, concordent 36, lue malgré l'OCR ; écart avec les voisines 8, un seul calendrier ; lue en fin de pièce ; écart avec les voisines 5, conflit 4, conflit ; lue en fin de pièce 2, conflit ; écart avec les voisines 2, un calendrier illisible 1, concordent ; lue en fin de pièce 1.
- Numéros 1 à 7668 : 2255 manquants (en-têtes illisibles ou collés au texte) ; premiers : 2, 4, 6, 11, 12, 13, 14, 15, 16, 20, 22, 23, 24, 26, 27, 32, 36, 39, 41, 42, 43, 45, 46, 47, 49 ….
- Destinataires les plus fréquents : Au Général Clarke (348); Au General Clarke (289); Au Marechal Berthier (235); Au Maréchal Berthier (203); Au Général Dejean (89); Au Gënëral Clarke (83); Au General Dejean (71); Au Général Clarke (1) (30); Au Marëchal Berthier (26); Au Gënëral Dejean (26); Au General Clarke (1) (26); Au Général Lacuëe (26); Au Marechal Berthier (1) (20); Au Maréchal Bertiiier (20); Au Maréchal Berthier (1) (19); Au General Lacuëe (18); Au Général Lacuée (17); Au Marechal Bertiiier (9); Au Gënëral Lacuëe (9); Au General Lacuee (8).
- Hors 1785-1821 (date mal lue ou pièce d'éditeur) : 45, ex. picard-1-00272 (1886-01-30), picard-1-00345 (1886-03-18), picard-1-00467 (0180-05-30), picard-1-00474 (1886-06-07), picard-1-00658 (1896-09-19), picard-1-00680 (1866-09-21), picard-1-00738 (1886-10-01), picard-1-00867 (1867-01-11).
- Déjà présentes, exemples : picard-1-00021 → chuquet-3-03186 « chuquet-3-03186 » (36 %); picard-1-00155 → lecestre-2-01172 « lecestre-2-01172 » (50 %); picard-1-00204 → v2:pan-3-0361 « Œuvres de Napoléon Bonaparte (Panckoucke » (35 %); picard-1-00206 → chuquet-4-05352 « chuquet-4-05352 » (40 %); picard-1-00218 → chuquet-4-05363 « chuquet-4-05363 » (60 %); picard-1-00239 → chuquet-4-05367 « chuquet-4-05367 » (66 %).

Exemples (début du texte OCR, non corrigé) :

- `picard-3-03545` 1809-09-10 (un seul calendrier) — 3545. – DÉCISION. — « Approuvé la coupe de 80.000 cordes de bois de chauffage, à condition que les 240.000 florin») qui doivent en ê… »
- `picard-2-01798` 1808-04-15 (un seul calendrier) — AU GENERAL CLAMŒ — « Accordé. NAPOLÉON. Bayonne, 15 avril 1808. Bayoïrne, 15 avril 1808. Approuvé. NAPOLÉON.… »
- `picard-3-04279` 1810-06-08 (un seul calendrier) — 4379. DECISION. — « NAPOLÉON. Saint-Cloud, 8 juin 1810. Saht-CIoud, 8 juin 1810. Le bataillon de ce régiment qui est à Berg-op-Zoo… »
- `picard-5-07554` 1812-09-09 (un seul calendrier) — 7554. DECISION. — « Accordé. NAPOLÉON. 7&65. DÉCISION (I). De quelles munitions? Id. Id. Id. 7956. – AU MARÉCHAL BERTHIER. Mon Cou… »
- `picard-1-00609` 1808-08-28 (un seul calendrier ; écart avec les voisines) — AU GENERAL DEJEAN — « Monsieur Dejean, je désire que le munitionnaire des vivres ait nn magasin à Wesel pour nourrir la garnison de … »

## Contrôle à l'œil

30 pièces tirées au hasard (graine 3) : numéro, première ligne de l'en-tête, début du texte. Verdict noté à la main dans la colonne de droite après lecture.

| Pièce | En-tête | Début du texte |
|---|---|---|
| `chuquet-3-03204` | 3204.  -    La  Malmaison,  3('  pluviôse  an  XIII    19  février  18 | On propose d'accordei' un empl.ii d(* major au sii-ui' l.o\. ehef des- cadron no |
| `picard-1-01481` | 1481. DECISION. | Le ministre 3e la guerre sollicite les ordres de l'Empereur sur la destination u |
| `picard-1-00344` | 344. – AU MARECHAL BEKTHIER. | Paris, 18 roai's M06. Mon Cousin, ne faites point évacuer Braunau que Wûrzburg n |
| `chuquet-2-01148` | 1148.    —    Paris,    29  nivôse    an   VIII    (19   janvier   180 | Maret aux sepf ministres. Le premier Consul me charge de vous inviter, citoyen m |
| `chuquet-4-05799` | 5799.  —  Paris,  20  mars  1812. | Il est accordé, pour les travaux à faire cette année au château de Vincennes, un |
| `picard-2-01738` | (1) Sans Signature ni date, de la main de Marct; extraites du « Travai |  |
| `brotonne-1-00539` | 539. — Au COMTE DE LACÉPÈDE, Grand Chancelier de la Légion d'honneur,  | J'ai reçu vos lettres ; vous savez que je ne puis pas adhérer à vos demandes. J' |
| `picard-2-02160` | 2160. DECISION (1}. | Diriger le régiment sur Metz les canonniers seront ce que coudra le grand-duc. F |
| `picard-1-01218` | 1218. AU MARËCIIAL BERTHIER (1). | Le major général me remettra sur une feuille de papier le nom des généraux de br |
| `lecestre-2-01123` | 1123. —  AU  ROI  JOSEPH   (2). | J'ai reçu votre lettre (3). Il y a trop d'esprit pour la position où je me trouv |
| `picard-2-01775` | 1775. – DÉCISION. | Saint-Ctoud, l* avril 189$. Diriger tout cela sur Burgos. NAPOLÉON. |
| `lecestre-1-00224` | 224.  —  A  JEROME  NAPOLÉON, | Je voulais me taire sur toutes vos démarches ; mais mon ambas- sadeur à Vienne m |
| `picard-5-07139` | 7139. DÉCISION (1). | Les placer dans les 7e, 88 et 9°"régiments de lanciers et dans les régiments ita |
| `brotonne-1-00458` | 458. — Au COMTE FOUCHÉ, Ministre de la Police Générale, à Paris. | Faites-moi un rapport sur les commandants que vous avez donnés à la garde nation |
| `chuquet-3-03611` | 3(113.    —   Varsovie,    6   janvier    1807. | On propose d(.' retenir le cinquième de la solde de retraite du général Colli (1 |
| `picard-1-00492` | 492. – AU GENERAL DEJEAN. | Saint-CIoud, 19 J<&t J8M. Saint-CIoud. 20 juin 1806. NAPOLÉON. Saint-Clou~, 20 j |
| `chuquet-3-03129` | 3129.  —  Paris,  25  ffcniniuil  an  X  (15  avril  1802). | .1 lirilhirr. 11 est nécessaire de l'aire joreiKlrc possession de Porto h\^rrajo |
| `chuquet-2-02305` | 2305.   —  Vitebsk.  h  août    1812. | Faut-d faire partn- pour la l-rance, alin de réorganiser deux com- pagnies d'art |
| `picard-3-04048` | 4048. DECISION. | Reovoyé tout ce qui n'est relatrf qifà l'Autriche. NAPOt~ON. 4046. – DECISION (1 |
| `brotonne-1-00475` | 475. — Au COMTE DE CHAMPAGNY, Ministre des Relations Extérieures, à Sc | Monsieur de Champagny, il est nécessaire d'envoyer un courrier à Dresde pour ins |
| `picard-1-00265` | 265. – DECISION (1). | Lieutenants d'artillerie proposés pour le grade de capitaine tant a l'ancienneté |
| `picard-5-07120` | 7120. AU GÉNÉRAL LACUEE. | Monsieur le comte de Cessac, j'ai reçu votre rapport d'aujourd'hui sur la soumis |
| `picard-1-00466` | 466. AU GENERAL DEJEAN. |  |
| `brotonne-1-00577` | 577. - A M. DE CHAMPAGNY, Duc DE CADORE, Ministre des Relations Extéri | Monsieur le Duc de Cadore, je vois que les Suisses m'ont envoyé un ambassadeur,  |
| `chuquet-4-06259` | 6259.  —  Paris,  28  novembre  1813. | Au duc de Fellre. Vous portez le 1er corps pour 44 bataillons. Mais, aus- sitôt  |
| `picard-2-02423` | 2423. – AU GÉNÉRAL CLARKE. | Monsieur le général Clarke, les 1S0 chevaux des trois régiments de hussards appa |
| `picard-5-07654` | 7654. – DECISIONS (1). | Renvoyé au ministre du commerce pour me parler de cette proposition. Renvoyé au  |
| `chuquet-2-01523` | 1523    —  Paris.   4  mars   1809. | On demande un traitement extraordinaire pour le général Lauber- dière (^). comma |
| `chuquet-3-03080` | 3080.  —  Paris,   18  fructidor  an  IX  (5  septcnil)re   I80t). | Le corps du général Augereau se trouve extrêiuement faible, puisqu'il est obligé |
| `picard-2-02337` | 2337. DECISION. | Donnez ordre pour qu'il pas- se. NAPOLÉON. 2338. DËCIStONS (1). Erfurt, 30 septe |

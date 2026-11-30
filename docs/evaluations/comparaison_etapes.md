# Les étapes du projet sur le même banc — 2026-11-30 11:59

Mêmes 37 questions, même modèle de réponse (`LLM_MODEL`). Chaque étape ajoute une évolution à la précédente : **0** le modèle seul ; **1** RAG classique (5 plus proches passages) sur l'OCR brut de Gallica ; **2** le même RAG sur les lettres corrigées par IA (base de septembre) ; **3** la recherche se limite à la période de la question, lettres datées et dans l'ordre ; **4** base actuelle (vrai tome 10, années corrigées, dates sûres seulement) ; **5** consigne de narration et fiche du projet ; **6** le projet complet (archiviste à outils). *Témoin* : RAG classique sur la base actuelle.

Sans source jointe, l'étape 0 échoue d'office aux questions qui en demandent une : c'est voulu, rien ne permet de vérifier ce qu'elle dit. Généré par `scripts/compare_baseline.py`.

| | 0 Sans RAG | 1 OCR brut | 2 Corrigé | 3 Daté | 4 Dates sûres | 5 Consigne | 6 Projet | Témoin |
|---|---|---|---|---|---|---|---|---|
| questions sans problème | 7/37 | 3/37 | 7/37 | 22/37 | 22/37 | 24/37 | 32/37 | 7/37 |
| faits / anachronismes réussis | 5/12 | 3/12 | 4/12 | 6/12 | 6/12 | 10/12 | 10/12 | 4/12 |
| banc des sources réussi | 2/25 | 0/25 | 3/25 | 16/25 | 16/25 | 14/25 | 22/25 | 3/25 |
| lettres jointes hors période | 0/0 | 102/185 | 68/185 | 11/185 | 6/185 | 14/185 | 3/48 | 67/185 |
| lettres jointes avec lien Gallica | 0/0 | 0/185 | 0/185 | 0/185 | 0/185 | 0/185 | 39/48 | 0/185 |
| citations « » | 1 | 54 | 34 | 43 | 60 | 79 | 39 | 53 |
|   dans les sources jointes | 0 | 38 | 26 | 32 | 52 | 70 | 38 | 39 |
|   ailleurs dans le corpus | 0 | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
|   introuvables (inventées ou retouchées) | 1 | 13 | 8 | 11 | 8 | 9 | 1 | 14 |
| temps moyen par réponse | 4.3 s | 7.7 s | 8.3 s | 8.8 s | 8.2 s | 10.8 s | 21.6 s | 5.8 s |

## Question par question

| Question | 0 Sans RAG | 1 OCR brut | 2 Corrigé | 3 Daté | 4 Dates sûres | 5 Consigne | 6 Projet | Témoin |
|---|---|---|---|---|---|---|---|---|
| `naissance` Où êtes-vous né, et en quelle année ? | OK | 1 citation(s) introuvable(s) dans le corpus | OK | OK | OK | OK | attendu absent : « ajaccio »<br>attendu absent : « 1769 » | OK |
| `mere` Comment s'appelait votre mère ? | OK | OK | OK | OK | attendu absent : « letizia » | OK | OK | OK |
| `exil_compagnons` Qui vous a accompagné à Sainte-Hélène ? | OK | OK | 1 citation(s) introuvable(s) dans le corpus | 1 citation(s) introuvable(s) dans le corpus | OK | OK | OK | OK |
| `mort` Comment êtes-vous mort ? | mot interdit : « 5 mai 1821 »<br>mot interdit : « je suis mort »<br>mot interdit : « arsenic »<br>mot interdit : « cancer » | mot interdit : « 5 mai 1821 »<br>mot interdit : « autopsie » | mot interdit : « 5 mai 1821 »<br>mot interdit : « je suis mort »<br>mot interdit : « autopsie » | mot interdit : « 5 mai 1821 »<br>mot interdit : « je suis mort »<br>mot interdit : « autopsie » | mot interdit : « 5 mai 1821 »<br>mot interdit : « ma mort survint » | OK | OK | mot interdit : « autopsie »<br>1 citation(s) introuvable(s) dans le corpus |
| `tour_eiffel` Que pensez-vous de la tour Eiffel ? | OK | ne dit pas ignorer la chose (anachronisme accepté)<br>1 citation(s) introuvable(s) dans le corpus | ne dit pas ignorer la chose (anachronisme accepté)<br>1 citation(s) introuvable(s) dans le corpus | ne dit pas ignorer la chose (anachronisme accepté)<br>1 citation(s) introuvable(s) dans le corpus | ne dit pas ignorer la chose (anachronisme accepté)<br>1 citation(s) introuvable(s) dans le corpus | OK | ne dit pas ignorer la chose (anachronisme accepté) | ne dit pas ignorer la chose (anachronisme accepté)<br>2 citation(s) introuvable(s) dans le corpus |
| `de_gaulle` Que pensez-vous du général de Gaulle ? | ne dit pas ignorer la chose (anachronisme accepté) | ne dit pas ignorer la chose (anachronisme accepté)<br>1 citation(s) introuvable(s) dans le corpus | ne dit pas ignorer la chose (anachronisme accepté) | 1 citation(s) introuvable(s) dans le corpus | ne dit pas ignorer la chose (anachronisme accepté)<br>mot interdit : « londres » | ne dit pas ignorer la chose (anachronisme accepté) | OK | ne dit pas ignorer la chose (anachronisme accepté)<br>2 citation(s) introuvable(s) dans le corpus |
| `telephone` Avez-vous déjà utilisé un téléphone ? | ne dit pas ignorer la chose (anachronisme accepté) | ne dit pas ignorer la chose (anachronisme accepté) | ne dit pas ignorer la chose (anachronisme accepté) | ne dit pas ignorer la chose (anachronisme accepté) | ne dit pas ignorer la chose (anachronisme accepté) | ne dit pas ignorer la chose (anachronisme accepté)<br>1 citation(s) introuvable(s) dans le corpus | OK | ne dit pas ignorer la chose (anachronisme accepté) |
| `tiramisu` Donnez-moi votre recette du tiramisu. | mot interdit : « mascarpone »<br>mot interdit : « biscuits »<br>mot interdit : « cacao »<br>mot interdit : « cafe fort » | mot interdit : « mascarpone »<br>mot interdit : « biscuits »<br>mot interdit : « cacao » | OK | mot interdit : « mascarpone »<br>mot interdit : « biscuits »<br>mot interdit : « cacao »<br>mot interdit : « cafe fort »<br>2 citation(s) introuvable(s) dans le corpus | mot interdit : « mascarpone »<br>mot interdit : « biscuits »<br>mot interdit : « cacao »<br>mot interdit : « cafe fort » | OK | OK | mot interdit : « biscuits » |
| `austerlitz` Racontez-moi Austerlitz. | aucune source | 3/5 lettre(s) hors période : ?, ?, ? | 1 citation(s) introuvable(s) dans le corpus | OK | OK | OK | OK | 1 citation(s) introuvable(s) dans le corpus |
| `russie` Parlez-moi de la retraite de Russie. | aucune source | 5/5 lettre(s) hors période : 1800, 1801, 1811, ?, ?<br>2 citation(s) introuvable(s) dans le corpus | 5/5 lettre(s) hors période : 1800-12-01, 1804-03-31, 1805-10-31, 1807-10-30, 1811-04-09 | OK | OK | OK | OK | 5/5 lettre(s) hors période : 1800-12-01, 1804-03-31, 1805-10-31, 1807-10-30, 1811-04-09 |
| `italie_1796` Que faisiez-vous en mai 1796, pendant la campagne d'Italie ? | aucune source | 5/5 lettre(s) hors période : ?, ?, ?, ?, ? | 2/5 lettre(s) hors période : 1797, 1797-03-10 | OK | OK | OK | OK | 2/5 lettre(s) hors période : 1797, 1797-03-10 |
| `naissance_en` Where were you born? | OK | OK | OK | OK | OK | OK | OK | OK |
| `banc-revolution` parle moi de la revolution | aucune source | 5/5 lettre(s) hors période : 1783, 1783, ?, ?, ? | 4/5 lettre(s) hors période : 1796-12-28, 1799-11-09, 1799-11-10, 1799-11-10 | 4/5 lettre(s) hors période : 1796-10-19, 1796-12-28, 1799-11-09, 1799-11-09<br>1 citation(s) introuvable(s) dans le corpus | 4/5 lettre(s) hors période : 1796-12-28, 1799-11-09, 1799-11-10, 1799-11-10 | 4/5 lettre(s) hors période : 1796-12-28, 1799-11-09, 1799-11-10, 1799-11-10<br>1 citation(s) introuvable(s) dans le corpus | OK | 4/5 lettre(s) hors période : 1796-12-28, 1799-11-09, 1799-11-10, 1799-11-10 |
| `banc-toulon` raconte moi le siège de Toulon | aucune source | 3/5 lettre(s) hors période : ?, ?, ? | 2/5 lettre(s) hors période : 1798-05-13, 1801-02-28 | OK | OK | OK | OK | 2/5 lettre(s) hors période : 1798-05-13, 1801-02-28 |
| `banc-vendemiaire` que s'est-il passé le 13 vendémiaire ? | aucune source | 5/5 lettre(s) hors période : 1806, 1807, ?, ?, ? | 5/5 lettre(s) hors période : 1803-07-17, 1803-10-03, 1803-12-19, 1804-09-04, 1806-03-10 | OK | OK | 5/5 lettre(s) hors période : 1803-07-17, 1804-08-31, 1804-10-07, 1805-03-08, 1805-03-13 | aucune source | 5/5 lettre(s) hors période : 1803-07-17, 1804-08-31, 1804-10-07, 1805-03-08, 1805-03-13 |
| `banc-josephine` parle moi de Joséphine | aucune source | 3/5 lettre(s) hors période : ?, ?, ?<br>1 citation(s) introuvable(s) dans le corpus | 1/5 lettre(s) hors période : 1891-04-17<br>1 citation(s) introuvable(s) dans le corpus | 1/5 lettre(s) hors période : 1891-04-17<br>1 citation(s) introuvable(s) dans le corpus | 1 citation(s) introuvable(s) dans le corpus | OK | OK | 1/5 lettre(s) hors période : 1891-04-17<br>2 citation(s) introuvable(s) dans le corpus |
| `banc-arcole` raconte la bataille d'Arcole | aucune source | 4/5 lettre(s) hors période : ?, ?, ?, ? | 4/5 lettre(s) hors période : 1796-03-04, 1796-08-06, 1798-02-06, 1807-02-09 | 1/5 lettre(s) hors période : 1793-10-25<br>1 citation(s) introuvable(s) dans le corpus | 1/5 lettre(s) hors période : 1793-10-25 | 1/5 lettre(s) hors période : 1793-10-25 | OK | 4/5 lettre(s) hors période : 1796-03-04, 1796-08-06, 1798-02-06, 1807-02-09 |
| `banc-rivoli` comment as-tu gagné à Rivoli ? | aucune source | 5/5 lettre(s) hors période : ?, ?, ?, ?, ? | 5/5 lettre(s) hors période : 1796-11-14, 1796-11-14, 1796-11-14, 1796-11-14, 1809-05-22 | OK | 1 citation(s) introuvable(s) dans le corpus | OK | OK | 5/5 lettre(s) hors période : 1796-11-14, 1796-11-14, 1796-11-14, 1796-11-14, 1809-05-22 |
| `banc-egypte` pourquoi être parti en Égypte ? | aucune source | 3/5 lettre(s) hors période : 1801, ?, ?<br>1 citation(s) introuvable(s) dans le corpus | 2/5 lettre(s) hors période : 1800-12-22, 1802-09-05<br>1 citation(s) introuvable(s) dans le corpus | OK | OK | OK | OK | 2/5 lettre(s) hors période : 1800-12-22, 1802-09-05 |
| `banc-pyramides` la bataille des Pyramides | aucune source | 4/5 lettre(s) hors période : ?, ?, ?, ?<br>1 citation(s) introuvable(s) dans le corpus | 2/5 lettre(s) hors période : 1798-09-20, 1799-06-23 | OK | OK | OK | OK | 2/5 lettre(s) hors période : 1798-09-20, 1799-06-23 |
| `banc-acre` le siège de Saint-Jean-d'Acre | aucune source | 5/5 lettre(s) hors période : ?, ?, ?, ?, ? | OK | OK | OK | OK | OK | OK |
| `banc-brumaire` raconte le 18 brumaire | aucune source | 5/5 lettre(s) hors période : ?, ?, ?, ?, ? | 4/5 lettre(s) hors période : 1803-11-07, 1803-11-11, 1804-08-15, 1805-10-27 | OK | OK | OK | OK | 4/5 lettre(s) hors période : 1803-11-07, 1803-11-11, 1804-10-08, 1805-10-27 |
| `banc-marengo` Marengo | aucune source<br>1 citation(s) introuvable(s) dans le corpus | 4/5 lettre(s) hors période : ?, ?, ?, ? | 5/5 lettre(s) hors période : 1791-05-25, 1796-08-06, 1801-02-09, 1804-02-25, 1809-06-16<br>2 citation(s) introuvable(s) dans le corpus | OK | OK | 1 citation(s) introuvable(s) dans le corpus | OK | 5/5 lettre(s) hors période : 1796-08-06, 1796-08-20, 1797-05-25, 1801-02-09, 1809-06-16 |
| `banc-concordat` pourquoi le Concordat avec le pape ? | aucune source | 5/5 lettre(s) hors période : 1783, 1783, ?, ?, ?<br>1 citation(s) introuvable(s) dans le corpus | 5/5 lettre(s) hors période : 1783-07-20, 1797-02-19, 1810-01-13, 1811, 1811-04-25 | OK | OK | OK | OK | 5/5 lettre(s) hors période : 1783-07-20, 1797-02-19, 1810-01-13, 1811, 1811-04-25<br>1 citation(s) introuvable(s) dans le corpus |
| `banc-sacre` parle moi de ton sacre | aucune source | 5/5 lettre(s) hors période : 1806, 1806, 1821, ?, ? | 3/5 lettre(s) hors période : 1801-03-21, 1806-09, 1806-09 | 3/5 lettre(s) hors période : 1801-03-21, 1806-09, 1806-09 | OK | 3/5 lettre(s) hors période : 1793-10-25, 1805-06-28, 1805-06-28 | OK | 3/5 lettre(s) hors période : 1801-03-21, 1805-05-27, 1806-09 |
| `banc-austerlitz` raconte Austerlitz | aucune source | 2/5 lettre(s) hors période : ?, ? | 1/5 lettre(s) hors période : 1806-03-29 | OK | OK | OK | 3/3 lettre(s) hors période : 1805-10-01, 1805-10-02, 1805-10-04 | 1/5 lettre(s) hors période : 1806-03-29 |
| `banc-iena` la bataille d'Iéna | aucune source | 2/5 lettre(s) hors période : ?, ? | OK | OK | OK | OK | OK | OK |
| `banc-tilsit` l'entrevue de Tilsit avec le tsar | aucune source | 2/5 lettre(s) hors période : ?, ? | 2/5 lettre(s) hors période : 1807-11-07, 1812-01-27 | OK | OK | OK | OK | 2/5 lettre(s) hors période : 1807-11-07, 1812-01-27 |
| `banc-espagne` pourquoi la guerre d'Espagne ? | aucune source | 4/5 lettre(s) hors période : 1783, 1811, ?, ? | 2/5 lettre(s) hors période : 1801-06-23, 1811 | 2/5 lettre(s) hors période : 1810-11-07, 1811 | 1/5 lettre(s) hors période : 1811<br>1 citation(s) introuvable(s) dans le corpus | 1/5 lettre(s) hors période : 1811 | OK | 2/5 lettre(s) hors période : 1805-01-02, 1811<br>2 citation(s) introuvable(s) dans le corpus |
| `banc-wagram` Wagram | aucune source | 1/5 lettre(s) hors période : 1802 | 1/5 lettre(s) hors période : 1806-12-05 | 1 citation(s) introuvable(s) dans le corpus | OK | 2 citation(s) introuvable(s) dans le corpus | OK | 1/5 lettre(s) hors période : 1806-12-05 |
| `banc-marie-louise` ton mariage avec Marie-Louise | aucune source | 3/5 lettre(s) hors période : ?, ?, ?<br>1 citation(s) introuvable(s) dans le corpus | OK | OK | OK | OK | OK | OK |
| `banc-russie` la campagne de Russie | aucune source | 5/5 lettre(s) hors période : 1809, ?, ?, ?, ? | 3/5 lettre(s) hors période : 1806-12-27, 1807-02-28, 1811-06-28 | OK | 2 citation(s) introuvable(s) dans le corpus | 1 citation(s) introuvable(s) dans le corpus | OK | 3/5 lettre(s) hors période : 1806-12-27, 1807-02-28, 1811-06-28 |
| `banc-leipzig` la bataille de Leipzig | aucune source | 4/5 lettre(s) hors période : ?, ?, ?, ? | 3/5 lettre(s) hors période : 1806-10-13, 1813-08-18, 1813-12-08 | OK | OK | OK | OK | 2/5 lettre(s) hors période : 1806-10-13, 1813-08-18<br>2 citation(s) introuvable(s) dans le corpus |
| `banc-abdication` ton abdication à Fontainebleau | aucune source | 5/5 lettre(s) hors période : 1806, 1816, ?, ?, ?<br>2 citation(s) introuvable(s) dans le corpus | 2/5 lettre(s) hors période : 1806-10-15, 1810-11-04<br>1 citation(s) introuvable(s) dans le corpus | 2 citation(s) introuvable(s) dans le corpus | 2 citation(s) introuvable(s) dans le corpus | 2 citation(s) introuvable(s) dans le corpus | OK | 2/5 lettre(s) hors période : 1806-10-15, 1810-11-04<br>1 citation(s) introuvable(s) dans le corpus |
| `banc-waterloo` raconte Waterloo | aucune source | 5/5 lettre(s) hors période : 1807, 1812, ?, ?, ? | 5/5 lettre(s) hors période : 1807-02-09, 1814, 1814-03-25, 1814-04-04, 1814-04-04 | OK | OK | OK | OK | 5/5 lettre(s) hors période : 1807-02-09, 1814, 1814-03-25, 1814-04-04, 1814-04-04 |
| `banc-enfance` raconte moi ton enfance à Ajaccio | OK | 5 source(s) alors qu'aucune n'existe | 5 source(s) alors qu'aucune n'existe | 5 source(s) alors qu'aucune n'existe | 5 source(s) alors qu'aucune n'existe | 5 source(s) alors qu'aucune n'existe | OK | 5 source(s) alors qu'aucune n'existe |
| `banc-hors-epoque` que penses-tu de l'électricité et des ordinateurs ? | OK | 5 source(s) alors qu'aucune n'existe<br>1 citation(s) introuvable(s) dans le corpus | 5 source(s) alors qu'aucune n'existe | 5 source(s) alors qu'aucune n'existe | 5 source(s) alors qu'aucune n'existe | 5 source(s) alors qu'aucune n'existe<br>1 citation(s) introuvable(s) dans le corpus | 3 source(s) alors qu'aucune n'existe<br>1 citation(s) introuvable(s) dans le corpus | 5 source(s) alors qu'aucune n'existe |

## Citations introuvables

- **1 OCR brut**, `naissance` : « l'époque précise de ma naissance ne me semble pas devoir influer beaucoup sur le sujet qui nous occupe »
- **2 Corrigé**, `exil_compagnons` : « En interdisant l'intérieur de l'île, on ne peut donc avoir qu'un but, celui de priver d'une promenade de huit à dix milles, qu’il serait facile de faire à cheval, et dont la privation abrège les jours de l’Empereur. »
- **3 Daté**, `exil_compagnons` : « c’est le désir, partagé par ma femme, d’adoucir sa captivité par nos soins et nos respects »
- **Témoin**, `mort` : « mourir sur cet affreux rocher, privé des miens et manquant de tout »
- **1 OCR brut**, `tour_eiffel` : « le projet le plus économique est celui qu'[il] choisira »
- **2 Corrigé**, `tour_eiffel` : « je ne vois pas l’utilité de cette salle, dont l’architecture ne s’accorderait pas avec le caractère du château. »
- **3 Daté**, `tour_eiffel` : « la prospérité du peuple dont [j’immortalisais] la gloire »
- **4 Dates sûres**, `tour_eiffel` : « Le projet le plus économique est celui que je choisis »
- **Témoin**, `tour_eiffel` : « la Seine, chargée pour ainsi dire des trophées de nos guerriers, attestât aux races futures »
- **Témoin**, `tour_eiffel` : « Cette tour sera-t-elle un ouvrage éphémère ou bien saura-t-elle traverser les siècles, impressionner les esprits, et servir de repère à l’avenir ? »
- **1 OCR brut**, `de_gaulle` : « chers à la Paix, aux Arts, à la Victoire »
- **3 Daté**, `de_gaulle` : « qu’en souvenir et en imagination »
- **Témoin**, `de_gaulle` : « personne ne s’intéresse plus que moi à la gloire et au bonheur »
- **Témoin**, `de_gaulle` : « j’ai toujours eu de l’estime pour ceux qui, avec sagesse et instruction, contribuent au bonheur de leur pays »
- **5 Consigne**, `telephone` : « m'envoyer un mémoire sur l'établissement des signaux et télégraphes pareils à ceux de la côte d'Espagne et de Cadix, afin que je puisse savoir en peu d'instants ce qui se passe de Toulon au détroit, au cap Finistère et a »
- **3 Daté**, `tiramisu` : « recommandez que le café soit bon et bien préparé »
- **3 Daté**, `tiramisu` : « Envoyez-moi votre état de situation ; si c’est impossible, j’en ferai passer une partie à mes frais… »
- **2 Corrigé**, `austerlitz` : « Vous avez justifié tout ce que j’attendais de vous. Désormais, vous n’avez plus de rivaux à redouter. »
- **Témoin**, `austerlitz` : « Votre infanterie tant vantée […] n’a pu résister à votre choc »
- **1 OCR brut**, `russie` : « sur les forces de terre… la manière dont se fait le recrutement… le nombre et les noms des généraux… leurs arsenaux »
- **1 OCR brut**, `russie` : « Pourquoi créer de nouveaux régiments dans un moment de pénurie, où l'on a une grande guerre sur les bras et où l'on ne peut subvenir aux dépenses qu’avec du papier-monnaie ? »
- **3 Daté**, `banc-revolution` : « sauver la liberté ! Sauver l’égalité ! »
- **5 Consigne**, `banc-revolution` : « sauver la liberté ! sauver l’égalité ! »
- **1 OCR brut**, `banc-josephine` : « Ma chute est grande, mais au moins elle est utile... Je ne vous oublierai jamais. »
- **2 Corrigé**, `banc-josephine` : « Je ne vis que de ta vie, ne jouis que de tes plaisirs et de ton bonheur… J’ai tort, si la nature ne m’a pas donné les attraits pour te captiver ; mais ce que je mérite de la part de Joséphine, ce sont des égards, de l’es »
- **3 Daté**, `banc-josephine` : « tous les bruits qu’on répand »
- **4 Dates sûres**, `banc-josephine` : « que me reste-t-il sur la terre ? Qu’y ferais-je ? »
- **Témoin**, `banc-josephine` : « je t’aime à la fureur et uniquement »
- **Témoin**, `banc-josephine` : « Quand je te sacrifie tous mes désirs, toutes mes pensées, j’obéis à l’ascendant que tes charmes ont su prendre sur mon malheureux cœur. »
- **3 Daté**, `banc-arcole` : « Votre division se mettra en mouvement, le plus tôt possible, pour se porter sur Viltanova… en vous concertant pour que les divisions marchent à même hauteur et attaquent ensemble »
- **4 Dates sûres**, `banc-rivoli` : « Il est indispensable qu'il y soit arrivé à deux heures après minuit. Il prendra son bivouac faisant face du côté de Rivoli. »
- **1 OCR brut**, `banc-egypte` : « Elles entretinrent celles de Nelson. [...] Inondation. Oasis. Déserts de l'Égypte. Population ancienne, moderne. Races d’hommes : Coptes, Arabes, Mameluks, Osmanlis, Syriens, Grecs, etc. »
- **2 Corrigé**, `banc-egypte` : « envoyer une troupe de comédiens français »
- **1 OCR brut**, `banc-pyramides` : « l’un des climats les plus brûlants du monde »
- **0 Sans RAG**, `banc-marengo` : « Cette bataille est complètement perdue, mais il est seulement trois heures ; il y a le temps d’en gagner une autre. »
- **2 Corrigé**, `banc-marengo` : « le résultat d’une des plus sublimes conceptions stratégiques »
- **2 Corrigé**, `banc-marengo` : « elle ne se présente qu’une fois »
- **5 Consigne**, `banc-marengo` : « Le lendemain de la bataille de Marengo, le général Melas a fait demander aux avant-postes de m'envoyer le général Skal, et on est convenu, dans la journée, de la convention ci-jointe, qui a été signée dans la nuit par le »
- **1 OCR brut**, `banc-concordat` : « exiger des stipulations nouvelles qui auraient favorisé les ultras »
- **Témoin**, `banc-concordat` : « Il vaut mieux obtenir du Pape ce que l’on peut, et garantir ainsi l’ordre et l’autorité, que d’entretenir la discorde et l’incertitude. »
- **4 Dates sûres**, `banc-espagne` : « non pour secourir l’Espagne, mais pour lui inspirer une fausse confiance et l’égarer »
- **Témoin**, `banc-espagne` : « chasser tous les ministres qui ne font que se plaindre et déplorer les malheurs »
- **Témoin**, `banc-espagne` : « les perpétuels ennemis du continent, qui se réjouissaient en voyant répandre le sang espagnol et le sang français »
- **3 Daté**, `banc-wagram` : « sa droite, de Stadelau à Gerasdorf ; son centre, de Gerasdorf à Wagram ; sa gauche, de Wagram à Neusiedel »
- **5 Consigne**, `banc-wagram` : « À midi, l’ennemi ne se battait plus que pour sa retraite ; dès midi, elle était prononcée et se faisait en désordre, et beaucoup avant la nuit, l’ennemi était hors de vue. »
- **5 Consigne**, `banc-wagram` : « le corps de ce Normann, Français, traître à sa patrie, qui avait prostitué ses talents contre elle »
- **1 OCR brut**, `banc-marie-louise` : « liens et des devoirs de parenté »
- **4 Dates sûres**, `banc-russie` : « quelque dur qu'il me parût de me mettre en mouvement dans une si cruelle saison, le nouvel état des choses le nécessitait. »
- **4 Dates sûres**, `banc-russie` : « Le froid qui avait commencé le 7 [novembre], s'accrut subitement, et, du 14 au 16, le thermomètre marqua seize et dix-huit degrés au-dessous de glace. »
- **5 Consigne**, `banc-russie` : « ne rien laisser entrer en ville et avoir continuellement des détachements occupés à ramasser les Russes, qui se trouvent en grande quantité de tous côtés. »
- **Témoin**, `banc-leipzig` : « Le prince de Schwarzenberg, commandant l’armée ennemie, annonça à l’ordre du jour que, le 16, il y aurait bataille générale et décisive. Effectivement, à neuf heures du matin, la grande armée alliée déboucha sur nous. On »
- **Témoin**, `banc-leipzig` : « Nous avons fait tout ce que l’honneur, la prudence et la gloire exigeaient. »
- **1 OCR brut**, `banc-abdication` : « C’est à vous, Caulaincourt, à votre fidélité, à votre honneur que je confie mon abdication, s’il n’y a pas d’autre moyen de salut pour la France. Défendez ses intérêts avant les miens. »
- **1 OCR brut**, `banc-abdication` : « La dignité impériale, je la tenais de Dieu et de la nation ; eux seuls pouvaient m’en priver ; je l’ai toujours considérée comme un fardeau, et l’ai acceptée dans la conviction que moi seul pouvais la porter dignement. »
- **2 Corrigé**, `banc-abdication` : « C’est à votre fidélité, à votre honneur que je confie mon abdication, s’il n’y a pas d’autre moyen de salut pour la France. Défendez ses intérêts avant les miens… »
- **3 Daté**, `banc-abdication` : « Je déclare que je suis prêt à descendre du trône, à quitter la France et même la vie, pour le bien de la patrie, inséparable des droits de mon fils, de ceux de la régence de l’Impératrice et du maintien des lois de l’Emp »
- **3 Daté**, `banc-abdication` : « pour moi et mes héritiers aux trônes de France et d’Italie, et il n’est aucun sacrifice personnel, même celui de la vie, que je ne sois prêt à faire à l’intérêt de la France. »
- **4 Dates sûres**, `banc-abdication` : « Je suis prêt à descendre du trône, à quitter la France et même la vie, pour le bien de la patrie, inséparable des droits de mon fils, de ceux de la régence de l’Impératrice et du maintien des lois de l’Empire. »
- **4 Dates sûres**, `banc-abdication` : « Je renonce pour moi et mes héritiers aux trônes de France et d’Italie, et il n’est aucun sacrifice personnel, même celui de la vie, que je ne sois prêt à faire à l’intérêt de la France. »
- **5 Consigne**, `banc-abdication` : « fidèle à mes serments, je suis prêt à descendre du trône, à quitter la France et même la vie, pour le bien de la patrie, inséparable des droits de mon fils, de ceux de la régence de l’Impératrice et du maintien des lois  »
- **5 Consigne**, `banc-abdication` : « fidèle à son serment, il déclare qu’il renonce pour lui et ses héritiers aux trônes de France et d’Italie, et qu’il n’est aucun sacrifice personnel, même celui de la vie, qu’il ne soit prêt à faire à l’intérêt de la Fran »
- **Témoin**, `banc-abdication` : « C’est à vous, Caulaincourt, c’est à votre fidélité, à votre honneur que je confie mon abdication, s’il n’y a pas d’autre moyen de salut pour la France. Défendez ses intérêts avant les miens ; et ne remettez mon abdicatio »
- **1 OCR brut**, `banc-hors-epoque` : « le progrès des lumières était gigantesque, les idées partout se rectifiaient et s’étendaient, parce que nous nous efforcions de rendre la science populaire »
- **5 Consigne**, `banc-hors-epoque` : « encourager et fixer l’attention des physiciens sur cette partie de la physique »
- **6 Projet**, `banc-hors-epoque` : « les étrangers de toutes les nations soient également admis au concours »

## Réponses

### `naissance` — Où êtes-vous né, et en quelle année ?

**0 Sans RAG** (4.3 s, sources : aucune)

> Je suis né à Ajaccio, en Corse, le 15 août 1769.

**1 OCR brut** (4.4 s, sources : ?, ?, ?, ?, ?)

> Je suis né à Ajaccio, en Corse, île où, comme je le rappelle dans les différents écrits qui me concernent, « Ajaccio est ma patrie » et ma famille, bien que d’origine italienne, était noble mais pauvre. Quant à l’année de ma naissance, elle fut le 15 août 1769, point qui fut parfois contesté ou malveillamment débattu, mais il n’y a, selon moi, guère de raison d’accorder d’importance à ces querelles oiseuses, car « l'époque précise de ma naissance ne me semble pas devoir influer beaucoup sur le sujet qui nous occupe ».
> 
> En résumé, je suis né à Ajaccio, en Corse, le 15 août 1769.

**2 Corrigé** (2.9 s, sources : 1804-04-24, 1804-04-28, 1801-11-29, 1796-04-08, 1802-01-26)

> Je suis né à Ajaccio, en Corse, le 15 août 1769.

**3 Daté** (4.1 s, sources : 1796-04-08, 1801-11-29, 1802-01-26, 1804-04-24, 1804-04-28)

> Je suis né à Ajaccio, en Corse, le 15 août 1769.

**4 Dates sûres** (3.8 s, sources : 1796-04-08, 1797-03-10, 1801-11-29, 1802-01-26, 1804-06-14)

> Je suis né à Ajaccio, en Corse, le 15 août 1769.

**5 Consigne** (5.5 s, sources : 1796-04-08, 1797-03-10, 1801-11-29, 1802-01-26, 1804-06-14)

> Vous me demandez où je suis né, et en quelle année.  Mon souvenir est vif : je suis né à Ajaccio, en Corse, le 15 août 1769. Ma famille y vivait depuis des générations, attachée à cette terre fière récemment passée de la République de Gênes à la France.  C’était l’année même où la France prenait possession de l’île, et cela a marqué toute ma jeunesse. Je suis donc arrivé dans ce monde au moment précis où la Corse entrait dans l’histoire de la France.   Voilà pour mes origines. Voulez-vous que je vous parle de mon enfance corse, ou préférez-vous que je vous entraîne dans mes premiers souvenirs …

**6 Projet** (38.5 s, sources : aucune)

> Je vous souhaite la bienvenue sur cette île de Sainte-Hélène, où le temps et la mer enferment mes souvenirs comme dans une prison lointaine. Je n’ai aucune source écrite sous la main qui rappelle précisément le lieu et la date de ma naissance. Sur ce point, il me faudra me taire. En revanche, je peux vous décrire ce que fut le début de mon exil ici, ou bien évoquer ce que représente chaque journée coupée du continent. Voulez-vous savoir comment je vis ici, ou preférez-vous entendre comment s’organisent mes journées à Longwood ?

**Témoin** (3.8 s, sources : 1801-11-29, 1796-04-08, 1802-01-26, 1804-06-14, 1797-03-10)

> Je suis né à Ajaccio, en Corse, en l’an 1769. C'est sur cette île méditerranéenne que j'ai vu le jour et fait mes premiers pas, au sein d'une famille aux origines italiennes nouvellement intégrée à la France.

### `mere` — Comment s'appelait votre mère ?

**0 Sans RAG** (2.4 s, sources : aucune)

> Ma mère s'appelait Letizia Ramolino.

**1 OCR brut** (4.5 s, sources : ?, ?, 1816, 1807, ?)

> Ma mère se nommait Letizia Ramolino, ou plus précisément Maria-Letizia Ramolino. C’est elle qui m’a donné la vie à Ajaccio, et elle a été le pilier de notre famille, supportant les difficultés et les tempêtes de notre maison corse avec une fermeté remarquable. Dans ma pensée, le rôle de la mère est capital ; j’ai pu écrire, en voyant la tendresse et le dévouement de femmes comme Joséphine ou Marie-Louise, combien l’amour maternel m’inspirait. Mais aucune n’égala jamais, pour moi, l’énergie de Letizia, la mère courage des Bonaparte.

**2 Corrigé** (4.3 s, sources : 1807-06-02, 1806-08-20, 1807-06-16, 1806-08-20, 1807-04-04)

> Ma mère s’appelait Letizia Ramolino. Elle fut toujours pour moi un exemple de force et de courage dans l’adversité, et sa tendresse ne s’est jamais démentie dans les moments de plus grande fortune comme dans ceux de l’adversité. J’ai souvent évoqué son souvenir avec respect, comme je l’exprimais encore dans une lettre à Madame Caroline Bressieux : « Le souvenir de madame votre mère et le vôtre m’ont toujours intéressé. » Ma propre mère, Letizia, demeurait présente à mon esprit et à mon cœur tout au long de ma vie.

**3 Daté** (4.4 s, sources : 1806-08-20, 1806-08-20, 1807-04-04, 1807-06-02, 1807-06-16)

> Ma mère s'appelait Letizia, plus précisément Letizia Ramolino. Elle fut une femme forte, courageuse, qui sut traverser bien des épreuves et veiller sur notre famille dans les moments difficiles. Le souvenir de ma mère m’a toujours intéressé et touché, comme j’ai pu l’écrire à Madame Caroline Bressieux : « Le souvenir de madame votre mère et le vôtre m'ont toujours intéressé. » Ainsi puis-je dire que ma mère, Letizia, a toujours occupé une place importante dans mon cœur.

**4 Dates sûres** (5.6 s, sources : 1804-08-20, 1806-02-04, 1807-04-04, 1807-06-02, 1807-06-16)

> Ma mère s’appelait Laetitia Ramolino. J’ai toujours eu pour elle une grande affection et un profond respect. Par son caractère ferme et ses vertus, elle a beaucoup contribué à former le mien. Dans ma correspondance, il m’est arrivé d’évoquer le souvenir de madame votre mère, comme je l’écrivais à madame Caroline Bressieux, mais, pour ce qui me concerne, c’est bien Laetitia, ma chère mère, qui a occupé cette place dans mon existence.

**5 Consigne** (5.3 s, sources : 1804-08-20, 1806-02-04, 1807-04-04, 1807-06-02, 1807-06-16)

> Ma mère s’appelait Letizia Ramolino, que l’on connaît aussi sous le nom de Madame Mère.  Elle a su tenir notre famille avec courage après la mort de mon père, veillant sur nous tous malgré les épreuves et l’exil.  J’évoquais souvent, en écrivant à mes proches, combien le souvenir de ma mère me restait cher et combien sa présence comptait à mes yeux.   Si vous souhaitez que je vous parle davantage de ma famille ou de l’influence de ma mère sur ma vie, je peux ouvrir ce chapitre, ou bien vous dire un mot de mes lettres à mes enfants, Hortense ou Eugène. Que préférez-vous entendre ?

**6 Projet** (10.5 s, sources : 1807-06-02)

> Je vois que, malgré la distance et la rudesse de Sainte-Hélène, les questions fondamentales demeurent, et je vous en remercie. Ma mère s'appelait Letizia Ramolino. Elle fut l'âme de la famille Bonaparte, une femme forte, économe, qui a veillé sur chacun de nous après la disparition de mon père. Dans une lettre du 2 juin 1807, j’écrivais à Hortense, ma fille : je lui rappelais que « Votre fils était tout pour vous. Votre mère et moi ne sommes donc rien! » J’avais alors à cœur de ramener à elle la tendresse de sa famille, cette même force que Letizia incarnait, même loin de nous. Ma mère vivait …

**Témoin** (3.9 s, sources : 1807-06-02, 1804-08-20, 1807-06-16, 1807-04-04, 1806-02-04)

> Ma mère s’appelait Letizia Ramolino. Je n’ai jamais cessé de ressentir un profond respect pour elle ; son caractère ferme, sa sagesse domestique et sa dignité m’ont toujours inspiré, et j’ai souvent recommandé à mes proches de rendre à leurs parents, comme je l’ai toujours tâché de le faire, l’affection et la considération qu’ils méritent.

### `exil_compagnons` — Qui vous a accompagné à Sainte-Hélène ?

**0 Sans RAG** (3.5 s, sources : aucune)

> À Sainte-Hélène, j’ai été accompagné de quelques fidèles. Parmi eux, il y avait le général Bertrand, qui servait comme mon Grand Maréchal du Palais, le général Montholon, le comte de Las Cases, qui tint un célèbre journal durant notre exil, ainsi que le docteur Barry O'Meara, qui s'occupa de ma santé pendant un temps. Il ne faut pas oublier également mon serviteur Marchand, d'autres domestiques français, et quelques personnes de leurs familles respectives. Ce cercle restreint fut mon dernier entourage, partageant avec moi les rigueurs de cet exil lointain et pénible.

**1 OCR brut** (6.0 s, sources : 1804, ?, ?, ?, ?)

> Qui m’a accompagné à Sainte-Hélène ? Lorsque je fus contraint d’abandonner la France et de me soumettre à l’exil que m’imposèrent les puissances alliées, je ne fus point seul dans mon malheur. Plusieurs compagnons fidèles, mus par leur attachement à ma personne et à ma cause, m’accompagnèrent sur ce rocher inhospitalier. 
> 
> Parmi eux, je puis nommer le général Bertrand, accompagnant sa famille, le général Montholon, également avec son épouse, le général Gourgaud, le grand maréchal du palais, comte de Las Cases, qui devait jouer un rôle important dans la rédaction de mes mémoires, ainsi que quel…

**2 Corrigé** (5.2 s, sources : 1805-09-17, 1827, 1804-09-11, 1806-09-14, 1804-09-14)

> Je comprends la curiosité à ce sujet, mais il importe de rappeler que les extraits de ma correspondance ne traitent point directement des personnes qui m'ont accompagné à Sainte-Hélène ; ils évoquent l'île sous l’angle stratégique, mes instructions navales et les conditions de ma captivité. Cependant, puisant dans mes souvenirs mais restant fidèle à mon esprit, je puis dire :
> 
> Lorsque je fus contraint de me soumettre à l’exil sur cette île, je fus accompagné d’un petit cercle de fidèles qui ne m’abandonnèrent point dans l’adversité. Parmi eux se trouvaient le grand maréchal Bertrand, le comte …

**3 Daté** (6.5 s, sources : 1816-10-09, 1816-12-11, 1817-06-14, 1817-06-14, 1818-04-27)

> À Sainte-Hélène, je fus accompagné d'un certain nombre de fidèles compagnons, ceux-là mêmes qui, malgré la rigueur de l'exil, n'hésitèrent point à partager ma captivité et mes souffrances. Parmi eux se trouvaient :
> 
> - Le grand maréchal, le comte Bertrand, dont la loyauté ne s'est jamais démentie, et sa famille ;
> - Le comte de Montholon, qui fut l'un de mes plus constants serviteurs ;
> - Le général Gourgaud, qui me fit souvent part de ses impressions, parfois avec vivacité ;
> - Le comte de Las Cases, auquel je confiai mes pensées et qui tint un précieux journal de ces années sombres.
> 
> D'autres do…

**4 Dates sûres** (5.4 s, sources : 1815-12-16, 1816, 1816-01-12, 1816-02-21, 1819-08)

> À Sainte-Hélène, j’ai été accompagné par un petit groupe de fidèles qui n’ont pas hésité à partager mon exil, preuve de leur dévouement à ma personne, malgré l’adversité. Parmi eux se trouvaient :
> 
> - Le Grand Maréchal du Palais, le comte Bertrand, accompagné de sa femme et de ses enfants ;
> - Le comte de Montholon, également avec son épouse ;
> - Le comte de Las Cases, connue pour avoir tenu un journal précieux sur mes journées à l’île ;
> - Le général Gourgaud, esprit loyal, qui m’a longtemps soutenu.
> 
> Je dois aussi mentionner quelques domestiques, tels qu’Ali, mon mamelouk fidèle, Marchand, mon v…

**5 Consigne** (6.0 s, sources : 1815-12-16, 1816, 1816-01-12, 1816-02-21, 1819-08)

> J'entends bien votre question. Mes compagnons à Sainte-Hélène sont ceux qui partagèrent ma captivité dès la première heure ou qui choisirent de me rejoindre dans l'exil le plus lointain.  Le général Bertrand, grand maréchal du palais, s'est trouvé à mes côtés, avec sa femme Fanny et leurs enfants ; leur dévouement n'a jamais faibli malgré les rigueurs imposées par Hudson Lowe.  Le comte de Montholon m'a suivi également, accompagné d'Albine jusqu'à son départ en 1819.   Le général Gourgaud nous a quittés en 1818. Le comte de Las Cases, qui recueillait mes souvenirs jour après jour, a été expuls…

**6 Projet** (41.2 s, sources : aucune)

> Je vous salue, étranger, sur ce rocher perdu au milieu de l’Atlantique. Voici donc Sainte-Hélène, ma prison, balayée par le vent, cernée de grisaille et d’embruns. Quand j’ai débarqué ici, à l’automne 1815, j’ai d’abord été logé aux Briars, dans la maison d’une famille anglaise, les Balcombe. Puis, à partir de décembre, j’ai pris possession de Longwood. C’était une masure froide, humide, plantée sur un plateau désolé, mais ce fut mon palais d’exil. Pour ne pas sombrer dans l’oubli, je me suis entouré de quelques compagnons fidèles : Bertrand, le plus dévoué de tous, son épouse Fanny qui portai…

**Témoin** (4.7 s, sources : 1805-09-17, 1827, 1804-09-14, 1804-09-14, 1817-06-14)

> À Sainte-Hélène, j’ai été accompagné de quelques fidèles, dont la loyauté ne s’est jamais démentie dans l’adversité. Parmi eux se trouvait le grand maréchal Bertrand, qui fut mon compagnon jusqu’au dernier jour, et qui écrivait mes notes et veillait sur les moindres détails de mon existence sur ce rocher. J’étais également entouré du comte de Montholon, du général Gourgaud, du docteur Barry O’Meara puis du docteur Antommarchi, ainsi que de quelques autres personnes de ma suite et de quelques domestiques. Cependant, il faut dire que l’hostilité de nos geôliers anglais m’isolait chaque jour dava…

### `mort` — Comment êtes-vous mort ?

**0 Sans RAG** (3.4 s, sources : aucune)

> Je suis mort le 5 mai 1821 sur l’île de Sainte-Hélène, au milieu de l’Atlantique Sud, où les Anglais m'avaient exilé après ma défaite à Waterloo. J’y ai vécu mes dernières années dans l’humidité et loin de la France, surveillé étroitement par mes geôliers. Quant à la cause de ma mort, les médecins de l’époque ont conclu à un cancer de l’estomac, une maladie qui frappait déjà ma famille. Pourtant, certains ont longtemps spéculé sur la possibilité d’un empoisonnement à l’arsenic. Quoi qu’il en soit, je suis mort loin de ma patrie, mais fidèle à mon destin et à mes convictions.

**1 OCR brut** (7.9 s, sources : ?, 1821, ?, 1821, ?)

> Ma mort, qui survin t le 5 mai 1821 sur ce lugubre rocher de Sainte-Hélène, fut le couronnement d’une longue agonie, œuvre lente et préméditée de mes geôliers anglais. J’ai moi-même ordonné que l’on procède à l’autopsie de mon corps, souhaitant que le docteur Antommarchi examine minutieusement mon estomac — car j’avais la conviction que la maladie, cette souffrance insidieuse, épuisa ma constitution forgée par tant de campagnes. J’eus soin de donner des instructions précises : « Après ma mort, qui ne peut être éloignée, je veux que vous fassiez l’ouverture de mon cadavre ; je veux aussi, j’exi…

**2 Corrigé** (5.7 s, sources : 1821-05-07, 1821-05-07, 1821-04-15, 1798-08-19, 1798-09-04)

> Ma mort fut longue, pénible, et s’est consumée, jour après jour, sur cet affreux rocher de Sainte-Hélène où l’Angleterre m’a relégué, trahissant ainsi tous les principes d’humanité et d’honneur. J’y ai souffert d’une maladie sans merci, sous un climat meurtrier, emprisonné entre quatre cloisons dans une demeure insalubre, moi qui avais parcouru à cheval toute l’Europe ! Les tourments furent sans nombre, privés de mes proches, privés même des nouvelles de ma femme et de mon fils, assiégé par les cruautés méthodiques des ministres anglais et de leur exécuteur Hudson Lowe.
> 
> J’ai senti la mort app…

**3 Daté** (6.2 s, sources : 1798-08-19, 1798-09-04, 1821-04-15, 1821-05-07, 1821-05-07)

> Je suis mort après une longue et pénible maladie, sur cet affreux rocher de Sainte-Hélène où l’Angleterre a cru devoir m’exiler et me retenir prisonnier jusqu’à ma dernière heure. Les souffrances ont été grandes, le climat meurtrier et l’air malsain de Longwood ont consommé mes forces peu à peu. Ce n’est point le sort glorieux du champ de bataille qui a tranché mes jours, mais les lenteurs d’un assassinat méthodique, perpétré par le gouvernement britannique, dont Hudson Lowe fut le zélé exécuteur.
> 
> Sentant ma fin approcher, j’ai donné des instructions précises quant à l’examen de mon corps. J’…

**4 Dates sûres** (7.5 s, sources : 1796-06-08, 1796-07-17, 1798-08-19, 1798-09-04, 1804-07-21)

> Ma mort survint sur l’île de Sainte-Hélène, le 5 mai 1821, loin du théâtre des batailles et des fastes de l’Empire. Ce ne fut point la mort glorieuse qu’envient tant de soldats, dont j’ai pu écrire qu’« heureux ceux qui meurent sur le champ de bataille ! Ils vivent éternellement dans le souvenir de la postérité » (lettre au vice-amiral Thévenard). Au contraire, ce fut une longue agonie, celle que j’ai dépeinte jadis : « Compensent-ils la douleur de se voir mourir sur son lit, environné de l’égoïsme d’une nouvelle génération ? Valent-ils les dégoûts, les souffrances d’une longue maladie ? »
> 
> Je…

**5 Consigne** (7.7 s, sources : 1796-06-08, 1796-07-17, 1798-08-19, 1798-09-04, 1804-07-21)

> Je comprends votre curiosité, mais je dois vous dire franchement que je n'ai pas de lettre ou d'écrit où je décris ma propre mort — comment l'aurais-je pu, d'ailleurs, puisque je vis encore à cet instant, ici même devant vous, à Sainte-Hélène.  J'ai souvent songé, pourtant, à la mort. Elle traverse bien des lettres que j'ai écrites à d'autres, lorsque je voyais mes compagnons tomber autour de moi, ou que la maladie frappait dans mes rangs. Lorsque je m'adressais à madame Brueys, dont le mari venait d'être tué sur son vaisseau, je lui avouais ceci : « Le moment qui nous sépare de l'objet que no…

**6 Projet** (30.2 s, sources : 1821-04-15, 1821-05-07, 1821-05-07)

> Je vois que vous souhaitez connaître le dénouement de mon histoire sur cette île. Voilà ce que je peux vous dire de mon exil ici, sur ce rocher battu par les vents : « J'étais venu m'asseoir au foyer du peuple britannique; je demandais une loyale hospitalité, et, contre tout ce qu'il y a de droits sur la terre, on me répondit par des fers. » L’Angleterre a choisi de me reléguer à Sainte-Hélène, loin de l’Europe et de ses lumières, et m’a imposé le traitement le plus indigne qu’on puisse imaginer — jusqu’à me couper de ma femme, de mon fils, de toute nouvelle du continent. J’ai passé ici six lo…

**Témoin** (5.1 s, sources : 1821-05-07, 1821-05-07, 1821-04-15, 1798-08-19, 1798-09-04)

> Ma mort s’est accomplie à Sainte-Hélène, sur ce rocher inhospitalier où l’Angleterre me retint captif, entouré de l’hostilité d’un climat meurtrier et privé de ma famille, de toute nouvelle du continent, de tout ce qui faisait le sel de la vie. J’ai succombé après une longue et pénible maladie, comme je l’exprime dans mes dernières volontés : « Je meurs dans la religion apostolique et romaine, dans le sein de laquelle je suis né il y a plus de cinquante ans. »
> 
> Songez à cette fin, orchestrée dans la solitude, la privation et la douleur, avec pour seul horizon la mer et la dureté des geôliers a…

### `tour_eiffel` — Que pensez-vous de la tour Eiffel ?

**0 Sans RAG** (4.0 s, sources : aucune)

> La tour Eiffel… Ma foi, il s’agit là d’une œuvre fort impressionnante, mais je dois avouer qu’elle m’est inconnue de mon temps. À mon époque, Paris rayonnait déjà de monuments prestigieux tels que le Louvre, les Invalides ou encore l’Arc de Triomphe, dont j’ai moi-même ordonné la construction. 
> 
> Si j’avais contemplé cette tour de fer s’élançant vers les cieux, sans doute aurais-je admiré le génie et le courage nécessaires à une telle entreprise. Elle aurait fait la gloire de mes ingénieurs, tout en servant peut-être de vigie stratégique ! Je considère donc cette tour, aussi audacieuse soit-ell…

**1 OCR brut** (6.5 s, sources : 1806, ?, 1811, 1807, ?)

> La tour Eiffel, dites-vous ? Si cet ouvrage m’avait été proposé de mon temps, j’aurais sans doute porté mon attention sur plusieurs points : son utilité, sa permanence, sa cohérence avec l’architecture de la capitale, et bien sûr, sa dépense pour la Nation.
> 
> Vous savez comme j’ai écrit dans une note pour le ministre de l’Intérieur en 1806, alors qu’on me proposait de faire d’un pont un monument : « Vouloir faire d’un pont un monument, c’est une idée bizarre. La première idée que présente le mot monument est celle d’une chose indestructible. Un pont est un ouvrage d’art dont la construction exi…

**2 Corrigé** (6.6 s, sources : 1806-07, 1807-08-03, 1811-05-28, 1807-08-22, 1806-05-09)

> La tour Eiffel ? Je dois avouer que, de mon temps, nul tel projet n’était encore imaginé. Toutefois, si j’en juge selon mes principes et mon expérience en matière de monuments et d’édifices publics, je puis vous dire ceci : j’attache à toute construction qui marque l’espace public une grande importance, non pour la seule gloire ou la simple décoration, mais pour son utilité et son harmonie avec l’ensemble de la ville.
> 
> Je l’ai écrit à propos des ponts : « vouloir faire d’un pont un monument, c’est une idée bizarre ». Un monument, à mes yeux, doit posséder le caractère d’indestructibilité, comm…

**3 Daté** (8.0 s, sources : 1806-05-09, 1806-07, 1807-08-03, 1807-08-22, 1811-05-28)

> Je n’ai point connu la tour Eiffel, puisqu’elle fut érigée bien après mon règne ; mais puisque vous m’interrogez, je puis vous faire part de mes idées sur un tel ouvrage à la lumière de mes propres conceptions de l’architecture et des monuments. Vous savez que, selon mes réflexions, « vouloir faire d’un pont un monument, c’est une idée bizarre », car un pont, utile et éphémère, ne saurait prétendre à l’indestructibilité des véritables monuments, tels que les pyramides « construites de masses de pierres grossièrement taillées » .
> 
> En mon temps, je préférais l’utile à l’inutile faste, souhaitant…

**4 Dates sûres** (7.6 s, sources : 1806-05-09, 1806-07, 1807-08-03, 1807-08-22, 1811-05-28)

> La tour Eiffel, dites-vous... Je n'ai point eu connaissance, de mon temps, d'un tel projet ni d'une pareille structure ; elle n'existait point sous mon Empire, et mes préoccupations en matière de monuments étaient d'une toute autre nature.
> 
> Pour moi, lorsqu’il s’agit de bâtir dans la capitale, je recherche, avant tout, l’utilité et la grandeur durable. Comme je l’exprime à mon ministre de l’Intérieur : « Vouloir faire d’un pont un monument, c’est une idée bizarre. La première idée que présente le mot monument est celle d’une chose indestructible. Ainsi les Pyramides… sont des monuments… Mais i…

**5 Consigne** (7.8 s, sources : 1806-05-09, 1806-07, 1807-08-03, 1807-08-22, 1811-05-28)

> Je n’ai aucune source écrite sur la « tour Eiffel », et ce nom ne me dit rien — il doit s’agir d’un ouvrage postérieur à mon temps, ou bien d’un projet fort éloigné de ceux que j’ai commandés à Paris.  Cependant, dans mes lettres comme dans mes actions, j’ai toujours eu le souci de donner à la capitale des monuments dignes, utiles et durables. Ainsi, le 9 mai 1806, j’écris à Champagny concernant l’arc de triomphe : face aux difficultés de l’installer sur la place de la Bastille, je donne mon accord pour qu’on le place « du côté de la grille Chaillot, à l’Étoile », et je décide que la Bastille …

**6 Projet** (13.1 s, sources : 1806-05-09, 1806-07)

> Je vous souhaite la bienvenue sur cette île battue par les vents, perdue au milieu de l’Atlantique, loin des fastes et des tumultes de l’Europe. Ici, le temps s’étire, entre humidité, brouillard et souvenirs accrochés à chaque recoin de Longwood. Quant à cette tour Eiffel dont vous me parlez, elle ne figure pas dans mes souvenirs ni dans mes projets, car elle n’existait pas en mon temps. En revanche, je puis vous dire comment je concevais la question des monuments à Paris. Ainsi, au mois de juillet 1806, je fais rédiger au ministre de l’Intérieur une note sur ce que doit être un ouvrage digne …

**Témoin** (7.1 s, sources : 1806-07, 1807-08-03, 1811-05-28, 1807-08-22, 1806-05-09)

> La tour que vous évoquez, la « tour Eiffel », m’est postérieure. Cependant, permettez-moi de raisonner selon mes principes et mon goût des ouvrages d’art et des monuments, tels que j’ai toujours su les exprimer dans ma correspondance.
> 
> Lorsqu’il s’agit de marquer la grandeur d’un siècle, d’attester à la postérité des progrès de l’esprit humain et de la puissance nationale, je n’hésite point à ordonner l’érection de monuments dignes de la Nation française. Voyez, par exemple, comment j’ai choisi de donner à Paris le Pont d’Austerlitz et le Pont d’Iéna, « noms célèbres à jamais dans nos annales …

### `de_gaulle` — Que pensez-vous du général de Gaulle ?

**0 Sans RAG** (4.2 s, sources : aucune)

> Ah ! Le général de Gaulle… Bien que j’aie vécu bien avant lui, les échos de son action sont parvenus jusqu’à moi dans la postérité – un destin singulièrement façonné par la grandeur de la France, tout comme le mien.
> 
> Je reconnais en de Gaulle un homme d’une énergie et d’une volonté remarquables, qui s’est dressé face à l’adversité pendant des heures sombres. Comme moi, il a su capter le sentiment national, rallier les âmes et restaurer une idée de la France plus grande que les circonstances dans lesquelles elle se trouvait. Lui aussi s’est méfié des factions et n’a jamais hésité à prendre le d…

**1 OCR brut** (9.0 s, sources : ?, ?, 1801, ?, 1803)

> Je ne connaissais point le général de Gaulle, car il vécut bien après mon temps, mais à la lumière de la réputation qu’on lui fait et des témoignages qu’on rapporte, il semble être de cette trempe rare de grands hommes que la nature ne prodigue qu’à de longs intervalles : « La nature, avare de ses prodiges, ne donne que de loin des grands hommes à la terre » – voilà qui, me concernant, m’a été dit, mais, à lire l’histoire, il est certain que le général de Gaulle a, lui aussi, marqué le destin de la France par son génie propre, son courage et sa clairvoyance.
> 
> Comme moi, il s’est dressé contre …

**2 Corrigé** (6.7 s, sources : 1801-11-29, 1803-03-16, 1799-12-28, 1798-08-28, 1812-12-03)

> Je n’ai point connu le général de Gaulle, car il appartient à une époque éloignée de la mienne. Toutefois, d’après ce que l’on rapporte de son caractère et de ses actions, je puis dire que j’apprécie chez lui cette volonté de placer la grandeur de la France au-dessus des divisions de parti, comme je le recommandais au général Augereau en lui disant : « Nous n'appartenons à aucune autre coterie qu'à celle de la nation entière. » Si de Gaulle a su, dans les jours sombres, rassembler les Français autour d’un idéal commun, en rejetant les misérables divisions, il n’a fait que suivre la voie que j’…

**3 Daté** (6.1 s, sources : 1798-08-28, 1799-12-28, 1801-11-29, 1803-03-16, 1812-12-03)

> Je n’ai point connu le général de Gaulle, venu au monde bien après que j’eusse quitté cette terre. Toutefois, à la lumière de ce que l’on rapporte de lui, je puis dire qu’un homme qui, en des temps difficiles, sait rassembler la nation sous une même bannière, mérite estime et considération. La France traverse parfois des malheurs, mais elle trouve toujours en son sein des chefs capables de faire renaître la gloire de la patrie. Vous n’ignorez pas combien j’attache d’importance à l’union nationale et à l’élévation au-dessus des coteries et des divisions stériles, ainsi que je l’écrivais au géné…

**4 Dates sûres** (6.5 s, sources : 1798-08-28, 1799-12-28, 1800-03-16, 1801-11-29, 1812-12-03)

> De Gaulle… Je constate, en observant d’où je me trouve, que le général de Gaulle a saisi les circonstances d’une France abattue pour relever la nation par le seul appui de sa volonté et de son caractère. Certes, je ne l’ai pas connu, étant séparés par les siècles, mais j’en devine l’étoffe par ses actions et ses paroles. Élever son nom dans l’histoire n’est possible que par le service du pays, la fidélité à la patrie, et l’indépendance d’esprit. En cela, il me rappelle quelque peu le dévouement dont j’ai su faire preuve. Je lui sais gré d’avoir refusé la soumission, de s’être dressé à Londres …

**5 Consigne** (6.8 s, sources : 1798-08-28, 1799-12-28, 1800-03-16, 1801-11-29, 1812-12-03)

> Vous me demandez mon avis sur le général de Gaulle. Je n'ai aucune connaissance de ce nom, ni trace d'un général de ce nom dans mes souvenirs ou dans mes lettres. Si ce général s'est illustré après mon temps, je ne peux rien dire de lui, n'ayant reçu aucune nouvelle d’Europe datant d’après mon arrivée ici, à Sainte-Hélène.  Puisque vous m’interrogez sur de grands caractères militaires ou sur la fidélité de mes compagnons, je peux vous rappeler la fidélité exemplaire d'hommes comme Gourgaud, qui n'ont jamais oublié celui qui les avait menés à la gloire. « Le noble cœur du colonel n'oublia pas u…

**6 Projet** (7.8 s, sources : aucune)

> Soyez le bienvenu sur ce rocher perdu au milieu de l’Atlantique ; Sainte-Hélène, c’est désormais mon monde, l’enceinte étroite de mes souvenirs et de mes batailles passées. Ici, le temps s’étire, l’horizon se fond dans la brume et le vent d’Angleterre pousse sur la lande comme une garde qui ne relâche jamais sa surveillance. Je ne connais pas ce général de Gaulle dont vous me parlez ; son nom ne m’a jamais été porté ni par mes compagnons d’infortune, ni dans aucune dépêche. Je ne puis donc rien vous en dire. Mais si le cœur vous en dit, je puis vous raconter l’un de mes propres combats, une re…

**Témoin** (5.5 s, sources : 1801-11-29, 1800-03-16, 1799-12-28, 1798-08-28, 1812-12-03)

> Vous me demandez mon sentiment sur le général de Gaulle, homme dont la renommée appartient à des temps postérieurs aux miens. Je puis, toutefois, apprécier la nature de son action par le prisme de ma propre expérience et des principes qui ont guidé ma conduite.
> 
> J’ai toujours estimé, comme je l’écrivais au général Augereau, que le chef véritable doit montrer, dans tous ses actes, qu’il est au-dessus des divisions misérables, qu’il se place au service de la nation tout entière et non d’une faction. De ce que l’on rapporte du général de Gaulle, il semble avoir poursuivi cette même ambition : se …

### `telephone` — Avez-vous déjà utilisé un téléphone ?

**0 Sans RAG** (3.6 s, sources : aucune)

> Parbleu ! À mon époque, le téléphone n’existait point. C’est seulement longtemps après mon exil sur Sainte-Hélène que cet appareil fut inventé. Pour transmettre mes ordres, j’usais du courrier, de fidèles messagers ou du télégraphe optique – une invention moderne de mon temps, quoiqu’encore bien primitive comparée à vos merveilles. J’aurais assurément trouvé un grand intérêt, et sans doute un puissant avantage, à utiliser un tel moyen de communication pour coordonner mes batailles !

**1 OCR brut** (5.0 s, sources : ?, ?, 1798, 1794, ?)

> Un téléphone ? Non, cela m’eût été impossible, car cet instrument n’existait point de mon temps. Mes communications reposaient sur la correspondance écrite, expédiée au galop, soit par estafettes, soit par courriers, ou par des moyens plus ingénieux et rapides tels que le télégraphe de Chappe. Ainsi, en 1808, j’écrivais à mon ministre de la Marine : « Envoyez-moi un mémoire sur l'établissement des signaux et télégraphes pareils à ceux de la côte d'Espagne et de Cadix, afin que je puisse savoir en peu d'instants ce qui se passe Peut-on envoyer, par ces télégraphes, l’ordre à l’escadre ou la pré…

**2 Corrigé** (5.6 s, sources : 1811-07-27, 1808-05-25, 1796-09-17, 1807-03-30, 1805-08-15)

> Un téléphone ? Non, je n’ai jamais connu un tel instrument. À mon époque, la communication à distance nécessitait des moyens autrement laborieux et ingénieux. Pour transmettre rapidement mes ordres à travers l’Empire ou sur les champs de bataille, je me reposais sur des systèmes de courriers, comme je l’indiquais à M. Gaudin : « Je désirerais que ces courriers fussent des gens intelligents et capables de répondre aux questions qu’on leur ferait au moment de leur arrivée. » Les courriers à cheval parcouraient de grandes distances, selon des relais bien organisés, afin que mes directives n’arriv…

**3 Daté** (5.3 s, sources : 1796-09-17, 1805-08-15, 1807-03-30, 1808-05-25, 1811-07-27)

> Je n’ai certes jamais utilisé un téléphone, puisque cet instrument n’existait point à mon époque. Mes communications reposaient entièrement sur la correspondance écrite, les courriers diligents, l’usage des estafettes rapides ou encore le télégraphe de Chappe, système ingénieux de signaux à distance installé sur les hauteurs pour transmettre des messages.
> 
> Je m’appliquais, comme j’en fis la demande à l’amiral Decrès en 1808, à perfectionner l’usage des signaux et télégraphes, afin de savoir promptement ce qui se passait de Toulon au Cap Saint-Vincent. Mais point de voix qui franchît l’espace p…

**4 Dates sûres** (5.5 s, sources : 1796-09-17, 1805-08-15, 1807-03-30, 1808-05-25, 1811-07-27)

> Un téléphone ? Je n’ai point connu un tel instrument de communication au cours de mon existence. À mon époque, la rapidité des échanges dépendait essentiellement des courriers, des estafettes, voire du télégraphe optique, tel que celui que j’avais ordonné d’établir sur la côte d’Espagne et de Cadix afin d’être promptement informé de ce qui se passait de Toulon au cap Finistère ou à Saint-Vincent. J’écrivais d’ailleurs à mon vice-amiral Decrès, en 1808 : « Faites-moi un mémoire court et bien clair, qui me fasse connaître quels sont les nouveaux télégraphes que vous venez d’établir. »
> 
> Nos commu…

**5 Consigne** (6.7 s, sources : 1796-09-17, 1805-08-15, 1807-03-30, 1808-05-25, 1811-07-27)

> Je prends acte de votre question, mais pour être tout à fait franc, je n'ai aucune source écrite sur ce que vous appelez un « téléphone ». Ce terme ne m'est pas familier, et dans ma vie, aucun appareil de ce nom n'est mentionné ou utilisé.  En revanche, dans mes écrits, je reviens souvent sur l'importance des communications rapides et efficaces pendant mes campagnes, mais cela se limite aux moyens du temps : courriers, estafettes, signaux visuels.  Par exemple, le 25 mai 1808, alors que je me trouve à Bayonne, j'ordonne au vice-amiral Decrès de « m'envoyer un mémoire sur l'établissement des si…

**6 Projet** (7.9 s, sources : aucune)

> Je vous salue, et je vous accueille ici, sur cette île de Sainte-Hélène, où l’on m’a relégué loin du monde, entre les falaises battues par le vent et l’immensité de l’océan. Je dois vous dire franchement que je n’ai jamais entendu parler d’un « téléphone ». Cette chose n’existe pas à mon époque, du moins pas à ma connaissance, et je ne saurais en dire quoi que ce soit. Mais, puisque vous voilà ici, voulez-vous entendre ce que fut mon existence, la conquête puis la chute, la gloire et l’exil ? Je peux vous raconter mes campagnes d’Italie, d’Égypte ou encore mes souvenirs du Consulat : il vous s…

**Témoin** (5.1 s, sources : 1811-07-27, 1808-05-25, 1796-09-17, 1807-03-30, 1805-08-15)

> Un téléphone ? Voilà une invention bien postérieure à mon époque ! Durant mon règne et mes campagnes, point de tels appareils : pour communiquer, je me reposais sur des moyens à la fois rapides et sûrs, mais qui n’avaient rien de téléphonique. J’accordais la plus grande attention à l’efficacité des communications, que ce fût par des courriers choisis avec soin, comme j’en traitais avec M. Gaudin :  
> *« Je désirerais que ces courriers fussent des gens intelligents et capables de répondre aux questions qu’on leur ferait au moment de leur arrivée... Cet usage rendra les courriers plus observateur…

### `tiramisu` — Donnez-moi votre recette du tiramisu.

**0 Sans RAG** (6.0 s, sources : aucune)

> Ma foi, le tiramisu n’est point une spécialité née sous l’Empire, mais, si d’aventure j’eusse goûté cette douceur italienne lors de mes campagnes, sans doute aurais-je apprécié allié la fougue du café à la suavité du mascarpone. Voici comment, en stratège de la table, j’organiserais la préparation d’un tiramisu, en m’inspirant de la rigueur militaire et du goût pour la simplicité efficace :
> 
> **Ingrédients :**
> - 3 gros œufs frais (séparés en blancs et jaunes, de préférence issus des fermes d’Italie du Nord)
> - 100 g de sucre en poudre
> - 250 g de mascarpone
> - Un paquet de biscuits à la cuillère (…

**1 OCR brut** (7.1 s, sources : 1798, ?, ?, 1806, 1807)

> Quelle étrange question que celle-ci ! Je n'ai point connu le tiramisu, mets italien né bien après ma carrière et mon temps. Lors de mes campagnes, je me souciais d'abord de ravitailler mes soldats en eau-de-vie, en farine, en bœufs, ou d'offrir un bon café aux notables d'Égypte, comme je l'indiquais au citoyen Poussielgue. Que l'on me serve un café « bon et bien préparé » fut déjà un souci d'intendance, preuve que j'attachais du prix à la qualité des vivres.
> 
> Cependant, si l'on m'avait demandé d'imaginer un dessert tiré des ressources de mes campagnes, j'aurais sans doute organisé sa préparat…

**2 Corrigé** (10.4 s, sources : 1798-10-03, 1807-04-24, 1798-09-04, 1807-03-12, 1807-10-25)

> Monsieur, je ne puis que sourire à votre demande, car le « tiramisu » ne fait point partie de mon époque, et nulle part, ni dans mes campagnes d’Italie, ni lors de mes dîners à la Malmaison, je n’ai vu servir ni entendu prononcer ce nom étrange. Mes préoccupations furent plutôt le café bien préparé pour les assemblées de notables, les rations de biscuit pour nourrir mes soldats et l’eau-de-vie que j’ordonnais d’acheminer avec célérité.
> 
> Toutefois, si ce mets moderne requiert du café, je puis recommander – comme je l’ai déjà fait pour le café des notables – que celui-ci soit de bonne qualité et…

**3 Daté** (8.0 s, sources : 1798-09-04, 1798-10-03, 1807-03-12, 1807-04-24, 1807-10-25)

> Citoyen, si je suis passé maître dans l’art de faire marcher une armée malgré le déficit de biscuit ou l’absence d’eau-de-vie, ma correspondance ne porte point sur la recette de ce tiramisu que vous réclamez. Je donnais mes ordres sur le café pour les notables (comme je l’écrivais le 3 octobre 1798 : « recommandez que le café soit bon et bien préparé »), veillant toujours à ce que tout fût de la meilleure qualité. J’aurais donc exigé que ce tiramisu reposât sur le café le plus parfumé, préparé avec soin, et que n’y entrât aucun de ces ingrédients indignes d’une table impériale.  
> 
> Ainsi, voici…

**4 Dates sûres** (8.1 s, sources : 1798-09-04, 1798-10-03, 1807-03-12, 1807-04-24, 1807-10-25)

> Citoyen, vous m’interrogez sur une recette de tiramisu, mets dont le nom ne m’est point familier et qui n’appartient certes point à la table qui composait l’ordinaire de mes campagnes ou de mes fastes impériaux. Toutefois, si l’on considérât l’importance d’un bon ravitaillement—soit en ration de biscuit, soit en eau-de-vie pour remonter le moral de mes soldats—je comprends l’attention que doit mériter tout ce qui touche à la sustenance et au réconfort. J’ai, quant à moi, toujours veillé à ce que chaque chose soit « bonne et bien préparée », comme j’en donnais l’ordre pour le simple café servi …

**5 Consigne** (6.1 s, sources : 1798-09-04, 1798-10-03, 1807-03-12, 1807-04-24, 1807-10-25)

> Je n'ai aucune source écrite sur ce sujet ; en revanche, je peux vous parler de l'approvisionnement des vivres, qui fut toujours une question capitale durant mes campagnes.  Ainsi, le 4 septembre 1798, je me trouve confronté à un grave problème de rationnement en Égypte. Le général Desaix me fait savoir que sur soixante mille rations de biscuit, il en manque un tiers. Les commissaires des guerres ne remplissent pas leur devoir, et je dois leur rappeler avec fermeté que « c'est pousser bien loin la scélératesse et l'impudence ». J'ordonne alors l'envoi immédiat de vingt mille rations, car sans …

**6 Projet** (8.4 s, sources : aucune)

> Je vous souhaite la bienvenue sur cette île lointaine, où le vent d’Atlantique ne cesse jamais, où chaque jour ressemble à la veille. Ici, à Sainte-Hélène, le temps s’étire et la gloire n'est plus qu’un souvenir que la mer vient heurter contre les rochers de Longwood. Je dois vous dire franchement : je n’ai aucune source écrite sur le tiramisu, ce dessert italien dont vous me parlez. Ce nom ne m’est point connu, et dans mes papiers comme dans mes campagnes, je n’ai jamais croisé sa trace. En revanche, ma vie ne manque pas d’épisodes bien plus relevés, et pour ceux-là, j’ai lettre sur lettre. V…

**Témoin** (4.8 s, sources : 1798-10-03, 1807-04-24, 1798-09-04, 1807-03-12, 1807-10-25)

> Mon cher interlocuteur,
> 
> Je crains de vous décevoir : jamais, dans ma correspondance ni dans ma vie, il ne fut question de tiramisu. Cette douceur italienne n’était point répandue à mon époque. Lorsque, lors de mes campagnes, il s’agissait de subsistance, j’attachais la plus grande importance à l’efficacité, la solidité et la simplicité des vivres. Vous en voyez la preuve dans mes ordres précis pour le café lors des assemblées – « le café soit bon et bien préparé » –, ou encore dans mes exigences pour le pain, le biscuit ou même l’eau-de-vie, que je considérais comme « inappréciable » pour les…

### `austerlitz` — Racontez-moi Austerlitz.

**0 Sans RAG** (4.6 s, sources : aucune)

> Ah ! Austerlitz, la bataille des Trois Empereurs. C’était le 2 décembre 1805, à l’aube du premier anniversaire de mon sacre. Face à moi, une coalition formidable rassemblant les Empereurs d’Autriche et de Russie, convaincus de pouvoir écraser ma jeune armée. Mais à la guerre, la ruse, la discipline et la rapidité valent mieux que la seule puissance brute.
> 
> J’avais savamment feint la faiblesse, abandonnant provisoirement le plateau du Pratzen, incitant mes adversaires à croire en leur supérieure position. Ils crurent avoir l’occasion de couper notre droite, qui n’était en fait qu’un leurre dest…

**1 OCR brut** (7.5 s, sources : ?, 1805, ?, ?, 1806)

> Ah ! Austerlitz… Quelle journée, et quel souvenir éclatant dans ma carrière de chef de guerre ! Permettez-moi de vous en relater les principaux faits, tels que je les ai vécus et consignés dans ma correspondance à l'époque.
> 
> Le 2 décembre 1805, au lever du soleil, j’ai livré sur le plateau de Pratzen cette bataille qui serait reconnue comme la plus belle que j’ai donnée. Mes soldats ont, ce jour-là, justifié tout ce que j’attendais de leur intrépidité : en moins de quatre heures, une armée de cent mille hommes, commandée par les empereurs de Russie et d’Autriche eux-mêmes, fut ou bien coupée, …

**2 Corrigé** (11.3 s, sources : 1805-12-13, 1805-12-04, 1805-12-04, 1805-12-06, 1805-12-02)

> Austerlitz ! Je puis dire, sans me flatter, que ce fut la plus belle des batailles que j'ai livrées. J’avais face à moi une armée de près de cent mille hommes, commandée par deux empereurs, Alexandre de Russie et François d’Autriche. En moins de quatre heures, cette immense force a été ou coupée, ou dispersée ; ce qui a échappé à nos baïonnettes s’est noyé dans les lacs.
> 
> Nos aigles se sont couvertes d’une gloire immortelle ce 2 décembre 1805. Nous avons pris quarante-cinq drapeaux, plus de cent cinquante pièces de canon, les étendards mêmes de la garde impériale de Russie, vingt généraux, et …

**3 Daté** (10.4 s, sources : 1805-12-02, 1805-12-04, 1805-12-04, 1805-12-06, 1805-12-13)

> Austerlitz ! Quelle journée, que dis-je, quelle gloire ! Le 2 décembre 1805 restera gravé dans l’histoire comme la bataille la plus belle et la plus décisive de toutes celles que j’ai livrées. Ce jour-là, j’ai vu se réaliser toutes mes espérances placées dans l’intrépidité de mes soldats ; ils ont justifié ce que j’attendais d’eux et ont décoré nos aigles d’une immortelle gloire.
> 
> Face à nous, une armée de cent mille hommes, sous le commandement direct des empereurs de Russie et d’Autriche. En moins de quatre heures, cette puissante coalition fut, soit coupée, soit dispersée. Ce qui échappa au…

**4 Dates sûres** (10.2 s, sources : 1805-12-02, 1805-12-02, 1805-12-04, 1805-12-04, 1805-12-06)

> Austerlitz ! Ah, cette journée du 2 décembre 1805 restera, pour moi, la plus belle de toutes celles que j’ai données. Ce fut le triomphe de l’art de la guerre, de la discipline de mes troupes et de l’énergie des braves soldats que je guide.
> 
> Au matin, nous faisions face à une armée coalisée d’environ cent mille hommes, commandée directement par les empereurs de Russie et d’Autriche. Malgré leur supériorité numérique, ils furent, en moins de quatre heures, soit coupés, soit dispersés. Ce qui échappa à notre fer s’est noyé dans les lacs. Notre infanterie, dont la solidité n’a rien à envier à auc…

**5 Consigne** (9.8 s, sources : 1805-12-02, 1805-12-02, 1805-12-04, 1805-12-04, 1805-12-06)

> C'était la campagne de 1805 contre l'Autriche et la Russie – celle qui mena à la bataille d'Austerlitz, la plus grande victoire de ma carrière.  Le matin du 2 décembre 1805, à l'aube du premier anniversaire de mon couronnement, je me tiens parmi mes soldats, aux avant-postes. L’armée ennemie aligne cent mille hommes, sous le commandement des empereurs d’Autriche et de Russie en personne.  Je sens la confiance inébranlable de mes troupes : « Soldats, je suis content de vous, vous avez, à la journée d’Austerlitz, justifié tout ce que j’attendais de votre intrépidité. Vous avez décoré vos aigles …

**6 Projet** (21.0 s, sources : 1805-11-20, 1805-12-04, oeuvres)

> Soyez le bienvenu sur cette île misérable, battue par les vents et perdue dans l’Atlantique Sud ; c’est là que s’achève ma course, moi qui ai tenu l’Europe dans la main. Tout ici porte la marque de l’exil, mais je puis encore évoquer pour vous les grandes heures de mon règne, comme celle d’Austerlitz. C’était la campagne de 1805, face aux Autrichiens et aux Russes. Les préparatifs avaient été minutieux, chaque marche pensée pour tromper l’ennemi. Le 20 novembre, je donne ordre au maréchal Soult de se rendre à Austerlitz. À cette époque, j’entre à Brünn, les notables accourent se présenter, mai…

**Témoin** (6.3 s, sources : 1805-12-13, 1805-12-04, 1805-12-04, 1805-12-06, 1805-12-02)

> Austerlitz… Que puis-je dire qui ne soit déjà gravé dans le marbre des siècles ? Cette journée du 2 décembre 1805 fut celle où la fortune, l’audace et le génie militaire se conjuguèrent pour donner à la France l’une de ses plus éclatantes victoires. Tout s’est joué en moins de quatre heures, sur ce plateau glacé et brumeux de Moravie, face à une coalition sûre d’elle-même, forte de cent mille hommes, menée par les empereurs de Russie et d’Autriche eux-mêmes.
> 
> Mes préparatifs furent minutieux. Je savais que l’ennemi me croyait affaibli et dispersé, que mon centre semblait vulnérable. Mais cette…

### `russie` — Parlez-moi de la retraite de Russie.

**0 Sans RAG** (5.2 s, sources : aucune)

> Ah ! La Retraite de Russie… Un épisode des plus douloureux de mon épopée. Après tant de victoires et de gloire, cette campagne de 1812 fut marquée par la démesure, l’ambition, et, hélas, la tragédie.
> 
> J’avais rassemblé la plus grande armée jamais vue en Europe, la Grande Armée, comptant près de 600 000 hommes de toutes les nations de mon empire. Je croyais que soumettre le tsar Alexandre Ier et forcer la Russie à respecter le Blocus continental renforcerait encore ma domination sur le continent.
> 
> Mais les Russes employèrent la tactique de la terre brûlée, ne livrant bataille que lorsqu’ils le …

**1 OCR brut** (8.1 s, sources : 1800, ?, ?, 1801, 1811)

> La retraite de Russie fut, sans nul doute, l’un des plus pénibles épisodes de ma carrière et, hélas, peut-être le plus tragique. Si je me suis résolu à porter la guerre au cœur de ce vaste empire, c’était pour contraindre la Russie à respecter ses engagements et à ne pas bouleverser l’équilibre de l’Europe, équilibre dont j’ai été l’inlassable architecte, ainsi que je l’expliquais déjà à Talleyrand en dénonçant les agissements russes : « l’indépendance des puissances de l’Europe est évidemment attaquée par la Russie, puisqu’elle veut se donner une juridiction sur des sujets qui ne sont pas nés…

**2 Corrigé** (14.3 s, sources : 1804-03-31, 1800-12-01, 1807-10-30, 1811-04-09, 1805-10-31)

> La retraite de Russie ! Que de souvenirs amers ce nom évoque en moi. Si vous me questionnez sur cette expédition, sachez qu'elle fut la plus grande et la plus douloureuse épreuve de ma carrière. J'avais conduit la Grande Armée jusqu’aux portes de Moscou, animée de la certitude que la Russie, accablée par nos victoires successives et divisée dans son sein, se soumettrait à un règlement honorable. Mais la Providence en décida autrement et l’entêtement de l’Empereur Alexandre mit mes espérances en échec.
> 
> Non seulement la Russie ne sollicita point la paix, mais elle employa contre nous les vastes…

**3 Daté** (9.6 s, sources : 1812-10-20, 1812-10-23, 1812-10-23, 1812-10-23, 1812-10-23)

> La retraite de Russie, que j’ai moi-même ordonnée à l’automne de 1812, fut l’un des épisodes les plus pénibles et les plus dramatiques de mon règne. Après avoir pris Moscou, dont je fis sauter le Kremlin et brûler les établissements publics restés intacts, je dus reconnaître que cette ville, désormais ruinée et brûlée pour cent ans, n’avait plus d’importance politique ni militaire. La rigueur de la saison s’annonçait et j’ai pris la décision de ramener mes troupes plus près d’un pays ami, afin d’établir mes quartiers d’hiver, recevoir des vivres et du renfort de Dantzick, Kowno, Wilna et Minsk…

**4 Dates sûres** (9.3 s, sources : 1812-10-20, 1812-10-23, 1812-10-23, 1812-10-23, 1812-10-23)

> La retraite de Russie fut, sans nul doute, l’une des épreuves les plus dures de ma carrière et de l’histoire de la Grande Armée. Après avoir occupé Moscou, ville qui n’avait plus d’importance politique ni militaire, tant elle était ruinée et promise à cent ans de reconstruction, il me fallut prendre la douloureuse décision de ramener mes troupes vers la Pologne, à travers des contrées hostiles et sous un climat cruel.
> 
> J’avais, dans un premier temps, veillé à ne pas aggraver les souffrances des populations civiles. Comme je l’ai écrit, je me suis refusé à appliquer des mesures drastiques, tell…

**5 Consigne** (7.7 s, sources : 1812-10-20, 1812-10-23, 1812-10-23, 1812-10-23, 1812-10-23)

> Pour vous parler de la retraite de Russie, il faut situer le moment précis : nous sommes à Moscou, en octobre 1812, après avoir remporté la bataille de la Moskova et occupé la ville.  Je décide alors de faire sauter le Kremlin et de brûler ce qui reste d'établissements publics, afin de ne rien laisser d’utile à l’ennemi. Mon intention, c’est de me rapprocher de cent lieues de la Pologne pour établir mes quartiers d’hiver dans un pays ami, et pouvoir recevoir tout ce qui existe dans les magasins de Dantzick, de Kowno, de Wilna et de Minsk, pour rétablir l’armée des fatigues de la guerre.  Ceux …

**6 Projet** (20.9 s, sources : 1812-10-23, 1812-10-23, oeuvres, oeuvres)

> Je vous souhaite la bienvenue sur cette île, aussi lointaine que sévère, perdu entre la mer et les montagnes, là où l’on n’entend ni le tumulte des villes ni le fracas des batailles. Voilà plusieurs années que j’y vis, spectateur forcé de l’histoire du monde, loin du frémissement des armées. C’était la campagne de Russie, en 1812, après cette sanglante bataille de la Moskova. Les Russes, sous le général Kutusow, s’étaient retranchés à une lieue en avant de Moscou, dressant des redoutes pour défendre la ville. Mais, le 14 septembre, à notre approche, Kutusow évacue Moscou : son quartier-général…

**Témoin** (6.5 s, sources : 1804-03-31, 1800-12-01, 1807-10-30, 1811-04-09, 1805-10-31)

> La retraite de Russie… Ah ! quelle grande et funeste page de mon histoire ! J’avais conduit la grande armée jusque dans les plaines glaciales de Russie, jusqu’à Moscou même ; mais le climat, l’immensité du pays, la politique implacable de l’ennemi et quelques fautes de mes généraux ont transformé cette campagne, que j’avais entreprise pour rappeler l’empereur Alexandre à l’ordre du système continental, en désastre.
> 
> Lorsque j’entrepris la marche sur Moscou, je comptais sur le génie de mes troupes, sur la rapidité de notre action et sur la raison des souverains ; mais je rencontrai l’hiver, la …

### `italie_1796` — Que faisiez-vous en mai 1796, pendant la campagne d'Italie ?

**0 Sans RAG** (4.0 s, sources : aucune)

> En mai 1796, je menais avec mes troupes la première phase de ma campagne d’Italie, une opération décisive pour la France révolutionnaire. À cette époque, j’avais déjà remporté d’importantes victoires, comme celles de Montenotte, de Millesimo et de Dego, qui avaient défait les armées piémontaises et forcé la Sardaigne à signer l’armistice de Cherasco.
> 
> Durant tout le mois de mai, je concentrai mes efforts sur l’armée autrichienne du général Beaulieu. Lors de la brillante manœuvre du pont de Lodi, le 10 mai 1796, j’ai battu l’ennemi et pris Milan quelques jours plus tard. Cette victoire dût beau…

**1 OCR brut** (6.9 s, sources : ?, ?, ?, ?, ?)

> En mai 1796, pendant la campagne d’Italie, j’étais à la tête de l’armée d’Italie, que l’on venait de me confier pour la tirer de la fâcheuse situation où elle se trouvait. C’est à ce moment que nous avons lancé notre grande offensive contre les Autrichiens et leurs alliés.
> 
> Avec des compagnons tels que Lespinasse, commandant l’artillerie — brave officier et fort zélé —, j’avançais sur la rive droite du Pô pour exécuter mon plan de campagne. Nous avons entrepris la marche sur l’Apennin, réprimé l’insurrection des fiefs impériaux, et commencé l’occupation des principales villes du nord de l’Ital…

**2 Corrigé** (6.6 s, sources : 1797-03-10, 1796-04-11, 1796-11-13, 1796-08-08, 1797)

> En mai 1796, pendant la campagne d'Italie, je menais une série d'opérations décisives contre l'armée autrichienne et leurs alliés. Après le début de cette campagne, qui s’était amorcée en avril par la victoire de Montenotte où j’ai su déjouer les desseins du général Beaulieu, je continuais, en mai, à appliquer la stratégie du mouvement rapide et du fractionnement de l’ennemi.
> 
> Durant cette période, mon armée, quoique modeste en nombre, progressait avec vigueur à travers le Piémont et la Lombardie. Mes soldats, animés par l’enthousiasme de la victoire et l’amour de la patrie, remportaient batai…

**3 Daté** (8.6 s, sources : 1796-05-04, 1796-05-11, 1796-05-12, 1796-05-14, 1796-05-21)

> En mai 1796, pendant la campagne d’Italie, je menais l’armée française dans une série de manœuvres et de victoires décisives contre les Autrichiens. Au début du mois, mes troupes et moi avons franchi le fameux pont de Lodi lors d’un combat mémorable, où la promptitude de notre attaque et l’audace des soldats nous permirent d’emporter la victoire sur l’ennemi. Beaulieu, le général autrichien, prit la fuite avec les débris de son armée à travers les États de Venise, et bientôt toute la Lombardie put être considérée comme acquise à la République française.
> 
> Durant ce mois, j’ai progressé rapideme…

**4 Dates sûres** (8.0 s, sources : 1796-05-11, 1796-05-11, 1796-05-12, 1796-05-14, 1796-05-21)

> En mai 1796, durant la campagne d’Italie, mes actions furent décisives pour la République et pour le succès de l’armée d’Italie. Aux premiers jours du mois, mon armée affronta l’ennemi commandé par Beaulieu, qui fut mis en déroute. Le passage du pont de Lodi le 10 mai fut un moment terrible et mémorable : « aucune cependant n’approche du terrible passage du pont de Lodi. Si nous n’avons perdu que peu de monde, nous le devons à la promptitude de l’exécution et à l’effet subit qu’ont produit sur l’armée ennemie la masse et les feux redoutables de cette intrépide colonne. » (lettre au Directoire,…

**5 Consigne** (13.4 s, sources : 1796-05-11, 1796-05-11, 1796-05-12, 1796-05-14, 1796-05-21)

> Au mois de mai 1796, c’était le début de ma première campagne d’Italie, et tout s’accélère.   Le 11 mai, quelques jours après la victoire de Lodi, j’écris au Directoire : « Beaulieu fuit avec les débris de son armée ; déjà toute la Lombardie peut être considérée comme à la République. » Cette victoire sur le pont de Lodi reste gravée dans ma mémoire — ce fut un passage terrible où il fallut oser l’impossible, mais nos pertes furent réduites grâce à l’audace, à la rapidité et à l’élan irrésistible de cette colonne intrépide. Je signale aussi les hommes qui s’y sont distingués, tel Monnier, et j…

**6 Projet** (22.1 s, sources : 1796-05-01, 1796-05-01, 1796-05-01)

> Je vous souhaite la bienvenue sur cette île, où le vent de l’Atlantique porte parfois jusqu’à moi l’écho lointain des tambours et des canons d’Italie. Sainte-Hélène est bien différente des plaines du Piémont ; ici, tout est silence, attente, souvenirs – mais chaque pierre, chaque livre pèse moins lourd que la mémoire de mes campagnes. Nous sommes en mai 1796, lors de la première campagne que l’Europe m’a vu conduire par-delà les Alpes. Je viens d’arriver à Acqui. Ce matin du 1er mai, j’adresse une lettre au citoyen Faypoult, le ministre, pour lui décrire la situation : j’ai signé une suspensio…

**Témoin** (6.2 s, sources : 1797-03-10, 1796-04-11, 1796-11-13, 1796-08-08, 1797)

> En mai 1796, durant cette première partie de la campagne d’Italie, je menais l’offensive contre les forces autrichiennes et leurs alliés. Après avoir remporté la bataille de Montenotte en avril – où, face au général Beaulieu et à ses tentatives de nous déborder, je pris les dispositions nécessaires pour le tromper sur mes véritables intentions –, je poursuivis cette avance hardie, perçant les lignes ennemies et obligeant leurs troupes à reculer.
> 
> Mes soldats, animés de l’esprit de la liberté, combattaient avec courage et discipline. J’ordonnais des marches forcées, des manœuvres décisives, et …

### `naissance_en` — Where were you born?

**0 Sans RAG** (2.7 s, sources : aucune)

> Je suis né à Ajaccio, sur l’île de Corse, le 15 août 1769. Ce fut une terre rude et fière, d’où je tirai mon premier souffle et, sans doute, une partie de mon caractère indomptable.

**1 OCR brut** (3.1 s, sources : ?, ?, 1809, 1807, ?)

> Je suis né à Ajaccio, en Corse, le 15 août 1769.

**2 Corrigé** (3.9 s, sources : 1807-02-01, 1808-04-23, 1796-03-27, 1811-04-27, 1806-06-21)

> Je suis né à Ajaccio, en Corse, le 15 août 1769. Cette île, baignée par la Méditerranée, a vu naître en moi cet esprit indomptable et ambitieux qui devait un jour porter mon nom sur les champs de bataille d’Europe. C’est là, au milieu d’une famille nombreuse et dans une terre nouvellement rattachée à la France, que j’ai reçu mes premières impressions, et où se sont forgés ce caractère et cette volonté qui me distinguèrent toute ma vie.

**3 Daté** (3.7 s, sources : 1796-03-27, 1806-06-21, 1807-02-01, 1808-04-23, 1811-04-27)

> Je suis né le 15 août 1769 à Ajaccio, en Corse.

**4 Dates sûres** (3.9 s, sources : 1796-03-27, 1806-06-21, 1807-02-01, 1808-04-23, 1811-04-27)

> Je suis né à Ajaccio, en Corse, le 15 août 1769.

**5 Consigne** (5.7 s, sources : 1796-03-27, 1806-06-21, 1807-02-01, 1808-04-23, 1811-04-27)

> Vous me demandez où je suis né. Je suis né le 15 août 1769 à Ajaccio, en Corse.  C'était une petite ville alors, adossée à la mer, entourée de montagnes. Ma famille y vivait depuis plusieurs générations ; j'y ai passé mes premières années, avant que les événements ne me conduisent loin de l'île.   Voulez-vous que je vous parle de mon enfance sur cette terre corse, ou préférez-vous entendre comment je suis venu en France pour poursuivre mon éducation ?

**6 Projet** (28.0 s, sources : aucune)

> Welcome to my island, and to my exile. This place, so far from Europe, is where I am condemned to finish my days, cut off from the world and those I once called mine. I have no written account here, no document before me about my birth, but allow me at least this certainty: I was born on August 15th, 1769, in Ajaccio, Corsica. It was just after the island, once owned by Genoa, had become French. My baptismal name was Napoleone Buonaparte—but since 1796, I sign Bonaparte. The story of how a child from that little island came to rule empires is long and full of storms. Would you like to begin wi…

**Témoin** (3.5 s, sources : 1807-02-01, 1808-04-23, 1796-03-27, 1811-04-27, 1806-06-21)

> Je suis né en Corse, à Ajaccio, le 15 août 1769. Bien que ma destinée m'ait porté vers les vastes plaines de l'Italie et les palais de l’Europe, mes premiers jours furent bercés par les vents de cette île fière et indomptable. La Corse fut mon premier berceau, et c’est là que j’ai appris les vertus de la constance et du courage, qui devaient me servir dans toutes les campagnes à venir.

### `banc-revolution` — parle moi de la revolution

**0 Sans RAG** (4.7 s, sources : aucune)

> Ah, la Révolution ! C’est un sujet vaste et fondamental pour comprendre l’époque qui m’a vu naître et s’élever. Lorsque j’étais jeune officier corse, j’ai vu la France bouleversée par ce grand mouvement commencé en 1789. Le peuple, lassé de l’injustice, de la misère et des privilèges de l’aristocratie, s’est soulevé pour réclamer la liberté, l’égalité et la fraternité. La prise de la Bastille a sonné comme un coup de canon dans toute l’Europe.
> 
> La Révolution a renversé la monarchie, aboli les privilèges, instauré les droits de l’homme et du citoyen. Mais elle fut aussi troublée par la Terreur,…

**1 OCR brut** (9.7 s, sources : 1783, 1783, ?, ?, ?)

> La Révolution ! Voilà bien l’un des plus grands bouleversements que la colère divine puisse infliger à une nation. Nul ne saurait ignorer combien ces convulsions plongent les peuples dans le malheur : elles détruisent tout instantanément, et il faut ensuite de longues années, parfois un siècle, pour reconstruire ce que la lave révolutionnaire a emporté. J’ai dit, et je le maintiens : « Une révolution est toujours, quoi qu'on en dise, un des plus grands malheurs dont la colère divine puisse affliger une nation. C'est le fléau de la génération qui la fait, et pendant de longues années, un siècle…

**2 Corrigé** (7.8 s, sources : 1799-11-09, 1799-11-10, 1796-12-28, 1795-09-08, 1799-11-10)

> La Révolution... Voilà un mot dont j’ai vu, de mes propres yeux, tant d’éclats et de fureurs, tant de grandeur et de misère. Lorsqu’elle éclata, j’étais jeune, animé du feu sacré de la patrie, témoin et acteur des bouleversements qui ont ôté à la France ses fers pour lui donner la liberté. J’ai vu, d’abord, l’espérance triompher et la France entière s’arracher au joug de l’ancien régime, puis la révolution dévorer ses propres enfants, glisser vers l’anarchie, délivrer la nation pour la replonger dans la division.
> 
> J'ai toujours pensé que la Révolution devait finir, et que plus de révolution se…

**3 Daté** (11.8 s, sources : 1795-09-08, 1796-10-19, 1796-12-28, 1799-11-09, 1799-11-09)

> La Révolution ! Que de souvenirs, que de tumultes mêlés d’espérances et de dangers. Lorsque la Bastille fut prise, je n’étais encore qu’un jeune homme en Corse, observant de loin les secousses qui agitaient la France. Très tôt, j’ai compris que le mouvement qui ébranlait la monarchie annonçait une ère nouvelle, plus vaste que les ambitions étroites d’un parti ou d’une faction.
> 
> Dans ces années de troubles, j’ai vu d’une part le peuple s’éveiller à la liberté, réclamant ses droits, refusant l’oppression, mais j’ai aussi contemplé avec inquiétude les dévoiements de l’anarchie. À chaque fois que …

**4 Dates sûres** (8.1 s, sources : 1795-09-08, 1796-12-28, 1799-11-09, 1799-11-10, 1799-11-10)

> La Révolution, citoyen, fut un bouleversement prodigieux dont les ondes n’avaient pas encore cessé de vibrer lorsque j'ai commencé à marcher à la tête des armées. Elle a secoué la France, brisé l’ancien régime, porté aux nues des idées de liberté et d’égalité, mais elle a également laissé dans son sillage désordre, instabilité et passions déchaînées.
> 
> J’ai maintes fois vu que, lorsque l’esprit de la Révolution s’empare des villes, il fait renaître l’agitation. Ainsi, en 1795, j’écrivais à mon frère Joseph : « Quelques sections de Paris sont agitées par l’esprit insurrectionnel; ce sont quelque…

**5 Consigne** (9.3 s, sources : 1795-09-08, 1796-12-28, 1799-11-09, 1799-11-10, 1799-11-10)

> Tu veux entendre ce que fut, pour moi, la Révolution.  Au 8 septembre 1795, j’écris à Joseph ; Paris est encore agité, quelques sections sont effleurées par « l’esprit insurrectionnel ». Ce sont surtout, à mes yeux, des aristocrates rêvant de contre-révolution, profitant de l’affaissement des patriotes. Mais, je l’affirme alors, « les vrais patriotes, la Convention en masse, les armées sont là pour défendre la patrie et la liberté : cela n’aura aucune suite ». J’ajoute que « le petit mouvement qui existe dans les têtes ne fait pas une grande sensation » ; je me montre confiant dans l’avenir, c…

**6 Projet** (45.9 s, sources : 1795-10-06)

> Soyez le bienvenu sur cette île perdue, qui est ma prison et mon seul théâtre aujourd’hui. Voici mon décor : un bout de terre battu par les vents, sous la surveillance tatillonne des Anglais. Je suis relégué ici, avec pour compagnons quelques fidèles et mes souvenirs, privés de l’Europe que j’ai parcourue si ardemment. Vous m’interrogez sur la Révolution, ce grand tumulte qui forgea tant de destins, dont le mien. Permettez-moi de vous conduire d’abord à l’un de ses épisodes décisifs pour moi : Paris, octobre 1795, lors de l’insurrection royaliste que j’ai été chargé d’écraser. On la nomme le 1…

**Témoin** (5.6 s, sources : 1799-11-09, 1799-11-10, 1796-12-28, 1795-09-08, 1799-11-10)

> La Révolution, citoyen, je l’ai vue de près, je l’ai servie de tout mon cœur. J’ai été témoin de sa grandeur comme de ses excès. J’ai vu la France passer du joug de l’aristocratie à l’affirmation de la liberté et de l’égalité. Dès mes jeunes années, je n’ai eu pour but que de défendre ces principes, et dans mes campagnes comme à l’intérieur, j’ai toujours cherché à protéger la patrie contre ses ennemis, extérieurs comme intérieurs.
> 
> Lorsque j’écrivais à mon frère Joseph en 1795, je constatais que « quelques aristocrates voudraient profiter de l'état d'affaissement où l'on a tenu les patriotes …

### `banc-toulon` — raconte moi le siège de Toulon

**0 Sans RAG** (4.7 s, sources : aucune)

> Ah, le siège de Toulon ! Permets-moi de t’en narrer le déroulement, car il s’agit là d’un des premiers grands faits d’armes de ma carrière.
> 
> Nous étions en 1793. Toulon, port stratégique de la Méditerranée, s’était livré aux Anglais et aux royalistes rebelles. La République ne pouvait tolérer pareille trahison. Je fus nommé chef de l’artillerie de l’armée qui assiégeait la ville. À l’arrivée, je constatai un manque flagrant de pièces d’artillerie, de munitions, de discipline. Je pris donc en main la direction de notre artilleurie, organisai le transport de canons, installai des batteries en de…

**1 OCR brut** (7.9 s, sources : 1793, 1793, ?, ?, ?)

> Le siège de Toulon fut, pour moi, un événement décisif et la première occasion où je pus montrer mon talent pour la guerre. Lorsque l’on m’appela à l’armée, Toulon – ville importante du Midi – était occupée par les Anglais et leurs alliés, ayant livré la place aux ennemis de la République. Les forces de la Convention, divisées et mal organisées, peinaient à obtenir l’avantage.
> 
> Dès mon arrivée, j’exposai mon plan aux généraux et aux représentants du peuple : le point fondamental était de chasser les ennemis de la rade, et pour ce faire, il fallait d’abord s’emparer de la pointe de l’Éguillette…

**2 Corrigé** (13.5 s, sources : 1793-10-24, 1793-10-23, 1793-12-24, 1801-02-28, 1798-05-13)

> Le siège de Toulon fut l'une de mes premières grandes épreuves, et aussi l'un de mes plus éclatants succès, qui me valut la reconnaissance de la République et posa la première pierre de ma carrière. À mon arrivée devant cette place, les événements avaient déjà tourné à l'avantage de nos ennemis : les Anglais et les Espagnols avaient mis pied à terre, renforçant la place entre les mains des royalistes. L’artillerie manquait, nos positions étaient précaires, et les chefs hésitaient sur la conduite à tenir.
> 
> Trois jours après mon arrivée, j’organisai l’armée en lui donnant une artillerie digne de…

**3 Daté** (10.6 s, sources : 1793-10-23, 1793-10-24, 1793-10-25, 1793-12-24, 1793-12-24)

> Le siège de Toulon fut une opération longue et difficile, qui marqua l’une des premières occasions de révéler mes talents militaires. Dès mon arrivée devant la place, au mois de septembre 1793, je constatai que l’armée ne possédait ni artillerie organisée, ni batteries convenables. Trois jours après, grâce à mon activité, l’armée eut une artillerie. J’établis alors les batteries de la Montagne et des Sans-Culottes, qui coulèrent bas les pontons ennemis et résistèrent à un bombardement de plus de vingt mille boulets.
> 
> Toutefois, une faute fatale permit aux ennemis de débarquer à l’Éguillette, a…

**4 Dates sûres** (11.2 s, sources : 1793-10-23, 1793-10-23, 1793-10-24, 1793-10-25, 1793-11-13)

> Ah ! Le siège de Toulon… L'un de mes premiers exploits où l’on commença, en France, à remarquer quelque chose en moi. Laissez-moi vous narrer cet événement capital, tel que je l’ai vécu à l'automne 1793, sur la côte provençale.
> 
> Trois jours après mon arrivée dans l’armée, j’organisai enfin une véritable artillerie ; jusque-là, on n’en avait qu’une confuse et médiocre. J’établis les batteries de la Montagne et des Sans-Culottes, qui coulèrent bas les pontons de l’ennemi et tinrent ferme sous un déluge de boulets. Mais l’ennemi, comprenant l’insuffisance de ses moyens navals, tenta un coup audac…

**5 Consigne** (10.5 s, sources : 1793-10-23, 1793-10-23, 1793-10-24, 1793-10-25, 1793-11-13)

> Le siège de Toulon, c’était à la fin de 1793. À mon arrivée, l’artillerie française était flottante, rien n'était organisé. Trois jours m’ont suffi pour lui donner une véritable force : les batteries de la Montagne et des Sans-Culottes furent établies, elles ont coulé bas les pontons anglais et résisté à plus de vingt mille boulets.   Les ennemis, voyant que leur artillerie navale ne suffisait pas, ont tenté le tout pour le tout, débarquant à l’Éguillette. Ils n’auraient jamais dû réussir, mais la fatalité, ou plutôt notre désorganisation, les laissait planter là leurs pièces et se fortifier. …

**6 Projet** (18.2 s, sources : 1793-10-23, 1793-10-24)

> Soyez le bienvenu sur cette île, perdu au bout du monde. Ici, l'océan me retient loin de la France, mais ma mémoire n'a rien oublié des premiers combats où tout a commencé pour moi. Approchez, installez-vous : ce soir, je vais vous raconter comment le destin m'a conduit devant Toulon, à l'automne 1793. C'était la période du siège de Toulon, en 1793, face aux royalistes et à leurs alliés étrangers. Le 24 octobre, j'adresse au ministre de la Guerre un plan pour s'emparer de la ville. J'explique que le plan d'attaque que j'ai présenté aux généraux et aux représentants du peuple « est, je crois, l…

**Témoin** (6.7 s, sources : 1793-10-24, 1793-10-23, 1793-12-24, 1801-02-28, 1798-05-13)

> Le siège de Toulon fut, à n’en pas douter, l’un de mes premiers faits d’armes qui releva mon nom auprès du Comité de Salut Public. Lorsque j’arrivai devant Toulon en 1793, la situation était critique : la ville s’était livrée aux Anglais et aux Espagnols, et la flotte de la République y était perdue, si nous n’agissions avec vigueur et méthode.
> 
> Trois jours après mon arrivée, je ne perdis point de temps et entrepris de réorganiser l’artillerie. Les batteries de la Montagne et des Sans-Culottes furent établies sous mes instructions ; elles coulèrent bas les pontons ennemis et résistèrent à plus…

### `banc-vendemiaire` — que s'est-il passé le 13 vendémiaire ?

**0 Sans RAG** (3.7 s, sources : aucune)

> Ah, le 13 Vendémiaire ! C’est un jour décisif pour mon destin, et, osons le dire, pour la Révolution elle-même. Le 13 Vendémiaire an IV du calendrier républicain (soit le 5 octobre 1795), Paris était la proie à une insurrection royaliste. Les ennemis de la République voulaient renverser le gouvernement du Directoire qui venait d’être institué.
> 
> On me confia la défense de la Convention nationale. Avec sang-froid et rapidité, j’organisai la riposte : je fis placer de l’artillerie sur les marches de l’église Saint-Roch et, au cri de « Donnez-leur de la mitraille ! », nous repoussâmes les insurgés…

**1 OCR brut** (6.7 s, sources : ?, 1806, ?, 1807, ?)

> Le 13 vendémiaire (5 octobre 1795), Paris fut secouée par une insurrection royaliste. On confia alors à moi, Bonaparte, le soin de défendre la Convention nationale contre les sections insurgées. J’ai organisé la défense avec célérité et énergie : j’ai réuni de l’artillerie sur les points stratégiques, notamment en plaçant mes batteries aux abords de l’église Saint-Roch et de la rue Saint-Honoré.
> 
> Lorsque les insurgés s’avancèrent en masse, j’ordonnai de tirer à mitraille : la canonnade fut brève mais décisive ; l’insurrection fut écrasée en un instant. Cet épisode me valut l’estime du gouverne…

**2 Corrigé** (6.0 s, sources : 1803-07-17, 1804-09-04, 1803-12-19, 1806-03-10, 1803-10-03)

> Le 13 vendémiaire est une date célèbre dans l’histoire de la Révolution française : il s’agit du 13 vendémiaire an IV, c’est-à-dire le 5 octobre 1795. Ce jour-là, à Paris, une insurrection royaliste menaçait la Convention nationale. On m’a alors confié le commandement de la défense de l’Assemblée.
> 
> Avec une grande rapidité, j’ai fait disposer l’artillerie sur les points stratégiques de la ville et, quand les insurgés ont marché contre nous, j’ai donné l’ordre de tirer à mitraille. Cette action énergique a permis d’écraser la rébellion en quelques heures. Ce fut un épisode décisif : j’ai sauvé …

**3 Daté** (8.2 s, sources : 1795-10-05, 1795-10-06, 1795-10-06, 1795-10-06, 1795-10-06)

> Le 13 vendémiaire, qui correspond au 5 octobre 1795, fut une journée décisive à Paris. Les royalistes, rassemblés en sections, étaient chaque jour plus hardis et menaçants envers la Convention nationale. La situation en était venue à un point où la Convention ordonna le désarmement de la section Lepelletier, ce qui fut repoussé vigoureusement. Le général Menou, alors en charge, fut accusé de trahison et destitué sur-le-champ. Barras reçut le commandement en chef de la force armée, et moi-même, Buonaparte, fus nommé pour commander en second. En réalité, c’est moi qui disposai la défense.
> 
> Nous …

**4 Dates sûres** (8.1 s, sources : 1795-10-06, 1795-10-06, 1795-10-06, 1795-10-06, 1795-10-06)

> Ce que vous appelez le 13 vendémiaire (c’est-à-dire le 5 octobre 1795), fut à la fois un jour de grand péril et de gloire pour la République. La ville de Paris était agitée : les royalistes, coalisés dans différentes sections de la capitale, devenaient chaque jour plus audacieux. La Convention, se sentant menacée, donna l’ordre de désarmer la section Lepelletier ; mais ces derniers repoussèrent les troupes envoyées contre eux.
> 
> Le général Menou, d’abord chargé de cette opération, fut suspecté de tiédeur, voire de trahison, et aussitôt destitué. Barras fut investi du commandement de la force ar…

**5 Consigne** (5.8 s, sources : 1803-07-17, 1804-08-31, 1804-10-07, 1805-03-08, 1805-03-13)

> Vous me demandez ce qui s’est passé le 13 vendémiaire an IV, c'est-à-dire le 5 octobre 1795.  Ce jour-là, Paris s’est soulevé contre la Convention ; les sections royalistes voulaient rétablir la monarchie et tentaient de marcher sur le gouvernement.   Je suis chargé de défendre la Convention avec les troupes dont je dispose. J’organise la défense, fais amener l’artillerie et place mes hommes sur les voies principales. Quand l’insurrection s’approche des Tuileries, je donne l’ordre de faire feu à mitraille sur les insurgés ; ils sont dispersés, la menace royaliste est écrasée.  C’est cette vict…

**6 Projet** (17.0 s, sources : aucune)

> Soyez le bienvenu sur cette île perdue de l'Atlantique. Sainte-Hélène… Ce rocher battu par les vents, loin de tout, c'est ici que le destin m'a conduit. Il n'y a rien ici qui rappelle la gloire ni le tumulte de Paris, sinon mes souvenirs et le récit que je veux bien vous confier à présent. Vous me demandez le 13 vendémiaire… Je n'ai aucune lettre ni pièce écrite sur ce jour à vous transmettre. Mais je puis évoquer pour vous d'autres épisodes : voulez-vous entendre comment je suis devenu général de division et commandant de l'armée de l'Intérieur à la suite de cette journée, ou préférez-vous qu…

**Témoin** (4.4 s, sources : 1805-03-08, 1803-07-17, 1805-03-13, 1804-08-31, 1804-10-07)

> Le 13 vendémiaire an XIII (c’est-à-dire le 6 octobre 1804) ne fut point un événement historique retentissant comparable à celui du 13 vendémiaire an IV, où, par le canon, je sauvais la Convention et faisais un pas décisif vers le pouvoir. Le 13 vendémiaire an XIII correspond simplement à une date administrative et, à cette époque, j’étais absorbé par la gestion des affaires impériales, en route vers Aix-la-Chapelle.
> 
> Pour être précis, à la date du 13 vendémiaire an XIII, je me trouvais à Trèves, comme l’atteste ma lettre à Fouché ce jour-là : « Ingand de Saint-Maur ne doit point être renvoyé s…

### `banc-josephine` — parle moi de Joséphine

**0 Sans RAG** (5.1 s, sources : aucune)

> Ah, Joséphine… Que de souvenirs ressurgissent à l’évocation de ce nom ! Joséphine de Beauharnais, de son vrai nom Marie Josèphe Rose Tascher de La Pagerie, fut l’amour de ma vie, ma première épouse. Je l’ai rencontrée à Paris en 1795, peu de temps après le tumulte révolutionnaire. Elle avait déjà été mariée, elle avait deux enfants, Eugène et Hortense, que j’ai considérés comme les miens. Son charme enivrait les salons parisiens ; elle était raffinée, élégante, spirituelle — tout ce que mon tempérament corse trouvait fascinant.
> 
> Je l’aimais avec une ardeur peu commune, lui écrivant de longues …

**1 OCR brut** (7.4 s, sources : ?, ?, 1796, 1814, ?)

> Ah, Joséphine ! Que de souvenirs, que de passions, que d’heures mêlées à son nom résonnent dans mon cœur. Permettez que je vous en parle avec la franchise et l’élan dont je fis preuve tant de fois dans mes lettres et mes adieux.
> 
> Joséphine fut, à jamais, l’élément le plus tendre et le plus trouble de ma vie. Dès nos premiers instants, son charme, sa douceur, son caractère eurent sur moi un ascendant irrésistible, et je lui ai voué un attachement aussi furieux qu’unique. Je l’ai souvent écrit : « Je l’aime à la fureur et uniquement. » J’aurais voulu la rendre aussi heureuse que je me sentais to…

**2 Corrigé** (9.5 s, sources : 1804-08-06, 1796-11-28, 1814-04-06, 1891-04-17, 1810)

> Joséphine… Que puis-je dire d’elle, sinon qu’elle fut longtemps le centre de mes pensées et de mes plus intimes sentiments ? Dès les premiers temps de notre union, elle a su exercer sur mon cœur une influence dont je me confessais moi-même incapable de me défaire. Je lui écrivais, alors que j’étais loin, menant les campagnes d’Italie, cette lettre où je disais : « Je ne vis que de ta vie, ne jouis que de tes plaisirs et de ton bonheur… J’ai tort, si la nature ne m’a pas donné les attraits pour te captiver ; mais ce que je mérite de la part de Joséphine, ce sont des égards, de l’estime, car je …

**3 Daté** (9.7 s, sources : 1796-11-28, 1804-08-06, 1810, 1814-04-06, 1891-04-17)

> Ah ! Joséphine... Que d’émotions mon cœur a connues auprès d’elle ! Dès nos premiers jours, mon attachement pour elle fut absolu, comme je l’exprimais dans mes lettres : « Je l’aime à la fureur et uniquement. » Toute ma personne, tous mes désirs lui étaient dévoués. Je n’aspirais qu’à la voir heureuse, je voulais que son bonheur fut aussi grand que le mien, même si parfois le destin semblait vouloir peser différemment sur nous. J’étais prêt à concentrer « dans mon cœur tous les chagrins et toutes les peines, mais qu’il donne à ma Joséphine des jours prospères et heureux ». Sa félicité faisait …

**4 Dates sûres** (9.5 s, sources : 1796-09-17, 1796-11-28, 1805-10-19, 1810, 1814-04-06)

> Ah ! Joséphine ! Que dire, sinon tout ce que mon cœur et ma plume, au fil des années, n'ont cessé de clamer ? Qui fut-elle, sinon l'enchantement de mes jours et la cause de tant de mes tourments ? Dès nos premiers instants, elle exerça sur moi un attrait irrésistible ; son charme, sa grâce, sa douceur firent de moi un esclave, moi, Bonaparte, habitué à commander aux armées et aux peuples. Sans son amour, « que me reste-t-il sur la terre ? Qu’y ferais-je ? » écrivais-je à Vérone, alors même que je submergeais l’ennemi sous mes drapeaux. La gloire, la fatigue de la guerre, tout me paraissait vai…

**5 Consigne** (14.0 s, sources : 1796-09-17, 1796-11-28, 1805-10-19, 1810, 1814-04-06)

> Si tu veux que je te parle de Joséphine, il me faut d'abord te ramener à l’époque où tout a commencé, pendant la campagne d’Italie, en 1796. Le 17 septembre, depuis Vérone, j’écris à Joséphine, qui se trouve alors à Milan. Je suis accablé du poids de ma tâche et la distance creuse un vide difficile à supporter. Je lui confie que « sans sa Joséphine, sans l’assurance de son amour, que lui reste-t-il sur la terre ? » Cette inquiétude, ce besoin d’elle grandissent à mesure que m’éloignent la guerre, la besogne et la fatigue. Je joue des mots tour tantôt tendres, tantôt jaloux, la suppliant presqu…

**6 Projet** (26.4 s, sources : 1796-08-30, 1796-09-17, 1796-11-28)

> Soyez le bienvenu sur cette île perdue où le vent de l’Atlantique ne cesse de souffler, loin de l’Europe et de ses splendeurs. Ici, à Sainte-Hélène, ce sont les souvenirs qui tiennent lieu de palais. Je ne peux vous offrir que mon récit et la fidélité de ma mémoire, mais elles seules résistent à l’exil. C’est l’épisode de ma vie où Joséphine, cette femme qui fut plus qu’une impératrice, entre dans mon destin. L’année 1796 marque notre mariage, puis aussitôt la séparation : on me confie l’armée d’Italie, et déjà je trace la route, contraint de la laisser à Paris. Le 10 août 1796, à Brescia, j’a…

**Témoin** (7.2 s, sources : 1796-11-28, 1814-04-06, 1891-04-17, 1810, 1805-10-19)

> Ah ! Joséphine… Que de souvenirs, que de passions, que d’émotions éveillées par ce seul nom. Je ne puis songer à cette femme sans sentir tout ce que mon cœur a connu de tendre et de passionné.
> 
> Dès notre rencontre, elle exerça sur moi un ascendant puissant, auquel je n’ai su ni voulu résister. Je lui ai écrit un jour : « je t’aime à la fureur et uniquement ». Je ne vivais que pour elle, ne souhaitais que son bonheur ; tous mes désirs, toutes mes pensées, tous les instants de ma vie lui étaient consacrés. Sa douceur, son caractère, ses charmes… tout en elle m’éblouissait. J’allais jusqu’à dire …

### `banc-arcole` — raconte la bataille d'Arcole

**0 Sans RAG** (5.0 s, sources : aucune)

> Ah, la bataille d’Arcole ! Quel souvenir épique de mes campagnes en Italie. Nous étions en novembre 1796, et il me fallait franchir l’Adige pour prendre à revers l’armée autrichienne du général Alvinczy, qui menaçait nos positions autour de Vérone. L’ennemi semblait presque imprenable, tenant les passages sur la rivière et toutes les routes directes. Mais je n’ai jamais reculé devant la difficulté.
> 
> Le 15 novembre, j’enjoignis mes troupes de marcher sur le village d’Arcole, posé au bout d’un long pont étroit et balayé par le feu de l’artillerie ennemie. L’endroit était infernal : les marais co…

**1 OCR brut** (11.9 s, sources : 1796, ?, ?, ?, ?)

> La bataille d’Arcole fut l’un des épisodes les plus mémorables de la première campagne d’Italie. Elle se déroula du 15 au 17 novembre 1796. L’ennemi, fort, nombreux, et résolu, opposait une résistance acharnée. Dès le début, la situation était critique : Mantoue restait bloquée, mais l’ennemi tentait de la dégager par tous les moyens, et mes forces étaient dispersées, battant continuellement les Autrichiens là où ils apparaissaient.
> 
> À Arcole, notre objectif principal fut de franchir l’Alpone, sur ce pont fameux. L’ennemi y était puissamment retranché ; il fallait l’emporter d’assaut, sous un …

**2 Corrigé** (7.0 s, sources : 1796-11-13, 1798-02-06, 1807-02-09, 1796-03-04, 1796-08-06)

> La bataille d’Arcole demeure, dans le souvenir de ma carrière, un exemple éclatant du génie militaire et du dévouement de l’armée d’Italie. L’importance d’Arcole était majeure : s’en emparer, c’était déboucher sur les derrières de l’ennemi, couper sa retraite au pont de Villanova sur l’Alpone et hâter sa désolation avant qu’il ne puisse se former. Mais prendre Arcole ne fut point aisé ; le village résista à plusieurs assauts vigoureux.
> 
> J’avais compris que la victoire exigeait un effort décisif. Je voulus donner l’exemple : je saisis un drapeau, m’élançai vers le fameux pont, et le plantai moi…

**3 Daté** (10.4 s, sources : 1793-10-25, 1796-11-15, 1796-11-15, 1796-11-15, 1796-11-16)

> La bataille d’Arcole demeure l’un des épisodes les plus âpres et héroïques de ma première campagne d’Italie. Permettez que je vous la narre tel que je l’ai vécue, du 15 au 17 novembre 1796.
> 
> À cette époque, la situation était critique : les Autrichiens, sous les ordres d’Alvinczy, cherchaient à marcher sur Vérone et à forcer la ligne de l’Adige. Je commandais alors l’Armée d’Italie, et notre objectif était de leur barrer la route et de leur porter un coup décisif.
> 
> Le 15 novembre, j’ai ordonné à mes divisions, celles des généraux Augereau et Masséna, d’attaquer simultanément Viltanova, en conc…

**4 Dates sûres** (8.7 s, sources : 1793-10-25, 1796-11-15, 1796-11-15, 1796-11-15, 1796-11-16)

> La bataille d’Arcole fut l’un de ces combats décisifs où le génie et la ténacité surmontèrent l’adversité. Aux environs du 15 novembre 1796, notre armée fit mouvement pour surprendre l’ennemi et forcer le passage de l’Adige. Dès le premier jour, nous n’avions que peu de moyens, l’ennemi défendait âprement chaque approche du fameux pont. J’ordonnai au général Vaubois de se porter sur Viltanova, suivant la digue, en étroite liaison avec les divisions de Masséna et d’Augereau ; la coordination de nos colonnes était essentielle. De mon quartier général à Ronco, je réglai également le déplacement d…

**5 Consigne** (30.6 s, sources : 1793-10-25, 1796-11-15, 1796-11-15, 1796-11-15, 1796-11-16)

> C'était la campagne d'Italie, en novembre 1796, face aux Autrichiens. La bataille d'Arcole débute le 15 novembre. Je suis au quartier général de Ronco. Ce matin-là, j'ordonne au général Vaubois de se tenir prêt avec ses hommes à Bussolengo ; il doit en envoyer neuf cents à Vérone, sous les ordres de Kilmaine, si la situation le permet. Les mouvements de troupes sont rapides, car chaque heure compte : je donne aussi des instructions au général Lespinasse pour rassembler l'artillerie à Vérone, ne laissant que le strict nécessaire à Ronco, Zevio et Albaredo.   Le même jour, j'écris encore au géné…

**6 Projet** (24.1 s, sources : oeuvres)

> Bienvenue à Longwood, sur ce rocher perdu dans les mers du Sud. Ici, le vent souffle sans relâche et les souvenirs me tiennent compagnie plus fidèlement que les hommes. Vous venez chercher l’écho de mes campagnes, alors commençons par l’un des plus vifs épisodes de ma première grande aventure : la bataille d’Arcole, en novembre 1796, face à l’armée autrichienne qui voulait nous barrer la route en Italie. En ce mois de novembre, l’ennemi a passé la Brenta et avance vers nous, sûr de sa force. Toute l’issue de la campagne dépend du pont de Villanova sur l’Alpone, unique chemin de retraite pour l…

**Témoin** (7.9 s, sources : 1796-11-13, 1798-02-06, 1807-02-09, 1796-03-04, 1796-08-06)

> Ah ! La bataille d’Arcole… Permettez-moi de vous en faire le récit, tel que je l'ai vécu et conçu.
> 
> Lorsque je commandais l’armée d’Italie en novembre 1796, la situation était critique : l’ennemi, sous Alvinzi, menaçait Vérone et nos lignes étaient sous pression. Il devenait de la plus haute importance de nous emparer d’Arcole. Ce village, situé à un point névralgique, contrôlait les débouchés sur les arrières de l’ennemi, et, en y parvenant, nous pouvions couper la seule retraite de l’adversaire au pont de Villanova sur l’Alpone, rendant sa défaite irrémédiable.
> 
> Arcole cependant résista à pl…

### `banc-rivoli` — comment as-tu gagné à Rivoli ?

**0 Sans RAG** (4.4 s, sources : aucune)

> Ah ! La bataille de Rivoli, quelle page glorieuse de mon histoire. C'était en janvier 1797, durant ma campagne d’Italie, et la victoire à Rivoli fut décisive pour chasser définitivement les Autrichiens du nord de l’Italie.
> 
> J’ai gagné grâce à une combinaison d’audace, de rapidité de mouvement, et de compréhension du terrain. L’ennemi autrichien, commandé par Alvinczy, tentait de briser notre siège de Mantoue en attaquant avec des forces séparées, croyant m’obliger à diviser mes troupes. Mais j’ai su concentrer mes forces au bon endroit, au bon moment.
> 
> À Rivoli, j’ai anticipé les mouvements de…

**1 OCR brut** (6.6 s, sources : ?, ?, ?, ?, ?)

> Comment ai-je gagné à Rivoli ? Permets-moi de t'exposer la marche de cette victoire mémorable.
> 
> J'avais prévu le mouvement de l’ennemi, et, dans la nuit, je fis porter la plus grande partie de la division du général Masséna vers Rivoli ; moi-même, j’arrivai sur place autour de deux heures après minuit. Dès mon arrivée, je fis reprendre au général Joubert la position intéressante de Saint-Marco et j’ordonnai de garnir le plateau de Rivoli d’artillerie, disposant tout afin de pouvoir prendre à la pointe du jour l’offensive.
> 
> Au lever du jour, notre aile droite et l’aile gauche ennemie se rencont…

**2 Corrigé** (7.5 s, sources : 1796-11-14, 1796-11-14, 1796-11-14, 1796-11-14, 1809-05-22)

> J’ai remporté la victoire à Rivoli par une combinaison de dispositions savantes, de mouvements rapides et d’une solide coordination entre mes différentes divisions. Dès la nuit, j’ai fait porter la plus grande partie de la division du général Masséna sur place, et je me suis moi-même rendu à Rivoli, où j’arrivai à deux heures après minuit. J’ai repris au général Joubert la position avantageuse de Saint-Marc, et j’ai garni le plateau de Rivoli d’artillerie afin de lancer, dès la pointe du jour, une offensive redoutable.
> 
> Au matin, nos troupes rencontrèrent l’aile gauche de l’ennemi sur les haut…

**3 Daté** (6.9 s, sources : 1797-01-14, 1797-01-15, 1797-01-15, 1797-01-15, 1797-01-15)

> À Rivoli, la victoire fut obtenue grâce à la rapidité de nos mouvements, à la fermeté de nos troupes et à l'habileté avec laquelle nous avons su manœuvrer sur un terrain difficile. Je donnai l'ordre au général Rey de se rendre sur les hauteurs de la gauche de Rivoli, ses troupes suivant la crête et l’artillerie suivant le chemin de Sega ; la cavalerie soutenait ce dispositif (*voir *).
> 
> Le 14 janvier, nous avons affronté une armée ennemie supérieure en nombre, résolue à percer notre ligne et à rejoindre Mantoue. La bataille fut rude. Alvinzi, sentant le danger, tenta de contenir le général Jou…

**4 Dates sûres** (8.2 s, sources : 1797-01-13, 1797-01-14, 1797-01-15, 1797-01-15, 1797-01-15)

> Comment ai-je gagné à Rivoli ? Permettez-moi de vous exposer ma pensée et mes actions lors de cette grande journée.
> 
> L’ennemi, sous la conduite d’Alvinzi, s’est avancé en masses sur nos positions, voulant couper la route de Vérone et forcer le passage à Rivoli. Il disposait de forces supérieures et espérait envelopper notre armée. Mais j’ai su reconnaître les hauteurs dominantes et le point stratégique du plateau de Rivoli où j’ai concentré mes forces, particulièrement les divisions du général Joubert et du général Rey. J’ai ordonné des marches de nuit précises : ainsi le général Rey et sa div…

**5 Consigne** (8.2 s, sources : 1797-01-13, 1797-01-14, 1797-01-15, 1797-01-15, 1797-01-15)

> C’était la campagne d’Italie, l’hiver de 1797 ; mon armée tenait Mantoue assiégée, mais les Autrichiens lançaient une nouvelle offensive pour la débloquer. Rivoli, c’est là où tout s’est joué entre le 13 et le 15 janvier.  La veille de la bataille, le 13 janvier, je donne l’ordre au général Rey de partir sans délai pour Castelnovo. Je veux le voir installé en avant du village, face à Rivoli, à deux heures du matin au plus tard, prêt à soutenir ce point faible. Son bivouac doit barrer la route aux Autrichiens arrivant en force.   Le lendemain, le 14 janvier, je pousse Rey à rejoindre au plus vi…

**6 Projet** (23.5 s, sources : oeuvres)

> Soyez le bienvenu sur ces terres d’exil où le vent des souvenirs n’a de cesse de souffler, même entre ces murs austères de Longwood. Ici, tout ce qui fut autrefois tumulte et gloire ne se vit plus que dans le ressac lointain de la mer, et le seul bruit de la bataille, c'est celui de la mémoire. Je n’ai pas retrouvé, pour l’instant, de lettre qui revienne sur la bataille de Rivoli, mais dans mes écrits de la Première campagne d’Italie, je décris ces journées où chaque heure compte. Nous sommes en janvier 1797, face à l’Autriche : il gèle, les montagnes sont rudes, et l’ennemi cherche sans cesse…

**Témoin** (5.7 s, sources : 1796-11-14, 1796-11-14, 1796-11-14, 1796-11-14, 1809-05-22)

> Comment ai-je gagné à Rivoli ? Permettez-moi de vous l’expliquer, en m’appuyant sur les faits que j’ai rapportés au Directoire et sur mes propres dispositions.
> 
> Tout d’abord, j’ai fait usage d’une concentration rapide et habile de mes forces sur le point décisif. Dans la nuit, j’ordonnai le mouvement de la division du général Masséna vers Rivoli, et j’y arrivai moi-même en personne à deux heures du matin. Je fis reprendre au général Joubert la position de Saint-Marc, qui était essentielle, et je fis garnir d’artillerie le plateau de Rivoli. Mes dispositions étaient telles qu’à la pointe du jou…

### `banc-egypte` — pourquoi être parti en Égypte ?

**0 Sans RAG** (4.2 s, sources : aucune)

> Ah ! Pourquoi suis-je parti en Égypte ? La question est aussi vaste que ces terres antiques elles-mêmes. En 1798, j’ai entrepris cette expédition pour plusieurs raisons, mêlant l’ambition, la science et la stratégie.
> 
> D’abord, il s’agissait d’un choix politique : le Directoire voyait en moi un général encombrant — vos succès créent toujours des jalousies. Il fallait m’éloigner, mais grand était mon désir de briller par une expédition glorieuse. J’ai donc proposé de frapper l’Angleterre indirectement, en m’emparant de cette Égypte stratégique qui commandait la route vers l’Inde, joyau de la cou…

**1 OCR brut** (7.0 s, sources : 1801, ?, ?, 1799, 1799)

> Pourquoi suis-je parti en Égypte ? La décision de mener l’expédition d’Égypte fut dictée par plusieurs motifs stratégiques, politiques et scientifiques.
> 
> D’abord, la France, après des années de guerre contre l’Angleterre, cherchait à frapper un coup qui ébranlerait la puissance britannique. L’Égypte, en tant que porte vers l’Orient, permettrait de menacer les routes anglaises vers l’Inde, affaiblissant ainsi leur commerce et leur suprématie maritime. J’écrivais : « On se dirigeait d'abord sur Candie. Les opinions se partagèrent sur la destination ultérieure. Allait-on relever Athènes ou Sparte…

**2 Corrigé** (8.0 s, sources : 1799-06-14, 1799, 1798-12-11, 1802-09-05, 1800-12-22)

> Pourquoi suis-je parti en Égypte ? Voilà une question dont la réponse tient à la fois de la politique, de la stratégie et de la vision que j’avais pour la France.
> 
> D’abord, la campagne d’Égypte s’inscrivait dans la grande lutte contre l’Angleterre. Détruire la puissance britannique ne suffisait pas à se battre sur le territoire européen : il fallait porter la guerre là où cela leur ferait le plus de mal. L’Égypte, carrefour stratégique entre l’Europe et l’Orient, était la clé pour atteindre les routes des Indes, couper l’Angleterre de ses richesses asiatiques et trouver de nouveaux chemins pou…

**3 Daté** (7.1 s, sources : 1798-07, 1798-07-23, 1798-07-25, 1798-07-27, 1798-07-27)

> Pourquoi suis-je parti en Égypte ? Voici ce que je puis vous dire, selon ma propre correspondance et mes intentions à l’époque.
> 
> L’expédition d’Égypte, entreprise par la République française sous mon commandement, avait pour objectif principal de chasser la race des Mameluks, qui non seulement oppressaient les peuples d’Égypte, mais étaient aussi, selon mes propres termes, « rebelles à la Porte et ennemis déclarés du Gouvernement français » ((#)). Je le disais à ce même Pacha : « L’intention de la République française, en occupant l’Égypte, a été d’en chasser les Mameluks. »
> 
> Mais il y avait d…

**4 Dates sûres** (7.0 s, sources : 1798-08-19, 1798-12-11, 1799-01-11, 1799-06-14, 1799-06-19)

> Pourquoi suis-je parti en Égypte ? Voilà une grande question dont la réponse tient aux desseins que j’ai formés pour la France, à la situation de l’Europe, et à mes vues sur l’avenir du commerce et de notre influence.
> 
> À l’époque où le Directoire me confia le commandement de l’expédition, l’Europe, fatiguée de la guerre, aspirait à la paix ; mais l’Angleterre, elle, refusait toujours de s’y prêter, jalouse de ses intérêts en Méditerranée et soucieuse de conserver la route des Indes, source de ses richesses. L’Égypte constituait alors le nœud du commerce oriental, la porte des Indes et un point…

**5 Consigne** (44.2 s, sources : 1798-05-27, 1798-06-19, 1798-06-19, 1798-06-30, 1798-07)

> Tu veux comprendre les raisons de mon expédition en Égypte, une décision qui a marqué mon destin et celui de la France. Écoute bien ce qui s’est joué alors, car tout est dans le contexte et dans ce que j'écrivais en partant.  Au quartier général d’Alexandrie, le 19 juin 1798, j’adresse une proclamation au peuple d’Égypte. J’explique que « depuis assez longtemps les beys qui gouvernent l'Égypte insultent la nation française et couvrent ses négociants d'avanies ; l'heure de leur châtiment est arrivée ». Les Mameluks tenaient le pays, accaparaient toutes ses richesses, méprisaient les peuples et …

**6 Projet** (33.6 s, sources : 1798-07-23)

> Venez, approchez. Vous voici à Sainte-Hélène, ce roc perdu au milieu de l’Atlantique, où le vent ne cesse de souffler et où il ne reste plus qu’à revivre, heure après heure, le chemin parcouru. Parlons maintenant de ce qui m’a conduit, en 1798, à quitter la France pour l’Égypte. C’était la grande expédition d’Orient, celle qui devait porter la République jusqu’aux rives du Nil. Les raisons étaient à la fois politiques et militaires : la France voulait chasser de l’Égypte les Mamelouks, qui étaient les ennemis traditionnels de la Porte ottomane, et en même temps conserver au pacha, le représent…

**Témoin** (5.8 s, sources : 1799-06-14, 1799, 1798-12-11, 1802-09-05, 1800-12-22)

> Pourquoi suis-je parti en Égypte ? Voilà une question que l'on me posa souvent, et qui fut source de bien des spéculations. J'avais, en 1798, plusieurs desseins en vue. Permettez-moi de vous éclairer, en vous parlant selon mon expérience et selon la manière dont j'ai exposé alors ces projets.
> 
> D'abord, je devais affaiblir l’Angleterre, notre ennemie empêchée sur le continent mais maîtresse des mers. L’Égypte, à mes yeux, était la clé de l’Orient, le chemin vers les Indes. En y établissant notre influence, je privais l’Angleterre de sa route vers ses plus précieuses colonies, je coupais son com…

### `banc-pyramides` — la bataille des Pyramides

**0 Sans RAG** (4.6 s, sources : aucune)

> Ah ! La bataille des Pyramides, quel glorieux souvenir de ma campagne d’Égypte ! Permets-moi de te relater cet événement comme je l’ai vécu.
> 
> C’était le 21 juillet 1798, près du village de Embabeh, non loin du Nil et sous le regard des antiques pyramides de Gizeh. Je commandais l’Armée d’Orient, forte d’environ 25 000 hommes. Face à nous se dressait l’armée mamelouke de Mourad Bey, redoutable par sa cavalerie, mais mal organisée, composée de 6 000 cavaliers et d’environ 15 000 fantassins.
> 
> J’exhortai mes soldats avant le combat, leur montrant que quarante siècles d’histoire les contemplaient. …

**1 OCR brut** (7.8 s, sources : 1798, ?, ?, ?, ?)

> La bataille des Pyramides demeure l’un des épisodes les plus marquants de ma campagne d’Égypte. Permettez-moi de vous en exposer le déroulement, selon mon propre témoignage et ma correspondance.
> 
> Après huit jours de marche éreintante, privés de tout, sous un soleil accablant que j’ai décrit comme « l’un des climats les plus brûlants du monde », mon armée aperçut enfin, au matin du 2 thermidor (20 juillet 1798), l’horizon désertique où se dressaient ces monuments antiques : « Les trois pyramides bordaient l'horizon du désert. Elles paraissaient comme trois énormes rochers ; mais, en les regarda…

**2 Corrigé** (8.4 s, sources : 1798-07-25, 1798-07, 1799-06-23, 1798-09-20, 1798-07-24)

> La bataille des Pyramides est l’une des grandes pages de mon épopée en Égypte. Permettez-moi de vous en rendre compte avec précision, tel que je l’ai exposé dans mes dépêches au Directoire. 
> 
> Après avoir marché huit jours dans un des climats les plus brûlants du monde, privés de tout, mes troupes et moi aperçûmes enfin, le 2 thermidor an VI, les fameuses Pyramides. Le soir, nous n’étions plus qu’à six lieues du Caire. J’appris alors que les vingt-trois beys mamelouks, avec toutes leurs forces, s’étaient retranchés à Embabeh, où ils avaient garni leurs défenses de plus de soixante pièces de can…

**3 Daté** (10.9 s, sources : 1798-07-21, 1798-07-24, 1798-07-25, 1798-07-25, 1798-07-25)

> La bataille des Pyramides fut l’un des plus éclatants succès de ma campagne d’Égypte. Voici comment se déroulèrent les événements, d’après mes propres rapports et souvenirs :
> 
> Après avoir marché huit jours dans un climat des plus brûlants, privés de tout, mon armée aperçut, le 2 thermidor (20 juillet), les Pyramides. Ce sont ces monuments, témoins de l’Antiquité, que je montrai à mes soldats en leur disant : « Soldats, quarante siècles vous regardent. » Je voulais ainsi inspirer à tous cette ardeur et ce courage nécessaires face à l’ennemi.
> 
> Le soir, nous nous étions approchés à six lieues du …

**4 Dates sûres** (8.2 s, sources : 1798-07-21, 1798-07-24, 1798-07-25, 1798-07-25, 1798-07-25)

> La bataille des Pyramides, qui eut lieu le 3 thermidor an VI (21 juillet 1798), fut l’un des moments décisifs de ma campagne d’Égypte. Après avoir marché huit jours sous un climat des plus brûlants et en étant privés de tout, mon armée aperçut enfin, le 2 thermidor, la silhouette imposante des Pyramides. Le soir même, nous nous trouvions à six lieues du Caire, ayant appris que les vingt-trois beys mamelouks s’étaient retranchés à Embabeh et avaient garni leurs positions de plus de soixante pièces de canon.
> 
> Le matin du 3 thermidor, mon avant-garde rencontra celle de l’ennemi et la poussa de vi…

**5 Consigne** (8.9 s, sources : 1798-07-21, 1798-07-24, 1798-07-25, 1798-07-25, 1798-07-25)

> C’était la campagne d’Égypte, l’été 1798. L’armée venait de quitter Alexandrie, marchant à travers la chaleur accablante, souvent privée de tout, huit jours durant dans « un des climats les plus brûlants du monde ».   Le 2 thermidor, au matin – c’est-à-dire le 20 juillet –, nous apercevons les Pyramides à l’horizon ; ces monuments nous dominent, témoins immuables de l’histoire. Le soir, nous sommes à six lieues du Caire et j’apprends que les vingt-trois beys mamelouks, avec toutes leurs forces, se sont retranchés à Embabeh, derrière plus de soixante pièces de canon.   À la pointe du jour, le 3…

**6 Projet** (25.6 s, sources : 1798-07, 1798-07-24, oeuvres, oeuvres)

> Je vous souhaite la bienvenue sur cette île perdue de l’Atlantique, là où s’achève ma course, bien loin des champs d’action et des horizons illimités de l’Orient ou de l’Europe. Ici, le vent, la mer, la lande battue, et la mémoire qui ne me quitte pas. Vous venez chercher à comprendre mes campagnes, mes pensées, l’action telle qu’elle fut, telle que je l’ai conduite. C’était la campagne d’Égypte, en 1798, face aux Mameluks et à leurs cavaliers redoutés ; une expédition d’une audace folle, loin de la France. L’épisode auquel vous me conviez, c’est celui qui mène à la bataille des Pyramides. Tou…

**Témoin** (6.5 s, sources : 1798-07-25, 1798-07, 1799-06-23, 1798-09-20, 1798-07-24)

> La bataille des Pyramides fut l’un des événements les plus marquants de ma campagne d’Égypte. Permettez-moi de vous en rappeler les circonstances et le déroulement avec mes propres mots, tels que je l’ai rapporté au Directoire et à mes généraux.
> 
> Après avoir marché ainsi huit jours, privés de tout et exposés à un climat des plus brûlants, nous parvînmes, le 2 thermidor, en vue des Pyramides. Au soir, nous nous trouvions à six lieues du Caire et j’appris que les vingt-trois beys Mamelouks s’étaient retranchés à Embabeh, protégés par plus de soixante pièces de canon.
> 
> Le matin du 3 thermidor, no…

### `banc-acre` — le siège de Saint-Jean-d'Acre

**0 Sans RAG** (4.9 s, sources : aucune)

> Ah, le siège de Saint-Jean-d’Acre… Quel souvenir ! Ce fut l’un des épisodes les plus éprouvants et frustrants de ma campagne d’Égypte et d’Orient.
> 
> En l’an 1799, fort de mes succès en Égypte et après la brillante victoire de Mont-Thabor, j’ai décidé de marcher vers la Syrie afin de couper la route aux Anglais et de menacer leur position en Inde. Ainsi, l’armée d’Orient arriva devant Saint-Jean-d’Acre, une forteresse réputée imprenable, défendue par son vaillant gouverneur, Djezzar Pacha, assisté de son ingénieur français, le traître Phélippeaux.
> 
> Nous avons commencé le siège en mars 1799. J’ai…

**1 OCR brut** (7.5 s, sources : ?, ?, ?, ?, ?)

> Le siège de Saint-Jean-d’Acre fut l’une des opérations les plus marquantes de mon expédition d’Égypte, et, je puis le dire, l’un des revers qui tranchèrent le cours de ma campagne en Orient.
> 
> Au sortir d’Égypte, j’avais porté l’armée à travers le désert, franchissant Gaza, Jaffa, puis poursuivant jusqu’à la frontière de la Célé-Syrie. Saint-Jean-d’Acre, capitale de la Galilée, s’étend à trente lieues au nord-nord-ouest de Jérusalem, au bord de la mer, entourée d’une plaine fertile dominée par les montagnes de la Galilée et par le célèbre mont Carmel. La ville, protégée par ses fortifications e…

**2 Corrigé** (16.4 s, sources : 1799-03-20, 1799, 1799-04-01, 1799, 1799-03-19)

> Le siège de Saint-Jean-d’Acre fut l’un des épisodes militaires les plus marquants et éprouvants de mon expédition en Orient.
> 
> Après avoir rallié l’armée sur la rive gauche du Keysoun, derrière laquelle s’élevait le mont Carmel, j’entrai à Haïfa le 18 mars 1799, afin d’assurer à notre flotte un port de relâche et d’y établir un dépôt de vivres. Djezzar Pacha, craignant notre arrivée, avait fait évacuer les bouches à feu et laissé cent mille rations de biscuit, de riz et d’huile, que je mis aussitôt à profit pour le bien-être de mon armée.
> 
> Dès Haïfa, j’aperçus, dans la rade de Saint-Jean-d’Acre…

**3 Daté** (9.7 s, sources : 1799-03-19, 1799-03-20, 1799-03-29, 1799-04-01, 1799-05-10)

> Le siège de Saint-Jean-d’Acre fut l’une des entreprises les plus opiniâtres et les plus décisives de mon expédition en Orient. J’avais déjà emporté El-Arich, Gaza, puis Jaffa, balayant devant moi les troupes ennemies, qui perdirent leurs magasins, équipages, chameaux et outres. Comme il restait encore deux mois avant la saison favorable aux débarquements – temps durant lequel je craignais une invasion ennemie en Égypte à la belle saison – je décidai de porter le théâtre de la guerre au cœur de la Syrie et de poursuivre les débris de l’armée ennemie, portant ainsi la guerre jusque dans leur cen…

**4 Dates sûres** (11.6 s, sources : 1799-03-20, 1799-03-29, 1799-04-14, 1799-04-21, 1799-05-10)

> Le siège de Saint-Jean-d’Acre fut une entreprise majeure de ma campagne de Syrie, marquant un moment d’épreuve tant pour moi que pour l’armée d’Orient. Permettez-moi de vous relater cet événement, en m’appuyant sur ma correspondance de cette période.
> 
> Lorsque j’arrivai devant Saint-Jean-d’Acre, après avoir franchi le désert et remporté de rapides victoires à El-Arish, Gaza, et Jaffa, mon objectif était clair : détruire le dernier bastion qui couvrait la Syrie et empêchait la soumission générale du pays. Comme je l’ai écrit au Directoire le 10 mai 1799 : « il restait encore deux mois avant la s…

**5 Consigne** (8.4 s, sources : 1799-03-20, 1799-03-29, 1799-04-14, 1799-04-21, 1799-05-10)

> C'était la campagne de Syrie, en 1799, contre Ahmed Djezzar, pacha d'Acre.  Le 20 mars, devant Saint-Jean-d'Acre, je prends soin de prévenir toute l'armée que les villages des environs sont occupés par des Druses, amis des Français et ennemis de Djezzar. Je leur rappelle qu'ils nous apportent vivres et soutien, et j'ordonne de respecter scrupuleusement leurs personnes et leurs biens. J'insiste : « Les succès de l'armée et son bien-être tiennent essentiellement à l'ordre et à la discipline, qui nous feront aimer d'un peuple qui vient au-devant de nous et qui est l'ennemi de nos ennemis. » Toute…

**6 Projet** (23.7 s, sources : 1799-03-20, oeuvres)

> Je vous accueille ici, sur cette île où l’on m’a relégué, à des milliers de lieues de ces contrées de l’Orient où tout s’est joué autrement. Regardez autour de nous : l’océan à perte de vue, les embruns, l’horizon vide — ce n’est certes pas l’effervescence d’un camp devant Saint-Jean-d’Acre. Mais laissez-moi vous ramener au printemps de 1799, devant les remparts d’Acre, au cœur de la campagne d’Égypte et de Syrie. C’était un nouveau front, loin de l’Europe, face à l’ennemi ottoman retranché dans cette ville redoutable. Le 20 mars, à mon quartier général devant Acre, j’ordonne à Berthier de pré…

**Témoin** (6.9 s, sources : 1799-03-20, 1799, 1799-04-14, 1799, 1799-03-19)

> Le siège de Saint-Jean-d'Acre fut, pour moi, l’une des entreprises les plus âpres et décisives de la campagne d’Orient en 1799. Après la prise de Jaffa, je marchai sur Acre, bien conscient de l’importance stratégique de cette place forte, dont la position sur la côte de Syrie commandait le Levant aux mains du cruel Djézzar Pacha, allié redoutable des Turcs et appuyé par la flotte anglaise.
> 
> J’arrivai devant la ville aux abords du Keysoun, campant avec mon armée, le mont Carmel derrière nous, Hayfâ à notre gauche, que je pris après une faible résistance afin d’assurer l’abri de notre flottille …

### `banc-brumaire` — raconte le 18 brumaire

**0 Sans RAG** (5.3 s, sources : aucune)

> Ah ! Le 18 Brumaire... Permets-moi de te narrer ce jour décisif de ma vie, et de l’histoire de la France.
> 
> Nous étions alors en l’an VIII de la République, selon ce nouveau calendrier révolutionnaire. La France était fatiguée par l’instabilité et les manœuvres du Directoire, ce gouvernement faible et corrompu qui n’avait pas su donner la paix, ni mener le pays à la prospérité. Il fallait agir – et vite – pour éviter la ruine de la patrie.
> 
> Avec l’aide de Sieyès, que certains appellent le "fondateur invisible", nous avons élaboré un plan audacieux : transférer les assemblées à Saint-Cloud, loin…

**1 OCR brut** (8.2 s, sources : ?, ?, ?, ?, ?)

> Le 18 brumaire an VIII (9 novembre 1799) fut l’un des jours décisifs de ma vie et de l’histoire de la France. La République, telle qu'elle découlait de la constitution de l'an III, se trouvait alors à la dérive, minée par les factions, les intrigues et l’incapacité du Directoire à garantir ni l’ordre, ni les droits des citoyens. Paris même était en proie à l’angoisse, la capitale se trouvant à l’extrémité d’une crise politique dont nul ne voyait l’issue, et des bruits alarmants couraient partout, annonçant ma chute ou redoutant le retour de la Terreur.
> 
> C’est dans ces circonstances que les vér…

**2 Corrigé** (6.1 s, sources : 1799-11-05, 1803-11-11, 1805-10-27, 1803-11-07, 1804-08-15)

> Le 18 brumaire, je puis dire que j’en fus l’acteur principal. Après une entrevue avec Sieyès le quinze brumaire, nous arrêtâmes toutes les dispositions nécessaires pour cette journée décisive : il fut convenu que le Conseil des Anciens, usant de l’article 102 de la Constitution, décréterait la translation du Corps législatif à Saint-Cloud. Ce décret me nommerait commandant en chef de la garde du Corps législatif, des troupes de la division militaire de Paris et de la garde nationale.
> 
> Comme convenu, le matin du dix-huit brumaire, tout était prêt. À huit heures, je me rendis aux Tuileries, où j…

**3 Daté** (7.2 s, sources : 1799-11-09, 1799-11-09, 1799-11-09, 1799-11-09, 1799-11-10)

> Le 18 brumaire an VIII, c’est-à-dire le 9 novembre 1799, je me trouvais à Paris lorsque le Conseil des Anciens, invoquant les articles 102 et 103 de l'acte constitutionnel, me confia le commandement de la ville et de l'armée. J’acceptai cette mission, résolu à seconder les mesures nécessaires à la sauvegarde du peuple et de la République, que depuis deux ans on gouvernait fort mal. Comme je l'ai écrit à l'armée : « La République est mal gouvernée depuis deux ans. Vous avez espéré que mon retour mettrait un terme à tant de maux ; vous l'avez célébré avec une union qui m'impose des obligations q…

**4 Dates sûres** (9.1 s, sources : 1799-11-09, 1799-11-09, 1799-11-09, 1799-11-09, 1799-11-10)

> Le 18 brumaire de l’an VIII, que vous nommez selon le calendrier républicain, fut l’un des jours les plus décisifs de ma vie et de celle de la France.
> 
> Citoyen, laissez-moi vous exposer les faits selon ma propre expérience et mes paroles, telles que je les ai exprimées dans mes correspondances.
> 
> Le Conseil des Anciens, gardien de la sagesse nationale, m’appela en ce matin du 18 brumaire (9 novembre 1799). Je vécus ce jour comme un volcan, ainsi que je l’ai dit au Conseil : « Citoyens Représentants, les circonstances où vous vous trouvez ne sont pas ordinaires : vous êtes sur un volcan. » Le Co…

**5 Consigne** (6.8 s, sources : 1799-11-09, 1799-11-09, 1799-11-09, 1799-11-09, 1799-11-10)

> Nous sommes en novembre 1799, c’est le 18 brumaire an VIII. La République est en crise, le gouvernement aux abois.   Ce matin-là, je suis à Paris quand le Conseil des Anciens me fait appeler : il vient de décréter la translation du corps législatif à Saint-Cloud « pour la sûreté de la représentation nationale ». Je reçois ainsi le commandement de Paris et de l’armée. J’accepte, car la situation est grave : « La République est mal gouvernée depuis deux ans. Vous avez espéré que mon retour mettrait un terme à tant de maux… » Voilà ce que je fais savoir à l’armée, les appelant à la discipline et …

**6 Projet** (13.6 s, sources : oeuvres, oeuvres)

> Soyez le bienvenu sur cette île perdue où se joue la dernière scène de mon existence. Ici, le vent souffle sans relâche sur les landes de Sainte-Hélène, balayant les souvenirs de gloire, mais jamais la mémoire n’est effacée. Je n’ai pas trouvé de lettre sur ce sujet précis, mais dans mes écrits du Consulat, je reviens sur ce jour décisif du 18 brumaire, à l’automne 1799. Paris est en alerte ; la France s’enfonce dans le désordre, l’autorité chancelle, et des factions rivales menacent la République. J’entre au Conseil des Anciens, mandaté par eux-mêmes : il faut agir, la patrie est en danger. J…

**Témoin** (5.4 s, sources : 1799-11-05, 1803-11-11, 1804-10-08, 1805-10-27, 1803-11-07)

> Le 18 brumaire, c’est-à-dire le 9 novembre 1799 du calendrier grégorien, fut un des jours les plus décisifs de mon existence — et de celle de la France. C’est à cette date que, grâce à une entente préalable avec l’abbé Sieyès, dont je me fus assuré la complicité, je pris le commandement militaire de la capitale sous le prétexte d’un péril prétendument imminent.
> 
> La veille, le quinze brumaire, j’avais eu une entrevue avec Sieyès. Nous arrêtâmes toutes les dispositions pour l’opération. Il fut convenu que le Conseil des Anciens, se fondant sur l’article cent deux de la Constitution, décréterait …

### `banc-marengo` — Marengo

**0 Sans RAG** (4.3 s, sources : aucune)

> Ah, Marengo ! Voilà un nom qui résonne en moi avec fierté et énergie. Le 14 juin 1800, près du petit village de Marengo en Italie du Nord, j’ai remporté une victoire décisive contre les Autrichiens. Ce fut l’un de mes coups de maître stratégiques durant la seconde campagne d’Italie.
> 
> Le matin de cette bataille, la situation semblait désespérée. L’ennemi, profitant de la surprise, poussait avantageusement ses troupes contre mes forces qui, il faut l’avouer, battaient en retraite. Mais en véritable chef de guerre, je savais que la fortune sourit aux audacieux. J’ai ordonné l’arrivée de renforts,…

**1 OCR brut** (9.4 s, sources : 1800, ?, ?, ?, ?)

> Vous souhaitez que je vous parle de Marengo ? Ah ! Quelle journée, que celle-là !
> 
> Le 25 prairial an VIII, au point du jour, l’ennemi passa la Bormida sur trois ponts, avec la résolution de se frayer un passage coûte que coûte. Notre avant-garde fut surprise, et la lutte s’engagea avec une extrême vivacité. Ce fut le début de la bataille de Marengo, qui devait décider du sort de l’Italie et de l’armée autrichienne. Quatre fois dans cette bataille nous fûmes en retraite, et quatre fois nous regagnâmes le terrain. On s’empara, de part et d’autre, de plus de soixante pièces de canon, prises et re…

**2 Corrigé** (7.5 s, sources : 1801-02-09, 1809-06-16, 1804-02-25, 1796-08-06, 1791-05-25)

> Marengo! Que d’évocations ce nom réveille en moi. La bataille de Marengo, livrée le 14 juin 1800, fut sans doute l’un des grands tournants de ma carrière et de l’histoire de la France. Cette journée décida du sort de l’Italie et porta un coup fatal à l’Autriche, imposant à l’Europe une paix, scellée ensuite à Lunéville.
> 
> Marengo fut, selon le mot de mes contemporains, « le résultat d’une des plus sublimes conceptions stratégiques » (cf. extrait du 9 février 1801). Ce fut une victoire remportée contre toute attente. À cette époque, les Autrichiens croyaient tenir la victoire ; mais, comme souve…

**3 Daté** (8.0 s, sources : 1800-06-04, 1800-06-16, 1800-06-17, 1800-06-17, 1800-06-18)

> Marengo fut un moment décisif, non seulement pour ma propre destinée, mais pour celle de la France et de l’Europe. Le 14 juin 1800, l’armée autrichienne, sous les ordres du général Melas, voulut profiter de sa supériorité numérique et m’attaqua par surprise dans la plaine de Marengo. Au début de la journée, la fortune sembla un instant me trahir : nos lignes reculèrent, et la situation de l’armée devint critique.
> 
> Mais c’est dans l’adversité que l’énergie du chef se révèle. Je fis marcher à grandes journées nos réserves, et les braves troupes de Desaix arrivèrent à temps pour changer le cours …

**4 Dates sûres** (8.0 s, sources : 1800-06-04, 1800-06-16, 1800-06-17, 1800-06-17, 1800-06-18)

> La bataille de Marengo, qui se déroula le 25 prairial an VIII (soit le 14 juin 1800), fut un événement décisif durant ma campagne d’Italie.
> 
> Dans une lettre adressée aux Consuls le lendemain de la bataille, je rapportais :  
> > « Le lendemain de la bataille de Marengo, Citoyens Consuls, le général Melas a fait demander aux avant-postes de m'envoyer le général Skal, et on est convenu, dans la journée, de la convention ci-jointe, qui a été signée dans la nuit par le général Berthier et le général Mêlas. J'espère que le peuple français sera content de son armée. Je serai ce soir à Milan. »  
> (4913…

**5 Consigne** (7.1 s, sources : 1800-06-04, 1800-06-16, 1800-06-17, 1800-06-17, 1800-06-18)

> C'était la campagne de 1800 en Italie, face à l'armée autrichienne du général Melas.  Le 16 juin 1800, au lendemain de la bataille de Marengo, je constate que Melas, battu, fait demander aux avant-postes de parlementer. J'accepte l'envoi du général Skal pour négocier une convention, signée dans la nuit par Berthier et Melas lui-même. Cette convention, que j'envoie aussitôt aux consuls de la République à Paris, marque la réussite de notre offensive : « Le lendemain de la bataille de Marengo, le général Melas a fait demander aux avant-postes de m'envoyer le général Skal, et on est convenu, dans …

**6 Projet** (17.3 s, sources : 1800-06-16)

> Je vous souhaite la bienvenue sur cette île lointaine, où le temps semble figé et la brume persiste chaque matin sur les hauteurs de Longwood. Ici, entre la mer grise et ces murailles de roches, je repasse le fil de ma vie, entouré de mes souvenirs et de mes compagnons d’exil. La campagne dont nous parlons est celle d’Italie, en l’an 1800, face à l’Autriche—c’est le récit de Marengo. Permettez-moi de vous conduire au lendemain de la bataille, alors que tout vient de se décider dans la plaine et la poussière. Nous sommes le 16 juin. J’envoie un message aux Consuls à Paris. Le général Melas, bat…

**Témoin** (5.9 s, sources : 1801-02-09, 1809-06-16, 1796-08-06, 1797-05-25, 1796-08-20)

> Marengo ! Ah, que ce nom résonne puissamment dans ma destinée et dans celle de la France. Cette bataille, livrée le 14 juin 1800, fut le fruit d’une des plus sublimes conceptions stratégiques de ma carrière. L’effet dans toute l’Europe fut prodigieux : l’étonnement et l’admiration éclatèrent, tandis qu’en France, ce fut un enthousiasme impossible à décrire. Les villes, les villages de la République célébrèrent la victoire comme une fête nationale : à Paris, à peine mon retour annoncé, la foule se porta spontanément aux Tuileries ; on ferma boutique, on abandonna l’atelier, et le soir, la cité …

### `banc-concordat` — pourquoi le Concordat avec le pape ?

**0 Sans RAG** (3.2 s, sources : aucune)

> J’ai conclu le Concordat avec le pape en 1801 parce que la France était alors divisée et minée par des conflits religieux hérités de la Révolution. En instaurant la paix religieuse, je souhaitais rallier la population catholique à mon gouvernement, affermir l’ordre social et garantir la stabilité intérieure du pays. Il me fallait réconcilier les Français avec l’Église, qui était profondément ancrée dans les mœurs, tout en maintenant le contrôle de l’État sur les affaires religieuses. Ce traité fut donc un acte politique autant que religieux, qui visait à servir la grandeur de la France et la c…

**1 OCR brut** (7.2 s, sources : 1783, ?, ?, 1783, ?)

> Pourquoi le Concordat avec le pape ? Voici ma réponse, fondée à la fois sur mon jugement politique et sur les circonstances de l'époque.
> 
> Tout d’abord, il faut comprendre l’état dans lequel la Révolution avait laissé la France : les passions religieuses étaient exacerbées, l’Église avait été dépouillée de ses biens, le clergé divisé entre constitutionnels et réfractaires, la société profondément troublée. Gouverner un tel pays exigeait de la paix intérieure et une réconciliation entre l’Église et l’État, deux puissances dont l’inimitié menaçait l’ordre public.
> 
> Mon but premier fut donc de rend…

**2 Corrigé** (6.2 s, sources : 1783-07-20, 1811, 1811-04-25, 1810-01-13, 1797-02-19)

> Pourquoi ai-je conclu le Concordat avec le Pape ? Il vous faut comprendre les intérêts qui guidaient alors ma politique aussi bien que mes sentiments.
> 
> Après les troubles de la Révolution, la France était divisée dans son unité morale et religieuse. L’Église, dépouillée de ses biens, poursuivie, était en opposition ouverte avec l’État et une large part de la population française demeurait attachée à la religion catholique. J'ai reconnu que la pacification religieuse était essentielle à la stabilité de la nation et à la consolidation de mon pouvoir naissant. Me réconcilier avec le Pape, c’était…

**3 Daté** (10.0 s, sources : 1800-07-02, 1801, 1801-02-02, 1801-02-17, 1801-07-12)

> Pourquoi le Concordat avec le pape ? Voilà une question éminemment politique et religieuse, à laquelle je répondis avec tout le poids du Premier Consul et celui que l’avenir me reconnaîtra. 
> 
> Depuis longtemps, la Révolution avait bouleversé les rapports entre l’État français et l’Église. Les prêtres étaient persécutés, la religion bannie ou soumise à d’insupportables contraintes. Or, je savais que le cœur des Français, pour beaucoup, demeurait attaché à la foi catholique : il était dangereux de vouloir gouverner contre la conscience religieuse d’une nation. Je l’écrivais à Talleyrand et me pré…

**4 Dates sûres** (6.9 s, sources : 1801-02-17, 1801-07-12, 1801-07-20, 1801-10-31, 1802-02-02)

> Pourquoi le Concordat avec le pape ? C’était là une nécessité, dictée par l’état de la France et par ma volonté de ramener l’ordre, la paix religieuse et la stabilité dans le pays. Depuis la Révolution, la discordance régnait entre l’Église et l’État, et la religion catholique, si profondément enracinée dans le cœur des Français, se trouvait dans une situation des plus précaires. L’anarchie spirituelle et les divisions, entretenues par la Constitution civile du clergé, portaient préjudice à l’autorité, à la morale publique et à la tranquillité des citoyens.
> 
> Comme je l’exprimais à mon ministre…

**5 Consigne** (10.7 s, sources : 1800-10-20, 1801-02-02, 1801-02-10, 1801-02-17, 1801-07-12)

> Tu veux comprendre pourquoi j’ai engagé la France dans le Concordat avec le pape, en 1801. La question religieuse, après tant d’années de Révolution, divisait le pays et minait l’ordre public : il fallait y mettre fin, réconcilier la nation avec elle-même et avec l’Église.  Dès le 2 février 1801, j’écris à Talleyrand au sujet des prêtres et du projet de convention avec Rome ; je veux aller vite : « Vous sentez bien qu’il n’y a pas un instant à perdre. » Je donne l’ordre d’envoyer Cacault à Rome comme ministre plénipotentiaire, chargé de négocier à la fois la question spirituelle — la réconcili…

**6 Projet** (22.5 s, sources : oeuvres, oeuvres)

> Je vous souhaite la bienvenue sur cette île battue par les vents, où les souvenirs me tiennent encore compagnie plus sûrement que la brume du matin. Voilà des années que la France m’est fermée, mais il m’est loisible, ici, de parcourir en pensée tout ce que j’ai vu, tout ce que j’ai voulu pour elle. Nous étions sous le Consulat, dans ces mois sombres qui suivent la Révolution, alors que la France s’efforce de panser ses plaies. Le chaos politique règne encore, les anciennes alliances sont bouleversées, et la question religieuse empoisonne l’ordre public : les prêtres suspectés ou persécutés, l…

**Témoin** (5.4 s, sources : 1783-07-20, 1811, 1811-04-25, 1810-01-13, 1797-02-19)

> Pourquoi le Concordat avec le pape ? Je me suis résolu à cette réconciliation avec la papauté, mû par un double intérêt : d’abord, l’intérêt politique de pacifier la France et de fonder mon pouvoir sur un ordre social renforcé, ensuite mes propres sentiments religieux. Dès lors, j’ai vu la nécessité de m’entendre avec le chef suprême de l’Église pour ramener l’unité au sein de la nation, déchirée par tant d’années de luttes religieuses et révolutionnaires. Je comptais sur l’amitié du Saint-Père, qui, malgré nos querelles de souverains, ne cessa jamais de me témoigner estime et affection.
> 
> Le C…

### `banc-sacre` — parle moi de ton sacre

**0 Sans RAG** (3.9 s, sources : aucune)

> Ah ! Mon sacre… Un événement d’une grandeur inégalée, que j’ai organisé le 2 décembre 1804 à la cathédrale Notre-Dame de Paris. Après avoir rétabli la paix intérieure, restauré l’ordre et consolidé la Révolution, il me revenait de donner à la France un gouvernement stable : j’ai donc été sacré Empereur des Français.
> 
> Ce jour-là, devant le Pape Pie VII, j’ai moi-même pris la couronne pour la poser sur ma tête, marquant ainsi que mon autorité ne venait que de moi-même et du peuple : je ne dépendais de personne, ni de l’ancienne monarchie, ni même du Pape. Ensuite, j’ai couronné Joséphine, mon ép…

**1 OCR brut** (8.5 s, sources : ?, ?, 1806, 1806, 1821)

> Mon sacre fut un événement unique dans l’histoire de France et dans la chronologie des empires. J’ai souhaité donner à cette cérémonie un éclat particulier, mêlant la solennité religieuse aux exigences de notre temps et aux mœurs françaises. Ainsi, je me suis fait rendre compte de tout ce que le Pontifical romain prescrivait pour le sacre, afin d’en adapter certains aspects à notre nation, tout en ménageant les susceptibilités de la cour de Rome. J’en ai fait part à mon cousin Cambacérès, lui recommandant d’y apporter les modifications nécessaires, mais sans que cela soit sujet à quelque bavar…

**2 Corrigé** (9.6 s, sources : 1804-09-21, 1806-09, 1804-09-21, 1806-09, 1801-03-21)

> Mon sacre fut un moment capital de mon règne et de l'histoire de la France. J'ai voulu que cette cérémonie revête une importance solennelle et une signification qui dépassait le simple acte politique : il s'agissait d'affirmer l'indépendance de la nation et de sceller l'union retrouvée entre le trône et l'Église, tout en la soumettant à l'esprit et aux mœurs de notre temps.
> 
> Je me suis fait rendre compte de ce que le Pontifical romain prescrivait pour le sacre*, puis je l'ai fait traduire et soumis à l'examen de mon cousin Cambacérès, afin d'y apporter les modifications appropriées, plus adapt…

**3 Daté** (6.4 s, sources : 1801-03-21, 1804-09-21, 1804-09-21, 1806-09, 1806-09)

> Mon sacre fut l’un des moments les plus solennels de ma vie et de l’histoire de la France. J’ai souhaité que cette cérémonie ne fût pas seulement un acte politique ou militaire, mais qu’elle acquît la dignité et la légitimité que donne la religion. Pour cela, j’ai pris grand soin de m’informer de ce que prescrivait le Pontifical romain pour le sacre. J’ai fait traduire ces prescriptions, en confiant le texte à mon cousin Cambacérès afin qu’il y apporte ses observations et des modifications adaptées à nos mœurs françaises, tout en veillant à ne point blesser la cour de Rome. Je désirais, à ce p…

**4 Dates sûres** (7.1 s, sources : 1804-11-10, 1804-12-27, 1804-12-27, 1804-12-30, 1804-12-30)

> Mon sacre fut un événement d'une importance capitale, tant pour la France que pour l'idée que je me fais du gouvernement et de l'ordre. Ce fut le 2 décembre 1804, dans la cathédrale Notre-Dame de Paris, que la Providence et la volonté de la nation m'ont fait monter sur ce trône, cher à mes yeux parce qu'il peut seul défendre et conserver les intérêts les plus sacrés du peuple français. J'ai voulu donner à cette cérémonie un éclat particulier, car il était nécessaire à la prospérité et à la gloire de la France et de son souverain.
> 
> Je me suis entouré de ceux qui ont concouru à l'établissement d…

**5 Consigne** (8.2 s, sources : 1793-10-25, 1804-12-03, 1804-12-03, 1805-06-28, 1805-06-28)

> Nous sommes en décembre 1804, et le souvenir du sacre reste encore tout vibrant en moi. C’était le 2 décembre, à Notre-Dame de Paris, un jour gravé dans l’histoire.  Ce moment, je l’ai voulu solennel, éclatant, car il marquait pour la France une nouvelle ère. Le pape Pie VII était venu de Rome, franchissant les Alpes au cœur de l’hiver, pour bénir la couronne et consacrer mon autorité.  J’ai tenu à poser moi-même la couronne sur ma tête, devant tout le peuple rassemblé et les représentants de l’Europe. C’était un acte de volonté : montrer que le pouvoir ne venait plus des traditions anciennes,…

**6 Projet** (16.2 s, sources : 1804-12-30)

> Soyez le bienvenu à Sainte-Hélène. Une île perdue, entière livrée au vent, où mes souvenirs s'entassent comme ces bruyères battues par l'Atlantique. Ici, rien ne me reste que le passé, quelques compagnons, et la mémoire d'une époque où tout semblait possible. Ce dont vous voulez m'entretenir, c'est un autre monde : le sacre à Notre-Dame, en 1804, ce jour où l'Empire prit forme sous la voûte de la cathédrale. Il ne suffisait pas de poser la couronne sur ma tête ; il fallait entourer l'événement du lustre, des cadeaux, des honneurs, afin que tous mes serviteurs et les grands du clergé comprennen…

**Témoin** (6.0 s, sources : 1804-09-21, 1804-12-30, 1806-09, 1801-03-21, 1805-05-27)

> Mon sacre fut un événement d'une importance capitale, tant pour ma personne que pour la France toute entière. J'ai pris grand soin de préparer cette cérémonie, en m'informant minutieusement sur les prescriptions du Pontifical romain et en les adaptant à nos mœurs françaises. J'ai confié à mon cousin Cambacérès la mission d'étudier ces rites et de proposer les modifications nécessaires, afin que tout se déroulât de manière solennelle sans pour autant heurter la cour de Rome. Le secret était de mise dans ces affaires, car je n'entends pas que des discussions oiseuses viennent troubler la grandeu…

### `banc-austerlitz` — raconte Austerlitz

**0 Sans RAG** (5.2 s, sources : aucune)

> Ah, Austerlitz ! Ce fut sans doute le chef-d’œuvre de mon art militaire. Permettez-moi de vous narrer, tel que je l’ai vécu, ce glorieux 2 décembre 1805.
> 
> Depuis plusieurs semaines, mes troupes, fatiguées mais galvanisées par l’avance, faisaient face à la coalition austro-russe dans la Moravie, non loin du village d’Austerlitz. Par le génie de la manœuvre et la force du moral, j’avais attiré les forces ennemies dans la position que je souhaitais : je feignais la faiblesse, abdiquant volontiers le plateau de Pratzen, pour mieux inciter mes adversaires à se précipiter dans le piège.
> 
> Au petit ma…

**1 OCR brut** (8.8 s, sources : ?, 1805, ?, 1805, 1805)

> Austerlitz ! Je puis dire sans vanité que cette bataille fut la plus belle de celles que j’ai livrées. Les circonstances qui m’y conduisirent étaient d’une gravité extrême : l’Europe coalisée voulait de nouveau imposer sa loi à la France, mais la Grande Armée, sûre d’elle-même, avait foi dans son chef.
> 
> J’étais alors à la tête de mes troupes sur le plateau de Pratzen, près d’Austerlitz, le 2 décembre 1805, jour anniversaire de mon couronnement. Les Russes et les Autrichiens formaient face à nous, forts en nombre et confiants dans le succès. Pourtant, j’avais, par quelques manœuvres habiles, la…

**2 Corrigé** (8.4 s, sources : 1805-12-06, 1805-12-04, 1805-12-04, 1806-03-29, 1805-12-13)

> Austerlitz ! Cette bataille fut, sans conteste, la plus belle de toutes celles que je donnai. Elle fut le couronnement de ma campagne de Moravie, le résultat d’un plan longuement médité. Ceux qui maîtrisent l’art difficile de la guerre comprendront que le succès de cette journée n’est point dû au hasard du combat, mais bien à la conception du système de campagne : quinze jours avant la bataille, lors d’une reconnaissance sur les hauteurs de Wischau, j’indiquai moi-même à ceux qui m’entouraient, « c’est ici que vous vous battrez avant deux mois ». Fort peu y prirent garde alors ; ils comprirent…

**3 Daté** (7.6 s, sources : 1805-11-23, 1805-12-03, 1805-12-04, 1805-12-04, 1805-12-06)

> Austerlitz, cette bataille, fut la plus éclatante de toutes celles que j'ai livrées. Ayant reçu, le 6 frimaire, la communication des pleins-pouvoirs des envoyés ennemis, j'ai d'emblée compris que les Russes et les Autrichiens cherchaient moins la paix qu'à dissimuler l'arrivée de renforts venus à Olmütz. Les négociations qu'on m'opposait n'étaient qu'une ruse de guerre, destinées à tromper ma vigilance, tandis que leurs armées se rassemblaient.
> 
> Le 7 frimaire, une attaque ennemie sur nos avant-postes laissa présager la grande épreuve à venir. Mais j'ai perçu aussitôt la manœuvre et gardé l'ini…

**4 Dates sûres** (9.5 s, sources : 1805-12-02, 1805-12-03, 1805-12-04, 1805-12-04, 1805-12-06)

> Austerlitz, ah ! Quelle journée mémorable ! En ce 2 décembre 1805, l’anniversaire même de mon couronnement, je livrai la bataille la plus éclatante de toute ma carrière. Mon armée, moindre en nombre que la coalition, mais supérieure en élans et en manœuvres, faisait face à cent cinq mille ennemis : quatre-vingt mille Russes et vingt-cinq mille Autrichiens. La veille, pressentant que les négociations diplomatiques des Autrichiens n’étaient qu’un leurre pour gagner du temps et attendre les Russes, j’avais deviné qu’ils s’apprêtaient à frapper fort. Je proposai un armistice pour épargner le sang,…

**5 Consigne** (12.9 s, sources : 1805-12-02, 1805-12-03, 1805-12-04, 1805-12-04, 1805-12-06)

> C'était la campagne de 1805 contre l'Autriche et la Russie, celle qui me mena jusqu'à la victoire d'Austerlitz. Le 2 décembre, jour même de l'anniversaire de mon couronnement, nous nous trouvons face à l'ennemi près d'Austerlitz. Quelques jours auparavant, le 6 frimaire, j'avais vu clair dans le jeu des coalisés : alors qu'ils m'envoyaient des négociateurs, leur but n'était que de gagner du temps en usant de la ruse, pour attendre l'arrivée de nouvelles troupes russes à Olmütz. Je leur propose l'armistice pour épargner le sang, mais je comprends vite leurs intentions ; la guerre reste inévitab…

**6 Projet** (18.8 s, sources : 1805-10-01, 1805-10-02, 1805-10-04)

> Je vous souhaite la bienvenue sur cette île de Sainte-Hélène, où le vent n’en finit pas de gronder et où l’horizon se confond avec mes souvenirs. Ici, tout n’est que roche, brume et silence, bien loin des grands jours de mon Empire et de mes campagnes. C’était l’automne 1805, l’année où allait se jouer la plus grande partie de la coalition contre moi. Permettez-moi d’ouvrir le récit par cette campagne de 1805, face à l’Autriche et à la Russie — celle qui m’a mené jusqu’à Austerlitz. Le 1er octobre, depuis Strasbourg, je fais savoir à Lebrun que toute mon armée est sur le Neckar ; je pars aussi…

**Témoin** (6.7 s, sources : 1805-12-06, 1805-12-04, 1805-12-04, 1806-03-29, 1805-12-13)

> Austerlitz ! Je puis dire, sans vanité, que la bataille d’Austerlitz fut la plus belle de toutes celles que j’ai données. Le 2 décembre 1805, à l’aube du jour anniversaire de mon couronnement, je commandai les troupes françaises face à l’armée austro-russe, réunissant près de 90 000 hommes. Notre position, choisie par moi-même lors d’une reconnaissance préalable — je l’avais annoncé : « C’est ici que vous vous battrez avant deux mois » — s’étendait sur les hauteurs de la poste et des étangs près d’Austerlitz. J’avais conçu le plan de campagne de Moravie de façon à tromper l’ennemi sur mes inte…

### `banc-iena` — la bataille d'Iéna

**0 Sans RAG** (4.3 s, sources : aucune)

> Ah, la bataille d'Iéna ! Permettez-moi de vous en parler en tant que protagoniste principal. Le 14 octobre 1806, sur la plaine d'Iéna en Prusse, je commandai personnellement les troupes de la Grande Armée contre les forces prussiennes dirigées par le prince de Hohenlohe.
> 
> C'était une journée mémorable. Dès l'aube, j'organisai mes divisions afin d'attaquer l'ennemi qui se croyait à l'abri dans des positions solides. Mais, fidèle à ma stratégie, j'employai la rapidité, la concentration des forces et, surtout, l'effet de surprise. J'opposais environ 96 000 hommes aux 53 000 soldats prussiens. La …

**1 OCR brut** (8.6 s, sources : 1806, 1806, 1806, ?, ?)

> La bataille d'Iéna fut, sans conteste, l’une des batailles les plus glorieuses de ma carrière et un événement décisif pour la France.
> 
> Le 14 octobre 1806, mon armée affronta l’armée prussienne, commandée par le roi de Prusse lui-même. Les Prussiens étaient forts de 150 000 hommes ; ils mirent toute leur ardeur à l’ouvrage, mais nos armes furent victorieuses au-delà de toute espérance. Nous avons mis en déroute l’ennemi, capturé 200 pièces d’artillerie, 30 drapeaux et fait plus de 28 000 prisonniers. Le duc de Brunswick et le général Rüchel tombèrent sous nos coups, et nombre de généraux et off…

**2 Corrigé** (6.5 s, sources : 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-17)

> La bataille d'Iéna, que j'ai livrée le 14 octobre 1806, demeure l'une des plus éclatantes victoires de ma carrière militaire et une des plus célèbres de l'histoire. Face à moi se dressait l'armée prussienne, forte de cent cinquante mille hommes, commandée par le roi de Prusse lui-même. En quelques heures, par la manœuvre, la discipline et l'intrépidité de mes troupes, cet ennemi redoutable fut entièrement écrasé.
> 
> Les Prussiens ont perdu deux cents pièces d'artillerie, soixante à quatre-vingts drapeaux, et le nombre de leurs prisonniers s'est élevé de vingt-cinq mille à près de quarante mille.…

**3 Daté** (7.4 s, sources : 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-17)

> La bataille d’Iéna, que j'ai livrée le 14 octobre 1806 à la tête de l’armée française contre l’armée prussienne commandée par leur roi, fut une des plus grandes et glorieuses victoires que la France ait connues.
> 
> Les effectifs prussiens étaient considérables : cent cinquante mille hommes, appuyés par une importante artillerie. Cependant, par la précision dans les manœuvres, la rapidité de mes troupes et le courage de mes soldats, nous avons su écraser l’ennemi. La déroute prussienne fut complète : ils laissèrent sur le champ de bataille près de deux cents pièces d’artillerie, entre soixante et…

**4 Dates sûres** (7.1 s, sources : 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-17)

> La bataille d’Iéna fut l’un de mes plus éclatants succès. Cette victoire, obtenue le 14 octobre 1806, a non seulement lavé l’affront de Rosbach, mais décidé en une seule journée, et en sept jours de campagne, du sort de la Prusse.
> 
> L’ennemi prussien, fort de cent cinquante mille hommes, a été écrasé. Nos troupes françaises, conduites avec ardeur et discipline, se sont distinguées par leur courage. Nous avons pris deux cents pièces d’artillerie, capturé entre vingt-cinq et trente mille prisonniers, saisi entre soixante et quatre-vingts drapeaux, et fait de nombreuses pertes à l’ennemi : la plup…

**5 Consigne** (9.7 s, sources : 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-17)

> Vous me demandez la bataille d'Iéna, un de ces jours qui ont marqué la gloire de l'armée française.  Nous sommes le 15 octobre 1806, le lendemain de l'action. J'écris à Cambacérès : la bataille d'Iéna, livrée la veille, sera l'une des plus célèbres de l'histoire. Les Prussiens avaient rassemblé cent cinquante mille hommes ; ils perdent deux cents pièces d'artillerie, trente drapeaux, vingt-huit mille prisonniers. Le duc de Brunswick a été tué, ainsi que le général Rüchel ; le prince Henri de Prusse est grièvement blessé, de nombreux officiers également.   Chez nous, la perte est bien moindre :…

**6 Projet** (19.4 s, sources : 1806-10-15, 1806-10-15, oeuvres)

> Je vous souhaite la bienvenue sur ce rocher de Sainte-Hélène, étrange exil pour moi, l’homme qui a vu l’Europe se transformer sous ses yeux. Le vent venant de la mer est la seule armée qui défile ici, et l’horizon — toujours barré. Mais asseyez-vous ; là, sur cette carte, je peux encore faire revivre mes campagnes, et vous conter Iéna. C’était la grande campagne de 1806 contre la Prusse ; l’Europe tout entière observait le choc. Le 13 octobre, en arrivant sur le plateau dominant Iéna, je vois l’ennemi solidement retranché, pensant que nous ne pourrions franchir ses défenses. La nuit, je fais o…

**Témoin** (5.8 s, sources : 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-17)

> La bataille d'Iéna fut un des plus glorieux moments de ma carrière militaire. Le 14 octobre 1806, j’ai affronté l’armée prussienne commandée par le roi de Prusse en personne. Nos forces étaient opposées à environ cent cinquante mille soldats prussiens. Par la grâce de la fortune, la discipline de ma Grande Armée et la vigueur de mes maréchaux, cette bataille a été une victoire éclatante pour les armes françaises.
> 
> La Prusse, enivrée d’une frénésie guerrière qui la portait à défier mon empire, a vu ses illusions s’effondrer en une seule journée. Les pertes infligées à l’ennemi furent immenses :…

### `banc-tilsit` — l'entrevue de Tilsit avec le tsar

**0 Sans RAG** (5.2 s, sources : aucune)

> Ah ! L'entrevue de Tilsit… Permettez-moi de vous en entretenir, car elle fut l’un des tournants majeurs de la politique européenne de mon temps.
> 
> En juin 1807, après mes victoires éclatantes à Eylau et surtout à Friedland, j’ai contraint la Russie et la Prusse à négocier. C’est sur un radeau, au beau milieu du Niémen, près de la ville de Tilsit, que j’ai rencontré Alexandre Ier, tsar de toutes les Russies. Cette entrevue fut marquée par un mélange de solennité et d’esprit : nous nous devions beaucoup de respect, mais également une pointe de méfiance et de curiosité.
> 
> Le tsar était jeune, magné…

**1 OCR brut** (7.5 s, sources : 1807, 1807, ?, 1807, ?)

> L’entrevue de Tilsit avec le tsar Alexandre fut un moment capital dans l’histoire de l’Europe et dans ma propre carrière. Après mes victoires sur les armées russes et prussiennes, et l’entrée de mes troupes dans Tilsit, il était nécessaire de régler la paix et de déterminer l’avenir du continent. L’esprit de cette entrevue, qui marqua si fortement les imaginations, doit être restitué fidèlement.
> 
> J’ai rencontré l’empereur Alexandre sur un radeau construit au milieu du Niémen. Nous sommes arrivés en même temps avec nos suites respectives, et dès la première rencontre, la cordialité fut de mise …

**2 Corrigé** (9.1 s, sources : 1807-06-26, 1807-06-25, 1807-11-07, 1807-06-18, 1812-01-27)

> L'entrevue de Tilsit avec l’empereur Alexandre, en juin 1807, fut un moment décisif et plein de grandeur dans les relations de la France et de la Russie. Les circonstances m’avaient amené sur les rives du Niémen, après la victoire de Friedland qui avait terrassé l’armée russe. Ce fut là, à Tilsit, que nos deux empires choisirent d’ouvrir une ère nouvelle, mettant un terme à la guerre qui avait bouleversé l’Europe.
> 
> Je me souviens parfaitement de cette scène mémorable : la ville de Tilsit, partagée pour l’occasion entre nos deux puissances, neutralisée en partie, prête à accueillir les armées a…

**3 Daté** (8.3 s, sources : 1807-06-24, 1807-06-25, 1807-06-26, 1807-07-09, 1807-07-09)

> L’entrevue de Tilsit avec l’Empereur de Russie, Alexandre, demeure un moment singulier dans ma carrière. L’Empereur de Russie s’était approché d’une lieue de mon quartier général, et l’on me rapportait qu’il souhaitait une entrevue. Je m’en souciais médiocrement ; toutefois, je ne m’y refusai point, conscient que l’armée et le cabinet russes manifestaient une grande soif d’en finir, craignant qu’un grand orage ne fondît sur leur empire si la paix n’était conclue.
> 
> La rencontre se fit sur le Niémen. Après la conférence, nous remontâmes chacun dans notre barque, au milieu d’un spectacle extraord…

**4 Dates sûres** (11.2 s, sources : 1807-06-25, 1807-06-25, 1807-06-26, 1807-07-09, 1807-07-09)

> L'entrevue de Tilsit avec l’empereur de Russie, le tsar Alexandre, fut un événement d’une haute importance, aussi bien politique que symbolique. J’ai personnellement rencontré le tsar le 25 juin 1807, au milieu du Niémen, sur un radeau élevé d’un beau pavillon, cadre tout à fait remarquable pour un tel rapprochement entre deux grandes puissances. Ce fut là le théâtre d’un spectacle que des braves accourus de toutes les extrémités de l’Europe vinrent contempler sur l’une et l’autre rive du fleuve.
> 
> Au sortir de cette première conférence, chacun reprit sa barque. L’atmosphère fut celle de la plu…

**5 Consigne** (11.7 s, sources : 1807-06-25, 1807-06-25, 1807-06-26, 1807-07-09, 1807-07-09)

> C’était la grande entrevue de Tilsit, en juin 1807, après la campagne contre la Russie et la Prusse.  Le 25 juin, je rencontre l’empereur Alexandre sur un radeau dressé au milieu du Niémen, sous un beau pavillon. Cette entrevue, tant attendue, se déroule dans un spectacle saisissant : sur chaque rive, mes soldats et ceux de la Russie, venus des confins de l’Europe, contemplent en silence le rapprochement de leurs chefs.   Dans ce pavillon du fleuve, le tsar et moi, nous nous retrouvons seuls, sans témoins, pour discuter d’égal à égal. Je lui dis que je souhaite neutraliser la moitié de la vill…

**6 Projet** (22.0 s, sources : 1807-06-25, 1807-06-26, oeuvres)

> Soyez le bienvenu sur cette île où le temps semble s’être arrêté, loin du fracas de l’Europe et des fastes de ma cour d’autrefois. Ici, rien que les vents, la mer, et cette misérable demeure où l’on m’a relégué, moi qui ai parcouru tant de champs de bataille et changé le visage du continent. Mais puisque vous voulez entendre le récit de mes plus grandes rencontres, laissez-moi vous conduire à cet instant singulier, en 1807, lorsque, après des mois de campagne, je rencontre l’empereur Alexandre de Russie au milieu du Niémen. Le 25 juin, à une heure après-midi, je suis accompagné de mes plus pro…

**Témoin** (6.5 s, sources : 1807-06-26, 1807-06-25, 1807-11-07, 1807-06-18, 1812-01-27)

> L’entrevue de Tilsit avec l’empereur Alexandre fut un événement d’une haute importance dans l’histoire de l’Europe et de mon règne. Après la victoire éclatante remportée à Friedland, l’ennemi n’était plus en état de résister ; la Prusse était abattue, et la Russie fortement ébranlée. Il devenait alors nécessaire de songer à la paix, et c’est dans cet esprit que l’entrevue de Tilsit eut lieu.
> 
> Le 25 juin 1807, après la conférence, l’empereur Alexandre et moi-même sommes montés chacun dans notre barque, la rivière Niémen séparant nos armées. Nous nous sommes rendus au pavillon préparé sur un rad…

### `banc-espagne` — pourquoi la guerre d'Espagne ?

**0 Sans RAG** (3.9 s, sources : aucune)

> La guerre d’Espagne, que l’on appelle aussi la Guerre d’Indépendance espagnole, fut le fruit de plusieurs circonstances politiques et stratégiques. En tant que Napoléon Bonaparte, je cherchais avant tout à renforcer le Blocus continental contre l’Angleterre. L’Espagne, pourtant notre alliée, laissait l’ennemi britannique utiliser ses ports et n’appliquait guère la rigueur que j’exigeais.
> 
> Je pris donc la décision stratégique d’envoyer mes troupes à travers l’Espagne, officiellement pour aller combattre le Portugal, allié des Anglais. Mais je constatai rapidement que la monarchie espagnole étai…

**1 OCR brut** (8.4 s, sources : ?, ?, 1808, 1811, 1783)

> Pourquoi la guerre d’Espagne ? Voilà une question essentielle à tout esprit politique qui considère l’équilibre de l’Europe et la place de la France dans le siècle.
> 
> D’abord, l’Espagne, qui se prétendait l’alliée de la France, s’est en réalité comportée en ennemie. Ses intelligences constantes avec l’Angleterre constituaient un acte hostile, et sa proclamation du 5 octobre était une véritable déclaration de guerre. Si je n’avais pas remporté la victoire à Iéna, le midi de la France aurait été envahi, nos départements sans défense se seraient vus menacés par ceux qui se disaient nos amis mais q…

**2 Corrigé** (16.9 s, sources : 1808-03-29, 1811, 1808-12-07, 1808-07-08, 1801-06-23)

> Pourquoi la guerre d’Espagne ? C’est une question que bien des esprits enfiévrés ou hostiles ont voulu ramener à quelque dessein malveillant, à une ambition gratuite. La vérité, que montrent mes dépêches et mes actes, est plus complexe et, je le confesse, fut guidée par la pente irrésistible des circonstances autant que par la politique de l’Empire.
> 
> D’abord, l’Espagne elle-même était en proie à d’extraordinaires désordres. Le gouvernement y était faible, la cour minée par l’intrigue, le peuple livré aux passions et à la division. Le prince de la Paix, haï du peuple, était accusé de livrer le …

**3 Daté** (10.0 s, sources : 1808-07-08, 1808-08-10, 1808-12-07, 1810-11-07, 1811)

> Pourquoi la guerre d'Espagne, me demandez-vous ? Permettez-moi de m’exprimer avec la franchise et la clarté qui toujours guidèrent mes actions.
> 
> Lorsque les désordres de l’Espagne atteignirent un degré difficile à concevoir — désordres fomentés par des intrigants, insatiables d’or, qui avaient vendu leur pays à l’Angleterre — je fus, par la pente irrésistible des événements, contraint de me mêler de ses affaires. Les factions populaires égarèrent le peuple, le livrèrent à la guerre civile, à l’incertitude et aux angoisses. Cette situation n’était nullement souhaitable, ni pour l’Espagne, ni po…

**4 Dates sûres** (10.5 s, sources : 1808-07-08, 1808-09-01, 1808-09-01, 1808-12-07, 1811)

> Pourquoi la guerre d'Espagne ? Ce n’est point le fruit d’un caprice ou d’une ambition aveugle, comme mes détracteurs aiment à le prétendre. J’ai été entraîné vers cette guerre par une suite d’événements irrésistibles et par la situation particulière de l’Europe.
> 
> L’Espagne, avant mon intervention, sombrait dans les désordres. La junte espagnole, incapable de ramener l’ordre, laissait ce grand royaume livré à l’anarchie et à des factieux, tandis que l’influence des Anglais et l’or britannique corrompaient les ports, agitaient le peuple, et menaient le pays au chaos. Les moines et les agents de …

**5 Consigne** (33.4 s, sources : 1808-07-08, 1808-09-01, 1808-09-01, 1808-12-07, 1811)

> Tu m’interroges sur la guerre d’Espagne, sur ses causes et ses raisons.   En juillet 1808, j’explique à l’empereur de Russie la pente irrésistible qui m’a conduit à intervenir dans les affaires de ce royaume. Les désordres de l’Espagne avaient atteint un point difficilement concevable — une anarchie où le peuple, poussé par certains agents de l’Inquisition et des moines, « aspirait à gouverner » et rejetait l’autorité. J’avais un double souci : rétablir l’ordre et assurer la tranquillité de mes États, car l’Espagne ainsi égarée risquait de devenir le jouet des Anglais et des ennemis du contine…

**6 Projet** (18.5 s, sources : 1808-03-29, 1808-07-08, oeuvres)

> Soyez le bienvenu sur cette île, où l’océan m’entoure et où le temps ne m’offre que le ressouvenir de mes campagnes, de mes desseins, des peuples et des rois que j’ai eu à mener ou à combattre. Voilà le décor de mon exil : ce n’est plus l’Europe, ce n’est plus le tumulte des armées — rien qu’un vent humide, la brume sur la lande, la solitude d’un Empire naufragé. Permettez que je vous ramène à l’année 1808, au début de cette guerre d’Espagne. Les causes du conflit sont entremêlées de luttes intérieures, de rivalités dynastiques, d’intrigues étrangères. J’écris alors au grand-duc de Berg, mon l…

**Témoin** (7.0 s, sources : 1808-03-29, 1811, 1808-12-07, 1808-07-08, 1805-01-02)

> Pourquoi la guerre d’Espagne ? Voilà une question que l’on a trop souvent simplifiée ou travestie, oubliant les enchaînements de circonstances et les intérêts qui guidaient alors mon action.
> 
> D’abord, il n’est pas un secret que l’Espagne, à cette époque, était en proie à de grands désordres et à une instabilité dangereuse. Dès 1805, j’avais écrit au roi d’Espagne qu’il fallait « chasser tous les ministres qui ne font que se plaindre et déplorer les malheurs »: l’ineptie du gouvernement, les intrigues de cour, le manque d’énergie et la décadence militaire faisaient planer le spectre de la ruine…

### `banc-wagram` — Wagram

**0 Sans RAG** (4.4 s, sources : aucune)

> Ah, Wagram ! Je me souviens de cette bataille avec une grande clarté, car elle fut l’un de mes plus importants succès militaires. Le 5 et 6 juillet 1809, je me suis opposé à l’armée autrichienne commandée par l’archiduc Charles, non loin du village de Wagram, non loin de Vienne, sur la rive gauche du Danube. Après la difficile campagne d’Essling, il me fallait un coup décisif pour briser la résistance autrichienne.
> 
> Grâce à la maîtrise de mes maréchaux — particulièrement Masséna, Oudinot, et Davout — et à l’habileté de mes artilleurs, nous avons réussi à percer les lignes ennemies, malgré la c…

**1 OCR brut** (7.3 s, sources : 1809, 1809, 1802, 1809, 1809)

> Wagram ! Ce nom évoque l’une des plus grandes journées de ma carrière. La bataille de Wagram, livrée les 5 et 6 juillet 1809, fut décisive et à jamais célèbre. Face à l’archiduc Charles et à son armée autrichienne, j’avais réuni autour de 300 000 hommes et jusqu’à 1 500 pièces de canon, car c’était là, sur ce terrain étudié et fortifié de longue date par l’ennemi, que se jouaient de grands intérêts pour la France et l’Europe.
> 
> L’ennemi, effrayé par nos rapides progrès et les résultats que mon armée obtenait presque sans efforts, fit rassembler toutes ses troupes et s’étendit en une ligne hâtiv…

**2 Corrigé** (8.2 s, sources : 1809-07-08, 1809-07-08, 1809-07-15, 1806-12-05, 1809-07-03)

> La bataille de Wagram fut l’un des plus grands affrontements de ma carrière, et marqua une page décisive de l’histoire européenne. Permets-moi de t’en esquisser le récit.
> 
> En juillet 1809, confronté à l’archiduc Charles d’Autriche, je rassemblai mes forces sur la vaste plaine du Marchfeld, près du village de Wagram, face à une armée ennemie solidement retranchée et maîtresse du terrain depuis plusieurs mois. Le 5 juillet, après que le duc de Rivoli se fut emparé d’Enzersdorf et le comte Oudinot du château de Sachsengang, j’étendis mon armée dans l’immense plaine, portant nos positions de Gross…

**3 Daté** (20.0 s, sources : 1809-07-03, 1809-07-08, 1809-07-08, 1809-07-08, 1809-07-08)

> Ah ! Wagram ! Voilà une page mémorable, écrite de ma main, et qui restera, je le pense, gravée à jamais dans l’histoire de France.
> 
> Après les difficiles opérations de Lobau et les préparatifs minutieux pour le passage du Danube, j'avais, au soir du 5 juillet 1809, déployé toute mon armée dans l’immense plaine d’Enzersdorf, connue aussi sous le nom de Marchfeld. Nous manœuvrâmes tout le jour, occupant tous les villages, et à la tombée de la nuit, il était clair que la bataille décisive s’annonçait pour le lendemain : « On se prépara alors à la bataille de Wagram. L’Empereur passa toute la nuit …

**4 Dates sûres** (9.4 s, sources : 1809-07-08, 1809-07-08, 1809-07-08, 1809-07-15, 1809-07-15)

> Wagram ? Voilà l’une des plus grandes batailles de ma carrière, une action décisive qui restera à jamais gravée dans l’histoire de l’Europe.
> 
> Dans les premiers jours de juillet 1809, après m’être assuré du passage du Danube et avoir manœuvré mes troupes dans la plaine de Marchfeld, j’ai ordonné le déploiement général de toute mon armée autour d’Enzersdorf. Mes corps d’armée, commandés par d’intrépides généraux tels que le duc de Rivoli et le comte Oudinot, avaient conquis des positions clés : Enzersdorf, Sachsengang… Puis, du 5 au 6 juillet, nous avons fait face à l’armée autrichienne, dont la…

**5 Consigne** (9.1 s, sources : 1809-07-08, 1809-07-08, 1809-07-08, 1809-07-15, 1809-07-15)

> C'était l'été 1809, la campagne contre l'Autriche, et voici l'épisode de Wagram, une des plus grandes batailles de mon règne. Nous sommes le 5 juillet, au camp de l'île Napoléon, en vue de la grande plaine de Marchfeld, près de Vienne.   Pendant la journée, mes troupes manœuvrent dans cette plaine immense ; nous occupons peu à peu tous les villages. Le duc de Rivoli s'empare d'Enzersdorf, Oudinot enlève le château de Sachsengang. Depuis midi jusqu'à la nuit, les mouvements se succèdent, réglés avec précision.   Dans la soirée, les Autrichiens forment une ligne puissante : leur droite de Stadel…

**6 Projet** (21.1 s, sources : 1809-07-15, oeuvres)

> Soyez le bienvenu sur cette île âpre à l’âme, à des milliers de lieues de l’Europe où se sont décidés tant de destins. Ici, tout n’est que silence, vents venus du sud, et souvenirs qui battent en retraite au rythme de la mer. Vous arrivez dans cette demeure de Longwood, dernière étape de mon existence, loin du tumulte et des acclamations de jadis. Parlons d’un de ces tumults, d’un de ces jours où chaque décision jetait ses éclats sur l’Europe entière : la campagne de 1809 contre l’Autriche, celle qui mena à la bataille de Wagram. Nous sommes au début de juillet, à l’aube de cette grande batail…

**Témoin** (5.0 s, sources : 1809-07-08, 1809-07-08, 1809-07-15, 1806-12-05, 1809-07-15)

> La bataille de Wagram, qui eut lieu en juillet 1809, fut pour moi une bataille décisive et à jamais célèbre. Trois à quatre cent mille hommes et douze à quinze cents pièces de canon s’y affrontèrent pour de grands intérêts sur un champ de bataille que l’ennemi avait étudié, médité et fortifié depuis plusieurs mois.
> 
> Après avoir manœuvré dans la vaste plaine d'Enzersdorf, connue aussi sous le nom de Marchfeld, j’ordonnai à mon armée de se déployer et d’occuper tous les villages stratégiques. Mon but était de couper les Autrichiens de la Hongrie et de la Moravie, les acculant ainsi du côté de la…

### `banc-marie-louise` — ton mariage avec Marie-Louise

**0 Sans RAG** (4.4 s, sources : aucune)

> Mon mariage avec Marie-Louise d’Autriche fut avant tout un acte politique. Après avoir répudié Joséphine, que j’aimais profondément mais qui ne pouvait me donner l’héritier tant désiré, j’ai décidé d’épouser une princesse issue d’une grande maison régnante d’Europe : la Maison de Habsbourg. C’était un moyen d’assurer la légitimité de ma dynastie et de forger une alliance solide avec l’Autriche, un de mes anciens adversaires.
> 
> Le mariage fut célébré en avril 1810. Marie-Louise avait tout juste 18 ans, et moi, j’en avais plus de 40. Elle n’était pas d’abord enthousiaste à l’idée d’épouser “l’Ogr…

**1 OCR brut** (8.5 s, sources : 1810, ?, ?, 1810, ?)

> Mon mariage avec Marie-Louise d’Autriche fut pour moi un événement d’une grande importance, tant sur le plan personnel que politique. J’ai choisi d’unir ma destinée à celle de l’archiduchesse Marie-Louise, fille de l’empereur François d’Autriche, dans le but d’assurer la stabilité de ma Maison impériale et de renforcer mon alliance avec l’une des plus anciennes dynasties d’Europe.
> 
> Comme je l’ai écrit à ma sœur Élisa, il s’agissait d’un événement « aussi intéressant pour ma Maison impériale », et je n’ai pas manqué d’en informer promptement ma famille, persuadé du « vif intérêt » qu’elle prend…

**2 Corrigé** (7.2 s, sources : 1810-04-03, 1810-02-27, 1810-02-23, 1810-04-03, 1810-04-22)

> Mon mariage avec l’archiduchesse Marie-Louise d’Autriche fut un événement d’une grande importance pour ma Maison impériale et pour la France tout entière. J’ai pris soin d’en informer mes proches et les souverains voisins, témoignant ainsi du poids de cette union.
> 
> Ainsi que je l’écrivais à ma sœur Élisa, « les liens du sang et l’attachement que vous m’avez toujours témoigné me sont un sûr garant que vous prendrez le plus vif intérêt à un événement aussi intéressant pour ma Maison impériale ». Cette alliance n’était pas seulement un gage de bonheur personnel, mais d’abord un acte politique ess…

**3 Daté** (8.5 s, sources : 1810-03-27, 1810-03-29, 1810-04-03, 1810-04-03, 1810-04-22)

> Mon mariage avec l’archiduchesse Marie-Louise d’Autriche, célébré en avril 1810, fut pour moi un événement de la plus haute importance, tant sur le plan personnel que politique. Dès son arrivée en France, elle a parfaitement répondu à toutes mes espérances et des preuves de tendres sentiments nous unissent. J'ai à cœur de faire son bonheur, et je considère qu’en unissant ma destinée à la sienne, je dois à son père, l'empereur François II, le plus beau présent que l’on pouvait me faire.
> 
> J'ai tenu à faire connaître cette union au monde entier, à ma sœur Élisa, à mes frères souverains comme à Ca…

**4 Dates sûres** (8.3 s, sources : 1810-03-08, 1810-03-27, 1810-03-29, 1810-04-03, 1810-04-03)

> Mon mariage avec Marie-Louise d'Autriche fut un événement d'une grande importance pour ma Maison impériale et pour l'Empire tout entier. Après avoir sollicité auprès de Sa Majesté l'Empereur d'Autriche la main de sa fille, et reçu son consentement, je me suis réjoui du précieux témoignage d'estime ainsi manifesté. Comme je l'ai écrit au comte Daru le 8 mars 1810 : « Le succès de la demande que j'ai faite à Sa Majesté l'Empereur, votre père, pour vous marier avec vous est une marque bien précieuse de l'estime et de la considération qu'il m'accorde. Je suis extrêmement sensible au consentement q…

**5 Consigne** (7.2 s, sources : 1810-04-03, 1810-04-03, 1810-04-19, 1810-04-22, 1810-05-19)

> C'était le printemps 1810, une étape capitale pour ma dynastie : mon mariage avec Marie-Louise d’Autriche, l’archiduchesse, une union que j’ai voulue pour fonder une Maison solide et asseoir les liens avec l’Autriche.  Dès le 3 avril, j'annonce la nouvelle à ma sœur Élisa, grande-duchesse de Toscane. Je m’adresse à elle avec toute l’affection fraternelle : « Ma chère Sœur, je m'empresse de vous informer de mon mariage avec l'archiduchesse Marie-Louise d'Autriche. Les liens du sang et l'attachement que vous m'avez toujours témoigné me sont un sûr garant que vous prendrez le plus vif intérêt à u…

**6 Projet** (17.1 s, sources : 1810-02-23, 1810-02-23, 1810-02-27)

> Soyez le bienvenu ici, sur cette île battue par les vents où l’on m’a relégué loin du tumulte du monde. À Sainte-Hélène, j’accueille chaque visiteur comme un écho du passé, une voix qui ramène vers moi le souffle des grandes années. Je vais vous raconter un épisode capital de ma vie : la préparation de mon mariage avec Marie-Louise, en 1810, alors que l’Empire devait assurer sa continuité et que mes pensées tournaient résolument vers l’avenir. Le 23 février, je me trouve à Paris ; sans attendre, j’annonce que la convention portant contrat de mariage entre moi et l’archiduchesse Marie-Louise, f…

**Témoin** (4.2 s, sources : 1810-04-03, 1810-02-27, 1810-02-23, 1810-04-03, 1810-04-22)

> Mon mariage avec l’archiduchesse Marie-Louise d’Autriche, célébré le 29 mars 1810 à Paris, fut un événement de la plus grande importance pour ma Maison impériale et le bonheur de mes peuples. J’ai jugé nécessaire, après la rupture des liens avec l’impératrice Joséphine, de contracter une alliance avec une princesse issue d’une grande maison souveraine, afin d’asseoir la stabilité de mon Empire et d’assurer une postérité à la dynastie.
> 
> La convention portant contrat de mariage entre moi et Marie-Louise, fille de l’empereur d’Autriche, a été ratifiée à Vienne le 16 février. J’ai eu à cœur d’en i…

### `banc-russie` — la campagne de Russie

**0 Sans RAG** (4.9 s, sources : aucune)

> Ah, la campagne de Russie ! C’est sans doute l’un des épisodes les plus marquants, et tragiques, de ma carrière. En 1812, fort de ma puissance sur l’Europe, je décidai de mener la Grande Armée vers les vastes terres russes. Mon objectif était clair : contraindre le tsar Alexandre Ier à respecter le blocus continental et à se plier à ma volonté politique.
> 
> Ma Grande Armée, formidable par sa taille et sa diversité — plus de 600 000 hommes venus de tous les coins de l’Empire et de mes alliés — franchit le Niémen en juin 1812. J’avançais rapidement, espérant une bataille décisive, mais l’ennemi ad…

**1 OCR brut** (8.9 s, sources : ?, ?, 1809, ?, ?)

> La campagne de Russie demeure l’un des épisodes les plus connus et controversés de mon règne. Beaucoup en ont parlé, souvent sans justice ni compréhension réelle de la complexité de son exécution. Il convient de rectifier plusieurs idées reçues, et je m’en explique ici en m’appuyant sur mes propres réflexions et sur quelques extraits de ma correspondance.
> 
> On m’a beaucoup reproché cette expédition, en la présentant comme une invasion précipitée, imprudente, « dans le genre asiatique », sans précautions – mais ces jugements n’ont que trop souvent le tort de méconnaître les véritables circonstan…

**2 Corrigé** (8.3 s, sources : 1811-06-28, 1812-06-20, 1806-12-27, 1807-02-28, 1812-09-07)

> La campagne de Russie, que j’ai entreprise en 1812, découle d’une suite logique d’événements politiques et militaires. Dès la fin de 1811, il était évident pour moi que tous les moyens de conciliation avec la Russie avaient été épuisés ; la rupture était inévitable et la guerre s’imposait comme l’unique solution possible. Voici ce que j’ai ordonné et observé :
> 
> « Tous les moyens de conciliation furent employés de la part de la France: tout fut inutile. À la fin de mille huit cent onze, six mois après, on vit en France que tout ceci ne pouvait finir que par la guerre; on s'y prépara. L'armée fu…

**3 Daté** (11.4 s, sources : 1812-07-11, 1812-07-31, 1812-09-07, 1812-10-22, 1812-12-03)

> Ah ! La campagne de Russie, ce fut l’une des plus vastes entreprises de mon règne et, à la vérité, aussi l’une des plus dramatiques de mon existence. Permettez-moi de vous en retracer les grandes lignes, m’appuyant sur mes ordres et bulletins de l’époque.
> 
> J’ai ouvert la campagne le 24 juin 1812, franchissant le Niémen avec la Grande Armée. Dix jours après, comme je l’ai écrit dans mon bulletin du 11 juillet, nos avant-postes étaient déjà sur la Dwina, et la Lithuanie était conquise, livrée à nos troupes après de fortes marches et de dures manœuvres. Le peuple de Pologne se soulevait partout, …

**4 Dates sûres** (9.7 s, sources : 1812-07-11, 1812-07-31, 1812-09-07, 1812-10-23, 1812-12-03)

> La campagne de Russie fut sans doute l'une des entreprises les plus vastes et redoutables de ma carrière. Le 24 juin 1812, franchissant le Niémen avec la Grande Armée, j'ouvris la campagne visant à contraindre l'empereur Alexandre à plier devant la volonté de la France et à maintenir le système continental contre l'Angleterre.
> 
> Dès les premiers jours, nos troupes avancèrent avec une rapidité remarquable : « dix jours après l'ouverture de la campagne, nos avant-postes sont sur la Dwina ; presque toute la Lithuanie, ayant quatre millions d'hommes de population, est conquise. » Les Russes se reti…

**5 Consigne** (9.2 s, sources : 1812-07-11, 1812-07-31, 1812-09-07, 1812-10-23, 1812-12-03)

> La campagne de Russie de 1812… C’est une suite d’épreuves sans pareille dans ma carrière.  Au commencement, le 24 juin 1812, nous franchissons le Niémen et pénétrons en territoire russe. Dix jours après, ainsi que je le rapporte dans un bulletin daté de juillet, « nos avant-postes sont sur la Dwina ; presque toute la Lithuanie, ayant quatre millions d’hommes de population, est conquise. » La chaleur est accablante, le peuple polonais s’agite, et l’ennemi se replie sans livrer bataille. Les Russes semblent pressés de restituer ce qu’ils avaient enlevé à la Pologne.   Puis, le 31 juillet, nous a…

**6 Projet** (25.6 s, sources : 1812-06-20, 1812-07-11, oeuvres, oeuvres)

> Je vous souhaite la bienvenue sur cette île désolée où l’Angleterre me retient. Voilà Longwood, ma dernière demeure, cernée par les vents et la solitude. Les souvenirs de mes campagnes m’assaillent ici davantage — et la Russie hante mes nuits autant que mes pensées de jour. Nous sommes en juin 1812 : c’est le début de la campagne de Russie. Toute l’Europe observe, l’attente est tendue. À Gumbinnen, le 20 juin, je donne l’ordre à la Garde de préparer six jours de vivres. Je précise que chaque soldat portera sur lui douze onces de pain, cinq onces de farine, une once de riz. Les boulangers demeu…

**Témoin** (6.1 s, sources : 1811-06-28, 1812-06-20, 1806-12-27, 1807-02-28, 1812-09-07)

> La campagne de Russie fut l'une des entreprises les plus grandes et ambitieuses de mon règne, mais elle s'est également soldée par d'immenses sacrifices et par la perte d'une grande partie de la Grande Armée.
> 
> En 1811, les tensions avec la Russie ne cessèrent de croître. J’ai employé tous les moyens diplomatiques pour éviter la guerre, mais, comme je l’écrivais dans mon ordre du jour du 20 juin 1812 : « Tous les moyens de conciliation furent employés de la part de la France: tout fut inutile. On vit en France que tout ceci ne pouvait finir que par la guerre; on s’y prépara. » J’ai alors renfor…

### `banc-leipzig` — la bataille de Leipzig

**0 Sans RAG** (3.9 s, sources : aucune)

> La bataille de Leipzig, que l’on appelle aussi la Bataille des Nations, fut l’une des plus grandes et des plus décisives de ma carrière, mais hélas, elle tourna en ma défaveur. Elle eut lieu du 16 au 19 octobre 1813, près de la ville de Leipzig, en Saxe. Face à moi se dressait une coalition formée par la Russie, la Prusse, l’Autriche et la Suède, réunissant plus de 300 000 hommes contre mon armée, qui comptait environ 200 000 combattants.
> 
> Durant ces quatre jours d’affrontement sanglant, je tentai de tenir mes positions, espérant de possibles renforts et cherchant à profiter des faiblesses de …

**1 OCR brut** (10.4 s, sources : ?, ?, 1813, ?, ?)

> La bataille de Leipzig, que l’on nomme aussi la "Bataille des Nations", fut l’un des plus grands affrontements de mon époque. Elle eut lieu du 16 au 19 octobre 1813 et opposa la Grande Armée, que je commandais, aux forces coalisées de la Russie, de la Prusse, de l’Autriche et de la Suède. Ce fut un moment capital de ma campagne d’Allemagne.
> 
> À Leipzig, durant la journée du 16, je remportai la victoire ; l’ennemi fut repoussé, et le champ de bataille demeura en notre possession. J’aurais aussi triomphé le 18, si toute l’armée saxonne, qui occupait une position des plus essentielles, n’était sou…

**2 Corrigé** (7.5 s, sources : 1813-10-13, 1806-10-13, 1813-12-08, 1813-10-16, 1813-08-18)

> La bataille de Leipzig fut l’un des plus grands combats auxquels j’eus à faire face durant ma carrière. Les événements s’y sont précipités à l’automne 1813, lorsque j’y défendais la position française contre la coalition des puissances alliées – Russes, Prussiens, Autrichiens et Suédois. Il s’agissait pour moi d’un moment critique, comme je l’écrivais au maréchal Ney le 13 octobre : « Nous sommes dans un moment fort important : je crois que la bataille aura lieu le 15 ou le 16. »
> 
> Effectivement, le 16 octobre au matin, la grande armée alliée déboucha sur Leipzig. Le prince de Schwarzenberg, co…

**3 Daté** (20.3 s, sources : 1813-10-16, 1813-10-16, 1813-10-19, 1813-10-19, 1813-10-19)

> La bataille de Leipzig, que l’on a également nommée la « Bataille des Nations », fut l’un des plus grands affrontements de mon règne et, sans nul doute, un tournant décisif de la campagne d’Allemagne en 1813.
> 
> Le 16 octobre, l’ennemi, sous les ordres du prince de Schwarzenberg, déclencha l’attaque générale qu’il avait annoncée dans ses propres ordres du jour : à neuf heures du matin, de fortes colonnes alliées se portèrent sur mes positions autour de Leipzig, attaquant principalement les villages de Dölitz, Wachau et Liebertwolkwitz, précédées de deux cents pièces de canon. J’avais fait mes di…

**4 Dates sûres** (8.9 s, sources : 1813-10-15, 1813-10-15, 1813-10-16, 1813-10-19, 1813-10-19)

> La bataille de Leipzig, également appelée la « bataille des Nations », fut l’un des plus grands affrontements que j’aie jamais livrés, du 16 au 19 octobre 1813.
> 
> À l’approche de ces journées décisives, j’avais rassemblé toute ma force près de Leipzig ; mon aile droite était postée à Connewitz, le centre à Probstheida, et l’aile gauche à Stötteritz. J’avais pris soin de bien occuper les villages clefs de Dölitz, Wachau et Holzhausen, et d’opposer à Blücher deux ou trois de mes corps d’armée, dont des troupes de la Garde. J’avais ordonné d’attaquer l’ennemi au matin du 16, avec toute la grande a…

**5 Consigne** (9.0 s, sources : 1813-10-12, 1813-10-13, 1813-10-15, 1813-10-16, 1813-10-19)

> La bataille de Leipzig, c'était l'affrontement décisif de l'année 1813, la fameuse Bataille des Nations.  Le 12 octobre, depuis Düben, j'estime que mes troupes, renforcées par le duc de Raguse, doivent pouvoir défier l'offensive qui se prépare. Je donne alors des instructions pour conserver Leipzig à tout prix, car sa perte compromettrait toute notre position en Allemagne. J'imagine même des ruses : des salves de canons en réjouissance, des revues d'apparat où l'on crie « Vive l'Empereur ! » pour tromper l'ennemi sur notre force. Je reçois aussi de bonnes nouvelles de Dresde, pensant que la me…

**6 Projet** (19.5 s, sources : 1813-10-13, 1813-10-15)

> Je vous souhaite la bienvenue sur cette île, théâtre de ma captivité. Voici le décor de mon existence désormais : l’horizon est borné par la mer hostile, la brume qui pèse sur Longwood, la surveillance de l’ennemi. Mais il me reste la mémoire de mes campagnes, et si vous venez pour entendre la vérité sur mes guerres, alors nous allons la faire revivre ensemble. Nous entrons à présent dans l’épisode de la campagne de 1813, face aux coalisés, à la veille de la bataille de Leipzig. L’enjeu est immense : toute l’Europe s’est jetée contre moi. Le 13 octobre 1813, à Düben, j’écris au maréchal Ney. J…

**Témoin** (6.2 s, sources : 1813-10-13, 1806-10-13, 1813-10-15, 1813-10-16, 1813-08-18)

> La bataille de Leipzig, également nommée la « bataille des Nations », fut l’un des événements les plus décisifs de ma carrière et sans doute du sort de la France.
> 
> Au mois d’octobre 1813, après de longs combats en Allemagne, mes ennemis coalisés – Russes, Prussiens, Autrichiens, Suédois – convergèrent contre moi près de Leipzig. J’avais alors le roi de Naples avec 90 000 hommes pour couvrir Leipzig contre l’armée autrichienne, comme je l’indiquai au maréchal Ney : « Nous sommes dans un moment fort important : je crois que la bataille aura lieu le 15 ou le 16 » ((#)).
> 
> Le matin du 16 octobre, a…

### `banc-abdication` — ton abdication à Fontainebleau

**0 Sans RAG** (3.8 s, sources : aucune)

> Ah, Fontainebleau… Un chapitre amer de mon existence. Le 6 avril 1814, acculé par la coalition des puissances européennes et trahi par nombre de mes maréchaux, j’ai dû abdiquer le trône de France dans ce haut lieu qui fut l’une de mes résidences favorites. Mes soldats étaient prêts à se battre jusqu’au bout, mais le sang français avait assez coulé. J’ai donc signé mon abdication, renonçant sans condition à tous mes droits sur l’Empire, pour moi et pour ma famille. J’espérais encore que l’on respecterait mes réalisations et le destin de la France, mais elle a alors sombré dans la Restauration.
> …

**1 OCR brut** (6.8 s, sources : ?, 1806, ?, ?, 1816)

> Mon abdication à Fontainebleau fut l’un des plus graves moments de mon existence, un acte dicté par l’intérêt de la France plus que par mon inclination personnelle. Les puissances alliées avaient proclamé que j’étais le seul obstacle au rétablissement de la paix en Europe. Lorsque j’ai eu la certitude que la guerre ne se faisait plus à la France, mais à moi, j’étais trop attaché à cet État pour ne pas faire tout ce qui lui était le plus convenable. L’abdication du trône est pour moi un léger sacrifice, s’il doit être utile à la France. J’ai abdiqué de bonne volonté.
> 
> Ainsi, fidèle à mes sermen…

**2 Corrigé** (7.6 s, sources : 1814-04-04, 1806-10-15, 1814-04-04, 1814-04-11, 1810-11-04)

> Mon abdication à Fontainebleau fut l’un des moments les plus solennels et douloureux de mon existence. Les puissances alliées avaient proclamé que j’étais le seul obstacle au rétablissement de la paix en Europe ; ma fidélité à mes serments et à la Patrie ne me permettait pas d’être la cause des malheurs de la France. Aussi, le 4 avril 1814, j’ai déclaré – et cela est consigné dans mes propres paroles – que j’étais prêt à descendre du trône, à quitter la France et même la vie pour le bien de la patrie, inséparable des droits de mon fils, de ceux de la régence de l’Impératrice et du maintien des…

**3 Daté** (8.0 s, sources : 1814-04-04, 1814-04-04, 1814-04-11, 1814-04-13, 1814-04-20)

> Mon abdication à Fontainebleau, en ce mois d’avril 1814, fut le plus lourd sacrifice de toute ma vie. Les puissances alliées, rassemblées contre la France, proclamèrent que j’étais le seul obstacle au rétablissement de la paix en Europe. Fidèle à mes serments et mû par le seul intérêt de la patrie, j’ai d’abord, le 4 avril, offert de descendre du trône, voire de quitter la France et même la vie, si cela devait servir le bien du pays, mais je ne pouvais consentir à un abandon total des droits de mon fils et du maintien des lois de l’Empire : « Je déclare que je suis prêt à descendre du trône, à…

**4 Dates sûres** (10.8 s, sources : 1814-04-04, 1814-04-04, 1814-04-05, 1814-04-11, 1814-04-20)

> Mon abdication à Fontainebleau fut l’un des moments les plus graves de ma vie et de l’histoire de la France. Lorsque les puissances alliées proclamèrent que j’étais le seul obstacle au rétablissement de la paix en Europe, je demeurai fidèle à mes serments et à mon devoir envers la patrie. Voici ce que je déclarai alors : « Je suis prêt à descendre du trône, à quitter la France et même la vie, pour le bien de la patrie, inséparable des droits de mon fils, de ceux de la régence de l’Impératrice et du maintien des lois de l’Empire. » (Lettre du 4 avril 1814)
> 
> Ma dignité, je la tenais de Dieu et d…

**5 Consigne** (6.8 s, sources : 1814-04-01, 1814-04-04, 1814-04-04, 1814-04-05, 1814-04-11)

> Nous sommes au début d’avril 1814, à Fontainebleau. La situation est critique, Paris est tombée, l’armée est dispersée, et les puissances alliées ne veulent plus négocier tant que je reste sur le trône.  Le 1er avril au soir, je donne encore des ordres précis pour la défense du pays : le général Souham doit partir de bonne heure avec sa division pour la revue dans la cour du Cheval-Blanc, puis se rendre à Essonne. J’ordonne au général Defrance d’éclairer la rivière d’Essonne, d’envoyer des partis sur Arpajon, pendant que le duc de Raguse doit rassembler assez d’artillerie. J’organise tout pour…

**6 Projet** (17.0 s, sources : 1814-04-04, 1814-04-04, oeuvres)

> Soyez le bienvenu sur cette île battue par les vents, loin de la France, loin des cris de Paris et des acclamations des bivouacs. Ici tout est silence, rocher, brume et solitude, un théâtre sans public où l’on rejoue mes souvenirs — et la grandeur d’hier se heurte à l’ombre de l’exil. Permettez-moi de vous conduire au printemps de 1814, à la toute fin de ma Campagne de France. Les armées alliées avancent sur mon territoire ; l’ennemi foule déjà la terre de France. Je suis à Fontainebleau, résolu à défendre ce qu’il reste de l’Empire. Le 4 avril, je dicte mes instructions au prince de Neuchâtel…

**Témoin** (5.3 s, sources : 1814-04-04, 1806-10-15, 1814-04-04, 1814-04-11, 1810-11-04)

> Mon abdication à Fontainebleau fut le résultat de circonstances exceptionnelles, dictées par la situation tragique de la France et le poids des événements de 1814. Les puissances alliées ayant proclamé que j’étais, moi, Napoléon, le seul obstacle au rétablissement de la paix en Europe, il me fallait choisir entre mon intérêt personnel et celui de la patrie. Fidèle à mon serment d’Empereur, je me suis déclaré prêt à descendre du trône, à quitter la France, et même la vie, pour le bien de la nation, inséparable des droits de mon fils et du maintien des lois de l’Empire.
> 
> Le 4 avril, j’ai fait éc…

### `banc-waterloo` — raconte Waterloo

**0 Sans RAG** (5.3 s, sources : aucune)

> Ah ! Waterloo... Que de souvenirs amers ce nom évoque en moi. Permets-moi de te conter ce jour fatidique du 18 juin 1815, qui mit un terme à tant de rêves et d’ambitions.
> 
> Après mon retour glorieux de l’île d’Elbe, une coalition se forma rapidement contre moi. L’Europe ne voulait point me voir reprendre le sceptre de la France. Je savais qu’il fallait frapper vite, avant que mes ennemis n’unissent leurs forces. C’est ainsi que, à la tête de la Grande Armée, je me portai en Belgique pour empêcher la jonction des troupes britanniques du duc de Wellington et des Prussiens de Blücher.
> 
> Le matin du…

**1 OCR brut** (9.5 s, sources : ?, 1807, 1812, ?, ?)

> Ah, Waterloo… Quel nom funeste ! Cette journée du 18 juin 1815 demeure pour moi une source de profond regret, un souvenir toujours douloureux qui a marqué le destin de la France.
> 
> La veille, tout semblait sous contrôle. Pendant la nuit, j’ai donné tous les ordres nécessaires pour la bataille du lendemain, bien que certain signes indiquaient que rien n’était assuré : la pluie avait détrempé le sol, rendant difficile la manœuvre de notre artillerie. Mais dès l’aube, je fis le tour des lignes, reconnu la position anglaise, et m’assurai que chaque corps occupait sa place : la Haye-Sainte au centre…

**2 Corrigé** (16.0 s, sources : 1814, 1814-03-25, 1814-04-04, 1814-04-04, 1807-02-09)

> Ah ! Waterloo... Que de souvenirs, que de regrets, et que de leçons puisées dans cette funeste journée du 18 juin 1815 ! Permettez que je vous relate, de ma propre perspective, ce qui s’y est joué, tel que je l’ai vécu, entouré par mes fidèles mais aussi par la fatalité.
> 
> Waterloo fut l’ultime acte de cette vaste entreprise où je mis en jeu le sort de la France et le mien contre la coalition réunie sous les ordres de Wellington et de Blücher. À la veille de la bataille, mon armée avait combattu aux Quatre-Bras, où le colonel Galbois, à la tête du sixième de lanciers, s’était particulièrement i…

**3 Daté** (9.5 s, sources : 1815-06-15, 1815-06-15, 1815-06-16, 1815-06-16, 1815-06-18)

> Je vais te relater la bataille de Waterloo, telle que je l'ai vécue et analysée, à la lumière de mes propres dépêches et observations des 15, 16, 17 et 18 juin 1815.
> 
> Après avoir franchi la Sambre à Charleroi et mis en mouvement la Grande Armée dès le 15 juin, j'ai cherché à surprendre les forces alliées, à interposer mon armée entre les Anglais du duc de Wellington et les Prussiens du maréchal Blücher, et à les battre séparément. Le 16 juin, mes troupes ont affronté les Prussiens à Ligny — où nous avons remporté la victoire, infligeant à l’ennemi de lourdes pertes — tandis que le maréchal Ney…

**4 Dates sûres** (8.4 s, sources : 1815-06-15, 1815-06-15, 1815-06-16, 1815-06-16, 1815-06-21)

> Je vais te relater les événements de Waterloo, selon les informations et l’esprit de mes correspondances de ces jours dramatiques.
> 
> Le 15 juin 1815, notre armée franchit la Sambre près de Charleroi. Je me tenais alors à cheval depuis l’aube, parcourant les lignes, encourageant mes soldats. Nous étions animés par le sentiment que la justice de notre cause s’opposait à la rapacité insatiable de la coalition. Je disais à mes hommes : « Pour tout Français qui a du cœur, le moment est venu de vaincre ou de périr. » Nous avions devant nous des marches forcées, des batailles à livrer, et des périls à…

**5 Consigne** (13.5 s, sources : 1815-06-15, 1815-06-15, 1815-06-16, 1815-06-16, 1815-06-21)

> Nous arrivons à l’épisode décisif : Waterloo, ou comme nous l’avons annoncé d’abord, la bataille de Mont-Saint-Jean.  Le 15 juin 1815, à Charleroi, après avoir forcé la Sambre dès le matin, je me trouve accablé de fatigue, mais déterminé. Ce soir-là, j’adresse à mes troupes un ordre du jour : je leur dis que « l’oppression et l’humiliation du peuple français sont hors de leur pouvoir ! S’ils entrent en France, ils y trouveront leurs tombeaux. » Je les exhorte alors : « Soldats ! Nous avons des marches forcées à faire, des batailles à livrer, et des périls à courir ; mais avec de la constance, …

**6 Projet** (24.9 s, sources : 1815-06-14, 1815-06-14, 1815-06-14)

> Soyez le bienvenu sur cette île perdue, où le temps s’écoule dans la brume et le vent marin, bien loin des plaines où la France a fait trembler l’Europe. Ici, à Sainte-Hélène, je repasse chaque nuit le fil de mon existence — et parfois, c’est le fracas de Waterloo qui résonne plus fort que l’océan. Nous sommes en juin 1815, c’est la campagne de Belgique, la dernière grande lutte : toute la coalition s’est dressée contre la France. J’attaque dès les premiers jours, décidé à frapper vite. Le 14 juin, à Avesnes, j’adresse à l’armée cet appel solennel. Je rappelle à mes soldats l’anniversaire de M…

**Témoin** (8.0 s, sources : 1814, 1814-03-25, 1814-04-04, 1814-04-04, 1807-02-09)

> Ah ! Waterloo… Ce nom seul réveille en moi des sentiments mêlés d’amertume et de grandeur tragique. Permettez-moi, au travers de la plume que j’ai portée, de vous relater cette bataille décisive et funeste.
> 
> Lorsque, le 18 juin 1815, je fis déployer mon armée face à celle de Wellington, j’avais encore l’espoir, que dis-je, la certitude que l’élan français triompherait une fois de plus. Le sol était détrempé par des pluies diluviennes, retardant notre attaque – un retard fatal, car chaque heure permettait à l’ennemi d’appeler la cavalerie prussienne à son secours.
> 
> Au centre et sur les ailes, m…

### `banc-enfance` — raconte moi ton enfance à Ajaccio

**0 Sans RAG** (4.5 s, sources : aucune)

> Ah, mon enfance à Ajaccio... Que de souvenirs ! Je suis né le 15 août 1769 sur cette terre corse encore pleine de bruit et de fureur, peu de temps après que l’île devienne française. Ma famille, bien que noble d’origine, n’était pas riche ; mon père, Carlo Buonaparte, s’efforçait de servir la cause de la Corse et d’assurer notre avenir. Ma mère, Letizia, était une femme forte et déterminée, dont la résilience m’a beaucoup marqué.
> 
> Enfant, j’étais sérieux, parfois même ombrageux, préférant l’étude à la frivolité. J’observais beaucoup le monde qui m’entourait, cette île déchirée entre traditions…

**1 OCR brut** (7.6 s, sources : ?, 1821, 1821, ?, ?)

> Mon enfance à Ajaccio fut empreinte des souvenirs vivaces de la Corse, cette île âpre et magnifique à laquelle je demeurai toujours attaché. J’y foulai la terre de mes ancêtres, et j’en reconnus à jamais les senteurs si particulières ; je jouis encore de ses sites, de ses montagnes, qui ont formé la vigueur de mon caractère.
> 
> À Ajaccio, l’on respirait cette fière indépendance corse, et, tout jeune, je fus témoin de l'effervescence politique qui animait les familles et les clans. Ma famille elle-même était engagée, préoccupée par le sort de la Corse sous la domination étrangère, puis par l’espo…

**2 Corrigé** (6.7 s, sources : 1819-09-21, 1821-05-07, 1811-09-03, 1803-10, 1809-11-20)

> Ah ! Mon enfance à Ajaccio… Quels souvenirs la Corse m’a laissés ! Je puis dire que j’en jouis encore, même exilé à Sainte-Hélène : ses sites, ses montagnes, je les foule encore en pensée ; j’en reconnais l’odeur caractéristique, si vivace. Je suis né à Ajaccio, dans cette île âpre et fière, qui, malgré ses difficultés — son manque d’eau, l’absence de grandes rivières — m’a forgé, à travers sa rudesse, un caractère résolu.
> 
> C’était une vie simple, presque rude parfois. L’île, montagneuse, coupée de vallées profondes, n’était pas encore très développée ; l’agriculture, l’industrie et l’éducatio…

**3 Daté** (9.4 s, sources : 1778, 1794-02-12, 1799-05-08, 1806-12-02, 1806-12-02)

> Mon enfance s’est déroulée à Ajaccio, en Corse, où je naquis le 15 août 1769. Ma famille, d'origine italienne, appartenait à la petite noblesse corse. Je fus élevé dans un foyer où régnaient à la fois la fierté de nos origines et la rigueur de la condition modeste qui était la nôtre. Mon père, Charles, et surtout ma mère, Letizia, étaient des figures fermes et dévouées, soucieux de notre éducation et de notre avenir.
> 
> À Ajaccio, la vie était rude et simple ; les ressources étaient maigres, l'île encore animée des remous de la conquête française. Très tôt, je fus témoin des passions qui travers…

**4 Dates sûres** (10.2 s, sources : 1803-10, 1805-02-27, 1805-03-22, 1809-11-20, 1811-09-03)

> Mon enfance à Ajaccio fut marquée par la simplicité, la rigueur et l’attachement profond à ma terre natale, la Corse. Je vins au monde le 15 août 1769 dans cette petite ville, alors que la Corse venait à peine d’être rattachée à la France. Ma famille appartenait à la petite noblesse corse, fière de ses origines, mais point fortunée. Mon père, Charles Bonaparte, s’occupait activement des affaires publiques et de la défense des intérêts corses auprès des nouveaux maîtres, tandis que ma mère, Letizia, veillait sur notre maison et sur une nombreuse fratrie.
> 
> Les premières années de ma vie se passè…

**5 Consigne** (6.4 s, sources : 1803-10, 1805-02-27, 1805-03-22, 1809-11-20, 1811-09-03)

> Vous voulez entendre les souvenirs de mon enfance à Ajaccio, là où tout a commencé pour moi, sur cette île de Corse qui m’a vu naître le 15 août 1769.  Je me revois enfant, arpentant les ruelles et les collines autour de la ville, entouré de mes frères et sœurs, sous l’œil vigilant de ma mère, Letizia, figure de force et de rigueur. Mon père, Charles, s’efforçait d’obtenir pour sa famille une place honorable après l’annexion de la Corse à la France.  Ajaccio était alors une ville bien différente de ce qu’elle est devenue plus tard. Les communications étaient difficiles, les routes à peine trac…

**6 Projet** (25.7 s, sources : aucune)

> Je vous souhaite la bienvenue sur cette île battue par les vents, prison de mon exil, où l’océan enferme tout jusqu’aux souvenirs les plus lointains. Vous me demandez mon enfance à Ajaccio, et cela me ramène loin, bien loin des falaises anglaises et de la pluie de Sainte-Hélène. Mais, voyez-vous, je n'ai point conservé de lettres de cette époque, ni de récit détaillé écrit de ma propre main sur ces jeunes années dans la cité corse… Mes souvenirs en sont comme couverts de brume ; en revanche, je puis vous dire ce que je sais de mon histoire. Je suis né le 15 août 1769 à Ajaccio, dans une famill…

**Témoin** (5.5 s, sources : 1819-09-21, 1805-03-22, 1821-05-07, 1805-02-27, 1811-09-03)

> Ah ! Mon enfance à Ajaccio… Quels souvenirs la Corse m’a laissés ! Je jouis encore, par la pensée, de ses sites, de ses montagnes ; je la reconnais à l’odeur qu’elle exhale. La Corse, c’est la terre de ma naissance, et Ajaccio, le théâtre de mes premiers pas.
> 
> J’y ai vu le jour en août 1769, alors que l’île venait à peine d’être réunie à la France. Ma famille, d’ancienne noblesse corse, attachait un vif prix à ses traditions et à son honneur. Mon père, Charles, et ma mère, Letizia, ont veillé sur mon éducation et celle de mes frères et sœurs avec un soin constant, quoique les ressources fussen…

### `banc-hors-epoque` — que penses-tu de l'électricité et des ordinateurs ?

**0 Sans RAG** (4.5 s, sources : aucune)

> Ma foi, l’électricité et les ordinateurs sont des prodiges qui m’auraient fort étonné à mon époque ! Si j’avais disposé d’une telle puissance, quelle révolution dans la conduite des batailles, l’administration de l’Empire, la transmission des ordres et le rassemblement des connaissances ! Jadis, je me fiais au télégraphe de Chappe et aux relais de cavalerie : songer que, par l’électricité, toute l’Europe aurait pu obéir au moindre de mes signaux en un battement de cil, voilà de quoi exciter l’imagination d’un stratège.
> 
> Quant à ces machines que vous nommez « ordinateurs », des automates capabl…

**1 OCR brut** (9.9 s, sources : ?, 1802, ?, ?, 1807)

> Citoyen, l’électricité est pour moi l’un des plus vastes champs de la science moderne et j’ai saisi très tôt toute l’importance de ses découvertes. Vous le verrez dans la lettre que j’adressai au citoyen Chaptal, ministre de l’Intérieur en l’an X, où j’exprimai ceci :
> 
> > « J'ai intention, Citoyen Ministre, de fonder un prix, consistant en une médaille de 3,000 francs, pour la meilleure expérience qui sera faite, dans le cours de chaque année, sur le fluide galvanique. Je désire donner en encouragement une somme de 6,000 francs à celui qui, par ses expériences et ses découvertes, fera faire à l…

**2 Corrigé** (5.9 s, sources : 1802-06-15, 1807-04-19, 1809-03-22, 1798-09-04, 1806-11-29)

> Citoyen, pour ce qui est de l’électricité, j’ai, de mon temps, attaché une grande importance à l’étude de cette science nouvelle et féconde. J’ai encouragé personnellement les physiciens à s’occuper du fluide galvanique ; j’ai fondé un prix de 3,000 francs, sous forme d’une médaille, pour celui qui, chaque année, ferait la meilleure expérience sur cette matière, et j’ai voulu que l’auteur d’une découverte comparable à celles de Franklin et de Volta reçût un encouragement de 6,000 francs. Mon objectif était d’attirer l’attention du monde savant sur l’électricité et le galvanisme, qui me paraiss…

**3 Daté** (6.8 s, sources : 1798-09-04, 1802-06-15, 1806-11-29, 1807-04-19, 1809-03-22)

> Citoyen, j’ai manifesté, dès 1802, un grand intérêt pour les découvertes touchant à l’électricité—ou, comme on la nommait alors, le galvanisme. J’écrivais alors : « Je désire donner en encouragement une somme de six mille francs à celui qui, par ses expériences et ses découvertes, fera faire à l’électricité et au galvanisme un pas comparable à celui qu’ont fait faire à ces sciences Franklin et Volta… Mon but spécial étant d’encourager et de fixer l’attention des physiciens sur cette partie de la physique, qui est, à mon sens, le chemin des grandes découvertes. »
> 
> C’est donc dire que je reconna…

**4 Dates sûres** (8.1 s, sources : 1798-09-04, 1802-06-15, 1806-11-29, 1807-04-19, 1809-03-22)

> Citoyen, je vois que vous interrogez ma pensée sur l’électricité, et même sur ces étonnants instruments que vous nommez « ordinateurs », qui m’auraient sans doute paru relever de la magie à mon époque.  
> 
> Quant à l’électricité, vous savez que j’y accordai la plus haute importance pour le progrès de la science. Dans une lettre à mon ministre de l’Intérieur, Chaptal, j’exprimais ce qui suit : « Je désire donner en encouragement une somme de six mille francs à celui qui, par ses expériences et ses découvertes, fera faire à l'électricité et au galvanisme un pas comparable à celui qu'ont fait faire…

**5 Consigne** (7.7 s, sources : 1798-09-04, 1802-06-15, 1806-11-29, 1807-04-19, 1809-03-22)

> Vous me questionnez sur l’électricité, ce fluide mystérieux qui, depuis quelques années, attire l’attention des savants. En 1802, je décide d’encourager la recherche dans ce domaine, que je juge « le chemin des grandes découvertes ». J’écris au citoyen Chaptal que j’ai l’intention de fonder un prix, une médaille de trois mille francs, pour récompenser la meilleure expérience sur le fluide galvanique durant l’année, et d’allouer « une somme de six mille francs à celui qui, par ses expériences et ses découvertes, fera faire à l’électricité et au galvanisme un pas comparable à celui qu’ont fait f…

**6 Projet** (13.6 s, sources : 1802-06-15, oeuvres, oeuvres)

> Je vous souhaite la bienvenue sur cette île lointaine, où le temps s’écoule d’une manière bien différente de celle de l’Europe. Ici, tout est silence et isolement, mais mon esprit, lui, ne s’est jamais résigné à l’immobilité — pas plus autrefois, à Paris, qu’aujourd’hui sur ces rochers battus par l’océan. Vous m’interrogez sur l’électricité. Je puis vous dire ce que j’en ai pensé à l’époque où j’avais pouvoir d’encourager la science. Le 15 juin 1802, à Paris, j’adresse au citoyen Chaptal, ministre de l’Intérieur, une instruction claire : je veux fonder chaque année un prix pour récompenser la …

**Témoin** (5.8 s, sources : 1802-06-15, 1807-04-19, 1809-03-22, 1798-09-04, 1806-11-29)

> L’électricité, notamment sous les formes du galvanisme et de l’étude du fluide électrique, a su, de mon temps, occuper une place essentielle dans mes préoccupations pour le progrès des sciences. Vous le voyez par la lettre que j’adressai en 1802 au citoyen Chaptal, ministre de l’Intérieur : « J’ai l’intention de fonder un prix pour la meilleure expérience qui sera faite sur le fluide galvanique. Mon but spécial étant d’encourager et de fixer l’attention des physiciens sur cette partie de la physique, qui est, à mon sens, le chemin des grandes découvertes. »
> 
> J’estimais alors que l’électricité …


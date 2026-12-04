# Le projet face à deux études sur les agents conversationnels historiques

Note du 2 décembre 2026. Elle situe « Napoléon par ses lettres » par rapport à deux articles, et dit comment
atteindre puis dépasser leur rigueur d'évaluation.

**En bref.** Le système va plus loin que les deux études : corpus, travail sur les dates, vérification des
citations. Son évaluation, non : il manque des juges humains, des statistiques et une étude d'utilisateurs.
Note indicative : **16/20 pour le système, 11/20 pour l'évaluation**. Elle repose sur les bancs automatiques
(`docs/evaluations/comparaison_etapes.md`) et sur le code, sans évaluation humaine.

## Les deux articles

### Qian, Oard, Chan, *Conversational Interaction with Historical Figures: What's it good for?*

Université du Maryland, iConference 2022, sur Ronald Reagan.
[Préprint](https://terpconnect.umd.edu/~xinq/iConf22_Conversation_with_Historical_Figures-preprint.pdf).

- **Le prototype.** Une recherche (ElasticSearch puis reclassement monoBERT) suivie de l'extraction d'une
  phrase, sur 11 298 documents (discours publics, journal personnel, entretiens). Il n'y a ni génération de
  texte ni personnage.
- **L'évaluation est qualitative.** 4 experts (bibliothèques, archives, musées), recrutés par commodité,
  45 minutes chacun.
- **Le déroulé.** Le prototype sert de support de discussion : on l'essaie en pensant à voix haute, puis on
  en parle en entretien semi-directif. Chaque participant a posé 1,5 question en moyenne.
- **L'analyse.** Codage ouvert dans NVivo, fait par un seul auteur. Il n'y a aucune note chiffrée.
- **Le résultat.** Trois pistes de conception :
  - l'immersion (images, cartes, être « dans le moment ») ;
  - la **garantie archivistique** : pouvoir vérifier la source ;
  - faire passer le visiteur vers une démarche de chercheur.

### Clarizia, Esposito, Giunto, Loffredo, *Beyond Anachronism: A RAG-Based Framework for Historically Consistent Conversational Agents*

Université de Salerne, WOA 2026, CEUR-WS vol. 4307, p. 233-247, sur Carlo Pisacane.
[PDF](https://ceur-ws.org/Vol-4307/paper16.pdf).

- **Le système.** Un RAG sur 8 documents (936 morceaux, embeddings BGE-M3, base ChromaDB, 4 passages
  retrouvés par question), avec Llama 3.2 3B et une consigne de personnage.
- **Le score de cohérence historique (HCS).** HCS = (F + T + P) / 3, pour exactitude des faits, cohérence
  temporelle et constance du personnage, chacun noté de 0 à 1 par des experts.
- **Les versions de référence.** Trois : sans recherche, recherche sans personnage, personnage sans recherche.
- **Le banc.** 40 questions de quatre types : factuelles, descriptives, motivationnelles, évaluatives.
- **Les métriques RAG.** Fidélité aux sources, pertinence de la réponse, précision des documents retrouvés,
  taux d'hallucination.
- **L'enquête.** 52 utilisateurs, rapportée en graphiques descriptifs (qualités pratiques, plaisir d'usage,
  appréciation d'ensemble).
- **Les limites qu'ils reconnaissent.** Un seul évaluateur par dimension, aucun accord entre évaluateurs
  mesuré, aucun test statistique. Les tableaux du HCS et des métriques RAG ne portent que sur 4 réponses.

### Un projet voisin : Digital Einstein (ETH Zurich)

Laboratoire d'infographie de l'ETH Zurich (Markus Gross, Rafael Wampfler) et la jeune pousse Animatico.
[Page du projet](https://ethz.ch/en/the-eth-zurich/global/digital-einstein.html).

- **Ce que c'est.** Un Einstein animé avec qui l'on converse en tête-à-tête, sur sa vie, ses recherches et sa
  personnalité. Il a été montré en public : une installation à Tokyo, où des milliers de visiteurs ont conversé
  avec lui, puis des salons et des événements de l'ETH.
- **Les articles.**
  - Wampfler, Kovačević, Witzig, Yang, Gross, *Immersive Conversations with Digital Einstein: Linking a Physical
    System and AI*, SIGGRAPH Asia 2024 (Emerging Technologies). Le dispositif : écran, fauteuil, caméra, micro.
    Une première version suivait un arbre de dialogue, avec des animations capturées et une voix enregistrée. La
    seconde laisse choisir entre un dialogue GPT-4o et un dialogue Llama 3, avec voix et animations produites à la
    volée et des images générées selon le contexte. Le résumé ne décrit pas d'évaluation.
    [CGL](https://cgl.ethz.ch/publications/papers/paperWam24a.php)
  - Wampfler, Yang, Elste, Kovačević, Witzig, Gross, *A Platform for Interactive AI Character Experiences*,
    SIGGRAPH 2025. La plateforme générale, dont Digital Einstein est la preuve de concept.
    [arXiv 2601.01027](https://arxiv.org/abs/2601.01027)
  - Kovačević, Holz, Gross, Wampfler, *On Multimodal Emotion Recognition for Human-Chatbot Interaction in the
    Wild*, ICMI 2024. 99 participants ont conversé pendant trois semaines avec un chatbot fondé sur GPT-3 ; texte,
    son et vidéo ont été enregistrés. Les modèles entraînés sur des conversations entre humains transfèrent mal à la
    conversation avec un agent. Adapter le modèle à chaque utilisateur améliore la reconnaissance jusqu'à 38 % pour
    ses émotions et 41 % pour les émotions qu'il perçoit chez le chatbot.
    [CGL](https://cgl.ethz.ch/publications/papers/paperKov24c.php)
  - Kovačević, Holz, Gross, Wampfler, *The Personality Dimensions GPT-3 Expresses During Human-Chatbot
    Interactions*, IMWUT 2024 (vol. 8, n° 2). 86 participants ont conversé trois semaines avec un chatbot GPT-3 et
    ont produit 147 qualificatifs de sa personnalité. 425 autres personnes les ont notés, puis une analyse
    factorielle exploratoire en a tiré les dimensions. La personnalité perçue recoupe les modèles de personnalité
    humaine sans s'y réduire. Elle diffère aussi de celle des assistants vocaux, jugés surtout sur le service
    rendu. [CGL](https://cgl.ethz.ch/publications/papers/paperKov24a.php)
  - Kovačević, Boschung, Holz, Gross, Wampfler, *Chatbots With Attitude: Enhancing Chatbot Interactions Through
    Dynamic Personality Infusion*, CUI 2024. Une couche placée entre le chatbot et l'utilisateur réécrit les
    réponses selon un profil de personnalité, avec GPT-4, sans changer ce qu'elles disent. 33 participants ont
    conversé avec trois chatbots (GPT-3.5, Llama-2 13B, Mistral 7B). 725 personnes ont ensuite noté ces
    conversations en ligne, notamment la confiance qu'elles inspirent selon la personnalité donnée au chatbot.
    [CGL](https://cgl.ethz.ch/publications/papers/paperKov24b.php)
  - Witzig, Solenthaler, Gross, Wampfler, *EmoSpaceTime: Decoupling Emotion and Content through Contrastive
    Learning for Expressive 3D Speech Animation*, MIG 2024. Un autoencodeur Transformer sépare l'émotion et le
    contenu dans le mouvement du visage. On peut ainsi changer l'émotion d'une animation parlée, ou passer
    progressivement d'une émotion à une autre. [CGL](https://cgl.ethz.ch/publications/papers/paperWit24b.php)
- **La technique, d'après les résumés.**
  - GPT-4o et un Llama 3 affiné pour tenir le personnage.
  - Des conversations synthétiques : 71 par sujet, sur 62 sujets.
  - Un pilotage de la consigne par vecteurs et une mémoire pour la cohérence du récit.
  - Une voix Azure (Custom Neural Voice) entraînée sur 1 618 enregistrements d'un acteur.
  - Un avatar animé.
- **Ce qui le rapproche du projet.** Un personnage historique incarné, avec voix et visage, montré au public.
  Comme ici, il s'appuie sur Azure pour la voix.
- **Ce qui l'en distingue.** Le projet de l'ETH vise d'abord la crédibilité du personnage : constance,
  émotion, mémoire, animation. Le nôtre vise d'abord l'ancrage dans les sources : chaque phrase doit venir d'une
  lettre datée et renvoyer à sa page Gallica. Les résumés que nous avons lus ne mentionnent ni recherche dans
  les écrits d'Einstein ni évaluation avec des utilisateurs ; l'article complet reste à lire pour le vérifier.
- **Ce qu'on peut en retenir.**
  - **Pour l'avatar.** Le visage de Napoléon suit aujourd'hui les visèmes d'Azure (la bouche) et des animations
    choisies par balises (`[anim:]`). EmoSpaceTime montre comment ajouter une émotion au visage pendant la parole,
    sans toucher au texte, donc sans risque pour l'ancrage dans les lettres.
  - **Pour l'enquête utilisateurs (point 6 du plan ci-dessous).** L'étude de Kovačević et al. est un modèle de
    collecte longue : 99 personnes, trois semaines, émotions déclarées par l'utilisateur. Elle montre aussi que le
    visage s'anime peu face à un agent conversationnel : mesurer le ressenti par la caméra serait peu fiable, un
    questionnaire convient mieux à notre échelle.
  - **Pour la constance du personnage.** Leur travail complète la grille de Salerne, qui note aussi cette
    constance. Les deux études de personnalité donnent une méthode pour la mesurer autrement que par un expert :
    faire décrire Napoléon par les visiteurs, puis en tirer les dimensions par analyse factorielle. On pourrait
    comparer le Napoléon perçu au Napoléon de ses lettres.
  - **Une architecture proche de la nôtre.** Leur couche de personnalité réécrit la forme d'une réponse sans en
    changer le fond. C'est la séparation entre notre archiviste, qui décide du fond à partir des lettres, et notre
    narrateur, qui lui donne la voix de Napoléon. Leur évaluation de la confiance par 725 juges est un modèle pour
    mesurer ce que la voix du personnage ajoute, ou retire, à la confiance du visiteur.

## Critère par critère

| Critère | Pisacane (WOA 2026) | Napoléon par ses lettres |
|---|---|---|
| Ancrage dans les sources | 8 documents, surtout secondaires | environ 14 100 lettres de Napoléon, corrigées, datées, liées à Gallica |
| Contrainte temporelle | dans la consigne | consigne « printemps 1821 », recherche limitée à la période, 984 années corrigées |
| Versions de référence | 3 | 7 étapes cumulées et un témoin |
| Banc | 40 questions ; HCS détaillé sur 4 réponses | 37 questions × 8 versions, automatisé et rejouable |
| Vérification des citations | aucune | chaque citation cherchée mot pour mot dans le corpus |
| Juges humains | 1 par dimension | **aucun** |
| Constance du personnage | notée de 0 à 1 | **pas mesurée** |
| Statistiques | aucune | **aucune** (une seule passe) |
| Enquête utilisateurs | 52 personnes, descriptive | **aucune** |

Les deux études relèvent des difficultés que le projet traite déjà.
- **L'immersion** de l'étude du Maryland : la scène de Longwood, les cartes d'époque, les tableaux.
- **La garantie archivistique** : les liens Gallica vers la bonne page.
- **Le passage vers la démarche de chercheur** : la mémoire du visiteur et la carte des découvertes.
- **L'anachronisme** de l'étude de Salerne : la consigne « printemps 1821 » et la recherche limitée à la
  période.

**Le point clé.** Chez Pisacane, le modèle seul échoue : 0,10 d'exactitude et 95 % d'hallucination, parce que
le personnage est obscur et le modèle petit. Ici, gpt-4.1 connaît bien Napoléon : 5 bonnes réponses sur 12
aux questions de faits sans aucune source. L'apport du projet n'est donc pas de *savoir*, mais de *pouvoir
vérifier*. C'est la garantie archivistique de l'étude du Maryland, et c'est l'argument à mettre en avant.

## Les étapes du projet (banc du 29-30 novembre 2026)

Questions sans problème sur les 30 premières questions du banc ; même modèle de réponse (gpt-4.1) partout.
Chaque étape ajoute une seule évolution à la précédente.

| Étape | Questions sans problème | Lettres hors période | Citations introuvables |
|---|---:|---:|---:|
| 0 Modèle seul | 5/30 | (aucune lettre) | 1 |
| 1 RAG sur l'OCR brut | 3/30 | 80/150 | 9 |
| 2 Lettres corrigées | 6/30 | 55/150 | 7 |
| 3 Recherche limitée à la période | 18/30 | 11/150 | 9 |
| 4 Dates sûres | 19/30 | 6/150 | 4 |
| 5 Consigne et fiche | 21/30 | 14/150 | 5 |
| 6 Projet complet | 26/30 | 3/35 | 0 |

Le plus grand bond vient de la recherche limitée à la période de la question (de 6 à 18). La consigne règle
les anachronismes. L'archiviste apporte zéro citation inventée et les liens Gallica. Le détail est dans
`comparaison_etapes.md`.

## Graphe et vecteurs dans un même RAG : travaux existants

Le projet a deux bases : les passages vectorisés (`napoleon_clean.sqlite`) et le graphe de connaissances
(`napoleon_graphe.sqlite`, enrichi au fil des visites par `graphe_lu.sqlite`). Le but n'est pas que l'une batte
l'autre, mais qu'elles se complètent. D'autres travaux suivent la même voie ; on s'appuie sur eux.

### Combiner graphe et vecteurs

- **HybridRAG** (Sarmah et al., 2024). C'est l'article qui a donné son nom à l'approche : recherche dans un
  graphe et recherche vectorielle combinées, sur des transcriptions d'appels de résultats financiers.
  L'hybride fait mieux que chaque méthode seule. [arXiv 2408.04948](https://arxiv.org/abs/2408.04948)
- **LightRAG** (Université de Hong Kong). Il construit un graphe à partir du texte et cherche à deux niveaux :
  les entités d'un côté, les thèmes de l'autre. Le code est ouvert (HKUDS/LightRAG).
  [arXiv 2410.05779](https://arxiv.org/abs/2410.05779)
- **Ghanadian, Kamali, Tekieh (2026).** Un chatbot de littérature scientifique qui s'appuie sur une base
  vectorielle et sur un graphe, avec une comparaison des deux. [arXiv 2602.17856](https://arxiv.org/abs/2602.17856)
- **Nagori et al.** Un agent choisit, pour chaque question, entre le graphe (requêtes Cypher sur Neo4j) et une
  recherche dense et lexicale avec reclassement. C'est le plus proche de l'archiviste, qui choisit lui aussi
  ses outils. [arXiv 2508.05660](https://arxiv.org/abs/2508.05660)

### Appliqués aux archives historiques

- **Berlin, transports pendant la guerre froide** (Humboldt-Universität). Aucune méthode ne gagne sur tous les
  types de questions historiques. Les requêtes Cypher sont meilleures pour les faits et plus faibles pour
  l'interprétation. Orienter chaque question vers la méthode adaptée améliore les réponses. Le banc compte
  33 questions et six profils d'utilisateurs. [Zenodo](https://zenodo.org/records/17932734)
- **Bian, Puren, Cafiero**, *Leveraging Corpus Pre-Targeting to Enhance Graph-based RAG* (LaTeCH-CLfL 2026,
  atelier SIGHUM). Indexer tout un fonds d'archives en graphe coûte cher et souffre du bruit d'OCR. Ils ciblent
  donc d'abord une partie du corpus, différemment selon que la question demande un saut ou plusieurs.
  [ACL Anthology](https://aclanthology.org/2026.latechclfl-1.23)
- **EHRI, archives de la Shoah** (García-González, Xu, Bryant, RAGE-KG 2026). Ils comparent RAG, GraphRAG et MCP
  sur le graphe de l'EHRI. [CEUR vol. 4312](https://ceur-ws.org/Vol-4312/paper8.pdf)
- **Les Quatre Histoires chinoises** (Yang et al., 2025). Avec GraphRAG, DeepSeek passe de 0,08 à 0,19 de F1 en
  extraction de relations entre personnages. [arXiv 2506.15241](https://arxiv.org/abs/2506.15241)

### Graphes datés

- **TG-RAG.** Les liens sont horodatés : une même paire d'entités peut avoir des relations différentes selon
  l'époque. La recherche peut se limiter à une fenêtre de temps. [arXiv 2510.13590](https://arxiv.org/abs/2510.13590)
- **DyG-RAG.** Un graphe d'événements datés, parcouru dans l'ordre du temps.
  [arXiv 2507.13396](https://arxiv.org/abs/2507.13396)
- **T-GRAG** (questions temporelles sur des rapports annuels) et **HisGraphRAG** (histoire du Viêt Nam : entités
  en double, perte du contexte temporel) traitent des problèmes voisins.

### Notre approche

Les principes sont les mêmes : graphe et vecteurs se complètent, et un agent choisit la recherche adaptée à la
question, comme le recommande l'étude de Berlin. La répartition des rôles suit la règle du projet, « chaque mot
vient d'une lettre datée » :

- **Le graphe oriente** : qui est qui à telle date, quelles lettres relient deux personnes, dans quel ordre.
- **Les vecteurs et la lecture fournissent la preuve** : le texte de la lettre, sa date, sa page Gallica. Le
  narrateur ne parle que de ce texte.

Quatre choix propres au projet :

1. **Le temps vu depuis le récit.** Napoléon parle au printemps 1821 et raconte une période. La recherche se
   limite à cette période, comme la fenêtre de temps de TG-RAG.
2. **Des identités résolues par la date de la lettre.** Les titres et les fonctions viennent du registre
   (Wikidata) selon la date ; un titre n'est jamais pris pour un nom.
3. **Une preuve par relation.** Chaque relation lue porte une citation retrouvée mot pour mot dans la lettre.
4. **Un graphe qui grandit avec les visites.** La lecture en arrière-plan porte sur les lettres déjà servies. Le
   graphe se densifie là où vont les visiteurs, ce qui rejoint l'idée de pré-ciblage de Bian et al. : ne pas
   tout indexer d'emblée.

**État au 4 décembre 2026.** Les deux bases existent, mais l'archiviste ne consulte pas encore le graphe pour
répondre : le graphe sert à la mémoire du visiteur et à la recherche. Le prochain pas comporte trois éléments :
- un outil pour l'archiviste, du type `relations(entite, periode)` ou `lettres_de(entite, periode)` ;
- des identités au seuil de 95 % (86 % aujourd'hui) ;
- une étape de plus dans l'échelle (`compare_baseline.py`), avec des questions classées par type, sur le modèle
  de Berlin.

## Pour égaler leur rigueur, puis la dépasser

Les points 1 à 4 se font en code. Seuls le juge automatique et les passages multiples coûtent des appels
payants : chacun demande un accord et un budget avant d'être lancé. Les points 5 et 6 demandent des
personnes, et ce sont eux qui convaincront un relecteur.

1. **Reprendre leur HCS, mieux mesuré.**
   - Une grille ancrée à 0 / 0,5 / 1 pour chaque dimension, avec des exemples.
   - Deux évaluateurs humains au moins sur un échantillon, avec l'accord mesuré par l'alpha de
     Krippendorff.
   - Un juge automatique d'une autre famille que le modèle évalué, étalonné sur ces annotations : la même
     méthode que pour le registre du graphe (référence, échantillon de réglage, seuil).
2. **Ajouter leurs deux versions manquantes.** D'une part, la recherche sans le personnage : on répond à
   partir des lettres, sans jouer Napoléon. D'autre part, le personnage avec la fiche mais sans aucune
   recherche. On obtient leur protocole exact, plus les étapes.
3. **Calculer leurs métriques RAG** (fidélité, pertinence, précision des documents retrouvés, taux
   d'hallucination) sur toutes les réponses, pas sur 4.
4. **Rendre les chiffres défendables.**
   - Étiqueter les questions selon leurs quatre types, et monter à 100 au moins.
   - Faire 3 passages par version.
   - Calculer des intervalles de confiance par bootstrap.
   - Comparer les étapes question par question, sur les mêmes questions : test de McNemar pour
     réussi/échoué, de Wilcoxon pour les scores.
5. **Refaire l'étude du Maryland.** Cinq entretiens avec le prototype : un historien de l'époque
   napoléonienne, un archiviste ou un spécialiste de Gallica, un médiateur de musée (Malmaison, musée de
   l'Armée), un enseignant. Pensée à voix haute, guide d'entretien écrit, consentement à l'enregistrement,
   codage ouvert à deux codeurs.
6. **Faire l'enquête qu'ils n'ont pas faite.** Tirer au sort entre le projet et le témoin RAG, faire passer
   un test de connaissances avant et après, puis un questionnaire standard (UEQ-S). C'est le contrôle
   avant/après qu'ils renvoient à des travaux futurs.

## Limites de cette note

- **Banc incomplet.** Les étapes 1 à 5 portent sur 30 questions sur 37 : le banc a été arrêté par manque de
  mémoire. Les étapes 0 et 6 ont tourné le 29 novembre, les autres le 30.
- **Une seule passe, des contrôles par mots et par dates.** Un écart d'une ou deux questions entre deux
  étapes voisines n'est pas significatif ; les grands sauts (étapes 3, 5 et 6) le sont.
- **Deux faux échecs du projet**, dus au contrôle et non au système :
  - la tour Eiffel : « elle n'existait pas en mon temps » ne figurait pas parmi les formules attendues ;
  - une vraie lettre de 1802 sur le galvanisme, alors que le banc attendait zéro source.
- **Les notes sur 20 sont un jugement d'ensemble, pas une mesure.** Elles servent à situer le travail, pas à
  être publiées.

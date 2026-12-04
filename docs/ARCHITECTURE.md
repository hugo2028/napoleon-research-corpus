# Architecture technique

Cette page décrit comment le projet fonctionne de bout en bout : la fabrique du corpus, les bases, ce qui se passe
pendant un tour de conversation, le graphe de connaissances, l'interface et l'évaluation. Chaque partie renvoie à la
page qui la détaille.

**Une idée gouverne tout le reste : chaque mot que Napoléon prononce doit pouvoir être vérifié dans une lettre
datée.** Un modèle de langage sait déjà beaucoup de choses sur Napoléon ; ce que le projet ajoute, c'est la
possibilité de remonter de chaque phrase à sa source, jusqu'à la page de l'édition sur Gallica.

## 1. Vue d'ensemble

```mermaid
flowchart LR
  subgraph HL["Hors ligne : la fabrique du corpus"]
    S["Sources Gallica et Gutenberg<br/>56 fichiers"] --> X["Extraction<br/>52 001 passages"]
    X --> N["Nettoyage par IA<br/>et dates sûres"]
    N --> I["Index vectoriel<br/>text-embedding-3-small"]
    N --> G["Graphe de connaissances<br/>registre + Wikidata"]
  end
  subgraph SRV["Serveur"]
    API["API Python (Flask)<br/>archiviste + narrateur"]
    LEC["Lecture au fil des visites<br/>(arrière-plan)"]
    NODE["Serveur Node (Express)<br/>relais, jetons Azure"]
  end
  subgraph NAV["Navigateur"]
    UI["Salon de Longwood (three.js)<br/>avatar, voix, carte, mémoire"]
  end
  I --> API
  G --> API
  API --> LEC --> G
  UI <--> NODE <--> API
  NODE -.->|jeton 10 min| AZ["Azure Speech<br/>voix + visage 60 i/s"]
  UI <--> AZ
```

| Couche | Code | Rôle |
|---|---|---|
| Fabrique du corpus | `napoleon-corpus/`, `pipeline/extract_*.py`, `pipeline/llm_clean_corpus.py`, `scripts/fix_corpus_dates.py` | Extraire, corriger, dater, indexer (hors ligne, une fois) |
| Bases | `data/rag/*.sqlite` | Passages, vecteurs, Œuvres, graphe |
| API Python | `pipeline/napoleon_api.py`, `napoleon_archivist.py`, `napoleon_agent.py` | Choisir les sources, écrire la réponse, joindre les preuves |
| Graphe | `pipeline/napoleon_graphe.py`, `napoleon_entites.py`, `napoleon_lecture.py`, `graphe/` | Personnes, lieux, événements et leurs liens attestés |
| Serveur web | `web/server.js` | Relais vers l'API, jetons Azure, fichiers de l'application |
| Interface | `web/src/*.js` | Scène 3D, avatar, voix, sous-titres, carte, mémoire du visiteur |
| Jeu d'enquête | `pipeline/napoleon_enquete.py`, `web/src/enquete.js` | « Les liasses en désordre » : pièces tirées de la base, dates effacées, réponse vérifiée par script, sans modèle ([JEU_ENQUETE.md](JEU_ENQUETE.md)) |
| Défis de la conversation | `pipeline/napoleon_defis.py`, `web/src/defi.js` | Petits jeux (frise, estime, mot, tableau) proposés par l'archiviste et tirés des lettres servies, carte sous la réponse et loupe sur l'objet de la pièce, sans modèle ([JEU_MECANIQUES.md](JEU_MECANIQUES.md)) |
| Évaluation | `scripts/compare_baseline.py`, `baseline/`, `scripts/bench_sources.py`, `scripts/test_questions.py` | Mesurer chaque étape contre des versions de référence |

## 2. Hors ligne : du scan à la base

Détail complet : [CORPUS.md](CORPUS.md) (constitution) et [STRATEGIE.md](STRATEGIE.md) (stratégie des sources).

1. **Sources.** 50 volumes ou opuscules de Gallica (dont les 32 tomes de la *Correspondance* publiée sous
   Napoléon III) et 6 livres du Projet Gutenberg.
2. **Extraction.** 52 001 passages, chacun avec son titre, sa date écrite, son lieu et son destinataire quand ils
   existent (`napoleon-corpus/processed/passages/`).
3. **Nettoyage par IA**, en éditeur scientifique prudent : il vaut mieux rejeter un passage douteux que corriger ou
   inventer. Erreurs d'OCR corrigées, notes de l'éditeur retirées, date normalisée et justifiée. Le texte OCR
   d'origine est gardé à côté pour contrôle.
4. **Dates.** Calendrier républicain converti, années reconstituées seulement sur indices concordants. Correction a
   posteriori par le fil chronologique de chaque tome (984 années corrigées). Toute correction est consignée dans
   `napoleon-corpus/metadata/date_fixes.csv`. **Sans date sûre, un passage n'entre pas dans le récit.**
5. **Index.** Un vecteur `text-embedding-3-small` (1 536 dimensions) par passage, stocké dans SQLite à côté du
   texte. Il n'y a pas de base vectorielle séparée : la recherche est un produit scalaire en mémoire (numpy) sur
   environ 28 000 vecteurs, ce qui prend quelques millisecondes.
6. **Liens Gallica.** Pour chaque lettre des tomes 1 à 15, la page exacte de l'édition, lue dans les tables des
   matières de Gallica (`napoleon-corpus/metadata/gallica_pages.json`).

Une **version 2** de cette chaîne (nettoyer des lettres entières avant de les découper, et non l'inverse) est
décrite dans [PIPELINE_V2.md](PIPELINE_V2.md). Elle est en pause faute de budget ; la base actuelle reste en
service.

## 3. Les bases

| Base | Contenu (décembre 2026) | Rôle |
|---|---|---|
| `napoleon_clean.sqlite` | 28 322 passages datés, dont 27 400 de date sûre, et leurs vecteurs | Lettres, ordres, bulletins, proclamations : la source du récit |
| `napoleon_memoirs.sqlite` | 4 238 passages des *Œuvres de Napoléon Bonaparte* (éd. Panckoucke) | Contrepoint : écrits réunis après coup, jamais présentés comme souvenirs de Sainte-Hélène |
| `napoleon_graphe.sqlite` | 5 758 entités, 6 596 formes de noms, 21 953 documents, 22 540 mentions, 10 063 liens | Graphe du corpus, construit une fois |
| `graphe_lu.sqlite` | Relations lues dans les lettres pendant les visites | Superposé au graphe sans jamais le modifier |
| `agent_state.sqlite` | État des conversations du mode classique | Mode `AGENT_MODE=classique` seulement |

Seules `napoleon_clean.sqlite` et `napoleon_memoirs.sqlite` sont versionnées (Git LFS). Les autres se reconstruisent
avec les scripts.

## 4. Un tour de conversation

```mermaid
sequenceDiagram
  participant V as Visiteur
  participant W as Navigateur
  participant A as Archiviste (LLM à outils)
  participant B as Bases
  participant N as Narrateur (LLM)
  participant L as Lecture (arrière-plan)
  V->>W: question
  W->>A: POST /api/chat → /chat
  loop jusqu'à 14 appels d'outils
    A->>B: rechercher, lire_lettres, explorer_periode…
    B-->>A: extraits, scores, dates
  end
  A->>A: servir_tour ou repondre_librement
  A->>N: lettres entières, citations choisies, consigne, plan
  N-->>W: récit + balises [anim:] [cam:] [pause]
  W->>V: voix, visage, sous-titres, scène, sources Gallica
  A-)L: lettres jointes jamais lues
  L-)B: entités et relations, avec leur citation
```

Le tour se fait en **deux rôles séparés**, chacun avec son modèle (`AGENT_MODEL` et `LLM_MODEL`).

**L'archiviste** (`napoleon_archivist.py`) enquête. C'est un agent à outils : il appelle autant d'outils qu'il
lui en faut, jusqu'à 14 par tour (`AGENT_MAX_STEPS`). Il finit obligatoirement par l'un des deux outils qui
terminent le tour.

| Outil | Ce qu'il fait |
|---|---|
| `chronologie` | Grands événements de la vie de Napoléon, datés |
| `explorer_periode` | Lettres d'une période : nombre, répartition par mois et par type, destinataires fréquents, échantillon |
| `rechercher` | Recherche sémantique dans les lettres, les *Œuvres* et la fiche, avec seuil et limite qu'il choisit |
| `rechercher_mots` | Recherche exacte de mots ou d'expressions |
| `lire_lettres` | Texte des lettres candidates (6 au plus par appel) |
| `tirer_au_hasard` | 5 lettres jamais racontées, avec leur « phrase citable » |
| `memoires` | Recherche dans les *Œuvres*, avec filtre de dates |
| `tableaux` | Catalogue d'œuvres d'art à montrer sur le chevalet (beaucoup sont postérieures à 1821 : pour le visiteur seulement) |
| `fiche_personnelle` | Ce que Napoléon sait de sa propre vie au printemps 1821 ; elle oriente l'archiviste, ses faits ne vont jamais au narrateur |
| `fixer_plan` | Plan du récit en chapitres et en « moments », avec deux variantes possibles par moment |
| `servir_tour` | Termine le tour : chapitre, 1 à 3 lettres, passages des *Œuvres*, deux pistes à proposer, mise en scène |
| `repondre_librement` | Termine le tour hors du récit guidé : salut, question hors sujet, conversation libre |

Les deux outils de fin portent aussi la **mise en scène** : temps derrière la fenêtre, région de la carte murale,
éclairage, tableau à montrer. Ils pilotent la scène sans que le narrateur ait à y penser.

**Le narrateur** (`SYSTEM_PROMPT` dans `napoleon_agent.py`) raconte. Il reçoit les lettres entières (une longue
lettre découpée en plusieurs passages est réunie), les « citations choisies » et la consigne de l'archiviste. Ses
règles :
- il vit au printemps 1821 et ignore tout ce qui suit, y compris sa mort ;
- il ne dit aucun fait, nom, chiffre ou date absent des sources fournies ;
- il fait entendre ses propres mots entre « » tels quels, une seule fois chacun ;
- quand aucune lettre ne couvre la question, il le dit en personnage plutôt que de raconter de mémoire.

Il annote sa réponse de balises que l'interface consomme : gestes de l'avatar `[anim:…]`, plans de caméra `[cam:…]`,
respirations `[pause]`.

**La réponse** (`napoleon_api.py`, `/chat`) joint au texte tout ce qui permet de le vérifier :
- les lettres utilisées, entières, avec leur date et le lien vers leur page sur Gallica ;
- les passages des *Œuvres* utilisés ;
- les faits de la fiche quand il y en a, présentés comme ne venant d'aucun document ;
- une note qui situe la période dans la correspondance, y compris les trous (« aucune lettre conservée du… au… »).

L'historique gardé pour les tours suivants ne contient que les questions et les réponses, pas les lettres, pour que
les longues conversations restent légères.

## 5. Le graphe et la mémoire du visiteur

Détail : [MEMOIRE.md](MEMOIRE.md), protocole de lecture : [graphe/PROTOCOLE.md](../graphe/PROTOCOLE.md).

- **Le graphe du corpus** est construit une fois à partir d'un registre d'entités (rapproché de Wikidata), des
  mentions dans les documents et des liens de co-citation.
- **La lecture au fil des visites** (`napoleon_lecture.py`) le complète. Chaque lettre jointe à une réponse et pas
  encore lue est lue une fois, en arrière-plan, par un modèle peu coûteux : environ 0,001 $ par lettre, avec un
  plafond par jour (`LECTURE_PLAFOND_JOUR`, 0,20 $ par défaut). Les relations trouvées, chacune avec sa citation
  exacte, vont dans `graphe_lu.sqlite`, superposé au graphe par des vues temporaires. Une identité douteuse n'est
  pas ajoutée : une identité fausse est pire que pas d'identité.
- **La mémoire du visiteur** reste dans son navigateur (`localStorage`). Le serveur ne garde rien et il n'y a pas
  de compte. Elle se présente comme une carte en bulles (`d3-force`) que le visiteur débloque au fil des récits.

## 6. L'interface

Détail : [SCENE.md](SCENE.md).

- **La scène.** Le salon de Longwood, modélisé et éclairé dans Blender (`scripts/build_longwood_scene.py`), affiché
  avec three.js. Météo, lumière, carte d'époque calibrée sur sa graticule, tableau sur le chevalet, lettres sur le
  bureau et plans de bataille sur l'échiquier sont pilotés par l'archiviste. Une version allégée existe pour les
  téléphones.
- **L'avatar.** Un modèle 3D animé (gestes et postures Mixamo). Son animation faciale vient d'Azure Speech :
  55 valeurs d'expression par image, 60 images par seconde, synchronisées avec la voix. Le modèle est sous licence :
  il n'est dans aucun dépôt public.
- **La voix.** Azure Speech, phrase par phrase, pour que Napoléon commence vite à parler. En ligne, le navigateur
  reçoit un jeton de 10 minutes, jamais la clé. Sans Azure, la voix du navigateur prend le relais.
- **La lecture.** Sous-titres qui suivent la voix ; noms cliquables qui mettent la voix en pause et ouvrent leur
  fiche ; 25 langues.
- **Le point de vue.** Une mention permanente, sous le titre du dialogue, rappelle que Napoléon ne parle que d'après
  ses propres lettres : c'est son point de vue, pas le jugement de l'histoire (décision du 3 décembre 2026, qui vaut
  aussi pour les sujets graves).
- **Le jeu d'enquête** (prototype, [JEU_ENQUETE.md](JEU_ENQUETE.md)). Bouton « Enquête » et entrée « Le bureau » du
  menu de la pièce. `POST /enquete/nouvelle` tire une pièce (lettre de date confirmée par son en-tête, dates
  effacées puis contrôlées) ; `POST /enquete/verifier` compare la réponse à la clé, gardée dans un jeton chiffré et
  signé, puis révèle la lettre entière et son lien Gallica. Aucun appel de modèle.
- **Les défis de la conversation** ([JEU_MECANIQUES.md](JEU_MECANIQUES.md)). L'archiviste peut proposer un petit
  jeu (champ `defi` de `servir_tour` / `repondre_librement`) ; `napoleon_api.py` le fabrique à partir des lettres
  servies (`napoleon_defis.py` : frise, estime, mot, tableau), sous une règle de fréquence ; le narrateur l'amène en
  une phrase. L'interface pose une carte sous la réponse et une loupe sur l'objet de la pièce qui le porte
  (`web/src/defi.js`). `POST /defi/nouveau`, `POST /defi/verifier` : aucun appel de modèle.

## 7. Modèles et réglages

| Rôle | Variable | Défaut du code |
|---|---|---|
| Archiviste | `AGENT_MODEL` | `gpt-4.1-mini` |
| Narrateur | `LLM_MODEL` | `gpt-4.1-mini` |
| Recherche sémantique | (fixé dans le code) | `text-embedding-3-small`, le modèle qui a servi à indexer la base |
| Lecture des lettres pour le graphe | `LECTURE_MODELE` | `gpt-6-luna` |
| Voix et visage | `AZURE_SPEECH_KEY`, `AZURE_SPEECH_REGION` | Azure Speech |
| Mode de récit | `AGENT_MODE` | `autonome` (archiviste à outils) ; `classique` pour l'ancien pipeline |

Le connecteur (`pipeline/llm_connector.py`) accepte toute API compatible OpenAI, y compris un modèle local.

## 8. Évaluation

Détail : [ETAPES.md](ETAPES.md) et `docs/evaluations/`.

- **Le banc par étapes** (`scripts/compare_baseline.py`). Il rejoue le projet de « modèle seul » à « projet
  complet », une évolution à la fois, sur les mêmes questions et avec le même modèle de réponse : modèle seul,
  RAG sur l'OCR brut, lettres corrigées, recherche datée, dates sûres, consigne et fiche, projet complet. Les
  versions intermédiaires sont dans `baseline/`.
- **Les contrôles.** Faits attendus et mots interdits (anachronismes), lettres hors de la période demandée, liens
  Gallica, et **chaque citation entre « » cherchée mot pour mot dans le corpus**.
- **Les bancs plus anciens** : `scripts/bench_sources.py` (période des sources servies par l'archiviste) et
  `scripts/test_questions.py` (questions de faits et d'anachronisme).
- **La place dans la littérature** : [evaluations/comparaison_litterature.md](evaluations/comparaison_litterature.md).

## 9. Ce qui est public, et où

| Dépôt | Contenu |
|---|---|
| Privé (source unique) | Tout, y compris le modèle 3D et le déploiement |
| Recherche (`napoleon-research-corpus`) | Corpus et sa fabrique, pipeline, graphe et protocole, évaluations, cette page |
| Application (`napoleon-story-talking`) | L'API, l'interface et la scène, sans le modèle 3D |

`scripts/sync_public.py` recopie vers chaque dépôt public les fichiers de sa liste, et seulement des fichiers suivis
par git. L'API web (`pipeline/napoleon_api.py`) et l'interface (`web/`) ne sont pas dans le dépôt recherche : on y
trouve le moteur (archiviste, narrateur, graphe) et les résultats de l'étape « projet complet », mais pas de quoi
lancer l'application.

## 10. Limites connues

- **Les passages viennent d'un découpage antérieur au nettoyage.** Les lettres ont été coupées en morceaux de
  200 mots avant d'être nettoyées : des lettres ont été perdues ou amputées, en partie réparées en novembre et
  décembre 2026. La version 2 corrige la cause ([V2_NETTOYAGE_BILAN.md](V2_NETTOYAGE_BILAN.md)).
- **Le temps de réponse.** Une vingtaine de secondes par tour, dues aux appels d'outils de l'archiviste.
- **La couverture inégale.** Avant 1796, l'île d'Elbe et la fin de 1815 sont pauvres en lettres. Les notes à
  l'écran signalent les trous ; Napoléon n'en dit rien ([COUVERTURE.md](COUVERTURE.md)).
- **Pas encore d'évaluation humaine.** Les mesures actuelles sont automatiques (mots, dates, citations) ; la place de
  ce qui manque est décrite dans [evaluations/comparaison_litterature.md](evaluations/comparaison_litterature.md).

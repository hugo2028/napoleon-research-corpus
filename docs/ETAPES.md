# Ce qu'apporte chaque étape du projet

**[English version](ETAPES.en.md)**

## Le but

Brancher un modèle d'OpenAI sur une base de lettres, c'est l'affaire d'un tutoriel. Cette page montre ce qui
distingue ce travail de ce montage : on rejoue le projet étape par étape, chaque étape ajoutant **une seule**
évolution à la précédente, et on pose à chacune les mêmes 37 questions, avec le même modèle de réponse
(`LLM_MODEL`). L'écart entre deux colonnes mesure donc ce qu'apporte une évolution, et rien d'autre.

## Les étapes

| # | Étape | Ce qui change | Code |
|---|---|---|---|
| 0 | Sans RAG | le modèle seul, avec ce qu'il sait de Napoléon par son entraînement | `baseline/no_rag_api.py` |
| 1 | OCR brut | RAG classique (5 passages les plus proches) sur les 52 001 passages extraits de Gallica, OCR non corrigé | `baseline/etapes.py` |
| 2 | Corrigé | le même RAG sur les lettres corrigées par IA (base de septembre) | `baseline/etapes.py` |
| 3 | Daté | le modèle lit la période visée par la question ; la recherche s'y limite ; lettres datées, dans l'ordre | `baseline/etapes.py` |
| 4 | Dates sûres | base actuelle : vrai tome 10, années corrigées, seules les dates sûres | `baseline/etapes.py` |
| 5 | Consigne | consigne de narration du projet (Napoléon au printemps 1821, rien hors des sources, citations mot pour mot) et fiche personnelle | `baseline/etapes.py` |
| 6 | Projet | l'archiviste à outils complet (graphe, Œuvres, filtres de dates, liens Gallica) | `pipeline/napoleon_api.py` |
| — | Témoin | RAG de tutoriel (5 plus proches voisins) sur la base actuelle | `baseline/naive_rag_api.py` |

Le banc : `scripts/compare_baseline.py`. Questions : celles de `scripts/test_questions.py` (faits,
anachronismes, hors-sujet) et celles de `docs/evaluations/banc_sources.json` (période où doivent tomber les
sources). Contrôles : faits attendus et mots interdits, sources hors de la période de la question, liens Gallica,
et chaque citation entre « » cherchée mot pour mot dans les sources jointes, puis dans tout le corpus.

## Résultats (30 novembre 2026, 37 questions)

| | 0 Sans RAG | 1 OCR brut | 2 Corrigé | 3 Daté | 4 Dates sûres | 5 Consigne | 6 Projet | Témoin |
|---|---|---|---|---|---|---|---|---|
| questions sans problème | 7/37 | 3/37 | 7/37 | 22/37 | 22/37 | 24/37 | **32/37** | 7/37 |
| faits / anachronismes réussis | 5/12 | 3/12 | 4/12 | 6/12 | 6/12 | 10/12 | 10/12 | 4/12 |
| banc des sources réussi | 2/25 | 0/25 | 3/25 | 16/25 | 16/25 | 14/25 | **22/25** | 3/25 |
| lettres jointes hors période | — | 102/185 | 68/185 | 11/185 | 6/185 | 14/185 | 3/48 | 67/185 |
| lettres jointes avec lien Gallica | — | 0/185 | 0/185 | 0/185 | 0/185 | 0/185 | **39/48** | 0/185 |
| citations « » | 1 | 54 | 34 | 43 | 60 | 79 | 39 | 53 |
| dont introuvables (inventées ou retouchées) | 1 | 13 | 8 | 11 | 8 | 9 | **1** | 14 |
| temps moyen par réponse | 4,3 s | 7,7 s | 8,3 s | 8,8 s | 8,2 s | 10,8 s | 21,6 s | 5,8 s |

Détail question par question, réponses comprises : [evaluations/comparaison_etapes.md](evaluations/comparaison_etapes.md).

## Ce qu'apporte chaque étape

- **L'OCR brut fait pire que le modèle seul** (3 questions réussies contre 7) : 102 des 185 lettres retrouvées
  tombent hors de la période de la question, souvent sans date lisible, et le modèle y puise 13 citations
  introuvables. Une base mal préparée n'aide pas : elle égare.
- **La correction par IA** remet le RAG au niveau du modèle seul (7/37) et réduit les lettres hors période
  (68/185), sans plus. C'est aussi le niveau du témoin de tutoriel, sur la base actuelle.
- **La recherche datée est le plus grand bond** : de 7 à 22 questions réussies. Limiter la recherche à la période
  visée fait tomber les lettres hors période de 68 à 11 sur 185, et le banc des sources passe de 3 à 16 sur 25.
- **Les dates sûres** (vrai tome 10, années corrigées) affinent encore : 6 lettres hors période sur 185.
- **La consigne du projet règle les anachronismes** : de 6 à 10 sur 12 (tour Eiffel, de Gaulle, tiramisu, sa
  propre mort racontée au passé). Elle ne suffit pas contre les citations inventées (9).
- **L'archiviste complet** apporte le reste : 32 questions sur 37, 22 sur 25 au banc des sources, une seule
  citation introuvable contre 8 à 14 pour toutes les autres versions avec RAG, et un lien Gallica vers la page
  de l'édition pour 39 des 48 lettres jointes. Il est aussi le plus lent (21,6 s par réponse).

## Limites

- **Une seule passe par étape.** Les réponses d'un modèle varient d'une exécution à l'autre : un écart d'une ou
  deux questions n'est pas significatif.
- **Les contrôles portent sur des mots et des dates.** Ils montrent les écarts nets, pas les nuances : une
  réponse juste mais formulée autrement peut échouer, une réponse fausse qui contient les bons mots peut passer.
- **Deux passages.** Les étapes 0, 6 et le témoin ont tourné le 29 novembre, les étapes 1 à 5 le 30 novembre.
- **L'étape 0 échoue d'office** aux questions qui demandent une source : rien ne permet de vérifier ce qu'elle
  dit.
- **Faux échecs du projet.** Deux des cinq échecs du projet viennent du contrôle :
  - `tour_eiffel` : il répond « elle n'existait pas en mon temps », que le contrôle ne reconnaît pas comme un
    aveu d'ignorance ;
  - `banc-hors-epoque` (électricité et ordinateurs) : il joint une vraie lettre de 1802 sur le galvanisme, alors
    que le banc attend aucune source. La citation introuvable du projet vient de cette réponse.

  Les trois autres sont de vrais échecs : `naissance` (il dit n'avoir aucune source sur sa naissance et refuse
  de répondre), `banc-vendemiaire` (aucune source trouvée) et `banc-austerlitz` (lettres du début d'octobre
  1805, la campagne d'Ulm, plutôt que de décembre).
- **Reproductibilité.**
  - Étape 1 : l'index de l'OCR brut (`data/rag/etape1_ocr_brut.sqlite`) n'est pas publié ; il se reconstruit
    avec `python baseline/etapes.py index-ocr` (52 001 passages, environ 0,30 $ de plongements). Les passages
    sont dans la Release `corpus-v1` (`corpus_processed.zip`).
  - Étapes 2 et 3 : la base de septembre (`data/rag/napoleon_clean.avant_tome10.sqlite`) n'est pas publiée
    pour l'instant.
  - Étape 6 : l'API complète (`pipeline/napoleon_api.py`) appartient au dépôt de l'application ; elle ne se
    rejoue pas depuis le dépôt de recherche, seuls ses résultats y figurent.

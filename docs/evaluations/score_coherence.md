# Un score de cohérence de récit fondé sur la chronologie

Note du 3 décembre 2026. Elle définit le **score de cohérence de récit (SCR)**, le situe face aux métriques publiées
et donne ses premiers résultats. Ils sont obtenus sans aucun appel payant, sur les réponses déjà enregistrées du
banc des étapes. Elle chiffre ensuite les passes payantes qui restent à faire.

- **Code :** `scripts/score_coherence.py`.
- **Résultats détaillés :** [score_coherence_resultats.md](score_coherence_resultats.md).
- **Scénarios à plusieurs tours :** [scenarios_conversations.json](scenarios_conversations.json).

## Pourquoi ce score

Le HCS de l'étude sur Pisacane ([comparaison_litterature.md](comparaison_litterature.md)) note la « cohérence
temporelle » par un expert, de 0 à 1, sur 4 réponses. Le projet a ce que leur système n'a pas : des lettres
datées, un narrateur fixé au printemps 1821, une recherche limitée à la période et des plans en chapitres. Cela
permet de **mesurer la cohérence chronologique par des règles** :
- sur toutes les réponses ;
- à chaque étape ;
- sans juge et sans coût ;
- de façon rejouable.

Le score ne dit pas si le récit est beau ou juste en tout point. Il dit si sa chronologie tient : face à la
question, face aux documents joints et face à l'horizon de 1821.

## Définition

Chaque composante vaut de 0 à 1 par réponse. Elle est « sans objet » quand elle ne s'applique pas : pas de
période attendue, pas de date dite, pas de citation.

| | Composante | Calcul | Sans objet si |
|---|---|---|---|
| **S** | Sources dans la période | Part des documents joints (lettres, passages datés des *Œuvres* ; pas la fiche) datés dans la période de la question. Un document sans date lisible compte hors période. Si aucune source ne doit exister : 1 sans source, 0 avec. S'il en faut une et qu'il n'y en a pas : 0. | la question n'attend rien sur les sources |
| **D** | Dates dites dans la période | Part des années prononcées qui tombent dans la période, à ± 1 an. « 1500 hommes » ne compte pas comme une année. | pas de période, ou aucune année dite |
| **V** | Dates adossées aux sources | Part des dates précises prononcées (jour et mois) portées par un document joint, à ± 3 jours. L'année vient de la date elle-même, sinon de la dernière année prononcée avant, sinon de la période si elle tient en un an. Un document daté d'un mois couvre ce mois ; une année seule ne porte rien. Sans document joint : 0. | aucune date précise dite |
| **O** | Ordre chronologique | Part des paires de dates précises consécutives (dans l'ordre du récit) qui ne reculent pas de plus d'un jour | moins de 3 dates précises |
| **H** | Horizon de 1821 | 0 si la réponse prononce une année après 1821 ou une date après le 4 mai 1821 ; sinon 1 | jamais |
| **C** | Citations fidèles | Pour chaque « … » de 6 mots ou plus : 1 si elle est dans les sources jointes, 0,5 si elle est ailleurs dans le corpus, 0 si elle est introuvable. Même contrôle que `compare_baseline.py`. | aucune citation |
| **M** | Continuité (conversation à plusieurs tours) | Moyenne de deux parts : la date médiane des documents ne recule pas d'un tour au suivant dans un même épisode ; aucune lettre ni citation n'est resservie | une seule question |
| **G** | Cohérence avec le graphe | **Crochet, pas encore écrit** (voir plus bas) | toujours, pour l'instant |

**SCR = moyenne des composantes qui s'appliquent à la réponse**, puis moyenne sur les questions. L'intervalle de
confiance à 95 % est obtenu par bootstrap sur les questions (2 000 tirages).

D'une étape à la suivante, sur les mêmes questions :
- test de Wilcoxon apparié sur le SCR ;
- test de McNemar exact sur « question sans problème » du banc existant.

### Lire S, D et V ensemble

- **D** mesure si la chronologie racontée est juste par rapport à la question. Le modèle seul y réussit déjà
  (0,98) : gpt-4.1 connaît les dates de Napoléon.
- **V** mesure si cette chronologie est **vérifiable** : une date dite est-elle portée par un document montré au
  visiteur ? C'est la « garantie archivistique » de l'étude du Maryland, mise en chiffre.

### Le crochet du graphe (G)

`c_graphe` dans `scripts/score_coherence.py` est déjà inscrit dans `COMPOSANTES`. Pour la brancher, il suffira
d'écrire la fonction, sans rien changer d'autre. Le SCR la prendra en compte dès qu'elle renverra un nombre.

Ce qu'elle devra contrôler, avec `napoleon_graphe.sqlite` et `graphe_lu.sqlite` :
- une personne nommée dans la réponse est vivante, et porte le titre ou la fonction dits, à la date du récit
  (mêmes titres datés que les destinataires) ;
- un lien affirmé entre deux entités (« j'écris à Berthier », « Soult à Pratzen ») est attesté par une lettre
  du graphe à une date compatible.

On rejouera ensuite le même banc avec G, pour mesurer ce qu'ajoute la méthode du graphe.

## Ce que l'on peut comparer à la littérature

Les références ont été vérifiées dans les actes : ACL Anthology, CEUR-WS, arXiv. Aucune comparaison de chiffres
n'est directe : les corpus, les langues et les juges diffèrent. C'est la **définition** que l'on aligne, pas
la valeur.

| Métrique publiée | Ce qu'elle mesure | Ce que le projet calcule | Comparabilité |
|---|---|---|---|
| HCS, dimension T, « cohérence temporelle » (Clarizia et al., WOA 2026, [CEUR-WS 4307](https://ceur-ws.org/Vol-4307/paper16.pdf)) | Expert, de 0 à 1 | S, D, O, H par règles | Même intention ; échelle et juge différents. Un étalonnage sur des notes humaines est nécessaire pour mettre les deux sur une même échelle. |
| HCS, dimension F, exactitude factuelle | Expert | En partie V et C, plus les faits attendus de `test_questions.py` | Partiel : pas de décomposition en faits |
| HCS, dimension P, constance du personnage | Expert | **Rien** (juge payant, voir plus bas) | — |
| Fidélité de RAGAS (Es et al., [EACL 2024 démo](https://aclanthology.org/2024.eacl-demo.16)) | Un modèle découpe la réponse en énoncés et vérifie chacun contre le contexte retrouvé | C (citations) et V (dates) : un sous-ensemble strict, contrôlé mot pour mot | Plus strict sur ce qu'il couvre, mais ne couvre que les citations et les dates. La fidélité complète demande un juge payant. |
| Qualité des citations d'ALCE (Gao et al., [EMNLP 2023](https://arxiv.org/abs/2305.14627)) | Les citations soutiennent-elles les énoncés (rappel), et sont-elles utiles (précision) ; contrôlé par un modèle d'implication | C « dans les sources jointes » ≈ précision pour les citations ; V ≈ rappel pour les dates | ALCE juge des énoncés par implication textuelle, nous des chaînes exactes |
| FActScore (Min et al., [EMNLP 2023](https://arxiv.org/abs/2305.14251)) | Part des faits atomiques soutenus par une source de connaissance | V est un FActScore réduit aux dates, avec les lettres jointes pour source | Même logique de précision, sur un seul type de fait |
| TimeChara (Ahn et al., [ACL 2024 Findings](https://aclanthology.org/2024.findings-acl.197)) | Hallucination « à un point du temps » : le personnage ne doit pas savoir ce qui suit son moment de l'histoire (10 895 cas, juge automatique) | H, plus les questions d'anachronisme du banc (tour Eiffel, de Gaulle, téléphone, tiramisu, sa mort) | Notre point du temps est fixe (printemps 1821) et contrôlé par règles. Le banc n'a que 5 questions de ce type : en ajouter (voir le plan). |
| CharacterEval (Tu et al., [ACL 2024](https://aclanthology.org/2024.acl-long.638)) | Constance du personnage dans des dialogues à plusieurs tours, avec un modèle de récompense | **Rien** | — |
| LoCoMo (Maharana et al., [ACL 2024](https://aclanthology.org/2024.acl-long.747)) | Mémoire sur de très longues conversations, raisonnement temporel compris (environ 300 tours) | M, sur 4 tours | Même famille de question, à une échelle bien plus petite |

**En bref.**
- **Déjà calculé, sans coût :**
  - l'équivalent par règles de la dimension T du HCS ;
  - une forme stricte de la fidélité (RAGAS) et de la qualité des citations (ALCE), limitée aux citations et aux
    dates ;
  - un FActScore réduit aux dates ;
  - l'horizon temporel (TimeChara).
- **Il manque deux choses :**
  - la constance du personnage (HCS P, CharacterEval), qui demande un juge ;
  - la fidélité complète par énoncés (RAGAS, ALCE), qui en demande un aussi.

## Premiers résultats, sans aucun appel payant

Ils portent sur les réponses du banc des étapes du 29 et du 30 novembre (`comparaison_etapes.json`) : 37 questions,
une passe, le même modèle de réponse (gpt-4.1). Le détail question par question se trouve dans
[score_coherence_resultats.md](score_coherence_resultats.md).

| | 0 Sans RAG | 1 OCR brut | 2 Corrigé | 3 Daté | 4 Dates sûres | 5 Consigne | 6 Projet | Témoin |
|---|---|---|---|---|---|---|---|---|
| S sources dans la période | 0,07 | 0,20 | 0,44 | 0,85 | 0,89 | 0,83 | 0,89 | 0,45 |
| D dates dites dans la période | 0,98 | 0,97 | 0,94 | 1,00 | 0,98 | 0,97 | 1,00 | 0,81 |
| V dates adossées aux sources | 0,00 | 0,00 | 0,50 | 0,63 | 0,57 | 0,67 | 0,69 | 0,40 |
| O ordre chronologique | 0,75 (4) | 0,69 (5) | 0,86 (5) | 0,73 (9) | 0,64 (11) | 0,77 (12) | 0,90 (5) | 0,70 (3) |
| H horizon de 1821 | 0,97 | 0,97 | 0,97 | 0,97 | 0,97 | 1,00 | 1,00 | 1,00 |
| C citations fidèles | 0,00 (1) | 0,76 | 0,73 | 0,73 | 0,86 | 0,88 | **0,98** | 0,78 |
| **SCR** | 0,61 | 0,64 | 0,73 | 0,82 | 0,84 | 0,85 | **0,91** | 0,73 |
| IC 95 % | 0,54–0,68 | 0,59–0,70 | 0,66–0,79 | 0,75–0,88 | 0,78–0,90 | 0,78–0,90 | 0,86–0,95 | 0,67–0,80 |

Entre parenthèses : le nombre de réponses où la composante s'applique, quand il est petit.

**D'une étape à la suivante** (Wilcoxon apparié sur le SCR) :

| Passage | Écart | p |
|---|---|---|
| OCR brut → corrigé | +0,08 | 0,002 |
| Corrigé → daté | +0,09 | 0,011 |
| Consigne → projet | +0,06 | 0,015 |
| Daté → dates sûres | +0,03 | 0,58 |
| Dates sûres → consigne | +0,00 | 0,92 |

Ces deux derniers écarts ne sont pas significatifs. Le témoin, qui utilise la même base que l'étape 4 sans
filtre de période, perd 0,11 (p = 0,010).

**Ce qu'on en apprend :**
- **Le SCR suit l'échelle du banc existant** (0,61 → 0,91). Les mêmes étapes y font les grands sauts : la
  correction, la recherche datée, l'archiviste. C'est une validation de cohérence entre deux mesures
  indépendantes, pas une preuve.
- **La consigne règle l'horizon.** Sans elle, la question « Comment êtes-vous mort ? » fait dire « 5 mai 1821 »
  aux étapes 0 à 4. H passe à 1,00 dès l'étape 5. Son SCR global ne bouge pas, parce que H ne change que sur une
  question.
- **Le point faible nouveau est V.** Même dans le projet, en moyenne 31 % des dates précises que dit Napoléon ne sont
  portées par aucun document joint. Elles viennent de sa mémoire de modèle ou de la fiche : « je suis né le
  15 août 1769 ». Le banc existant ne le voyait pas. C'est le premier levier que le SCR désigne.
- **O ne s'applique qu'à peu de réponses** (12 au plus sur 37) : en une question, le récit cite rarement trois
  dates. La conversation à plusieurs tours (M) est là pour cela.
- **Les rapports du 24 novembre** (`data/tests/questions_*.json`, projet seul) se relisent aussi avec
  `--rapport` : SCR de 0,82 et 0,88. Leur C est sous-estimé, car ils ne gardent que les 100 premiers caractères
  des sources : on ne peut pas les comparer au banc des étapes.

## Limites

- **Des règles, pas un jugement.**
  - Les dates sont lues en français et en anglais (« 2 décembre 1805 », « le 1er octobre », « December 2, 1805 »).
  - Le calendrier républicain (« 18 brumaire ») et les dates relatives (« le lendemain ») ne sont pas lus.
  - Une année de contexte légitime (« l'anniversaire de mon couronnement, en 1804 ») peut coûter un peu de D :
    la tolérance de ± 1 an en couvre l'essentiel.
- **La composition varie d'une réponse à l'autre.** Le SCR moyenne les composantes qui s'appliquent : 3,1 par
  réponse pour le modèle seul, 4,1 à 4,4 pour les étapes 5 et 6. Il faut lire les composantes, pas seulement le
  total.
- **Une seule passe.** Les p-valeurs disent que l'écart dépasse le hasard du choix des questions, pas celui des
  tirages du modèle : il faut 3 passes (voir le plan).
- **La base a changé depuis le banc.** Elle a été reprise le 1er décembre : rejouer les étapes 4 à 6 aujourd'hui
  ne mesurerait pas exactement la même chose.

## Ce qui reste à faire : les passes payantes, chiffrées

Rien n'a été lancé. Chaque passe attend un accord, avec un plafond.

**Prix** (tableau `PRIX` de `graphe/scripts/lecture_simple.py`, en $ par million de jetons, entrée / sortie) :
gpt-4.1 2,00 / 8,00, gpt-4.1-mini 0,40 / 1,60.

**Modèles :** narrateur `LLM_MODEL` = gpt-4.1 (`.env`) ; archiviste `AGENT_MODEL`, non défini dans `.env`, donc
gpt-4.1-mini (défaut du code).

**Coût par tour : une estimation, pas une mesure.** L'API ne journalise pas les jetons.
- **Étapes 1 à 5 et témoin : environ 0,015 $.** Environ 4 000 jetons en entrée, et la longueur moyenne mesurée des
  réponses du banc, 1 800 à 2 200 caractères, soit environ 500 jetons en sortie.
- **Projet : environ 0,06 $**, avec une marge plausible de 0,04 à 0,10 $. Plusieurs appels de l'archiviste
  (gpt-4.1-mini) et le narrateur (gpt-4.1) qui reçoit les lettres entières.
- **Première passe à faire : une mesure.** Lancer un seul scénario sur le projet (environ 0,24 $) et relever le
  coût réel sur la page d'usage d'OpenAI avant de lancer le reste.

| Passe | Contenu | Serveurs à lancer | Estimation |
|---|---|---|---|
| **A0. Mesure** | 1 scénario × 4 tours, projet : `--interroger projet=http://localhost:5001 --scenarios austerlitz --plafond 0.30 --oui` | `pipeline/napoleon_api.py` (5001) | ≈ 0,24 $ |
| **A. Conversations (M)** | 8 scénarios × 4 tours : projet, étape 5 et témoin (`--interroger projet=http://localhost:5001 --interroger consigne=http://localhost:5004/consigne --interroger temoin=http://localhost:5002 --plafond 3.50 --oui`) | 5001, `baseline/etapes.py` (5004), `baseline/naive_rag_api.py` (5002) | ≈ 1,92 + 0,48 + 0,48 = **2,9 $** |
| **B. Trois passes** | 2 passes de plus du banc des étapes (37 questions × 8 versions) : intervalles sur les tirages du modèle | les quatre API du banc (5001 à 5004) | ≈ 5,7 $ par passe, soit **11,4 $** |
| **C. Point du temps** | Environ 20 questions de plus, à la manière de TimeChara : retour des cendres, Louis-Philippe, chemin de fer, 1830, 1848… Une passe de l'échelle. | idem | ≈ **3,1 $** |
| **D. Juge (optionnel)** | Constance du personnage (HCS P) et fidélité complète (RAGAS), sur les 296 réponses d'une passe | aucun | ≈ 0,45 $ avec gpt-4.1-mini. La note de comparaison recommande un juge d'une autre famille ; son prix n'est pas dans le code, donc **inconnu**. |

**Plafonds suggérés :**

| Étape | Plafond |
|---|---|
| A0 | 0,30 $ |
| A | 3,50 $ |
| C | 4 $ |
| B | 12 $ |
| **Total** | **≈ 20 $** |

On peut s'arrêter après chacune.
- **Ordre conseillé :** A0, A, C, puis B, parce que B coûte le plus et ne sert qu'à resserrer les intervalles.
- **Étape 1 :** elle demande `data/rag/etape1_ocr_brut.sqlite` (présent en local).
- **Étapes 2 et 3 :** elles demandent la base de septembre (`napoleon_clean.avant_tome10.sqlite`, présente).

**Ce que le code ne fera jamais à votre place :** joindre des juges humains. C'est l'étalonnage du juge (D) et
l'accord entre évaluateurs (alpha de Krippendorff) de [comparaison_litterature.md](comparaison_litterature.md)
qui rendront le SCR comparable, en valeur, au HCS.

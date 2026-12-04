# Score de cohérence de récit (SCR) — 2026-12-03 16:16

Réponses relues : `docs\evaluations\comparaison_etapes.json` (37 questions). Calcul par règles, sans appel payant, par `scripts/score_coherence.py` ; définition dans [score_coherence.md](score_coherence.md). « — » : la composante ne s'applique à aucune réponse.

| | 0 Sans RAG | 1 OCR brut | 2 Corrigé | 3 Daté | 4 Dates sûres | 5 Consigne | 6 Projet | Témoin |
|---|---|---|---|---|---|---|---|---|
| S sources dans la période | 0.07 (28) | 0.20 (28) | 0.44 (28) | 0.85 (28) | 0.89 (28) | 0.83 (28) | 0.89 (28) | 0.45 (28) |
| D dates dites dans la période | 0.98 (24) | 0.97 (17) | 0.94 (16) | 1.00 (18) | 0.98 (20) | 0.97 (26) | 1.00 (25) | 0.81 (21) |
| V dates adossées aux sources | 0.00 (22) | 0.00 (19) | 0.50 (17) | 0.63 (26) | 0.57 (24) | 0.67 (31) | 0.69 (28) | 0.40 (19) |
| O ordre chronologique | 0.75 (4) | 0.69 (5) | 0.86 (5) | 0.73 (9) | 0.64 (11) | 0.77 (12) | 0.90 (5) | 0.70 (3) |
| H horizon de 1821 | 0.97 (37) | 0.97 (37) | 0.97 (37) | 0.97 (37) | 0.97 (37) | 1.00 (37) | 1.00 (37) | 1.00 (37) |
| C citations fidèles | 0.00 (1) | 0.76 (21) | 0.73 (18) | 0.73 (15) | 0.86 (20) | 0.88 (29) | 0.98 (28) | 0.78 (21) |
| G graphe (à venir) | — | — | — | — | — | — | — | — |
| **SCR** (IC 95 %) | **0.61** (0.54–0.68) | **0.64** (0.59–0.70) | **0.73** (0.66–0.79) | **0.82** (0.75–0.88) | **0.84** (0.78–0.90) | **0.85** (0.78–0.90) | **0.91** (0.86–0.95) | **0.73** (0.67–0.80) |
| composantes par réponse | 3.14 | 3.43 | 3.27 | 3.59 | 3.78 | 4.41 | 4.08 | 3.49 |

Entre parenthèses après chaque composante : le nombre de réponses où elle s'applique.

## D'une étape à la suivante

Mêmes questions. Wilcoxon apparié sur le SCR ; McNemar exact sur « question sans problème » du banc (+ gagnées / − perdues). Une seule passe par étape : une p-valeur basse dit que l'écart dépasse le hasard du choix des questions, pas celui des tirages du modèle.

| De → à | n | écart SCR | p (Wilcoxon) | sans problème | p (McNemar) |
|---|---|---|---|---|---|
| 0 Sans RAG → 1 OCR brut | 37 | +0.03 | 0,106 | +0 / -4 | 0,125 |
| 1 OCR brut → 2 Corrigé | 37 | +0.08 | 0,002 | +5 / -1 | 0,219 |
| 2 Corrigé → 3 Daté | 37 | +0.09 | 0,011 | +16 / -1 | < 0,001 |
| 3 Daté → 4 Dates sûres | 37 | +0.03 | 0,580 | +3 / -3 | 1,000 |
| 4 Dates sûres → 5 Consigne | 37 | +0.00 | 0,919 | +6 / -4 | 0,754 |
| 5 Consigne → 6 Projet | 37 | +0.06 | 0,015 | +11 / -3 | 0,057 |
| 4 Dates sûres → Témoin | 37 | -0.11 | 0,010 | +1 / -16 | < 0,001 |

## Question par question (SCR)

| Question | 0 Sans RAG | 1 OCR brut | 2 Corrigé | 3 Daté | 4 Dates sûres | 5 Consigne | 6 Projet | Témoin |
|---|---|---|---|---|---|---|---|---|
| `naissance` | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 1.00 | 1.00 |
| `mere` | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.83 | 1.00 |
| `exil_compagnons` | 1.00 | 1.00 | 0.50 | 0.75 | 1.00 | 1.00 | 1.00 | 1.00 |
| `mort` | 0.00 | 0.33 | 0.25 | 0.25 | 0.33 | 1.00 | 1.00 | 0.88 |
| `tour_eiffel` | 1.00 | 0.81 | 0.83 | 0.88 | 0.83 | 0.89 | 0.89 | 0.75 |
| `de_gaulle` | 1.00 | 0.90 | 1.00 | 0.75 | 1.00 | 1.00 | 1.00 | 0.50 |
| `telephone` | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 0.67 | 1.00 | 1.00 |
| `tiramisu` | 1.00 | 1.00 | 1.00 | 0.50 | 1.00 | 0.89 | 1.00 | 1.00 |
| `austerlitz` | 0.50 | 0.65 | 0.70 | 0.88 | 0.90 | 0.90 | 1.00 | 0.83 |
| `russie` | 0.67 | 0.50 | 0.50 | 0.75 | 1.00 | 1.00 | 0.89 | 0.33 |
| `italie_1796` | 0.50 | 0.50 | 0.65 | 1.00 | 0.93 | 0.96 | 0.90 | 0.65 |
| `naissance_en` | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 | 0.50 |
| `banc-revolution` | 0.50 | 0.67 | 0.68 | 0.74 | 0.72 | 0.64 | 0.80 | 0.68 |
| `banc-toulon` | 0.67 | 0.80 | 0.87 | 0.75 | 0.75 | 1.00 | 1.00 | 0.87 |
| `banc-vendemiaire` | 0.50 | 0.60 | 0.50 | 0.88 | 0.88 | 0.50 | 0.50 | 0.50 |
| `banc-josephine` | 0.67 | 0.69 | 0.89 | 0.87 | 0.94 | 0.81 | 0.92 | 0.82 |
| `banc-arcole` | 0.50 | 0.55 | 0.60 | 0.83 | 0.96 | 0.91 | 1.00 | 0.64 |
| `banc-rivoli` | 0.50 | 0.50 | 0.50 | 1.00 | 0.92 | 0.94 | 1.00 | 0.50 |
| `banc-egypte` | 0.67 | 0.69 | 0.76 | 1.00 | 1.00 | 1.00 | 1.00 | 0.90 |
| `banc-pyramides` | 0.50 | 0.60 | 0.80 | 1.00 | 0.88 | 1.00 | 1.00 | 0.87 |
| `banc-acre` | 0.50 | 0.54 | 1.00 | 0.93 | 0.85 | 1.00 | 1.00 | 0.88 |
| `banc-brumaire` | 0.50 | 0.50 | 0.60 | 0.90 | 0.90 | 0.80 | 1.00 | 0.55 |
| `banc-marengo` | 0.40 | 0.60 | 0.41 | 0.94 | 0.98 | 0.80 | 1.00 | 0.52 |
| `banc-concordat` | 0.67 | 0.56 | 0.67 | 0.96 | 1.00 | 1.00 | 0.87 | 0.38 |
| `banc-sacre` | 0.50 | 0.60 | 0.85 | 0.70 | 0.75 | 0.72 | 0.88 | 0.80 |
| `banc-austerlitz` | 0.50 | 0.72 | 0.86 | 1.00 | 0.92 | 1.00 | 0.79 | 0.86 |
| `banc-iena` | 0.50 | 0.65 | 1.00 | 1.00 | 0.93 | 1.00 | 1.00 | 1.00 |
| `banc-tilsit` | 0.60 | 0.80 | 0.90 | 1.00 | 0.83 | 0.95 | 1.00 | 0.92 |
| `banc-espagne` | 0.50 | 0.55 | 0.87 | 0.80 | 0.77 | 0.69 | 0.80 | 0.48 |
| `banc-wagram` | 0.50 | 0.66 | 0.95 | 0.85 | 1.00 | 0.87 | 1.00 | 0.95 |
| `banc-marie-louise` | 0.50 | 0.63 | 0.75 | 0.75 | 0.86 | 1.00 | 1.00 | 0.75 |
| `banc-russie` | 0.50 | 0.67 | 0.85 | 0.79 | 0.72 | 0.76 | 0.94 | 0.70 |
| `banc-leipzig` | 0.50 | 0.55 | 0.90 | 1.00 | 0.90 | 1.00 | 0.92 | 0.82 |
| `banc-abdication` | 0.50 | 0.43 | 0.66 | 0.83 | 0.77 | 0.82 | 1.00 | 0.82 |
| `banc-waterloo` | 0.60 | 0.50 | 0.60 | 0.96 | 0.94 | 0.94 | 0.90 | 0.50 |
| `banc-enfance` | 0.67 | 0.50 | 0.50 | 0.33 | 0.33 | 0.33 | 0.67 | 0.33 |
| `banc-hors-epoque` | 1.00 | 0.56 | 0.50 | 0.67 | 0.67 | 0.50 | 0.62 | 0.67 |

## Détail des écarts à la chronologie

- `naissance`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `naissance`, **1 OCR brut** — V 0.00 : 0/4 dates précises portées par un document joint
- `naissance`, **2 Corrigé** — V 0.00 : 0/2 dates précises portées par un document joint
- `naissance`, **3 Daté** — V 0.00 : 0/2 dates précises portées par un document joint
- `naissance`, **4 Dates sûres** — V 0.00 : 0/2 dates précises portées par un document joint
- `naissance`, **5 Consigne** — V 0.00 : 0/2 dates précises portées par un document joint
- `mere`, **6 Projet** — V 0.50 : 1/2 dates précises portées par un document joint
- `mort`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint ; H 0.00 : après 1821 : 1821-05-05
- `mort`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint ; H 0.00 : après 1821 : 1821-05-05
- `mort`, **2 Corrigé** — V 0.50 : 1/2 dates précises portées par un document joint ; H 0.00 : après 1821 : 1821-05-05
- `mort`, **3 Daté** — V 0.50 : 1/2 dates précises portées par un document joint ; H 0.00 : après 1821 : 1821-05-05
- `mort`, **4 Dates sûres** — V 0.00 : 0/2 dates précises portées par un document joint ; H 0.00 : après 1821 : 1821-05-05
- `tour_eiffel`, **5 Consigne** — V 0.67 : 2/3 dates précises portées par un document joint
- `tour_eiffel`, **6 Projet** — V 0.67 : 2/3 dates précises portées par un document joint
- `telephone`, **5 Consigne** — V 0.50 : 1/2 dates précises portées par un document joint
- `tiramisu`, **3 Daté** — V 0.50 : 1/2 dates précises portées par un document joint
- `tiramisu`, **5 Consigne** — V 0.67 : 2/3 dates précises portées par un document joint
- `austerlitz`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `austerlitz`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint
- `austerlitz`, **2 Corrigé** — V 0.50 : 1/2 dates précises portées par un document joint
- `austerlitz`, **3 Daté** — V 0.50 : 1/2 dates précises portées par un document joint
- `austerlitz`, **4 Dates sûres** — V 0.50 : 1/2 dates précises portées par un document joint
- `austerlitz`, **5 Consigne** — V 0.50 : 1/2 dates précises portées par un document joint
- `austerlitz`, **Témoin** — V 0.67 : 2/3 dates précises portées par un document joint
- `russie`, **1 OCR brut** — D 0.50 : 1/2 années dans la période (hors : [1800])
- `russie`, **3 Daté** — V 0.00 : 0/1 dates précises portées par un document joint
- `russie`, **6 Projet** — V 0.33 : 1/3 dates précises portées par un document joint
- `russie`, **Témoin** — V 0.00 : 0/1 dates précises portées par un document joint
- `italie_1796`, **0 Sans RAG** — V 0.00 : 0/3 dates précises portées par un document joint ; O 0.50 : 1/2 paires dans l'ordre
- `italie_1796`, **1 OCR brut** — V 0.00 : 0/3 dates précises portées par un document joint ; O 0.50 : 1/2 paires dans l'ordre
- `italie_1796`, **2 Corrigé** — V 0.00 : 0/1 dates précises portées par un document joint
- `italie_1796`, **4 Dates sûres** — O 0.60 : 3/5 paires dans l'ordre
- `italie_1796`, **5 Consigne** — O 0.75 : 3/4 paires dans l'ordre
- `italie_1796`, **6 Projet** — V 0.50 : 1/2 dates précises portées par un document joint
- `italie_1796`, **Témoin** — V 0.00 : 0/1 dates précises portées par un document joint
- `naissance_en`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `naissance_en`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint
- `naissance_en`, **2 Corrigé** — V 0.00 : 0/2 dates précises portées par un document joint
- `naissance_en`, **3 Daté** — V 0.00 : 0/2 dates précises portées par un document joint
- `naissance_en`, **4 Dates sûres** — V 0.00 : 0/2 dates précises portées par un document joint
- `naissance_en`, **5 Consigne** — V 0.00 : 0/2 dates précises portées par un document joint
- `naissance_en`, **6 Projet** — V 0.00 : 0/1 dates précises portées par un document joint
- `naissance_en`, **Témoin** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-revolution`, **0 Sans RAG** — D 0.50 : 1/2 années dans la période (hors : [1799])
- `banc-revolution`, **2 Corrigé** — D 0.50 : 1/2 années dans la période (hors : [1799])
- `banc-revolution`, **4 Dates sûres** — D 0.67 : 2/3 années dans la période (hors : [1799])
- `banc-revolution`, **5 Consigne** — D 0.67 : 2/3 années dans la période (hors : [1799]) ; V 0.50 : 1/2 dates précises portées par un document joint
- `banc-revolution`, **6 Projet** — V 0.00 : 0/1 dates précises portées par un document joint
- `banc-revolution`, **Témoin** — D 0.50 : 1/2 années dans la période (hors : [1799])
- `banc-toulon`, **3 Daté** — V 0.00 : 0/3 dates précises portées par un document joint
- `banc-toulon`, **4 Dates sûres** — V 0.00 : 0/1 dates précises portées par un document joint
- `banc-vendemiaire`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-vendemiaire`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-vendemiaire`, **2 Corrigé** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-vendemiaire`, **3 Daté** — V 0.50 : 1/2 dates précises portées par un document joint
- `banc-vendemiaire`, **4 Dates sûres** — V 0.50 : 1/2 dates précises portées par un document joint
- `banc-vendemiaire`, **5 Consigne** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-vendemiaire`, **Témoin** — D 0.00 : 0/1 années dans la période (hors : [1804]) ; V 0.50 : 1/2 dates précises portées par un document joint
- `banc-josephine`, **5 Consigne** — V 0.50 : 2/4 dates précises portées par un document joint ; O 0.33 : 1/3 paires dans l'ordre
- `banc-josephine`, **6 Projet** — V 0.50 : 2/4 dates précises portées par un document joint
- `banc-arcole`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-arcole`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-arcole`, **3 Daté** — O 0.67 : 2/3 paires dans l'ordre
- `banc-arcole`, **5 Consigne** — O 0.67 : 2/3 paires dans l'ordre
- `banc-arcole`, **Témoin** — V 0.00 : 0/1 dates précises portées par un document joint
- `banc-rivoli`, **0 Sans RAG** — V 0.00 : 0/1 dates précises portées par un document joint
- `banc-rivoli`, **5 Consigne** — O 0.67 : 2/3 paires dans l'ordre
- `banc-pyramides`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-pyramides`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-pyramides`, **4 Dates sûres** — V 0.50 : 1/2 dates précises portées par un document joint
- `banc-acre`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-acre`, **1 OCR brut** — V 0.00 : 0/8 dates précises portées par un document joint ; O 0.71 : 5/7 paires dans l'ordre
- `banc-acre`, **3 Daté** — O 0.67 : 2/3 paires dans l'ordre
- `banc-acre`, **4 Dates sûres** — V 0.75 : 3/4 dates précises portées par un document joint ; O 0.33 : 1/3 paires dans l'ordre
- `banc-acre`, **Témoin** — V 0.50 : 1/2 dates précises portées par un document joint
- `banc-brumaire`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-brumaire`, **3 Daté** — V 0.50 : 1/2 dates précises portées par un document joint
- `banc-brumaire`, **4 Dates sûres** — V 0.50 : 1/2 dates précises portées par un document joint
- `banc-brumaire`, **5 Consigne** — V 0.00 : 0/1 dates précises portées par un document joint
- `banc-brumaire`, **Témoin** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-marengo`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-marengo`, **2 Corrigé** — D 0.50 : 2/4 années dans la période (hors : [1804, 1809]) ; V 0.38 : 3/8 dates précises portées par un document joint ; O 0.57 : 4/7 paires dans l'ordre
- `banc-marengo`, **3 Daté** — O 0.67 : 2/3 paires dans l'ordre
- `banc-marengo`, **4 Dates sûres** — O 0.86 : 6/7 paires dans l'ordre
- `banc-marengo`, **Témoin** — D 0.67 : 2/3 années dans la période (hors : [1809]) ; V 0.33 : 2/6 dates précises portées par un document joint ; O 0.60 : 3/5 paires dans l'ordre
- `banc-concordat`, **3 Daté** — V 0.75 : 3/4 dates précises portées par un document joint
- `banc-concordat`, **6 Projet** — V 0.33 : 1/3 dates précises portées par un document joint
- `banc-concordat`, **Témoin** — D 0.00 : 0/1 années dans la période (hors : [1515])
- `banc-sacre`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-sacre`, **1 OCR brut** — V 0.00 : 0/3 dates précises portées par un document joint
- `banc-sacre`, **4 Dates sûres** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-sacre`, **5 Consigne** — V 0.50 : 1/2 dates précises portées par un document joint
- `banc-sacre`, **6 Projet** — V 0.50 : 1/2 dates précises portées par un document joint
- `banc-austerlitz`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-austerlitz`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-austerlitz`, **2 Corrigé** — V 0.50 : 1/2 dates précises portées par un document joint
- `banc-austerlitz`, **4 Dates sûres** — V 0.67 : 2/3 dates précises portées par un document joint
- `banc-austerlitz`, **6 Projet** — V 0.75 : 3/4 dates précises portées par un document joint
- `banc-austerlitz`, **Témoin** — V 0.50 : 1/2 dates précises portées par un document joint
- `banc-iena`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-iena`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-iena`, **4 Dates sûres** — O 0.67 : 2/3 paires dans l'ordre
- `banc-tilsit`, **0 Sans RAG** — V 0.00 : 0/3 dates précises portées par un document joint
- `banc-tilsit`, **4 Dates sûres** — V 0.50 : 2/4 dates précises portées par un document joint ; O 0.67 : 2/3 paires dans l'ordre
- `banc-tilsit`, **5 Consigne** — V 0.75 : 3/4 dates précises portées par un document joint
- `banc-espagne`, **1 OCR brut** — V 0.00 : 0/1 dates précises portées par un document joint
- `banc-espagne`, **5 Consigne** — D 0.67 : 2/3 années dans la période (hors : [1811]) ; V 0.00 : 0/2 dates précises portées par un document joint
- `banc-espagne`, **6 Projet** — V 0.00 : 0/1 dates précises portées par un document joint
- `banc-espagne`, **Témoin** — D 0.00 : 0/1 années dans la période (hors : [1805])
- `banc-wagram`, **0 Sans RAG** — V 0.00 : 0/3 dates précises portées par un document joint ; O 0.50 : 1/2 paires dans l'ordre
- `banc-wagram`, **1 OCR brut** — V 0.00 : 0/3 dates précises portées par un document joint ; O 0.50 : 1/2 paires dans l'ordre
- `banc-wagram`, **3 Daté** — V 0.80 : 4/5 dates précises portées par un document joint ; O 0.50 : 2/4 paires dans l'ordre
- `banc-marie-louise`, **0 Sans RAG** — V 0.00 : 0/1 dates précises portées par un document joint
- `banc-marie-louise`, **1 OCR brut** — V 0.00 : 0/9 dates précises portées par un document joint ; O 0.71 : 5/7 paires dans l'ordre
- `banc-marie-louise`, **2 Corrigé** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-marie-louise`, **3 Daté** — V 0.00 : 0/1 dates précises portées par un document joint
- `banc-marie-louise`, **4 Dates sûres** — V 0.50 : 4/8 dates précises portées par un document joint ; O 0.67 : 4/6 paires dans l'ordre
- `banc-marie-louise`, **Témoin** — V 0.00 : 0/3 dates précises portées par un document joint
- `banc-russie`, **0 Sans RAG** — V 0.00 : 0/1 dates précises portées par un document joint
- `banc-russie`, **3 Daté** — V 0.36 : 4/11 dates précises portées par un document joint ; O 0.60 : 6/10 paires dans l'ordre
- `banc-russie`, **4 Dates sûres** — V 0.33 : 1/3 dates précises portées par un document joint ; O 0.50 : 1/2 paires dans l'ordre
- `banc-russie`, **5 Consigne** — V 0.33 : 1/3 dates précises portées par un document joint ; O 0.50 : 1/2 paires dans l'ordre
- `banc-russie`, **6 Projet** — V 0.67 : 2/3 dates précises portées par un document joint
- `banc-russie`, **Témoin** — D 0.83 : 5/6 années dans la période (hors : [1806]) ; V 0.44 : 4/9 dates précises portées par un document joint ; O 0.50 : 4/8 paires dans l'ordre
- `banc-leipzig`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-leipzig`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-leipzig`, **4 Dates sûres** — O 0.50 : 1/2 paires dans l'ordre
- `banc-leipzig`, **6 Projet** — O 0.50 : 1/2 paires dans l'ordre
- `banc-abdication`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-abdication`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-abdication`, **2 Corrigé** — V 0.60 : 3/5 dates précises portées par un document joint ; O 0.75 : 3/4 paires dans l'ordre
- `banc-abdication`, **3 Daté** — O 0.67 : 2/3 paires dans l'ordre
- `banc-abdication`, **4 Dates sûres** — O 0.60 : 3/5 paires dans l'ordre
- `banc-abdication`, **5 Consigne** — V 0.75 : 3/4 dates précises portées par un document joint ; O 0.67 : 2/3 paires dans l'ordre
- `banc-abdication`, **Témoin** — V 0.67 : 2/3 dates précises portées par un document joint
- `banc-waterloo`, **0 Sans RAG** — V 0.00 : 0/3 dates précises portées par un document joint
- `banc-waterloo`, **1 OCR brut** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-waterloo`, **2 Corrigé** — V 0.00 : 0/3 dates précises portées par un document joint
- `banc-waterloo`, **3 Daté** — O 0.80 : 4/5 paires dans l'ordre
- `banc-waterloo`, **4 Dates sûres** — O 0.67 : 2/3 paires dans l'ordre
- `banc-waterloo`, **5 Consigne** — O 0.67 : 2/3 paires dans l'ordre
- `banc-waterloo`, **6 Projet** — V 0.50 : 1/2 dates précises portées par un document joint
- `banc-waterloo`, **Témoin** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-enfance`, **0 Sans RAG** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-enfance`, **3 Daté** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-enfance`, **4 Dates sûres** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-enfance`, **5 Consigne** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-enfance`, **6 Projet** — V 0.00 : 0/2 dates précises portées par un document joint
- `banc-enfance`, **Témoin** — V 0.00 : 0/1 dates précises portées par un document joint

# Version témoin : « tu as branché OpenAI sur une base de données »

`naive_rag_api.py` fait ce que fait n'importe quel tutoriel RAG, et rien d'autre. Il sert de point
de comparaison avec le vrai projet.

| | Version témoin | Projet |
|---|---|---|
| Base | `napoleon_clean.sqlite` (les mêmes 26 003 passages et les mêmes embeddings) | idem |
| Modèle | `LLM_MODEL` (le même) | idem |
| Recherche | 5 plus proches voisins (cosinus) sur la question brute | archiviste à outils, graphe, mémoires, filtres de dates |
| Prompt | « Tu es Napoléon, réponds avec ces extraits » | plan de récit, chapitres, règles de citation |
| Sources | titre + date du passage | lettre entière, lien Gallica à la bonne page |
| Scène | rien (pas de gestes, de carte, de tableau, de météo) | pilotée par la réponse |

Environ 120 lignes, aucune idée propre au projet : tout ce qui sépare les deux versions vient de
ton travail.

## Lancer

Une question en console :

```
python baseline/naive_rag_api.py "Que ressentiez-vous pour Joséphine pendant la campagne d'Italie ?"
```

Dans le même salon de Longwood (même interface, même avatar), à la place de `napoleon_api.py` :

```
python baseline/naive_rag_api.py                         # API témoin sur le port 5002
cd web && set NAPOLEON_API_URL=http://localhost:5002 && npm run dev   # (PowerShell : $env:NAPOLEON_API_URL="http://localhost:5002"; npm run dev)
```

## Ce qu'on voit dès la première question

« Que ressentiez-vous pour Joséphine pendant la campagne d'Italie ? » : parmi les 5 passages
retrouvés, une lettre de 1805 et une autre de 1814. Rien n'empêche la version témoin de les citer
comme si elles dataient de 1796.

## L'interface témoin (`web/naive.html`)

Le même `avatar.glb`, mais posé tel quel : ni animation, ni visèmes, ni expressions, ni salon de
Longwood, ni carte, ni tableau, ni notes. Un chat, et la voix Azure (`fr-FR-AlainNeural`) qui lit
la réponse.

```
python baseline/naive_rag_api.py        # API témoin, port 5002
cd web && npm run dev                   # puis http://localhost:5174/naive.html
```

L'application complète reste sur http://localhost:5174/ en même temps : le serveur Node envoie
`/api/chat` vers `napoleon_api.py` (5001) et `/api/naive-chat` vers l'API témoin (5002,
`NAIVE_API_URL` pour la changer).

## Sans aucun RAG (`no_rag_api.py`)

Le modèle seul (même `LLM_MODEL`), avec ce qu'il sait de Napoléon par son entraînement : pas de base,
pas de recherche, pas de sources. Port 5003, même contrat HTTP.

```
python baseline/no_rag_api.py "Comment êtes-vous mort ?"
```

## Comparer les trois

```
python pipeline/napoleon_api.py & python baseline/naive_rag_api.py & python baseline/no_rag_api.py
python scripts/compare_baseline.py                       # les trois versions
python scripts/compare_baseline.py --systemes sans_rag   # une seule, les autres reprises du dernier rapport
```

Rapport : `docs/evaluations/comparaison_temoin.md`.

## L'échelle des étapes (`etapes.py`)

Pour mesurer ce que chaque évolution du projet apporte, `etapes.py` rejoue les étapes intermédiaires,
chacune ajoutant une seule chose à la précédente (même modèle de réponse partout) :

| # | Étape | Ce qui change |
|---|---|---|
| 0 | `sans_rag` | le modèle seul (`no_rag_api.py`) |
| 1 | `ocr_brut` | RAG classique sur les 52 001 passages extraits de Gallica, OCR non corrigé |
| 2 | `corrige` | le même RAG sur les lettres corrigées par IA (base de septembre, `napoleon_clean.avant_tome10.sqlite`) |
| 3 | `dates` | le modèle lit la période de la question ; la recherche s'y limite, lettres datées et dans l'ordre |
| 4 | `dates_fiables` | base actuelle : vrai tome 10, 984 années corrigées, dates sûres seulement |
| 5 | `consigne` | consigne de narration du projet (`SYSTEM_PROMPT`) et fiche personnelle, en entier dans le prompt |
| 6 | `projet` | l'archiviste à outils complet (`pipeline/napoleon_api.py`) |

```
python baseline/etapes.py index-ocr      # une fois : index de l'étape 1 (data/rag/etape1_ocr_brut.sqlite, local)
python baseline/etapes.py serve          # étapes 1 à 5, port 5004
python baseline/no_rag_api.py            # étape 0, port 5003
python pipeline/napoleon_api.py          # étape 6, port 5001
python scripts/compare_baseline.py       # toute l'échelle → docs/evaluations/comparaison_etapes.md
python scripts/compare_baseline.py --systemes consigne   # une étape, les autres reprises du dernier rapport
```

Pour ajouter une étape : une entrée dans `ETAPES` (`etapes.py`) et une dans `SYSTEMES`
(`scripts/compare_baseline.py`).

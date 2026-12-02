# Essai de la lecture simple (niveau A), consigne v1 — gpt-4.1-mini

2 décembre 2026, protocole 1.7. Échantillon de mise au point : 20 documents (`mise_au_point.json`), jamais le jeu
de référence. Script : `graphe/scripts/lecture_simple.py` ; consigne : `graphe/prompts/lecture_simple_v1.txt` ;
sortie : `graphe/donnees/lectures_simple_mise_au_point_gpt-4.1-mini.jsonl`.

**Coût : 0,053 $ pour 20 documents (0,0027 $ par document)**, contre 0,018 $ pour le lecteur outillé en
gpt-4.1-mini : un seul appel, ≈ 2 000 jetons d'entrée au lieu de ≈ 36 000. Corpus (≈ 23 000 pièces) : ≈ 60 $,
≈ 30 $ en API Batch.

**Qualité, comparée au lecteur outillé gpt-4.1 v5 sur les mêmes documents** (témoin, pas un étalon) :

| Mesure | Résultat |
|---|---|
| Mentions du niveau B retrouvées avec la même identité | 51 / 171 (30 %) |
| Laissées « à chercher » (B les a trouvées dans Wikidata en direct) | 34 |
| Identité différente | 17 |
| Non relevées (ou relevées sous une autre forme) | 69 |
| Liens retenus / rejetés (citation introuvable) | 149 / 3 (B : 120) |
| Documents marqués difficiles (pour le niveau B) | 15 / 20 |

Erreurs typiques : unité prise pour le lieu (« armée d'Italie » → Italie), homonyme du registre accepté (Cairo de
Piémont → Le Caire), titre mal attribué (« duc d'Abrantès » → Berthier au lieu de Junot). Les liens sont nombreux
et bien cités. **Bilan : pas utilisable seule en l'état** ; avec 15 documents sur 20 renvoyés au lecteur outillé,
elle n'économise presque rien. Pistes : ajouter aux candidats les résultats Wikidata des formes absentes du
registre (recherche par script, gratuite), les titulaires des titres de l'Empire, et la règle des unités.

## gpt-6-luna (réflexion faible), même consigne — 2 décembre 2026

0,023 $ pour 20 documents (**0,0012 $ par document**, ≈ 14 $ pour le corpus en API Batch). Comparaison rendue
tolérante aux articles et titres (« le Comité de salut public » = « Comité de salut public ») :

| Mesure | gpt-4.1-mini | gpt-6-luna |
|---|---|---|
| Même identité que le niveau B | 64 / 171 (37 %) | 70 / 171 (41 %) |
| Identité différente | 20 | 9 |
| Laissées « à chercher » | 43 | 70 |
| Non relevées | 44 | 22 |
| Liens retenus (rejetés) | 149 (3) | 185 (3) |
| Documents difficiles | 15 / 20 | 13 / 20 |

Pour les entités « à chercher », luna donne le nom moderne exact (Saorge, Cairo Montenotte, Al-Qusair, Pylos,
Bataille des Pyramides) : une recherche Wikidata par script (gratuite) les rattacherait. C'est l'étape suivante.

# Contrôle du registre (protocole § 5.1) — version 2 du registre

28 novembre 2026. Registre : `graphe/donnees/registre.json`, sha256 `9ef61df4…9357f1`
(`graphe/runs/2026-11-28_1-registre.json`). Tirage : 100 rattachements parmi les 948 qui ne faisaient pas partie du
contrôle v1, graine 1815 (`controle_registre_v2_echantillon.json`). Jugés par l'annotateur 1 (l'assistant), sans le
contexte des lettres.

**Résultat : 76 justes, 16 faux, 8 douteux, soit 76 % au sens strict (v1 : 71 %). Le seuil est de 95 % : échec.**

## Faux (16)

| # | Forme | Rattachée à | Juste (probable) | Le bon candidat était-il dans les homonymes ? |
|---|---|---|---|---|
| 2 | Bray | Les Bordes-Aumont | Bray-sur-Seine | non vérifié (homonymes : Bray-sur-Somme…) |
| 3 | Montereau | Montereau (Loiret) | Montereau-Fault-Yonne | aucun homonyme gardé |
| 4 | Candie | guerre de Candie | Candie (Crète) | oui (duché de Candie) |
| 7 | Léon | Léon (Landes) | León (Espagne) | non (pays de Léon seulement) |
| 10 | Dwina | Dvina septentrionale | Dvina occidentale (Daugava) | aucun |
| 12 | général Werneck | L. F. F. von Werneck | Franz von Werneck, général autrichien | aucun |
| 13 | Traun | Traun (Bavière) | Traun (Autriche) | oui |
| 15 | Bormida | Bormida (commune) | la Bormida (rivière) | oui |
| 24 | François II | un maître menuisier | l'empereur François II | aucun |
| 25 | Neumarkt | Środa Wielkopolska | selon la campagne | oui (plusieurs) |
| 51 | Sainte-Anne | commune de l'Isère | indéterminé | — |
| 52 | République lombarde | guerres de Lombardie | — (événement pris pour un lieu) | aucun |
| 56 | Boulogne | Boulogne-sur-Gesse | Boulogne-sur-Mer | non vérifié |
| 59 | Lawis | une ville des Philippines | indéterminé | — (à plus de 4 000 km : règle non appliquée) |
| 63 | Chiuza | un village roumain | Chiusa / la Chiusa (Italie) | non |
| 93 | Castiglione | un hameau du Piémont | Castiglione delle Stiviere | non vérifié |

**Douteux (8)** : 9 Montagna, 58 Macereta (province plutôt que ville), 69 Réunion, 72 colonel Lebrun (La Houssaye
ou Anne-Charles Lebrun ?), 86 général Schramm (le père ou le fils ?), 90 Reichenbach (Lusace ou Silésie ?),
91 Boyer (le président d'Haïti ; le général Pierre Boyer est parmi les homonymes), 99 Marche d'Ancône (province
moderne).

## Diagnostic

Deux corrections de règles restent possibles :
1. **Événements :** guerres et séries de guerres (Candie, République lombarde) passent encore ; exclure tout
   candidat « lieu » dont le type est un événement (Q1656682, Q198 et leurs sous-classes).
2. **Distance :** la règle des 4 000 km n'est pas appliquée sur tous les chemins (Lawis → Philippines).
3. **Noms de souverains :** une forme « Prénom + numéro » (François II) n'accepte qu'un souverain.

Mais l'essentiel des erreurs (12 sur 16, et la plupart des douteux) est une **homonymie que seul le contexte
tranche** : Bray, Montereau, Traun, Bormida, Neumarkt, Boulogne, Castiglione, Boyer, Werneck. Sans la lettre, aucune
règle ne choisit entre la Traun bavaroise et l'autrichienne ; avec la lettre (date, lieux voisins, campagne), c'est
immédiat. Les règles plafonnent autour de 75 %.

## Décision proposée (à valider avant la suite du protocole)

Le registre ne **choisit** plus pour une forme ambiguë : il **propose** des candidats.
- Forme à un seul candidat plausible : rattachement « sûr », contrôlé au seuil de 95 %.
- Forme à plusieurs candidats : « à résoudre en contexte » ; le lecteur outillé (niveau B) choisit lettre par
  lettre, avec ses outils (`chercher_entite`, `fiche_entite`, lieux voisins de la lettre). Sa justesse est mesurée
  par l'évaluation du lecteur (identification ≥ 92 %), sur le jeu de référence.
- Les trois corrections de règles ci-dessus sont appliquées dans les deux cas.

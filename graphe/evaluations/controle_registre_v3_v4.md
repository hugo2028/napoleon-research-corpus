# Contrôles du registre v3 et v4 (protocole § 5.1, v1.3–1.4) — rattachements « sûrs »

28 novembre 2026. Registre v2 (`registre_v2.json`) passé par `registre.py --statuer` : exclusions (événements, lieux
lointains peu notoires, peintres hors époque) et statut « sûr » / « contexte ». Manifeste :
`graphe/runs/2026-11-28_1b-statut.json`. Jugés par l'annotateur 1 (l'assistant), sans le contexte des lettres.

## v3 — graine 1769, 100 rattachements « sûrs » (règles 1.3) : 86 justes, 12 faux, 2 douteux (86 %)

Faux : République française → Sénat ; Pilau → une île tunisienne ; Brünn → Brünn (Thuringe) ; Lintz → un village
anglais ; général Chabot → Rohan-Chabot ; Salehieh → une ville d'Iran ; Carniole → Slovénie ; Lech → la commune (la
rivière) ; Liebstadt → celle de Saxe (Prusse) ; Albeck → celle de Carinthie (près d'Ulm) ; République italienne →
Italie ; Charleroi → un quartier de Follonica. Douteux : Lunebourg (l'arrondissement), citoyen Mailly.

Deux règles ajoutées (v1.4), puis cet échantillon a servi au diagnostic :
- **forme sans ressemblance avec le nom retenu** (République française / Sénat) → « contexte » ;
- **lieu loin des lieux que le corpus cite avec lui** (médiane > 700 km, ou > 250 km pour un lieu de moins de 40
  Wikipédias) → « contexte ». La bonne entité manque sans doute parmi les candidats (graphie ancienne).

Elles déplacent 9 des 12 faux vers « contexte » (et 4 justes).

## v4 — graine 1804, tirage neuf, 100 rattachements « sûrs » (règles 1.4) : 86 justes, 10 faux, 4 douteux (86 %)

| # | Forme | Rattachée à | Juste (probable) |
|---|---|---|---|
| 4 | général Sébastiani | Tiburce Sébastiani | Horace Sébastiani, son frère |
| 19 | Makow | Makov (Moravie) | Maków (Pologne, 1807) |
| 26 | Lindenau | une commune de Saxe | Lindenau, faubourg de Leipzig (1813) |
| 31 | général Caffarelli | Joseph de Caffarelli (marine) | Caffarelli du Falga ou Auguste Caffarelli |
| 35 | Vandoeuvre | Vandœuvre-lès-Nancy | Vendeuvre / Vandœuvres (Aube, 1814) |
| 48 | Saalbourg | un fort romain | Saalburg (Thuringe, 1806) |
| 60 | Charpentier | un sculpteur né en 1930 | — (peintre du catalogue : corrigé, filtre de dates) |
| 64 | Elster | un village | l'Elster, rivière (1813) |
| 78 | général Hiller | Hiller von Gaertringen (Prusse) | Johann von Hiller (Autriche, 1809) |
| 85 | général Balland | Ballard, officier de marine anglais | Antoine Balland, général français |

Douteux : Ebersberg (la bavaroise, ou Ebelsberg, 1809 ?), Limon, Meissen et Bautzen (l'arrondissement moderne).

## Conclusion

Après quatre contrôles (71 %, 76 %, 86 %, 86 %), les règles ont retiré les erreurs systématiques ; ce qui reste
(frères et parents homonymes, rivière ou village du même nom, petits lieux homonymes, graphies anciennes absentes
de Wikidata) ne se départage **qu'avec la lettre**. Un registre seul ne passera pas 95 % sans corriger les cas un à
un, ce que le protocole interdit (§ 5.1).

**Proposition (protocole 1.5, à décider) :** le registre devient une **source de candidats** pour toutes les formes,
« sûres » comprises ; le lecteur confirme ou corrige chaque identité dans le contexte de la lettre, et c'est à ce
niveau qu'on mesure la justesse (identification ≥ 92 %, jeu de référence, § 7). Le statut garde son utilité :
« contexte » signale au lecteur les cas où il doit chercher l'indice, et le graphe n'affiche une identité Wikidata
que pour les « sûrs » ou les formes tranchées par le lecteur. Le critère de l'étape 1 devient : pas d'erreur
systématique (aucune famille d'erreurs corrigible par une règle dans le dernier contrôle).

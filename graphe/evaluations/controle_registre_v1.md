# Contrôle du registre (protocole § 5.1) — version 1 du registre

27 novembre 2026. Registre : `graphe/donnees/registre.json`, sha256 `ab1211dc…c28584`
(`graphe/runs/2026-11-27_1-registre.json`). Tirage : 100 rattachements parmi les 1 166, graine 1821
(`controle_registre_echantillon.json`). Jugés par l'annotateur 1 (l'assistant).

**Résultat : 71 justes, 22 faux, 7 douteux, soit 71 % au sens strict. Le seuil est de 95 % : échec.** On corrige les
règles, puis on contrôle de nouveau sur un nouveau tirage (graine 1815). Ces 100 cas ont servi au diagnostic, ils ne
servent plus à mesurer.

## Faux (22)

| # | Forme | Rattachée à | Juste | Cause |
|---|---|---|---|---|
| 4 | Diernstein | Dirmstein (Allemagne) | Dürnstein (Autriche) | repli flou sans géographie |
| 6 | amiral | William Brown | — (nom commun) | forme commune |
| 12 | général Franceschi | Franceschi-Losio | Franceschi-Delonne (probable) | homonymes militaires |
| 13 | général Macquart | un entomologiste | le général Macquard | grade ignoré |
| 23 | Brescian | Préalpes de Brescia et de Garde | le Brescian (territoire de Brescia) | adjectif de lieu, repli flou |
| 24 | Porto-Ferrajo | siège de Portoferraio | Portoferraio (ville) | événement pris pour un lieu |
| 25 | Caldero | une montagne du Mexique | Caldiero (Vénétie) | repli flou sans géographie |
| 27 | Le Havre | Havré (Belgique) | Le Havre | article retiré |
| 31 | général Beaumont | Francis Beaufort | un général Beaumont | repli trop lâche |
| 34 | Saint-Michel | commune de l'Hérault | indéterminé | forme trop vague |
| 43 | Aranda | comarque d'Aragon | Aranda de Duero | homonymes de lieux |
| 45 | Sucy | Jacob von Sück | Sucy, commissaire ordonnateur | repli trop lâche |
| 57 | Milanez | Université de Milan | le Milanais | repli sans exclusion de types |
| 65 | Ouadi | Ouâdi et Tnîyé (Liban) | — (nom commun : oued) | forme commune |
| 66 | général Gérard | François Gérard, peintre | Étienne Maurice Gérard, général | grade ignoré |
| 73 | Ghjat | Ghat (Libye) | Gjatsk (Russie) | repli flou sans géographie |
| 78 | Poméranie | voïvodie de Poméranie | Poméranie historique | entité moderne |
| 80 | Barcelonne | Barcelonne-du-Gers | Barcelone | repli flou, notoriété |
| 82 | rive gauche | une gare | — (nom commun) | forme commune |
| 87 | général de brigade Victor | Henri Victor Roulland | Claude Victor-Perrin (probable) | prénom pris pour le nom |
| 96 | Borowsk | un monastère de Borovsk | Borovsk (ville) | bâtiment pris pour un lieu |
| 100 | Montebello | Montebello di Torriana | Montebello della Battaglia | homonymes de lieux |

**Douteux (7)** : 18 capitaine Baudin (Charles ou Nicolas ?), 37 citoyen Roubaud, 42 citadelle (du Caire ?),
54 Cunillas, 77 Guibert, 88 Wurtchen (le lieu ou la bataille ?), 99 Pignatelli.

## Corrections des règles (registre v2)

1. **Article :** l'article (« le », « la ») n'est retiré que des noms de personnes. Les noms de lieux gardent le leur
   (Le Havre, Le Caire).
2. **Formes communes :** une forme qui commence par une minuscule n'est pas un nom propre. On ne la rattache pas ;
   elle relève du lecteur, dans son contexte.
3. **Grade :** une forme qui porte un grade (général, maréchal, amiral, colonel, capitaine…) n'accepte qu'un candidat
   militaire (grade ou arme renseignés dans Wikidata).
4. **Recherche floue :** ressemblance d'au moins 85 %, comparée au nom de famille (dernier mot du libellé ou d'un alias),
   jamais au prénom.
5. **Repli flou des lieux :** mêmes exclusions de types que la recherche exacte, plus les batailles, les sièges, les
   opérations militaires, les monastères et les abbayes. Un candidat à plus de 4 000 km du cœur du corpus est rejeté.
   Une fois les lieux voisins rattachés, la cohérence géographique départage.
6. **Événements et bâtiments :** les batailles, sièges, monastères et abbayes sont exclus des candidats « lieu ».

# Un sujet de bout en bout : Austerlitz (25 novembre-8 décembre 1805)

*Page produite par `scripts/v2_exemple_sujet.py` (aucun appel payant). Les 31 pièces de la Correspondance v2 de la période (lettres, proclamations, 30ᵉ bulletin entier, décrets), corrigées par deux modèles (méthode par corrections : le modèle liste, un script applique), puis lues pour le graphe par la lecture simple et par le lecteur outillé, sur le texte brut et sur le texte corrigé. Pas d'étalon pour ces pièces : les chiffres comparent les méthodes ; la justesse se juge sur les exemples, et sur la page interactive `web/graphe_lectures.html` (jeu « Austerlitz »).*

## 1. Correction de l'OCR

| Modèle | Corrections | Coût (31 pièces, 11 609 mots) | Corpus entier (estimation) |
|---|---|---|---|
| gpt-6.1-terra | 204 | 0.128 $ | ≈ 35 $ en API Batch |
| gpt-6-luna | 165 | 0.017 $ | ≈ 5 $ en API Batch |

Pièce par pièce, ce que chaque modèle a corrigé (même faute sur la même ligne quand les deux l'ont vue) :

<details><summary><code>corr-11-09523</code> : gpt-6.1-terra 3 · gpt-6-luna 3</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `Briinn` | `Brünn` | `Brünn` |
| `h frimaire` | `4 frimaire` | `4 frimaire` |
| `a5 novembre i8o5` | `25 novembre 1805` | `25 novembre 1805` |

</details>

<details><summary><code>corr-11-09524</code> : gpt-6.1-terra 2 · gpt-6-luna 4</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `1805 J.` | `1805).` | `1805).` |
| `FEmp.` | `l'Emp.` | — |
| `« frimaire` | — | `5 frimaire` |
| `( En` | — | `(En` |
| `de FEmp.` | — | `de l'Emp.` |

</details>

<details><summary><code>corr-11-09525</code> : gpt-6.1-terra 1 · gpt-6-luna 1</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `i8o5` | `1805` | `1805` |

</details>

<details><summary><code>corr-11-09526</code> : gpt-6.1-terra 4 · gpt-6-luna 5</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `Brùnn` | `Brünn` | `Brünn` |
| `îboj` | `1805` | `1805` |
| `indem, niser` | `indemniser` | `indemniser` |
| `élrangères` | `étrangères` | `étrangères` |
| `( En minute aux Arch. de l'Emp. )` | — | `(En minute aux Arch. de l'Emp.)` |

</details>

<details><summary><code>corr-11-09527</code> : gpt-6.1-terra 5 · gpt-6-luna 4</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `i8o5` | `1805` | `1805` |
| `Le icr bataillon` | `Le 1er bataillon` | — |
| `1 er bataillon` | `1er bataillon` | `1er bataillon` |
| `2 e bataillon` | `2e bataillon` | `2e bataillon` |
| `Berthier. par ordre` | `Berthier, par ordre` | — |
| `icr bataillon` | — | `1er bataillon` |

</details>

<details><summary><code>corr-11-09528</code> : gpt-6.1-terra 5 · gpt-6-luna 6</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `Brùnn` | `Brünn` | `Brünn` |
| `a6 novembre` | `26 novembre` | `26 novembre` |
| `Maréchal ,` | `Maréchal,` | `Maréchal,` |
| `Neudorf. 1 Si` | `Neudorf. Si` | — |
| `la' nuit à fa ville` | `la nuit à la ville` | — |
| `A 100 toises` | — | `À 100 toises` |
| `la' nuit` | — | `la nuit` |
| `fa ville` | — | `la ville` |

</details>

<details><summary><code>corr-11-09529</code> : gpt-6.1-terra 2 · gpt-6-luna 2</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `Briinn` | `Brünn` | `Brünn` |
| `vend us` | `vendus` | `vendus` |

</details>

<details><summary><code>corr-11-09530</code> : gpt-6.1-terra 4 · gpt-6-luna 4</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `Briinn` | `Brünn` | `Brünn` |
| `i8o5` | `1805` | `1805` |
| `Canarelli` | `Caffarelli` | — |
| `occu per` | `occuper` | — |
| `général Canarelli` | — | `général Caffarelli` |
| `à occu per` | — | `à occuper` |

</details>

<details><summary><code>corr-11-09531</code> : gpt-6.1-terra 1 · gpt-6-luna 3</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `ce qu'il pourra1` | `ce qu'il pourra` | — |
| `28 novembre 1806` | — | `28 novembre 1805` |
| `Brûnn` | — | `Brünn` |
| `pourra1` | — | `pourra` |

</details>

<details><summary><code>corr-11-09532</code> : gpt-6.1-terra 7 · gpt-6-luna 6</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `3o novembre 180S` | `30 novembre 1805` | `30 novembre 1805` |
| `5,ooo` | `5,000` | — |
| `en Hollande, Il` | `en Hollande. Il` | — |
| `empecc reur` | `empereur` | — |
| `idées î t?` | `idées ! »` | — |
| `grena-
diers` | `grenadiers` | — |
| `Arcli.` | `Arch.` | — |
| `5,ooo toises` | — | `5,000 toises` |
| `en Hollande, Il y aura` | — | `en Hollande. Il y aura` |
| `l'empecc reur` | — | `l'empereur` |
| `grena-
di` | — | `grenadiers` |
| `Arcli. de l'Emp.` | — | `Arch. de l'Emp.` |

</details>

<details><summary><code>corr-11-09533</code> : gpt-6.1-terra 2 · gpt-6-luna 2</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `1" décembre i8o5` | `1er décembre 1805` | — |
| `aux. premiers coups` | `aux premiers coups` | — |
| `( 1" décembre i8o5)` | — | `(1er décembre 1805)` |
| `aux. premiers` | — | `aux premiers` |

</details>

<details><summary><code>corr-11-09534</code> : gpt-6.1-terra 5 · gpt-6-luna 4</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `953 A.` | `9534.` | — |
| `ier décembre i8o5` | `1er décembre 1805` | `1er décembre 1805` |
| `Caffarelh` | `Caffarelli` | `Caffarelli` |
| `Canarelli` | `Caffarelli` | `Caffarelli` |
| `en ayant à droite` | `en avant à droite` | — |
| `en ayant` | — | `en avant` |

</details>

<details><summary><code>corr-11-09535</code> : gpt-6.1-terra 3 · gpt-6-luna 4</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `i" décembre` | `1er décembre` | — |
| `m-atin` | `matin` | — |
| `d'Haut-
poul` | `d'Hautpoul` | `d'Hautpoul` |
| `JOURNÉE DU 11` | — | `JOURNÉE DU 2` |
| `( i" décembre 1805)` | — | `(1er décembre 1805)` |
| `du m-atin` | — | `du matin` |

</details>

<details><summary><code>corr-11-09536</code> : gpt-6.1-terra 1 · gpt-6-luna 1</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `i8o5` | `1805` | `1805` |

</details>

<details><summary><code>corr-11-09537</code> : gpt-6.1-terra 4 · gpt-6-luna 5</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `frimajre` | `frimaire` | `frimaire` |
| `1800J` | `1805)` | `1805` |
| `Austerliiz` | `Austerlitz` | `Austerlitz` |
| `2 5 frimaire` | `25 frimaire` | `25 frimaire` |
| `NAPOLÉON.Moniteur` | — | `NAPOLÉON. Moniteur` |

</details>

<details><summary><code>corr-11-09538</code> : gpt-6.1-terra 4 · gpt-6-luna 4</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `k0,000` | `40,000` | `40,000` |
| `i5,ooo` | `15,000` | `15,000` |
| `Liechtenstein •` | `Liechtenstein` | — |
| `nom-
breuse` | `nombreuse` | `nombreuse` |
| `Liechtenstein • pour` | — | `Liechtenstein pour` |

</details>

<details><summary><code>corr-11-09539</code> : gpt-6.1-terra 2 · gpt-6-luna 2</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `i8o5` | `1805` | `1805` |
| `2 5 frimaire` | `25 frimaire` | `25 frimaire` |

</details>

<details><summary><code>corr-11-09540</code> : gpt-6.1-terra 1 · gpt-6-luna 1</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `i8o5` | `1805` | `1805` |

</details>

<details><summary><code>corr-11-09541</code> : gpt-6.1-terra 29 · gpt-6-luna 24</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `Austerlitt` | `Austerlitz` | `Austerlitz` |
| `12 frimaire au xiv` | `12 frimaire an xiv` | — |
| `i8o5` | `1805` | `1805` |
| `5o hommes` | `50 hommes` | `50 hommes` |
| `luimême` | `lui-même` | `lui-même` |
| `présomp-
tion` | `présomption` | — |
| `jusqu à` | `jusqu'à` | `jusqu'à` |
| `c Avant c demain au soir, cette armée est à moi."` | `« Avant demain au soir, cette armée est à moi. »` | `« Avant demain au soir, cette armée est à moi. »` |
| `grenadiers « de l'armée` | `grenadiers de l'armée` | — |
| `t'a« mènerons` | `t'amènerons` | — |
| `russe, pour « célébrer` | `russe, pour célébrer` | — |
| `couronnement, n` | `couronnement. »` | — |
| `Voila la plus belle soirée "de ma vie` | `« Voilà la plus belle soirée de ma vie` | — |
| `la « guerre. y` | `la guerre. »` | — |
| `forrnait` | `formait` | `formait` |
| `le maréchal Berthier.` | `le maréchal Berthier,` | — |
| `ennemis;??` | `ennemis! »` | `ennemis; »` |
| `du he de ligne` | `du 4e de ligne` | `du 4e de ligne` |
| `l'étatmajor` | `l'état-major` | `l'état-major` |
| `la ou 15 généraux` | `12 ou 15 généraux` | `10 ou 15 généraux` |
| `î 5 ou 1,600 blessés` | `1,500 ou 1,600 blessés` | — |
| `du ke n'a été rompu` | `du 4e n'a été rompu` | — |
| `SaintHilaire` | `Saint-Hilaire` | — |
| `L' armée` | `L'armée` | — |
| `io5,ooo` | `105,000` | — |
| `Puisset-elle` | `Puisse-t-elle` | `Puisse-t-elle` |
| `géné-
ration` | `génération` | `génération` |
| `Em pereur` | `Empereur` | `Empereur` |
| `guerre. )` | `guerre.)` | — |
| `1 Pièce n° 9533.` | — | `` |
| `A« mènerons` | — | `amènerons` |
| `n L'Empereur` | — | `» L'Empereur` |
| `Voila` | — | `Voilà` |
| `y Si l'ennemi` | — | `» Si l'ennemi` |
| `L'Empereur, avec son fidèle compagnon de guerre le maréchal Berthier.` | — | `` |
| `l'ivresse
et des cris tumultueux` | — | `l'ivresse et des cris tumultueux` |
| `à î 5 ou 1,600 blessés` | — | `à 1,500 ou 1,600 blessés` |
| `du ke` | — | `du 4e` |
| `io5,ooo hommes` | — | `105,000 hommes` |

</details>

<details><summary><code>corr-11-09542</code> : gpt-6.1-terra 4 · gpt-6-luna 3</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `(~ décembre 1805)` | `(4 décembre 1805)` | — |
| `ou doit venir` | `on doit venir` | `où doit venir` |
| `Cettenuit` | `Cette nuit` | `Cette nuit` |
| `4o,ooo` | `40,000` | `40,000` |

</details>

<details><summary><code>corr-11-09543</code> : gpt-6.1-terra 1 · gpt-6-luna 2</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `i8o5` | `1805` | `1805` |
| `prince de Bohan` | — | `prince de Rohan` |

</details>

<details><summary><code>corr-11-09544</code> : gpt-6.1-terra 4 · gpt-6-luna 3</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `95M.` | `9544.` | — |
| `Austeriitz` | `Austerlitz` | `Austerlitz` |
| `ih frimaire` | `14 frimaire` | `14 frimaire` |
| `3o,ooo` | `30,000` | `30,000` |

</details>

<details><summary><code>corr-11-09545</code> : gpt-6.1-terra 7 · gpt-6-luna 7</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `Austeriitz` | `Austerlitz` | `Austerlitz` |
| `1Z1 frimaire` | `14 frimaire` | `14 frimaire` |
| `a y novembre` | `27 novembre` | `27 novembre` |
| `copie 1;` | `copie;` | — |
| `36,ooo` | `36,000` | `36,000` |
| `ha-ut` | `haut` | `haut` |
| `prospérité l.` | `prospérité.` | `prospérité 1.` |
| `n"` | — | `n°` |

</details>

<details><summary><code>corr-11-09546</code> : gpt-6.1-terra 68 · gpt-6-luna 35</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `d frimaire an xiv (5 décembre i8o5)` | `14 frimaire an xiv (5 décembre 1805)` | — |
| `d' Allemagne` | `d'Allemagne` | `d'Allemagne` |
| `rtOn` | `« On` | `On` |
| `envoyée. -r,` | `envoyée. »` | — |
| `monde. 77` | `monde. »` | `monde. »` |
| `KÏ1` | `« Il` | `«` |
| `a v raison. D` | `a « raison. »` | — |
| `ornais, ajouta-t-il` | `« mais, ajouta-t-il` | `mais, ajouta-t-il` |
| `«■ Pologne` | `« Pologne` | `« Pologne` |
| `prussienne, v` | `prussienne. »` | — |
| `propres officiers, v` | `propres officiers. »` | — |
| `deux mois, n` | `deux mois. »` | — |
| `plaire."` | `plaire. »` | — |
| `1 5 0` | `150` | `150` |
| `surle-champ` | `sur-le-champ` | `sur-le-champ` |
| `tda victoire est-elle bien assurée 7"` | `« la victoire est-elle bien assurée ? »` | — |
| `ornais j'ai bien fait mon devoir."` | `« mais j'ai bien fait mon devoir. »` | — |
| `ko drapeaux` | `40 drapeaux` | `40 drapeaux` |
| `aperçoiventils` | `aperçoivent-ils` | `aperçoivent-ils` |
| `«content de nous 7"` | `« content de nous ? »` | — |
| `2 8e de ligne` | `28e de ligne` | — |
| `cc J'espère que cc les Normands se distingueront aujourd'hui.??` | `« J'espère que « les Normands se distingueront aujourd'hui. »` | — |
| `5 7e` | `57e` | `57e` |
| `le Terrible."` | `le Terrible. »` | — |
| `cc J'ai livré trente bacc tailles` | `« J'ai livré trente ba« tailles` | — |
| `été cc si décidée et les destins si peu balancés."` | `été « si décidée et les destins si peu balancés. »` | — |
| `Réjouissezvous` | `Réjouissez-vous` | `Réjouissez-vous` |
| `aujourd'hui.??` | `aujourd'hui. »` | — |
| `1 5 pièces` | `15 pièces` | `15 pièces` |
| `i,5 oo prisonniers` | `1,500 prisonniers` | — |
| `du ihe de ligne` | `du 14e de ligne` | — |
| `4 3 e` | `43e` | `43e` |
| `ike` | `14e` | `11e` |
| `4oe` | `40e` | `40e` |
| `décidé a vaincre` | `décidé à vaincre` | — |
| `mes pièces.??` | `mes pièces. »` | — |
| `j'ap« précie` | `j'ap« précie` | — |
| `à la gloire, n` | `à la gloire. »` | — |
| `militaire, D` | `militaire. »` | — |
| `(tl)ltes à votre maître` | `« Dites à votre maître` | — |
| `cent r ans` | `cent « ans` | `cent ans` |
| `avec sûreté? n` | `avec sûreté? »` | — |
| `deux -empereurs` | `deux empereurs` | — |
| `leur entrevue. ¡,` | `leur entrevue. »` | — |
| `r Et qu'est-ce?"` | `« Et qu'est-ce? »` | — |
| `chez Ci elle` | `chez « elle` | — |
| `Premier ConsuL"` | `Premier Consul. »` | — |
| `— Quelle garantie faut-il pour cela???` | `— « Quelle garantie faut-il pour cela? »` | — |
| `\rSire, votre parole. r` | `« Sire, votre parole. »` | — |
| `, Je vous la donne.??` | `« Je vous la donne. »` | — |
| `l'em-
pereur` | `l'empereur` | — |
| `points d'attaque. ??` | `points d'attaque. »` | — |
| `l'Empereur. ??` | `l'Empereur. »` | — |
| `(ne vois le feu` | `je vois le feu` | — |
| `mesurer avec lui. ??` | `mesurer avec lui. »` | — |
| `- Ci Sire` | `- « Sire` | — |
| `surpasserez peut-être. n` | `surpasserez peut-être. »` | — |
| `l'emii pereur` | `l'em« pereur` | — |
| `je le suis aussi.??` | `je le suis aussi. »` | — |
| `l'em pereur` | `l'empereur` | — |
| `si Ci Votre Majesté` | `si « Votre Majesté` | — |
| `a cr tant de qualités` | `a « tant de qualités` | — |
| `heureuse et aimée."` | `heureuse et aimée. »` | — |
| `madame de Colloredo."` | `madame de Colloredo. »` | — |
| `sots et des intrigants???` | `sots et des intrigants? »` | — |
| `suivre cc ma victoire` | `suivre « ma victoire` | — |
| `enfin cc quelques larmes` | `enfin « quelques larmes` | — |
| `seront versées, v` | `seront versées. »` | — |
| `d frimaire` | — | `14 frimaire` |
| `i8o5` | — | `1805` |
| `«répété` | — | `répété` |
| `v raison. D` | — | `« raison. »` |
| `ornais j'ai` | — | `mais j'ai` |
| `tda victoire` | — | `ta victoire` |
| `bien assurée 7` | — | `bien assurée ?` |
| `2 8e` | — | `28e` |
| `bacc tailles` | — | `batailles` |
| `i,5 oo` | — | `1,500` |
| `ihe de ligne` | — | `1er de ligne` |
| `(tl)ltes` | — | `Dites` |
| `(ne vois` | — | `je vois` |
| `emii pereur` | — | `empereur` |
| `em pereur` | — | `empereur` |
| `cr tant` | — | `« tant` |
| `intrigants???` | — | `intrigants ?` |

</details>

<details><summary><code>corr-11-09547</code> : gpt-6.1-terra 1 · gpt-6-luna 1</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `seu l` | `seul` | — |
| `pour vous seu l` | — | `pour vous seul` |

</details>

<details><summary><code>corr-11-09548</code> : gpt-6.1-terra 9 · gpt-6-luna 7</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `95A8.` | `9548.` | `9548.` |
| `18o5 )` | `1805)` | — |
| `nom breux` | `nombreux` | `nombreux` |
| `«II` | `« Il` | — |
| `récompense ser` | `récompenser` | `récompenser` |
| `gens."` | `gens. »` | — |
| `com battant` | `combattant` | `combattant` |
| `dixneuf` | `dix-neuf` | — |
| `suivantel` | `suivante` | `suivante` |
| `18o5` | — | `1805` |
| `«II me faut` | — | `«Il me faut` |

</details>

<details><summary><code>corr-11-09549</code> : gpt-6.1-terra 2 · gpt-6-luna 2</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `Austeriitz` | `Austerlitz` | `Austerlitz` |
| `i8o5` | `1805` | `1805` |

</details>

<details><summary><code>corr-11-09550</code> : gpt-6.1-terra 15 · gpt-6-luna 11</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `i8o5` | `1805` | `1805` |
| `blessé ,` | `blessé,` | — |
| `je cc meurs` | `je meurs` | — |
| `participé «à` | `participé à` | — |
| `Il me « suffit` | `Il me suffit` | — |
| `la « recommander. r>` | `la recommander. »` | — |
| `Marisy 1` | `Marisy` | — |
| `ci-joints2` | `ci-joints` | `ci-joints` |
| `2 7,000` | `27,000` | `27,000` |
| `4 5,ooo` | `45,000` | — |
| `vingtquatre` | `vingt-quatre` | — |
| `quatrevingt` | `quatre-vingt` | — |
| `Relgique` | `Belgique` | — |
| `5oo` | `500` | — |
| `( En` | `(En` | — |
| `« je cc meurs` | — | `« je meurs` |
| `«à une victoire` | — | `à une victoire` |
| `« suffit de vous dire` | — | `suffit de vous dire` |
| `recommander. r>` | — | `recommander. »` |
| `Marisy 1 et Demont` | — | `Marisy et Demont` |
| `4 5,ooo hommes` | — | `45,000 hommes` |
| `la Relgique` | — | `la Belgique` |
| `5oo officiers` | — | `500 officiers` |

</details>

<details><summary><code>corr-11-09551</code> : gpt-6.1-terra 2 · gpt-6-luna 2</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `Austerlilz` | `Austerlitz` | `Austerlitz` |
| `i8o5` | `1805` | `1805` |

</details>

<details><summary><code>corr-11-09552</code> : gpt-6.1-terra 3 · gpt-6-luna 3</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `i8o5` | `1805` | `1805` |
| `Saint- Germain` | `Saint-Germain` | `Saint-Germain` |
| `ART. à.` | `ART. 4.` | `ART. 4.` |

</details>

<details><summary><code>corr-11-09621</code> : gpt-6.1-terra 3 · gpt-6-luna 4</summary>

| OCR | gpt-6.1-terra | gpt-6-luna |
|---|---|---|
| `Schœnbruon` | `Schœnbrunn` | `Schœnbrunn` |
| `XIT` | `XIV` | `XIV` |
| `97 décembre i8o5` | `27 décembre 1805` | — |
| `97 décembre` | — | `27 décembre` |
| `i8o5` | — | `1805` |

</details>

## 2. Graphe : lecture des 31 pièces

| Texte lu | Lecture | Mentions | Identifiées | dont Wikidata par script | Nœuds | Doublons probables | Liens | Citations rejetées | Coût |
|---|---|---|---|---|---|---|---|---|---|
| Texte brut (OCR) | lecture simple gpt-6-luna | 455 | 313 (69%) | 116 | 245 | 10 | 264 | 0 | 0.040 $ |
| Texte brut (OCR) | lecteur outillé gpt-4.1-mini | 288 | 225 (78%) | 0 | 179 | 0 | 206 | 5 | 0.644 $ |
| Corrigé par gpt-6-luna | lecture simple gpt-6-luna | 464 | 317 (68%) | 117 | 252 | 5 | 294 | 1 | 0.040 $ |
| Corrigé par gpt-6.1-terra | lecture simple gpt-6-luna | 457 | 326 (71%) | 118 | 241 | 8 | 286 | 2 | 0.039 $ |
| Corrigé par gpt-6.1-terra | lecteur outillé gpt-4.1-mini | 271 | 202 (75%) | 0 | 172 | 4 | 170 | 2 | 0.610 $ |

*Identifiées* : rattachées à une entité Wikidata (registre, recherche du lecteur outillé, ou recherche par script quand un seul résultat porte exactement le nom donné). *Doublons probables* : formes non identifiées contenues dans une autre (« Austerlitz » / « bataille d'Austerlitz ») : autant de nœuds qui devraient n'en faire qu'un.

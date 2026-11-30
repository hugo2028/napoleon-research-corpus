# Dates à vérifier

Produit par `scripts/check_header_dates.py` (rien n'est modifié). Trois témoins : date grégorienne de l'en-tête, date républicaine de l'en-tête, médiane des lettres voisines par numéro. Récits de Sainte-Hélène exclus. Liste complète : `napoleon-corpus/metadata/date_check.csv`.

17261 documents.

| Verdict | Documents |
|---|---:|
| pas de date en tête | 11626 |
| cohérente | 5225 |
| en-tête douteux (base confirmée par les voisines) | 208 |
| sans en-tête, loin des voisines | 116 |
| désaccord à trancher | 58 |
| en-tête contradictoire, non tranché | 21 |
| base fausse (en-tête confirmé par les voisines) | 5 |
| date lue, absente en base | 2 |

## En-tête douteux (base confirmée par les voisines)

| id | Titre | En base | En-tête | Voisines | Début du texte |
|---|---|---|---|---|---|
| 26 | 22. AU CITOYEN MAIGNET. | 1794-02-28 | 1796-02-29 | 1794-02-28 | Héraclée, 10 ventôse an IV (28 février 1796). Il est encore arrivé ce soir des b |
| 42 | 29. AU CITOYEN PILLE, MEMBRE DE LA COMMISSION DE L'ORGANISATION DES AR | 1794-06-16 | 1803-06-17 | 1794-06-11 | Quartier général, Nice, 28 prairial an 11 (16 juin 179/1). L'escadre mouille au  |
| 57 | 31. AU CITOYEN BERLIER. | 1794-06-25 | 1803-06-26 | 1794-06-21 | Antibes, 7 messidor an 11 (15 juin 179^1). Je suis peu satisfait de l'activité q |
| 118 | 68. A JOSEPH BUONAPARTE. | 1795-09-12 | 1796-09-12 | 1795-09-17 | Paris, 26 fructidor an IV (12 septembre 1796). Comme je pense que l'on ne manque |
| 772 | 622. AU GÉNÉRAL DOMMARTIN. | 1796-06-12 | 1796-05-21 | 1796-06-12 | Quartier général, Pavie, 2 prairial an IV, 12 juin. Il est ordonné au général de |
| 2594 | 4375. AU GÉNÉRAL KLEBER. | 1799-08-21 | 1800-08-23 | 1799-08-22 | Quartier général, Alexandrie, 5 fructidor an VIII. Il est ordonné au général Kle |
| 2647 | 4419. AU MINISTRE DE LA GUERRE. | 1799-12-07 | 1799-11-10 | 1799-12-08 | Le ministre de la guerre fera faire à Versailles, pour le général Heurnollville, |
| 2754 | 7147. ARRÊTÉ. | 1803-10-01 | 1801-09-30 | 1803-10-03 | Paris, 8 vendémiaire an dix, premier octobre mil huit cent trois. Article premie |

## Sans en-tête, loin des voisines

| id | Titre | En base | En-tête | Voisines | Début du texte |
|---|---|---|---|---|---|
| 13 | 13. AU MINISTRE DE LA GUERRE. | 1793-07-03 |  /  | 1793-12-29 | Le fort Saint-Nicolas n'est pas susceptible d'un quart d'heure de défense. Les t |
| 69 | 38. AU CITOYEN MANCEAUX. | 1794-12-05 |  /  | 1795-01-24 | La Lance te remettra cette lettre. Un équipage d'artillerie de siège va arriver  |
| 70 | 39. A JOSEPH BUONAPARTE. | 1795-05-28 |  /  | 1795-03-04 | L'on arrête ici les Messieurs à cravates vertes, que l'on soupçonne être des mem |
| 1938 | 111. Le citoyen Conté fera faire, dans le plus court délai possible, c | 1799-01-14 |  /  | 1799-04-20 | Article 3. Le citoyen Venture fournira à l'imprimerie arabe cinq ouvriers turcs; |
| 2525 | 1321. AU GÉNÉRAL LAN \ ES. | 1799-07-27 |  /  | 1798-11-18 | Le général en chef ordonne, Citoyen Général, qu'il soit établi, cette nuit, deux |
| 2600 | 1382. AU DIRECTOIRE EXÉCUTIF. | 1799-10-10 |  /  | 1798-09-23 | Citoyens Directeurs, depuis mon départ de France je n'ai reçu qu'une seule fois  |
| 3274 | 7775. A M. CHAPTAL. | 1802-09-03 |  /  | 1804-05-25 | Monsieur Chaptal, Ministre de l'intérieur, le douze fructidor an dix, j'ai arrêt |
| 3478 | 7960. NOTE ANNEXÉE A LA PIÈCE PRÉCÉDENTE. | 1801-10-09 |  /  | 1804-08-25 | Le soussigné a reçu l'ordre de déclarer que, toutes les fois que la cour de Russ |

## Désaccord à trancher

| id | Titre | En base | En-tête | Voisines | Début du texte |
|---|---|---|---|---|---|
| 4 | 3. AU CITOYEN GASSENDI, LIEUTENANT-COLONEL D'ARTILLERIE. | 1793-11-01 | 1793-11-11 | 1793-11-07 | Oilioules, 1er brumaire an II, 11 novembre 1793. Je n'ai point reçu de vos lettr |
| 433 | 327. AU GÉNÉRAL BARON DE LA TOUR. | 1796-05-08 | 1796-05-04 | 1796-05-05 | Quartier général, Tortone, 15 floréal an IV (h mai 1796). Le marquis de Saint-Ma |
| 8773 | N° III | 1804-09-20 | 1804-05-20 |  | Extrait d'une lettre du capitaine-général Decaen au ministre de la marine et des |
| 8812 | Lettre au ministre de la Marine | 1809-01-10 | 1809-01-29 |  | Paris, 29 janvier 1809. Monsieur Decrès, mon intention est que vous donniez ordr |
| 8876 | Lettre au ministre de la Marine | 1810-12-07 | 1810-12-13 |  | Monsieur le comte Degrés, le capitaine Montcabrié ne peut pas rester à Hambourg. |
| 8938 | Lettre au ministre de la Marine | 1806-09-05 | 1790-08-22 |  | Article 35, titre 2, du Code pénal des vaisseaux, du 22 août 1790 : « Tout comma |
| 20878 | 104. à 107. — | 1810-01-23 | 1810-01-01 | 1809-11-02 | DÉCRETS. — (1er janvier 1810.) Décret pour l’érection sur le pont de la Concorde |
| 21341 | 571. INSTRUCTION PUBLIQUE. — | 1811-08-23 | 1811-04-01 | 1811-05-22 | 571. INSTRUCTION PUBLIQUE. Journaux. — (1er avril 1811.) L'Empereur se plaint au |

## En-tête contradictoire, non tranché

| id | Titre | En base | En-tête | Voisines | Début du texte |
|---|---|---|---|---|---|
| 5 | 3. AU CITOYEN GASSENDI, LIEUTENANT-COLONEL D'ARTILLERIE. | 1793-11-11 | 1793-11-11 / 1793-10-22 | 1793-11-02 | Oilioules, 1er brumaire an II (11 novembre 1793). À votre égard, en ayant envoyé |
| 1862 | 3785. AUX HABITANTS DU CAIRE. | 1798-12-01 | 1798-12-01 / 1799-01-07 | 1798-12-19 | Quartier général, au Caire, 18 nivôse an VII, 1er décembre 1798. J'ai été fâché  |
| 2229 | 4092. A L'ADJUDANT GÉNÉRAL ALMERAS. | 1799-04-19 | 1799-04-19 / 1799-04-14 | 1799-04-15 | Quartier général, devant Acre, 25 germinal an VII (19 avril 1799). Je vous ai ex |
| 2599 | 4381. AU COMMANDANT DES ARMES A TOULON. | 1799-10-09 | 1799-10-09 / 1796-10-08 | 1799-08-22 | Fréjus, 17 vendémiaire an V (9 octobre 1799). L'armée d'Égypte, Citoyen Commanda |
| 2872 | 7299. AU CITOYEN FLEURIEU. | 1803-11-21 | 1813-11-21 / 1802-11-20 | 1803-11-20 | Paris, 29 brumaire an onze, 21 novembre 1813. Citoyen Fleurieu, conseiller d'Éta |
| 3446 | 7931. A L'IMPÉRATRICE JOSÉPHINE. | 1804-08-01 | 1800-08-01 / 1802-08-14 | 1804-08-15 | Ostende, 26 thermidor an dix (1er août 1800). Mon amie, je n'ai pas reçu de tes  |
| 8686 | Lettre au ministre de la Marine | 1804-05-01 | 1804-05-01 / 1803-05-01 |  | Saint-Cloud, le 11 floréal an 11, premier mai 1804. Vous ferez connaître à ce no |
| 12102 | 6239. AU GÉNÉRAL BERTHIER, MINISTRE DE LA GUERRE. | 1802-08-07 | 1790-08-22 / 1799-09-14 | 1802-08-07 | Tous les individus qui n'ont pas servi la République ne doivent pas jouir du bén |

## Base fausse (en-tête confirmé par les voisines)

| id | Titre | En base | En-tête | Voisines | Début du texte |
|---|---|---|---|---|---|
| 432 | 326. AU GÉNÉRAL BARON DE LA TOUR. | 1796-05-08 | 1796-05-04 | 1796-05-04 | Quartier général, Tortone, 15 floréal an IV (h mai 1796). Sous peu de jours, Mon |
| 1019 | 819. AU CITOYEN RONAT, CAPITAINE À LA 5 Ie DEMI-BRIGADE. | 1796-08-19 | 1796-07-19 | 1796-08-01 | Quartier général, Brescia, 1er thermidor an IV, 19 août 1796. J'ai vu avec peine |
| 1870 | 3791. AU CHEF DE BRIGADE BESSIÈRES. | 1798-12-13 | 1798-12-23 | 1798-12-22 | Quartier général, au Caire, 3 nivôse an VII (13 décembre 1798). Vous voudrez bie |
| 18452 | 307. Les hommes qui ont servi la politique de Versailles.ne peuvent di | 1807-12-23 | 1807-12-06 | 1807-10-23 | DIVISION D'OBSERVATION DES PYRÉNÉES OCCIDENTALES. (6 décembre 1807.) Sa composit |
| 20891 | 42. Allocution au Sénat, 42. — | 1809-11-28 | 1809-10-30 | 1809-11-01 | REYNIER, général de division. — (30 octobre 1809) Ordre à ce général de revenir  |

## Date lue, absente en base

| id | Titre | En base | En-tête | Voisines | Début du texte |
|---|---|---|---|---|---|
| 25693 | ORDRE DU JOUR. | 1814 | 1806-09-05 |  | Le 5 septembre 1806, il fut nommé chef de bataillon, en récompense de ses servic |
| 26137 | 8359. A M. BARBÉ-MARBOIS. | 1805-02 | 1800-02-24 | 1805-02-23 | A M. BARBÉ-MARBOIS. La Malmaison, 5 ventôse an VIII (février 1800). Je vous prie |

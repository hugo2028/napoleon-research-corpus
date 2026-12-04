# Banc des dates v2 (gratuit)

Produit par `scripts/v2_bench_dates.py` ; aucune requête, aucun modèle.

**21984 pièces** de la Correspondance (tomes 1-28) découpées en v2.

## 1. Source de la date (règles v2)

| Source | Pièces | Part |
|---|---|---|
| grégorien | 11466 | 52.2% |
| grégorien = républicain | 6439 | 29.3% |
| républicain | 1535 | 7.0% |
| jour et mois lus, année des voisines | 1119 | 5.1% |
| sans date | 545 | 2.5% |
| mois lu, jour inconnu, année des voisines | 470 | 2.1% |
| grégorien, année corrigée par les voisines | 410 | 1.9% |

Conflits signalés par `v2_metadonnees.py` : 1079 ; pièces hors de la suite chronologique : 28.

## 2. Les deux calendriers imprimés, recalculés

Lignes où les deux dates sont lisibles sans deviner (chiffres propres) : 3976. Désaccords : **310** (7.8%) : plus de 10 jours 203, 2-10 jours 96, ±1 jour 11.

Un écart d'un jour est souvent une erreur de l'édition elle-même (ou de notre table des débuts d'année) ; un grand écart, une faute d'OCR sur l'un des deux. Exemples (les plus grands écarts) :

| Pièce | Ligne de date | Républicain → | Grégorien imprimé | Date v2 |
|---|---|---|---|---|
| corr-03-02096 | Quartier général, Milan, 25 thermidor an V (12 août 1707). | 1797-08-12 | 1707-08-12 | 1797-08-12 |
| corr-09-07294 | Saint-Cloud, 27 brumaire an iii (19 novembre 1808). | 1794-11-17 | 1808-11-19 | 1803-11-19 |
| corr-08-06492 | Saint-Cloud, 27 frimaire an Il (18 décembre 1803). | 1793-12-17 | 1803-12-18 | 1802-12-18 |
| corr-06-04579 | Paris, 22 pluviôse an VIII (11 février 1809). | 1800-02-11 | 1809-02-11 | 1800-02-11 |
| corr-07-06195 | Paris, 1er thermidor an IL (20 juillet 1802). | 1794-07-19 | 1802-07-20 | 1802-07-20 |
| corr-07-05441 | Paris, 14 ventôse an Il. (5 mars 1801). | 1794-03-04 | 1801-03-05 | 1801-03-05 |
| corr-08-06318 | Paris, 23 fructidor an x ( 10 septembre 1809). | 1802-09-10 | 1809-09-10 | 1802-09-10 |
| corr-08-06423 | Dieppe, 21 brumaire an xi (12 novembre 1809). | 1802-11-12 | 1809-11-12 | 1802-11-12 |
| corr-08-06426 | Saint-Cloud, 26 brumaire an xi ( 17 novembre 1809 ). | 1802-11-17 | 1809-11-17 | 1802-11-17 |
| corr-08-06432 | Saint-Cloud, 26 brumaire an xi ( 17 novembre 1809). | 1802-11-17 | 1809-11-17 | 1802-11-17 |
| corr-08-06466 | Saint-Cloud, 10 frimaire an xi ( 1er décembre 1809). | 1802-12-01 | 1809-12-01 | 1802-12-01 |
| corr-08-06483 | Saint-Cloud, 20 frimaire an xi ( 11 décembre 1809 ). | 1802-12-11 | 1809-12-11 | 1802-12-11 |
| corr-08-06487 | Saint-CIoud, 22 frimaire an xi ( 1 3 décembre 1809). | 1802-12-13 | 1809-12-03 | 1802-12-13 |
| corr-08-06393 | Paris, 5 brumaire an xi ( 2 7 octobre 1809). | 1802-10-27 | 1809-10-07 | 1802-10-27 |
| corr-03-02000 | Mornbello. 19 messidor an V (1 juillet 1791). | 1797-07-07 | 1791-07-01 | 1797-07-07 |

## 3. Date v1 contre date v2 (même numéro de pièce)

| Cas | Pièces |
|---|---|
| identiques | 13218 |
| numéro absent de la v1 | 7213 |
| écart ≤ 1 an | 578 |
| une des deux sans date au jour | 465 |
| écart ≤ 3 jours | 342 |
| écart > 1 an | 168 |

## 4. Sur l'étalon relu à la main

50 pièces datées au jour dans l'étalon : date v2 par règles exacte **46/50** ; date v1 exacte **28/32** (pièces présentes en v1).


# Banc des corrections d'OCR déjà payées (gratuit)

Produit par `scripts/v2_bench_corrections.py`. Classement automatique par règles : une indication pour régler les garde-fous, pas une note de qualité (la qualité se mesure sur l'étalon).

## sujet_campagne1805_gpt-6.1-terra_low

695 requêtes, 1979 corrections, JSON invalides : 0.

| Nature | Corrections | Part |
|---|---|---|
| petite correction de lettres | 912 | 46.1% |
| chiffres lus (OCR) | 375 | 18.9% |
| espaces ou césure | 345 | 17.4% |
| ponctuation | 174 | 8.8% |
| accents seulement | 110 | 5.6% |
| mot remplacé (ressemblance < 0,6) | 40 | 2.0% |
| nombre changé de valeur | 18 | 0.9% |
| suppression | 5 | 0.3% |

Date du modèle contre date v2 par règles : identiques 481, même mois, jour différent 16.

- *nombre changé de valeur* : corr-11-09134#1 : « 180Ù » → « 1805 » ; corr-11-09160#1 : « 70 36' » → « 7° 36' » ; corr-11-09164#1 : « 3o août » → « 30 août » ; corr-11-09170 : « 3i août 1800 » → « 31 août 1805 »
- *mot remplacé (ressemblance < 0,6)* : corr-11-09135 : « 1111 » → « XIII » ; corr-11-09137#3 : « W i mereux soit trans p ort é e à Bou l o g ne, exce p t é une division de c h a l ou p es Wimereux » → « Wimereux » ; corr-11-09143#1 : « oavs » → « pays » ; corr-11-09146 : « XIlT » → « XIII »
- *accents seulement* : corr-11-09131 : « ses états a la paix » → « ses états à la paix » ; corr-11-09132 : « Wûrzburg » → « Würzburg » ; corr-11-09134#3 : « Murât » → « Murat » ; corr-11-09137#2 : « qui est lè plus faible » → « qui est le plus faible »
- *suppression* : corr-11-09192 : « ] ]~ » → «  » ; corr-11-09307 : « site » → «  » ; corr-11-09309 : «  • » → «  » ; corr-11-09419 : « r lecteur de venir à Munic h ; s'i l veut me voir, il faut qu'i l  » → «  »

## sujet_austerlitz_gpt-6.1-terra_low

31 requêtes, 204 corrections, JSON invalides : 0.

| Nature | Corrections | Part |
|---|---|---|
| petite correction de lettres | 96 | 47.1% |
| espaces ou césure | 45 | 22.1% |
| ponctuation | 29 | 14.2% |
| chiffres lus (OCR) | 26 | 12.7% |
| mot remplacé (ressemblance < 0,6) | 5 | 2.5% |
| accents seulement | 3 | 1.5% |

Date du modèle contre date v2 par règles : identiques 30, même mois, jour différent 1.

- *mot remplacé (ressemblance < 0,6)* : corr-11-09526 : « îboj » → « 1805 » ; corr-11-09548 : « «II » → « « Il » ; corr-11-09546 : « rtOn » → « « On » ; corr-11-09546 : « KÏ1 » → « « Il »
- *accents seulement* : corr-11-09526 : « Brùnn » → « Brünn » ; corr-11-09528 : « Brùnn » → « Brünn » ; corr-11-09546 : « décidé a vaincre » → « décidé à vaincre »

## sujet_austerlitz_gpt-6-luna_low

31 requêtes, 165 corrections, JSON invalides : 0.

| Nature | Corrections | Part |
|---|---|---|
| petite correction de lettres | 79 | 47.9% |
| espaces ou césure | 36 | 21.8% |
| chiffres lus (OCR) | 25 | 15.2% |
| ponctuation | 13 | 7.9% |
| accents seulement | 6 | 3.6% |
| mot remplacé (ressemblance < 0,6) | 4 | 2.4% |
| suppression | 2 | 1.2% |

Date du modèle contre date v2 par règles : identiques 30, même mois, jour différent 1.

- *mot remplacé (ressemblance < 0,6)* : corr-11-09526 : « îboj » → « 1805 » ; corr-11-09546 : « KÏ1 » → « « » ; corr-11-09546 : « ike » → « 11e » ; corr-11-09546 : « (tl)ltes » → « Dites »
- *accents seulement* : corr-11-09526 : « Brùnn » → « Brünn » ; corr-11-09528 : « Brùnn » → « Brünn » ; corr-11-09528 : « A 100 toises » → « À 100 toises » ; corr-11-09531 : « Brûnn » → « Brünn »
- *suppression* : corr-11-09541 : « 1 Pièce n° 9533. » → «  » ; corr-11-09541 : « L'Empereur, avec son fidèle compagnon de guerre le maréchal Berthier. » → «  »


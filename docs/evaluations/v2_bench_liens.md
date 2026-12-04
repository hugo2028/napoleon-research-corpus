# Banc des liens entre sources (gratuit)

Produit par `scripts/v2_bench_liens.py` : empreintes de 5 mots (pliés, une sur 8), seuil de rattachement 30% des empreintes du passage. Aucune requête, aucun modèle. Table v1 → v2 : `data/v2/v1_vers_v2.json`.

## 1. Passages de la Correspondance v1 → pièces v2

| Cas | Passages v1 |
|---|---|
| rattaché à la même pièce | 19049 |
| rattaché, mais à une autre pièce que son titre | 5564 |
| rattaché à : Œuvres Sainte-Hélène | 807 |
| sans pièce v2 correspondante | 514 |
| trop court pour juger | 498 |
| rattaché à : Panckoucke | 211 |
| rattaché à : recueils | 159 |
| rattaché à : bulletins Pascal | 2 |

## 2. Pièces v2 qu'aucun passage v1 ne couvre

**5500 pièces sur 21984** (25.0%), 896,975 mots : ce que la base actuelle n'a pas (lettres perdues ou amputées par le découpage v1, ou trop abîmées pour être reconnues). Exemples : corr-01-00096, corr-01-00099, corr-01-00111, corr-01-00122, corr-01-00157, corr-01-00161, corr-01-00162, corr-01-00177, corr-01-00180, corr-01-00184.

## 3. Autres sources v1

| Source v1 | Où elle tombe en v2 |
|---|---|
| campagnes | Œuvres Sainte-Hélène 21 |
| bulletins | sans pièce v2 correspondante 445, Panckoucke 427, correspondance 257, bulletins Pascal 246, Œuvres Sainte-Hélène 10, trop court pour juger 9, recueils 3 |
| lettres-amour-imperiales | recueils 64, correspondance 31, sans pièce v2 correspondante 3, trop court pour juger 2 |

## 4. Compléments v2 : présents dans la Correspondance ?

Comparé au drapeau que pose le script de chaque complément (part de mots communs avec la v2 ≥ 50 %).

| Fichier | Résultat |
|---|---|
| bulletins_complement.jsonl | absent / drapeau non : 191, présent / drapeau non : 4 |
| recueils.jsonl | absent / drapeau non : 135, présent / drapeau non : 3 |
| panckoucke.jsonl | absent / drapeau non : 286, absent / drapeau oui : 145, présent / drapeau non : 6, présent / drapeau oui : 1502 |
| opuscules.jsonl | absent / drapeau non : 22 |

## 5. Données dérivées liées à un passage v1

| Données | Références | Rattachables à une pièce v2 |
|---|---|---|
| tables de bataille (lectures_batailles.json) | 90 | 90 (100%) |
| citations du graphe (citations_graphe.json) | 669 | 660 (99%) |
| jeu de référence du graphe (60 tirés) | 60 | 53 (88%) |
| lectures au fil des visites (graphe_lu.sqlite) | 17 | 17 (100%) |

## 6. Pages Gallica

| Tomes | Pièces |
|---|---|
| t1-15 avec page | 13044 |
| t16-28 sans page | 8940 |

## Contrôle par sondage (ajouté à la main)

Les deux grands chiffres sont des bornes hautes, à lire avec prudence :

- **Pièces v2 sans v1 (5 500).** Sur 25 tirées au hasard (graine 1), une phrase de 4 mots prise au tiers, à la moitié
  ou aux deux tiers du texte v2 se retrouve telle quelle dans la v1 pour **13** d'entre elles : la pièce existe en v1,
  mais l'échantillonnage d'une empreinte sur 8 laisse trop peu d'empreintes aux pièces courtes (médiane 97 mots), ou
  son texte est rangé sous le titre d'une autre pièce. **Estimation : environ la moitié, soit 2 000 à 3 500 pièces
  réellement absentes ou méconnaissables en v1** (12/25, intervalle à 95 % ≈ 28-68 %). À mesurer sans
  échantillonnage avant d'en faire un chiffre public.
- **Passages v1 « rattachés à une autre pièce que leur titre » (5 564).** Une partie vient des passages de 200 mots
  qui chevauchent la fin d'une lettre et le début de la suivante (la plus grande part l'emporte), une autre des titres
  collés sur le texte d'une autre lettre (défaut connu de la v1). Le partage entre les deux n'est pas mesuré.
- **Lettre 22066 (dernière du tome 28).** En v1, 35 passages portent son titre : c'est l'index analytique de fin de
  tome collé sur la lettre au prince régent. La v2 écarte la table de fin de tome (`table_exclue_au_paragraphe`) : le
  défaut disparaît par construction.

# Base v2 : bilan, coût du nettoyage et suite (décembre 2026)

**Statut : en pause faute de budget. La base actuelle (v1, `data/rag/napoleon_clean.sqlite`) reste en service.**
Tout ce qui est gratuit est fait et versionné ; la suite demande une dépense, chiffrée ci-dessous. La méthode
détaillée est dans [`PIPELINE_V2.md`](PIPELINE_V2.md).

## 1. Ce qui est fait (gratuit, réutilisable tel quel)

| Étape | Résultat | Script |
|---|---|---|
| Découpage de la Correspondance (t. 1-28) en pièces entières | 21 984 pièces ; 99,64 % des numéros 1 à 22 066 retrouvés (80 manquants) ; contrôlé contre les tables de Gallica (99,5 %) et la base v1 | `v2_documents.py`, `v2_controle_decoupage.py` |
| Dates (grégorien et républicain, arbitrage par les voisines), lieu, structure (destinataire, corps, signature, provenance, notes) | 97,5 % des pièces datées ; dates exactes 47/55 sur l'échantillon | `v2_metadonnees.py`, `v2_structure.py` |
| Œuvres de Sainte-Hélène (t. 29-32), par chapitres | 143/143 titres des sommaires retrouvés ; niveaux 1, 2, 3 | `v2_oeuvres.py` |
| Compléments : bulletins (Pascal), recueils, Panckoucke, opuscules | 604 pièces absentes de la Correspondance | `v2_bulletins.py`, `v2_recueils.py`, `v2_panckoucke.py`, `v2_opuscules.py` |
| **Intégrité** : les scripts ne réécrivent jamais le texte | 32 tomes, 32,3 millions de caractères : 0 absent, 0 ajouté | `v2_controle_integrite.py` |
| Échantillon de référence | 62 pièces annotées à la main : 327 fautes d'OCR, 24 notes, dates, niveaux, voix mêlées | `v2_echantillon.py`, `napoleon-corpus/metadata/v2_echantillon/` |
| Notation d'un nettoyage contre l'étalon | validée sur deux témoins (copie : 0 % ; étalon : 100 %) | `v2_evaluer_nettoyage.py` |
| Nettoyage par corrections (le modèle décide, un script applique : aucune perte possible, chaque correction réversible) | prêt, testé | `v2_corrections.py`, `v2_consigne_corrections.md` |

Les sorties (`data/v2/`) ne sont pas versionnées : elles se reconstruisent en relançant les scripts dans l'ordre
(documents → métadonnées → structure → œuvres → bulletins → recueils → Panckoucke → opuscules → contrôle
d'intégrité → échantillon), en quelques minutes, sans frais.

## 2. Ce qui a été mesuré (essais payants : 7,83 $ au total)

Seuils fixés avant les essais : fautes d'OCR corrigées ≥ 90 %, notes de l'éditeur séparées ≥ 90 %, dates exactes
≥ 97 %, mots perdus < 1 %, mots ajoutés < 0,5 %.

| Modèle et méthode | OCR | Notes | Dates | Perdus | Coût du corpus entier (API Batch) |
|---|---|---|---|---|---|
| gpt-4.1-mini, corrections | 32 % | 29 % | 93 % | 0,2 % | ≈ 10 $ |
| gpt-5-mini (réflexion faible), corrections | 67 % | 71 % | 95 % | 0,2 % | ≈ 23 $ |
| gpt-5-mini (réflexion faible), corrections par tranches de 350 mots | 77 % | 79 % | 93 % | 0,7 % | ≈ 55 $ |
| gpt-4.1, réécriture | 91 % | 79 % | 95 % | **14,5 %** | ≈ 20 $ |
| **gpt-5 (réflexion faible), corrections** | **93 %** | **96 %** | **98 %** | 0,4 % | **≈ 180 $** |
| gpt-5 (réflexion minimal), corrections | 87 % | 75 % | 98 % | 0,7 % | ≈ 60 $ |
| gpt-5 minimal puis règles gratuites (`v2_corrections_regles.py`) | 87 % | 75 % | 98 % | 0,7 % | ≈ 60 $ |
| Règles seules, sans modèle | 14 % | 21 % | 85 % | 0,1 % | 0 $ |
| **gpt-6.1-terra (réflexion faible), corrections** | **96 %** | **96 %** | 95 % | 0,6 % | **≈ 35 $** |
| gpt-6-luna (réflexion faible), corrections | 85 % | 92 % | 98 % | 0,5 % | ≈ 4 $ |
| gpt-5 (réflexion faible), réécriture | 95 % | 96 % | 100 % | 0,9 % | ≈ 180 $ |

- **gpt-6.1-terra (2 décembre 2026) : la meilleure qualité d'OCR mesurée, cinq fois moins cher que gpt-5** (0,29 $ sur
  l'échantillon contre 1,53 $ : prix de sortie deux fois plus bas, et très peu de réflexion, 4 740 jetons contre
  109 184). Mots ajoutés 0,51 % (seuil 0,5 %) : ce sont de vraies corrections absentes de l'étalon (« 6e », « 65e »,
  « Rhin ») ; dates 52/55 (seuil 97 %) : un jour abîmé laissé au mois, une pièce sans date, et le 14 frimaire an XIV
  pris au 4 décembre comme l'imprime l'édition (gpt-5 et luna font la même erreur). **C'est le modèle à retenir**,
  avec un contrôle des dates par script (grégorien et républicain recalculés). gpt-6-luna : très bon marché, mais
  sous les seuils (OCR, voix mêlées).
- **gpt-5 en réflexion faible passe tous les seuils** (mesure du 2 décembre 2026, après correction de la notation : l'étiquette « auteur » des voix mêlées était comptée comme du texte ajouté ; mots ajoutés 0,29 %). **Seul gpt-5 atteint les seuils.** Son coût vient presque entièrement de sa réflexion (109 000 tokens sur
  132 000 en sortie sur l'échantillon), pas du texte.
- **Répartir** les pièces entre gpt-5 (les plus abîmées) et gpt-5-mini (les autres) ne suffit pas : gpt-5-mini
  rate des fautes partout ; il faut confier presque tout le texte à gpt-5 pour dépasser 90 %.
- Les modèles à moins de 90 % ne détruisent rien (méthode par corrections) : ce qu'ils ratent reste comme
  aujourd'hui. Environ 1 correction sur 6 hors étalon de gpt-5-mini modernise ou devine (« l'aigle française » →
  « français », « 3 ou 400 » → « 300 ou 400 ») : réversible, mais à traiter avant usage.

## 3. Budget nécessaire

| Poste | Coût estimé |
|---|---|
| Nettoyage, gpt-5 réflexion faible, méthode par corrections, API Batch | ≈ 180 $ (estimation haute : l'échantillon surreprésente les pièces difficiles) |
| Graphe refait sur la v2 (gpt-4.1-mini, `graphe/PROTOCOLE.md` v1.7) : lecture simple en API Batch (mesurée le 2 décembre 2026 : 0,0027 $ par pièce, ≈ 30 $ en Batch ; mais 30 % d'accord avec le lecteur outillé et 15 lettres sur 20 marquées difficiles : pas encore utilisable seule, voir `graphe/evaluations/essai_lecture_A_v1.md`), lecteur outillé sur ≈ 15 % de pièces difficiles (≈ 75-95 $, d'après 0,018 $ mesuré par pièce), NIL et profils (≈ 5-10 $) | ≈ 115 à 150 $ (corrigé le 2 décembre 2026 : l'estimation de 10 à 15 $ datait d'avant le lecteur outillé) |
| Vecteurs (`text-embedding-3-small`) | ≈ 0,20 $ |
| **Total pour atteindre les seuils** | **≈ 70 à 100 $** avec gpt-6.1-terra pour le nettoyage (≈ 35 $) et gpt-6-luna pour le graphe (lecture simple ≈ 15 $ en Batch, mesurée ; lecteur outillé sur les pièces difficiles et profils ≈ 20 à 50 $, à mesurer) ; mesures du 2 décembre 2026. Ancienne estimation avec gpt-5 et gpt-4.1-mini : ≈ 300 à 330 $ |

Avec 100 $, les seuils ne sont pas atteignables avec les modèles testés ; un nettoyage partiel (gpt-5-mini,
≈ 55 $) améliorerait le texte sans l'abîmer, mais resterait sous les seuils.

## 4. Améliorations possibles avant de dépenser

1. **gpt-5 à réflexion « minimal »** (testé le 2 décembre 2026, 0,53 $) : trois fois moins cher que la réflexion
   faible (≈ 60 $ pour le corpus), mais sous les seuils : 87 % des fautes d'OCR, 75 % des notes, voix mêlées mal
   séparées. Les règles gratuites n'ajoutent qu'un point. Écarté seul ; piste restante : gpt-5 minimal pour les
   pièces simples (sans notes ni voix mêlées), réflexion faible pour les autres, à mesurer.
2. **Consigne contre les abus repérés** (gratuit) : ne pas ajouter d'accents aux noms (« Sezanne »), ne pas
   toucher « grand' », le format ni la valeur des nombres (« 80,000 », « 3 ou 400 »), ne pas supprimer de fragment.
3. **Second échantillon de validation** (40 pièces neuves, gratuit à annoter, ≈ 1 $ d'essai) pour vérifier que la
   consigne n'est pas ajustée aux seules erreurs déjà vues, et mesurer la part de corrections abusives (objectif :
   moins de 3 %).
4. **Pilote sur un tome** en API Batch (≈ 2 à 3 $) pour connaître le coût réel par pièce avant le corpus entier.
5. **Mise en cache de la consigne** (identique à chaque appel) : réduit le coût d'entrée, pas celui de la réflexion.
6. Les **80 numéros manquants** : 69 pièces de Panckoucke sont candidates (`candidat_numero_manquant`), à vérifier
   sur Gallica (gratuit).

## 5. Ce qu'il faudra faire ensuite (dans l'ordre)

1. Essai gpt-5 « minimal » (≈ 0,50 $) ; si les seuils tiennent, consigne révisée et second échantillon (≈ 1 $).
2. Pilote sur un tome (≈ 2 à 3 $), coût réel extrapolé, accord sur un plafond.
3. Nettoyage du corpus par tomes en API Batch, chaque tome contrôlé (intégrité, échantillon) avant le suivant.
4. Dates : retenir la date du modèle avec sa preuve ; signaler les conflits (grégorien et républicain imprimés
   incompatibles) sans trancher.
5. Passages de recherche (pièce entière si ≤ 400 mots, sinon coupe aux paragraphes), vecteurs, base
   `napoleon_v2.sqlite`.
6. Évaluation de la recherche comparée à la v1, puis bascule.
7. Graphe refait sur la v2 selon `graphe/PROTOCOLE.md` (citations sur le texte corrigé, dates corrigées), puis
   régénération des lectures de bataille, des citations et de l'aperçu du graphe.

Rien n'est dépensé sans accord explicite, phase par phase, avec un plafond annoncé.

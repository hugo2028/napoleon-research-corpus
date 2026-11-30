# Mise au point du lecteur (niveau B) — consigne v3, gpt-4.1-mini

28 novembre 2026, protocole 1.5. Échantillon de mise au point : 20 documents (`mise_au_point.json`, graine 1812),
jamais le jeu de référence. Sortie : `graphe/donnees/lectures_mise_au_point_v3.jsonl`. Coût : 0,10 $. Relu par
l'annotateur 1 (l'assistant), identités seulement.

**Bilan :** 0 citation rejetée ; 1 document sans lecture (103 : 28 appels, jamais enregistré). Les erreurs se
rangent en cinq familles, toutes corrigibles par l'outillage ou la consigne :

1. **Registre trop étroit** (la cause principale des NIL) : le registre ne couvre que les entités citées dans au
   moins 3 documents du graphe provisoire. Amsterdam, Treilhard, Target, Golymin, Walcheren, Cadzand, Navarin,
   Qoseyr… sont mis NIL alors que Wikidata les connaît.
2. **Titres de l'Empire sans titulaire** : duc de Feltre, vice-roi d'Italie, grand-duc de Berg, roi de Sardaigne
   (1796) → NIL, alors que le modèle nomme lui-même le titulaire dans son indice (« probablement Joachim Murat »).
   La consigne v2 demandait de chercher par le nom ; elle n'a pas été suivie.
3. **Candidat du registre accepté sans contrôle** : Makow → Makov (Moravie) dans un bulletin de Pologne de 1807 ;
   Boulogne → Boulogne-Billancourt (la flottille est à Boulogne-sur-Mer) ; Valence → Valence (Drôme) en 1796
   (Valenza, sur le Pô) ; général Lacuée → Gérard Lacuée, mort en 1805, pour une lettre de 1806 ; Morée → despotat
   byzantin.
4. **Événements pris pour des lieux** : « bataille des Pyramides » → un arrêt de bus ; « combat d'Aboukir » → une
   commune d'Algérie.
5. **Signature et formules d'adresse** : BUONAPARTE et « Bonaparte » (signature) rattachés comme mentions, l'un à
   Joseph ; « Citoyen Général » (à Brueys) rattaché à un autre général ; graphie fautive de l'édition
   (« Raraguey-d'Hilliers ») non reconnue.

## Corrections (consigne v4, `lecteur.py`)

- Outil **chercher_wikidata** : recherche directe dans Wikidata pour une entité absente du registre, mêmes filtres
  d'époque et de type ; réponses gardées dans `graphe/donnees/wikidata_lecteur.json` (lectures reproductibles).
- **Recherche tolérante** dans chercher_entite : nom de famille ressemblant à 85 % quand aucune forme exacte.
- **Titres** : consigne explicite (dire qui portait le titre à la date, puis le chercher par son nom ; titre
  postérieur à la date = note de l'éditeur).
- **Vérification** à l'enregistrement : signature et « l'Empereur » refusés comme mentions ; un événement rattaché à
  un lieu refusé.
- **Destinataire** lu dans le titre du document, pour les formules d'adresse.
- **Enregistrement imposé** aux deux dernières étapes (document 103).

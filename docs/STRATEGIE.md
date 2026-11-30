# Stratégie des sources : lettres, Œuvres, épisodes

Objectif à long terme : que chaque réponse s'appuie sur des sources **de la bonne période**, **du bon sujet**,
**sans omettre les passages importants**, et dise clairement d'où vient la parole de Napoléon. On corrige les
données et les outils plutôt que d'empiler des consignes dans les prompts.

## Constat

- Les **lettres** (Correspondance, 26 003 passages) sont datées, mais elles ont des trous : rien avant septembre
  1793, des mois creux ensuite.
- Les **Œuvres** (4 238 passages, 27 sections) comblent ces trous avec l'avis de Napoléon sur les événements,
  mais elles n'ont **aucune date** dans la base : l'agent ne peut pas les situer et préfère les lettres datées
  (exemple : *Le Souper de Beaucaire*, juillet 1793, ignoré au profit de Toulon).
- La chronologie actuelle (`events_timeline.json`) compte 18 grandes périodes : trop large pour rattacher un
  passage à un épisode.
- Des défauts de données ont été compensés par des consignes au lieu d'être corrigés : lettre suivie d'un
  Bulletin dans le même texte, textes d'éditeurs mêlés à ceux de Napoléon.

## Principe : deux dates par passage

| Champ | Sens | Exemple |
|---|---|---|
| `date_redaction` | quand Napoléon écrit ou dicte le passage | *Souper de Beaucaire* : 1793-07 |
| `periode_evoquee` | l'épisode dont il parle | *Souper de Beaucaire* : 1793-07 ; récit de la campagne d'Italie : 1796 |
| `nature` | `contemporain` (écrit sur le moment) ou `retrospectif` (écrit après coup) | Bulletin de 1812 : contemporain |

Pour une lettre, les deux dates coïncident. Pour les Œuvres, c'est la **période évoquée** qui permet de retrouver
le passage, et la **date de rédaction** qui dit comment Napoléon le présente (« j'écris alors… » ou « en
revenant plus tard sur ces jours… »).

**Deux usages, deux temps.** Les lettres portent le **récit au présent** : Napoléon revit le moment, lettre après
lettre. Les Œuvres servent surtout à **répondre aux questions** (son avis, son analyse, ce qu'il en a écrit) et
se disent au temps qui convient, souvent au passé ; elles ne prennent la forme d'un récit au présent que pour
un épisode sans lettre.

## 1. Une liste d'épisodes, pivot du système

Une liste d'environ 100 épisodes datés (Révolution en Corse, *Beaucaire*, Toulon, Vendémiaire, Montenotte,
Arcole, Campo-Formio, Égypte…), plus fine que les 18 périodes actuelles. Chaque lettre et chaque passage des
Œuvres est rattaché à un ou plusieurs épisodes.

Effet : pour chaque épisode, on sait ce qui existe (N lettres, M passages des Œuvres, ou rien). Les trous
deviennent visibles ; un épisode sans source appelle « pas de source ».

## 2. Rattacher les Œuvres

- **Ouvrage à épisode unique** (*Souper de Beaucaire*, *Lettre à Buttafoco*, pièces de 1793, 1794…) : rattaché
  à la main, en entier, dans `oeuvres_sections.json` (épisode, date de rédaction, nature). Il est candidat
  d'office dès que la question porte sur cet épisode, sans dépendre de la recherche par le sens.
- **Ouvrage à plusieurs épisodes** (campagne d'Italie, Égypte, Consulat, Bulletins) : rattaché passage par
  passage.
  1. Script (gratuit, vérifiable) : dates explicites en tête de passage (« Gumbinnen, 20 juin 1812 »,
     calendrier républicain converti), reportées sur les passages suivants du même document.
  2. Batch OpenAI (gpt-4.1-mini, sortie au format fixe) pour le reste : épisode évoqué, nature, importance.
  3. Contrôle : désaccord script / modèle mis de côté pour relecture, échantillon vérifié au hasard.
- **Textes d'éditeurs** (notices, biographes) : marqués `editeur`, jamais présentés comme la parole de Napoléon.

## 3. Choisir les passages d'un ouvrage retenu

- **Question précise** (« que pensais-tu des Marseillais ? ») : recherche par le sens à l'intérieur de
  l'ouvrage seulement.
- **Question large** (« parle-moi de la Révolution ») : les passages clés de l'ouvrage. Un batch les choisit
  une fois pour toutes (résumé de l'ouvrage, 3 à 5 passages « essentiels », une phrase pour dire pourquoi).
- Dans tous les cas, l'ouvrage entier reste lisible dans la liseuse, comme les lettres.

## 4. Enrichir aussi les lettres

Mêmes champs que les Œuvres : épisode, auteur (Napoléon ou éditeur), type (lettre, bulletin, proclamation,
décret, note), personnes, lieux, importance, et limites du document (où il commence et finit, pour séparer une
lettre du Bulletin qui la suit).

## 5. Des outils qui vérifient, une consigne courte

- La recherche filtre par épisode et par période avant de chercher par le sens.
- La période d'un plan est calculée à partir de ses sources, pas déclarée par l'agent.
- Une source hors de la période du chapitre est refusée.
- L'outil de plan signale les épisodes de la période qui ont des sources importantes mais aucun chapitre.
- L'agent garde la décision ; les consignes qui compensaient les données sont retirées.
- Le narrateur dit d'où vient la parole : lettre, écrit contemporain, écrit rétrospectif, ou pas de source.

## 6. Un banc de test

Une trentaine de questions de référence, avec pour chacune les sources et la période attendues (la Révolution
donne *Beaucaire* puis Toulon ; Joséphine, un portrait d'elle ; Vendémiaire, les lettres à Joseph d'octobre
1795 ; le sacre, les lettres de décembre 1804…). Rejouées automatiquement avec gpt-4.1-mini après chaque
changement. Trois mesures : bonne période, bon sujet, passages clés présents. Un changement qui fait baisser le
score n'est pas gardé.

## Ordre de travail

1. Liste d'épisodes, et rattachement à la main des ouvrages à épisode unique. Aucun coût.
2. Audit de couverture : par épisode, nombre de lettres, de passages des Œuvres, ou rien.
3. Banc de test, pour avoir une mesure de départ.
4. Script de dates des Œuvres.
5. Batch d'essai sur 200 passages : qualité et coût mesurés avant tout batch complet.
6. Batch complet (Œuvres puis lettres), sur décision.
7. Outils de l'agent sur les nouvelles métadonnées ; retrait des consignes devenues inutiles ; banc de test
   à chaque étape.

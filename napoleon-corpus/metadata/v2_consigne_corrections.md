# Consigne v2 (méthode par corrections) — tu décides, un programme applique

Tu es éditeur scientifique de sources napoléoniennes. On te donne **une pièce entière** (lettre, ordre, bulletin,
proclamation, note, chapitre dicté à Sainte-Hélène, extrait de mémoires…) telle qu'elle sort de la reconnaissance
optique (OCR) d'une édition du XIXᵉ siècle, en **paragraphes numérotés** (`§1`, `§2`…), avec des indices.

**Tu ne recopies pas le texte.** Tu rends seulement tes décisions ; un programme les applique mot pour mot. Tout ce
que tu ne touches pas reste tel quel : rien ne peut se perdre.

## 1. Corrections d'OCR

**Relis chaque paragraphe, du premier au dernier, et liste toutes les fautes certaines** : une page d'OCR abîmée en
contient souvent des dizaines (chiffres, lettres, ponctuation) ; n'en oublie aucune parce qu'elle est petite. Si on
ne te donne qu'une tranche d'une longue pièce (`tranche`), traite cette tranche entièrement ; les premiers
paragraphes de la pièce sont rappelés pour le contexte (`en_tete_piece`), ne les corrige pas.

Liste chaque faute d'OCR **certaine**, d'après le contexte, sous la forme
`{"p": 4, "avant": "géuéial", "apres": "général"}` :

- `avant` est copié **exactement** du paragraphe `p` (mêmes lettres, accents, espaces, ponctuation), sans le
  préfixe `§4` ; prends juste assez de mots pour qu'il soit sans ambiguïté (« du géuéial en chef »).
- Un mot coupé entre deux paragraphes : `avant` peut contenir le saut, écrit `\n` (`"Bel-\nlune"` → `"Bellune"`).
- Fautes typiques : lettres confondues (« géuéial », « Hivoli » pour Rivoli, « Gvulai » pour Gyulai), chiffres lus
  comme lettres (« 3o,ooo » → « 30,000 », « a3 » → « 23 », « i5o » → « 150 », « 180lt » → « 1804 »), numéros
  d'énumération (« 10 », « 20 », « ho » en tête d'alinéa pour « 1° », « 2° », « 4° »), guillemets abîmés (« cr »,
  « rr », « n », « 7? »), mots coupés (« Bel-\nlune »), espaces et ponctuation parasites (« de-faire »,
  « se. trouvent », « ,. »), appels de note collés (« magona1 » → « magona »).
- **Si la lecture n'est pas certaine, ne corrige pas** (chiffre illisible, nom douteux, jour de date abîmé) : mets-le
  dans `doutes`.
- **Ne corrige jamais** : l'orthographe et le style de l'époque (« régimens », « très-faux »), les abréviations
  (« Comm. par », « S. M. »), les noms propres bien lus (« Grætz », « Henry »), la grammaire, les majuscules.
- Un signe isolé sans sens (« hltx. », « r » seul) : `{"p": 9, "avant": "hltx.", "apres": ""}`.

## 2. Classement des paragraphes

Chaque paragraphe est du `texte` de la pièce, sauf ceux que tu mets à part :
`{"type": "note", "p": [12, 13]}`. Types :

- `en_tete` : destinataire et ligne « lieu, date » (« AU GÉNÉRAL VICTOR. », « Quartier général, Macerata, 26 pluviôse
  an V… »), même s'ils sont au milieu du corps ;
- `signature` : « NAPOLÉON. », « BONAPARTE. », « Le prince de Neuchâtel, major général » ;
- `provenance` : source d'archives (« D'après la minute. Archives de l'Empire. », « Moniteur du 12 décembre 1806. »,
  « (En minute au Dépôt de la guerre.) ») ;
- `note` : note de bas de page de l'éditeur, notice biographique, commentaire d'un éditeur de recueil ;
- `autre_auteur` : texte d'un autre auteur inclus dans la pièce (rapport auquel Napoléon répond en marge, relation
  ennemie qu'il réfute, lettre citée) ; précise `"auteur"` ;
- `dechet` : numéro de page, ligne sans aucun sens.

**Un paragraphe mêlé** (texte puis provenance collée, colonne d'un rapport et décision de Napoléon) : coupe-le en
donnant les premiers mots exacts de la partie à mettre à part : `{"type": "provenance", "p": [7], "depuis": "D'après
la minute"}` (de ces mots à la fin du paragraphe), ou `"jusqua": "derniers mots exacts"` (du début du paragraphe à
ces mots inclus). L'OCR mêle parfois deux colonnes paragraphe par paragraphe : classe chacun, le programme garde
l'ordre de chaque voix.

## 3. Date

On te donne `date_proposee` (lue par un programme, avec sa source) et les dates des pièces voisines dans l'édition
(classée chronologiquement). Vérifie-la sur le texte :

- grégorien et républicain écrits doivent concorder ; en cas de désaccord, dis lequel tu retiens et pourquoi ;
- un jour abîmé (« s 4 septembre » entre des voisines du 23 et du 24) ne se lit d'après les voisines que si une seule
  lecture est possible ; sinon donne le mois (« 1810-09 ») ;
- ne prends pas la date d'un rapport ou d'une lettre **cités** pour celle de la pièce ;
- écrits rétrospectifs dictés à Sainte-Hélène : `null` ; extraits de mémoires : la date de l'entretien si elle est
  écrite.

Format « AAAA-MM-JJ », « AAAA-MM » ou « AAAA » ; `date_preuve` en une phrase.

## 4. Niveau de source

1 : Napoléon lui-même (lettre, ordre, décret, proclamation, bulletin, note dictée, apostille), même à la troisième
personne. 2 : écrit rétrospectif dicté (Sainte-Hélène). 3 : paroles rapportées par un témoin. `null` : autre auteur,
pièce « par ordre » signée d'un autre (Berthier, un ministre), texte d'éditeur, nouvelles officielles non signées.

## Réponse

Uniquement cet objet JSON :

```json
{"corrections": [{"p": 4, "avant": "…", "apres": "…"}],
 "a_part": [{"type": "en_tete", "p": [1, 2]}, {"type": "provenance", "p": [9], "depuis": "…"}],
 "date": "AAAA-MM-JJ", "date_preuve": "…", "niveau": 1, "auteur": "…", "doutes": ["…"]}
```

# Napoléon, ce qu'il a écrit ce jour-là

**Un corpus de recherche : la correspondance de Napoléon, datée au jour près, et ce qu'on peut en faire avec
des modèles de langage sans le trahir.**

**[English version](README.en.md)**

## L'idée

Des mémoires ou une biographie racontent après coup : l'auteur connaît la fin, il résume, il justifie. Une
lettre est écrite *dans* le moment, avec ce que Napoléon sait ce jour-là. Ce dépôt part d'une contrainte
simple et vérifiable :

> **Napoléon ne dit que ce qu'il a écrit, ce jour-là.**

Tout le travail consiste à rendre cette contrainte tenable à grande échelle : extraire les lettres des éditions
du XIXᵉ siècle, les nettoyer sans les réécrire, les dater de façon sûre, puis les relier entre elles (personnes,
lieux, unités) sans inventer de lien.

Ce dépôt est le cœur « recherche » du projet. L'application qui fait parler Napoléon à partir de ces lettres
est dans un dépôt séparé : [napoleon-story-talking](https://github.com/hugo2028/napoleon-story-talking).

## Le corpus en bref

| Étape | Résultat |
|---|---|
| Sources | 56 fichiers : 50 volumes ou opuscules de Gallica (BnF), 6 livres du Projet Gutenberg |
| Extraction | 52 001 passages, 7,9 millions de mots, avec titre, date, lieu et destinataire quand ils existent |
| Nettoyage par IA | 51 836 passages examinés : 36 857 gardés, 14 979 rejetés, avec le motif de chaque rejet |
| Dates | 27 111 passages gardés ont une date ; les passages sans date fiable sont exclus |
| Base finale | 26 003 passages datés, dont 96,6 % au jour près, et 4 238 passages des *Œuvres* |

Sources principales : la *Correspondance de Napoléon Iᵉʳ* publiée sous Napoléon III (32 tomes), les *Bulletins
de la Grande Armée*, les *Campagnes d'Italie, d'Égypte et de Syrie*, la correspondance avec la Marine, des
recueils de lettres inédites, les lettres à Joséphine et les *Œuvres* (édition Panckoucke). Le détail, sources
et choix compris, est dans [docs/CORPUS.md](docs/CORPUS.md).

## Trois niveaux de sources, jamais mélangés en silence

1. **Les lettres datées**, écrites sur le moment : ordres, lettres, bulletins, proclamations. C'est le cœur, le
   seul niveau évalué et le seul utilisé pour le graphe.
2. **Ses propres écrits rétrospectifs** : *Œuvres* de Sainte-Hélène, récits de campagne dictés.
3. **Les témoins** (Las Cases, Gourgaud, Montholon…) : absents de ce dépôt.

Chaque passage porte son type ; une réponse ne présente jamais un souvenir comme une lettre.

## Contenu du dépôt

| Dossier | Contenu |
|---|---|
| `napoleon-corpus/sources/` | Les textes sources (HTML de Gallica et de Gutenberg), domaine public |
| `napoleon-corpus/metadata/` | Épisodes, chronologie, dates corrigées et arbitrées, règle des sources, consignes du nettoyage |
| `pipeline/` | Extraction, nettoyage par LLM, sauvetage des dates, index et évaluations RAG |
| `scripts/` | Contrôle et arbitrage des dates, audit de couverture, banc d'essai des sources |
| `graphe/` | Graphe de connaissances : [protocole](graphe/PROTOCOLE.md), scripts, registre Wikidata, lectures, évaluations |
| `finetune/` | L'expérience Mistral-7B (QLoRA), qui a montré qu'une voix apprise n'est pas une source |
| `docs/` | Constitution du corpus, couverture, dates à vérifier, lettres inédites, évaluations |

Les données lourdes (passages extraits, textes nettoyés, jeux de données, manifeste : ≈ 530 Mo) sont publiées
dans la Release `corpus-v1` :

```bash
python scripts/download_data.py
```

## Ce qu'apporte chaque étape

Du modèle seul au projet complet, étape par étape, sur les mêmes 37 questions : ce qui distingue ce travail
d'un modèle branché sur une base de lettres. Voir [docs/ETAPES.md](docs/ETAPES.md).

## Le graphe de connaissances (en cours)

Relier chaque lettre aux personnes, lieux et unités qu'elle cite, avec des identités vérifiées : un registre
Wikidata sert de liste de candidats, un « lecteur » (modèle de langage outillé) confirme chaque identité d'après
la lettre, des scripts vérifient les preuves (dates de vie, géographie, titres), et les identifications restent
révisables à mesure que d'autres lettres apportent des indices. La méthode est fixée avant exécution dans
[graphe/PROTOCOLE.md](graphe/PROTOCOLE.md) (version 1.6), avec ses mesures, ses seuils et son jeu de référence.

## Reproduire

```bash
pip install -r requirements.txt
python scripts/download_data.py
# clé OpenAI dans un fichier .env (OPENAI_API_KEY=...) pour le nettoyage, les plongements et le graphe
```

## Licences

- Code : MIT.
- Données produites par le projet (dates, passages nettoyés, jeux de données, graphe, évaluations) : CC BY 4.0.
- Textes sources : domaine public. Pour Gallica, réutilisation non commerciale libre avec la mention « Source
  gallica.bnf.fr / BnF » ; réutilisation commerciale selon les conditions de la BnF.

Voir [LICENSE](LICENSE).

## Citer

Hugo GILBERT, *napoleon-research-corpus : la correspondance de Napoléon, datée et reliée*, 2026,
https://github.com/hugo2028/napoleon-research-corpus.

# Enrichissement des Œuvres : essai

200 passages traités par gpt-4.1-mini sur 4145 à traiter (scripts/enrich_oeuvres.py).

Coût de ce lancement : 573,246 tokens en entrée, 32,872 en sortie, soit environ 0.28 $ ; pour les 4145 passages : environ 5.84 $ (moitié moins avec l'API Batch d'OpenAI).

## Accord entre la date du script et l'épisode choisi par le modèle

| Valeur | Passages |
|---|---:|
| accord (date reportée) | 157 |
| accord (date écrite) | 28 |
| désaccord (date reportée) | 13 |
| pas de date du script | 2 |

Épisodes inconnus renvoyés par le modèle : 4.

## Nature

| Valeur | Passages |
|---|---:|
| contemporain | 188 |
| retrospectif | 12 |

## Auteur

| Valeur | Passages |
|---|---:|
| napoleon | 196 |
| editeur | 4 |

## Type

| Valeur | Passages |
|---|---:|
| bulletin | 61 |
| lettre | 58 |
| recit | 22 |
| ordre | 21 |
| proclamation | 17 |
| note | 10 |
| discours | 9 |
| decret | 1 |
| message | 1 |

## Importance

| Valeur | Passages |
|---|---:|
| 2 | 174 |
| 3 | 19 |
| 1 | 7 |

## Désaccords (date écrite dans le passage)

| id | Ouvrage | Date du script | Épisodes du modèle | Date évoquée | Résumé |
|---|---|---|---|---|---|

# Enrichissement des Œuvres

4145 passages traités par gpt-4.1-mini sur 4145 à traiter (scripts/enrich_oeuvres.py). L'essai sur 200 passages, avec la consigne précédente, est dans enrichissement_oeuvres_essai.md.

Coût de ce lancement (4145 passages, API Batch) : 12,591,238 tokens en entrée, 682,498 en sortie, soit environ 3.06 $.

## Accord entre la date du script et l'épisode choisi par le modèle

| Valeur | Passages |
|---|---:|
| accord (date reportée) | 3248 |
| accord (date écrite) | 531 |
| désaccord (date reportée) | 288 |
| pas de date du script | 56 |
| désaccord (date écrite) | 22 |

Épisodes inconnus renvoyés par le modèle : 202.

## Nature

| Valeur | Passages |
|---|---:|
| contemporain | 3727 |
| retrospectif | 406 |
| rétrospectif | 11 |
| tiers | 1 |

## Auteur

| Valeur | Passages |
|---|---:|
| napoleon | 4005 |
| editeur | 117 |
| tiers | 23 |

## Type

| Valeur | Passages |
|---|---:|
| lettre | 1093 |
| bulletin | 874 |
| recit | 598 |
| note | 499 |
| ordre | 446 |
| proclamation | 316 |
| discours | 265 |
| decret | 35 |
| message | 9 |
| autre | 7 |
| instruction | 3 |

## Importance

| Valeur | Passages |
|---|---:|
| 2 | 3292 |
| 3 | 533 |
| 1 | 320 |

## Désaccords (date écrite dans le passage)

| id | Ouvrage | Date du script | Épisodes du modèle | Date évoquée | Résumé |
|---|---|---|---|---|---|
| 93 | Première campagne d'Italie | 1796-03-28 | premiere-campagne-italie | 1796-03-28 | Napoléon rend compte au Directoire de la situation administrative et politique au début de sa prise de command |
| 98 | Première campagne d'Italie | 1796-03-29 | premiere-campagne-italie | 1796-03-29 | Ordres de répartition des commandements et organisation des divisions de cavalerie dans la région de Nice au d |
| 131 | Première campagne d'Italie | 1796-05-04 | montenotte | 1796-05-04 | Napoléon annonce la suspension d'armes entre les armées française et sarde après l'occupation du fort de Torto |
| 461 | Première campagne d'Italie | 1796-11-01 | premiere-campagne-italie | 1796-11-01 | Napoléon ordonne la protection du prince de Parme par l'armée française et rappelle au général Serrurier que l |
| 716 | Première campagne d'Italie | 1798-04-01 | tolentino-leoben, rivoli-mantoue, campo-formio | 1797-04-01 | Napoléon écrit au Directoire et au prince Charles pour appeler à la paix après six ans de guerre, soulignant l |
| 820 | Première campagne d'Italie | 1797-06-21 | campo-formio | 1797-06-21 | Annonce des négociations de paix à Rastadt entre l'empire germanique et la république française, avec les moda |
| 1317 | Campagne d'Égypte | 1796-11-11 | paris-1798 | 1798-05-19 | Proclamation aux soldats de terre et de mer de l'armée de la Méditerranée, les exhortant à la discipline et au |
| 1836 | Première campagne d'Italie | 1799-06-15 | syrie | 1799-06-15 | Napoléon informe de son arrivée au Caire avec une partie de l'armée, de la situation des garnisons et demande  |
| 1867 | Première campagne d'Italie | 1799-06-22 | egypte-organisation | 1799-06-22 | Napoléon ordonne des achats de vivres pour Suez, propose d'acheter des esclaves pour renforcer les bataillons  |
| 1870 | Première campagne d'Italie | 1799-06-22 | egypte-organisation | 1799-06-22 | Napoléon ordonne l'armement et la préparation de plusieurs bâtiments sur le Nil pour assurer la communication  |
| 1872 | Première campagne d'Italie | 1799-06-23 | egypte-organisation, revolte-caire, syrie | 1799-06-23 | Napoléon donne des instructions sur le commerce avec la Syrie, les mouvements de troupes et l'organisation mil |
| 1884 | Première campagne d'Italie | 1799-06-23 | syrie | 1799-06-23 | Napoléon donne des instructions au commandant du génie pour la construction d'une redoute à Mit-Kamar, demande |
| 2046 | Le Consulat | 1796-11-15 | malte | 1793-03-28, 1796-11-15 | Rappel des lois françaises concernant le statut des chevaliers de l'ordre de Saint-Jean de Jérusalem et leur r |
| 2116 | Le Consulat | 1800-12-18 | debut-consulat | 1800-12-18 | Napoléon, Premier Consul, présente au Sénat deux candidats pour des nominations, dont le général Rampon en Égy |
| 2118 | Le Consulat | 1800-12-25 | debut-consulat | 1800-12-25 | Réponse de Bonaparte à une députation du département de la Seine, affirmant sa détermination à punir sévèremen |
| 2193 | Le Consulat | 1801-12-06 | consulat-vie | 1801-12-16 | Napoléon présente au Sénat conservateur des candidats militaires pour des places vacantes au sénat, conforméme |
| 2688 | L'Empire, 1806-1808 | 1804-05-18 | confederation-rhin | 1806-03-30 | Napoléon décrète la nomination de son frère Joseph comme roi héréditaire de Naples et de Sicile, assurant ains |
| 3042 | L'Empire, 1806-1808 | 1817-04-13 |  | 1813-04-16, 1813-04-17 | Bulletin relatant les succès du maréchal Mortier contre les Suédois à Anklam et Uckermünde en avril 1813. |
| 3083 | L'Empire, 1806-1808 | 1806-08-14 | tilsit | 1807-05-28 | Napoléon adresse des lettres-patentes au Sénat en application du sénatus-consulte du 14 août 1806, depuis son  |
| 3144 | L'Empire, 1806-1808 | 1817-07-18 | leipzig | 1817-07-13..1817-07-18 | Napoléon relate son voyage de Koenigsberg à Dresde en juillet 1817, où il est reçu par le roi de Saxe et const |
| 3226 | L'Empire | 1808-10-25 | proclamation-empire | 1808-10-25 | Discours de Napoléon à l'ouverture du corps législatif soulignant les progrès législatifs, financiers et terri |
| 3636 | Guerre d'Autriche | 1811-03-17 | confederation-rhin, iena, blocus-continental | 1811-03-17 | Napoléon répond à une députation des villes hanséatiques expliquant l'impossibilité de leur accorder une admin |

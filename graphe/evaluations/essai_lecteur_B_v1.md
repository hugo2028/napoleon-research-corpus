# Essai du lecteur outillé (niveau B), consigne v1

27 novembre 2026, protocole v1.2. Mise au point (§ 6 : échantillon séparé du jeu de référence) : ces 8 documents ne
serviront pas à la mesure. Manifeste : `graphe/runs/*_3-essai-lecteur-B.json` ; lectures :
`graphe/donnees/lectures_essai.jsonl`. Relu par l'annotateur 1 (l'assistant).

**Conditions.** Registre incomplet au moment de l'essai : 100 personnes, aucun lieu. gpt-4.1-mini, température 0.

| Document | Date | Mentions | Liens | Rejetés | Appels d'outils | Coût |
|---|---|---:|---:|---:|---:|---:|
| 10673, au roi de Naples | 1806-08-20 | 34 | 35 | 0 | 35 | 0,010 $ |
| 16957, au général Lacuée | 1810-09-28 | 6 | 5 | 0 | 14 | 0,003 $ |
| 14844, au général Clarke | 1809-03 | 12 | 8 | 0 | 15 | 0,004 $ |
| 14174, au général Clarke | 1808-07-10 | 4 | 4 | 0 | 7 | 0,004 $ |
| 10652, au grand-duc de Berg | 1806-08-15 | 5 | 5 | 0 | 15 | 0,013 $ |
| 14581, au prince de Neuchâtel | 1808-12 | 7 | 7 | 0 | 9 | 0,003 $ |
| 16927, note aux ministres | 1810-09-19 | 6 | 5 | 0 | 23 | 0,016 $ |
| 10690, au général Dejean | 1806-08-23 | 5 | 3 | 0 | 8 | 0,005 $ |
| **Total** | | **79** | **72** | **0** | **126** | **0,058 $** |

## Constats

**Ce qui marche**
- **Le lecteur consulte au lieu de deviner :** 126 appels d'outils pour 8 documents, avec `chercher_entite`,
  `qui_porte`, `lectures_precedentes` et `lettres_voisines`.
- **Aucune citation rejetée :** les 72 liens sont prouvés par une phrase retrouvée dans le texte.
- **Titres et formules résolus :**
  - « duc de Dalmatie » → Soult, et « prince de Neuchâtel » → Berthier : identités justes, avec la certitude
    « probable » ;
  - « Mon Frère », dans une lettre au grand-duc de Berg → Murat (juste).

**Défauts, et leur correction en consigne v2** (`graphe/prompts/lecteur_outille_v2.txt`)
1. **Beaucoup de NIL** (Naples, Corfou, Strasbourg, Lacuée) : c'est le registre incomplet. *À revoir avec le registre
   complet.*
2. **Trop de prudence.** « maréchal duc de Rivoli » reste NIL alors que Masséna est au registre : le titre n'y est pas
   daté, et le lecteur n'a pas cherché la personne par son nom. *v2 : quand le lecteur sait qui porte un titre à la
   date, il cherche cette personne par son nom réel, la rattache en « probable » et note l'indice.*
3. **Erreur de type.** « Léon », la ville d'Espagne, est rattachée à Murat. *v2, et contrôle dans
   `enregistrer_lecture` : une mention de lieu ne peut pas être rattachée à une personne du registre, ni l'inverse.*
4. **Liens pauvres ou faux.**
   - Beaucoup de « Napoléon — ordre — destinataire » sans objet.
   - « Mon Frère » est compté comme un lien de famille, alors que c'est la formule protocolaire entre souverains
     (Murat est beau-frère, mais la lettre ne l'établit pas).

   *v2 : les formules d'adresse (« Mon Frère », « Mon Cousin ») identifient le destinataire et ne créent aucun lien.
   Un lien avec Napoléon doit dire ce qu'il ordonne et à propos de quoi : son objet est une entité nommée.*
5. **Liens « faibles ».** Les deux entités ne figurent pas dans la citation, souvent parce que la phrase les désigne
   par un pronom. *Ils restent gardés et marqués, et ne sont pas montrés au visiteur (§ 5.4).*

## Suite

Le registre complet sera contrôlé sur 100 rattachements (§ 5.1). On relance ensuite la consigne v2 sur un nouvel
échantillon de mise au point, avant le jeu de référence.

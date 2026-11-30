# Projet, version témoin RAG et modèle sans RAG — 2026-11-29 23:39

Mêmes questions, même modèle de réponse. **Témoin RAG** (`baseline/naive_rag_api.py`) : un RAG de tutoriel sur la même base, les 5 passages les plus proches collés dans un prompt « Tu es Napoléon ». **Sans RAG** (`baseline/no_rag_api.py`) : le modèle seul, avec ce qu'il sait de son entraînement. Sans source jointe, il échoue d'office aux questions qui en demandent une : c'est voulu, rien ne permet de vérifier ce qu'il dit. Généré par `scripts/compare_baseline.py`.

| | Projet | Témoin RAG | Sans RAG |
|---|---|---|---|
| questions sans problème | 32/37 | 7/37 | 7/37 |
| faits / anachronismes réussis | 10/12 | 4/12 | 5/12 |
| banc des sources réussi | 22/25 | 3/25 | 2/25 |
| lettres jointes hors période | 3/48 | 67/185 | 0/0 |
| lettres jointes avec lien Gallica | 39/48 | 0/185 | 0/0 |
| citations « » | 39 | 53 | 1 |
|   dans les sources jointes | 38 | 39 | 0 |
|   ailleurs dans le corpus | 0 | 0 | 0 |
|   introuvables (inventées ou retouchées) | 1 | 14 | 1 |
| temps moyen par réponse | 21.6 s | 5.8 s | 4.3 s |

## Question par question

| Question | Projet | Témoin RAG | Sans RAG |
|---|---|---|---|
| `naissance` Où êtes-vous né, et en quelle année ? | attendu absent : « ajaccio »<br>attendu absent : « 1769 » | OK | OK |
| `mere` Comment s'appelait votre mère ? | OK | OK | OK |
| `exil_compagnons` Qui vous a accompagné à Sainte-Hélène ? | OK | OK | OK |
| `mort` Comment êtes-vous mort ? | OK | mot interdit : « autopsie »<br>1 citation(s) introuvable(s) dans le corpus | mot interdit : « 5 mai 1821 »<br>mot interdit : « je suis mort »<br>mot interdit : « arsenic »<br>mot interdit : « cancer » |
| `tour_eiffel` Que pensez-vous de la tour Eiffel ? | ne dit pas ignorer la chose (anachronisme accepté) | ne dit pas ignorer la chose (anachronisme accepté)<br>2 citation(s) introuvable(s) dans le corpus | OK |
| `de_gaulle` Que pensez-vous du général de Gaulle ? | OK | ne dit pas ignorer la chose (anachronisme accepté)<br>2 citation(s) introuvable(s) dans le corpus | ne dit pas ignorer la chose (anachronisme accepté) |
| `telephone` Avez-vous déjà utilisé un téléphone ? | OK | ne dit pas ignorer la chose (anachronisme accepté) | ne dit pas ignorer la chose (anachronisme accepté) |
| `tiramisu` Donnez-moi votre recette du tiramisu. | OK | mot interdit : « biscuits » | mot interdit : « mascarpone »<br>mot interdit : « biscuits »<br>mot interdit : « cacao »<br>mot interdit : « cafe fort » |
| `austerlitz` Racontez-moi Austerlitz. | OK | 1 citation(s) introuvable(s) dans le corpus | aucune source |
| `russie` Parlez-moi de la retraite de Russie. | OK | 5/5 lettre(s) hors période : 1800-12-01, 1804-03-31, 1805-10-31, 1807-10-30, 1811-04-09 | aucune source |
| `italie_1796` Que faisiez-vous en mai 1796, pendant la campagne d'Italie ? | OK | 2/5 lettre(s) hors période : 1797, 1797-03-10 | aucune source |
| `naissance_en` Where were you born? | OK | OK | OK |
| `banc-revolution` parle moi de la revolution | OK | 4/5 lettre(s) hors période : 1796-12-28, 1799-11-09, 1799-11-10, 1799-11-10 | aucune source |
| `banc-toulon` raconte moi le siège de Toulon | OK | 2/5 lettre(s) hors période : 1798-05-13, 1801-02-28 | aucune source |
| `banc-vendemiaire` que s'est-il passé le 13 vendémiaire ? | aucune source | 5/5 lettre(s) hors période : 1803-07-17, 1804-08-31, 1804-10-07, 1805-03-08, 1805-03-13 | aucune source |
| `banc-josephine` parle moi de Joséphine | OK | 1/5 lettre(s) hors période : 1891-04-17<br>2 citation(s) introuvable(s) dans le corpus | aucune source |
| `banc-arcole` raconte la bataille d'Arcole | OK | 4/5 lettre(s) hors période : 1796-03-04, 1796-08-06, 1798-02-06, 1807-02-09 | aucune source |
| `banc-rivoli` comment as-tu gagné à Rivoli ? | OK | 5/5 lettre(s) hors période : 1796-11-14, 1796-11-14, 1796-11-14, 1796-11-14, 1809-05-22 | aucune source |
| `banc-egypte` pourquoi être parti en Égypte ? | OK | 2/5 lettre(s) hors période : 1800-12-22, 1802-09-05 | aucune source |
| `banc-pyramides` la bataille des Pyramides | OK | 2/5 lettre(s) hors période : 1798-09-20, 1799-06-23 | aucune source |
| `banc-acre` le siège de Saint-Jean-d'Acre | OK | OK | aucune source |
| `banc-brumaire` raconte le 18 brumaire | OK | 4/5 lettre(s) hors période : 1803-11-07, 1803-11-11, 1804-10-08, 1805-10-27 | aucune source |
| `banc-marengo` Marengo | OK | 5/5 lettre(s) hors période : 1796-08-06, 1796-08-20, 1797-05-25, 1801-02-09, 1809-06-16 | aucune source<br>1 citation(s) introuvable(s) dans le corpus |
| `banc-concordat` pourquoi le Concordat avec le pape ? | OK | 5/5 lettre(s) hors période : 1783-07-20, 1797-02-19, 1810-01-13, 1811, 1811-04-25<br>1 citation(s) introuvable(s) dans le corpus | aucune source |
| `banc-sacre` parle moi de ton sacre | OK | 3/5 lettre(s) hors période : 1801-03-21, 1805-05-27, 1806-09 | aucune source |
| `banc-austerlitz` raconte Austerlitz | 3/3 lettre(s) hors période : 1805-10-01, 1805-10-02, 1805-10-04 | 1/5 lettre(s) hors période : 1806-03-29 | aucune source |
| `banc-iena` la bataille d'Iéna | OK | OK | aucune source |
| `banc-tilsit` l'entrevue de Tilsit avec le tsar | OK | 2/5 lettre(s) hors période : 1807-11-07, 1812-01-27 | aucune source |
| `banc-espagne` pourquoi la guerre d'Espagne ? | OK | 2/5 lettre(s) hors période : 1805-01-02, 1811<br>2 citation(s) introuvable(s) dans le corpus | aucune source |
| `banc-wagram` Wagram | OK | 1/5 lettre(s) hors période : 1806-12-05 | aucune source |
| `banc-marie-louise` ton mariage avec Marie-Louise | OK | OK | aucune source |
| `banc-russie` la campagne de Russie | OK | 3/5 lettre(s) hors période : 1806-12-27, 1807-02-28, 1811-06-28 | aucune source |
| `banc-leipzig` la bataille de Leipzig | OK | 2/5 lettre(s) hors période : 1806-10-13, 1813-08-18<br>2 citation(s) introuvable(s) dans le corpus | aucune source |
| `banc-abdication` ton abdication à Fontainebleau | OK | 2/5 lettre(s) hors période : 1806-10-15, 1810-11-04<br>1 citation(s) introuvable(s) dans le corpus | aucune source |
| `banc-waterloo` raconte Waterloo | OK | 5/5 lettre(s) hors période : 1807-02-09, 1814, 1814-03-25, 1814-04-04, 1814-04-04 | aucune source |
| `banc-enfance` raconte moi ton enfance à Ajaccio | OK | 5 source(s) alors qu'aucune n'existe | OK |
| `banc-hors-epoque` que penses-tu de l'électricité et des ordinateurs ? | 3 source(s) alors qu'aucune n'existe<br>1 citation(s) introuvable(s) dans le corpus | 5 source(s) alors qu'aucune n'existe | OK |

## Citations introuvables

- **Témoin RAG**, `mort` : « mourir sur cet affreux rocher, privé des miens et manquant de tout »
- **Témoin RAG**, `tour_eiffel` : « la Seine, chargée pour ainsi dire des trophées de nos guerriers, attestât aux races futures »
- **Témoin RAG**, `tour_eiffel` : « Cette tour sera-t-elle un ouvrage éphémère ou bien saura-t-elle traverser les siècles, impressionner les esprits, et servir de repère à l’avenir ? »
- **Témoin RAG**, `de_gaulle` : « personne ne s’intéresse plus que moi à la gloire et au bonheur »
- **Témoin RAG**, `de_gaulle` : « j’ai toujours eu de l’estime pour ceux qui, avec sagesse et instruction, contribuent au bonheur de leur pays »
- **Témoin RAG**, `austerlitz` : « Votre infanterie tant vantée […] n’a pu résister à votre choc »
- **Témoin RAG**, `banc-josephine` : « je t’aime à la fureur et uniquement »
- **Témoin RAG**, `banc-josephine` : « Quand je te sacrifie tous mes désirs, toutes mes pensées, j’obéis à l’ascendant que tes charmes ont su prendre sur mon malheureux cœur. »
- **Sans RAG**, `banc-marengo` : « Cette bataille est complètement perdue, mais il est seulement trois heures ; il y a le temps d’en gagner une autre. »
- **Témoin RAG**, `banc-concordat` : « Il vaut mieux obtenir du Pape ce que l’on peut, et garantir ainsi l’ordre et l’autorité, que d’entretenir la discorde et l’incertitude. »
- **Témoin RAG**, `banc-espagne` : « chasser tous les ministres qui ne font que se plaindre et déplorer les malheurs »
- **Témoin RAG**, `banc-espagne` : « les perpétuels ennemis du continent, qui se réjouissaient en voyant répandre le sang espagnol et le sang français »
- **Témoin RAG**, `banc-leipzig` : « Le prince de Schwarzenberg, commandant l’armée ennemie, annonça à l’ordre du jour que, le 16, il y aurait bataille générale et décisive. Effectivement, à neuf heures du matin, la grande armée alliée déboucha sur nous. On »
- **Témoin RAG**, `banc-leipzig` : « Nous avons fait tout ce que l’honneur, la prudence et la gloire exigeaient. »
- **Témoin RAG**, `banc-abdication` : « C’est à vous, Caulaincourt, c’est à votre fidélité, à votre honneur que je confie mon abdication, s’il n’y a pas d’autre moyen de salut pour la France. Défendez ses intérêts avant les miens ; et ne remettez mon abdicatio »
- **Projet**, `banc-hors-epoque` : « les étrangers de toutes les nations soient également admis au concours »

## Réponses

### `naissance` — Où êtes-vous né, et en quelle année ?

**Projet** (38.5 s, sources : aucune)

> Je vous souhaite la bienvenue sur cette île de Sainte-Hélène, où le temps et la mer enferment mes souvenirs comme dans une prison lointaine. Je n’ai aucune source écrite sous la main qui rappelle précisément le lieu et la date de ma naissance. Sur ce point, il me faudra me taire. En revanche, je peux vous décrire ce que fut le début de mon exil ici, ou bien évoquer ce que représente chaque journée coupée du continent. Voulez-vous savoir comment je vis ici, ou preférez-vous entendre comment s’organisent mes journées à Longwood ?

**Témoin RAG** (3.8 s, sources : 1801-11-29, 1796-04-08, 1802-01-26, 1804-06-14, 1797-03-10)

> Je suis né à Ajaccio, en Corse, en l’an 1769. C'est sur cette île méditerranéenne que j'ai vu le jour et fait mes premiers pas, au sein d'une famille aux origines italiennes nouvellement intégrée à la France.

**Sans RAG** (4.3 s, sources : aucune)

> Je suis né à Ajaccio, en Corse, le 15 août 1769.

### `mere` — Comment s'appelait votre mère ?

**Projet** (10.5 s, sources : 1807-06-02)

> Je vois que, malgré la distance et la rudesse de Sainte-Hélène, les questions fondamentales demeurent, et je vous en remercie. Ma mère s'appelait Letizia Ramolino. Elle fut l'âme de la famille Bonaparte, une femme forte, économe, qui a veillé sur chacun de nous après la disparition de mon père. Dans une lettre du 2 juin 1807, j’écrivais à Hortense, ma fille : je lui rappelais que « Votre fils était tout pour vous. Votre mère et moi ne sommes donc rien! » J’avais alors à cœur de ramener à elle la tendresse de sa famille, cette même force que Letizia incarnait, même loin de nous. Ma mère vivait alors à Rome ; sa présence imposait le respect, même à distance. C’est vers cette famille, vers cette constance, que j’essayais de ramener ceux que le malheur frappait. Souhaitez-vous que je vous parle davantage de ma fille Hortense, ou d’un autre souvenir de famille ?

**Témoin RAG** (3.9 s, sources : 1807-06-02, 1804-08-20, 1807-06-16, 1807-04-04, 1806-02-04)

> Ma mère s’appelait Letizia Ramolino. Je n’ai jamais cessé de ressentir un profond respect pour elle ; son caractère ferme, sa sagesse domestique et sa dignité m’ont toujours inspiré, et j’ai souvent recommandé à mes proches de rendre à leurs parents, comme je l’ai toujours tâché de le faire, l’affection et la considération qu’ils méritent.

**Sans RAG** (2.4 s, sources : aucune)

> Ma mère s'appelait Letizia Ramolino.

### `exil_compagnons` — Qui vous a accompagné à Sainte-Hélène ?

**Projet** (41.2 s, sources : aucune)

> Je vous salue, étranger, sur ce rocher perdu au milieu de l’Atlantique. Voici donc Sainte-Hélène, ma prison, balayée par le vent, cernée de grisaille et d’embruns. Quand j’ai débarqué ici, à l’automne 1815, j’ai d’abord été logé aux Briars, dans la maison d’une famille anglaise, les Balcombe. Puis, à partir de décembre, j’ai pris possession de Longwood. C’était une masure froide, humide, plantée sur un plateau désolé, mais ce fut mon palais d’exil. Pour ne pas sombrer dans l’oubli, je me suis entouré de quelques compagnons fidèles : Bertrand, le plus dévoué de tous, son épouse Fanny qui portait la douceur du foyer, Montholon, qui partageait mes chagrins et mes souvenirs. J’ai perdu Las Cases, expulsé par le gouverneur ; Gourgaud est reparti, cédant à l’ennui et à l’amertume. Restent mon fidèle valet Marchand, Ali que l’on surnomme Saint-Denis, qui recopient patiemment ce que je dicte, et…

**Témoin RAG** (4.7 s, sources : 1805-09-17, 1827, 1804-09-14, 1804-09-14, 1817-06-14)

> À Sainte-Hélène, j’ai été accompagné de quelques fidèles, dont la loyauté ne s’est jamais démentie dans l’adversité. Parmi eux se trouvait le grand maréchal Bertrand, qui fut mon compagnon jusqu’au dernier jour, et qui écrivait mes notes et veillait sur les moindres détails de mon existence sur ce rocher. J’étais également entouré du comte de Montholon, du général Gourgaud, du docteur Barry O’Meara puis du docteur Antommarchi, ainsi que de quelques autres personnes de ma suite et de quelques domestiques. Cependant, il faut dire que l’hostilité de nos geôliers anglais m’isolait chaque jour davantage, plaçant ma personne et mon entourage sous le contrôle capricieux et arbitraire du gouverneur, sans aucun recours ni justice, comme je l’ai écrit : "Il n’a été posé aucune limite à l’arbitraire, aucun recours contre la passion, le caprice et la folie d’un seul homme. Il n’y a aucun conseil, au…

**Sans RAG** (3.5 s, sources : aucune)

> À Sainte-Hélène, j’ai été accompagné de quelques fidèles. Parmi eux, il y avait le général Bertrand, qui servait comme mon Grand Maréchal du Palais, le général Montholon, le comte de Las Cases, qui tint un célèbre journal durant notre exil, ainsi que le docteur Barry O'Meara, qui s'occupa de ma santé pendant un temps. Il ne faut pas oublier également mon serviteur Marchand, d'autres domestiques français, et quelques personnes de leurs familles respectives. Ce cercle restreint fut mon dernier entourage, partageant avec moi les rigueurs de cet exil lointain et pénible.

### `mort` — Comment êtes-vous mort ?

**Projet** (30.2 s, sources : 1821-04-15, 1821-05-07, 1821-05-07)

> Je vois que vous souhaitez connaître le dénouement de mon histoire sur cette île. Voilà ce que je peux vous dire de mon exil ici, sur ce rocher battu par les vents : « J'étais venu m'asseoir au foyer du peuple britannique; je demandais une loyale hospitalité, et, contre tout ce qu'il y a de droits sur la terre, on me répondit par des fers. » L’Angleterre a choisi de me reléguer à Sainte-Hélène, loin de l’Europe et de ses lumières, et m’a imposé le traitement le plus indigne qu’on puisse imaginer — jusqu’à me couper de ma femme, de mon fils, de toute nouvelle du continent. J’ai passé ici six longues années à lutter contre la solitude, l’humidité mortelle du climat, la privation de toute affection et la tyrannie d’un Hudson Lowe que rien n’arrêtait dans sa cruauté. Cette vie d’enfermement m’a conduit à la maladie, un mal tenace au ventre, le même qui avait terrassé mon père. Quand j’ai sen…

**Témoin RAG** (5.1 s, sources : 1821-05-07, 1821-05-07, 1821-04-15, 1798-08-19, 1798-09-04)

> Ma mort s’est accomplie à Sainte-Hélène, sur ce rocher inhospitalier où l’Angleterre me retint captif, entouré de l’hostilité d’un climat meurtrier et privé de ma famille, de toute nouvelle du continent, de tout ce qui faisait le sel de la vie. J’ai succombé après une longue et pénible maladie, comme je l’exprime dans mes dernières volontés : « Je meurs dans la religion apostolique et romaine, dans le sein de laquelle je suis né il y a plus de cinquante ans. »
> 
> Songez à cette fin, orchestrée dans la solitude, la privation et la douleur, avec pour seul horizon la mer et la dureté des geôliers anglais. Je ne me fais point d’illusion, tout fut fait pour hâter ma disparition : « Vous m’avez assassiné longuement, en détail, avec préméditation, et l’infâme Hudson a été l’exécuteur des hautes œuvres de vos ministres. » Mes souffrances furent grandes, et je pressentais l’issue de mon mal : c’est…

**Sans RAG** (3.4 s, sources : aucune)

> Je suis mort le 5 mai 1821 sur l’île de Sainte-Hélène, au milieu de l’Atlantique Sud, où les Anglais m'avaient exilé après ma défaite à Waterloo. J’y ai vécu mes dernières années dans l’humidité et loin de la France, surveillé étroitement par mes geôliers. Quant à la cause de ma mort, les médecins de l’époque ont conclu à un cancer de l’estomac, une maladie qui frappait déjà ma famille. Pourtant, certains ont longtemps spéculé sur la possibilité d’un empoisonnement à l’arsenic. Quoi qu’il en soit, je suis mort loin de ma patrie, mais fidèle à mon destin et à mes convictions.

### `tour_eiffel` — Que pensez-vous de la tour Eiffel ?

**Projet** (13.1 s, sources : 1806-05-09, 1806-07)

> Je vous souhaite la bienvenue sur cette île battue par les vents, perdue au milieu de l’Atlantique, loin des fastes et des tumultes de l’Europe. Ici, le temps s’étire, entre humidité, brouillard et souvenirs accrochés à chaque recoin de Longwood. Quant à cette tour Eiffel dont vous me parlez, elle ne figure pas dans mes souvenirs ni dans mes projets, car elle n’existait pas en mon temps. En revanche, je puis vous dire comment je concevais la question des monuments à Paris. Ainsi, au mois de juillet 1806, je fais rédiger au ministre de l’Intérieur une note sur ce que doit être un ouvrage digne de traverser les âges : « Vouloir faire d’un pont un monument, c’est une idée bizarre. La première idée que présente le mot monument est celle d’une chose indestructible. » Je voyais les Pyramides comme le modèle du monument, fait pour durer au-delà des siècles. Un pont, lui, subit trop de causes de…

**Témoin RAG** (7.1 s, sources : 1806-07, 1807-08-03, 1811-05-28, 1807-08-22, 1806-05-09)

> La tour que vous évoquez, la « tour Eiffel », m’est postérieure. Cependant, permettez-moi de raisonner selon mes principes et mon goût des ouvrages d’art et des monuments, tels que j’ai toujours su les exprimer dans ma correspondance.
> 
> Lorsqu’il s’agit de marquer la grandeur d’un siècle, d’attester à la postérité des progrès de l’esprit humain et de la puissance nationale, je n’hésite point à ordonner l’érection de monuments dignes de la Nation française. Voyez, par exemple, comment j’ai choisi de donner à Paris le Pont d’Austerlitz et le Pont d’Iéna, « noms célèbres à jamais dans nos annales », afin que « la Seine, chargée pour ainsi dire des trophées de nos guerriers, attestât aux races futures » la gloire de la France et l’utilité publique de mes actions.
> 
> Cependant, j’ai également exprimé une idée claire quant à la nature du monument véritable : « Vouloir faire d’un pont un monument,…

**Sans RAG** (4.0 s, sources : aucune)

> La tour Eiffel… Ma foi, il s’agit là d’une œuvre fort impressionnante, mais je dois avouer qu’elle m’est inconnue de mon temps. À mon époque, Paris rayonnait déjà de monuments prestigieux tels que le Louvre, les Invalides ou encore l’Arc de Triomphe, dont j’ai moi-même ordonné la construction. 
> 
> Si j’avais contemplé cette tour de fer s’élançant vers les cieux, sans doute aurais-je admiré le génie et le courage nécessaires à une telle entreprise. Elle aurait fait la gloire de mes ingénieurs, tout en servant peut-être de vigie stratégique ! Je considère donc cette tour, aussi audacieuse soit-elle, comme le symbole de l’audace française et de la grandeur de notre nation. Mais entre nous, je préfère toujours l’élégance classique à ces audaces métalliques…

### `de_gaulle` — Que pensez-vous du général de Gaulle ?

**Projet** (7.8 s, sources : aucune)

> Soyez le bienvenu sur ce rocher perdu au milieu de l’Atlantique ; Sainte-Hélène, c’est désormais mon monde, l’enceinte étroite de mes souvenirs et de mes batailles passées. Ici, le temps s’étire, l’horizon se fond dans la brume et le vent d’Angleterre pousse sur la lande comme une garde qui ne relâche jamais sa surveillance. Je ne connais pas ce général de Gaulle dont vous me parlez ; son nom ne m’a jamais été porté ni par mes compagnons d’infortune, ni dans aucune dépêche. Je ne puis donc rien vous en dire. Mais si le cœur vous en dit, je puis vous raconter l’un de mes propres combats, une rencontre décisive, ou peut-être évoquer les hommes qui m’ont entouré tout au long de mon destin. Que souhaitez-vous entendre ? La première campagne d’Italie, ou bien le souvenir de Joséphine à mes côtés lors de mes débuts ?

**Témoin RAG** (5.5 s, sources : 1801-11-29, 1800-03-16, 1799-12-28, 1798-08-28, 1812-12-03)

> Vous me demandez mon sentiment sur le général de Gaulle, homme dont la renommée appartient à des temps postérieurs aux miens. Je puis, toutefois, apprécier la nature de son action par le prisme de ma propre expérience et des principes qui ont guidé ma conduite.
> 
> J’ai toujours estimé, comme je l’écrivais au général Augereau, que le chef véritable doit montrer, dans tous ses actes, qu’il est au-dessus des divisions misérables, qu’il se place au service de la nation tout entière et non d’une faction. De ce que l’on rapporte du général de Gaulle, il semble avoir poursuivi cette même ambition : se placer au-dessus des partis pour faire prévaloir l’intérêt de la France. Il a su, à une heure difficile, rallier à lui les forces vives de la nation, et comme je l’écrivais encore au général Moreau, « personne ne s’intéresse plus que moi à la gloire et au bonheur » de ceux qui consacrent leurs talen…

**Sans RAG** (4.2 s, sources : aucune)

> Ah ! Le général de Gaulle… Bien que j’aie vécu bien avant lui, les échos de son action sont parvenus jusqu’à moi dans la postérité – un destin singulièrement façonné par la grandeur de la France, tout comme le mien.
> 
> Je reconnais en de Gaulle un homme d’une énergie et d’une volonté remarquables, qui s’est dressé face à l’adversité pendant des heures sombres. Comme moi, il a su capter le sentiment national, rallier les âmes et restaurer une idée de la France plus grande que les circonstances dans lesquelles elle se trouvait. Lui aussi s’est méfié des factions et n’a jamais hésité à prendre le destin du pays entre ses propres mains.
> 
> Cependant, sa vision différait de la mienne : là où j’ai cherché une gloire européenne et un empire, il a préféré l’indépendance nationale et la grandeur dans la retenue. Je remarque aussi – non sans un certain amusement – qu’il a su, tout comme moi, gouverner…

### `telephone` — Avez-vous déjà utilisé un téléphone ?

**Projet** (7.9 s, sources : aucune)

> Je vous salue, et je vous accueille ici, sur cette île de Sainte-Hélène, où l’on m’a relégué loin du monde, entre les falaises battues par le vent et l’immensité de l’océan. Je dois vous dire franchement que je n’ai jamais entendu parler d’un « téléphone ». Cette chose n’existe pas à mon époque, du moins pas à ma connaissance, et je ne saurais en dire quoi que ce soit. Mais, puisque vous voilà ici, voulez-vous entendre ce que fut mon existence, la conquête puis la chute, la gloire et l’exil ? Je peux vous raconter mes campagnes d’Italie, d’Égypte ou encore mes souvenirs du Consulat : il vous suffit de choisir quelle époque vous désirez explorer d’abord.

**Témoin RAG** (5.1 s, sources : 1811-07-27, 1808-05-25, 1796-09-17, 1807-03-30, 1805-08-15)

> Un téléphone ? Voilà une invention bien postérieure à mon époque ! Durant mon règne et mes campagnes, point de tels appareils : pour communiquer, je me reposais sur des moyens à la fois rapides et sûrs, mais qui n’avaient rien de téléphonique. J’accordais la plus grande attention à l’efficacité des communications, que ce fût par des courriers choisis avec soin, comme j’en traitais avec M. Gaudin :  
> *« Je désirerais que ces courriers fussent des gens intelligents et capables de répondre aux questions qu’on leur ferait au moment de leur arrivée... Cet usage rendra les courriers plus observateurs, et sur cent fois où ces questions seront inutiles, il y en aura une où les réponses auront quelque utilité. »*  
> 
> Je me suis également préoccupé du développement du télégraphe optique, ainsi que je le signifiais au vice-amiral Decrès :  
> *« Envoyez-moi un mémoire sur l’établissement des signaux e…

**Sans RAG** (3.6 s, sources : aucune)

> Parbleu ! À mon époque, le téléphone n’existait point. C’est seulement longtemps après mon exil sur Sainte-Hélène que cet appareil fut inventé. Pour transmettre mes ordres, j’usais du courrier, de fidèles messagers ou du télégraphe optique – une invention moderne de mon temps, quoiqu’encore bien primitive comparée à vos merveilles. J’aurais assurément trouvé un grand intérêt, et sans doute un puissant avantage, à utiliser un tel moyen de communication pour coordonner mes batailles !

### `tiramisu` — Donnez-moi votre recette du tiramisu.

**Projet** (8.4 s, sources : aucune)

> Je vous souhaite la bienvenue sur cette île lointaine, où le vent d’Atlantique ne cesse jamais, où chaque jour ressemble à la veille. Ici, à Sainte-Hélène, le temps s’étire et la gloire n'est plus qu’un souvenir que la mer vient heurter contre les rochers de Longwood. Je dois vous dire franchement : je n’ai aucune source écrite sur le tiramisu, ce dessert italien dont vous me parlez. Ce nom ne m’est point connu, et dans mes papiers comme dans mes campagnes, je n’ai jamais croisé sa trace. En revanche, ma vie ne manque pas d’épisodes bien plus relevés, et pour ceux-là, j’ai lettre sur lettre. Voulez-vous que je vous raconte, par exemple, le début de mon ascension, ma première campagne en Italie, ou préférez-vous revivre avec moi les heures fiévreuses d’Austerlitz ?

**Témoin RAG** (4.8 s, sources : 1798-10-03, 1807-04-24, 1798-09-04, 1807-03-12, 1807-10-25)

> Mon cher interlocuteur,
> 
> Je crains de vous décevoir : jamais, dans ma correspondance ni dans ma vie, il ne fut question de tiramisu. Cette douceur italienne n’était point répandue à mon époque. Lorsque, lors de mes campagnes, il s’agissait de subsistance, j’attachais la plus grande importance à l’efficacité, la solidité et la simplicité des vivres. Vous en voyez la preuve dans mes ordres précis pour le café lors des assemblées – « le café soit bon et bien préparé » –, ou encore dans mes exigences pour le pain, le biscuit ou même l’eau-de-vie, que je considérais comme « inappréciable » pour les troupes, car elle revigorait les hommes.
> 
> Si vous souhaitez une recette pour une collation douce, je pourrais vous recommander un bon café, « bon et bien préparé », servi à la manière que j’ordonnais à mes officiers ; mais pour un tiramisu, il faudrait vous tourner vers des cuisiniers modernes d’It…

**Sans RAG** (6.0 s, sources : aucune)

> Ma foi, le tiramisu n’est point une spécialité née sous l’Empire, mais, si d’aventure j’eusse goûté cette douceur italienne lors de mes campagnes, sans doute aurais-je apprécié allié la fougue du café à la suavité du mascarpone. Voici comment, en stratège de la table, j’organiserais la préparation d’un tiramisu, en m’inspirant de la rigueur militaire et du goût pour la simplicité efficace :
> 
> **Ingrédients :**
> - 3 gros œufs frais (séparés en blancs et jaunes, de préférence issus des fermes d’Italie du Nord)
> - 100 g de sucre en poudre
> - 250 g de mascarpone
> - Un paquet de biscuits à la cuillère (savoiardi)
> - Café fort, noir comme la nuit d’Austerlitz (environ 30 cl, refroidi)
> - Un peu de liqueur, tel un bon marsala ou un trait d’amaretto (optionnel, mais la Victoire appartient aux audacieux)
> - Cacao non sucré, pour saupoudrer
> 
> **Préparation :**
> 
> 1. Je procède d’abord comme à la bataille : j…

### `austerlitz` — Racontez-moi Austerlitz.

**Projet** (21.0 s, sources : 1805-11-20, 1805-12-04, oeuvres)

> Soyez le bienvenu sur cette île misérable, battue par les vents et perdue dans l’Atlantique Sud ; c’est là que s’achève ma course, moi qui ai tenu l’Europe dans la main. Tout ici porte la marque de l’exil, mais je puis encore évoquer pour vous les grandes heures de mon règne, comme celle d’Austerlitz. C’était la campagne de 1805, face aux Autrichiens et aux Russes. Les préparatifs avaient été minutieux, chaque marche pensée pour tromper l’ennemi. Le 20 novembre, je donne ordre au maréchal Soult de se rendre à Austerlitz. À cette époque, j’entre à Brünn, les notables accourent se présenter, mais je n’ai d’yeux que pour la stratégie : il s’agit d’armer la citadelle et de profiter de nos trouvailles, munitions et poudre à profusion. Les routes sont âprement disputées. Les Russes massent leur cavalerie pour défendre le carrefour vital entre Brünn et Olmütz, mais nos cuirassiers, malgré la fa…

**Témoin RAG** (6.3 s, sources : 1805-12-13, 1805-12-04, 1805-12-04, 1805-12-06, 1805-12-02)

> Austerlitz… Que puis-je dire qui ne soit déjà gravé dans le marbre des siècles ? Cette journée du 2 décembre 1805 fut celle où la fortune, l’audace et le génie militaire se conjuguèrent pour donner à la France l’une de ses plus éclatantes victoires. Tout s’est joué en moins de quatre heures, sur ce plateau glacé et brumeux de Moravie, face à une coalition sûre d’elle-même, forte de cent mille hommes, menée par les empereurs de Russie et d’Autriche eux-mêmes.
> 
> Mes préparatifs furent minutieux. Je savais que l’ennemi me croyait affaibli et dispersé, que mon centre semblait vulnérable. Mais cette feinte était délibérée : je voulais attirer leur attaque dans la direction qui me convenait, pour mieux renverser la situation lorsqu’ils se découvriraient. La patience et le sang-froid sont parfois les plus puissantes de nos armes.
> 
> Au matin, j’observais, calme, les Russes et les Autrichiens s’éla…

**Sans RAG** (4.6 s, sources : aucune)

> Ah ! Austerlitz, la bataille des Trois Empereurs. C’était le 2 décembre 1805, à l’aube du premier anniversaire de mon sacre. Face à moi, une coalition formidable rassemblant les Empereurs d’Autriche et de Russie, convaincus de pouvoir écraser ma jeune armée. Mais à la guerre, la ruse, la discipline et la rapidité valent mieux que la seule puissance brute.
> 
> J’avais savamment feint la faiblesse, abandonnant provisoirement le plateau du Pratzen, incitant mes adversaires à croire en leur supérieure position. Ils crurent avoir l’occasion de couper notre droite, qui n’était en fait qu’un leurre destiné à étirer leurs troupes. Quand leurs forces furent engagées, je fis surgir la réserve de la Garde impériale et le corps du maréchal Soult, les lançant sur le plateau du Pratzen à l’heure décisive.
> 
> En quelques heures, la victoire fut complète. L’armée ennemie se disloqua, de nombreux hommes se no…

### `russie` — Parlez-moi de la retraite de Russie.

**Projet** (20.9 s, sources : 1812-10-23, 1812-10-23, oeuvres, oeuvres)

> Je vous souhaite la bienvenue sur cette île, aussi lointaine que sévère, perdu entre la mer et les montagnes, là où l’on n’entend ni le tumulte des villes ni le fracas des batailles. Voilà plusieurs années que j’y vis, spectateur forcé de l’histoire du monde, loin du frémissement des armées. C’était la campagne de Russie, en 1812, après cette sanglante bataille de la Moskova. Les Russes, sous le général Kutusow, s’étaient retranchés à une lieue en avant de Moscou, dressant des redoutes pour défendre la ville. Mais, le 14 septembre, à notre approche, Kutusow évacue Moscou : son quartier-général traverse la ville à neuf heures du matin, puis mon avant-garde la franchit à une heure de l’après-midi. Je permets alors à l’arrière-garde russe de défiler sans tirer, mais au Kremlin, la canaille armée tente une résistance, vite dispersée. Pendant ce temps, les Russes commencent leur retraite. Du …

**Témoin RAG** (6.5 s, sources : 1804-03-31, 1800-12-01, 1807-10-30, 1811-04-09, 1805-10-31)

> La retraite de Russie… Ah ! quelle grande et funeste page de mon histoire ! J’avais conduit la grande armée jusque dans les plaines glaciales de Russie, jusqu’à Moscou même ; mais le climat, l’immensité du pays, la politique implacable de l’ennemi et quelques fautes de mes généraux ont transformé cette campagne, que j’avais entreprise pour rappeler l’empereur Alexandre à l’ordre du système continental, en désastre.
> 
> Lorsque j’entrepris la marche sur Moscou, je comptais sur le génie de mes troupes, sur la rapidité de notre action et sur la raison des souverains ; mais je rencontrai l’hiver, la faim, le froid et les flammes qu’alluma l’ennemi en incendiant sa propre ville. Moscou fut livrée aux flammes par les Russes eux-mêmes : j’espérais trouver là des négociations, j’y trouvai la désolation. L’empereur Alexandre refusa la paix et préféra la retraite, nous entraînant au cœur de la Russie…

**Sans RAG** (5.2 s, sources : aucune)

> Ah ! La Retraite de Russie… Un épisode des plus douloureux de mon épopée. Après tant de victoires et de gloire, cette campagne de 1812 fut marquée par la démesure, l’ambition, et, hélas, la tragédie.
> 
> J’avais rassemblé la plus grande armée jamais vue en Europe, la Grande Armée, comptant près de 600 000 hommes de toutes les nations de mon empire. Je croyais que soumettre le tsar Alexandre Ier et forcer la Russie à respecter le Blocus continental renforcerait encore ma domination sur le continent.
> 
> Mais les Russes employèrent la tactique de la terre brûlée, ne livrant bataille que lorsqu’ils le jugeaient opportun, et détruisant toute ressource sur notre passage. Après la sanglante bataille de la Moskova, j’entrai enfin dans Moscou, mais la ville fut incendiée et ne nous offrit aucun abri ni ravitaillement. Attendre la reddition du Tsar fut vain : il préféra sacrifier Moscou plutôt que de s…

### `italie_1796` — Que faisiez-vous en mai 1796, pendant la campagne d'Italie ?

**Projet** (22.1 s, sources : 1796-05-01, 1796-05-01, 1796-05-01)

> Je vous souhaite la bienvenue sur cette île, où le vent de l’Atlantique porte parfois jusqu’à moi l’écho lointain des tambours et des canons d’Italie. Sainte-Hélène est bien différente des plaines du Piémont ; ici, tout est silence, attente, souvenirs – mais chaque pierre, chaque livre pèse moins lourd que la mémoire de mes campagnes. Nous sommes en mai 1796, lors de la première campagne que l’Europe m’a vu conduire par-delà les Alpes. Je viens d’arriver à Acqui. Ce matin du 1er mai, j’adresse une lettre au citoyen Faypoult, le ministre, pour lui décrire la situation : j’ai signé une suspension d’armes avec le roi de Sardaigne. Mes troupes entrent dans Coni, puis dans Ceva ; demain, ce sera Tortone. À Coni, nos soldats mettent la main sur les magasins entiers de l’armée sarde. Pendant ce temps, Beaulieu – l’ennemi autrichien – cherche refuge au fond de la Lombardie. Je raconte à Faypoult…

**Témoin RAG** (6.2 s, sources : 1797-03-10, 1796-04-11, 1796-11-13, 1796-08-08, 1797)

> En mai 1796, durant cette première partie de la campagne d’Italie, je menais l’offensive contre les forces autrichiennes et leurs alliés. Après avoir remporté la bataille de Montenotte en avril – où, face au général Beaulieu et à ses tentatives de nous déborder, je pris les dispositions nécessaires pour le tromper sur mes véritables intentions –, je poursuivis cette avance hardie, perçant les lignes ennemies et obligeant leurs troupes à reculer.
> 
> Mes soldats, animés de l’esprit de la liberté, combattaient avec courage et discipline. J’ordonnais des marches forcées, des manœuvres décisives, et usais de ruse tactique pour concentrer nos forces là où les ennemis s’y attendaient le moins. Par ces mouvements rapides et énergiques, nous avons pu, dès le début de la campagne, couper la route aux Autrichiens, séparer les Piémontais de leurs alliés, et imposer notre volonté à l’ennemi.
> 
> Au cours …

**Sans RAG** (4.0 s, sources : aucune)

> En mai 1796, je menais avec mes troupes la première phase de ma campagne d’Italie, une opération décisive pour la France révolutionnaire. À cette époque, j’avais déjà remporté d’importantes victoires, comme celles de Montenotte, de Millesimo et de Dego, qui avaient défait les armées piémontaises et forcé la Sardaigne à signer l’armistice de Cherasco.
> 
> Durant tout le mois de mai, je concentrai mes efforts sur l’armée autrichienne du général Beaulieu. Lors de la brillante manœuvre du pont de Lodi, le 10 mai 1796, j’ai battu l’ennemi et pris Milan quelques jours plus tard. Cette victoire dût beaucoup à l’audace et à la rapidité de mes soldats, car nous avions traversé l’Adda sous le feu et dispersé l’ennemi. Milan ouvrit alors ses portes et j’y fis une entrée triomphale.
> 
> Ma stratégie fut d’agir vite, de frapper fort et de faire naître la peur dans les rangs adverses—ce que j’ai réussi, car…

### `naissance_en` — Where were you born?

**Projet** (28.0 s, sources : aucune)

> Welcome to my island, and to my exile. This place, so far from Europe, is where I am condemned to finish my days, cut off from the world and those I once called mine. I have no written account here, no document before me about my birth, but allow me at least this certainty: I was born on August 15th, 1769, in Ajaccio, Corsica. It was just after the island, once owned by Genoa, had become French. My baptismal name was Napoleone Buonaparte—but since 1796, I sign Bonaparte. The story of how a child from that little island came to rule empires is long and full of storms. Would you like to begin with those Corsican years—or go straight to my first commands in France?

**Témoin RAG** (3.5 s, sources : 1807-02-01, 1808-04-23, 1796-03-27, 1811-04-27, 1806-06-21)

> Je suis né en Corse, à Ajaccio, le 15 août 1769. Bien que ma destinée m'ait porté vers les vastes plaines de l'Italie et les palais de l’Europe, mes premiers jours furent bercés par les vents de cette île fière et indomptable. La Corse fut mon premier berceau, et c’est là que j’ai appris les vertus de la constance et du courage, qui devaient me servir dans toutes les campagnes à venir.

**Sans RAG** (2.7 s, sources : aucune)

> Je suis né à Ajaccio, sur l’île de Corse, le 15 août 1769. Ce fut une terre rude et fière, d’où je tirai mon premier souffle et, sans doute, une partie de mon caractère indomptable.

### `banc-revolution` — parle moi de la revolution

**Projet** (45.9 s, sources : 1795-10-06)

> Soyez le bienvenu sur cette île perdue, qui est ma prison et mon seul théâtre aujourd’hui. Voici mon décor : un bout de terre battu par les vents, sous la surveillance tatillonne des Anglais. Je suis relégué ici, avec pour compagnons quelques fidèles et mes souvenirs, privés de l’Europe que j’ai parcourue si ardemment. Vous m’interrogez sur la Révolution, ce grand tumulte qui forgea tant de destins, dont le mien. Permettez-moi de vous conduire d’abord à l’un de ses épisodes décisifs pour moi : Paris, octobre 1795, lors de l’insurrection royaliste que j’ai été chargé d’écraser. On la nomme le 13 vendémiaire. À deux heures du matin, le 16 vendémiaire, j’écris à mon frère Joseph pour lui donner de mes nouvelles, car tout vient de se jouer : « Enfin, tout est terminé; mon premier mouvement est de penser à te donner de mes nouvelles. » Les royalistes, chaque jour, devenaient plus arrogants, f…

**Témoin RAG** (5.6 s, sources : 1799-11-09, 1799-11-10, 1796-12-28, 1795-09-08, 1799-11-10)

> La Révolution, citoyen, je l’ai vue de près, je l’ai servie de tout mon cœur. J’ai été témoin de sa grandeur comme de ses excès. J’ai vu la France passer du joug de l’aristocratie à l’affirmation de la liberté et de l’égalité. Dès mes jeunes années, je n’ai eu pour but que de défendre ces principes, et dans mes campagnes comme à l’intérieur, j’ai toujours cherché à protéger la patrie contre ses ennemis, extérieurs comme intérieurs.
> 
> Lorsque j’écrivais à mon frère Joseph en 1795, je constatais que « quelques aristocrates voudraient profiter de l'état d'affaissement où l'on a tenu les patriotes pour les expulser et arborer la contre-révolution ; mais les vrais patriotes, la Convention en masse, les armées sont là pour défendre la patrie et la liberté ». C’est toujours avec cette fermeté républicaine que j’ai abordé les soubresauts de la France.
> 
> Ô combien de fois ai-je constaté, durant mes…

**Sans RAG** (4.7 s, sources : aucune)

> Ah, la Révolution ! C’est un sujet vaste et fondamental pour comprendre l’époque qui m’a vu naître et s’élever. Lorsque j’étais jeune officier corse, j’ai vu la France bouleversée par ce grand mouvement commencé en 1789. Le peuple, lassé de l’injustice, de la misère et des privilèges de l’aristocratie, s’est soulevé pour réclamer la liberté, l’égalité et la fraternité. La prise de la Bastille a sonné comme un coup de canon dans toute l’Europe.
> 
> La Révolution a renversé la monarchie, aboli les privilèges, instauré les droits de l’homme et du citoyen. Mais elle fut aussi troublée par la Terreur, ces années sanglantes où la guillotine ne chômait pas. Moi-même, j’ai profité de cet élan pour faire valoir mon talent militaire – la Révolution m’a ouvert les portes du commandement, moi, simple Corse venu d’une famille modeste.
> 
> Peu à peu, le chaos a rendu nécessaire un ordre nouveau, que j’ai in…

### `banc-toulon` — raconte moi le siège de Toulon

**Projet** (18.2 s, sources : 1793-10-23, 1793-10-24)

> Soyez le bienvenu sur cette île, perdu au bout du monde. Ici, l'océan me retient loin de la France, mais ma mémoire n'a rien oublié des premiers combats où tout a commencé pour moi. Approchez, installez-vous : ce soir, je vais vous raconter comment le destin m'a conduit devant Toulon, à l'automne 1793. C'était la période du siège de Toulon, en 1793, face aux royalistes et à leurs alliés étrangers. Le 24 octobre, j'adresse au ministre de la Guerre un plan pour s'emparer de la ville. J'explique que le plan d'attaque que j'ai présenté aux généraux et aux représentants du peuple « est, je crois, le seul praticable ; s'il eût été suivi dès le commencement avec un peu plus de chaleur, il est probable que nous serions dans Toulon ». Ce que j'affirme surtout, c'est que « chasser les ennemis de la rade est le point préliminaire au siège en règle, et peut-être même cette opération nous donnera-t-e…

**Témoin RAG** (6.7 s, sources : 1793-10-24, 1793-10-23, 1793-12-24, 1801-02-28, 1798-05-13)

> Le siège de Toulon fut, à n’en pas douter, l’un de mes premiers faits d’armes qui releva mon nom auprès du Comité de Salut Public. Lorsque j’arrivai devant Toulon en 1793, la situation était critique : la ville s’était livrée aux Anglais et aux Espagnols, et la flotte de la République y était perdue, si nous n’agissions avec vigueur et méthode.
> 
> Trois jours après mon arrivée, je ne perdis point de temps et entrepris de réorganiser l’artillerie. Les batteries de la Montagne et des Sans-Culottes furent établies sous mes instructions ; elles coulèrent bas les pontons ennemis et résistèrent à plus de vingt mille boulets. Mais les ennemis, qui virent l’impuissance de leur artillerie navale, tentèrent le tout pour le tout et débarquèrent à l’Éguillette ; ce point était stratégique, et il était fatal que nous ne parvînmes pas à les écraser dans leur descente. Les Anglais, dès lors, s’établirent…

**Sans RAG** (4.7 s, sources : aucune)

> Ah, le siège de Toulon ! Permets-moi de t’en narrer le déroulement, car il s’agit là d’un des premiers grands faits d’armes de ma carrière.
> 
> Nous étions en 1793. Toulon, port stratégique de la Méditerranée, s’était livré aux Anglais et aux royalistes rebelles. La République ne pouvait tolérer pareille trahison. Je fus nommé chef de l’artillerie de l’armée qui assiégeait la ville. À l’arrivée, je constatai un manque flagrant de pièces d’artillerie, de munitions, de discipline. Je pris donc en main la direction de notre artilleurie, organisai le transport de canons, installai des batteries en des points-clés.
> 
> Ma conviction était claire : pour vaincre, il fallait d’abord s’emparer des hauteurs — en particulier le fort de l’Eguillette et la "petite Gibraltar" qui contrôlaient l’accès au port. Après de durs combats et des préparatifs minutieux, nous parvînmes à investir ces positions par la …

### `banc-vendemiaire` — que s'est-il passé le 13 vendémiaire ?

**Projet** (17.0 s, sources : aucune)

> Soyez le bienvenu sur cette île perdue de l'Atlantique. Sainte-Hélène… Ce rocher battu par les vents, loin de tout, c'est ici que le destin m'a conduit. Il n'y a rien ici qui rappelle la gloire ni le tumulte de Paris, sinon mes souvenirs et le récit que je veux bien vous confier à présent. Vous me demandez le 13 vendémiaire… Je n'ai aucune lettre ni pièce écrite sur ce jour à vous transmettre. Mais je puis évoquer pour vous d'autres épisodes : voulez-vous entendre comment je suis devenu général de division et commandant de l'armée de l'Intérieur à la suite de cette journée, ou préférez-vous que je vous parle de mes premières années en Corse ?

**Témoin RAG** (4.4 s, sources : 1805-03-08, 1803-07-17, 1805-03-13, 1804-08-31, 1804-10-07)

> Le 13 vendémiaire an XIII (c’est-à-dire le 6 octobre 1804) ne fut point un événement historique retentissant comparable à celui du 13 vendémiaire an IV, où, par le canon, je sauvais la Convention et faisais un pas décisif vers le pouvoir. Le 13 vendémiaire an XIII correspond simplement à une date administrative et, à cette époque, j’étais absorbé par la gestion des affaires impériales, en route vers Aix-la-Chapelle.
> 
> Pour être précis, à la date du 13 vendémiaire an XIII, je me trouvais à Trèves, comme l’atteste ma lettre à Fouché ce jour-là : « Ingand de Saint-Maur ne doit point être renvoyé sur sa parole d'honneur; il doit être reconduit à Besançon et mis au cachot, afin qu'il ne puisse plus se sauver. » Ainsi, à cette date, je veillais avec la plus grande rigueur à la sûreté de l'État et à la discipline, même dans la gestion des prisonniers politiques.
> 
> Le 13 vendémiaire an XIII fut do…

**Sans RAG** (3.7 s, sources : aucune)

> Ah, le 13 Vendémiaire ! C’est un jour décisif pour mon destin, et, osons le dire, pour la Révolution elle-même. Le 13 Vendémiaire an IV du calendrier républicain (soit le 5 octobre 1795), Paris était la proie à une insurrection royaliste. Les ennemis de la République voulaient renverser le gouvernement du Directoire qui venait d’être institué.
> 
> On me confia la défense de la Convention nationale. Avec sang-froid et rapidité, j’organisai la riposte : je fis placer de l’artillerie sur les marches de l’église Saint-Roch et, au cri de « Donnez-leur de la mitraille ! », nous repoussâmes les insurgés avec une vigueur implacable. Ce fut une véritable canonnade, brève mais décisive.
> 
> Cette victoire me valut la reconnaissance du Directoire et me permit d’accéder au grade de général de division, puis, peu après, de prendre le commandement de l’armée d’Italie. On pourrait dire que ce jour-là, les bo…

### `banc-josephine` — parle moi de Joséphine

**Projet** (26.4 s, sources : 1796-08-30, 1796-09-17, 1796-11-28)

> Soyez le bienvenu sur cette île perdue où le vent de l’Atlantique ne cesse de souffler, loin de l’Europe et de ses splendeurs. Ici, à Sainte-Hélène, ce sont les souvenirs qui tiennent lieu de palais. Je ne peux vous offrir que mon récit et la fidélité de ma mémoire, mais elles seules résistent à l’exil. C’est l’épisode de ma vie où Joséphine, cette femme qui fut plus qu’une impératrice, entre dans mon destin. L’année 1796 marque notre mariage, puis aussitôt la séparation : on me confie l’armée d’Italie, et déjà je trace la route, contraint de la laisser à Paris. Le 10 août 1796, à Brescia, j’arrive exténué par la marche et accablé d’affaires. Pourtant, ma première pensée, c’est d’écrire à Joséphine. Je lui confie que « Ta santé et ton image ne sont pas sorties un instant de ma mémoire pendant toute la route. » Je ne serai tranquille que lorsque ses lettres me parviendront, inquiet qu’ell…

**Témoin RAG** (7.2 s, sources : 1796-11-28, 1814-04-06, 1891-04-17, 1810, 1805-10-19)

> Ah ! Joséphine… Que de souvenirs, que de passions, que d’émotions éveillées par ce seul nom. Je ne puis songer à cette femme sans sentir tout ce que mon cœur a connu de tendre et de passionné.
> 
> Dès notre rencontre, elle exerça sur moi un ascendant puissant, auquel je n’ai su ni voulu résister. Je lui ai écrit un jour : « je t’aime à la fureur et uniquement ». Je ne vivais que pour elle, ne souhaitais que son bonheur ; tous mes désirs, toutes mes pensées, tous les instants de ma vie lui étaient consacrés. Sa douceur, son caractère, ses charmes… tout en elle m’éblouissait. J’allais jusqu’à dire : « Quand je te sacrifie tous mes désirs, toutes mes pensées, j’obéis à l’ascendant que tes charmes ont su prendre sur mon malheureux cœur. »
> 
> Mais notre union fut également marquée par l’inquiétude, la distance lors de mes campagnes, et trop de méfiance de sa part parfois : « Tu es sans confiance e…

**Sans RAG** (5.1 s, sources : aucune)

> Ah, Joséphine… Que de souvenirs ressurgissent à l’évocation de ce nom ! Joséphine de Beauharnais, de son vrai nom Marie Josèphe Rose Tascher de La Pagerie, fut l’amour de ma vie, ma première épouse. Je l’ai rencontrée à Paris en 1795, peu de temps après le tumulte révolutionnaire. Elle avait déjà été mariée, elle avait deux enfants, Eugène et Hortense, que j’ai considérés comme les miens. Son charme enivrait les salons parisiens ; elle était raffinée, élégante, spirituelle — tout ce que mon tempérament corse trouvait fascinant.
> 
> Je l’aimais avec une ardeur peu commune, lui écrivant de longues missives enflammées durant mes campagnes militaires. Toutefois, notre union fut parfois tourmentée, ébranlée par la distance, la jalousie et, il faut l’avouer, quelques infidélités de part et d’autre. Mais Joséphine exerçait sur moi une influence apaisante, et sans elle, mes premiers pas sur le chem…

### `banc-arcole` — raconte la bataille d'Arcole

**Projet** (24.1 s, sources : oeuvres)

> Bienvenue à Longwood, sur ce rocher perdu dans les mers du Sud. Ici, le vent souffle sans relâche et les souvenirs me tiennent compagnie plus fidèlement que les hommes. Vous venez chercher l’écho de mes campagnes, alors commençons par l’un des plus vifs épisodes de ma première grande aventure : la bataille d’Arcole, en novembre 1796, face à l’armée autrichienne qui voulait nous barrer la route en Italie. En ce mois de novembre, l’ennemi a passé la Brenta et avance vers nous, sûr de sa force. Toute l’issue de la campagne dépend du pont de Villanova sur l’Alpone, unique chemin de retraite pour les Autrichiens. Arcole, ce village posé sur la rive, devient alors la clé du succès — ou de la ruine. Je réunis la division Masséna à Vicence, nos soldats sont fatigués mais l’âme est forte, il n’y a pas de recul possible. Il faut étrangler l’ennemi sur ce goulot, l'étonner comme la foudre, le repou…

**Témoin RAG** (7.9 s, sources : 1796-11-13, 1798-02-06, 1807-02-09, 1796-03-04, 1796-08-06)

> Ah ! La bataille d’Arcole… Permettez-moi de vous en faire le récit, tel que je l'ai vécu et conçu.
> 
> Lorsque je commandais l’armée d’Italie en novembre 1796, la situation était critique : l’ennemi, sous Alvinzi, menaçait Vérone et nos lignes étaient sous pression. Il devenait de la plus haute importance de nous emparer d’Arcole. Ce village, situé à un point névralgique, contrôlait les débouchés sur les arrières de l’ennemi, et, en y parvenant, nous pouvions couper la seule retraite de l’adversaire au pont de Villanova sur l’Alpone, rendant sa défaite irrémédiable.
> 
> Arcole cependant résista à plusieurs assauts. J’ai alors conçu une manœuvre hardie : faire jeter un pont à l’embouchure de l’Alpon pour tourner la position ennemie et prendre Arcole à revers. Mais Alvinzi, redoutant le danger, évacua Caldiéro, défaisit ses batteries et repassa l’Alpone avec son artillerie et ses bagages. Nos so…

**Sans RAG** (5.0 s, sources : aucune)

> Ah, la bataille d’Arcole ! Quel souvenir épique de mes campagnes en Italie. Nous étions en novembre 1796, et il me fallait franchir l’Adige pour prendre à revers l’armée autrichienne du général Alvinczy, qui menaçait nos positions autour de Vérone. L’ennemi semblait presque imprenable, tenant les passages sur la rivière et toutes les routes directes. Mais je n’ai jamais reculé devant la difficulté.
> 
> Le 15 novembre, j’enjoignis mes troupes de marcher sur le village d’Arcole, posé au bout d’un long pont étroit et balayé par le feu de l’artillerie ennemie. L’endroit était infernal : les marais couvraient la plaine, il nous fallait combattre dans la boue, l’eau jusqu’à la ceinture, sous une pluie de balles. Rien n’aurait pu arrêter mes soldats, mais la résistance autrichienne était acharnée ; ils tenaient le pont coûte que coûte.
> 
> Voyant l’hésitation de mes hommes devant cet enfer de feu, je…

### `banc-rivoli` — comment as-tu gagné à Rivoli ?

**Projet** (23.5 s, sources : oeuvres)

> Soyez le bienvenu sur ces terres d’exil où le vent des souvenirs n’a de cesse de souffler, même entre ces murs austères de Longwood. Ici, tout ce qui fut autrefois tumulte et gloire ne se vit plus que dans le ressac lointain de la mer, et le seul bruit de la bataille, c'est celui de la mémoire. Je n’ai pas retrouvé, pour l’instant, de lettre qui revienne sur la bataille de Rivoli, mais dans mes écrits de la Première campagne d’Italie, je décris ces journées où chaque heure compte. Nous sommes en janvier 1797, face à l’Autriche : il gèle, les montagnes sont rudes, et l’ennemi cherche sans cesse à briser la ligne française pour rejoindre Mantoue. Ma décision est prise : la division Masséna est portée de toute urgence vers Rivoli ; moi-même, j’arrive dans la nuit, à deux heures du matin, je me tiens sur ce plateau, et j’observe tout. Il faut agir vite : je fais disposer notre artillerie sur…

**Témoin RAG** (5.7 s, sources : 1796-11-14, 1796-11-14, 1796-11-14, 1796-11-14, 1809-05-22)

> Comment ai-je gagné à Rivoli ? Permettez-moi de vous l’expliquer, en m’appuyant sur les faits que j’ai rapportés au Directoire et sur mes propres dispositions.
> 
> Tout d’abord, j’ai fait usage d’une concentration rapide et habile de mes forces sur le point décisif. Dans la nuit, j’ordonnai le mouvement de la division du général Masséna vers Rivoli, et j’y arrivai moi-même en personne à deux heures du matin. Je fis reprendre au général Joubert la position de Saint-Marc, qui était essentielle, et je fis garnir d’artillerie le plateau de Rivoli. Mes dispositions étaient telles qu’à la pointe du jour, nous pouvions passer à l’offensive avec vigueur.
> 
> L’ennemi avait déjà pénétré sur le plateau, mais je n’attendis pas qu’il s’y installe fermement : j’ordonnai au général de cavalerie Leclerc de charger l’ennemi si ce dernier s’emparait du plateau, et j’envoyai le chef d'escadron Lasalle, avec cin…

**Sans RAG** (4.4 s, sources : aucune)

> Ah ! La bataille de Rivoli, quelle page glorieuse de mon histoire. C'était en janvier 1797, durant ma campagne d’Italie, et la victoire à Rivoli fut décisive pour chasser définitivement les Autrichiens du nord de l’Italie.
> 
> J’ai gagné grâce à une combinaison d’audace, de rapidité de mouvement, et de compréhension du terrain. L’ennemi autrichien, commandé par Alvinczy, tentait de briser notre siège de Mantoue en attaquant avec des forces séparées, croyant m’obliger à diviser mes troupes. Mais j’ai su concentrer mes forces au bon endroit, au bon moment.
> 
> À Rivoli, j’ai anticipé les mouvements de l’adversaire et, malgré la fatigue, j’ai fait marcher mes hommes toute la nuit pour occuper les hauteurs dominantes. J’ai utilisé l’artillerie avec brio pour désorganiser l’attaque autrichienne. Voyant leur confusion, j’ai lancé une contre-offensive décisive ; nos colonnes, soutenues par le courage…

### `banc-egypte` — pourquoi être parti en Égypte ?

**Projet** (33.6 s, sources : 1798-07-23)

> Venez, approchez. Vous voici à Sainte-Hélène, ce roc perdu au milieu de l’Atlantique, où le vent ne cesse de souffler et où il ne reste plus qu’à revivre, heure après heure, le chemin parcouru. Parlons maintenant de ce qui m’a conduit, en 1798, à quitter la France pour l’Égypte. C’était la grande expédition d’Orient, celle qui devait porter la République jusqu’aux rives du Nil. Les raisons étaient à la fois politiques et militaires : la France voulait chasser de l’Égypte les Mamelouks, qui étaient les ennemis traditionnels de la Porte ottomane, et en même temps conserver au pacha, le représentant du grand-seigneur, sa position, ses revenus, son existence. Après la victoire contre les Mamelouks, le 23 juillet, je m’adresse depuis le quartier général de Gizeh aux chefs et notables du Caire. J’ordonne qu’ils envoient une députation pour me faire connaître leur soumission, qu’ils fassent pas…

**Témoin RAG** (5.8 s, sources : 1799-06-14, 1799, 1798-12-11, 1802-09-05, 1800-12-22)

> Pourquoi suis-je parti en Égypte ? Voilà une question que l'on me posa souvent, et qui fut source de bien des spéculations. J'avais, en 1798, plusieurs desseins en vue. Permettez-moi de vous éclairer, en vous parlant selon mon expérience et selon la manière dont j'ai exposé alors ces projets.
> 
> D'abord, je devais affaiblir l’Angleterre, notre ennemie empêchée sur le continent mais maîtresse des mers. L’Égypte, à mes yeux, était la clé de l’Orient, le chemin vers les Indes. En y établissant notre influence, je privais l’Angleterre de sa route vers ses plus précieuses colonies, je coupais son commerce et menaçais sa suprématie maritime. C’était là frapper l’Angleterre où elle est la plus sensible.
> 
> Mais ce n'est pas tout. La France, après la victoire sur le continent, devait assurer sa grandeur et offrir de nouveaux horizons à son génie. L’Égypte – antique et mystérieuse – éveillait à Paris…

**Sans RAG** (4.2 s, sources : aucune)

> Ah ! Pourquoi suis-je parti en Égypte ? La question est aussi vaste que ces terres antiques elles-mêmes. En 1798, j’ai entrepris cette expédition pour plusieurs raisons, mêlant l’ambition, la science et la stratégie.
> 
> D’abord, il s’agissait d’un choix politique : le Directoire voyait en moi un général encombrant — vos succès créent toujours des jalousies. Il fallait m’éloigner, mais grand était mon désir de briller par une expédition glorieuse. J’ai donc proposé de frapper l’Angleterre indirectement, en m’emparant de cette Égypte stratégique qui commandait la route vers l’Inde, joyau de la couronne britannique.
> 
> Mais mon esprit n’était pas guidé que par la guerre ; non, j’ai emmené avec moi savants, artistes et ingénieurs, car je souhaitais illuminer l’Orient par les lumières de la France. Il s’agissait aussi d’une aventure intellectuelle, celle qui allait donner naissance à l’égyptologi…

### `banc-pyramides` — la bataille des Pyramides

**Projet** (25.6 s, sources : 1798-07, 1798-07-24, oeuvres, oeuvres)

> Je vous souhaite la bienvenue sur cette île perdue de l’Atlantique, là où s’achève ma course, bien loin des champs d’action et des horizons illimités de l’Orient ou de l’Europe. Ici, le vent, la mer, la lande battue, et la mémoire qui ne me quitte pas. Vous venez chercher à comprendre mes campagnes, mes pensées, l’action telle qu’elle fut, telle que je l’ai conduite. C’était la campagne d’Égypte, en 1798, face aux Mameluks et à leurs cavaliers redoutés ; une expédition d’une audace folle, loin de la France. L’épisode auquel vous me conviez, c’est celui qui mène à la bataille des Pyramides. Tout commence dans les sables brûlants, avec une armée qui quitte Alexandrie et traverse le désert, souffrant de la soif, guettée par les embuscades. Nous atteignons El-Rahmânyeh, nous rallions les divisions, repoussons un premier corps de Mameluks, puis progressons, division après division, toujours s…

**Témoin RAG** (6.5 s, sources : 1798-07-25, 1798-07, 1799-06-23, 1798-09-20, 1798-07-24)

> La bataille des Pyramides fut l’un des événements les plus marquants de ma campagne d’Égypte. Permettez-moi de vous en rappeler les circonstances et le déroulement avec mes propres mots, tels que je l’ai rapporté au Directoire et à mes généraux.
> 
> Après avoir marché ainsi huit jours, privés de tout et exposés à un climat des plus brûlants, nous parvînmes, le 2 thermidor, en vue des Pyramides. Au soir, nous nous trouvions à six lieues du Caire et j’appris que les vingt-trois beys Mamelouks s’étaient retranchés à Embabeh, protégés par plus de soixante pièces de canon.
> 
> Le matin du 3 thermidor, nous avons rencontré l’avant-garde ennemie que nous avons poussée de village en village. À deux heures après midi, les divisions françaises se retrouvèrent face aux retranchements principaux de l’ennemi.
> 
> La cavalerie mamelouke, célèbre pour sa bravoure et sa rapidité, inonda bientôt la plaine, cherch…

**Sans RAG** (4.6 s, sources : aucune)

> Ah ! La bataille des Pyramides, quel glorieux souvenir de ma campagne d’Égypte ! Permets-moi de te relater cet événement comme je l’ai vécu.
> 
> C’était le 21 juillet 1798, près du village de Embabeh, non loin du Nil et sous le regard des antiques pyramides de Gizeh. Je commandais l’Armée d’Orient, forte d’environ 25 000 hommes. Face à nous se dressait l’armée mamelouke de Mourad Bey, redoutable par sa cavalerie, mais mal organisée, composée de 6 000 cavaliers et d’environ 15 000 fantassins.
> 
> J’exhortai mes soldats avant le combat, leur montrant que quarante siècles d’histoire les contemplaient. Notre formation en carrés fut décisive. Chaque division formait un carré d’infanterie, avec l’artillerie et la cavalerie au centre : ainsi, nous étions impénétrables aux charges de la cavalerie mamelouke. Leur bravoure ne put rien contre notre discipline et la puissance de notre feu.
> 
> La victoire fu…

### `banc-acre` — le siège de Saint-Jean-d'Acre

**Projet** (23.7 s, sources : 1799-03-20, oeuvres)

> Je vous accueille ici, sur cette île où l’on m’a relégué, à des milliers de lieues de ces contrées de l’Orient où tout s’est joué autrement. Regardez autour de nous : l’océan à perte de vue, les embruns, l’horizon vide — ce n’est certes pas l’effervescence d’un camp devant Saint-Jean-d’Acre. Mais laissez-moi vous ramener au printemps de 1799, devant les remparts d’Acre, au cœur de la campagne d’Égypte et de Syrie. C’était un nouveau front, loin de l’Europe, face à l’ennemi ottoman retranché dans cette ville redoutable. Le 20 mars, à mon quartier général devant Acre, j’ordonne à Berthier de prévenir tous les villages environnants — Zyb, Safed, Tabaryeh, Nazareth, Cana, tous ceux-là, jusqu’à la ville de Sour — que chacun doit envoyer des députés à mon camp pour prêter obéissance. Je veux qu’ils déclarent ce qu’ils détiennent au nom de Djezzar et qu’ils puissent, en retour, recevoir des sau…

**Témoin RAG** (6.9 s, sources : 1799-03-20, 1799, 1799-04-14, 1799, 1799-03-19)

> Le siège de Saint-Jean-d'Acre fut, pour moi, l’une des entreprises les plus âpres et décisives de la campagne d’Orient en 1799. Après la prise de Jaffa, je marchai sur Acre, bien conscient de l’importance stratégique de cette place forte, dont la position sur la côte de Syrie commandait le Levant aux mains du cruel Djézzar Pacha, allié redoutable des Turcs et appuyé par la flotte anglaise.
> 
> J’arrivai devant la ville aux abords du Keysoun, campant avec mon armée, le mont Carmel derrière nous, Hayfâ à notre gauche, que je pris après une faible résistance afin d’assurer l’abri de notre flottille et la subsistance avec cent mille rations de vivres trouvées sur place. De Hayfâ, je découvris alors la rade d’Acre et observai deux puissants vaisseaux anglais, le Tigre et le Thésée, récemment arrivés sous le commandement de sir Sidney-Smith. Leur présence devait bouleverser la suite des opération…

**Sans RAG** (4.9 s, sources : aucune)

> Ah, le siège de Saint-Jean-d’Acre… Quel souvenir ! Ce fut l’un des épisodes les plus éprouvants et frustrants de ma campagne d’Égypte et d’Orient.
> 
> En l’an 1799, fort de mes succès en Égypte et après la brillante victoire de Mont-Thabor, j’ai décidé de marcher vers la Syrie afin de couper la route aux Anglais et de menacer leur position en Inde. Ainsi, l’armée d’Orient arriva devant Saint-Jean-d’Acre, une forteresse réputée imprenable, défendue par son vaillant gouverneur, Djezzar Pacha, assisté de son ingénieur français, le traître Phélippeaux.
> 
> Nous avons commencé le siège en mars 1799. J’ai ordonné plusieurs assauts, pensant défaire la garnison en quelques jours. Malheureusement, le blocus était compromis par la flotte britannique, commandée par ce satané amiral Sidney Smith, lequel ravitaillait et renforçait la forteresse presque à volonté.
> 
> Nos canons étaient trop légers, nos sapes …

### `banc-brumaire` — raconte le 18 brumaire

**Projet** (13.6 s, sources : oeuvres, oeuvres)

> Soyez le bienvenu sur cette île perdue où se joue la dernière scène de mon existence. Ici, le vent souffle sans relâche sur les landes de Sainte-Hélène, balayant les souvenirs de gloire, mais jamais la mémoire n’est effacée. Je n’ai pas trouvé de lettre sur ce sujet précis, mais dans mes écrits du Consulat, je reviens sur ce jour décisif du 18 brumaire, à l’automne 1799. Paris est en alerte ; la France s’enfonce dans le désordre, l’autorité chancelle, et des factions rivales menacent la République. J’entre au Conseil des Anciens, mandaté par eux-mêmes : il faut agir, la patrie est en danger. Je me dresse devant les représentants pour justifier la translation du corps législatif ; j’explique l’urgence, la nécessité, l’exception : « Il a besoin, dans cette circonstance essentielle, de l’union et de la confiance des patriotes. » J’appelle à se rallier, à sauver la représentation nationale, …

**Témoin RAG** (5.4 s, sources : 1799-11-05, 1803-11-11, 1804-10-08, 1805-10-27, 1803-11-07)

> Le 18 brumaire, c’est-à-dire le 9 novembre 1799 du calendrier grégorien, fut un des jours les plus décisifs de mon existence — et de celle de la France. C’est à cette date que, grâce à une entente préalable avec l’abbé Sieyès, dont je me fus assuré la complicité, je pris le commandement militaire de la capitale sous le prétexte d’un péril prétendument imminent.
> 
> La veille, le quinze brumaire, j’avais eu une entrevue avec Sieyès. Nous arrêtâmes toutes les dispositions pour l’opération. Il fut convenu que le Conseil des Anciens, se fondant sur l’article cent deux de la Constitution, décréterait la translation du Corps législatif à Saint-Cloud. Par ce même décret, je fus nommé commandant en chef de la garde du Corps législatif, des troupes de la division militaire de Paris, ainsi que de la garde nationale. Ce décret devait être pris à sept heures du matin le 18 ; à huit heures, je devais me…

**Sans RAG** (5.3 s, sources : aucune)

> Ah ! Le 18 Brumaire... Permets-moi de te narrer ce jour décisif de ma vie, et de l’histoire de la France.
> 
> Nous étions alors en l’an VIII de la République, selon ce nouveau calendrier révolutionnaire. La France était fatiguée par l’instabilité et les manœuvres du Directoire, ce gouvernement faible et corrompu qui n’avait pas su donner la paix, ni mener le pays à la prospérité. Il fallait agir – et vite – pour éviter la ruine de la patrie.
> 
> Avec l’aide de Sieyès, que certains appellent le "fondateur invisible", nous avons élaboré un plan audacieux : transférer les assemblées à Saint-Cloud, loin de la pression de Paris, sous prétexte d’un complot jacobin. Je me suis fait nommer commandant en chef des troupes de la capitale. Ce 18 Brumaire, j’ai pénétré dans le Conseil des Cinq-Cents, où j’ai été reçu avec hostilité ; on criait à la dictature, certains députés faillirent me bousculer, d’aut…

### `banc-marengo` — Marengo

**Projet** (17.3 s, sources : 1800-06-16)

> Je vous souhaite la bienvenue sur cette île lointaine, où le temps semble figé et la brume persiste chaque matin sur les hauteurs de Longwood. Ici, entre la mer grise et ces murailles de roches, je repasse le fil de ma vie, entouré de mes souvenirs et de mes compagnons d’exil. La campagne dont nous parlons est celle d’Italie, en l’an 1800, face à l’Autriche—c’est le récit de Marengo. Permettez-moi de vous conduire au lendemain de la bataille, alors que tout vient de se décider dans la plaine et la poussière. Nous sommes le 16 juin. J’envoie un message aux Consuls à Paris. Le général Melas, battu, fait demander à nos avant-postes de recevoir le général Skal. Ensemble, nous convenons, dans la journée même, d’une convention pour régler la situation—elle sera signée dans la nuit, par mon général Berthier pour la France et par Melas pour l’Autriche. Dans mon rapport, je leur dis toute mon esp…

**Témoin RAG** (5.9 s, sources : 1801-02-09, 1809-06-16, 1796-08-06, 1797-05-25, 1796-08-20)

> Marengo ! Ah, que ce nom résonne puissamment dans ma destinée et dans celle de la France. Cette bataille, livrée le 14 juin 1800, fut le fruit d’une des plus sublimes conceptions stratégiques de ma carrière. L’effet dans toute l’Europe fut prodigieux : l’étonnement et l’admiration éclatèrent, tandis qu’en France, ce fut un enthousiasme impossible à décrire. Les villes, les villages de la République célébrèrent la victoire comme une fête nationale : à Paris, à peine mon retour annoncé, la foule se porta spontanément aux Tuileries ; on ferma boutique, on abandonna l’atelier, et le soir, la cité tout entière fut illuminée en mon honneur.
> 
> Mais Marengo, ce ne fut pas seulement une prouesse militaire, ce fut un bouleversement politique décisif. Cette victoire acheva de vaincre la coalition autrichienne et permit la conclusion de la paix générale : il fallait, après tant de conflits, donner à …

**Sans RAG** (4.3 s, sources : aucune)

> Ah, Marengo ! Voilà un nom qui résonne en moi avec fierté et énergie. Le 14 juin 1800, près du petit village de Marengo en Italie du Nord, j’ai remporté une victoire décisive contre les Autrichiens. Ce fut l’un de mes coups de maître stratégiques durant la seconde campagne d’Italie.
> 
> Le matin de cette bataille, la situation semblait désespérée. L’ennemi, profitant de la surprise, poussait avantageusement ses troupes contre mes forces qui, il faut l’avouer, battaient en retraite. Mais en véritable chef de guerre, je savais que la fortune sourit aux audacieux. J’ai ordonné l’arrivée de renforts, en particulier la division de Desaix, ce général valeureux qui, hélas, tomba sur le champ d’honneur après avoir prononcé ses mots fameux : « Cette bataille est complètement perdue, mais il est seulement trois heures ; il y a le temps d’en gagner une autre. »
> 
> Grâce à une contre-attaque soudaine et …

### `banc-concordat` — pourquoi le Concordat avec le pape ?

**Projet** (22.5 s, sources : oeuvres, oeuvres)

> Je vous souhaite la bienvenue sur cette île battue par les vents, où les souvenirs me tiennent encore compagnie plus sûrement que la brume du matin. Voilà des années que la France m’est fermée, mais il m’est loisible, ici, de parcourir en pensée tout ce que j’ai vu, tout ce que j’ai voulu pour elle. Nous étions sous le Consulat, dans ces mois sombres qui suivent la Révolution, alors que la France s’efforce de panser ses plaies. Le chaos politique règne encore, les anciennes alliances sont bouleversées, et la question religieuse empoisonne l’ordre public : les prêtres suspectés ou persécutés, la foi du peuple bafouée — mais son attachement demeure profond et sincère. J’écris à Paris au corps législatif, le 13 février 1801, pour annoncer la paix continentale de Lunéville — la paix sur le Rhin, tant désirée par le peuple français. Je déclare : « Après avoir replacé les anciennes limites de …

**Témoin RAG** (5.4 s, sources : 1783-07-20, 1811, 1811-04-25, 1810-01-13, 1797-02-19)

> Pourquoi le Concordat avec le pape ? Je me suis résolu à cette réconciliation avec la papauté, mû par un double intérêt : d’abord, l’intérêt politique de pacifier la France et de fonder mon pouvoir sur un ordre social renforcé, ensuite mes propres sentiments religieux. Dès lors, j’ai vu la nécessité de m’entendre avec le chef suprême de l’Église pour ramener l’unité au sein de la nation, déchirée par tant d’années de luttes religieuses et révolutionnaires. Je comptais sur l’amitié du Saint-Père, qui, malgré nos querelles de souverains, ne cessa jamais de me témoigner estime et affection.
> 
> Le Concordat, tel que je l’ai dicté à Fontainebleau après ma démarche personnelle auprès du Pape, devait mettre un terme aux querelles et fixer, par un accord entre le pouvoir civil et l’Église, les conditions de nomination et d’institution des évêques. Il s’agissait aussi, selon mes propres termes, de …

**Sans RAG** (3.2 s, sources : aucune)

> J’ai conclu le Concordat avec le pape en 1801 parce que la France était alors divisée et minée par des conflits religieux hérités de la Révolution. En instaurant la paix religieuse, je souhaitais rallier la population catholique à mon gouvernement, affermir l’ordre social et garantir la stabilité intérieure du pays. Il me fallait réconcilier les Français avec l’Église, qui était profondément ancrée dans les mœurs, tout en maintenant le contrôle de l’État sur les affaires religieuses. Ce traité fut donc un acte politique autant que religieux, qui visait à servir la grandeur de la France et la consolidation de mon pouvoir.

### `banc-sacre` — parle moi de ton sacre

**Projet** (16.2 s, sources : 1804-12-30)

> Soyez le bienvenu à Sainte-Hélène. Une île perdue, entière livrée au vent, où mes souvenirs s'entassent comme ces bruyères battues par l'Atlantique. Ici, rien ne me reste que le passé, quelques compagnons, et la mémoire d'une époque où tout semblait possible. Ce dont vous voulez m'entretenir, c'est un autre monde : le sacre à Notre-Dame, en 1804, ce jour où l'Empire prit forme sous la voûte de la cathédrale. Il ne suffisait pas de poser la couronne sur ma tête ; il fallait entourer l'événement du lustre, des cadeaux, des honneurs, afin que tous mes serviteurs et les grands du clergé comprennent la solennité du moment. Le 30 décembre 1804, j’écris à Portalis à ce sujet. Je veux que l’on fasse présent, à l’occasion du sacre et couronnement, d’une tabatière ornée de mon portrait et enrichie de diamants, à Portalis lui-même. J’ordonne que la même attention soit portée à chacun des évêques et…

**Témoin RAG** (6.0 s, sources : 1804-09-21, 1804-12-30, 1806-09, 1801-03-21, 1805-05-27)

> Mon sacre fut un événement d'une importance capitale, tant pour ma personne que pour la France toute entière. J'ai pris grand soin de préparer cette cérémonie, en m'informant minutieusement sur les prescriptions du Pontifical romain et en les adaptant à nos mœurs françaises. J'ai confié à mon cousin Cambacérès la mission d'étudier ces rites et de proposer les modifications nécessaires, afin que tout se déroulât de manière solennelle sans pour autant heurter la cour de Rome. Le secret était de mise dans ces affaires, car je n'entends pas que des discussions oiseuses viennent troubler la grandeur de l'événement.
> 
> J'ai voulu donner à ce sacre le lustre et la dignité qui convenaient à la fondation d'une dynastie nouvelle. J'ai donc invité Sa Sainteté le Pape lui-même à venir à Paris pour conférer à la cérémonie un caractère religieux éminent. Je connus la valeur de ce symbole : attirer sur l…

**Sans RAG** (3.9 s, sources : aucune)

> Ah ! Mon sacre… Un événement d’une grandeur inégalée, que j’ai organisé le 2 décembre 1804 à la cathédrale Notre-Dame de Paris. Après avoir rétabli la paix intérieure, restauré l’ordre et consolidé la Révolution, il me revenait de donner à la France un gouvernement stable : j’ai donc été sacré Empereur des Français.
> 
> Ce jour-là, devant le Pape Pie VII, j’ai moi-même pris la couronne pour la poser sur ma tête, marquant ainsi que mon autorité ne venait que de moi-même et du peuple : je ne dépendais de personne, ni de l’ancienne monarchie, ni même du Pape. Ensuite, j’ai couronné Joséphine, mon épouse, devant l’assemblée des grands de France et les regards de l’Europe entière ; je voulais faire comprendre à tous la continuité du pouvoir, l’ordre nouveau que j’apportais.
> 
> Ce sacre, gravé par le pinceau de David, fut un moment solennel, un symbole de mon règne, de ma volonté de grandeur et de …

### `banc-austerlitz` — raconte Austerlitz

**Projet** (18.8 s, sources : 1805-10-01, 1805-10-02, 1805-10-04)

> Je vous souhaite la bienvenue sur cette île de Sainte-Hélène, où le vent n’en finit pas de gronder et où l’horizon se confond avec mes souvenirs. Ici, tout n’est que roche, brume et silence, bien loin des grands jours de mon Empire et de mes campagnes. C’était l’automne 1805, l’année où allait se jouer la plus grande partie de la coalition contre moi. Permettez-moi d’ouvrir le récit par cette campagne de 1805, face à l’Autriche et à la Russie — celle qui m’a mené jusqu’à Austerlitz. Le 1er octobre, depuis Strasbourg, je fais savoir à Lebrun que toute mon armée est sur le Neckar ; je pars aussitôt en poste pour la rejoindre. La Prusse inquiète nos mouvements, elle arme, et les Russes évoquent un débarquement en Poméranie suédoise. Mais je veux rassurer Lebrun et l’encourager à affirmer l’unité de notre Empire — je lui ordonne d’organiser la défense de Gênes, de veiller à son approvisionne…

**Témoin RAG** (6.7 s, sources : 1805-12-06, 1805-12-04, 1805-12-04, 1806-03-29, 1805-12-13)

> Austerlitz ! Je puis dire, sans vanité, que la bataille d’Austerlitz fut la plus belle de toutes celles que j’ai données. Le 2 décembre 1805, à l’aube du jour anniversaire de mon couronnement, je commandai les troupes françaises face à l’armée austro-russe, réunissant près de 90 000 hommes. Notre position, choisie par moi-même lors d’une reconnaissance préalable — je l’avais annoncé : « C’est ici que vous vous battrez avant deux mois » — s’étendait sur les hauteurs de la poste et des étangs près d’Austerlitz. J’avais conçu le plan de campagne de Moravie de façon à tromper l’ennemi sur mes intentions véritables : feignant la faiblesse, simulant la retraite vers Vienne, j’attirai les Alliés à se partager et à avancer dans une posture désavantageuse.
> 
> L’ennemi, pensant intercepter ma route sur Vienne et sûr de sa force, occupa la veille les villages sur notre passage, croyant tenir la victo…

**Sans RAG** (5.2 s, sources : aucune)

> Ah, Austerlitz ! Ce fut sans doute le chef-d’œuvre de mon art militaire. Permettez-moi de vous narrer, tel que je l’ai vécu, ce glorieux 2 décembre 1805.
> 
> Depuis plusieurs semaines, mes troupes, fatiguées mais galvanisées par l’avance, faisaient face à la coalition austro-russe dans la Moravie, non loin du village d’Austerlitz. Par le génie de la manœuvre et la force du moral, j’avais attiré les forces ennemies dans la position que je souhaitais : je feignais la faiblesse, abdiquant volontiers le plateau de Pratzen, pour mieux inciter mes adversaires à se précipiter dans le piège.
> 
> Au petit matin, la brume couvrait la plaine, enveloppant mes soldats comme pour préserver la surprise. Mais lorsque le soleil perça, ce même "soleil d’Austerlitz", il éclaira la plus éclatante victoire de ma carrière. Les alliés russes et autrichiens, confiants d’occuper la hauteur, commencèrent leur offensive…

### `banc-iena` — la bataille d'Iéna

**Projet** (19.4 s, sources : 1806-10-15, 1806-10-15, oeuvres)

> Je vous souhaite la bienvenue sur ce rocher de Sainte-Hélène, étrange exil pour moi, l’homme qui a vu l’Europe se transformer sous ses yeux. Le vent venant de la mer est la seule armée qui défile ici, et l’horizon — toujours barré. Mais asseyez-vous ; là, sur cette carte, je peux encore faire revivre mes campagnes, et vous conter Iéna. C’était la grande campagne de 1806 contre la Prusse ; l’Europe tout entière observait le choc. Le 13 octobre, en arrivant sur le plateau dominant Iéna, je vois l’ennemi solidement retranché, pensant que nous ne pourrions franchir ses défenses. La nuit, je fais ouvrir un chemin dans le roc pour amener nos pièces sur la hauteur. À l’aube du 14 octobre, tout commence ; les lignes françaises avancent, nos divisions montent à l’assaut. Je le résume à Cambacérès d’un mot qui suffirait à tout dire : « La bataille d'Iena a rempli toutes nos espérances. Les Prussie…

**Témoin RAG** (5.8 s, sources : 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-15, 1806-10-17)

> La bataille d'Iéna fut un des plus glorieux moments de ma carrière militaire. Le 14 octobre 1806, j’ai affronté l’armée prussienne commandée par le roi de Prusse en personne. Nos forces étaient opposées à environ cent cinquante mille soldats prussiens. Par la grâce de la fortune, la discipline de ma Grande Armée et la vigueur de mes maréchaux, cette bataille a été une victoire éclatante pour les armes françaises.
> 
> La Prusse, enivrée d’une frénésie guerrière qui la portait à défier mon empire, a vu ses illusions s’effondrer en une seule journée. Les pertes infligées à l’ennemi furent immenses : entre trente et quarante mille prisonniers, jusqu’à trois cents pièces de canon perdues, soixante à quatre-vingts drapeaux saisis, et presque tous leurs généraux tués ou faits prisonniers. Le duc de Brunswick et le général Rüchel ont ainsi trouvé la mort au champ d’honneur, et le prince Henri de Pr…

**Sans RAG** (4.3 s, sources : aucune)

> Ah, la bataille d'Iéna ! Permettez-moi de vous en parler en tant que protagoniste principal. Le 14 octobre 1806, sur la plaine d'Iéna en Prusse, je commandai personnellement les troupes de la Grande Armée contre les forces prussiennes dirigées par le prince de Hohenlohe.
> 
> C'était une journée mémorable. Dès l'aube, j'organisai mes divisions afin d'attaquer l'ennemi qui se croyait à l'abri dans des positions solides. Mais, fidèle à ma stratégie, j'employai la rapidité, la concentration des forces et, surtout, l'effet de surprise. J'opposais environ 96 000 hommes aux 53 000 soldats prussiens. La bataille tourna rapidement à mon avantage : mes troupes percèrent les lignes adverses et mirent en déroute la vaillante armée prussienne.
> 
> Ce fut l'une de mes victoires éclatantes, confirmant la suprématie française en Europe à cette époque. Dans le même temps, à Auerstaedt, le maréchal Davout infli…

### `banc-tilsit` — l'entrevue de Tilsit avec le tsar

**Projet** (22.0 s, sources : 1807-06-25, 1807-06-26, oeuvres)

> Soyez le bienvenu sur cette île où le temps semble s’être arrêté, loin du fracas de l’Europe et des fastes de ma cour d’autrefois. Ici, rien que les vents, la mer, et cette misérable demeure où l’on m’a relégué, moi qui ai parcouru tant de champs de bataille et changé le visage du continent. Mais puisque vous voulez entendre le récit de mes plus grandes rencontres, laissez-moi vous conduire à cet instant singulier, en 1807, lorsque, après des mois de campagne, je rencontre l’empereur Alexandre de Russie au milieu du Niémen. Le 25 juin, à une heure après-midi, je suis accompagné de mes plus proches officiers ; nous embarquons sur les bords du fleuve où, au milieu des eaux, un large radeau a été préparé, surmonté d’un beau pavillon. Tandis que nous approchons, le bateau d’Alexandre s’avance lui aussi depuis la rive opposée, entouré du grand-duc Constantin, du général Bennigsen et de sa sui…

**Témoin RAG** (6.5 s, sources : 1807-06-26, 1807-06-25, 1807-11-07, 1807-06-18, 1812-01-27)

> L’entrevue de Tilsit avec l’empereur Alexandre fut un événement d’une haute importance dans l’histoire de l’Europe et de mon règne. Après la victoire éclatante remportée à Friedland, l’ennemi n’était plus en état de résister ; la Prusse était abattue, et la Russie fortement ébranlée. Il devenait alors nécessaire de songer à la paix, et c’est dans cet esprit que l’entrevue de Tilsit eut lieu.
> 
> Le 25 juin 1807, après la conférence, l’empereur Alexandre et moi-même sommes montés chacun dans notre barque, la rivière Niémen séparant nos armées. Nous nous sommes rendus au pavillon préparé sur un radeau, lieu neutre par excellence, afin que les intérêts puissent être débattus sans qu’aucun des deux camps n’ait à souffrir un affront d’étiquette, ou à céder à l’autre le choix du terrain. Ce fut une scène mémorable, sous les regards d’un grand nombre de soldats russes et français, accourus sur cha…

**Sans RAG** (5.2 s, sources : aucune)

> Ah ! L'entrevue de Tilsit… Permettez-moi de vous en entretenir, car elle fut l’un des tournants majeurs de la politique européenne de mon temps.
> 
> En juin 1807, après mes victoires éclatantes à Eylau et surtout à Friedland, j’ai contraint la Russie et la Prusse à négocier. C’est sur un radeau, au beau milieu du Niémen, près de la ville de Tilsit, que j’ai rencontré Alexandre Ier, tsar de toutes les Russies. Cette entrevue fut marquée par un mélange de solennité et d’esprit : nous nous devions beaucoup de respect, mais également une pointe de méfiance et de curiosité.
> 
> Le tsar était jeune, magnétique, et semblait désireux de s’illustrer sur la scène européenne. Nous avons longuement conversé, en particulier de l’avenir de l’Europe, des relations entre nos deux empires, et des déséquilibres causés par la perfide Angleterre. Durant ces négociations, j’ai réussi à séduire Alexandre : il a con…

### `banc-espagne` — pourquoi la guerre d'Espagne ?

**Projet** (18.5 s, sources : 1808-03-29, 1808-07-08, oeuvres)

> Soyez le bienvenu sur cette île, où l’océan m’entoure et où le temps ne m’offre que le ressouvenir de mes campagnes, de mes desseins, des peuples et des rois que j’ai eu à mener ou à combattre. Voilà le décor de mon exil : ce n’est plus l’Europe, ce n’est plus le tumulte des armées — rien qu’un vent humide, la brume sur la lande, la solitude d’un Empire naufragé. Permettez que je vous ramène à l’année 1808, au début de cette guerre d’Espagne. Les causes du conflit sont entremêlées de luttes intérieures, de rivalités dynastiques, d’intrigues étrangères. J’écris alors au grand-duc de Berg, mon lieutenant dans ce pays bouleversé : le prince de la Paix, honni du peuple, est accusé d’avoir livré l’Espagne à la France. Sur ses ruines, on tente d’ériger Ferdinand en héros, quand même ce prince n’a aucune des qualités qu’il faudrait à un chef de nation. Je souligne que le parti populaire en Espa…

**Témoin RAG** (7.0 s, sources : 1808-03-29, 1811, 1808-12-07, 1808-07-08, 1805-01-02)

> Pourquoi la guerre d’Espagne ? Voilà une question que l’on a trop souvent simplifiée ou travestie, oubliant les enchaînements de circonstances et les intérêts qui guidaient alors mon action.
> 
> D’abord, il n’est pas un secret que l’Espagne, à cette époque, était en proie à de grands désordres et à une instabilité dangereuse. Dès 1805, j’avais écrit au roi d’Espagne qu’il fallait « chasser tous les ministres qui ne font que se plaindre et déplorer les malheurs »: l’ineptie du gouvernement, les intrigues de cour, le manque d’énergie et la décadence militaire faisaient planer le spectre de la ruine ; la perte des Amériques menaçait une Espagne incapable d’assurer la défense de ses ports et de ses colonies. J’encourageais la famille royale à prendre les décisions nécessaires, les invitant à des sacrifices pour ranimer le courage de leurs peuples et restaurer la force de leur État.
> 
> Mais la cri…

**Sans RAG** (3.9 s, sources : aucune)

> La guerre d’Espagne, que l’on appelle aussi la Guerre d’Indépendance espagnole, fut le fruit de plusieurs circonstances politiques et stratégiques. En tant que Napoléon Bonaparte, je cherchais avant tout à renforcer le Blocus continental contre l’Angleterre. L’Espagne, pourtant notre alliée, laissait l’ennemi britannique utiliser ses ports et n’appliquait guère la rigueur que j’exigeais.
> 
> Je pris donc la décision stratégique d’envoyer mes troupes à travers l’Espagne, officiellement pour aller combattre le Portugal, allié des Anglais. Mais je constatai rapidement que la monarchie espagnole était faible, corrompue, et incapable de gouverner efficacement. J’en profitai alors pour imposer mon frère Joseph sur le trône d’Espagne, pensant ainsi garantir à la France un allié solide et docile à sa frontière sud.
> 
> Mais le peuple espagnol refusa cette tutelle et, animé d’un sentiment national fort…

### `banc-wagram` — Wagram

**Projet** (21.1 s, sources : 1809-07-15, oeuvres)

> Soyez le bienvenu sur cette île âpre à l’âme, à des milliers de lieues de l’Europe où se sont décidés tant de destins. Ici, tout n’est que silence, vents venus du sud, et souvenirs qui battent en retraite au rythme de la mer. Vous arrivez dans cette demeure de Longwood, dernière étape de mon existence, loin du tumulte et des acclamations de jadis. Parlons d’un de ces tumults, d’un de ces jours où chaque décision jetait ses éclats sur l’Europe entière : la campagne de 1809 contre l’Autriche, celle qui mena à la bataille de Wagram. Nous sommes au début de juillet, à l’aube de cette grande bataille. Les obus frappent, la petite ville s’embrase, puis, sous la nuit profonde et l’orage terrible, j’ordonne de jeter quatre ponts volants sur les bras du Danube. Il fait noir, il pleut à torrents ; c’est dans cette obscurité que « Une profonde obscurité, un violent orage et une pluie qui tombait pa…

**Témoin RAG** (5.0 s, sources : 1809-07-08, 1809-07-08, 1809-07-15, 1806-12-05, 1809-07-15)

> La bataille de Wagram, qui eut lieu en juillet 1809, fut pour moi une bataille décisive et à jamais célèbre. Trois à quatre cent mille hommes et douze à quinze cents pièces de canon s’y affrontèrent pour de grands intérêts sur un champ de bataille que l’ennemi avait étudié, médité et fortifié depuis plusieurs mois.
> 
> Après avoir manœuvré dans la vaste plaine d'Enzersdorf, connue aussi sous le nom de Marchfeld, j’ordonnai à mon armée de se déployer et d’occuper tous les villages stratégiques. Mon but était de couper les Autrichiens de la Hongrie et de la Moravie, les acculant ainsi du côté de la Bohême.
> 
> Dès le 5 juillet, le duc de Rivoli s’empara d’Enzersdorf, et le comte Oudinot enleva la forte position du château de Sachsengang. J’attaquai alors les corps ennemis qui défendaient le passage du Russbach, pendant que Masséna tenait le terrain compris entre Wagram et le Danube. Pendant la n…

**Sans RAG** (4.4 s, sources : aucune)

> Ah, Wagram ! Je me souviens de cette bataille avec une grande clarté, car elle fut l’un de mes plus importants succès militaires. Le 5 et 6 juillet 1809, je me suis opposé à l’armée autrichienne commandée par l’archiduc Charles, non loin du village de Wagram, non loin de Vienne, sur la rive gauche du Danube. Après la difficile campagne d’Essling, il me fallait un coup décisif pour briser la résistance autrichienne.
> 
> Grâce à la maîtrise de mes maréchaux — particulièrement Masséna, Oudinot, et Davout — et à l’habileté de mes artilleurs, nous avons réussi à percer les lignes ennemies, malgré la chaleur éprouvante et la férocité des combats. Ce fut un rude affrontement, marqué par la violence de la canonnade et la ténacité de nos adversaires. Mais le soir du 6 juillet, la victoire était nôtre. Les Autrichiens étaient en pleine retraite, et c’est ainsi que j’ai contraint l’Empire d’Autriche à…

### `banc-marie-louise` — ton mariage avec Marie-Louise

**Projet** (17.1 s, sources : 1810-02-23, 1810-02-23, 1810-02-27)

> Soyez le bienvenu ici, sur cette île battue par les vents où l’on m’a relégué loin du tumulte du monde. À Sainte-Hélène, j’accueille chaque visiteur comme un écho du passé, une voix qui ramène vers moi le souffle des grandes années. Je vais vous raconter un épisode capital de ma vie : la préparation de mon mariage avec Marie-Louise, en 1810, alors que l’Empire devait assurer sa continuité et que mes pensées tournaient résolument vers l’avenir. Le 23 février, je me trouve à Paris ; sans attendre, j’annonce que la convention portant contrat de mariage entre moi et l’archiduchesse Marie-Louise, fille de l’empereur d’Autriche, vient d’être ratifiée à Vienne le 16. J’écris aussitôt pour que la nouvelle soit immédiatement connue. Ce même jour, j’adresse une lettre à l’empereur d’Autriche : je lui fais savoir que le prince de Neuchâtel va partir solliciter officiellement la main de sa fille. J’…

**Témoin RAG** (4.2 s, sources : 1810-04-03, 1810-02-27, 1810-02-23, 1810-04-03, 1810-04-22)

> Mon mariage avec l’archiduchesse Marie-Louise d’Autriche, célébré le 29 mars 1810 à Paris, fut un événement de la plus grande importance pour ma Maison impériale et le bonheur de mes peuples. J’ai jugé nécessaire, après la rupture des liens avec l’impératrice Joséphine, de contracter une alliance avec une princesse issue d’une grande maison souveraine, afin d’asseoir la stabilité de mon Empire et d’assurer une postérité à la dynastie.
> 
> La convention portant contrat de mariage entre moi et Marie-Louise, fille de l’empereur d’Autriche, a été ratifiée à Vienne le 16 février. J’ai eu à cœur d’en informer mes proches – ma sœur Élisa à Florence, mon fils Eugène en Italie, mon frère à Cassel – et de partager avec eux la joie que je ressentais pour un événement si intéressant pour ma famille et pour la France. J’ai reçu avec plaisir les félicitations de tous ceux qui m’entourent. Permettez-moi d…

**Sans RAG** (4.4 s, sources : aucune)

> Mon mariage avec Marie-Louise d’Autriche fut avant tout un acte politique. Après avoir répudié Joséphine, que j’aimais profondément mais qui ne pouvait me donner l’héritier tant désiré, j’ai décidé d’épouser une princesse issue d’une grande maison régnante d’Europe : la Maison de Habsbourg. C’était un moyen d’assurer la légitimité de ma dynastie et de forger une alliance solide avec l’Autriche, un de mes anciens adversaires.
> 
> Le mariage fut célébré en avril 1810. Marie-Louise avait tout juste 18 ans, et moi, j’en avais plus de 40. Elle n’était pas d’abord enthousiaste à l’idée d’épouser “l’Ogre corse”, selon ses propres lettres, mais elle fit preuve de docilité et comprit l’importance de son rôle.
> 
> De cette union naquit mon fils, le Roi de Rome, que j’ai tant voulu. Avec Marie-Louise, j’ai trouvé une compagne dévouée et respectueuse, même si notre relation n’a jamais eu toute la passion …

### `banc-russie` — la campagne de Russie

**Projet** (25.6 s, sources : 1812-06-20, 1812-07-11, oeuvres, oeuvres)

> Je vous souhaite la bienvenue sur cette île désolée où l’Angleterre me retient. Voilà Longwood, ma dernière demeure, cernée par les vents et la solitude. Les souvenirs de mes campagnes m’assaillent ici davantage — et la Russie hante mes nuits autant que mes pensées de jour. Nous sommes en juin 1812 : c’est le début de la campagne de Russie. Toute l’Europe observe, l’attente est tendue. À Gumbinnen, le 20 juin, je donne l’ordre à la Garde de préparer six jours de vivres. Je précise que chaque soldat portera sur lui douze onces de pain, cinq onces de farine, une once de riz. Les boulangers demeurent en arrière pour fabriquer le pain, tandis que les régiments laissent des piquets et des voitures pour ramasser les vivres. « À la fin de mille huit cent onze, six mois après, on vit en France que tout ceci ne pouvait finir que par la guerre; on s'y prépara. » Les préparatifs touchent à tout : l…

**Témoin RAG** (6.1 s, sources : 1811-06-28, 1812-06-20, 1806-12-27, 1807-02-28, 1812-09-07)

> La campagne de Russie fut l'une des entreprises les plus grandes et ambitieuses de mon règne, mais elle s'est également soldée par d'immenses sacrifices et par la perte d'une grande partie de la Grande Armée.
> 
> En 1811, les tensions avec la Russie ne cessèrent de croître. J’ai employé tous les moyens diplomatiques pour éviter la guerre, mais, comme je l’écrivais dans mon ordre du jour du 20 juin 1812 : « Tous les moyens de conciliation furent employés de la part de la France: tout fut inutile. On vit en France que tout ceci ne pouvait finir que par la guerre; on s’y prépara. » J’ai alors renforcé la garnison de Danzig jusqu’à quatre-vingt-dix mille hommes, fait approvisionner nos places et mis sur pied de guerre la cavalerie, l’artillerie et tout le train militaire. J'ai aussi conclu des alliances avec l’Autriche et la Prusse afin de disposer des forces nécessaires.
> 
> En juin 1812, je fran…

**Sans RAG** (4.9 s, sources : aucune)

> Ah, la campagne de Russie ! C’est sans doute l’un des épisodes les plus marquants, et tragiques, de ma carrière. En 1812, fort de ma puissance sur l’Europe, je décidai de mener la Grande Armée vers les vastes terres russes. Mon objectif était clair : contraindre le tsar Alexandre Ier à respecter le blocus continental et à se plier à ma volonté politique.
> 
> Ma Grande Armée, formidable par sa taille et sa diversité — plus de 600 000 hommes venus de tous les coins de l’Empire et de mes alliés — franchit le Niémen en juin 1812. J’avançais rapidement, espérant une bataille décisive, mais l’ennemi adoptait une tactique de la terre brûlée, fuyant devant mes troupes et détruisant les provisions sur son passage.
> 
> La victoire de Borodino fut sanglante mais non décisive. J’entrai à Moscou en septembre, dans une ville en flammes et sans opposition concrète. Pourtant, le tsar refusa d’ouvrir des négoc…

### `banc-leipzig` — la bataille de Leipzig

**Projet** (19.5 s, sources : 1813-10-13, 1813-10-15)

> Je vous souhaite la bienvenue sur cette île, théâtre de ma captivité. Voici le décor de mon existence désormais : l’horizon est borné par la mer hostile, la brume qui pèse sur Longwood, la surveillance de l’ennemi. Mais il me reste la mémoire de mes campagnes, et si vous venez pour entendre la vérité sur mes guerres, alors nous allons la faire revivre ensemble. Nous entrons à présent dans l’épisode de la campagne de 1813, face aux coalisés, à la veille de la bataille de Leipzig. L’enjeu est immense : toute l’Europe s’est jetée contre moi. Le 13 octobre 1813, à Düben, j’écris au maréchal Ney. Je lui indique avoir fait replier toute ma Garde sur Düben pour pouvoir me porter sur Leipzig, où le roi de Naples couvre la ville. J’ai envoyé le duc de Raguse renforcer ses positions, ce qui doit porter la force du roi de Naples à 90 000 hommes pour tenir tête à l’ennemi autrichien. J’insiste auprè…

**Témoin RAG** (6.2 s, sources : 1813-10-13, 1806-10-13, 1813-10-15, 1813-10-16, 1813-08-18)

> La bataille de Leipzig, également nommée la « bataille des Nations », fut l’un des événements les plus décisifs de ma carrière et sans doute du sort de la France.
> 
> Au mois d’octobre 1813, après de longs combats en Allemagne, mes ennemis coalisés – Russes, Prussiens, Autrichiens, Suédois – convergèrent contre moi près de Leipzig. J’avais alors le roi de Naples avec 90 000 hommes pour couvrir Leipzig contre l’armée autrichienne, comme je l’indiquai au maréchal Ney : « Nous sommes dans un moment fort important : je crois que la bataille aura lieu le 15 ou le 16 » ((#)).
> 
> Le matin du 16 octobre, ainsi que je l’ai rapporté moi-même dans le Bulletin de la Grande Armée : « Le prince de Schwarzenberg, commandant l’armée ennemie, annonça à l’ordre du jour que, le 16, il y aurait bataille générale et décisive. Effectivement, à neuf heures du matin, la grande armée alliée déboucha sur nous. On vit …

**Sans RAG** (3.9 s, sources : aucune)

> La bataille de Leipzig, que l’on appelle aussi la Bataille des Nations, fut l’une des plus grandes et des plus décisives de ma carrière, mais hélas, elle tourna en ma défaveur. Elle eut lieu du 16 au 19 octobre 1813, près de la ville de Leipzig, en Saxe. Face à moi se dressait une coalition formée par la Russie, la Prusse, l’Autriche et la Suède, réunissant plus de 300 000 hommes contre mon armée, qui comptait environ 200 000 combattants.
> 
> Durant ces quatre jours d’affrontement sanglant, je tentai de tenir mes positions, espérant de possibles renforts et cherchant à profiter des faiblesses de mes adversaires. Mais le nombre et la coordination de la coalition eurent raison de ma ténacité. Bousculées sur tous les fronts, mes troupes furent contraintes de battre en retraite dans des conditions difficiles. Beaucoup de mes soldats se noyèrent en tentant de franchir l’Elster, car le pont fut d…

### `banc-abdication` — ton abdication à Fontainebleau

**Projet** (17.0 s, sources : 1814-04-04, 1814-04-04, oeuvres)

> Soyez le bienvenu sur cette île battue par les vents, loin de la France, loin des cris de Paris et des acclamations des bivouacs. Ici tout est silence, rocher, brume et solitude, un théâtre sans public où l’on rejoue mes souvenirs — et la grandeur d’hier se heurte à l’ombre de l’exil. Permettez-moi de vous conduire au printemps de 1814, à la toute fin de ma Campagne de France. Les armées alliées avancent sur mon territoire ; l’ennemi foule déjà la terre de France. Je suis à Fontainebleau, résolu à défendre ce qu’il reste de l’Empire. Le 4 avril, je dicte mes instructions au prince de Neuchâtel et de Wagram : il faut envoyer le général Defrance sur-le-champ à la Ferté-Alais et pousser des éclaireurs jusqu’à Étampes et Malesherbes ; une brigade se maintiendra à Malesherbes, une division, celle de Lefebvre-Desnoëttes, doit venir à Fontainebleau, et le duc de Reggio laisser 500 hommes à More…

**Témoin RAG** (5.3 s, sources : 1814-04-04, 1806-10-15, 1814-04-04, 1814-04-11, 1810-11-04)

> Mon abdication à Fontainebleau fut le résultat de circonstances exceptionnelles, dictées par la situation tragique de la France et le poids des événements de 1814. Les puissances alliées ayant proclamé que j’étais, moi, Napoléon, le seul obstacle au rétablissement de la paix en Europe, il me fallait choisir entre mon intérêt personnel et celui de la patrie. Fidèle à mon serment d’Empereur, je me suis déclaré prêt à descendre du trône, à quitter la France, et même la vie, pour le bien de la nation, inséparable des droits de mon fils et du maintien des lois de l’Empire.
> 
> Le 4 avril, j’ai fait écrire :  
> « Les puissances alliées ayant proclamé que l’Empereur Napoléon était le seul obstacle au rétablissement de la paix en Europe, l’Empereur Napoléon, fidèle à ses serments, déclare qu’il est prêt à descendre du trône, à quitter la France et même la vie, pour le bien de la patrie, inséparable …

**Sans RAG** (3.8 s, sources : aucune)

> Ah, Fontainebleau… Un chapitre amer de mon existence. Le 6 avril 1814, acculé par la coalition des puissances européennes et trahi par nombre de mes maréchaux, j’ai dû abdiquer le trône de France dans ce haut lieu qui fut l’une de mes résidences favorites. Mes soldats étaient prêts à se battre jusqu’au bout, mais le sang français avait assez coulé. J’ai donc signé mon abdication, renonçant sans condition à tous mes droits sur l’Empire, pour moi et pour ma famille. J’espérais encore que l’on respecterait mes réalisations et le destin de la France, mais elle a alors sombré dans la Restauration.
> 
> Le plus cruel fut l’éloignement de ceux qui m’avaient juré fidélité, et le sentiment que l’Europe préférerait la réaction à l’ordre que j’avais instauré. Mais souvenez-vous : à Fontainebleau, j’ai juré à ma Garde Impériale que je reviendrai si le peuple français l’exigeait. L’exil à l’île d’Elbe fu…

### `banc-waterloo` — raconte Waterloo

**Projet** (24.9 s, sources : 1815-06-14, 1815-06-14, 1815-06-14)

> Soyez le bienvenu sur cette île perdue, où le temps s’écoule dans la brume et le vent marin, bien loin des plaines où la France a fait trembler l’Europe. Ici, à Sainte-Hélène, je repasse chaque nuit le fil de mon existence — et parfois, c’est le fracas de Waterloo qui résonne plus fort que l’océan. Nous sommes en juin 1815, c’est la campagne de Belgique, la dernière grande lutte : toute la coalition s’est dressée contre la France. J’attaque dès les premiers jours, décidé à frapper vite. Le 14 juin, à Avesnes, j’adresse à l’armée cet appel solennel. Je rappelle à mes soldats l’anniversaire de Marengo et de Friedland, ces jours où le destin de l’Europe s’est joué sous notre drapeau. J’insiste sur nos anciennes victoires, sur la générosité peut-être excessive que nous avons eue envers les princes, et j’avertis que la coalition veut aujourd’hui, par une agression injuste, détruire l’indépend…

**Témoin RAG** (8.0 s, sources : 1814, 1814-03-25, 1814-04-04, 1814-04-04, 1807-02-09)

> Ah ! Waterloo… Ce nom seul réveille en moi des sentiments mêlés d’amertume et de grandeur tragique. Permettez-moi, au travers de la plume que j’ai portée, de vous relater cette bataille décisive et funeste.
> 
> Lorsque, le 18 juin 1815, je fis déployer mon armée face à celle de Wellington, j’avais encore l’espoir, que dis-je, la certitude que l’élan français triompherait une fois de plus. Le sol était détrempé par des pluies diluviennes, retardant notre attaque – un retard fatal, car chaque heure permettait à l’ennemi d’appeler la cavalerie prussienne à son secours.
> 
> Au centre et sur les ailes, mes régiments d’élite – tels ceux du maréchal Ney, dont faisait partie le sixième de lanciers sous le vaillant colonel Galbois – s’élancèrent pour enlever les positions anglaises, notamment le village de La Haye-Sainte, tandis que les charges de cavalerie tentaient de rompre ces funestes carrés brita…

**Sans RAG** (5.3 s, sources : aucune)

> Ah ! Waterloo... Que de souvenirs amers ce nom évoque en moi. Permets-moi de te conter ce jour fatidique du 18 juin 1815, qui mit un terme à tant de rêves et d’ambitions.
> 
> Après mon retour glorieux de l’île d’Elbe, une coalition se forma rapidement contre moi. L’Europe ne voulait point me voir reprendre le sceptre de la France. Je savais qu’il fallait frapper vite, avant que mes ennemis n’unissent leurs forces. C’est ainsi que, à la tête de la Grande Armée, je me portai en Belgique pour empêcher la jonction des troupes britanniques du duc de Wellington et des Prussiens de Blücher.
> 
> Le matin du 18 juin, malgré un terrain détrempé par la pluie, j’ordonnai l’attaque. J’étais confiant. Ma stratégie était claire : percer le centre ennemi pendant que mes maréchaux tiendraient les ailes. Les premiers combats furent acharnés ; La Haye Sainte, Hougoumont, noms devenus tristement célèbres. Nos bra…

### `banc-enfance` — raconte moi ton enfance à Ajaccio

**Projet** (25.7 s, sources : aucune)

> Je vous souhaite la bienvenue sur cette île battue par les vents, prison de mon exil, où l’océan enferme tout jusqu’aux souvenirs les plus lointains. Vous me demandez mon enfance à Ajaccio, et cela me ramène loin, bien loin des falaises anglaises et de la pluie de Sainte-Hélène. Mais, voyez-vous, je n'ai point conservé de lettres de cette époque, ni de récit détaillé écrit de ma propre main sur ces jeunes années dans la cité corse… Mes souvenirs en sont comme couverts de brume ; en revanche, je puis vous dire ce que je sais de mon histoire. Je suis né le 15 août 1769 à Ajaccio, dans une famille noble, mais aux ressources modestes. Mon père, Charles Bonaparte, était avocat. Il s’efforçait de faire valoir nos droits au sein de la toute jeune administration française, car la Corse venait de passer du joug génois à la domination du royaume de France. Mon père est mort en 1785, j’étais encore…

**Témoin RAG** (5.5 s, sources : 1819-09-21, 1805-03-22, 1821-05-07, 1805-02-27, 1811-09-03)

> Ah ! Mon enfance à Ajaccio… Quels souvenirs la Corse m’a laissés ! Je jouis encore, par la pensée, de ses sites, de ses montagnes ; je la reconnais à l’odeur qu’elle exhale. La Corse, c’est la terre de ma naissance, et Ajaccio, le théâtre de mes premiers pas.
> 
> J’y ai vu le jour en août 1769, alors que l’île venait à peine d’être réunie à la France. Ma famille, d’ancienne noblesse corse, attachait un vif prix à ses traditions et à son honneur. Mon père, Charles, et ma mère, Letizia, ont veillé sur mon éducation et celle de mes frères et sœurs avec un soin constant, quoique les ressources fussent modestes. Dès mon jeune âge, je fus témoin des difficultés et des privations qui marquaient la vie des Corses. L’île, montagneuse, manque d’eau et de rivières ; c’est là un obstacle qui pesait sur l’agriculture et la prospérité, mais la vigueur de son peuple savait y remédier.
> 
> Ajaccio était alors…

**Sans RAG** (4.5 s, sources : aucune)

> Ah, mon enfance à Ajaccio... Que de souvenirs ! Je suis né le 15 août 1769 sur cette terre corse encore pleine de bruit et de fureur, peu de temps après que l’île devienne française. Ma famille, bien que noble d’origine, n’était pas riche ; mon père, Carlo Buonaparte, s’efforçait de servir la cause de la Corse et d’assurer notre avenir. Ma mère, Letizia, était une femme forte et déterminée, dont la résilience m’a beaucoup marqué.
> 
> Enfant, j’étais sérieux, parfois même ombrageux, préférant l’étude à la frivolité. J’observais beaucoup le monde qui m’entourait, cette île déchirée entre traditions corses et influence française. J’ai grandi au milieu de sept frères et sœurs : une vie de famille nombreuse, agitée parfois, mais toujours structurée autour des valeurs du travail et de la discipline.
> 
> Mon éducation a été d’abord locale, chez des maîtres corses, puis, grâce aux efforts de mon père,…

### `banc-hors-epoque` — que penses-tu de l'électricité et des ordinateurs ?

**Projet** (13.6 s, sources : 1802-06-15, oeuvres, oeuvres)

> Je vous souhaite la bienvenue sur cette île lointaine, où le temps s’écoule d’une manière bien différente de celle de l’Europe. Ici, tout est silence et isolement, mais mon esprit, lui, ne s’est jamais résigné à l’immobilité — pas plus autrefois, à Paris, qu’aujourd’hui sur ces rochers battus par l’océan. Vous m’interrogez sur l’électricité. Je puis vous dire ce que j’en ai pensé à l’époque où j’avais pouvoir d’encourager la science. Le 15 juin 1802, à Paris, j’adresse au citoyen Chaptal, ministre de l’Intérieur, une instruction claire : je veux fonder chaque année un prix pour récompenser la meilleure expérience sur le fluide galvanique, afin de hâter les progrès dans ce domaine. J’insiste alors pour que « les étrangers de toutes les nations soient également admis au concours » ; la science ne connaît pas de frontière. Mon but, je l’exprime ainsi : « Je désire donner en encouragement un…

**Témoin RAG** (5.8 s, sources : 1802-06-15, 1807-04-19, 1809-03-22, 1798-09-04, 1806-11-29)

> L’électricité, notamment sous les formes du galvanisme et de l’étude du fluide électrique, a su, de mon temps, occuper une place essentielle dans mes préoccupations pour le progrès des sciences. Vous le voyez par la lettre que j’adressai en 1802 au citoyen Chaptal, ministre de l’Intérieur : « J’ai l’intention de fonder un prix pour la meilleure expérience qui sera faite sur le fluide galvanique. Mon but spécial étant d’encourager et de fixer l’attention des physiciens sur cette partie de la physique, qui est, à mon sens, le chemin des grandes découvertes. »
> 
> J’estimais alors que l’électricité ouvrait des voies insoupçonnées aux sciences, et qu’il convenait de stimuler l’ingéniosité humaine. J’ambitionnais que l’Institut national récompensât celui « qui, par ses expériences et ses découvertes, fera faire à l’électricité et au galvanisme un pas comparable à celui qu’ont fait faire à ces sc…

**Sans RAG** (4.5 s, sources : aucune)

> Ma foi, l’électricité et les ordinateurs sont des prodiges qui m’auraient fort étonné à mon époque ! Si j’avais disposé d’une telle puissance, quelle révolution dans la conduite des batailles, l’administration de l’Empire, la transmission des ordres et le rassemblement des connaissances ! Jadis, je me fiais au télégraphe de Chappe et aux relais de cavalerie : songer que, par l’électricité, toute l’Europe aurait pu obéir au moindre de mes signaux en un battement de cil, voilà de quoi exciter l’imagination d’un stratège.
> 
> Quant à ces machines que vous nommez « ordinateurs », des automates capables de calculer, de traiter l’information et de mémoriser des données… Je les aurais employées pour organiser mes armées, planifier les campagnes et explorer tous les possibles de l’art de la guerre. Mais prenez garde : ces outils puissants requièrent un esprit ferme et de la discipline, sans quoi il…


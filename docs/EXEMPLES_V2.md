# Exemples à comparer : lettres et graphes de la v2

*Page produite par `scripts/v2_exemples.py` à partir des essais du 2 décembre 2026 (aucun appel payant). Méthode et chiffres : [`V2_NETTOYAGE_BILAN.md`](V2_NETTOYAGE_BILAN.md), [`PIPELINE_V2.md`](PIPELINE_V2.md), [`graphe/PROTOCOLE.md`](../graphe/PROTOCOLE.md).*

## 1. Lettres : quatre versions du même texte

Pour chaque pièce : la base actuelle (v1, nettoyée à l'époque par un modèle qui réécrivait le texte), le texte v2 tel que l'OCR de Gallica le donne, la v2 corrigée par les règles gratuites (`v2_corrections_regles.py`), et la v2 corrigée par gpt-6.1-terra (`v2_corrections.py` : le modèle liste ses corrections, un script les applique, rien d'autre ne change). Les premiers mots seulement ; la liste complète des corrections du modèle suit, chacune marquée ✓ si l'échantillon de référence (annoté à la main) la contient.

### AU GÉNÉRAL BERTHIER. — `corr-06-05237` (OCR très abîmé)

Date : étalon **1800-12-22** ; gpt-6.1-terra **1800-12-22** (« Le 1er nivôse an IX correspond au 22 décembre 1800, date grégorienne également indiquée malgré l’OCR. »)

**Base actuelle (v1)**

> Le ministre des relations extérieures a écrit, citoyen Ministre, au citoyen Belleville et au conseiller d'État Dejean, pour que lui et l'autre fassent expédier trois bâtiments de Livourne et de Gênes, ces bâtiments chargés de fusils et autres objets nécessaires à l'armée. Écrivez aux généraux Brune et Marmont pour qu'ils favorisent de tous leurs moyens le prompt départ de toutes ces expéditions. Le général Brune fera partir, sur chacun de ces six bâtiments, un officier jeune, de confiance, et, autant que possible, choisi parmi ceux qui sont déjà connus de l'armée d'Égypte: tels seraient l'aide de camp du général Marmont, du général Davout. Le général Brune fera réunir toutes les gazettes italiennes et françaises qui pourraient se trouver à Milan depuis le 1er frimaire, et les leur enverra. Il écrira au général Menou une lettre qui puisse être rendue publique; il y fera connaître combien les braves défenseurs de la République comptent sur l'armée d'Orient pour garder ce centre du monde qui peut devenir si intéressant. On embarquera sur chaque bâtiment quatre ouvriers en fer, bois, maçonnerie, pris dans le pays, et une escouade d'une vingtaine de Cisalpins ou d'Italiens qui seraient de bonne volonté. On pourrait, parmi les officiers, y envoyer deux officiers du génie. Le général Brune tâchera aussi d'y envoyer une troupe de danseurs et chanteurs italiens. Il est autorisé à dépenser pour cet objet 40 ou 50 000 francs. Dans un pays où les mœurs sont si différentes des nôtres, c'est un véritable secours qu'un objet de divertissement. Ces expéditions doivent être tenues le plus secrètes […]

**v2 brute (OCR)**

> AU GÉNÉRAL BERTHIER. Paris. 1er nivôse an IX (22 JMceœbre 1800). Le ministre des relations extérieures a écrit, Citoyen Ministre, au citoyen Belleville et au conseiller d'État Dejean, pour que l'wi et l'autre fassent expédier trois bâtiments de Livourne et de Gê«e», ces bâtiments chargés de fusils et autres objets nécessaires à l'armée. Écrivez aux généraux Brime et Marmont pour qu'ils favorisent de tous leurs moyens le prompt départ de toutes ces expéditions-. Le général Brune fera partir, sur chacun de ces six bâtiments., un officier jeune, de confiance, et, autant que possible, choisi parmi , ceux qui sont déjà connus de l'armée d'Égypte : tels seraient l'aide de camp du générât Marmoni, du général Davout. Le général Brune fera réunir toutes les gazettes italiennes et françaises qui pourraient se trouver à Milan depuis le 1er frimaire-, et les leur enverra. Il écrira au général Menou une lettre qui puisse être rendue publique; il y fera connaître combien les braves défenseurs de la République comptent sur l'armée d'Orient pour garder ce centre du monde qui peut devenir si intéressant. On embarquera sur chaque bâtiment quatre ouvriers en fer, bois, maçonnerie, pris dans le pays, et une escouade d'une vingtaine de Cisalpins ou d'Italiens qui seraient de bonne volonté. On pourrait, parmi les officiers, y envoyer deux officiers du génie. Le général Brune tàchera aussi d'y envoyer une troupe de danseurs et chanteurs italiens.. Il est autorisé à dépenser pour cet objet 40 ou 50,000 francs. Dans un pays où les mœurs sont si différentes des nôtres, c'est un véritable secoars […]

**v2 + règles gratuites**

> Le ministre des relations extérieures a écrit, Citoyen Ministre, au citoyen Belleville et au conseiller d'État Dejean, pour que l'wi et l'autre fassent expédier trois bâtiments de Livourne et de Gê«e», ces bâtiments chargés de fusils et autres objets nécessaires à l'armée. Écrivez aux généraux Brime et Marmont pour qu'ils favorisent de tous leurs moyens le prompt départ de toutes ces expéditions. Le général Brune fera partir, sur chacun de ces six bâtiments., un officier jeune, de confiance, et, autant que possible, choisi parmi , ceux qui sont déjà connus de l'armée d'Égypte : tels seraient l'aide de camp du générât Marmont, du général Davout. Le général Brune fera réunir toutes les gazettes italiennes et françaises qui pourraient se trouver à Milan depuis le 1er frimaire, et les leur enverra. Il écrira au général Menou une lettre qui puisse être rendue publique; il y fera connaître combien les braves défenseurs de la République comptent sur l'armée d'Orient pour garder ce centre du monde qui peut devenir si intéressant. On embarquera sur chaque bâtiment quatre ouvriers en fer, bois, maçonnerie, pris dans le pays, et une escouade d'une vingtaine de Cisalpins ou d'Italiens qui seraient de bonne volonté. On pourrait, parmi les officiers, y envoyer deux officiers du génie. Le général Brune tàchera aussi d'y envoyer une troupe de danseurs et chanteurs italiens.. Il est autorisé à dépenser pour cet objet 40 ou 50,000 francs. Dans un pays où les mœurs sont si différentes des nôtres, c'est un véritable secoars qu'un objet de diverlisseJDeM. Ces expéditions doivent être tenues le plus […]

**v2 + gpt-6.1-terra**

> Le ministre des relations extérieures a écrit, Citoyen Ministre, au citoyen Belleville et au conseiller d'État Dejean, pour que l'un et l'autre fassent expédier trois bâtiments de Livourne et de Gênes, ces bâtiments chargés de fusils et autres objets nécessaires à l'armée. Écrivez aux généraux Brune et Marmont pour qu'ils favorisent de tous leurs moyens le prompt départ de toutes ces expéditions. Le général Brune fera partir, sur chacun de ces six bâtiments, un officier jeune, de confiance, et, autant que possible, choisi parmi ceux qui sont déjà connus de l'armée d'Égypte : tels seraient l'aide de camp du général Marmont, du général Davout. Le général Brune fera réunir toutes les gazettes italiennes et françaises qui pourraient se trouver à Milan depuis le 1er frimaire, et les leur enverra. Il écrira au général Menou une lettre qui puisse être rendue publique; il y fera connaître combien les braves défenseurs de la République comptent sur l'armée d'Orient pour garder ce centre du monde qui peut devenir si intéressant. On embarquera sur chaque bâtiment quatre ouvriers en fer, bois, maçonnerie, pris dans le pays, et une escouade d'une vingtaine de Cisalpins ou d'Italiens qui seraient de bonne volonté. On pourrait, parmi les officiers, y envoyer deux officiers du génie. Le général Brune tâchera aussi d'y envoyer une troupe de danseurs et chanteurs italiens. Il est autorisé à dépenser pour cet objet 40 ou 50,000 francs. Dans un pays où les mœurs sont si différentes des nôtres, c'est un véritable secours qu'un objet de divertissement. Ces expéditions doivent être tenues le plus secrètes […]

Mis à part par gpt-6.1-terra : provenance « Comm. par M. le prince de Wagram. »

<details><summary>Corrections de gpt-6.1-terra : 22 (fautes de l'étalon non corrigées : 1)</summary>

| OCR | corrigé | étalon |
|---|---|---|
| `JMceœbre` | `décembre` | ✓ |
| `l'wi` | `l'un` | ✓ |
| `Gê«e»` | `Gênes` | ✓ |
| `Brime` | `Brune` | ✓ |
| `expéditions-.` | `expéditions.` | ✓ |
| `bâtiments.,` | `bâtiments,` |  |
| `parmi , ceux` | `parmi ceux` |  |
| `générât Marmoni` | `général Marmont` | ✓ |
| `frimaire-,` | `frimaire,` | ✓ |
| `tàchera` | `tâchera` | ✓ |
| `italiens..` | `italiens.` |  |
| `secoars` | `secours` | ✓ |
| `diverlisseJDeM` | `divertissement` | ✓ |
| `possible- v` | `possible.` | ✓ |
| `Egypte` | `Égypte` |  |
| `de-faire` | `de faire` | ✓ |
| `BimiBi` | `Rimini` | ✓ |
| `dePesaro` | `de Pesaro` | ✓ |
| `effet-T` | `effet;` |  |
| `trouvàt-il` | `trouvât-il` | ✓ |
| `Gomm.` | `Comm.` |  |
| `peince` | `prince` |  |

Non corrigées : `possible- v Les` → `possible. Les`

</details>

### AU GÉNÉRAL VICTOR. — `corr-02-01496` (OCR très abîmé)

Date : étalon **1797-02-14** ; gpt-6.1-terra **1797-02-14** (« L'en-tête porte le 26 pluviôse an V, correspondant au 14 février 1797. »)

**Base actuelle (v1)**

> Il aura soin de faire prévenir le général en chef de l'endroit où il aura déterminé de coucher avec sa division. Par ordre du général en chef. Dépôt de la guerre. Quartier général, Lorette, vingt-cinq pluviôse an V (treize février mil sept cent quatre-vingt-dix-sept). AU GÉNÉRAL VICTOR. Quartier général, Macerata, vingt-six pluviôse an V (quatorze février mil sept cent quatre-vingt-dix-sept), neuf heures du soir. Si l'avant-garde du général Victor est à Serravalle, ce général doit en rapprocher son corps de bataille et ordonner à son avant-garde de pousser des reconnaissances en avant pour avoir des nouvelles de la position et de la force de l'ennemi. Il doit également tâcher de connaître quelles sont ses intentions. Si, d'après les renseignements qu'il aura, l'ennemi paraît décidé à tenir à Foligno, le général Victor se mettra en présence en prenant position, l'intention du général en chef étant que, dans ce cas, s'il doit y avoir une affaire, elle n'ait lieu qu'après-demain, où il sera renforcé de la dix-huitième demi-brigade légère et du détachement de la dix-neuvième qui avait été à San-Leo. Le général Victor fera toutes ses dispositions et agira selon les circonstances pour remplir les intentions du général en chef. Quartier général, Lorette, 25 pluviôse an V (13 février 1797). Si l'ennemi continue à marcher en retraite devant le général Victor et qu'il évacue Foligno, ce général tâchera alors de s'y mettre demain en position. Du moment où le général Victor serait arrivé à Foligno, il enverrait à Perugia une reconnaissance qui continuerait sa route le plus promptement possible, pour se rendre […]

**v2 brute (OCR)**

> AU GÉNÉRAL VICTOR. Quarlicr géaiiral, Macerala, 26 plu litige an V (14 féurier 1797), 9 heures du. soir. Si l'avant-garde du général Victor est à Serravalle, ce général doit en rapprocher son corps de bataille et ordonner à son avant-garde de pousser des reconnaissances en avant pour avoir des nouvelles de la position et de la force de l'ennemi. Il doit également tâcher de connaître quelles sont ses intentions. Si, d'après les renseignements qu'il aura, l'ennemi parait décidé à tenir à Foligno, le général Victor se mettra en présence en prenant position, l'intention du géuéial en chef étaut que, dans ce cas, s'il doit y asoir une affaire, elle n'ait lieu qu'aprèsnlemain, où il sera renforcé de la 18e demi-brigade légère et du détachement de la 19e qui avait été à San-Leo. Le général Victor fera toutes ses dispositions et agira selon les circonstances pour remplir les intentions du général en chef. Si l'ennemi continue à marcher en retraite devant le général Victor «t qu'il évacue Foligno, ce général tâchera alors de s'y mettre demain en position. Du moment où le général Victor serait arrivé à Foligno , il enverrait à Perugia une reconnaissance qui continuerait sa route le plus promptement possible, pour se rendre à Cortona, ville frontière de l'État de Toscana. Ce détachement serait, porteur de l'ordre ci-inclus pour les deux bataillons de la 63* demi-brigade, qui se trouvent à Cortoua- Le général Victor enverra cet ordre par duplicata, par une estafette ou un officier de l'état-major qu'il enverra en poste. Il est certain que, si l'ennemi a […]

**v2 + règles gratuites**

> Quarlicr géaiiral, Macerala, 26 plu litige an V (14 féurier 1797), 9 heures du. soir. Si l'avant-garde du général Victor est à Serravalle, ce général doit en rapprocher son corps de bataille et ordonner à son avant-garde de pousser des reconnaissances en avant pour avoir des nouvelles de la position et de la force de l'ennemi. Il doit également tâcher de connaître quelles sont ses intentions. Si, d'après les renseignements qu'il aura, l'ennemi parait décidé à tenir à Foligno, le général Victor se mettra en présence en prenant position, l'intention du général en chef étant que, dans ce cas, s'il doit y asoir une affaire, elle n'ait lieu qu'aprèsnlemain, où il sera renforcé de la 18e demi-brigade légère et du détachement de la 19e qui avait été à San-Leo. Le général Victor fera toutes ses dispositions et agira selon les circonstances pour remplir les intentions du général en chef. Si l'ennemi continue à marcher en retraite devant le général Victor «t qu'il évacue Foligno, ce général tâchera alors de s'y mettre demain en position. Du moment où le général Victor serait arrivé à Foligno , il enverrait à Perugia une reconnaissance qui continuerait sa route le plus promptement possible, pour se rendre à Cortona, ville frontière de l'État de Toscana. Ce détachement serait, porteur de l'ordre ci-inclus pour les deux bataillons de la 63* demi-brigade, qui se trouvent à Cortoua- Le général Victor enverra cet ordre par duplicata, par une estafette ou un officier de l'état-major qu'il enverra en poste. Il est certain que, si l'ennemi a évacué Foligno, il […]

**v2 + gpt-6.1-terra**

> Si l'avant-garde du général Victor est à Serravalle, ce général doit en rapprocher son corps de bataille et ordonner à son avant-garde de pousser des reconnaissances en avant pour avoir des nouvelles de la position et de la force de l'ennemi. Il doit également tâcher de connaître quelles sont ses intentions. Si, d'après les renseignements qu'il aura, l'ennemi paraît décidé à tenir à Foligno, le général Victor se mettra en présence en prenant position, l'intention du général en chef étant que, dans ce cas, s'il doit y avoir une affaire, elle n'ait lieu qu'après-demain, où il sera renforcé de la 18e demi-brigade légère et du détachement de la 19e qui avait été à San-Leo. Le général Victor fera toutes ses dispositions et agira selon les circonstances pour remplir les intentions du général en chef. Si l'ennemi continue à marcher en retraite devant le général Victor et qu'il évacue Foligno, ce général tâchera alors de s'y mettre demain en position. Du moment où le général Victor serait arrivé à Foligno, il enverrait à Perugia une reconnaissance qui continuerait sa route le plus promptement possible, pour se rendre à Cortona, ville frontière de l'État de Toscana. Ce détachement serait porteur de l'ordre ci-inclus pour les deux bataillons de la 63e demi-brigade, qui se trouvent à Cortona. Le général Victor enverra cet ordre par duplicata, par une estafette ou un officier de l'état-major qu'il enverra en poste. Il est certain que, si l'ennemi a évacué Foligno, il ne peut rester aucune troupe papale à Perugia, et que par conséquent la communication de Cortona […]

Mis à part par gpt-6.1-terra : provenance « Dépôt de la guerre. »

<details><summary>Corrections de gpt-6.1-terra : 17 (fautes de l'étalon non corrigées : 1)</summary>

| OCR | corrigé | étalon |
|---|---|---|
| `Quarlicr géaiiral` | `Quartier général` | ✓ |
| `Macerala` | `Macerata` | ✓ |
| `plu litige` | `pluviôse` | ✓ |
| `féurier` | `février` | ✓ |
| `du. soir` | `du soir` | ✓ |
| `parait` | `paraît` |  |
| `géuéial` | `général` | ✓ |
| `étaut` | `étant` | ✓ |
| `y asoir` | `y avoir` | ✓ |
| `aprèsnlemain` | `après-demain` | ✓ |
| `Victor «t` | `Victor et` |  |
| `Foligno ,` | `Foligno,` |  |
| `serait, porteur` | `serait porteur` |  |
| `63*` | `63e` | ✓ |
| `Cortoua-` | `Cortona.` | ✓ |
| `Cortona. doit` | `Cortona doit` |  |
| `BONQPARTE.` | `BONAPARTE.` | ✓ |

Non corrigées : `«t qu'il` → `et qu'il`

</details>

### A M. MANFREDINI. — `corr-03-01798` (notes de l'éditeur)

Date : étalon **1797-05-14** ; gpt-6.1-terra **1797-05-14** (« La date grégorienne du 14 mai 1797 concorde avec le 25 floréal an V. »)

**Base actuelle (v1)**

> Je reçois, Monsieur, votre lettre du 13 mai; vous trouverez ci-joint l'ordre pour faire passer les canonniers et le restant des troupes françaises qui se trouvent à Livourne, indépendamment de la dix-neuvième demi-brigade, à Ferrare. Les tableaux de Rome qui doivent s'embarquer à Livourne méritent, sous tous les points de vue, une recommandation particulière de Son Altesse Royale; je connais trop le désir qu'elle a montré dans tous les temps d'obliger la République française pour n'être pas assuré des précautions qu'elle voudra bien prendre pour leur conservation. Vous pensez sans doute qu'il est nécessaire de mettre à Livourne une forte garnison, afin que rien ne se fasse qu'avec les ordres de Son Altesse Royale et que la vraie neutralité soit maintenue, ce qui n'a pas toujours été par le passé. Veuillez croire aux sentiments distingués avec lesquels je suis, Monsieur, etc. Bonaparte. Je vous prie de présenter mon respect à Son Altesse Royale. J'organise la République cisalpine; j'ai à cet effet quatre comités, qui travaillent sans relâche à la confection des lois organiques qui doivent accompagner la publication de la Constitution.

**v2 brute (OCR)**

> A M. MANFREDINI. Milan, 25 floréal an V (14 mai 1797). Je reçois, Monsieur, votre lettre du 13 mai; vous .trouverez cijoint l'ordre pour faire passer les canonniers et le restant des troupes françaises qui se. trouvent à Livourne , indépendamment de la 19e demi-brigade, à Ferrare. Les tableaux de Rome qui doivent s'embarquer à Livourne méritent, sous tous les points de vue, une recommandation particulière de Son Altesse Royale; je connais trop le désir qu'elle a montré dans tous les temps d'obliger la République française pour n'être pas assuré des précautions qu'elle voudra bien prendre pour leur conservation. Vous pensez sans doute qu'il est nécessaire de mettre à Livourne une forte garnison, afin que rien ne se fasse qu'avec les ordres de Son Altesse Royale et que la vraie neutralité soit maintenue, ce qui n'a pas toujours été par le passé. Veuillez croire aux sentiments distingués avec lesquels je suis, Monsieur, etc. BONAPARTE. Je vous prie de présenter mon respect à Son Altesse Royale. Archives des affaires étrangères. 1 Cet ordre n'a pas été retrouvé.

**v2 + règles gratuites**

> Je reçois, Monsieur, votre lettre du 13 mai; vous .trouverez cijoint l'ordre pour faire passer les canonniers et le restant des troupes françaises qui se. trouvent à Livourne , indépendamment de la 19e demi-brigade, à Ferrare. Les tableaux de Rome qui doivent s'embarquer à Livourne méritent, sous tous les points de vue, une recommandation particulière de Son Altesse Royale; je connais trop le désir qu'elle a montré dans tous les temps d'obliger la République française pour n'être pas assuré des précautions qu'elle voudra bien prendre pour leur conservation. Vous pensez sans doute qu'il est nécessaire de mettre à Livourne une forte garnison, afin que rien ne se fasse qu'avec les ordres de Son Altesse Royale et que la vraie neutralité soit maintenue, ce qui n'a pas toujours été par le passé. Veuillez croire aux sentiments distingués avec lesquels je suis, Monsieur, etc. BONAPARTE. Je vous prie de présenter mon respect à Son Altesse Royale.

**v2 + gpt-6.1-terra**

> Je reçois, Monsieur, votre lettre du 13 mai; vous trouverez ci-joint l'ordre pour faire passer les canonniers et le restant des troupes françaises qui se trouvent à Livourne, indépendamment de la 19e demi-brigade, à Ferrare. Les tableaux de Rome qui doivent s'embarquer à Livourne méritent, sous tous les points de vue, une recommandation particulière de Son Altesse Royale; je connais trop le désir qu'elle a montré dans tous les temps d'obliger la République française pour n'être pas assuré des précautions qu'elle voudra bien prendre pour leur conservation. Vous pensez sans doute qu'il est nécessaire de mettre à Livourne une forte garnison, afin que rien ne se fasse qu'avec les ordres de Son Altesse Royale et que la vraie neutralité soit maintenue, ce qui n'a pas toujours été par le passé. Veuillez croire aux sentiments distingués avec lesquels je suis, Monsieur, etc. Je vous prie de présenter mon respect à Son Altesse Royale.

Mis à part par gpt-6.1-terra : provenance « Archives des affaires étrangères. »

<details><summary>Corrections de gpt-6.1-terra : 4 (fautes de l'étalon non corrigées : 0)</summary>

| OCR | corrigé | étalon |
|---|---|---|
| `vous .trouverez` | `vous trouverez` | ✓ |
| `cijoint` | `ci-joint` | ✓ |
| `se. trouvent` | `se trouvent` | ✓ |
| `Livourne ,` | `Livourne,` |  |

</details>

### AU CITOYEN REGNIER. — `corr-09-07698` (OCR très abîmé)

Date : étalon **1804-04-19** ; gpt-6.1-terra **1804-04-19** (« Le 29 germinal an XII correspond au 19 avril 1804, conformément à la date grégorienne corrigée. »)

**Base actuelle (v1)**

> Saint-Cloud, 19 avril 1801. Donnez ordre, Citoyen Ministre, que Monsieur d'Hauteville, ancien ministre du roi de Sardaigne, qui est à Turin, se rende en surveillance à Cahors. Faites éloigner de Calais les demoiselles Monsigny et Lange, qui se servaient d'un oratoire desservi par des prêtres en correspondance avec des évêques rebelles ; faites-les mettre en surveillance à quarante lieues de la côte. Je suis surpris d'apprendre que mademoiselle de Cicé a quitté Aix ; elle n'est sortie de prison qu'à condition qu'elle ne rentrerait pas à Paris. Il paraît cependant convenable, si elle est revenue à Paris sans permission, de la faire arrêter. BONAPARTE.

**v2 brute (OCR)**

> AU CITOYEN REGNIER. Saint-Cloud, 99 germinal an XII ( 19 avril 180lt). Donnez ordre, Citoyen Ministre, que M. d'Hauteville, ancien ministre du roi de Sardaigne, qui est à Turin, se rende en surveillance à Cahors. Faites éloigner de Calais les demoiselles Monsigny et Lange, qui se servaient d'un oratoire desservi par des prêtres en correspondance avec des évêques rebelles; faites-les mettre en surveillance à quarante lieues de la côte. Je suis surpris d'apprendre que mademoiselle de Cicé a quitté Aix; elle n'est sortie de prison qu'à condition qu'elle ne rentrerait pas à Paris. Il paraît cependant convenable, si elle est revenue à Paris sans permission, de la faire arrêter. BONAPARTE. Archives de l'Empire.

**v2 + règles gratuites**

> Donnez ordre, Citoyen Ministre, que M. d'Hauteville, ancien ministre du roi de Sardaigne, qui est à Turin, se rende en surveillance à Cahors. Faites éloigner de Calais les demoiselles Monsigny et Lange, qui se servaient d'un oratoire desservi par des prêtres en correspondance avec des évêques rebelles; faites-les mettre en surveillance à quarante lieues de la côte. Je suis surpris d'apprendre que mademoiselle de Cicé a quitté Aix; elle n'est sortie de prison qu'à condition qu'elle ne rentrerait pas à Paris. Il paraît cependant convenable, si elle est revenue à Paris sans permission, de la faire arrêter.

**v2 + gpt-6.1-terra**

> Donnez ordre, Citoyen Ministre, que M. d'Hauteville, ancien ministre du roi de Sardaigne, qui est à Turin, se rende en surveillance à Cahors. Faites éloigner de Calais les demoiselles Monsigny et Lange, qui se servaient d'un oratoire desservi par des prêtres en correspondance avec des évêques rebelles; faites-les mettre en surveillance à quarante lieues de la côte. Je suis surpris d'apprendre que mademoiselle de Cicé a quitté Aix; elle n'est sortie de prison qu'à condition qu'elle ne rentrerait pas à Paris. Il paraît cependant convenable, si elle est revenue à Paris sans permission, de la faire arrêter.

Mis à part par gpt-6.1-terra : provenance « Archives de l'Empire. »

<details><summary>Corrections de gpt-6.1-terra : 2 (fautes de l'étalon non corrigées : 0)</summary>

| OCR | corrigé | étalon |
|---|---|---|
| `99 germinal` | `29 germinal` | ✓ |
| `180lt` | `1804` | ✓ |

</details>

### BATAILLE D'ARCOLE — `oeuvres-29-p01423` (Sainte-Hélène, dictée)

Date : étalon **None** ; gpt-6.1-terra **None** (« Il s'agit d'un écrit rétrospectif dicté à Sainte-Hélène ; les dates mentionnées concernent les événements relatés. »)

**Base actuelle (v1)**

> Au combat du 6 novembre sur la Brenta, les généraux Quosdanovich et Hohenzollern furent poussés par la division Augereau sur Bassano. Un effort était nécessaire pour les obliger à repasser le pont et rendre la journée décisive. Napoléon envoya l'ordre à une brigade de réserve d'avancer ; mais un bataillon de Croates de neuf cents hommes, que Quosdanovich avait envoyés en flanqueurs de droite quand il marchait en avant, se trouvant coupé, se jeta et se barricada dans un village sur la chaussée de Vicence à Bassano. La brigade de réserve, accueillie à l'entrée de ce village par une vive fusillade, ne put déboucher ; il fallut manœuvrer et amener du canon. Ce village fut enlevé de vive force ; mais la brigade perdit deux heures, et la nuit était close quand elle arriva devant Bassano. Le général Kilmaine, qui, pendant la bataille d'Arcole, occupait Vérone, n'avait sous ses ordres qu'un corps de mille cinq cents hommes, infanterie, cavalerie, artillerie. Pourquoi le village d'Arcole fut-il évacué par l'armée française à la fin de la première journée ? Pourquoi le fut-il de nouveau à la fin de la seconde ? Parce que les avantages obtenus dans la première journée, quoique assez considérables, ne l'étaient pas assez pour qu'elle pût déboucher dans la plaine et rétablir ses communications avec Vérone. Cependant il était à craindre que, pendant le jour même qu'elle se battait à Arcole, Davidovich ne se fût porté de Rivoli à Castelnovo, et alors il n'y avait plus de temps à perdre ; il fallait que l'armée marchât toute la […]

**v2 brute (OCR)**

> BATAILLE D'ARCOLE 10 Au combat du 6 novembre sur la Brenta l, les généraux Quosdano- vich et Hohenzollern furent poussés par la division Augereau sur Bassano. Un effort était nécessaire pour les obliger à repasser le pont et rendre la journée décisive. Napoléon envoya l'ordre à une brigade de réserve d'avancer; mais un bataillon de Croates de 900 hommes, que Quosda- novich avait envoyés en flanqueurs de droite quand il marchait en avant, se trouvant coupé, se jeta et se barricada dans un village sur la chaussée de Vicence à Bassano : la brigade de réserve, accueillie à l'entrée de ce village par une vive fusillade, ne put déboucher; il fallut manœuvrer et amener du canon. Ce village fut enlevé de vive force; mais la brigade perdit deux heures, et la nuit était close quand elle arriva devant Bassano. 20 Le général Kilmaine, qui, pendant la bataille d'Arcole, occupait Vérone, n'avait sous ses ordres qu'un corps de i,5oo hommes, infanterie, cavalerie, artillerie. 30 Le pont sur l'Adige fut jeté vis-à-vis de Ronco, sur la droite de l'Alpone, entre l'embouchure de cette rivière et Vérone, et non vis-à-vis d'AIbaredo au-dessous de l'embouchure de l'Alpone, 10 parce que les hussards autrichiens occupaient le village d'Albaredo, et que, si l'on y avait jeté le pont, ils eussent donné l'éveil à Alvinzi; c'était surtout sur une surprise que l'on comptait, tandis que l'ennemi avait négligé d occuper les marais vis-à-vis de Bonco, se contentant de les faire éclairer par des patrouilles de hussards, qui, deux fois par jour, parcouraient les digues; 20 l'armée française […]

**v2 + règles gratuites**

> 10 Au combat du 6 novembre sur la Brenta l, les généraux Quosdanovich et Hohenzollern furent poussés par la division Augereau sur Bassano. Un effort était nécessaire pour les obliger à repasser le pont et rendre la journée décisive. Napoléon envoya l'ordre à une brigade de réserve d'avancer; mais un bataillon de Croates de 900 hommes, que Quosdanovich avait envoyés en flanqueurs de droite quand il marchait en avant, se trouvant coupé, se jeta et se barricada dans un village sur la chaussée de Vicence à Bassano : la brigade de réserve, accueillie à l'entrée de ce village par une vive fusillade, ne put déboucher; il fallut manœuvrer et amener du canon. Ce village fut enlevé de vive force; mais la brigade perdit deux heures, et la nuit était close quand elle arriva devant Bassano. 20 Le général Kilmaine, qui, pendant la bataille d'Arcole, occupait Vérone, n'avait sous ses ordres qu'un corps de i,500 hommes, infanterie, cavalerie, artillerie. 30 Le pont sur l'Adige fut jeté vis-à-vis de Ronco, sur la droite de l'Alpone, entre l'embouchure de cette rivière et Vérone, et non vis-à-vis d'AIbaredo au-dessous de l'embouchure de l'Alpone, 10 parce que les hussards autrichiens occupaient le village d'Albaredo, et que, si l'on y avait jeté le pont, ils eussent donné l'éveil à Alvinzi; c'était surtout sur une surprise que l'on comptait, tandis que l'ennemi avait négligé d occuper les marais vis-à-vis de Ronco, se contentant de les faire éclairer par des patrouilles de hussards, qui, deux fois par jour, parcouraient les digues; 20 l'armée française n'était que de 13,000 […]

**v2 + gpt-6.1-terra**

> BATAILLE D'ARCOLE 1° Au combat du 6 novembre sur la Brenta, les généraux Quosdanovich et Hohenzollern furent poussés par la division Augereau sur Bassano. Un effort était nécessaire pour les obliger à repasser le pont et rendre la journée décisive. Napoléon envoya l'ordre à une brigade de réserve d'avancer; mais un bataillon de Croates de 900 hommes, que Quosdanovich avait envoyés en flanqueurs de droite quand il marchait en avant, se trouvant coupé, se jeta et se barricada dans un village sur la chaussée de Vicence à Bassano : la brigade de réserve, accueillie à l'entrée de ce village par une vive fusillade, ne put déboucher; il fallut manœuvrer et amener du canon. Ce village fut enlevé de vive force; mais la brigade perdit deux heures, et la nuit était close quand elle arriva devant Bassano. 2° Le général Kilmaine, qui, pendant la bataille d'Arcole, occupait Vérone, n'avait sous ses ordres qu'un corps de 1,500 hommes, infanterie, cavalerie, artillerie. 3° Le pont sur l'Adige fut jeté vis-à-vis de Ronco, sur la droite de l'Alpone, entre l'embouchure de cette rivière et Vérone, et non vis-à-vis d'Albaredo au-dessous de l'embouchure de l'Alpone, 1° parce que les hussards autrichiens occupaient le village d'Albaredo, et que, si l'on y avait jeté le pont, ils eussent donné l'éveil à Alvinzi; c'était surtout sur une surprise que l'on comptait, tandis que l'ennemi avait négligé d'occuper les marais vis-à-vis de Ronco, se contentant de les faire éclairer par des patrouilles de hussards, qui, deux fois par jour, parcouraient les digues; 2° l'armée française n'était que de 13,000 […]

Mis à part par gpt-6.1-terra : note « 1 La bataille de la Brenta, désignée ici sous le nom de combat du 6 novembre, fut livrée le 5 novembre 1796 ( 15 brumaire […] »

<details><summary>Corrections de gpt-6.1-terra : 20 (fautes de l'étalon non corrigées : 2)</summary>

| OCR | corrigé | étalon |
|---|---|---|
| `10 Au combat` | `1° Au combat` | ✓ |
| `la Brenta l,` | `la Brenta,` | ✓ |
| `Quosdano- vich` | `Quosdanovich` | ✓ |
| `Quosda- novich` | `Quosdanovich` | ✓ |
| `20 Le général` | `2° Le général` | ✓ |
| `i,5oo` | `1,500` | ✓ |
| `30 Le pont` | `3° Le pont` | ✓ |
| `d'AIbaredo` | `d'Albaredo` | ✓ |
| `10 parce que` | `1° parce que` | ✓ |
| `d occuper` | `d'occuper` | ✓ |
| `vis-à-vis de Bonco` | `vis-à-vis de Ronco` | ✓ |
| `20 l'armée` | `2° l'armée` | ✓ |
| `i3,ooo` | `13,000` | ✓ |
| `40 Pourquoi` | `4° Pourquoi` | ✓ |
| `premiere journée` | `première journée` |  |
| `pren1Îere` | `première` | ✓ |
| `i3,ooo` | `13,000` | ✓ |
| `troisieme` | `troisième` | ✓ |
| `Villa- nova` | `Villanova` | ✓ |
| `i5 brumaire` | `15 brumaire` |  |

Non corrigées : `i,5oo hommes` → `1,500 hommes`, `20 l'armée française` → `2° l'armée française`

</details>

## 2. Graphes : ce qu'une lettre apporte au graphe

Chaque flèche est un lien que la lettre établit, avec une citation exacte vérifiée dans le texte (les citations sont dans les fichiers de lecture, `graphe/donnees/`). Sous chaque nom : l'entité retenue (registre Wikidata ; « A_CHERCHER » = nom donné par le modèle, à rattacher ensuite dans Wikidata ; « NIL » = absente de Wikidata). À gauche de chaque paire, la lecture simple (gpt-6-luna, un appel, ≈ 0,001 $ la lettre) ; à droite, le lecteur outillé (gpt-4.1, ≈ 27 recherches, ≈ 0,10 $ la lettre). Le texte lu est celui de la base actuelle.

### 57. AU GÉNÉRAL KELLERMANN, COMMANDANT EN CHEF L'ARMÉE D'ITALIE. (1795-08-23)

**Texte**

> Le Comité de salut public vous a fait passer, Général, par le dernier courrier, des instructions relatives à la direction qu'il entend donner à l'armée d'Italie, lorsqu'elle aura reçu les renforts qui sont partis des armées du Rhin et des Pyrénées. Mais, d'ici à ce temps-là, la droite de l'armée se trouve supporter seule les efforts des ennemis. Il semble au Comité qu'il serait possible, par quelque opération offensive, faite par la gauche de l'armée des Alpes, de produire une diversion qui pourrait elle-même avoir un objet d'utilité immédiate. Le roi de Sardaigne, en donnant dernièrement le commandement de ses troupes au général Dewins, commandant en chef l'armée autrichienne, paraît s'être décidé à concentrer ses moyens et à combiner ses attaques sur les positions de la droite de l'armée d'Italie, et par ce moyen favoriser peut-être l'attaque de Savone, qui doit être l'objet de tous les efforts de l'ennemi. Il est temps, d'ailleurs, de relever le courage de nos soldats, de les tirer d'une défensive pénible et à la longue décourageante. Le fort d'Exilles, situé dans un pays qui fut longtemps français, contraint le sentiment d'affection que les habitants nous ont conservé. Ne serait-il pas possible, général, de faire marcher une partie des troupes que nous avons dans le Mont-Blanc, une partie de celles qui gardent les vallées inférieures, y réunir quelques divisions d'artillerie de siège et faire sauter ce fort ? Cette opération, très utile par elle-même, le serait par l'effet moral qu'elle produirait sur la brave armée que vous commandez, et par la diversion très avantageuse au projet […]

**Lecture simple (gpt-6-luna)**

```mermaid
flowchart LR
  n0["Le Comité de salut public<br/><i>à chercher : Comité de salut public</i>"]
  n1["Général<br/><i>à chercher : François Christophe Kellermann</i>"]
  n0 -->|"transmet des instructions"| n1
  n2["l'armée d'Italie<br/><i>à chercher : Armée d'Italie</i>"]
  n0 -->|"fixe la direction"| n2
  n3["Le roi de Sardaigne<br/><i>à chercher : Victor-Amédée III de Sardaigne</i>"]
  n4["général Dewins<br/><i>à chercher : Joseph Nikolaus De Vins</i>"]
  n3 -->|"donne le commandement"| n4
  n5["l'armée autrichienne<br/><i>à chercher : Armée autrichienne</i>"]
  n4 -->|"commande en chef"| n5
  n6["Napoléon"]
  n7["le fort d'Exilles<br/><i>à chercher : Fort d'Exilles</i>"]
  n6 -->|"propose de faire sauter"| n7
  n8["l'île d'Albenga<br/><i>à chercher : Île Gallinara</i>"]
  n6 -->|"demande de visiter"| n8
  n1 -->|"doit visiter et défendre"| n8
```

**Lecteur outillé (gpt-4.1)**

```mermaid
flowchart LR
  n0["Comité de salut public<br/><i>Comité de salut public</i>"]
  n1["Kellermann<br/><i>François-Christophe Kellermann</i>"]
  n0 -->|"donne instructions"| n1
  n2["armée du Rhin<br/><i>Armée du Rhin</i>"]
  n3["armée d'Italie<br/><i>Armée d'Italie</i>"]
  n2 -->|"envoie renforts"| n3
  n4["armée des Pyrénées<br/><i>Armée des Pyrénées</i>"]
  n4 -->|"envoie renforts"| n3
  n5["armée des Alpes<br/><i>Armée des Alpes</i>"]
  n5 -->|"doit faire diversion"| n3
  n6["roi de Sardaigne<br/><i>Victor-Amédée III de Savoie</i>"]
  n7["Dewins<br/><i>NIL</i>"]
  n6 -->|"donne commandement"| n7
  n8["armée autrichienne<br/><i>NIL</i>"]
  n7 -->|"commande"| n8
  n9["Savone<br/><i>NIL</i>"]
  n8 -->|"attaque"| n9
  n10["île d'Albenga<br/><i>île Gallinara</i>"]
  n1 -->|"doit défendre"| n10
```

<details><summary>Identités retenues</summary>

| Forme dans la lettre | gpt-6-luna | gpt-4.1 outillé |
|---|---|---|
| Albenga | — | Albenga |
| armée autrichienne | — | NIL |
| armée d'Italie | — | Armée d'Italie |
| armée des Alpes | — | Armée des Alpes |
| armée des Pyrénées | — | Armée des Pyrénées |
| armée du Rhin | — | Armée du Rhin |
| Cairo | A_CHERCHER | Cairo Montenotte |
| Comité de salut public | — | Comité de salut public |
| des Pyrénées | A_CHERCHER | — |
| Dewins | — | NIL |
| fort d'Exilles | — | fort d'Exilles |
| Général | A_CHERCHER | — |
| général Dewins | A_CHERCHER | — |
| Kellermann | — | François-Christophe Kellermann |
| l'armée autrichienne | A_CHERCHER | — |
| l'armée d'Italie | A_CHERCHER | — |
| l'île d'Albenga | A_CHERCHER | — |
| la gauche de l'armée des Alpes | A_CHERCHER | — |
| Le Comité de salut public | A_CHERCHER | — |
| le fort d'Exilles | A_CHERCHER | — |
| le Mont-Blanc | A_CHERCHER | — |
| le Mont-Saint-Bernard | A_CHERCHER | — |
| Le roi de Sardaigne | A_CHERCHER | — |
| les armées du Rhin | A_CHERCHER | — |
| Mont-Blanc | — | Mont-Blanc |
| Mont-Saint-Bernard | — | NIL |
| roi de Sardaigne | — | Victor-Amédée III de Savoie |
| Saorgio | A_CHERCHER | Saorge |
| Sardaigne | Sardaigne | — |
| Savone | A_CHERCHER | NIL |
| Tanaro | Tanaro | Tanaro |
| vallées inférieures | — | NIL |
| île d'Albenga | — | île Gallinara |

</details>

### XIVe BULLETIN. (1807-01-14)

**Texte**

> Ce général semble accuser son collègue le général Buxhowden ; il dit qu'il était à Makow. Comment pouvait-il ignorer que le général Buxhowden était allé jusqu'à Golymin, où il avait été battu ? Il prétend avoir remporté une victoire, et cependant il était en pleine retraite à dix heures du soir, et cette retraite fut si précipitée qu'il abandonna ses blessés. Qu'il nous montre une seule pièce de canon, un seul drapeau français, un seul prisonnier, hormis douze ou quinze hommes isolés qui peuvent avoir été pris par les Cosaques sur les derrières de l'armée, tandis que nous pouvons lui montrer six mille prisonniers, deux drapeaux qu'il a perdus près de Pulstuk, et trois mille blessés qu'il a abandonnés dans sa fuite. Il dit encore qu'il a eu contre lui le grand-duc de Berg et le maréchal Davoust, tandis qu'il n'a eu affaire qu'à la division Suchet, du corps du maréchal Lannes. Le dix-septième régiment d'infanterie légère, le trente-quatrième de ligne, le soixante-quatrième et le quatre-vingt-huitième sont les seuls régiments qui se soient battus contre lui. Il faut qu'il ait bien peu réfléchi sur la position de Pulstuk, pour supposer que les Français voulaient s'emparer de cette ville. Elle est dominée à portée de pistolet.

**Lecture simple (gpt-6-luna)**

```mermaid
flowchart LR
  n0["général Buxhowden<br/><i>Frédéric de Buxhoeveden</i>"]
  n1["Golymin<br/><i>à chercher : Gołymin</i>"]
  n0 -->|"se rend jusqu’à"| n1
  n0 -->|"est battu à"| n1
  n2["Ce général<br/><i>à chercher : général russe non identifié</i>"]
  n3["Makow<br/><i>à chercher : Maków Mazowiecki</i>"]
  n2 -->|"se trouve à"| n3
  n4["le grand-duc de Berg<br/><i>à chercher : Joachim Murat</i>"]
  n4 -->|"combat contre"| n2
  n5["le maréchal Davoust<br/><i>Louis-Nicolas Davout</i>"]
  n5 -->|"combat contre"| n2
  n6["division Suchet<br/><i>Louis-Gabriel Suchet</i>"]
  n6 -->|"combat contre"| n2
  n7["maréchal Lannes<br/><i>Jean Lannes</i>"]
  n6 -->|"appartient au corps de"| n7
  n8["dix-septième régiment d'infanterie légère<br/><i>à chercher : 17e régiment d'infanterie légère</i>"]
  n8 -->|"se bat contre"| n2
  n9["trente-quatrième de ligne<br/><i>à chercher : 34e régiment d'infanterie de ligne</i>"]
  n9 -->|"se bat contre"| n2
  n10["soixante-quatrième<br/><i>à chercher : 64e régiment d'infanterie de ligne</i>"]
  n10 -->|"se bat contre"| n2
  n11["quatre-vingt-huitième<br/><i>à chercher : 88e régiment d'infanterie de ligne</i>"]
  n11 -->|"se bat contre"| n2
  n12["Pulstuk<br/><i>à chercher : Pułtusk</i>"]
  n2 -->|"perd des drapeaux près de"| n12
```

**Lecteur outillé (gpt-4.1)**

```mermaid
flowchart LR
  n0["général Buxhowden<br/><i>Frédéric de Buxhoeveden</i>"]
  n1["Makow<br/><i>Maków Mazowiecki</i>"]
  n0 -->|"se trouve à"| n1
  n2["Golymin<br/><i>Gołymin</i>"]
  n0 -->|"se rend à"| n2
  n3["grand-duc de Berg<br/><i>Joachim Murat</i>"]
  n0 -->|"affronte"| n3
  n4["maréchal Davoust<br/><i>Louis-Nicolas Davout</i>"]
  n0 -->|"affronte"| n4
  n5["division Suchet<br/><i>NIL</i>"]
  n0 -->|"affronte"| n5
  n6["maréchal Lannes<br/><i>Jean Lannes</i>"]
  n5 -->|"appartient à"| n6
  n7["quatre-vingt-huitième<br/><i>88e régiment d'infanterie de ligne</i>"]
  n0 -->|"affronte"| n7
  n8["Pulstuk<br/><i>Pułtusk</i>"]
  n0 -->|"perd des drapeaux à"| n8
  n9["Alle<br/><i>Alle</i>"]
  n8 -->|"proximité géographique"| n9
```

<details><summary>Identités retenues</summary>

| Forme dans la lettre | gpt-6-luna | gpt-4.1 outillé |
|---|---|---|
| Alle | — | Alle |
| Ce général | A_CHERCHER | — |
| division Suchet | Louis-Gabriel Suchet | NIL |
| dix-septième régiment d'infanterie légère | A_CHERCHER | 17e régiment d'infanterie légère |
| Golymin | A_CHERCHER | Gołymin |
| grand-duc de Berg | — | Joachim Murat |
| général Buxhowden | Frédéric de Buxhoeveden | Frédéric de Buxhoeveden |
| le grand-duc de Berg | A_CHERCHER | — |
| le maréchal Davoust | Louis-Nicolas Davout | — |
| Makow | A_CHERCHER | Maków Mazowiecki |
| maréchal Davoust | — | Louis-Nicolas Davout |
| maréchal Lannes | Jean Lannes | Jean Lannes |
| Pulstuk | A_CHERCHER | Pułtusk |
| quatre-vingt-huitième | A_CHERCHER | 88e régiment d'infanterie de ligne |
| soixante-quatrième | A_CHERCHER | 64e régiment d'infanterie |
| trente-quatrième de ligne | A_CHERCHER | 34e régiment d'infanterie |

</details>

### 16755. AU GÉNÉRAL CLARKE, DUC DE FELTRE, (1810-08-04)

**Texte**

> Trianon, 4 août 1810. Monsieur le Duc de Feltre, je viens de lire avec attention votre rapport du premier août sur les travaux extraordinaires du génie. Je vois que les fonds que j'ai accordés pour le fort de Bath seront dépensés au quinze août. Faites-moi connaître ce que j'ai accordé, ce qu'on a dû faire, et ce qu'il serait encore possible de faire pour améliorer ce fort important. Je désire qu'on profite des mois de septembre, octobre et novembre pour continuer ces travaux. Je ne veux pas dépenser plus de cinquante mille francs pour les camps de Westkappelle, dans l'île de Walcheren. Il faut ne laisser que le nombre d'hommes nécessaires pour ces camps. Accordez les trente mille francs demandés pour mettre la place de Zierikzee en état de défense; ce qui, avec les dix mille francs que j'ai déjà donnés, fera quarante mille francs. Je ne prends pas de décret pour cela, parce que cette dépense sera régularisée après. Je suppose qu'au conseil du mois de novembre on me remettra les plans des travaux que j'ai à y faire, afin que la dépense soit entièrement complétée pour l'année prochaine. Je désire que vous donniez des ordres et des instructions au corps du génie pour qu'on puisse me faire connaître, au conseil de novembre prochain, ce qu'il y a à faire au fort Impérial de l'île de Cadzand pour lui donner toute la force possible, de sorte que cette belle batterie, qui défend l'entrée de l'Escaut et que mon intention est encore d'augmenter de huit pièces de 48, soit non-seulement […]

**Lecture simple (gpt-6-luna)**

```mermaid
flowchart LR
  n0["Napoléon"]
  n1["le Duc de Feltre<br/><i>à chercher : Henri-Jacques-Guillaume Clarke</i>"]
  n0 -->|"demande un compte rendu"| n1
  n2["fort de Bath<br/><i>à chercher : Fort Bath</i>"]
  n0 -->|"accorde des fonds"| n2
  n3["la place de Zierikzee<br/><i>à chercher : Zierikzee</i>"]
  n0 -->|"accorde des fonds"| n3
  n4["camps de Westkappelle<br/><i>à chercher : Westkapelle</i>"]
  n0 -->|"limite les dépenses"| n4
  n5["corps du génie<br/><i>à chercher : Corps du génie</i>"]
  n1 -->|"donne des instructions"| n5
  n6["fort Impérial<br/><i>à chercher : Fort Impérial de Cadzand</i>"]
  n0 -->|"veut augmenter l'armement"| n6
```

**Lecteur outillé (gpt-4.1)**

```mermaid
flowchart LR
  n0["Napoléon"]
  n1["clarke~Q1351083"]
  n0 -->|"donne ordre"| n1
  n2["corps du génie<br/><i>NIL</i>"]
  n1 -->|"doit donner instructions"| n2
  n3["fort Impérial de l'île de Cadzand<br/><i>NIL</i>"]
  n4["île de Cadzand<br/><i>Cadzand</i>"]
  n3 -->|"est situé sur"| n4
  n5["Westkappelle<br/><i>NIL</i>"]
  n6["île de Walcheren<br/><i>Walcheren</i>"]
  n5 -->|"est situé sur"| n6
  n7["Zierikzee<br/><i>Zierikzee</i>"]
  n7 -->|"est proche de"| n6
  n8["fort de Bath<br/><i>NIL</i>"]
  n8 -->|"est proche de"| n6
  n9["Escaut<br/><i>Escaut</i>"]
  n9 -->|"baigne"| n6
```

<details><summary>Identités retenues</summary>

| Forme dans la lettre | gpt-6-luna | gpt-4.1 outillé |
|---|---|---|
| camps de Westkappelle | A_CHERCHER | — |
| corps du génie | A_CHERCHER | NIL |
| duc de Feltre | — | Henri-Jacques-Guillaume Clarke |
| Escaut | — | Escaut |
| fort de Bath | A_CHERCHER | NIL |
| fort Impérial | A_CHERCHER | — |
| fort Impérial de l'île de Cadzand | — | NIL |
| général Clarke | — | Henri-Jacques-Guillaume Clarke |
| l'Escaut | Escaut | — |
| l'île de Cadzand | A_CHERCHER | — |
| l'île de Walcheren | A_CHERCHER | — |
| la place de Zierikzee | A_CHERCHER | — |
| le Duc de Feltre | A_CHERCHER | — |
| Trente | — | Trente |
| Trianon | A_CHERCHER | Grand Trianon |
| Westkappelle | — | NIL |
| Zierikzee | — | Zierikzee |
| île de Cadzand | — | Cadzand |
| île de Walcheren | — | Walcheren |

</details>

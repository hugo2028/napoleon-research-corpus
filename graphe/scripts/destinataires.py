"""Les destinataires des lettres et ordres de Napoléon, d'après le titre de chaque pièce (« 1974. AU GÉNÉRAL
BERTHIER. »), rattachés à Wikidata.

1. Formes de destinataire : le titre sans son numéro ni « A / AU / À », coupé à la première virgule ; on retire grade
   et civilité pour chercher le nom (« GÉNÉRAL BERTHIER » → Berthier). Pour chaque forme : nombre de pièces, première
   et dernière date.
2. Trois sortes de formes :
   - un nom (« Decrès ») : candidats Wikidata par libellé, alias ou nom de famille exact (requête du registre,
     graphe/scripts/registre.py), sinon recherche approchée ; plausibles si adulte à la première lettre et vivant à la
     dernière ; un grade militaire dans la forme exige un militaire (« général Gérard » n'est pas le peintre) ;
   - un titre ou une fonction (« prince de Neuchâtel », « roi de Naples », « ministre de la Marine ») : PAS cherché
     comme un nom ; il se résout par la date de la lettre, avec les titres et fonctions datés des personnes
     (graphe/donnees/appellations_wikipedia.json) — passe --titres ;
   - un collectif (« Directoire exécutif », « aux soldats ») : écarté.
3. Statut : « sûr » si un seul candidat plausible ; « contexte » si des homonymes le sont aussi (Caffarelli en Égypte
   n'est pas le Caffarelli de 1810) ; « non trouvé » sinon. Rien n'entre dans la base : la table est à relire.

Écrit graphe/donnees/destinataires.json et docs/revue_destinataires.md (tableau à relire).

    python graphe/scripts/destinataires.py [--min 5]
    python graphe/scripts/destinataires.py --titres      # résout les titres par la date, après appellations_wikipedia
"""
import argparse
import json
import re
import sqlite3
import sys
import unicodedata
import urllib.error
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import registre as R  # noqa: E402  (get, sparql, candidats_sparql, score_personne, ressemble, annee, val)

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
OUT = ROOT / "graphe" / "donnees" / "destinataires.json"
CACHE = ROOT / "graphe" / "donnees" / "destinataires_cache.json"   # réponses Wikidata déjà obtenues (reprise)
APPELLATIONS = ROOT / "graphe" / "donnees" / "appellations_wikipedia.json"
REVUE = ROOT / "docs" / "revue_destinataires.md"

CIVILITE = re.compile(r"^(?:(?:S\. ?[MAES]\.(?: ?[IR]\.)?(?: ?(?:ET )?[IR]\.)?|SA MAJESTÉ|SON ALTESSE(?: ROYALE| IMPÉRIALE)?|"
                      r"SON EXCELLENCE|L'|LE |LA |M\.|MM\.|MME|MADAME|MONSIEUR|LE |LA |CITOYEN|CITOYENNE|GÉNÉRAL(?: DE DIVISION| DE BRIGADE| EN CHEF)?|"
                      r"MARÉCHAL|AMIRAL|VICE-AMIRAL|CONTRE-AMIRAL|COLONEL|CAPITAINE|LIEUTENANT|COMMANDANT|"
                      r"CHEF DE BRIGADE|CHEF DE BATAILLON|CHEF D'ESCADRON|ADJUDANT[- ]GÉNÉRAL|COMTE|BARON|SÉNATEUR|"
                      r"CONSEILLER D'ÉTAT|CARDINAL|ARCHICHANCELIER|ARCHITRÉSORIER|SIEUR)\s+)+", re.I)
GRADE = re.compile(r"\b(GÉNÉRAL|MARÉCHAL|AMIRAL|VICE-AMIRAL|CONTRE-AMIRAL|COLONEL|CAPITAINE|CHEF DE|ADJUDANT)", re.I)
TITRE = re.compile(r"^(?:S\. ?M\. |SA MAJESTÉ )?(?:ROI|REINE|EMPEREUR|IMPÉRATRICE|PRINCE|PRINCESSE|DUC|DUCHESSE|"
                   r"GRAND-DUC|GRANDE-DUCHESSE|ARCHIDUC|ARCHIDUCHESSE|VICE-ROI|ÉLECTEUR|PAPE|SAINT-PÈRE|SULTAN|"
                   r"PACHA|BEY|SCHAH|SHAH|MINISTRE|DIRECTEUR GÉNÉRAL|GOUVERNEUR|PRÉFET|AMBASSADEUR|GRAND[- ]JUGE|"
                   r"GRAND[- ]MARÉCHAL|GRAND[- ]ÉCUYER|GRAND[- ]VENEUR|MAJOR GÉNÉRAL|INTENDANT|COMMANDANT D|"
                   r"PREMIER CONSUL|CONSUL|ARCHICHANCELIER|ARCHITRÉSORIER|PRINCE-PRIMAT|LANDAMMAN|DOGE|DEY|IMAM|"
                   r"PRÉSIDENT|CHEF D'ÉTAT-MAJOR|GRAND[- ]AMIRAL|CONNÉTABLE|VICE-CONNÉTABLE)\b", re.I)
COLLECTIF = re.compile(r"^(?:LES |DES |SOLDATS|ARMÉE|DIRECTOIRE|CONSEIL|SÉNAT|CORPS|TRIBUNAT|DÉPUTATION|HABITANTS|"
                       r"PEUPLE|PEUPLES|MEMBRES|COMMISSAIRES|ADMINISTRATEURS|ADMINISTRATION|MUNICIPALITÉ|"
                       r"RÉPUBLIQUE|COMMISSION|CHAMBRE|ÉVÊQUES|CHEIKS|CHEIKHS|DIVAN|MARINS|OFFICIERS|"
                       r"COMITÉ|ASSEMBLÉE|GARDE|COUR|CHAPITRE|CLERGÉ|NOTABLES|FRANÇAIS|ÉTATS|BATAVES|GÉNÉRAUX)\b", re.I)


PRENOMS = {"joseph", "jerome", "louis", "eugene", "lucien", "elisa", "pauline", "caroline", "hortense", "joachim",
           "charles", "francois", "ferdinand", "alexandre", "frederic", "maximilien", "guillaume", "camille",
           "napoleon", "jean", "pierre", "marie", "catherine", "auguste", "leopold", "gustave"}
# prénoms usuels : un mot seul après un titre (« ROI JOSEPH ») n'est pas un nom de famille


def plier(s):
    s = unicodedata.normalize("NFKD", (s or "").lower().replace("’", "'"))
    return re.sub(r"\s+", " ", "".join(c for c in s if not unicodedata.combining(c))).strip()


def forme_de(titre):
    """« 18680. AU GÉNÉRAL CLARKE, DUC DE FELTRE, » → « GÉNÉRAL CLARKE » ; None si ce n'est pas une adresse."""
    t = re.sub(r"^\s*\d+\s*[.\-]?\s*", "", titre or "").strip()
    m = re.match(r"(?:A|À|AU|AUX)\s+(.+)", t)
    if not m or t.upper().startswith("AUX "):
        return None                                         # « aux généraux Kilmaine, Augereau » : plusieurs
    reste = re.sub(r"(^|\s)L'", r"\1L' ", m.group(1))          # « L'IMPÉRATRICE » → « L' IMPÉRATRICE »
    reste = re.sub(r"^M\s*[:,.]+\s*", "M. ", reste)              # OCR : « M: MOLLIEN », « M, DE CHAMPAGNY »
    civ = CIVILITE.match(reste)                             # « M. TALLEYRAND » : le point de M. n'est pas une fin
    tete = civ.group(0) if civ else ""
    morceaux = re.split(r"[,;:]|\.(?:\s|$)", reste[len(tete):], maxsplit=1)
    corps = morceaux[0]
    suite = (morceaux[1] if len(morceaux) > 1 else "").strip(" .,")
    # « ALEXANDRE, PRINCE DE NEUCHÂTEL », « ÉLISA, GRANDE-DUCHESSE DE TOSCANE » : un prénom seul, sans grade ni
    # civilité ; c'est le titre qui suit qui désigne la personne
    if not tete and len(corps.split()) <= 2 and TITRE.match(suite):
        corps = re.split(r"[,;:]|\.(?:\s|$)", suite, maxsplit=1)[0]
    return re.sub(r"\s+", " ", (tete + corps).strip(" .,'’")).upper() or None


def nom_propre(forme):
    """La forme sans grade ni civilité, en casse de nom (« DECRÈS » → « Decrès », « D'HAUTPOUL » → « d'Hautpoul »)."""
    n = CIVILITE.sub("", forme + " ").strip()
    n = re.sub(r"^(?:PRINCE|PRINCESSE|ROI|REINE|CONSUL|GRAND-DUC|GRANDE-DUCHESSE|DUC|DUCHESSE)\s+", "", n)
    n = " ".join(w.capitalize() if not re.match(r"^(DE|DU|DES|D'|LA|LE)$", w) else w.lower() for w in n.split())
    return re.sub(r"\bD'(\w)", lambda m: "d'" + m.group(1).upper(), n)


def lieux_connus():
    """Les formes des lieux du registre (graphe) : « À ALEXANDRIE » adresse une lettre au commandant de la place,
    sans le nommer."""
    reg = ROOT / "graphe" / "donnees" / "registre.json"
    if not reg.exists():
        return set()
    E = json.loads(reg.read_text(encoding="utf-8"))["entites"]
    return {plier(e.get("forme") or "") for e in E.values() if e.get("type") == "lieu"} | \
           {plier(e.get("nom") or "") for e in E.values() if e.get("type") == "lieu" and e.get("nom")}


LIEUX = None


def sans_particule(nom):
    """« de Champagny » → « Champagny » : Wikidata nomme souvent la personne sans « de » isolé."""
    return re.sub(r"^(?:de |d'|du )", "", nom).strip()


def sorte(forme):
    global LIEUX
    if LIEUX is None:
        LIEUX = lieux_connus()
    n = CIVILITE.sub("", forme + " ").strip()
    if COLLECTIF.match(forme) or COLLECTIF.match(n):
        return "collectif"
    if forme == n and plier(n) in LIEUX:
        return "lieu"
    if n in ("IMPÉRATRICE", "EMPEREUR", "ROI", "REINE", "PAPE", "SAINT-PÈRE"):
        return "titre"
    if TITRE.match(n):
        # « PRINCE EUGÈNE », « ROI JOSEPH », « CONSUL CAMBACÉRÈS » : un titre suivi d'un nom, pas d'un territoire
        mots = n.split()
        if len(mots) >= 2 and not re.match(r"^(DE|DU|DES|D'|DE LA|DES)$|^D'", mots[1]) \
                and not re.match(r"^(DE|DU|DES|D'.*)$", mots[-2] if len(mots) > 2 else ""):
            if not TITRE.match(" ".join(mots[1:])) and mots[1] not in ("GÉNÉRAL", "PRIMAT"):
                # « ROI JOSEPH », « PRINCE JÉRÔME » : un titre et un prénom seul, résolu comme un titre (porteurs
                # du titre dont le prénom concorde) ; « PRINCE CAMBACÉRÈS » : un nom de famille
                return "titre_prenom" if len(mots) == 2 and plier(mots[1]) in PRENOMS else "nom"
        return "titre"
    if not n or len(n) < 3:
        return "illisible"
    return "nom"


def formes(min_lettres):
    conn = sqlite3.connect(BASE)
    par = defaultdict(lambda: {"lettres": 0, "dates": []})
    for titre, date in conn.execute("SELECT title, MIN(date_iso) FROM chunks WHERE source_kind IN "
                                    "('napoleon_letter','napoleon_order') AND title IS NOT NULL "
                                    "GROUP BY title"):
        f = forme_de(titre)
        if f:
            par[f]["lettres"] += 1
            if date and re.match(r"1[78]\d\d", date):
                par[f]["dates"].append(date[:10])
    out = {}
    for f, v in par.items():
        if v["lettres"] >= min_lettres:
            d = sorted(v["dates"])
            out[f] = {"lettres": v["lettres"], "debut": d[0] if d else None, "fin": d[-1] if d else None,
                      "annees": sorted({x[:4] for x in d}), "sorte": sorte(f)}
    return out


class Cache:
    """Réponses de Wikidata déjà obtenues (graphe/donnees/destinataires_cache.json) : un lancement interrompu reprend
    où il s'était arrêté au lieu de tout redemander. Écrit après chaque lot, par remplacement d'un fichier temporaire
    (un arrêt en pleine écriture ne corrompt pas le cache). Supprimer le fichier pour tout redemander."""

    def __init__(self):
        d = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
        self.exacts = {n: [self._c(c) for c in cs] for n, cs in d.get("exacts", {}).items()}
        self.cherches = set(d.get("cherches", []))     # noms déjà demandés (avec ou sans réponse)
        self.approche = {n: [self._c(c) for c in cs] for n, cs in d.get("approche", {}).items()}
        self.fiches = d.get("fiches", {})
        self.porteurs = {f: [tuple(e) for e in es] for f, es in d.get("porteurs", {}).items()}   # --titres
        self.vie = {q: tuple(v) for q, v in d.get("vie", {}).items()}
        if d and d.get("version", 1) < 2:
            # Avant la version 2, un nom refusé pour excès de requêtes (429) était noté « cherché » sans réponse :
            # les noms sans aucun candidat sont redemandés une fois (une recherche approchée vide aussi)
            sans = {n for n in self.cherches if not self.exacts.get(n)}
            self.cherches -= sans
            self.approche = {n: cs for n, cs in self.approche.items() if cs}
            print(f"  cache v1 : {len(sans)} noms sans réponse seront redemandés une fois", flush=True)
        if d:
            print(f"  reprise : {len(self.cherches)} noms exacts, {len(self.approche)} recherches approchées, "
                  f"{len(self.fiches)} fiches, {len(self.porteurs)} titres déjà en cache", flush=True)

    @staticmethod
    def _c(c):
        return {**c, "types": set(c.get("types") or ())}

    def ecrire(self):
        tmp = CACHE.with_suffix(".tmp")
        tmp.write_text(json.dumps({"version": 2, "exacts": self.exacts, "cherches": sorted(self.cherches), "approche": self.approche,
                                   "fiches": self.fiches, "porteurs": self.porteurs, "vie": self.vie},
                                  ensure_ascii=False, default=sorted), encoding="utf-8")
        tmp.replace(CACHE)


def candidats_noms(noms_formes, cache):
    """{forme: [candidat]} pour les formes « nom » : requête exacte (registre), sinon recherche approchée."""
    noms = sorted({nom_propre(f) for f in noms_formes} | {sans_particule(nom_propre(f)) for f in noms_formes})
    # OCR : un nom avec des caractères hors d'un nom propre (chiffres, barres, guillemets) rend la requête invalide
    noms = [n for n in noms if re.fullmatch(r"[^\W\d_][\w' .-]*", n) and len(n) <= 60]
    reste = [n for n in noms if n not in cache.cherches]

    def lot(ns):
        try:
            cache.exacts.update(R.candidats_sparql(ns, "personne"))
            cache.cherches.update(ns)
        except R.TropDeRequetes as e:
            # Wikimedia limite le débit : ce n'est pas une réponse sur ces noms, ils seront redemandés à la reprise
            print(f"  {len(ns)} noms remis à plus tard (trop de requêtes) : {e}", flush=True)
        except Exception as e:                                   # noqa: BLE001
            if len(ns) > 1:                                      # coupe le lot en deux pour isoler le nom fautif
                lot(ns[: len(ns) // 2])
                lot(ns[len(ns) // 2:])
            elif isinstance(e, urllib.error.HTTPError) and e.code == 400:
                cache.cherches.add(ns[0])                        # requête refusée pour son contenu : ne pas redemander
                print(f"  écarté (requête refusée) : {ns[0]!r} ({e})", flush=True)
            else:
                print(f"  remis à plus tard (erreur réseau) : {ns[0]!r} ({e})", flush=True)
    for i in range(0, len(reste), 40):
        lot(reste[i:i + 40])
        cache.ecrire()
        print(f"  recherche exacte {len(noms) - len(reste) + min(i + 40, len(reste))}/{len(noms)}", flush=True)
    return cache.exacts


def approche(nom, cache):
    """approche_wikidata, mise en cache (une recherche refusée n'est pas gardée : elle sera redemandée)."""
    if nom not in cache.approche:
        cache.approche[nom] = approche_wikidata(nom)
        if len(cache.approche) % 20 == 0:
            cache.ecrire()
    return cache.approche[nom]


def approche_wikidata(nom):
    """Recherche approchée (orthographe ancienne, OCR) parmi les humains : candidats qui ressemblent au nom."""
    r = R.get({"action": "query", "list": "search", "srsearch": f"{nom} haswbstatement:P31=Q5",
               "srlimit": 7, "srnamespace": 0, "format": "json"})
    ids = [h["title"] for h in r.get("query", {}).get("search", [])]
    if not ids:
        return []
    d = R.get({"action": "wbgetentities", "ids": "|".join(ids), "props": "claims|sitelinks|labels|aliases",
               "languages": "fr|en", "format": "json"}).get("entities", {})
    out = []
    for rang, q in enumerate(ids):
        e = d.get(q) or {}
        if not R.ressemble(nom, e):
            continue
        cl = e.get("claims", {})
        ne = R.annee(R.val(cl, "P569"))
        if not ne or not 1700 <= ne <= 1810:
            continue
        out.append({"qid": q, "liens": len(e.get("sitelinks") or {}), "ne": ne, "mort": R.annee(R.val(cl, "P570")),
                    "domaine": int(bool(cl.get("P410") or cl.get("P241") or cl.get("P39"))),
                    "militaire": int(bool(cl.get("P410") or cl.get("P241"))), "types": set(), "rang": rang})
    return out


def fiches(qids, cache=None):
    """Fiches courtes des personnes ; avec un cache, seules les fiches manquantes sont demandées."""
    qids = sorted(set(qids))
    deja = {q: cache.fiches[q] for q in qids if cache and q in cache.fiches}
    manque = [q for q in qids if q not in deja]
    det = {}
    for i in range(0, len(manque), 50):
        det.update(R.get({"action": "wbgetentities", "ids": "|".join(manque[i:i + 50]),
                          "props": "labels|descriptions|claims|sitelinks", "languages": "fr|en",
                          "format": "json"}).get("entities", {}))
        if cache:
            cache.fiches.update(_fiches(det))
            cache.ecrire()
            print(f"  fiches {len(deja) + min(i + 50, len(manque))}/{len(qids)}", flush=True)
    return {**deja, **_fiches(det)}


def _fiches(det):
    out = {}
    for q, d in det.items():
        lab, desc, cl = d.get("labels", {}), d.get("descriptions", {}), d.get("claims", {})
        notices = " ".join(x.get("value", "") for x in desc.values())
        out[q] = {"qid": q, "nom": (lab.get("fr") or lab.get("en") or {}).get("value"),
                  "notice": (desc.get("fr") or desc.get("en") or {}).get("value", ""),
                  # Français : nationalité (P27 France, royaume, Républiques, Empire) ou notice qui le dit
                  "francais": bool({(c.get("mainsnak", {}).get("datavalue", {}).get("value") or {}).get("id")
                                    for c in cl.get("P27", [])} & {"Q142", "Q70972", "Q58296", "Q58186", "Q71084",
                                                                    "Q212429", "Q1352388"})
                              or bool(re.search(r"\bfran[cç]ais|\bFrench\b", notices, re.I)),
                  "naissance": R.annee(R.val(cl, "P569")), "mort": R.annee(R.val(cl, "P570")),
                  "portrait": R.val(cl, "P18"), "wikipedias": len(d.get("sitelinks") or {})}
    return out


def rattacher(min_lettres):
    F = formes(min_lettres)
    a_chercher = [f for f, v in F.items() if v["sorte"] == "nom"]
    print(f"{len(F)} formes d'au moins {min_lettres} pièces : "
          + ", ".join(f"{s} {sum(1 for v in F.values() if v['sorte'] == s)}"
                      for s in ("nom", "titre", "collectif", "illisible")), flush=True)
    cache = Cache()
    exacts = candidats_noms(a_chercher, cache)
    for n_f, f in enumerate(a_chercher, 1):
        if n_f % 25 == 0:
            print(f"  formes examinées {n_f}/{len(a_chercher)} ({len(cache.approche)} recherches approchées)",
                  flush=True)
        v, nom = F[f], nom_propre(f)
        prem = int(v["debut"][:4]) if v["debut"] else None
        der = int(v["fin"][:4]) if v["fin"] else None
        grade = bool(GRADE.search(f))
        notes, vus = [], set()

        def plausible(c):
            """Adulte (20 ans) à la première lettre ; pas né 80 ans avant sans date de mort."""
            if prem and c.get("ne") and (c["ne"] > prem - 20 or (not c.get("mort") and c["ne"] < prem - 80)):
                return None
            return R.score_personne(c, prem, der)
        for c in exacts.get(nom, []) + (exacts.get(sans_particule(nom), []) if sans_particule(nom) != nom else []):
            if c["qid"] in vus or (grade and not c.get("militaire")):
                continue
            vus.add(c["qid"])
            sc = plausible(c)
            if sc is not None:
                notes.append((round(sc, 2), c["qid"]))
        if not notes:
            try:
                proches = approche(nom, cache)
            except Exception as e:                               # noqa: BLE001
                print(f"  recherche approchée refusée pour {nom!r} : {e}", flush=True)
                proches = []
            for c in proches:
                if c["qid"] in vus or (grade and not c.get("militaire")):
                    continue
                vus.add(c["qid"])
                sc = plausible(c)
                if sc is not None:
                    notes.append((round(sc - 1.0 - 0.3 * c["rang"], 2), c["qid"]))   # moins sûr qu'un nom exact
        notes.sort(reverse=True)
        v["nom_cherche"] = nom
        v["candidats"] = notes[:6]
    cache.ecrire()
    # Reclassement : un destinataire de Napoléon est presque toujours français ou déjà connu du graphe ; il a un
    # nom (pas une entité sans libellé) ; il est adulte (20 ans) à la première lettre
    det = fiches([q for v in F.values() for _, q in v.get("candidats", [])], cache)
    reg = ROOT / "graphe" / "donnees" / "registre.json"
    connus = {e.get("qid") for e in json.loads(reg.read_text(encoding="utf-8"))["entites"].values()} if reg.exists() else set()
    for v in F.values():
        if "candidats" not in v:
            continue
        prem = int(v["debut"][:4]) if v.get("debut") else None
        notes = []
        for sc, q in v["candidats"]:
            d = det.get(q) or {}
            if prem and d.get("naissance") and d["naissance"] > prem - 20:
                continue
            if prem and d.get("naissance") and not d.get("mort") and d["naissance"] < prem - 80:
                continue                                  # né en 1724, mort inconnu : pas le ministre de 1806
            # la nationalité pèse plus que le graphe provisoire, qui peut lui-même s'être trompé d'homonyme
            sc += (3.0 if d.get("francais") else 0) + (1.0 if q in connus else 0) - (3.0 if not d.get("nom") else 0)
            notes.append((round(sc, 2), q))
        notes.sort(reverse=True)
        v["candidats"] = notes[:4]
        homonymes = [q for sc, q in notes[1:4] if notes[0][0] - sc < 1.5]
        v["statut"] = "non trouvé" if not notes else "contexte" if homonymes else "sûr"
    for v in F.values():
        if v.get("candidats"):
            v["personne"] = det.get(v["candidats"][0][1])
            v["homonymes"] = [det.get(q) for sc, q in v["candidats"][1:] if v["candidats"][0][0] - sc < 1.5]
    OUT.write_text(json.dumps({"source": "titres des pièces (napoleon_clean.sqlite) + Wikidata",
                               "statut": "à relire : rien n'entre dans la base sans accord", "formes": F},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    revue(F)


def appellations_datees():
    """{appellation pliée: [(qid, nom, début, fin)]} : titres et fonctions datés (Wikipédia, encadré)."""
    if not APPELLATIONS.exists():
        return {}
    A = json.loads(APPELLATIONS.read_text(encoding="utf-8"))["personnes"]
    mois = {m: i for i, m in enumerate(["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
                                        "septembre", "octobre", "novembre", "décembre"], 1)}

    def iso(s):
        s = (s or "").split(";")[0].strip()
        m = re.search(r"(\d{1,2})(?:er)? (\w+) (\d{4})", s)
        if m and m.group(2).lower() in mois:
            return f"{m.group(3)}-{mois[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"
        m = re.search(r"(\d{1,2}) (\d{1,2}) (\d{4})", s)
        if m:
            return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
        m = re.search(r"\b(1[78]\d\d)\b", s)
        return m.group(1) if m else None

    idx = defaultdict(list)
    for q, p in A.items():
        for f in p.get("fonctions") or []:
            for morceau in re.split(r"\s;\s|, | et ", f["fonction"]):
                if morceau.strip():
                    idx[plier(morceau)].append((q, p["nom"], iso(f.get("debut")), iso(f.get("fin")), "fonction"))
        for t in p.get("titres") or []:
            ans = (t.get("titulaire") or {}).get("annees") or []
            idx[plier(t["titre"])].append((q, p["nom"], None, None, "titre"))
    return idx


PARTICULES = {"de", "d", "du", "des", "la", "le", "les", "et", "l"}


def mots_titre(s):
    """Les mots qui comptent d'une appellation pliée : « grand-duc de cleves et de berg » → {grand-duc, cleves, berg}."""
    return {m for m in re.split(r"[\s']+", s) if m and m not in PARTICULES}


def variantes(forme):
    """Libellés Wikidata possibles d'une forme en capitales : « ROI DE NAPLES » → « roi de Naples », « Roi de Naples » ;
    « MINISTRE DES RELATIONS EXTÉRIEURES » → « ministre des Relations extérieures »… Un titre seul (« L'IMPÉRATRICE »)
    s'entend de la cour de France : « impératrice des Français »."""
    n = CIVILITE.sub("", forme + " ").strip().lower()
    if " " not in n:
        n += " des français"
    mots = n.split(" ")

    def cap(m):
        return "d'" + m[2:].capitalize() if m.startswith("d'") and len(m) > 2 else m.capitalize()
    tous = [mots[0]] + [m if m in PARTICULES else cap(m) for m in mots[1:]]
    premier = [mots[0]]
    fait = False
    for m in mots[1:]:
        if not fait and m not in PARTICULES:
            premier.append(cap(m))
            fait = True
        else:
            premier.append(m)
    out = set()
    for v in (tous, premier):
        s = " ".join(v)
        out |= {s, s[:1].upper() + s[1:]}
    return sorted(out)


VIE = {}     # qid → (naissance, mort) des porteurs trouvés sur Wikidata


def famille_napoleon():
    """La famille de Napoléon (Q517) d'après Wikidata : frères et sœurs, enfants, épouses, enfants des épouses
    (Eugène, Hortense), conjoints des frères et sœurs (Murat), parents. « PRINCE JOSEPH », « PRINCE EUGÈNE » : un
    titre et un prénom seul désignent quelqu'un de la famille."""
    req = """SELECT DISTINCT ?p WHERE {
      { wd:Q517 wdt:P3373|wdt:P40|wdt:P26|wdt:P22|wdt:P25|wdt:P1038 ?p }
      UNION { wd:Q517 wdt:P26 ?e . ?e wdt:P40 ?p }
      UNION { wd:Q517 wdt:P3373 ?s . ?s wdt:P26 ?p }
      UNION { wd:Q517 wdt:P3373 ?s . ?s wdt:P40 ?p } }"""
    return sorted({b["p"]["value"].rsplit("/", 1)[1] for b in R.sparql(req)})


def porteurs_wikidata(formes_titres, cache=None):
    """{forme: [(qid, nom, début, fin, 'wikidata')]} : qui a occupé cette fonction (P39) ou porté ce titre (P97)
    d'après Wikidata, avec ses dates ; personnes nées entre 1700 et 1810. Avec un cache, les formes déjà demandées
    ne le sont plus (un lot refusé n'est pas gardé)."""
    out = defaultdict(list)
    formes_titres = list(formes_titres)
    if cache:
        for f in formes_titres:
            if f in cache.porteurs:
                out[f] = list(cache.porteurs[f])
        VIE.update({q: v for q, v in cache.vie.items()})
        formes_titres = [f for f in formes_titres if f not in cache.porteurs]
    # Un ministre à qui Napoléon écrit est un ministre français : la fonction doit être celle de la France
    # (pays P17 ou juridiction P1001 : France, royaume, Républiques, Empire) ; un roi ou un électeur, non
    ministres = [f for f in formes_titres if CIVILITE.sub("", f + " ").strip().startswith("MINISTRE")]
    autres = [f for f in formes_titres if f not in ministres]
    lots = [(autres[i:i + 8], "") for i in range(0, len(autres), 8)] + \
           [(ministres[i:i + 8], "?pos wdt:P17|wdt:P1001 ?pays . VALUES ?pays { wd:Q142 wd:Q58296 wd:Q70972 "
                                 "wd:Q58186 wd:Q71084 wd:Q212429 wd:Q1352388 }")
            for i in range(0, len(ministres), 8)]
    for n_lot, (lot, france) in enumerate(lots, 1):
        vals, de_quelle = [], {}
        for f in lot:
            for v in variantes(f):
                lit = v.replace('"', "")
                vals.append(f'"{lit}"@fr')
                de_quelle.setdefault(lit, set()).add(f)
        req = f"""SELECT ?l ?p ?pLabel ?debut ?fin (YEAR(?n) AS ?ne) (YEAR(?m) AS ?mort) WHERE {{
          VALUES ?l {{ {" ".join(vals)} }}
          ?pos rdfs:label|skos:altLabel ?l . {france}
          {{ ?p p:P39 ?st . ?st ps:P39 ?pos . }} UNION {{ ?p p:P97 ?st . ?st ps:P97 ?pos . }}
          ?p wdt:P569 ?n . FILTER(YEAR(?n) >= 1700 && YEAR(?n) <= 1810)
          OPTIONAL {{ ?st pq:P580 ?debut }} OPTIONAL {{ ?st pq:P582 ?fin }} OPTIONAL {{ ?p wdt:P570 ?m }}
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "fr,en". }} }}"""
        try:
            rep = R.sparql(req)
        except Exception as e:                                       # noqa: BLE001
            print(f"  wikidata {lot} : {e}", flush=True)
            continue
        for b in rep:
            lit = b["l"]["value"]
            q = b["p"]["value"].rsplit("/", 1)[1]
            d = lambda k: b[k]["value"][:10] if k in b and b[k]["value"][:1] in "12" else None   # noqa: E731
            an = lambda k: int(b[k]["value"]) if k in b and b[k]["value"].isdigit() else None   # noqa: E731
            VIE[q] = (an("ne"), an("mort"))
            for f in de_quelle.get(lit, ()):
                ent = (q, b.get("pLabel", {}).get("value") or q, d("debut"), d("fin"), "wikidata")
                if ent not in out[f]:
                    out[f].append(ent)
        if cache:
            for f in lot:
                cache.porteurs[f] = list(out.get(f, []))
            cache.vie.update({e[0]: VIE[e[0]] for f in lot for e in out.get(f, []) if e[0] in VIE})
            cache.ecrire()
        print(f"  titres sur Wikidata : lot {n_lot}/{len(lots)}", flush=True)
    return out


def resoudre_titres():
    """Les formes « titre », lettre par lettre : la personne qui porte ce titre ou cette fonction à cette date.

    Porteurs : fonctions et titres de l'encadré Wikipédia des personnes déjà lues (appellations_wikipedia.json) et,
    pour chaque forme, les titulaires que donne Wikidata (P39, P97) avec leurs dates. Une forme désigne le porteur si
    tous ses mots comptent dans l'appellation (« grand-duc de Berg » ⊂ « grand-duc de Clèves et de Berg »). À une date
    donnée : les porteurs datés qui couvrent la date ; à défaut seulement, ceux dont le titre n'est pas daté. Entre
    plusieurs, celui à qui Napoléon écrit le plus par ailleurs (sous son nom), s'il l'emporte nettement."""
    D = json.loads(OUT.read_text(encoding="utf-8"))
    F, idx = D["formes"], appellations_datees()
    conn = sqlite3.connect(BASE)
    lettres = defaultdict(list)
    for titre, date in conn.execute("SELECT title, MIN(date_iso) FROM chunks WHERE source_kind IN "
                                    "('napoleon_letter','napoleon_order') AND title IS NOT NULL GROUP BY title"):
        f = forme_de(titre)
        if f in F and F[f]["sorte"] in ("titre", "titre_prenom"):
            lettres[f].append((date or "")[:10])
    A = json.loads(APPELLATIONS.read_text(encoding="utf-8"))["personnes"] if APPELLATIONS.exists() else {}
    # lettres écrites à chaque personne sous son nom : départage les porteurs d'un même titre
    poids = defaultdict(int)
    for v in F.values():
        if v["sorte"] == "nom" and v.get("statut") == "sûr" and v.get("personne"):
            poids[v["personne"]["qid"]] += v["lettres"]
    wd = porteurs_wikidata([f for f, v in F.items() if v["sorte"] == "titre"], Cache())
    D["famille_napoleon"] = famille = famille_napoleon()
    index_mots = [(mots_titre(k), es) for k, es in idx.items()]

    def couvre(p, d):
        return (not p[2] or not d or p[2] <= d) and (not p[3] or not d or d <= p[3] + "-12-31"[len(p[3]) - 4:])

    def vivant(q, d):
        """Adulte et en vie à la date de la lettre (quand Wikidata donne les années)."""
        ne, mort = VIE.get(q, (None, None))
        a = int(d[:4]) if d[:4].isdigit() else None
        return not a or ((not ne or ne <= a - 18) and (not mort or mort >= a))

    for f, v in F.items():
        if v["sorte"] not in ("titre", "titre_prenom"):
            continue
        cle = plier(CIVILITE.sub("", f + " ").strip())
        porteurs = []
        if v["sorte"] == "titre_prenom":
            # « ROI JOSEPH » : les personnes de ce prénom qui ont porté un titre de ce rang ou d'un rang de souverain
            # (« PRINCE JOSEPH » est Joseph Bonaparte, roi ensuite ; jamais un duc ou un ministre du même prénom)
            rang, prenom = cle.split(" ", 1)
            # « ROI JOSEPH » : un roi ; « PRINCE JOSEPH » : un prince, ou celui qui sera roi ou vice-roi
            rangs = r"(roi|reine)\b" if rang in ("roi", "reine") else \
                r"(roi|reine|vice-roi|prince|princesse|grand-duc|grande-duchesse)\b"
            for q, p in A.items():
                noms = [p.get("nom") or ""] + (p.get("noms_en_gras") or [])
                if not any(plier(n).split(" ")[:1] == [prenom] for n in noms if n):
                    continue
                porteurs += [e for k, es in idx.items() if re.match(rangs, k) for e in es if e[0] == q]
            if any(p[0] in famille for p in porteurs):
                porteurs = [p for p in porteurs if p[0] in famille]     # la famille d'abord
        else:
            # « prince de Neuchâtel et de Wagram » : deux titres ; le rang du premier vaut pour le second
            parts = re.split(r" et (?=de |d'|du )", cle)
            rang = parts[0].split(" ")[0]
            parts = [parts[0]] + [p if p.split(" ")[0] not in ("de", "du") and not p.startswith("d'")
                                  else f"{rang} {p}" for p in parts[1:]]
            for part in ([] if cle.startswith("ministre") else parts):   # ministres : fonctions françaises seules
                m_forme = mots_titre(part)
                for mots, es in index_mots:
                    if m_forme and m_forme <= mots and len(mots - m_forme) <= 3:
                        porteurs += es
            porteurs += wd.get(f, [])
        porteurs = list(dict.fromkeys(porteurs))
        repart = defaultdict(int)
        for d in lettres.get(f, []):
            vifs = [p for p in porteurs if vivant(p[0], d)]
            # Daté = avec un début ; une fonction sans début (« jusqu'en 1814 ») ne date rien. Qui a une entrée datée
            # pour ce titre n'est jamais repris par une entrée non datée (Joseph, roi de Naples de 1806 à 1808, n'est
            # pas le roi de Naples de 1802)
            avec_dates = {p[0] for p in porteurs if p[2]}
            dates_ok = [p for p in vifs if p[2] and couvre(p, d)]
            # Succession : entre porteurs datés, celui qui a pris le titre le plus récemment avant la lettre (Murat
            # roi de Naples en 1808, même si la fin du règne de Joseph manque) ; une personne prise une fois
            if len({p[0] for p in dates_ok}) > 1 and all(p[2] for p in dates_ok):
                recent = max(p[2] for p in dates_ok)
                dates_ok = [p for p in dates_ok if p[2] == recent]
            ok = {p[0]: p[1] for p in dates_ok} or {p[0]: p[1] for p in vifs if not p[2] and p[0] not in avec_dates
                                                    and (not p[3] or d <= p[3] + "-12-31"[len(p[3]) - 4:])}
            if not ok and v["sorte"] == "titre_prenom":
                ok = {p[0]: p[1] for p in porteurs}       # le prénom désigne la personne, même avant son titre
            if len(ok) > 1 and v["sorte"] == "titre":
                classes = sorted(ok, key=lambda q: -poids[q])
                if poids[classes[0]] >= 3 * max(1, poids[classes[1]]):
                    ok = {classes[0]: ok[classes[0]]}
            noms = sorted(set(ok.values()))
            repart[noms[0] if len(noms) == 1 else ("plusieurs : " + ", ".join(noms[:4]) + (f" (+{len(noms) - 4})"
                                                                                         if len(noms) > 4 else "")
                                                    if noms
                                                    else "aucun porteur trouvé à cette date")] += 1
        v["porteurs"] = [{"qid": p[0], "nom": p[1], "debut": p[2], "fin": p[3], "source": p[4],
                          "naissance": VIE.get(p[0], (None, None))[0], "mort": VIE.get(p[0], (None, None))[1]}
                         for p in porteurs]
        v["repartition"] = dict(sorted(repart.items(), key=lambda x: -x[1]))
    OUT.write_text(json.dumps(D, ensure_ascii=False, indent=1), encoding="utf-8")
    revue(F)


_TABLE = None


def proposer(titre: str, date: str) -> dict | None:
    """Pour le lecteur du graphe : le destinataire probable d'une pièce d'après son titre et sa date, À VÉRIFIER
    par l'agent (formule d'adresse, contenu). None si la forme n'est pas dans la table.
    {forme, statut ('sûr' | 'contexte' | 'non trouvé'), personnes: [{qid, nom, naissance, mort, notice?}], raison}"""
    global _TABLE
    if _TABLE is None:
        _TABLE = json.loads(OUT.read_text(encoding="utf-8"))["formes"] if OUT.exists() else {}
    f = forme_de(titre)
    v = _TABLE.get(f) if f else None
    if not v or v["sorte"] in ("collectif", "illisible", "lieu"):
        return None
    garde = lambda p: {k: p.get(k) for k in ("qid", "nom", "naissance", "mort", "notice") if p and p.get(k)}  # noqa: E731
    if v["sorte"] == "nom":
        pers = [garde(p) for p in [v.get("personne")] + (v.get("homonymes") or []) if p]
        return {"forme": f, "statut": v.get("statut", "non trouvé"), "personnes": pers,
                "raison": "nom du titre rattaché à Wikidata (adulte et en vie aux dates des lettres ; homonymes "
                          "plausibles listés)"}
    d = (date or "")[:10]
    a = int(d[:4]) if d[:4].isdigit() else None
    P = v.get("porteurs") or []
    vif = lambda p: not a or ((not p.get("naissance") or p["naissance"] <= a - 18)   # noqa: E731
                              and (not p.get("mort") or p["mort"] >= a))
    fin_ok = lambda p: not p.get("fin") or not d or d <= p["fin"] + "-12-31"[len(p["fin"]) - 4:]  # noqa: E731
    dates_ok = [p for p in P if vif(p) and p.get("debut") and (not d or p["debut"] <= d) and fin_ok(p)]
    if len({p["qid"] for p in dates_ok}) > 1:
        recent = max(p["debut"] for p in dates_ok)
        dates_ok = [p for p in dates_ok if p["debut"] == recent]
    avec_dates = {p["qid"] for p in P if p.get("debut")}
    choix = dates_ok or [p for p in P if vif(p) and not p.get("debut") and p["qid"] not in avec_dates and fin_ok(p)]
    if not choix and v["sorte"] == "titre_prenom":
        choix = P
    pers = list({p["qid"]: garde(p) for p in choix}.values())
    return {"forme": f, "statut": "non trouvé" if not pers else "sûr" if len(pers) == 1 else "contexte",
            "personnes": pers[:6],
            "raison": f"titre ou fonction porté à cette date ({d or 'date inconnue'}) d'après l'encadré Wikipédia et "
                      "Wikidata"}


def lien(p):
    """Lien Markdown vers la page Wikipédia en français, par l'identifiant Wikidata (stable si la page est renommée)."""
    if not p or not p.get("qid"):
        return ""
    return (f"[{p.get('nom')}](https://www.wikidata.org/wiki/Special:GoToLinkedPage/frwiki/{p['qid']}) "
            f"([{p['qid']}](https://www.wikidata.org/wiki/{p['qid']}))")


def revue(F):
    L = ["# Destinataires des lettres : table à relire", "",
         "Forme du titre de la pièce → personne Wikidata. **Rien n'entre dans la base sans accord.** "
         "« contexte » : des homonymes sont plausibles, il faudra choisir lettre par lettre. Produit par "
         "`graphe/scripts/destinataires.py`.", ""]
    for s, titre_s in (("nom", "Noms"), ("titre", "Titres et fonctions (résolus par la date de la lettre)")):
        rows = sorted(((f, v) for f, v in F.items() if v["sorte"] == s or (s == "titre" and v["sorte"] == "titre_prenom")),
                      key=lambda x: -x[1]["lettres"])
        L += [f"## {titre_s} ({len(rows)} formes, {sum(v['lettres'] for _, v in rows)} pièces)", ""]
        if s == "nom":
            L += ["| Forme | Pièces | Années | Statut | Personne | Homonymes plausibles |", "|---|---|---|---|---|---|"]
            for f, v in rows:
                p = v.get("personne") or {}
                ans = f"{v['debut'][:4] if v['debut'] else '?'}–{v['fin'][:4] if v['fin'] else '?'}"
                pers = f"{lien(p)} {p.get('naissance')}–{p.get('mort')}, {p.get('notice', '')[:50]}" if p else ""
                hom = " ; ".join(f"{lien(h)} {h.get('naissance')}–{h.get('mort')}" for h in v.get("homonymes") or [] if h)
                L.append(f"| {f} | {v['lettres']} | {ans} | {v.get('statut', '')} | {pers} | {hom} |")
        else:
            L += ["| Forme | Pièces | Années | Répartition par la date |", "|---|---|---|---|"]
            for f, v in rows:
                ans = f"{v['debut'][:4] if v['debut'] else '?'}–{v['fin'][:4] if v['fin'] else '?'}"
                rep = " ; ".join(f"{k} : {n}" for k, n in (v.get("repartition") or {}).items()) or "à résoudre (--titres)"
                L.append(f"| {f} | {v['lettres']} | {ans} | {rep} |")
        L.append("")
    autres = sorted(((f, v) for f, v in F.items() if v["sorte"] in ("collectif", "illisible", "lieu")),
                    key=lambda x: -x[1]["lettres"])
    L += [f"## Écartés : collectifs, lieux sans destinataire nommé (« À ALEXANDRIE »), illisibles "
          f"({len(autres)} formes)", "",
          ", ".join(f"{f} ({v['lettres']})" for f, v in autres), ""]
    REVUE.write_text("\n".join(L), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min", type=int, default=5)
    ap.add_argument("--titres", action="store_true")
    ap.add_argument("--revue", action="store_true", help="refait seulement le tableau à relire")
    a = ap.parse_args()
    if a.revue:
        return revue(json.loads(OUT.read_text(encoding="utf-8"))["formes"])
    if a.titres:
        return resoudre_titres()
    rattacher(a.min)
    F = json.loads(OUT.read_text(encoding="utf-8"))["formes"]
    noms = [v for v in F.values() if v["sorte"] == "nom"]
    print(f"noms : {sum(1 for v in noms if v.get('statut') == 'sûr')} sûrs, "
          f"{sum(1 for v in noms if v.get('statut') == 'contexte')} contexte, "
          f"{sum(1 for v in noms if v.get('statut') == 'non trouvé')} non trouvés → {REVUE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

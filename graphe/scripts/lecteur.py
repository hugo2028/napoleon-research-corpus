"""Niveau B du protocole (graphe/PROTOCOLE.md, § 5.2 à 5.4) : le lecteur outillé.

Un modèle lit UN document de la correspondance et interroge la base avant de rattacher chaque mention : registre
Wikidata (titres et fonctions datés), graphe du corpus, lectures déjà faites. Il termine par enregistrer_lecture,
qui vérifie chaque citation dans le texte (même tolérance que les citations du narrateur) et chaque identifiant, et
refuse la lecture avec la raison tant qu'elle n'est pas conforme. Aucun lien n'est pris des connaissances du
modèle : un lien sans citation retrouvée est rejeté.

    python graphe/scripts/lecteur.py --docs 123,456       # documents précis (identifiant du premier passage)
    python graphe/scripts/lecteur.py --essai-difficiles 6 # tirage de documents à formes ambiguës (titres, rois)
Sortie : graphe/donnees/lectures_essai.jsonl ; manifeste dans graphe/runs/.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sqlite3
import sys
import time
import unicodedata
from collections import defaultdict
from difflib import SequenceMatcher
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parents[2]
GRAPHE_DIR = ROOT / "graphe"
sys.path.insert(0, str(ROOT / "pipeline"))
from napoleon_archivist import _retrouver_citation, build_letter_index  # noqa: E402

load_dotenv(ROOT / ".env")
LETTRES = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
GRAPHE = ROOT / "data" / "rag" / "napoleon_graphe.sqlite"
REGISTRE = GRAPHE_DIR / "donnees" / "registre.json"
SORTIE = GRAPHE_DIR / "donnees" / "lectures_essai.jsonl"
CONSIGNE = GRAPHE_DIR / "prompts" / "lecteur_outille_v5.txt"     # v5 : armées, dates, géographie vérifiées
CACHE_WD = GRAPHE_DIR / "donnees" / "wikidata_lecteur.json"       # réponses de chercher_wikidata (reproductibles)
NAPOLEON_FORMES = {"bonaparte", "buonaparte", "napoleon", "napoleone", "napoleon bonaparte", "l'empereur",
                   "le premier consul", "premier consul", "napoleon buonaparte", "n"}
EVENEMENT = re.compile(r"\b(?:bataille|combat|siège|siege|journée|affaire|prise|congrès|traité|paix|armistice|"
                       r"capitulation|passage)\b", re.I)
MODELE = "gpt-4.1-mini"
MAX_ETAPES = 14
PRIX = {"gpt-4.1-mini": (0.40, 1.60), "gpt-4.1": (2.00, 8.00), "gpt-6-luna": (0.10, 0.50), "gpt-6.1-terra": (1.00, 5.00)}


def plier(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower().replace("’", "'"))
    return "".join(c for c in s if not unicodedata.combining(c)).strip()


def en_mot(forme: str, texte_plie: str) -> bool:
    f = re.escape(plier(forme)).replace(r"\ ", r"\s+")
    return bool(f) and re.search(rf"(?<![^\W_]){f}(?![^\W_])", texte_plie) is not None


def dans_periode(date: str, debut: str | None, fin: str | None) -> bool:
    """La date (YYYY-MM-DD) tombe-t-elle entre début et fin (YYYY, YYYY-MM ou YYYY-MM-DD, bornes comprises) ?
    Sans date de document, tout titre est possible."""
    d = (date or "")[:10]
    if not d:
        return True
    return (not debut or d >= debut) and (not fin or d[:len(fin)] <= fin)


class Base:
    """Ce que le lecteur peut consulter : registre, graphe du corpus, lettres, lectures déjà faites."""

    def __init__(self):
        self.reg = json.loads(REGISTRE.read_text(encoding="utf-8"))
        self.ent = {k: v for k, v in self.reg["entites"].items() if v.get("qid")}
        # Statut « contexte » (registre v3) : les homonymes plausibles sont des candidats à part entière
        # (« traun~Q664341 ») ; c'est au lecteur de choisir d'après la lettre
        for k, v in list(self.ent.items()):
            for h in v.get("homonymes") or []:
                self.ent[f"{k}~{h['qid']}"] = {**h, "statut": "contexte"}
        self.lib = dict(self.reg.get("libelles_titres", {}))
        self._completer_libelles()
        self.lc = sqlite3.connect(LETTRES)
        self.g = sqlite3.connect(GRAPHE)
        _, self.passages = build_letter_index(self.lc)
        self.lectures = []
        self.v2 = {}                                      # pièces de la v2 lues (--v2), sinon la base actuelle
        if SORTIE.exists():
            self.lectures = [json.loads(l) for l in SORTIE.read_text(encoding="utf-8").splitlines() if l.strip()]
        # Formes de chaque entité : nom, alias, formes vues dans le corpus (graphe provisoire)
        self.formes = defaultdict(set)
        for k, v in self.ent.items():
            for f in [v.get("nom") or "", *(v.get("alias") or []), v.get("forme") or ""]:
                if len(f) >= 3:
                    self.formes[k].add(f)
        for e, f in self.g.execute("SELECT entite, forme FROM formes"):
            if e in self.ent and len(f) >= 3:
                self.formes[e].add(f)
        # Entités trouvées en direct dans Wikidata par le lecteur (chercher_wikidata) : identifiants « wd:Q… »
        self.cache_wd = json.loads(CACHE_WD.read_text(encoding="utf-8")) if CACHE_WD.exists() else {}
        for r in self.cache_wd.values():
            for c in r:
                self.ent.setdefault(f"wd:{c['qid']}", {**c, "statut": "wikidata"})

    def _completer_libelles(self):
        """Libellés des titres et fonctions absents du registre (registre en cours de construction) : demandés à
        Wikidata une fois, gardés dans graphe/donnees/libelles_titres.json."""
        cache = GRAPHE_DIR / "donnees" / "libelles_titres.json"
        if cache.exists():
            self.lib.update(json.loads(cache.read_text(encoding="utf-8")))
        manquants = sorted({t["qid"] for e in self.ent.values() for t in (e.get("titres") or []) + (e.get("fonctions") or [])}
                           - set(self.lib))
        if not manquants:
            return
        sys.path.insert(0, str(GRAPHE_DIR / "scripts"))
        from registre import get   # noqa: E402  (même accès à Wikidata, même frein)
        nouveaux = {}
        for i in range(0, len(manquants), 50):
            r = get({"action": "wbgetentities", "ids": "|".join(manquants[i:i + 50]), "props": "labels|aliases",
                     "languages": "fr|en", "format": "json"})
            for q, d in r.get("entities", {}).items():
                nouveaux[q] = sorted({x["value"] for x in (d.get("labels") or {}).values()}
                                     | {a["value"] for al in (d.get("aliases") or {}).values() for a in al})
        self.lib.update(nouveaux)
        anciens = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
        cache.write_text(json.dumps({**anciens, **nouveaux}, ensure_ascii=False, indent=0), encoding="utf-8")

    def document(self, doc):
        ids = self.passages.get(doc, [doc])
        rows = [self.lc.execute("SELECT title, text, date_iso FROM chunks WHERE id=?", (i,)).fetchone() for i in ids]
        return {"doc": doc, "titre": (rows[0][0] or "").strip(), "date": rows[0][2] or "",
                "texte": "\n".join(r[1] or "" for r in rows)}

    GENERIQUES = {"duc", "duchesse", "ducs", "dux", "duke", "prince", "princesse", "comte", "comtesse", "count",
                  "marquis", "baron", "roi", "king", "reine", "ministre", "ministres", "minister", "chevalier",
                  "sénateur", "senator", "maréchal", "general", "général"}

    def titulaires(self, date, avec_inconnues=False):
        """(libellé de titre ou de fonction, entité, début, fin) valides à la date. Un libellé générique (« duc »,
        « prince ») ne désigne personne ; avec le complément du titre (« duc » + « Rivoli »), il devient précis. Un
        titre sans dates n'est rendu qu'avec avec_inconnues (dates inconnues : à confirmer par le contexte)."""
        for k, v in self.ent.items():
            for t in (v.get("titres") or []) + (v.get("fonctions") or []):
                inconnues = not t.get("debut") and not t.get("fin")
                if inconnues and not avec_inconnues:
                    continue
                if not inconnues and not dans_periode(date, t.get("debut"), t.get("fin")):
                    continue
                complement = (self.lib.get(t.get("de")) or [None])[0] if t.get("de") else None
                for l in self.lib.get(t["qid"], []):
                    precis = f"{l} de {complement}" if complement else l
                    if plier(precis) in self.GENERIQUES:
                        continue
                    yield precis, k, t.get("debut"), t.get("fin")

    # § 5.2 : candidats par script
    def candidats(self, texte, date):
        tp = plier(texte)
        out = []
        for k, fs in self.formes.items():
            vues = sorted({f for f in fs if en_mot(f, tp)}, key=len, reverse=True)
            if vues:
                out.append({"id": k, "nom": self.ent[k].get("nom"), "formes_vues": vues[:3],
                            **({"ambigu": True} if self.ent[k].get("statut") == "contexte" else {})})
        for l, k, d, f in self.titulaires(date):
            if len(l) >= 6 and en_mot(l, tp):
                out.append({"id": k, "nom": self.ent[k].get("nom"), "titre_vu": l, "depuis": d, "jusqu_a": f})
        return out

    # ── Outils ──
    def chercher_entite(self, forme, date=""):
        tp = plier(forme)
        res = []
        for k, fs in self.formes.items():
            if any(plier(f) == tp or (len(tp) >= 4 and tp in plier(f)) for f in fs):
                e = self.ent[k]
                r_ = {"id": k, "nom": e.get("nom"), "notice": e.get("notice"), "naissance": e.get("naissance"),
                      "mort": e.get("mort")}
                if e.get("lat") is not None:
                    r_["coord"] = [round(e["lat"], 2), round(e["lon"], 2)]
                if e.get("statut") == "contexte":
                    r_["ambigu"] = True
                res.append(r_)
        for l, k, d, f in self.titulaires(date):
            if plier(l) == tp or (len(tp) >= 6 and tp in plier(l)):
                res.append({"id": k, "nom": self.ent[k].get("nom"), "porte": l, "depuis": d, "jusqu_a": f})
        if not res:
            # Tolérance aux fautes de l'édition numérisée (Raraguey → Baraguey, Pulstuk → Pultusk) : nom de famille
            # ressemblant à 85 %, même initiale de longueur proche
            cible = tp.split()[-1] if tp.split() else ""
            if len(cible) >= 5:
                for k, fs in self.formes.items():
                    for f in fs:
                        m_ = plier(f).split()[-1] if plier(f).split() else ""
                        if abs(len(m_) - len(cible)) <= 2 and SequenceMatcher(None, cible, m_).ratio() >= 0.85:
                            e = self.ent[k]
                            res.append({"id": k, "nom": e.get("nom"), "notice": e.get("notice"),
                                        "naissance": e.get("naissance"), "mort": e.get("mort"),
                                        "orthographe_proche": f})
                            break
                if res:
                    return {"resultats": res[:8], "note": "aucune forme exacte : entités au nom proche (faute de "
                            "l'édition ?). Ne retiens que si le contexte le confirme"}
        if any(r_.get("ambigu") for r_ in res):
            return {"resultats": res[:12], "note": "forme ambiguë : plusieurs entités la portent ; choisis d'après la "
                    "date, le lieu d'écriture et les lieux ou personnes cités dans la même lettre, et cite l'indice"}
        return {"resultats": res[:12]} if res else {"resultats": [], "note": "absente du registre : essaie "
                "chercher_wikidata avant de conclure NIL"}

    def chercher_wikidata(self, nom, type="personne", date=""):
        """Recherche directe dans Wikidata, pour une entité absente du registre (protocole § 5.1 : Wikidata sert à
        identifier, jamais à lier). Mêmes filtres que le registre : personne née entre 1700 et 1810, lieu avec
        coordonnées et sans type exclu. Réponses gardées dans CACHE_WD : une lecture rejouée voit les mêmes."""
        cle = f"{type}|{plier(nom)}"
        if cle not in self.cache_wd:
            sys.path.insert(0, str(GRAPHE_DIR / "scripts"))
            from registre import get, fiche, TYPES_EXCLUS, TYPES_EVENEMENTS, annee, val  # noqa: E402
            r = get({"action": "wbsearchentities", "search": nom, "language": "fr", "uselang": "fr", "limit": 10,
                     "type": "item", "format": "json"})
            ids = [h["id"] for h in r.get("search", [])]
            if len(ids) < 4:
                r2 = get({"action": "wbsearchentities", "search": nom, "language": "en", "limit": 6, "type": "item",
                          "format": "json"})
                ids += [h["id"] for h in r2.get("search", []) if h["id"] not in ids]
            out = []
            if ids:
                det = get({"action": "wbgetentities", "ids": "|".join(ids[:12]),
                           "props": "labels|aliases|descriptions|claims|sitelinks", "languages": "fr|en",
                           "format": "json"}).get("entities", {})
                for q in ids[:12]:
                    d = det.get(q) or {}
                    cl = d.get("claims", {})
                    types = {(c.get("mainsnak", {}).get("datavalue", {}).get("value") or {}).get("id")
                             for c in cl.get("P31", [])}
                    if types & {"Q4167410", "Q13406463", "Q22808320"}:     # homonymie, liste, page de projet
                        continue
                    if type == "personne":
                        n = annee(val(cl, "P569"))
                        if "Q5" not in types or not n or not 1700 <= n <= 1810:
                            continue
                    elif type == "lieu":
                        if not val(cl, "P625") or types & (TYPES_EXCLUS | TYPES_EVENEMENTS):
                            continue
                    f = fiche(d, type if type in ("personne", "lieu") else "lieu", nom)
                    f["type"] = type
                    f["wikipedias"] = len(d.get("sitelinks") or {})
                    out.append({k: f[k] for k in ("qid", "type", "nom", "notice", "naissance", "mort", "lat", "lon",
                                                   "alias", "titres", "fonctions", "wikipedias") if k in f})
            self.cache_wd[cle] = out[:6]
            CACHE_WD.write_text(json.dumps(self.cache_wd, ensure_ascii=False, indent=0), encoding="utf-8")
            for c in self.cache_wd[cle]:
                self.ent.setdefault(f"wd:{c['qid']}", {**c, "statut": "wikidata"})
        res = [{"id": f"wd:{c['qid']}", "nom": c.get("nom"), "notice": c.get("notice"), "naissance": c.get("naissance"),
                "mort": c.get("mort"), "wikipedias": c.get("wikipedias"),
                **({"coord": [round(c["lat"], 2), round(c["lon"], 2)]} if c.get("lat") is not None else {})}
               for c in self.cache_wd[cle]]
        return {"resultats": res} if res else {"resultats": [], "note": "rien dans Wikidata non plus : NIL"}

    def qui_porte(self, titre, date):
        tp = plier(titre)
        res = [{"id": k, "nom": self.ent[k].get("nom"), "titre": l, "depuis": d, "jusqu_a": f}
               for l, k, d, f in self.titulaires(date) if tp == plier(l) or (len(tp) >= 6 and tp in plier(l))]
        if res:
            return {"titulaires": res[:8]}
        sans_dates = [{"id": k, "nom": self.ent[k].get("nom"), "titre": l, "dates": "inconnues"}
                      for l, k, d, f in self.titulaires(date, avec_inconnues=True)
                      if (d, f) == (None, None) and (tp == plier(l) or (len(tp) >= 6 and tp in plier(l)))]
        return {"titulaires": [], "titres_sans_dates": sans_dates[:6],
                "note": "aucun titulaire daté dans le registre (Wikidata décrit mal les titres de l'Empire) : "
                        "appuie-toi sur le contexte, et donne une certitude « probable » avec l'indice"}

    def fiche_entite(self, id):
        e = self.ent.get(id)
        if not e:
            return {"_erreur": f"identifiant inconnu du registre : {id}"}
        nommer = lambda ts: [{"titre": (self.lib.get(t["qid"]) or [t["qid"]])[0], "depuis": t.get("debut"),
                              "jusqu_a": t.get("fin")} for t in ts]
        voisins = [r[0] for r in self.g.execute("SELECT CASE WHEN a=? THEN b ELSE a END FROM liens WHERE a=? OR b=? "
                                                "ORDER BY poids DESC LIMIT 8", (id, id, id))]
        return {"id": id, "nom": e.get("nom"), "notice": e.get("notice"), "naissance": e.get("naissance"),
                "mort": e.get("mort"), "autres_noms": (e.get("alias") or [])[:12], "titres": nommer(e.get("titres") or []),
                "fonctions": nommer(e.get("fonctions") or [])[:10], "souvent_cite_avec": voisins}

    def lectures_precedentes(self, forme, destinataire=""):
        tp = plier(forme)
        out = []
        for l in self.lectures:
            for m in l.get("mentions", []):
                if plier(m.get("forme", "")) == tp:
                    out.append({"document": l["titre"][:60], "date": l["date"], "entite": m.get("entite")})
        if destinataire:
            dp = plier(destinataire)
            out = [o for o in out if dp in plier(o["document"])] or out
        return {"rattachements": out[-8:]} if out else {"rattachements": [], "note": "forme jamais rattachée"}

    def lettres_voisines(self, doc):
        if self.v2:                                      # pièces de la v2 : voisines dans l'ordre de l'édition
            ids = list(self.v2)
            k = ids.index(doc) if doc in ids else -1
            if k < 0:
                return {"voisines": [], "note": "document inconnu"}
            return {"voisines": [{"id": i, "titre": self.v2[i]["titre"][:70], "date": self.v2[i]["date"],
                                  "debut": self.v2[i]["texte"][:220].replace("\n", " ")}
                                 for i in ids[max(0, k - 4):k + 5] if i != doc]}
        rows = self.lc.execute("SELECT id, title, date_iso, substr(text, 1, 220) FROM chunks WHERE id BETWEEN ? AND ? "
                               "AND id != ? ORDER BY id", (doc - 4, doc + 4, doc)).fetchall()
        return {"voisines": [{"id": r[0], "titre": (r[1] or "")[:70], "date": r[2], "debut": (r[3] or "").replace("\n", " ")}
                             for r in rows]}


OUTILS = [
    {"type": "function", "function": {"name": "chercher_entite", "description":
        "Entités du registre qui portent cette forme (nom, alias, ou titre/fonction valide à la date).",
        "parameters": {"type": "object", "properties": {"forme": {"type": "string"}, "date": {"type": "string",
                       "description": "YYYY-MM-DD du document"}}, "required": ["forme"]}}},
    {"type": "function", "function": {"name": "chercher_wikidata", "description":
        "Recherche directe dans Wikidata d'une entité ABSENTE du registre (nom réel, pas un titre ; « Henri Clarke », "
        "« Amsterdam », « Treilhard »). Personnes nées entre 1700 et 1810, lieux situés. Identifiants « wd:Q… ».",
        "parameters": {"type": "object", "properties": {"nom": {"type": "string"},
                       "type": {"type": "string", "enum": ["personne", "lieu", "evenement", "institution"]},
                       "date": {"type": "string"}}, "required": ["nom", "type"]}}},
    {"type": "function", "function": {"name": "qui_porte", "description":
        "Titulaire(s) d'un titre ou d'une fonction (« roi de Naples », « ministre de la Guerre ») à une date.",
        "parameters": {"type": "object", "properties": {"titre": {"type": "string"}, "date": {"type": "string"}},
                       "required": ["titre", "date"]}}},
    {"type": "function", "function": {"name": "fiche_entite", "description":
        "Fiche d'une entité du registre : autres noms, titres et fonctions datés, entités souvent citées avec elle.",
        "parameters": {"type": "object", "properties": {"id": {"type": "string"}}, "required": ["id"]}}},
    {"type": "function", "function": {"name": "lectures_precedentes", "description":
        "Comment cette forme a été rattachée dans les documents déjà lus (éventuellement au même destinataire).",
        "parameters": {"type": "object", "properties": {"forme": {"type": "string"}, "destinataire": {"type": "string"}},
                       "required": ["forme"]}}},
    {"type": "function", "function": {"name": "lettres_voisines", "description":
        "Documents voisins dans le volume (titre, date, début) : contexte pour un « mon frère », « le roi »…",
        "parameters": {"type": "object", "properties": {"doc": {"type": "integer"}}, "required": ["doc"]}}},
    {"type": "function", "function": {"name": "enregistrer_lecture", "description":
        "Action finale : les mentions rattachées et les liens établis par le document, chacun avec sa citation EXACTE. "
        "Refusée avec la raison si une citation est introuvable dans le texte ou un identifiant inconnu.",
        "parameters": {"type": "object", "properties": {
            "mentions": {"type": "array", "items": {"type": "object", "properties": {
                "forme": {"type": "string", "description": "telle qu'écrite dans le document"},
                "entite": {"type": "string", "description": "identifiant du registre ou « wd:Q… », ou NIL"},
                "type": {"type": "string", "enum": ["personne", "lieu", "evenement", "institution"]},
                "nom_nil": {"type": "string", "description": "pour une NIL : nom complet le plus précis possible"},
                "certitude": {"type": "string", "enum": ["sure", "probable", "incertaine"]},
                "indice": {"type": "string", "description": "ce qui fonde le rattachement (outil, date, contexte)"}},
                "required": ["forme", "entite", "type", "certitude"]}},
            "liens": {"type": "array", "items": {"type": "object", "properties": {
                "de": {"type": "string", "description": "forme de la mention (ou Napoléon)"},
                "vers": {"type": "string"},
                "relation": {"type": "string", "description": "2 à 6 mots, au présent"},
                "nature": {"type": "string", "enum": ["commandement", "ordre", "famille", "lieu", "participation",
                                                      "diplomatie", "administration", "opinion", "autre"]},
                "citation": {"type": "string", "description": "phrase EXACTE du document qui établit le lien"}},
                "required": ["de", "vers", "relation", "nature", "citation"]}}},
            "required": ["mentions", "liens"]}}},
]


UNITE = re.compile(r"^(?:l'|les? |la )?(?:armée|armées|division|corps|régiment|escadre|flottille|garnison|"
                   r"brigade|demi-brigade|colonne|avant-garde|arrière-garde)\b", re.I)


def annee_doc(docu):
    return int(docu["date"][:4]) if (docu.get("date") or "")[:4].isdigit() else None


def coherence(base, docu, mentions):
    """Erreurs de date et de géographie, d'après les fiches des entités choisies (registre ou Wikidata)."""
    erreurs = []
    an = annee_doc(docu)
    lieux = []
    for m in mentions:
        e = base.ent.get(m.get("entite") or "")
        if not e:
            continue
        if e.get("type") == "personne" and an:
            if e.get("mort") and e["mort"] < an:
                erreurs.append(f"mention « {m['forme']} » : {e.get('nom')} est mort en {e['mort']}, avant le document "
                               f"({an}) ; c'est quelqu'un d'autre (homonyme, chercher_wikidata) ou NIL")
            elif e.get("naissance") and e["naissance"] > an - 14:
                erreurs.append(f"mention « {m['forme']} » : {e.get('nom')} est né en {e['naissance']}, trop jeune en "
                               f"{an} ; c'est quelqu'un d'autre ou NIL")
            # Titre porté seulement plus tard (le roi de Naples en 1799 n'est pas Joseph)
            fp = plier(m.get("forme") or "")
            for t in (e.get("titres") or []) + (e.get("fonctions") or []):
                debut = (t.get("debut") or "")[:4]
                if debut.isdigit() and int(debut) > an and any(
                        plier(l) and plier(l) in fp for l in base.lib.get(t["qid"], []) if len(l) >= 6):
                    erreurs.append(f"mention « {m['forme']} » : {e.get('nom')} ne porte ce titre qu'à partir de "
                                   f"{debut} ; en {an}, qui le portait ? (qui_porte, chercher_wikidata)")
                    break
        if e.get("type") == "lieu" and e.get("lat") is not None:
            lieux.append((m, e))
    # Un lieu loin de tous les autres lieux de la lettre : un homonyme plus proche convient sans doute mieux
    # Seuil : 400 km pour une ville, un village, un fort (Makow de Moravie dans un bulletin de Pologne) ; 900 km
    # pour le reste (et pour un lieu du registre sans statut « contexte », qui a déjà passé la cohérence du corpus)
    precis = [(m, e) for m, e in lieux if e.get("specifique")]
    if len(lieux) >= 3:
        for m, e in lieux:
            autres = [o for mm, o in (precis if e.get("specifique") else lieux) if mm is not m]
            if len(autres) < 2:
                continue
            ds = sorted(distance((e["lat"], e["lon"]), (o["lat"], o["lon"])) for o in autres)
            med = ds[len(ds) // 2]
            if med > (400 if e.get("specifique") else 900):
                erreurs.append(f"mention « {m['forme']} » : {e.get('nom')} est à {round(med)} km (médiane) des "
                               f"autres lieux de la lettre ; vérifie un homonyme plus proche (chercher_entite, "
                               f"chercher_wikidata) ; si c'est bien lui, écris « loin, confirmé » dans l'indice")
    return erreurs


def distance(a, b):
    import math
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 6371 * 2 * math.asin(math.sqrt(h))


def verifier(base, docu, args, appels=()):
    """§ 5.4 : identifiants connus, citations retrouvées dans le texte, entités présentes dans la citation ; dates
    et géographie cohérentes ; une unité n'est pas un lieu ; un NIL seulement après une recherche dans Wikidata."""
    erreurs, liens_ok, rejets = [], [], []
    formes = {}
    cherches = " ".join(plier(a["args"].get("nom", "")) for a in appels if a.get("outil") == "chercher_wikidata")
    for m in args.get("mentions") or []:
        e = m.get("entite") or ""
        if plier(m.get("forme") or "").strip(" .") in NAPOLEON_FORMES:
            erreurs.append(f"mention « {m.get('forme')} » : c'est Napoléon lui-même (signature, « l'Empereur »), "
                           f"pas une mention ; retire-la")
            continue
        if e != "NIL" and EVENEMENT.search(m.get("forme") or "") and base.ent.get(e, {}).get("type") == "lieu" \
                and m.get("type") == "evenement":
            erreurs.append(f"mention « {m.get('forme')} » : un événement ne se rattache pas à un lieu ({e}) ; "
                           f"cherche l'événement, ou NIL")
            continue
        if e != "NIL" and UNITE.match(m.get("forme") or "") and base.ent.get(e, {}).get("type") == "lieu":
            erreurs.append(f"mention « {m.get('forme')} » : une armée, une division, un régiment n'est pas un lieu "
                           f"({e}) ; rattache l'unité (chercher_wikidata), ou mets NIL")
            continue
        if e == "NIL" and m.get("type") in ("personne", "lieu") and not UNITE.match(m.get("forme") or ""):
            mots = [w for w in plier(f"{m.get('forme', '')} {m.get('nom_nil', '')}").replace("'", " ").split() if len(w) >= 4]
            if mots and not any(w in cherches for w in mots):
                erreurs.append(f"mention « {m.get('forme')} » : NIL sans recherche dans Wikidata ; appelle "
                               f"chercher_wikidata (nom réel, graphie moderne) avant de conclure")
        if e != "NIL" and e not in base.ent:
            erreurs.append(f"mention « {m.get('forme')} » : identifiant inconnu {e} (chercher_entite, ou NIL)")
        elif e != "NIL" and m.get("type") in ("personne", "lieu") and base.ent[e].get("type") in ("personne", "lieu")                 and m["type"] != base.ent[e]["type"]:
            erreurs.append(f"mention « {m.get('forme')} » ({m['type']}) rattachée à {e}, qui est un(e) "
                           f"{base.ent[e]['type']} : un lieu n'est pas une personne")
        formes[m.get("forme", "")] = e
    for l in args.get("liens") or []:
        trouve = _retrouver_citation(l.get("citation") or "", docu["texte"])
        if not trouve:
            rejets.append({**l, "raison": "citation introuvable dans le texte"})
            continue
        presents = [x for x in (l.get("de"), l.get("vers")) if x and x != "Napoléon"]
        faible = not all(en_mot(x, plier(trouve)) or en_mot(x.split()[-1], plier(trouve)) for x in presents)
        liens_ok.append({**l, "citation": trouve, **({"faible": True} if faible else {})})
    erreurs += [x for x in coherence(base, docu, args.get("mentions") or [])
                if "loin, confirmé" not in next((plier(m.get("indice") or "") for m in args.get("mentions") or []
                                                 if f"« {m.get('forme')} »" in x), "")]
    if rejets and len(rejets) > len(liens_ok):
        erreurs.append(f"{len(rejets)} citation(s) introuvable(s) dans le texte : recopie la phrase exacte du "
                       f"document, ou retire le lien : {[r['citation'][:60] for r in rejets[:4]]}")
    return erreurs, liens_ok, rejets


def lire(client, base, doc, consigne, modele):
    d = base.v2.get(doc) or base.document(doc)
    cands = base.candidats(d["texte"], d["date"])
    messages = [{"role": "system", "content": consigne},
                {"role": "user", "content": f"Document {doc} — {d['titre']}\nDate : {d['date']}\n\n"
                 f"Candidats trouvés par script (formes du registre présentes dans le texte) :\n"
                 f"{json.dumps(cands, ensure_ascii=False)}\n\nTexte :\n{d['texte'][:9000]}"}]
    appels, tin, tout, essais_enr = [], 0, 0, 0
    for etape in range(MAX_ETAPES):
        dernier = etape >= MAX_ETAPES - 2
        r = client.chat.completions.create(
            model=modele, **({"reasoning_effort": "low"} if modele.startswith(("gpt-5", "gpt-6")) else {"temperature": 0}),
            messages=messages, tools=OUTILS,
            tool_choice={"type": "function", "function": {"name": "enregistrer_lecture"}} if dernier else "required")
        tin += r.usage.prompt_tokens
        tout += r.usage.completion_tokens
        msg = r.choices[0].message
        messages.append({"role": "assistant", "content": msg.content, "tool_calls": [
            {"id": c.id, "type": "function", "function": {"name": c.function.name, "arguments": c.function.arguments}}
            for c in msg.tool_calls]})
        fini = None
        for c in msg.tool_calls:
            try:
                a = json.loads(c.function.arguments or "{}")
            except json.JSONDecodeError:
                a = {}
            appels.append({"outil": c.function.name, "args": {k: v for k, v in a.items() if k not in ("mentions", "liens")}})
            if c.function.name == "enregistrer_lecture":
                essais_enr += 1
                erreurs, liens_ok, rejets = verifier(base, d, a, appels)
                if erreurs and essais_enr < 3 and etape < MAX_ETAPES - 1:   # dernière étape : on garde, avec les erreurs
                    res = {"_erreur": erreurs}
                else:
                    fini = {"mentions": a.get("mentions") or [], "liens": liens_ok, "liens_rejetes": rejets,
                            "erreurs_restantes": erreurs}
                    res = {"ok": True}
            else:
                fn = getattr(base, c.function.name, None)
                try:
                    res = fn(**a) if fn else {"_erreur": "outil inconnu"}
                except Exception as e:                   # noqa: BLE001 — l'erreur est rendue au modèle
                    res = {"_erreur": f"{type(e).__name__}: {e}"[:300]}
            messages.append({"role": "tool", "tool_call_id": c.id, "content": json.dumps(res, ensure_ascii=False)[:6000]})
        if fini:
            pin, pout = PRIX.get(modele, (0, 0))
            return {"doc": doc, "titre": d["titre"], "date": d["date"], "niveau": "B", "modele": modele,
                    "candidats": len(cands), "appels": appels, **fini, "tokens": [tin, tout],
                    "cout": round((tin * pin + tout * pout) / 1e6, 5)}
    pin, pout = PRIX.get(modele, (0, 0))
    return {"doc": doc, "titre": d["titre"], "date": d["date"], "niveau": "B", "echec": "pas de lecture enregistrée",
            "appels": appels, "tokens": [tin, tout], "cout": round((tin * pin + tout * pout) / 1e6, 5)}


def difficiles(base, n):
    """Documents à formes ambiguës, sur des périodes différentes : rois, ducs, princes, « mon frère »."""
    motifs = [("roi de Naples", "1806", "1807"), ("roi de Naples", "1810", "1812"), ("duc de Rivoli", "1808", "1810"),
              ("prince de Neuchâtel", "1806", "1812"), ("mon frère", "1806", "1808"), ("duc de Dalmatie", "1808", "1813"),
              ("prince d'Essling", "1810", "1811"), ("roi de Hollande", "1806", "1810")]
    out = []
    for motif, a, b in motifs[:n]:
        r = base.lc.execute("SELECT id FROM chunks WHERE date_iso BETWEEN ? AND ? AND lower(text) LIKE ? "
                            "AND source_kind = 'napoleon_letter' ORDER BY id LIMIT 1 OFFSET 3",
                            (a, b + "-12-31", f"%{motif.lower()}%")).fetchone()
        if r:
            doc = next((d for d, ids in base.passages.items() if r[0] in ids), r[0])
            out.append(doc)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docs")
    ap.add_argument("--echantillon", help="graphe/evaluations/<nom>.json (mise_au_point ; jamais reference pour régler)")
    ap.add_argument("--sortie", help="fichier de sortie (jsonl) dans graphe/donnees/")
    ap.add_argument("--essai-difficiles", type=int, default=0)
    ap.add_argument("--model", default=MODELE)
    ap.add_argument("--v2", nargs=2, metavar=("DEBUT", "FIN"), help="pièces de la v2 datées entre ces deux dates")
    ap.add_argument("--nom", help="nom du jeu (sortie lectures_outille_<nom>_<modèle>.jsonl), avec --v2")
    ap.add_argument("--plafond", type=float, default=1.0, help="dépense maximale de ce lancement ($)")
    ap.add_argument("--corrige", help="texte corrigé à lire, avec --v2 (ex. sujet_austerlitz_gpt-6.1-terra_low)")
    args = ap.parse_args()
    base = Base()
    if args.v2:
        from lecture_simple import pieces_v2      # noqa: E402
        base.v2 = pieces_v2(*args.v2, corrige=args.corrige)
        args.sortie = args.sortie or f"lectures_outille_{args.nom}_{args.model}.jsonl"
    if args.v2:
        docs = list(base.v2)
    elif args.echantillon:
        docs = [d["doc"] for d in json.loads((GRAPHE_DIR / "evaluations" / f"{args.echantillon}.json")
                                             .read_text(encoding="utf-8"))["documents"]]
    else:
        docs = [int(x) for x in args.docs.split(",")] if args.docs else difficiles(base, args.essai_difficiles)
    sortie = GRAPHE_DIR / "donnees" / args.sortie if args.sortie else SORTIE
    consigne = CONSIGNE.read_text(encoding="utf-8")
    client = OpenAI(api_key=os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_AI_KEY"))
    debut, cout, n = time.time(), 0.0, 0
    with sortie.open("a", encoding="utf-8") as f:
        for doc in docs:
            if cout >= args.plafond:
                print(f"Plafond atteint ({cout:.4f} $) : arrêt avant {doc}")
                break
            l = lire(client, base, doc, consigne, args.model)
            if base.v2:
                l.update(texte=base.v2[doc]["texte"], source=f"v2 corrigée ({args.corrige})" if args.corrige
                         else "v2 (OCR brut)")
            base.lectures.append(l)
            f.write(json.dumps(l, ensure_ascii=False) + "\n")
            f.flush()
            cout += l.get("cout", 0)
            n += 1
            print(f"{doc} {l['date']} {l['titre'][:45]} : {len(l.get('mentions', []))} mentions, "
                  f"{len(l.get('liens', []))} liens ({len(l.get('liens_rejetes', []))} rejetés), "
                  f"{len(l['appels'])} appels, {l.get('cout', 0):.4f} $", flush=True)
    manifeste = {"etape": "3-essai-lecteur-B", "protocole": "1.5",
                 "echantillon": args.nom or args.echantillon, "sortie": sortie.name, "date": dt.datetime.now().isoformat(timespec="seconds"),
                 "modele": args.model, "consigne_sha256": hashlib.sha256(consigne.encode("utf-8")).hexdigest(),
                 "registre_sha256": hashlib.sha256(REGISTRE.read_bytes()).hexdigest(), "documents": docs,
                 "lus": n, "cout": round(cout, 4), "duree_s": round(time.time() - debut)}
    (GRAPHE_DIR / "runs" / f"{dt.datetime.now():%Y-%m-%d_%H%M}_3-essai-lecteur-B.json").write_text(
        json.dumps(manifeste, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Coût total : {cout:.4f} $")


if __name__ == "__main__":
    main()

"""Lexique daté des noms propres (personnes, lieux, titres), tiré de Wikidata et de Wikipédia, pour réparer les noms
abîmés par l'OCR (« BERTH1ER », « TALLEVRAND », « DEGRÉS » pour Decrès) sans modèle de langue.

Gratuit : aucune requête réseau, tout vient de fichiers déjà en cache dans graphe/donnees/ :
- registre.json : entités du graphe (personnes et lieux, libellé, alias, dates de vie) ;
- appellations_wikipedia.json : noms en gras, nom de naissance, surnom, titres (date de création lue dans la page
  du titre : « créé en 1809 »), fonctions datées de l'encadré, alias Wikidata ;
- wikidata_lecteur.json : candidats Wikidata des formes lues par le lecteur du graphe (personnes, lieux…) ;
- destinataires.json et destinataires_cache.json : personnes Wikidata rattachées aux destinataires « sûrs » ou
  « contexte », fiches des candidats.

Pour chaque forme : la ou les entités (QID), le type, la période où la forme est valable et la provenance.
- personne : de la naissance à la mort (année) ; inconnue → non datée ;
- titre : de sa création (page Wikipédia du titre) à la mort du titulaire ;
- fonction : dates de l'encadré Wikipédia ;
- lieu : toujours valable.
Chaque forme entière est aussi découpée en **mots de nom** (« Charles-Maurice de Talleyrand-Périgord » →
« Talleyrand-Périgord », « Talleyrand », « Périgord »…), qui gardent la période et la provenance de la forme ; c'est
sur ces mots que travaille la correction (scripts/v2_corrections_regles.py, règle « noms »). Pour un titre ou une
fonction, le premier mot (« Duc », « Ministre ») n'est pas un mot de nom.

Couche candidate : rien n'entre dans les bases.

    python graphe/scripts/lexique_noms.py        # écrit graphe/donnees/lexique_noms.json
"""
from __future__ import annotations

import json
import re
import unicodedata
from collections import defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "graphe" / "donnees"
OUT = D / "lexique_noms.json"
PARTICULES = {"de", "d", "du", "des", "la", "le", "les", "et", "l", "von", "van", "der", "den", "di", "da", "del",
              "della", "y", "of", "the", "zu", "e", "en", "au", "aux"}
MOIS = {m: i for i, m in enumerate(["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
                                    "septembre", "octobre", "novembre", "décembre"], 1)}


def plier(s: str) -> str:
    """Minuscules sans accents (clé de comparaison)."""
    s = unicodedata.normalize("NFKD", (s or "").lower().replace("’", "'"))
    return "".join(c for c in s if not unicodedata.combining(c))


def annee(x) -> int | None:
    if x is None:
        return None
    if isinstance(x, int):
        return x
    m = re.search(r"\b(1[5-9]\d\d|[1-9]\d{2})\b", str(x))
    return int(m.group(1)) if m else None


def date_encadre(s: str | None) -> str | None:
    """« 26 09 1815 ; () », « 1er août 1808 », « 1804 » → AAAA-MM-JJ ou AAAA."""
    s = (s or "").split(";")[0].strip()
    m = re.search(r"(\d{1,2})(?:er)? (\w+) (\d{4})", s)
    if m and m.group(2).lower() in MOIS:
        return f"{m.group(3)}-{MOIS[m.group(2).lower()]:02d}-{int(m.group(1)):02d}"
    m = re.search(r"(\d{1,2}) (\d{1,2}) (\d{4})", s)
    if m and 1 <= int(m.group(2)) <= 12:
        return f"{m.group(3)}-{int(m.group(2)):02d}-{int(m.group(1)):02d}"
    m = re.search(r"\b(1[5-9]\d\d)\b", s)
    return m.group(1) if m else None


def creation_titre(page: str | None, ligne: str | None) -> int | None:
    """Année de création d'un titre, lue dans la page Wikipédia du titre (« créé en 1809 », « créé le 15 août
    1809 », « créé par lettres patentes du … 1808 ») ; None si la page ne le dit pas en ces termes."""
    for t in (ligne, page):
        if not t:
            continue
        t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", t)          # liens wiki → texte
        t = re.sub(r"\{\{date\|(\d+)\|(\w+)\|(\d{4})[^}]*\}\}", r"\1 \2 \3", t)
        m = re.search(r"\bcréée?s?\b[^.]{0,80}?\b(1[78]\d\d)\b", t)
        if m:
            return int(m.group(1))
    return None


def mots_de_nom(forme: str, titre: bool = False) -> list[str]:
    """Mots de nom d'une forme : mots à capitale (hors particules), composés à trait d'union entiers et coupés."""
    f = re.sub(r"\([^)]*\)", " ", forme or "")
    f = re.sub(r"\b[dDlL]['’]", " ", f)                                   # « d'Hautpoul » → « Hautpoul »
    mots = [m for m in re.split(r"[\s,;:/«»\"]+", f) if m]
    if titre and mots:
        mots = mots[1:]                                                  # « Duc de Feltre » : pas « Duc »
    out = []
    for m in mots:
        m = m.strip(".'’-")
        if not m or plier(m) in PARTICULES:
            continue
        morceaux = [m] + (m.split("-") if "-" in m else [])
        for x in morceaux:
            x = x.strip(".'’-")
            if len(x) >= 3 and x[0].isupper() and re.fullmatch(r"[^\W\d_]+(?:-[^\W\d_]+)*", x) \
                    and plier(x) not in PARTICULES:
                out.append(x)
    return list(dict.fromkeys(out))


class Lexique:
    def __init__(self):
        self.formes: dict[str, list[dict]] = defaultdict(list)
        self.vus: set = set()

    def ajouter(self, forme: str, qid: str | None, type_: str, debut, fin, source: str, nom: str | None = None,
                titre: bool = False):
        forme = re.sub(r"\s+", " ", (forme or "").strip())
        if not forme or len(forme) < 3:
            return
        e = {"qid": qid, "type": type_, "debut": debut, "fin": fin, "source": source}
        if nom and nom != forme:
            e["nom"] = nom
        cle = (forme, qid, type_, str(debut), str(fin), source)
        if cle not in self.vus:
            self.vus.add(cle)
            self.formes[forme].append(e)
        for m in mots_de_nom(forme, titre):
            if m == forme:
                continue
            e2 = dict(e, de=forme)
            cle = (m, qid, type_, str(debut), str(fin), source, "mot")
            if cle not in self.vus:
                self.vus.add(cle)
                self.formes[m].append(e2)


def construire() -> dict:
    L = Lexique()
    # 1. registre du graphe
    reg = json.loads((D / "registre.json").read_text(encoding="utf-8"))["entites"]
    for e in reg.values():
        t = e.get("type")
        deb, fin = (annee(e.get("naissance")), annee(e.get("mort"))) if t == "personne" else (None, None)
        for f in [e.get("nom"), e.get("forme")] + list(e.get("alias") or []):
            if f:
                L.ajouter(f, e.get("qid"), t, deb, fin, "registre (Wikidata)", e.get("nom"))
    # 2. Wikipédia fr : appellations
    A = json.loads((D / "appellations_wikipedia.json").read_text(encoding="utf-8"))
    pages = A.get("pages_titres") or {}
    vie = {}
    fiches = json.loads((D / "destinataires_cache.json").read_text(encoding="utf-8")).get("fiches") or {}
    for q, f in fiches.items():
        vie[q] = (annee(f.get("naissance")), annee(f.get("mort")))
    W = json.loads((D / "wikidata_lecteur.json").read_text(encoding="utf-8"))
    Dst = json.loads((D / "destinataires.json").read_text(encoding="utf-8"))["formes"]
    for e in list(reg.values()) + [c for cs in W.values() for c in cs] +             [v["personne"] for v in Dst.values() if v.get("personne")]:
        if e.get("qid") and e.get("naissance") and e.get("type", "personne") == "personne":
            vie.setdefault(e["qid"], (annee(e.get("naissance")), annee(e.get("mort"))))
    n_titres_dates = 0
    for q, p in A["personnes"].items():
        deb, fin = vie.get(q, (None, None))
        if deb is None:                       # dates de vie lues dans l'introduction Wikipédia (« né le … 1764 »)
            intro = p.get("introduction") or ""
            m1 = re.search(r"\bnée? (?:le )?[^,;()]{0,40}?\b(1[6-8]\d\d)\b", intro)
            m2 = re.search(r"\bmorte? (?:le )?[^,;()]{0,40}?\b(1[7-9]\d\d)\b", intro)
            deb, fin = (int(m1.group(1)) if m1 else None), (int(m2.group(1)) if m2 else fin)
        nom = p.get("nom")
        titres_pers = {plier(t["titre"]) for t in p.get("titres") or []}
        for f in [nom, p.get("nom_de_naissance")] + list(p.get("noms_en_gras") or []):
            if f:
                L.ajouter(f, q, "personne", deb, fin, "Wikipédia fr", nom)
        for f in p.get("alias_wikidata") or []:
            if plier(f) in titres_pers:          # « Duc de Bellune » : daté par le titre, pas par la vie
                continue
            L.ajouter(f, q, "personne", deb, fin, "Wikidata (alias)", nom)
        if p.get("surnom"):
            L.ajouter(p["surnom"].strip("«» "), q, "surnom", deb, fin, "Wikipédia fr (surnom)", nom, titre=True)
        for t in p.get("titres") or []:
            cree = creation_titre(pages.get(t.get("page") or ""), (t.get("titulaire") or {}).get("ligne"))
            n_titres_dates += cree is not None
            L.ajouter(t["titre"], q, "titre", cree or deb, fin, "Wikipédia fr (titre" +
                      (", date de création" if cree else ", non daté : vie du titulaire") + ")", nom, titre=True)
        for fo in p.get("fonctions") or []:
            d1, d2 = date_encadre(fo.get("debut")), date_encadre(fo.get("fin"))
            for morceau in re.split(r"\s;\s", fo.get("fonction") or ""):
                L.ajouter(morceau, q, "fonction", d1 or deb, d2 or fin, "Wikipédia fr (encadré)", nom, titre=True)
    # 3. candidats Wikidata du lecteur du graphe
    for cle, cands in W.items():
        for c in cands:
            t = c.get("type")
            deb, fin = (annee(c.get("naissance")), annee(c.get("mort"))) if t == "personne" else (None, None)
            for f in [c.get("nom")] + list(c.get("alias") or []):
                if f:
                    L.ajouter(f, c.get("qid"), t, deb, fin, "Wikidata (lecteur)", c.get("nom"))
    # 4. destinataires rattachés (« sûr », « contexte ») et fiches Wikidata des candidats
    for forme, v in Dst.items():
        if v.get("statut") not in ("sûr", "contexte") or not v.get("personne"):
            continue
        p = v["personne"]
        deb, fin = annee(p.get("naissance")), annee(p.get("mort"))
        L.ajouter(p.get("nom") or "", p.get("qid"), "personne", deb, fin, "Wikidata (destinataires)", p.get("nom"))
        # le nom cherché n'est repris que s'il figure dans le libellé Wikidata (pas une recherche approchée)
        nc = v.get("nom_cherche") or ""
        if nc and all(plier(m) in plier(p.get("nom") or "") for m in mots_de_nom(nc)) and mots_de_nom(nc):
            L.ajouter(nc, p.get("qid"), "personne", deb, fin, "destinataires (nom exact Wikidata)", p.get("nom"))
    for q, f in fiches.items():
        if f.get("nom"):
            L.ajouter(f["nom"], q, "personne", annee(f.get("naissance")), annee(f.get("mort")),
                      "Wikidata (fiches destinataires)", f["nom"])
    formes = dict(sorted(L.formes.items()))
    stats = defaultdict(int)
    for f, es in formes.items():
        stats["formes"] += 1
        stats["mots de nom" if all("de" in e for e in es) else "formes entières"] += 1
        for t in {e["type"] for e in es}:
            stats[f"type {t}"] += 1
    stats["titres datés par leur création"] = n_titres_dates
    stats["entités"] = len({e["qid"] for es in formes.values() for e in es if e.get("qid")})
    return {"source": "registre.json, appellations_wikipedia.json, wikidata_lecteur.json, destinataires.json, "
                      "destinataires_cache.json (aucune requête réseau)",
            "construit": date.today().isoformat(),
            "statut": "candidat, à relire : sert à proposer des corrections de noms, n'entre dans aucune base",
            "periode": "personne : naissance–mort ; titre : création–mort du titulaire ; fonction : dates de "
                       "l'encadré ; lieu : toujours ; debut/fin null = inconnu",
            "stats": dict(stats), "formes": formes}


def main() -> None:
    lex = construire()
    OUT.write_text(json.dumps(lex, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{OUT.relative_to(ROOT)} : " + ", ".join(f"{k} {v}" for k, v in lex["stats"].items()))


if __name__ == "__main__":
    main()

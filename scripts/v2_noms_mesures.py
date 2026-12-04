"""Mesures gratuites de la règle « noms » (noms propres abîmés par l'OCR, réparés d'après le lexique daté
Wikidata / Wikipédia, graphe/donnees/lexique_noms.json). Aucun modèle de langue, aucune requête réseau.

a. Étalon (62 pièces annotées) : règles actuelles seules, puis règles + noms (rareté absolue seule, puis rareté
   relative), notées par v2_evaluer_nettoyage.noter ; chaque correction de nom est classée juste (elle figure dans
   l'étalon) ou abusive (elle n'y figure pas) — les abusives sont listées pour examen une par une.
b. Destinataires « non trouvés » (graphe/donnees/destinataires.json) : la règle s'applique au nom cherché, avec les
   dates de la première et de la dernière pièce (la forme doit valoir sur toute la période) ; le nom réparé se
   rattache à une forme existante sûre (variante d'OCR), sinon à une personne du lexique ; sinon il reste ambigu ou
   introuvable. Écrit graphe/donnees/variantes_destinataires.json (couche à relire, n'entre dans aucune base) et un
   échantillon de 40 rattachements tirés au hasard (empreinte md5 de la forme, stable) pour la vérification à l'œil.
c. Recueils supplémentaires (data/v2/sources_supplementaires/*.jsonl) et Correspondance v2
   (data/v2/documents_struct.jsonl, qui porte les dates) : nombre de noms qui seraient réparés, sans rien modifier.

    python scripts/v2_noms_mesures.py          # écrit data/v2/evaluations/noms_*.json et variantes_destinataires.json
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import v2_corrections_regles as V  # noqa: E402
from v2_evaluer_nettoyage import noter  # noqa: E402
sys.path.insert(0, str(ROOT / "graphe" / "scripts"))
from lexique_noms import mots_de_nom  # noqa: E402

ECH = ROOT / "napoleon-corpus" / "metadata" / "v2_echantillon"
EVAL = ROOT / "data" / "v2" / "evaluations"
DEST = ROOT / "graphe" / "donnees" / "destinataires.json"
VARIANTES = ROOT / "graphe" / "donnees" / "variantes_destinataires.json"
SUPP = ROOT / "data" / "v2" / "sources_supplementaires"
TYPES_PERSONNE = ("personne",)    # titres et fonctions se résolvent par la date (destinataires.py --titres), pas ici


def esp(s):
    return re.sub(r"\s+", " ", s or "").strip()


# --- a. étalon ------------------------------------------------------------------------------------------------------

def juger(journal: list[dict], ref: dict) -> tuple[list, list]:
    """Corrections de nom justes (dans l'étalon) et abusives (hors étalon)."""
    justes, abusives = [], []
    for x in journal:
        if x["regle"] != "noms":
            continue
        bon = any(x["avant"] in esp(c["ocr"]) and V.plier(x["apres"]) in V.plier(c["attendu"] or "")
                  for c in ref[x["id"]]["corrections_ocr"])
        (justes if bon else abusives).append(x)
    return justes, abusives


def etalon(f, fl, bi, ft, pan) -> dict:
    ech = json.loads((ECH / "echantillon.json").read_text(encoding="utf-8"))
    ref = {r["id"]: r for r in json.loads((ECH / "reference.json").read_text(encoding="utf-8"))}
    out = {}
    for nom, noms in (("regles", None), ("regles_noms_strict", V.Noms(ft, pan, relatif=False)),
                      ("regles_noms", V.Noms(ft, pan, relatif=True))):
        corr = V.Correcteur(f, fl, bi, noms)
        sorties, journal = V.appliquer(corr, ech, ref)
        V.ESSAIS.mkdir(parents=True, exist_ok=True)
        (V.ESSAIS / f"{nom}_applique.json").write_text(json.dumps(sorties, ensure_ascii=False, indent=1),
                                                       encoding="utf-8")
        (V.ESSAIS / f"{nom}_journal.json").write_text(json.dumps(journal, ensure_ascii=False, indent=1),
                                                      encoding="utf-8")
        rapport = noter(ech, ref, sorties)
        (EVAL / f"{nom}_applique.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1),
                                                   encoding="utf-8")
        justes, abusives = juger(journal, ref)
        c = rapport["comptes"]
        out[nom] = {"ocr_corrigees": c.get("ocr_ok", 0), "ocr_total": c.get("ocr_total", 0),
                    "mots_ajoutes": c.get("ajoutes", 0), "mots_perdus": c.get("perdus", 0),
                    "mots_sortie": c.get("mots_sortie", 0), "mesures": rapport["mesures"],
                    "corrections": dict(Counter(x["regle"] for x in journal)),
                    "noms_justes": [{k: x[k] for k in ("id", "avant", "apres", "qids", "sources", "cout")}
                                    for x in justes],
                    "noms_abusives": [{k: x[k] for k in ("id", "avant", "apres", "qids", "sources", "cout")}
                                      for x in abusives],
                    "noms_ambigus": noms.ambigus if noms else []}
        print(f"  {nom} : OCR {c.get('ocr_ok')}/{c.get('ocr_total')}, ajoutés {c.get('ajoutes')}, perdus "
              f"{c.get('perdus')} ; noms : {len(justes)} justes, {len(abusives)} abusives, "
              f"{len(noms.ambigus) if noms else 0} ambigus", flush=True)
    return out


# --- b. destinataires -----------------------------------------------------------------------------------------------

def personnes(noms: V.Noms, mots: list[str], a: int | None, b: int | None) -> dict[str, dict]:
    """Personnes du lexique qui portent tous ces mots de nom, valables sur [a, b]."""
    jeux = []
    for m in mots:
        ents = [e for e in noms.entrees.get(V.plier(m), []) if e["type"] in TYPES_PERSONNE and e.get("qid")
                and noms.valable(e, a, b)]
        jeux.append({e["qid"]: e for e in ents})
    if not jeux:
        return {}
    communs = set(jeux[0]).intersection(*jeux[1:])
    return {q: jeux[0][q] for q in communs}


def destinataires(noms: V.Noms) -> dict:
    D = json.loads(DEST.read_text(encoding="utf-8"))["formes"]
    # formes existantes rattachées : nom cherché plié → [(forme, qid, statut)]
    connues = defaultdict(list)
    for forme, v in D.items():
        if v.get("statut") in ("sûr", "contexte") and v.get("personne") and v.get("nom_cherche"):
            connues[V.plier(v["nom_cherche"])].append((forme, v["personne"]["qid"], v["statut"],
                                                       v["personne"].get("nom"), v["personne"].get("naissance"),
                                                       v["personne"].get("mort")))
    lignes = []
    for forme, v in D.items():
        if v.get("statut") != "non trouvé":
            continue
        a = int(v["debut"][:4]) if v.get("debut") else None
        b = int(v["fin"][:4]) if v.get("fin") else None
        lu = v.get("nom_cherche") or ""
        corrections, ambigus = [], []
        noms.ambigus = []
        nom = lu
        m_fin = re.search(r"([^\W\d_]+[1-4])$", lu)
        if m_fin:
            # chiffre final : appel de note collé si le nom sans le chiffre est connu (« GANTEAUME1 », « COLLI1 »),
            # sinon d'abord lu comme une lettre (« ARRIGH1 » → Arrighi)
            sans = m_fin.group(1)[:-1]
            connu = V.plier(sans) in noms.entrees or V.plier(lu[:-1]) in connues
            r = None if connu else noms.examiner(m_fin.group(1), a, b)
            if r:
                corrections.append({"avant": m_fin.group(1), "apres": r["forme"], "cout": r["cout"],
                                    "qids": r["qids"], "sources": r["sources"]})
                nom = lu[:m_fin.start(1)] + r["forme"]
            else:
                nom = lu[:-1]
        appel = nom != lu and not corrections

        def rep(m):
            r = noms.examiner(m.group(0), a, b)
            if r:
                corrections.append({"avant": m.group(0), "apres": r["forme"], "cout": r["cout"],
                                    "qids": r["qids"], "sources": r["sources"]})
                return r["forme"]
            return m.group(0)
        corrige = V.JETON.sub(rep, nom)
        ambigus = list(noms.ambigus)
        ligne = {"forme": forme, "lettres": v["lettres"], "debut": v.get("debut"), "fin": v.get("fin"),
                 "nom_lu": lu, "nom_corrige": corrige, "appel_de_note": appel, "corrections": corrections}
        if ambigus:
            ligne["ambiguites"] = ambigus
        cle = V.plier(corrige)
        mots = [m for m in mots_de_nom(corrige) if "-" not in m or V.plier(m) in noms.entrees]
        if not corrections and not appel:
            ligne["statut"] = "ambigu (plusieurs formes proches)" if ambigus else "introuvable"
            # le nom tel quel, plié, est-il connu du lexique ? (accent parasite « CLARKË », ou forme absente de
            # Wikidata par libellé exact) : rattachement possible sans correction, compté à part
            if mots and all(V.plier(m) in noms.entrees for m in mots) and cle not in connues:
                ps = personnes(noms, mots, a, b)
                if ps:
                    ligne["sans_correction"] = {"personnes": sorted(ps)[:6], "unique": len(ps) == 1}
            lignes.append(ligne)
            continue
        # 1. variante d'une forme existante rattachée
        ex = connues.get(cle, [])
        qids = {e[1] for e in ex}
        if len(qids) > 1:                       # formes existantes en désaccord : la même civilité d'abord
            tete = V.plier(forme)[:-len(V.plier(lu))] if lu and V.plier(forme).endswith(V.plier(lu)) else None
            meme = [e for e in ex if tete is not None and V.plier(e[0]) == tete + cle]
            if meme and len({e[1] for e in meme}) == 1:
                ex, qids = meme, {meme[0][1]}
        if ex and len(qids) == 1:
            f0, q, st, nm, ne, mort = ex[0]
            ligne.update(formes_existantes=[e[0] for e in ex], personne={"qid": q, "nom": nm, "statut_forme": st})
            # la personne de la forme existante doit être adulte (20 ans) et vivante aux dates de la variante :
            # sinon l'erreur est dans destinataires.json, à revoir (« M. MELZI » → Giacomo Melzi, mort en 1802)
            if (ne and a and ne > a - 20) or (mort and b and mort < b):
                ligne.update(statut="à revoir", via="forme existante, personne non valable à ces dates")
            elif all(e[2] == "contexte" for e in ex):    # la forme existante a des homonymes : pas de choix ici
                ligne.update(statut="ambigu", via="forme existante à homonymes (contexte)")
            else:
                ligne.update(statut="rattaché", via="forme existante")
        elif ex:
            ligne.update(statut="ambigu", via="formes existantes de personnes différentes",
                         formes_existantes=[e[0] for e in ex], candidats=sorted(qids))
        else:
            # 2. personne du lexique, valable sur toute la période
            ps = personnes(noms, mots, a, b) if mots else {}
            if len(ps) == 1:
                q, e = next(iter(ps.items()))
                ligne.update(statut="rattaché", via="lexique", personne={"qid": q, "nom": e.get("nom") or
                                                                         e.get("de") or e["forme"],
                                                                         "source": e["source"]})
            elif ps:
                ligne.update(statut="ambigu", via="lexique", candidats=sorted(ps)[:8])
            else:
                ligne.update(statut="introuvable", via="nom réparé, aucune personne valable à ces dates")
        lignes.append(ligne)
    c = Counter(l["statut"] for l in lignes)
    via = Counter((l["statut"], l.get("via")) for l in lignes if l.get("via"))
    sans = [l for l in lignes if l.get("sans_correction")]
    resume = {"non_trouves": len(lignes), "statuts": dict(c), "par_voie": {f"{s} / {v}": n for (s, v), n in via.items()},
              "lettres_rattachees": sum(l["lettres"] for l in lignes if l["statut"] == "rattaché"),
              "appels_de_note": sum(l["appel_de_note"] for l in lignes),
              "connus_sans_correction": {"formes": len(sans),
                                         "une_seule_personne": sum(l["sans_correction"]["unique"] for l in sans)}}
    VARIANTES.write_text(json.dumps({
        "source": "destinataires.json (formes « non trouvé ») + lexique_noms.json ; scripts/v2_noms_mesures.py",
        "statut": "candidat, à relire : rien n'entre dans destinataires.json ni dans les bases sans accord",
        "resume": resume, "formes": lignes}, ensure_ascii=False, indent=1), encoding="utf-8")
    # échantillon stable : les 40 formes de plus petite empreinte (une forme ajoutée ou retirée ne rebat pas tout)
    rattaches = sorted((l for l in lignes if l["statut"] == "rattaché"),
                       key=lambda l: hashlib.md5(("noms-20261204|" + l["forme"]).encode("utf-8")).hexdigest())
    echantillon = rattaches[:40]
    return {"resume": resume, "echantillon": echantillon}


# --- c. recueils et Correspondance ----------------------------------------------------------------------------------

def corpus(noms: V.Noms) -> dict:
    fichiers = sorted(SUPP.glob("*.jsonl")) + [V.V2 / "documents_struct.jsonl"]
    cache: dict = {}
    res = {}
    for p in fichiers:
        c, formes, amb = Counter(), Counter(), Counter()
        for l in open(p, encoding="utf-8"):
            o = json.loads(l)
            d = o.get("date")
            an = int(d[:4]) if d and re.match(r"1[78]\d\d", d) else None
            c["pieces"] += 1
            vu = False
            for k in ("entete", "destinataire", "texte", "notes_editeur") + V.CHAMPS:
                if k == "destinataire" and "entete" in o:
                    continue                                  # le destinataire répète l'en-tête
                for t in V.textes(o.get(k)):
                    for w in V.JETON.findall(t):
                        if len(w) < 4 or not w[0].isupper():
                            continue
                        cle = (w, an)
                        if cle not in cache:
                            noms.ambigus = []
                            r = noms.examiner(w, an, an)
                            cache[cle] = (r["forme"] if r else None, bool(noms.ambigus))
                        r, a = cache[cle]
                        if r:
                            c["corrections"] += 1
                            formes[(w, r)] += 1
                            vu = True
                        elif a:
                            c["ambigus"] += 1
                            amb[w] += 1
            c["pieces_touchees"] += vu
        res[p.stem] = {**c, "formes_distinctes": len(formes),
                       "exemples": [f"{a} → {b} ({n})" for (a, b), n in formes.most_common(25)],
                       "toutes": [[a, b, n] for (a, b), n in formes.most_common()],
                       "ambigus_exemples": [f"{a} ({n})" for a, n in amb.most_common(10)]}
        print(f"  {p.stem} : {c['pieces']} pièces, {c['corrections']} noms réparés ({len(formes)} formes), "
              f"{c['pieces_touchees']} pièces touchées, {c['ambigus']} ambigus", flush=True)
    return res


def main() -> None:
    print("lexique du corpus (une lecture)…", flush=True)
    f, fl, bi, ft, pan = V.lexique(noms=True)
    EVAL.mkdir(parents=True, exist_ok=True)
    print("a. étalon", flush=True)
    a = etalon(f, fl, bi, ft, pan)
    del f, fl, bi
    noms = V.Noms(ft, pan, relatif=True)
    print("b. destinataires non trouvés", flush=True)
    b = destinataires(noms)
    print("  " + json.dumps(b["resume"], ensure_ascii=False), flush=True)
    print("c. recueils supplémentaires et Correspondance", flush=True)
    c = corpus(noms)
    lex = json.loads(V.LEXIQUE_NOMS.read_text(encoding="utf-8"))
    (EVAL / "noms_lexique.json").write_text(json.dumps({"lexique": lex["stats"], "etalon": a, "destinataires": b,
                                                        "corpus": c}, ensure_ascii=False, indent=1),
                                            encoding="utf-8")
    print(f"→ {(EVAL / 'noms_lexique.json').relative_to(ROOT)}, {VARIANTES.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

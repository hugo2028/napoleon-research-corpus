"""Tirage du jeu de référence et de l'échantillon de mise au point (protocole § 6), en une fois pour qu'ils soient
disjoints. Stratifié par période (les 9 tranches de periode()) et par type (lettre, ordre, bulletin ou proclamation),
avec une part de documents difficiles (titres et formes ambiguës).

    python graphe/scripts/tirage.py
Sorties : graphe/evaluations/reference.json (60 documents, graine 1821) et graphe/evaluations/mise_au_point.json
(20 documents, graine 1812). Ne jamais relancer pour « améliorer » un tirage : il est fixé une fois pour toutes.
"""
import json
import random
import re
import sqlite3
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))
sys.path.insert(0, str(ROOT / "graphe" / "scripts"))
from napoleon_archivist import build_letter_index  # noqa: E402
from build_graphe import periode  # noqa: E402

LETTRES = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
EVAL = ROOT / "graphe" / "evaluations"
TYPES = {"napoleon_letter": "lettre", "napoleon_order": "ordre", "Napoleon_order": "ordre", "bulletin": "bulletin",
         "napoleon_proclamation": "bulletin"}
DIFFICILE = re.compile(r"\b(?:roi de|reine de|duc de|duchesse de|prince de|princesse de|mon frère|mon cousin|"
                       r"vice-roi|grand-duc|le prince|le roi|l'archiduc)\b", re.I)
MIN_CARACTERES = 400          # un billet de deux lignes n'éprouve ni l'identification ni les liens


def documents():
    c = sqlite3.connect(LETTRES)
    _, passages = build_letter_index(c)
    out = []
    for doc, ids in passages.items():
        rows = [c.execute("SELECT source_kind, date_iso, text, date_reliable FROM chunks WHERE id=?", (i,)).fetchone()
                for i in ids]
        kind, date = rows[0][0], rows[0][1] or ""
        texte = "\n".join(r[2] or "" for r in rows)
        if kind not in TYPES or not date[:4].isdigit() or len(texte) < MIN_CARACTERES or rows[0][3] == 0:
            continue
        out.append({"doc": doc, "type": TYPES[kind], "date": date[:10], "periode": periode(int(date[:4])),
                    "difficile": bool(DIFFICILE.search(texte)), "longueur": len(texte)})
    return sorted(out, key=lambda d: d["doc"])


def tirer(pool, rnd, par_periode, difficiles_par_periode, quotas):
    """par période : d'abord les difficiles, puis les autres selon les quotas de type (repli sur les lettres)."""
    groupes = defaultdict(list)
    for d in pool:
        groupes[d["periode"]].append(d)
    choisis = []
    for per in sorted(groupes):
        g = groupes[per][:]
        rnd.shuffle(g)
        pris = [d for d in g if d["difficile"]][:difficiles_par_periode]
        reste = par_periode - len(pris)
        for typ, n in quotas:
            for d in g:
                if n == 0 or reste == 0:
                    break
                if d["type"] == typ and d not in pris:
                    pris.append(d)
                    n -= 1
                    reste -= 1
        for d in g:                                       # repli : compléter avec ce qui reste
            if reste == 0:
                break
            if d not in pris:
                pris.append(d)
                reste -= 1
        choisis += pris
    return choisis


def main():
    docs = documents()
    reference = tirer(docs, random.Random(1821), par_periode=7, difficiles_par_periode=2,
                      quotas=[("ordre", 1), ("bulletin", 1), ("lettre", 3)])[:60]
    deja = {d["doc"] for d in reference}
    reste = [d for d in docs if d["doc"] not in deja]
    mise_au_point = tirer(reste, random.Random(1812), par_periode=3, difficiles_par_periode=1,
                          quotas=[("ordre", 1), ("lettre", 1)])[:20]
    assert not deja & {d["doc"] for d in mise_au_point}
    for nom, lot, graine in (("reference", reference, 1821), ("mise_au_point", mise_au_point, 1812)):
        (EVAL / f"{nom}.json").write_text(json.dumps({
            "graine": graine, "corpus": "correspondance (lettres, ordres, bulletins et proclamations)",
            "regles": f"stratifié par période et par type ; difficiles = titres ou formes ambiguës ; "
                      f"au moins {MIN_CARACTERES} caractères ; date sûre",
            "documents": lot}, ensure_ascii=False, indent=1), encoding="utf-8")
        par = defaultdict(int)
        for d in lot:
            par[d["type"]] += 1
        print(nom, len(lot), dict(par), "difficiles :", sum(d["difficile"] for d in lot),
              "périodes :", len({d["periode"] for d in lot}))


if __name__ == "__main__":
    main()

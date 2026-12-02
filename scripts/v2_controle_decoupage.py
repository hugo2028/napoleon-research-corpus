"""Pipeline v2, contrôle de l'étape 1 : chaque document découpé (data/v2/documents.jsonl) est confronté à la base v1
(napoleon_clean.sqlite) : le texte de la lettre de même numéro en v1 doit se retrouver dans le document v2
(groupes de 4 mots). Contrôle indépendant des règles de découpage.

Écrit data/v2/controle_decoupage.json et affiche la synthèse, en distinguant les numéros lus et les numéros déduits.
"""
from __future__ import annotations

import json
import re
import sqlite3
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V2 = ROOT / "data" / "v2"


def mots(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return re.findall(r"[a-z]{2,}", "".join(c for c in s if not unicodedata.combining(c)))


def grams(ws):
    return {hash(" ".join(ws[i:i + 4])) for i in range(len(ws) - 3)}


def main() -> None:
    db = sqlite3.connect(ROOT / "data" / "rag" / "napoleon_clean.sqlite")
    v1 = defaultdict(list)
    for titre, texte in db.execute("SELECT title, text FROM chunks WHERE source_type='correspondance'"):
        m = re.match(r"\s*(\d{1,5})\.", titre or "")
        if m:
            v1[int(m.group(1))].append(texte)
    docs = [json.loads(l) for l in open(V2 / "documents.jsonl", encoding="utf-8")]
    res = Counter()
    douteux = []
    for d in docs:
        if d["numero"] not in v1:
            res[("sans équivalent v1", "déduit" if d.get("numero_deduit") else "lu")] += 1
            continue
        g1 = grams(mots(" ".join(v1[d["numero"]])))
        g2 = grams(mots(d["texte"]))
        if len(g1) < 8:
            res[("v1 trop court", "déduit" if d.get("numero_deduit") else "lu")] += 1
            continue
        part = len(g1 & g2) / len(g1)
        cat = "concorde" if part >= 0.6 else ("partiel" if part >= 0.2 else "discorde")
        res[(cat, "déduit" if d.get("numero_deduit") else "lu")] += 1
        if cat == "discorde":
            douteux.append({"id": d["id"], "deduit": bool(d.get("numero_deduit")), "part": round(part, 2),
                            "titre_v2": d["titre"][:60], "debut_v2": d["texte"][:120]})
    (V2 / "controle_decoupage.json").write_text(json.dumps({"synthese": {f"{a} / {b}": n for (a, b), n in res.items()},
                                                            "discordes": douteux}, ensure_ascii=False, indent=1),
                                                encoding="utf-8")
    for origine in ("lu", "déduit"):
        tot = sum(n for (a, b), n in res.items() if b == origine)
        lignes = ", ".join(f"{a} {n} ({n / tot:.1%})" for (a, b), n in sorted(res.items()) if b == origine)
        print(f"numéros {origine}s ({tot}) : {lignes}")


if __name__ == "__main__":
    main()

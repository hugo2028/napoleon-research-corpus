"""Banc gratuit des liens entre sources (docs/V2_BASE_FINALE.md, étape f) : aucune requête, aucun modèle.

Rapproche les textes par empreintes de mots (suites de 5 mots, pliées, échantillonnées 1 sur 8) :
  1. v1 → v2 : chaque passage de la Correspondance v1 (napoleon_clean.sqlite) est rattaché à la pièce v2 qui contient
     le plus de ses empreintes ; on compare au numéro de son titre (titre collé sur le texte d'une autre pièce ?) ;
  2. pièces v2 qu'aucun passage v1 ne couvre (lettres perdues par le découpage v1) ;
  3. les autres sources v1 (bulletins, lettres à Joséphine, marine, artillerie, inédites, campagne d'Italie) : où
     tombent-elles dans la v2 ;
  4. les compléments v2 (bulletins Pascal, recueils, Panckoucke, opuscules) : présence dans la Correspondance,
     comparée au drapeau posé par leur script (deja_*) ;
  5. les données dérivées qui pointent vers un passage v1 (tables de bataille, citations du graphe, jeu de référence
     du graphe, lectures au fil des visites) : part rattachable à une pièce v2 ;
  6. les pages Gallica (tables des tomes 1-15) : part des pièces v2 qui ont leur page.

Écrit docs/evaluations/v2_bench_liens.md, le détail en JSON et la table v1 → v2 (data/v2/v1_vers_v2.json).

    python scripts/v2_bench_liens.py
"""
import json
import re
import sqlite3
import unicodedata
import zlib
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V2 = ROOT / "data" / "v2"
V1 = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
META = ROOT / "napoleon-corpus" / "metadata"
OUT_MD = ROOT / "docs" / "evaluations" / "v2_bench_liens.md"
OUT_JSON = ROOT / "docs" / "evaluations" / "v2_bench_liens.json"
TABLE = V2 / "v1_vers_v2.json"
N, PAS = 5, 8            # suites de 5 mots ; une empreinte sur 8 gardée (mémoire)
SEUIL = 0.3              # part des empreintes d'un passage retrouvées dans la pièce pour l'y rattacher


def mots(t):
    t = unicodedata.normalize("NFKD", (t or "").lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.findall(r"[a-z]{2,}", t)


def empreintes(t):
    m = mots(t)
    out = set()
    for i in range(len(m) - N + 1):
        h = zlib.crc32(" ".join(m[i:i + N]).encode())
        if h % PAS == 0:
            out.add(h)
    return out


def charger_v2():
    """[(id, collection, numéro, texte)] : Correspondance et compléments."""
    docs = []
    for l in (V2 / "documents_struct.jsonl").open(encoding="utf-8"):
        d = json.loads(l)
        docs.append((d["id"], "correspondance", d.get("numero"), (d.get("ligne_date") or "") + " " + (d.get("corps") or "")))
    for f, col in [("bulletins_complement.jsonl", "bulletins Pascal"), ("recueils.jsonl", "recueils"),
                   ("panckoucke.jsonl", "Panckoucke"), ("opuscules.jsonl", "opuscules")]:
        for l in (V2 / f).open(encoding="utf-8"):
            d = json.loads(l)
            docs.append((d["id"], col, None, d.get("corps") or ""))
    for i, l in enumerate((V2 / "oeuvres.jsonl").open(encoding="utf-8")):
        d = json.loads(l)
        docs.append((f"oeuvres-{d.get('tome')}-{i:04d}", "Œuvres Sainte-Hélène", None, d.get("corps") or ""))
    return docs


def main():
    docs = charger_v2()
    index = defaultdict(list)
    taille = []
    for k, (_, _, _, t) in enumerate(docs):
        e = empreintes(t)
        taille.append(len(e))
        for h in e:
            index[h].append(k)
    for h in [h for h, v in index.items() if len(v) > 5]:     # formules répétées (« Archives de l'Empire »…)
        del index[h]
    print(f"index : {len(docs)} pièces v2, {len(index)} empreintes", flush=True)

    def meilleur(t, exclure=None):
        e = empreintes(t)
        if not e:
            return None, 0.0, 0
        c = Counter(k for h in e for k in index.get(h, ()) if k != exclure)
        if not c:
            return None, 0.0, len(e)
        k, n = c.most_common(1)[0]
        return k, n / len(e), len(e)

    res = {}
    # 1-3. v1 → v2
    con = sqlite3.connect(V1)
    rows = con.execute("SELECT id, chunk_key, source_type, source_kind, title, text FROM chunks").fetchall()
    table, classes, autres = {}, Counter(), defaultdict(Counter)
    couvertes = set()
    for cid, key, stype, skind, titre, texte in rows:
        k, part, ne = meilleur(texte)
        if ne < 3:
            cls = "trop court pour juger"
        elif k is None or part < SEUIL:
            cls = "sans pièce v2 correspondante"
        else:
            vid, col, num, _ = docs[k]
            table[cid] = {"v2": vid, "part": round(part, 2)}
            couvertes.add(k)
            if stype == "correspondance":
                m = re.match(r"\s*(\d{1,5})\.", titre or "")
                if col != "correspondance":
                    cls = f"rattaché à : {col}"
                elif m and num is not None and int(m.group(1)) != num:
                    cls = "rattaché, mais à une autre pièce que son titre"
                    table[cid]["titre_v1"] = int(m.group(1))
                else:
                    cls = "rattaché à la même pièce"
            else:
                cls = "rattaché"
                autres[stype][col] += 1
        if stype == "correspondance":
            classes[cls] += 1
        elif cls != "rattaché":
            autres[stype][cls] += 1
    res["v1_correspondance"] = classes.most_common()
    res["v1_autres_sources"] = {k: dict(v) for k, v in autres.items()}
    corr = [k for k, d in enumerate(docs) if d[1] == "correspondance"]
    perdues = [k for k in corr if k not in couvertes]
    mots_perdus = sum(len(mots(docs[k][3])) for k in perdues)
    res["v2_sans_v1"] = {"pieces": len(perdues), "sur": len(corr), "mots": mots_perdus,
                         "exemples": [docs[k][0] for k in perdues[:20]]}
    TABLE.write_text(json.dumps(table, ensure_ascii=False), encoding="utf-8")
    print(f"v1 → v2 : {classes.most_common()} ; pièces v2 sans v1 : {len(perdues)}", flush=True)

    # 4. compléments : déjà dans la Correspondance ?
    drapeaux = {"bulletins_complement.jsonl": "deja_dans_correspondance", "recueils.jsonl": "deja_dans_v2",
                "panckoucke.jsonl": "deja_v2", "opuscules.jsonl": "deja_ailleurs"}
    pos = {d[0]: k for k, d in enumerate(docs)}
    comp = {}
    for f, champ in drapeaux.items():
        acc = Counter()
        for l in (V2 / f).open(encoding="utf-8"):
            d = json.loads(l)
            k, part, ne = meilleur(d.get("corps") or "", exclure=pos.get(d["id"]))
            trouve = k is not None and part >= SEUIL and docs[k][1] == "correspondance"
            v = d.get(champ)
            drap = (v if isinstance(v, (int, float)) and not isinstance(v, bool) else float(bool(v))) >= 0.5   # part de mots communs
            acc[("présent" if trouve else "absent") + " / drapeau " + ("oui" if drap else "non")] += 1
        comp[f] = dict(acc)
    res["complements"] = comp

    # 5. données dérivées qui pointent vers un passage v1
    deriv = {}

    def compter(nom, ids):
        ids = [i for i in ids if isinstance(i, int)]
        deriv[nom] = {"references": len(ids), "rattachables": sum(1 for i in ids if i in table)}
    lb = json.loads((META / "lectures_batailles.json").read_text(encoding="utf-8"))
    compter("tables de bataille (lectures_batailles.json)",
            [x.get("passage") for v in lb.values() if isinstance(v, list) for g in v if isinstance(g, list)
             for x in g if isinstance(x, dict)])
    cg = json.loads((META / "citations_graphe.json").read_text(encoding="utf-8"))
    compter("citations du graphe (citations_graphe.json)",
            [x.get("passage") for v in cg.values() if isinstance(v, list) for x in v if isinstance(x, dict)])
    rf = json.loads((ROOT / "graphe" / "evaluations" / "reference.json").read_text(encoding="utf-8"))
    compter("jeu de référence du graphe (60 tirés)", [d.get("doc") for d in rf["documents"]])
    gl = ROOT / "data" / "rag" / "graphe_lu.sqlite"
    if gl.exists():
        g = sqlite3.connect(gl)
        compter("lectures au fil des visites (graphe_lu.sqlite)",
                [int(str(r[0]).split(":")[-1]) for r in g.execute("SELECT DISTINCT document FROM lectures")
                 if str(r[0]).split(":")[-1].isdigit()])
    res["derivees"] = deriv

    # 6. Gallica
    gp = json.loads((META / "gallica_pages.json").read_text(encoding="utf-8"))
    pages = {int(n) for t in gp.values() for n in t}
    par_tome = Counter()
    for l in (V2 / "documents_struct.jsonl").open(encoding="utf-8"):
        d = json.loads(l)
        par_tome[("t1-15" if d["tome"] <= 15 else "t16-28", d.get("numero") in pages)] += 1
    res["gallica"] = {f"{a} {'avec page' if b else 'sans page'}": n for (a, b), n in sorted(par_tome.items())}
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

    L = ["# Banc des liens entre sources (gratuit)", "",
         "Produit par `scripts/v2_bench_liens.py` : empreintes de 5 mots (pliés, une sur 8), seuil de rattachement "
         f"{SEUIL:.0%} des empreintes du passage. Aucune requête, aucun modèle. Table v1 → v2 : `data/v2/v1_vers_v2.json`.", "",
         "## 1. Passages de la Correspondance v1 → pièces v2", "", "| Cas | Passages v1 |", "|---|---|"]
    L += [f"| {k} | {n} |" for k, n in res["v1_correspondance"]]
    s = res["v2_sans_v1"]
    L += ["", f"## 2. Pièces v2 qu'aucun passage v1 ne couvre", "",
          f"**{s['pieces']} pièces sur {s['sur']}** ({s['pieces'] / s['sur']:.1%}), {s['mots']:,} mots : ce que la "
          "base actuelle n'a pas (lettres perdues ou amputées par le découpage v1, ou trop abîmées pour être "
          "reconnues). Exemples : " + ", ".join(s["exemples"][:10]) + ".", "",
          "## 3. Autres sources v1", "", "| Source v1 | Où elle tombe en v2 |", "|---|---|"]
    for k, v in res["v1_autres_sources"].items():
        L.append(f"| {k} | " + ", ".join(f"{a} {n}" for a, n in sorted(v.items(), key=lambda x: -x[1]) if n) + " |")
    L += ["", "## 4. Compléments v2 : présents dans la Correspondance ?", "",
          "Comparé au drapeau que pose le script de chaque complément (part de mots communs avec la v2 ≥ 50 %).", "", "| Fichier | Résultat |", "|---|---|"]
    for k, v in comp.items():
        L.append(f"| {k} | " + ", ".join(f"{a} : {n}" for a, n in sorted(v.items())) + " |")
    L += ["", "## 5. Données dérivées liées à un passage v1", "", "| Données | Références | Rattachables à une pièce v2 |",
          "|---|---|---|"]
    for k, v in deriv.items():
        L.append(f"| {k} | {v['references']} | {v['rattachables']} ({v['rattachables'] / max(v['references'], 1):.0%}) |")
    L += ["", "## 6. Pages Gallica", "", "| Tomes | Pièces |", "|---|---|"]
    L += [f"| {k} | {n} |" for k, n in res["gallica"].items()]
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[-30:]))


if __name__ == "__main__":
    main()

"""Banc gratuit des dates de la v2 (docs/V2_BASE_FINALE.md, étape c) : aucune requête, aucun modèle.

Mesure, sur les pièces de la Correspondance découpées (data/v2/documents_struct.jsonl) :
  1. la répartition des pièces par source de la date (deux calendriers concordants, grégorien seul, républicain
     seul, année reprise des voisines…), les conflits signalés et les pièces hors de la suite chronologique ;
  2. les conflits entre les deux calendriers imprimés, recalculés ici indépendamment (républicain → grégorien) ;
  3. l'accord entre la date v1 (napoleon_clean.sqlite, même numéro de pièce) et la date v2 par règles ;
  4. sur l'étalon (62 pièces relues à la main, napoleon-corpus/metadata/v2_echantillon/reference.json) :
     exactitude de la date v1 et de la date v2 par règles, au jour.

Écrit docs/evaluations/v2_bench_dates.md (et le détail en JSON à côté).

    python scripts/v2_bench_dates.py
"""
import datetime as dt
import json
import re
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from v2_metadonnees import DEBUT_AN, MOIS_REP, romain, nombre  # noqa: E402

STRUCT = ROOT / "data" / "v2" / "documents_struct.jsonl"
V1 = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
ETALON = ROOT / "napoleon-corpus" / "metadata" / "v2_echantillon" / "reference.json"
OUT_MD = ROOT / "docs" / "evaluations" / "v2_bench_dates.md"
OUT_JSON = ROOT / "docs" / "evaluations" / "v2_bench_dates.json"

MOIS = {"janvier": 1, "février": 2, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7,
        "août": 8, "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11, "décembre": 12, "decembre": 12}
REP_PROPRE = re.compile(r"\b(\d{1,2}|1er)\s+(" + "|".join(MOIS_REP).replace("ô", "[ôo]").replace("é", "[ée]")
                        + r")\s+an\s+([ivxlIVXL]{1,5})\b", re.I)
GREG_PROPRE = re.compile(r"\b(\d{1,2}|1er)\s+(" + "|".join(MOIS) + r")\s+(1[78]\d\d)\b", re.I)


def plier(s):
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFKD", s.lower()) if not unicodedata.combining(c))


def rep_vers_greg(jour, mois, an):
    """Jour, mois républicain (1-12), an → date grégorienne (années II à XIV)."""
    if an not in DEBUT_AN:
        return None
    return DEBUT_AN[an] + dt.timedelta(days=(mois - 1) * 30 + jour - 1)


def conflit_calendriers(ligne):
    """Sur une ligne de date bien lue (chiffres propres), les deux calendriers imprimés concordent-ils ?
    None si la ligne ne porte pas les deux sous une forme lisible sans deviner."""
    if not ligne:
        return None
    r, g = REP_PROPRE.search(ligne), GREG_PROPRE.search(ligne)
    if not (r and g):
        return None
    mois_rep = [plier(m) for m in MOIS_REP].index(plier(r.group(2)).replace("o", "o"))
    an = romain(r.group(3).lower())
    jr = 1 if r.group(1).lower() == "1er" else int(r.group(1))
    d_rep = rep_vers_greg(jr, mois_rep + 1, an) if an else None
    try:
        d_greg = dt.date(int(g.group(3)), MOIS[plier(g.group(2)) if plier(g.group(2)) in MOIS else g.group(2).lower()],
                         1 if g.group(1).lower() == "1er" else int(g.group(1)))
    except (ValueError, KeyError):
        return None
    if not d_rep:
        return None
    return {"republicain": d_rep.isoformat(), "gregorien": d_greg.isoformat(), "ecart_jours": (d_greg - d_rep).days}


def dates_v1():
    """{numéro de pièce: date v1} pour la Correspondance (premier passage du numéro)."""
    c = sqlite3.connect(V1)
    out = {}
    for titre, date in c.execute("SELECT title, date_iso FROM chunks WHERE source_type='correspondance' ORDER BY id"):
        m = re.match(r"\s*(\d{1,5})\.", titre or "")
        if m and int(m.group(1)) not in out:
            out[int(m.group(1))] = (date or "")[:10] or None
    return out


def main():
    docs = [json.loads(l) for l in STRUCT.open(encoding="utf-8")]
    res = {"pieces": len(docs)}
    res["source_date"] = Counter(d.get("date_source") or "sans date" for d in docs).most_common()
    res["conflit_signale"] = sum(1 for d in docs if d.get("date_conflit"))
    res["hors_suite"] = sum(1 for d in docs if d.get("date_hors_suite"))
    # 2. conflits recalculés
    lus, conflits = 0, []
    for d in docs:
        c = conflit_calendriers(d.get("ligne_date") or "")
        if c is None:
            continue
        lus += 1
        if c["ecart_jours"] != 0:
            conflits.append({"id": d["id"], "numero": d.get("numero"), "ligne_date": d["ligne_date"][:90], **c,
                             "date_v2": d.get("date")})
    res["deux_calendriers_lisibles"] = lus
    res["conflits_recalcules"] = len(conflits)
    res["conflits_ecart"] = Counter(("±1 jour" if abs(c["ecart_jours"]) == 1 else "2-10 jours"
                                     if abs(c["ecart_jours"]) <= 10 else "plus de 10 jours") for c in conflits)
    res["conflits_exemples"] = sorted(conflits, key=lambda c: -abs(c["ecart_jours"]))[:15]
    # 3. v1 contre v2
    v1 = dates_v1()
    acc = Counter()
    for d in docs:
        n = d.get("numero")
        if n is None or n not in v1:
            acc["numéro absent de la v1"] += 1
            continue
        a, b = v1[n], d.get("date")
        if not a or not b or len(a) < 10 or len(b) < 10:
            acc["une des deux sans date au jour"] += 1
        elif a == b:
            acc["identiques"] += 1
        else:
            e = abs((dt.date.fromisoformat(a) - dt.date.fromisoformat(b)).days)
            acc["écart ≤ 3 jours" if e <= 3 else "écart ≤ 1 an" if e <= 366 else "écart > 1 an"] += 1
    res["v1_contre_v2"] = acc.most_common()
    # 4. étalon
    et = json.loads(ETALON.read_text(encoding="utf-8"))
    par_id = {d["id"]: d for d in docs}
    ex = Counter()
    for e in et:
        d = par_id.get(e["id"])
        if not d or not e.get("date") or len(e["date"]) < 10:
            continue
        ex["pièces"] += 1
        ex["v2 règles exactes"] += int(d.get("date") == e["date"])
        n = d.get("numero")
        if n in v1:
            ex["v1 présentes"] += 1
            ex["v1 exactes"] += int(v1[n] == e["date"])
    res["etalon"] = dict(ex)
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    # rapport
    L = ["# Banc des dates v2 (gratuit)", "", "Produit par `scripts/v2_bench_dates.py` ; aucune requête, aucun modèle.", "",
         f"**{res['pieces']} pièces** de la Correspondance (tomes 1-28) découpées en v2.", "",
         "## 1. Source de la date (règles v2)", "", "| Source | Pièces | Part |", "|---|---|---|"]
    for k, n in res["source_date"]:
        L.append(f"| {k} | {n} | {n / res['pieces']:.1%} |")
    L += ["", f"Conflits signalés par `v2_metadonnees.py` : {res['conflit_signale']} ; pièces hors de la suite "
          f"chronologique : {res['hors_suite']}.", "",
          "## 2. Les deux calendriers imprimés, recalculés", "",
          f"Lignes où les deux dates sont lisibles sans deviner (chiffres propres) : {lus}. Désaccords : "
          f"**{len(conflits)}** ({len(conflits) / max(lus, 1):.1%}) : "
          + ", ".join(f"{k} {n}" for k, n in res["conflits_ecart"].most_common()) + ".", "",
          "Un écart d'un jour est souvent une erreur de l'édition elle-même (ou de notre table des débuts d'année) ; "
          "un grand écart, une faute d'OCR sur l'un des deux. Exemples (les plus grands écarts) :", "",
          "| Pièce | Ligne de date | Républicain → | Grégorien imprimé | Date v2 |", "|---|---|---|---|---|"]
    for c in res["conflits_exemples"]:
        L.append(f"| {c['id']} | {c['ligne_date'].replace('|', ' ')} | {c['republicain']} | {c['gregorien']} | "
                 f"{c['date_v2']} |")
    L += ["", "## 3. Date v1 contre date v2 (même numéro de pièce)", "", "| Cas | Pièces |", "|---|---|"]
    for k, n in res["v1_contre_v2"]:
        L.append(f"| {k} | {n} |")
    e = res["etalon"]
    L += ["", "## 4. Sur l'étalon relu à la main", "",
          f"{e.get('pièces', 0)} pièces datées au jour dans l'étalon : date v2 par règles exacte "
          f"**{e.get('v2 règles exactes', 0)}/{e.get('pièces', 0)}** ; date v1 exacte "
          f"**{e.get('v1 exactes', 0)}/{e.get('v1 présentes', 0)}** (pièces présentes en v1).", ""]
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:6]))
    print(f"conflits {len(conflits)}/{lus} ; v1/v2 {res['v1_contre_v2']} ; étalon {e}")


if __name__ == "__main__":
    main()

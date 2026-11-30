"""Contrôle des dates de la Correspondance (docs/STRATEGIE.md, étape 4). Ne modifie rien.

Trois témoins pour chaque document (lettre, ordre, proclamation, bulletin) de la base nettoyée :
  1. la date grégorienne écrite en tête du texte (« Gumbinnen, 20 juin 1812 ») ;
  2. la date républicaine écrite en tête (« 16 vendémiaire an IV »), convertie ;
  3. les lettres voisines par numéro : la Correspondance est numérotée dans l'ordre chronologique, la médiane
     des dates des voisines situe le document.
La date en base est comparée à ces témoins ; quand ils se contredisent (OCR de l'en-tête), le verdict le dit.
Les récits de Sainte-Hélène (source_kind « memoir ») sont exclus : leurs dates sont celles des faits racontés.

Écrit napoleon-corpus/metadata/date_check.csv (un document par ligne) et docs/DATES_A_VERIFIER.md (bilan).

    python scripts/check_header_dates.py
"""
import csv
import datetime as dt
import re
import sqlite3
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from napoleon_archivist import build_letter_index  # noqa: E402

DB = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
CSV_OUT = ROOT / "napoleon-corpus" / "metadata" / "date_check.csv"
MD_OUT = ROOT / "docs" / "DATES_A_VERIFIER.md"
TETE = 260            # caractères lus au début du texte
ACCORD = 3            # jours : deux dates « s'accordent »
VOISINS = 6           # lettres voisines par numéro, de part et d'autre
ACCORD_VOISINS = 45   # jours : une date s'accorde avec ses voisines

MOIS = {"janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7, "aout": 8,
        "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12}
MOIS_REP = ["vendemiaire", "brumaire", "frimaire", "nivose", "pluviose", "ventose", "germinal", "floreal",
            "prairial", "messidor", "thermidor", "fructidor"]
AN_DEBUT = {2: (1793, 9, 22), 3: (1794, 9, 22), 4: (1795, 9, 23), 5: (1796, 9, 22), 6: (1797, 9, 22),
            7: (1798, 9, 22), 8: (1799, 9, 23), 9: (1800, 9, 23), 10: (1801, 9, 23), 11: (1802, 9, 23),
            12: (1803, 9, 24), 13: (1804, 9, 23), 14: (1805, 9, 23)}   # 1er vendémiaire
ANS_LETTRES = {"deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8, "neuf": 9,
               "dix": 10, "onze": 11, "douze": 12, "treize": 13, "quatorze": 14}
ROMAINS = {"i": 1, "v": 5, "x": 10}
EXCLUS = {"memoir", "editorial"}

JOUR = r"(1er|premier|\d{1,2})"
RE_GREG = re.compile(JOUR + r"\s+(" + "|".join(MOIS) + r")\s+(1[78]\d\d)")
RE_REP = re.compile(JOUR + r"\s+(" + "|".join(MOIS_REP) + r")\s+an\s+([ivx]+|\d{1,2}|"
                    + "|".join(ANS_LETTRES) + r")\b")
RE_NUMERO = re.compile(r"^\s*(\d{1,5})\.\s")


def sans_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def an_republicain(s: str) -> int | None:
    if s in ANS_LETTRES:
        return ANS_LETTRES[s]
    if s.isdigit():
        return int(s)
    total = 0
    for i, c in enumerate(s):
        v = ROMAINS[c]
        total += -v if i + 1 < len(s) and ROMAINS[s[i + 1]] > v else v
    return total


def jour(s: str) -> int:
    return 1 if s in ("1er", "premier") else int(s)


def lire_dates(texte: str) -> tuple[dt.date | None, dt.date | None]:
    """(date grégorienne, date républicaine convertie) lues en tête du texte ; None si absente."""
    t = sans_accents(texte[:TETE])
    greg = repu = None
    g = RE_GREG.search(t)
    if g:
        try:
            greg = dt.date(int(g.group(3)), MOIS[g.group(2)], jour(g.group(1)))
        except ValueError:
            pass
    r = RE_REP.search(t)
    if r:
        an = an_republicain(r.group(3))
        if an in AN_DEBUT and 1 <= jour(r.group(1)) <= 30:
            repu = dt.date(*AN_DEBUT[an]) + dt.timedelta(days=MOIS_REP.index(r.group(2)) * 30 + jour(r.group(1)) - 1)
    return greg, repu


def iso(d: str | None) -> dt.date | None:
    try:
        return dt.date.fromisoformat(d) if d and len(d) == 10 else None
    except ValueError:
        return None


def proche(a, b, jours: int) -> bool:
    return a is not None and b is not None and abs((a - b).days) <= jours


def main():
    conn = sqlite3.connect(DB)
    _, passages = build_letter_index(conn)
    rows = {r[0]: r for r in conn.execute(
        "SELECT id, chunk_key, source_type, source_kind, title, text, date_iso, date_reliable FROM chunks")}
    docs = []
    for premier in passages:
        cid, key, stype, kind, title, text, date, fiable = rows[premier]
        if kind in EXCLUS:
            continue
        m = RE_NUMERO.match(title or "")
        docs.append({"id": cid, "chunk_key": key, "collection": (key or stype or "").rsplit("_", 1)[0], "type": kind, "titre": (title or "")[:70],
                     "numero": int(m.group(1)) if m else None, "base": iso(date), "date_base": date or "",
                     "fiable": fiable, "texte": text or ""})

    # Témoin 3 : médiane des dates des lettres voisines par numéro, dans la même collection (chaque
    # collection a sa propre numérotation) ; dates fiables seulement
    par_collection = defaultdict(list)
    for d in docs:
        if d["numero"]:
            par_collection[d["collection"]].append(d)
    for membres in par_collection.values():
        membres.sort(key=lambda d: d["numero"])
        for k, d in enumerate(membres):
            autour = [x["base"] for x in membres[max(0, k - VOISINS):k] + membres[k + 1:k + 1 + VOISINS]
                      if x["base"] and x["fiable"] != 0]
            d["voisins"] = (dt.date.fromordinal(int(statistics.median(a.toordinal() for a in autour)))
                            if len(autour) >= 4 else None)

    verdicts, exemples = Counter(), defaultdict(list)
    for d in docs:
        greg, repu = lire_dates(d["texte"])
        base, vois = d["base"], d.get("voisins")
        def ecart(a):          # distance aux voisines, en jours (None si on ne peut pas mesurer)
            return abs((a - vois).days) if a and vois else None

        def plus_proche(a, b):
            """Celui des deux que les voisines désignent nettement (3 jours de marge, à moins de 45 jours)."""
            ea, eb = ecart(a), ecart(b)
            if ea is None or eb is None:
                return None
            if ea + ACCORD < eb and ea <= ACCORD_VOISINS:
                return a
            if eb + ACCORD < ea and eb <= ACCORD_VOISINS:
                return b
            return None

        # La date de l'en-tête : les deux calendriers s'ils s'accordent, sinon celui que désignent les voisines
        if greg and repu and not proche(greg, repu, ACCORD):
            tete = plus_proche(repu, greg)
            note = ("en-tête contradictoire : " + ("républicaine" if tete == repu else "grégorienne")
                    + " retenue (voisines)") if tete else "en-tête contradictoire, non tranché"
        else:
            tete, note = (repu or greg), ""

        if tete is None and not note:
            v = "pas de date en tête" if base is None or vois is None or proche(base, vois, ACCORD_VOISINS) \
                else "sans en-tête, loin des voisines"
        elif tete is None:
            v = note
        elif base is None:
            v = "date lue, absente en base"
        elif proche(tete, base, ACCORD):
            v = "cohérente" if d["fiable"] != 0 else "cohérente mais marquée non fiable"
        else:
            gagnant = plus_proche(tete, base)
            v = ("base fausse (en-tête confirmé par les voisines)" if gagnant == tete
                 else "en-tête douteux (base confirmée par les voisines)" if gagnant == base
                 else "désaccord à trancher")
        verdicts[v] += 1
        d.update({"date_tete": tete.isoformat() if tete else "", "gregorienne": greg.isoformat() if greg else "",
                  "republicaine": repu.isoformat() if repu else "", "date_voisines": vois.isoformat() if vois else "",
                  "verdict": v, "note": note, "debut": " ".join(d["texte"][:110].split())})
        if len(exemples[v]) < 8:
            exemples[v].append(d)

    champs = ["id", "chunk_key", "type", "numero", "titre", "date_base", "fiable", "date_tete", "gregorienne",
              "republicaine", "date_voisines", "verdict", "note", "debut"]
    with CSV_OUT.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=champs, extrasaction="ignore")
        w.writeheader()
        w.writerows(docs)

    md = ["# Dates à vérifier", "",
          "Produit par `scripts/check_header_dates.py` (rien n'est modifié). Trois témoins : date grégorienne "
          "de l'en-tête, date républicaine de l'en-tête, médiane des lettres voisines par numéro. Récits de "
          "Sainte-Hélène exclus. Liste complète : `napoleon-corpus/metadata/date_check.csv`.", "",
          f"{len(docs)} documents.", "", "| Verdict | Documents |", "|---|---:|"]
    md += [f"| {v} | {n} |" for v, n in verdicts.most_common()]
    for v, _ in verdicts.most_common():
        if v in ("cohérente", "pas de date en tête"):
            continue
        md += ["", f"## {v[0].upper() + v[1:]}", "",
               "| id | Titre | En base | En-tête | Voisines | Début du texte |", "|---|---|---|---|---|---|"]
        md += [f"| {e['id']} | {e['titre']} | {e['date_base']} | {e['date_tete'] or e['gregorienne'] + ' / ' + e['republicaine']}"
               f" | {e['date_voisines']} | {e['debut'][:80]} |" for e in exemples[v]]
    MD_OUT.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(dict(verdicts.most_common()))


if __name__ == "__main__":
    main()

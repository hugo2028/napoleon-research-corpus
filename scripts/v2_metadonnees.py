"""Pipeline v2, étape 2 (docs/PIPELINE_V2.md) : lieu et date de chaque document découpé à l'étape 1, lus dans la
ligne « Lieu, date » qui ouvre presque chaque pièce, sans modèle de langue.

- date grégorienne lue avec les fautes d'OCR courantes (« 3o juin 1 8 1 2 », « i5 », « 1er », « 180ft ») ;
- date républicaine (« 26 brumaire an VII », « an xm ») convertie ; quand les deux sont écrites, elles doivent
  concorder, sinon la républicaine (mot et chiffre romain, plus robustes à l'OCR) l'emporte et l'écart est noté ;
- contrôle par la numérotation : l'édition est chronologique, une date qui s'écarte nettement de celles des pièces
  voisines est signalée (erreur de date ou de découpage).

Gratuit. Lit data/v2/documents.jsonl, écrit data/v2/documents_meta.jsonl et data/v2/metadonnees.json (bilan).
"""
from __future__ import annotations

import datetime as dt
import json
import re
import statistics
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V2 = ROOT / "data" / "v2"

MOIS = {"janvier": 1, "février": 2, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7,
        "août": 8, "aout": 8, "septembre": 9, "octobre": 10, "novembre": 11, "décembre": 12, "decembre": 12}
MOIS_REP = ["vendémiaire", "brumaire", "frimaire", "nivôse", "pluviôse", "ventôse", "germinal", "floréal", "prairial",
            "messidor", "thermidor", "fructidor"]
# 1er vendémiaire de chaque année républicaine
DEBUT_AN = {2: dt.date(1793, 9, 22), 3: dt.date(1794, 9, 22), 4: dt.date(1795, 9, 23), 5: dt.date(1796, 9, 22),
            6: dt.date(1797, 9, 22), 7: dt.date(1798, 9, 22), 8: dt.date(1799, 9, 23), 9: dt.date(1800, 9, 23),
            10: dt.date(1801, 9, 23), 11: dt.date(1802, 9, 23), 12: dt.date(1803, 9, 24), 13: dt.date(1804, 9, 23),
            14: dt.date(1805, 9, 23)}
ROMAINS = {"i": 1, "ii": 2, "iii": 3, "iv": 4, "v": 5, "vi": 6, "vii": 7, "viii": 8, "ix": 9, "x": 10, "xi": 11,
           "xii": 12, "xiii": 13, "xiv": 14}

# « a3 avril », « a5 avril » : « a » est un 2 mal lu (vérifié sur l'échantillon de référence)
NOMBRE = r"(1er|1\s*er|ier|i\s*er|(?<![A-Za-zÀ-ÿ])a\d|[\dIilOoS]{1,2}|[\dIilOoS]\s[\dIilOoS])"
GREG = re.compile(NOMBRE + r"\s*\S?\s*(" + "|".join(MOIS) + r")\.?\s*,?\s*((?:[1lit]\s*[78]\s*[\dOoSIil]\s*[\dOoSIilftS]{1,2}))",
                  re.I)
PARTIELLE = re.compile(r"(?:" + NOMBRE + r"\s*\S?\s*)?\b(" + "|".join(MOIS) + r")\b\.?\s*,?\s*\S{0,9}", re.I)
COMPL = re.compile(r"(\d|[ivx]+)\s*e?\s*jour\s+compl[ée]mentaire\s*,?\s*an\s+([ivxlmnu1]{1,5})\b", re.I)
REP = re.compile(NOMBRE + r"\s*\S?\s*(" + "|".join(MOIS_REP).replace("ô", "[ôo]").replace("é", "[ée]")
                 + r")\s*,?\s*an\s+([ivxlmnu1]{1,5})\b", re.I)
CHIFFRE = str.maketrans({"I": "1", "i": "1", "l": "1", "O": "0", "o": "0", "S": "5", "f": "4", "t": "1", "a": "2"})


def nombre(s: str) -> int | None:
    s = s.lower().replace(" ", "")
    if s in ("1er", "ier"):
        return 1
    s = re.sub(r"\D", "", s.translate(CHIFFRE))
    return int(s) if s else None


def romain(s: str) -> int | None:
    s = s.lower().replace("m", "iii").replace("n", "ii").replace("u", "ii").replace("l", "i").replace("1", "i")
    return ROMAINS.get(s)


def lire_date(texte: str) -> dict:
    """Première date grégorienne et première date républicaine des 600 premiers caractères."""
    tete = texte[:600]
    out = {}
    g = GREG.search(tete)
    if g:
        j, an = nombre(g.group(1)), nombre(g.group(3))
        try:
            out["greg"] = dt.date(an, MOIS[g.group(2).lower()], j).isoformat() if j and an else None
        except ValueError:
            out["greg"] = None
        out["greg_texte"] = g.group(0)
        out["greg_pos"] = g.start()
    c = COMPL.search(tete)
    if c:
        an = romain(c.group(2))
        n = nombre(c.group(1)) or ROMAINS.get(c.group(1).lower())
        if an in DEBUT_AN and n and 1 <= n <= 6:
            out["rep"] = (DEBUT_AN[an] + dt.timedelta(days=360 + n - 1)).isoformat()
            out["rep_texte"], out["rep_pos"] = c.group(0), c.start()
            return out
    r = REP.search(tete)
    if r:
        j, an = nombre(r.group(1)), romain(r.group(3))
        mois = next((k for k, m in enumerate(MOIS_REP)
                     if re.fullmatch(m.replace("ô", "[ôo]").replace("é", "[ée]"), r.group(2), re.I)), None)
        if j and an in DEBUT_AN and mois is not None and 1 <= j <= 30:
            out["rep"] = (DEBUT_AN[an] + dt.timedelta(days=mois * 30 + j - 1)).isoformat()
        out["rep_texte"] = r.group(0)
        out["rep_pos"] = r.start()
    return out


def lieu_de(texte: str, pos: int | None) -> str | None:
    """Le lieu : ce qui précède la date sur sa ligne (« Quartier général, au Caire, » → « au Caire »)."""
    if pos is None:
        return None
    debut = texte.rfind("\n", 0, pos) + 1
    avant = texte[debut:pos].strip(" ,.;:-—")
    avant = re.sub(r"^(Quartier général|Quartier impérial|Au quartier général|Q\. G\.)\s*,?\s*", "", avant, flags=re.I)
    # jour abîmé (« à brumaire an n ») : la date commence au nom du mois ou à « an » ; le lieu s'arrête avant
    mois = "|".join(list(MOIS) + MOIS_REP).replace("ô", "[ôo]")
    avant = re.split(r",?\s*(?:\S{1,3}\s+)?\b(?:" + mois + r")\b|\(|,\s*an\s+[IVXivxlnmu]+\b", avant, flags=re.I)[0]
    avant = re.sub(r"^Quartier\s*g[ée]n[ée]ral\s*,?\s*", "", avant.strip(" ,.;:-—"), flags=re.I)
    garde = []                                      # « Milan, ayaoréal an iv » : arrêt au segment daté
    for seg in avant.split(","):
        if re.search(r"\d|\ban\b|\bjour\b", seg, re.I):
            break
        garde.append(seg)
    avant = ",".join(garde).strip(" ,.;:-—")
    return avant[:80] or None


def main() -> None:
    docs = [json.loads(l) for l in open(V2 / "documents.jsonl", encoding="utf-8")]
    stats = Counter()
    lus = []
    for d in docs:
        lu = lire_date(d["texte"])
        lus.append(lu)
        d["date_texte"] = lu.get("greg_texte") or lu.get("rep_texte")
        positions = [x for x in (lu.get("greg_pos"), lu.get("rep_pos")) if x is not None]
        d["lieu"] = lieu_de(d["texte"], min(positions) if positions else None)

    def valide(x):
        try:
            j = dt.date.fromisoformat(x)
            return j if 1785 <= j.year <= 1821 else None
        except (TypeError, ValueError):
            return None

    # 1er passage : dates sûres (les deux calendriers concordent, ou un seul écrit et plausible)
    sures = []
    for d, lu in zip(docs, lus):
        g, r = valide(lu.get("greg")), valide(lu.get("rep"))
        sure = (g if g and r and abs((g - r).days) <= 1 else None) or (r if r and not lu.get("greg_texte") else None) \
            or (g if g and not lu.get("rep_texte") else None)
        sures.append(sure)

    def mediane(k):
        v = [x for x in sures[max(0, k - 6):k] + sures[k + 1:k + 7] if x]
        return statistics.median_low(v) if len(v) >= 3 else None

    # 2e passage : chaque pièce prend, parmi ses lectures (et la même date avec l'année des voisines), la plus proche
    # de la médiane de ses voisines ; au-delà de 60 jours, elle est signalée
    for k, (d, lu) in enumerate(zip(docs, lus)):
        med = mediane(k)
        cands = []
        for src, x in (("grégorien", lu.get("greg")), ("républicain", lu.get("rep"))):
            j = valide(x)
            if j:
                cands.append((src, j))
        if med and lu.get("greg_texte"):                  # année mal lue : même jour et mois, année des voisines
            m = GREG.search(lu["greg_texte"])
            jour_m = nombre(m.group(1)) if m else None
            if m and jour_m:
                for an in (med.year - 1, med.year, med.year + 1):
                    try:
                        cands.append(("grégorien, année corrigée par les voisines",
                                      dt.date(an, MOIS[m.group(2).lower()], jour_m)))
                    except ValueError:
                        pass
        if not cands and med:                             # année illisible : jour et mois lus, année des voisines
            m = PARTIELLE.search(d["texte"][:400])
            if m:
                jour_m = nombre(m.group(1)) if m.group(1) else None
                for an in (med.year - 1, med.year, med.year + 1):
                    try:
                        cands.append(("jour et mois lus, année des voisines" if jour_m else
                                      "mois lu, jour inconnu, année des voisines",
                                      dt.date(an, MOIS[m.group(2).lower()], jour_m if jour_m and jour_m <= 31 else 1)))
                    except ValueError:
                        pass
        if not cands:
            d["date"], d["date_source"] = None, None
            stats["sans date"] += 1
            continue
        if med:
            src, j = min(cands, key=lambda c: (abs((c[1] - med).days), "corrigée" in c[0]))
        else:
            src, j = cands[0]
        g, r = valide(lu.get("greg")), valide(lu.get("rep"))
        if g and r and abs((g - r).days) <= 1:
            src = "grégorien = républicain"
        elif g and r:
            d["date_conflit"] = {"gregorien": lu.get("greg_texte"), "republicain": lu.get("rep_texte"),
                                 "retenu": src}
        d["date"], d["date_source"] = j.isoformat(), src
        stats[src] += 1
        if med and abs((j - med).days) > 60:
            d["date_hors_suite"] = (j - med).days
            stats["hors suite (> 60 jours des voisines)"] += 1
    with open(V2 / "documents_meta.jsonl", "w", encoding="utf-8") as f:
        for d in docs:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    n = len(docs)
    bilan = {k: v for k, v in stats.most_common()}
    (V2 / "metadonnees.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in stats.most_common():
        print(f"  {k} : {v} ({v / n:.1%})")


if __name__ == "__main__":
    main()

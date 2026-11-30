"""Audit de couverture des sources par épisode (docs/STRATEGIE.md, étape 2).

Pour chaque épisode de napoleon-corpus/metadata/episodes.json : nombre de lettres et autres documents datés
de la Correspondance (base nettoyée), et passages des Œuvres rattachés (à la main pour un ouvrage à épisode
unique, sinon par la période de leur section). Écrit docs/COUVERTURE.md. Aucun appel réseau.

    python scripts/audit_couverture.py
"""
import json
import sqlite3
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from napoleon_archivist import build_letter_index  # noqa: E402

META = ROOT / "napoleon-corpus" / "metadata"
EPISODES = json.loads((META / "episodes.json").read_text(encoding="utf-8"))["episodes"]
SECTIONS = {k: v for k, v in json.loads((META / "oeuvres_sections.json").read_text(encoding="utf-8")).items()
            if not k.startswith("_")}

# Types de documents de la Correspondance, regroupés pour la lecture
GENRE = {"napoleon_letter": "lettres", "correspondance": "lettres", "correspondence": "lettres",
         "napoleon_order": "ordres", "Napoleon_order": "ordres",
         "napoleon_proclamation": "proclamations",
         "bulletin": "bulletins", "bulletins": "bulletins"}


def borne(d: str, fin: bool) -> str:
    """Date partielle → date complète comparable (YYYY-MM-DD)."""
    if not d:
        return "9999-12-31" if fin else "0000-01-01"
    if len(d) == 4:
        return d + ("-12-31" if fin else "-01-01")
    if len(d) == 7:
        return d + ("-31" if fin else "-01")
    return d


def episode_de(date: str) -> str | None:
    for e in EPISODES:
        if borne(e["debut"], False) <= date <= borne(e["fin"], True):
            return e["id"]
    return None


def main():
    conn = sqlite3.connect(ROOT / "data" / "rag" / "napoleon_clean.sqlite")
    lettre_de, _ = build_letter_index(conn)
    docs = defaultdict(Counter)          # épisode → genre → nb de documents
    hors_episode, non_dates = Counter(), Counter()
    vus = set()
    for cid, kind, date, fiable in conn.execute("SELECT id, source_kind, date_iso, date_reliable FROM chunks"):
        doc = lettre_de.get(cid, cid)
        if doc in vus:
            continue
        vus.add(doc)
        genre = GENRE.get(kind, "autres")
        if not date or fiable == 0:
            non_dates[kind] += 1
            continue
        ep = episode_de(borne(date[:10], False))
        if ep:
            docs[ep][genre] += 1
        else:
            hors_episode[date[:4]] += 1

    m = sqlite3.connect(ROOT / "data" / "rag" / "napoleon_memoirs.sqlite")
    oeuvres_ep = defaultdict(Counter)    # épisode → ouvrage → nb de passages (rattachement à la main)
    sections_ep = defaultdict(set)       # épisode → ouvrages dont la période le recouvre
    editeur = Counter()
    for title, n in m.execute("SELECT title, COUNT(*) FROM chunks GROUP BY title"):
        sec = SECTIONS.get((title or "").strip(), {})
        nom = sec.get("titre") or title
        if sec.get("editeur"):
            editeur[nom] += n
            continue
        if sec.get("episode"):
            oeuvres_ep[sec["episode"]][nom] += n
            continue
        if not sec.get("debut"):
            continue
        lo, hi = borne(sec["debut"], False), borne(sec["fin"], True)
        for e in EPISODES:
            if borne(e["debut"], False) <= hi and lo <= borne(e["fin"], True):
                sections_ep[e["id"]].add(nom)

    lignes = ["# Couverture des sources par épisode", "",
              "Produit par `scripts/audit_couverture.py` (voir `docs/STRATEGIE.md`). Documents de la Correspondance "
              "comptés une fois par document (une lettre en plusieurs passages compte pour un), datés de façon fiable. "
              "Œuvres : passages des ouvrages rattachés à l'épisode à la main ; « sections » : ouvrages qui couvrent la "
              "période mais ne sont pas encore rattachés passage par passage.", "",
              "| Épisode | Dates | Lettres | Ordres | Procl. | Bulletins | Autres | Œuvres rattachées | Sections des Œuvres |",
              "|---|---|---:|---:|---:|---:|---:|---|---|"]
    sans_lettre, sans_rien = [], []
    for e in EPISODES:
        c = docs[e["id"]]
        oe = ", ".join(f"{k} ({v})" for k, v in oeuvres_ep[e["id"]].items())
        se = ", ".join(sorted(sections_ep[e["id"]]))
        lignes.append(f"| {e['titre']} | {e['debut']} → {e['fin']} | {c['lettres']} | {c['ordres']} | "
                      f"{c['proclamations']} | {c['bulletins']} | {c['autres']} | {oe} | {se} |")
        if not c["lettres"]:
            (sans_rien if not (sum(c.values()) or oe or se) else sans_lettre).append(e["titre"])
    lignes += ["", "## Trous", "",
               f"**Épisodes sans aucune source ({len(sans_rien)})** : " + ("; ".join(sans_rien) or "aucun"), "",
               f"**Épisodes sans lettre, mais avec d'autres documents ou des Œuvres ({len(sans_lettre)})** : "
               + ("; ".join(sans_lettre) or "aucun"), "",
               "## Hors épisodes et non datés", "",
               "Documents datés hors de tout épisode, par année : "
               + (", ".join(f"{y} ({n})" for y, n in sorted(hors_episode.items())) or "aucun"), "",
               "Documents sans date fiable, par type : "
               + ", ".join(f"{k} ({n})" for k, n in non_dates.most_common()), "",
               "Textes d'éditeurs écartés des Œuvres : " + ", ".join(f"{k} ({n})" for k, n in editeur.items()), ""]
    out = ROOT / "docs" / "COUVERTURE.md"
    out.write_text("\n".join(lignes), encoding="utf-8")
    print(f"{out} : {len(EPISODES)} épisodes, {len(sans_rien)} sans source, {len(sans_lettre)} sans lettre")


if __name__ == "__main__":
    main()

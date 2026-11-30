"""Applique les corrections de dates sûres trouvées par scripts/check_header_dates.py (et, avec --llm,
celles tranchées par scripts/arbitrate_dates.py). Chaque changement est consigné dans
napoleon-corpus/metadata/date_fixes.csv ; tous les passages d'un même document sont corrigés ensemble.

    python scripts/apply_date_check.py [--dry-run] [--llm napoleon-corpus/metadata/date_arbitrage.csv]

Verdicts appliqués depuis date_check.csv :
  - « base fausse (en-tête confirmé par les voisines) » : date_iso ← date de l'en-tête, date fiable ;
  - « date lue, absente en base » (la base n'a que le mois ou l'année) : date_iso ← date de l'en-tête, si elle
    tombe dans le mois ou l'année de la base ;
  - « cohérente mais marquée non fiable » : date fiable.
"""
import argparse
import csv
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from napoleon_archivist import build_letter_index  # noqa: E402

DB = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
CHECK = ROOT / "napoleon-corpus" / "metadata" / "date_check.csv"
LOG = ROOT / "napoleon-corpus" / "metadata" / "date_fixes.csv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--llm", help="CSV d'arbitrage (id, date, fiable, confiance, raison)")
    args = ap.parse_args()

    conn = sqlite3.connect(DB)
    _, passages = build_letter_index(conn)
    changes = []   # (id du document, nouvelle date ou None, fiable, action)
    if args.llm:
        import datetime as dt

        def temoin(date, r):
            """La date du modèle correspond-elle à un témoin (base, en-tête, voisines à 45 jours) ?"""
            try:
                d = dt.date.fromisoformat(date)
            except ValueError:
                return False
            for t, marge in ((r["date_base"], 3), (r["gregorienne"], 3), (r["republicaine"], 3),
                             (r["date_voisines"], 45)):
                try:
                    if t and len(t) == 10 and abs((dt.date.fromisoformat(t) - d).days) <= marge:
                        return True
                except ValueError:
                    pass
            return False

        for r in csv.DictReader(open(args.llm, encoding="utf-8")):
            ids = [int(r["id"])] + [int(i) for i in (r.get("autres_ids") or "").split()]
            if r["fiable"] == "0":
                changes += [(i, None, 0, "arbitrage_modele_non_fiable") for i in ids]
            elif r["confiance"] == "haute" and len(r["date"]) == 10 and temoin(r["date"], r):
                changes += [(i, r["date"], 1, "arbitrage_modele") for i in ids]
    else:
        for r in csv.DictReader(open(CHECK, encoding="utf-8")):
            v = r["verdict"]
            if v.startswith("base fausse"):
                changes.append((int(r["id"]), r["date_tete"], 1, "entete_confirme_voisines"))
            elif v == "date lue, absente en base" and r["date_tete"].startswith(r["date_base"]):
                changes.append((int(r["id"]), r["date_tete"], 1, "entete_jour_precise"))
            elif v == "cohérente mais marquée non fiable":
                changes.append((int(r["id"]), None, 1, "entete_reactive"))

    log, n = [], 0
    for doc, date, fiable, action in changes:
        for cid in passages.get(doc, [doc]):
            key, avant, fiable_avant = conn.execute(
                "SELECT chunk_key, date_iso, date_reliable FROM chunks WHERE id=?", (cid,)).fetchone()
            apres = date or avant
            if apres == avant and fiable == fiable_avant:
                continue
            log.append({"id": cid, "chunk_key": key, "date_avant": avant, "date_apres": apres, "action": action})
            if not args.dry_run:
                conn.execute("UPDATE chunks SET date_iso=?, date_year=?, date_reliable=? WHERE id=?",
                             (apres, int(apres[:4]) if apres else None, fiable, cid))
            n += 1
    if not args.dry_run:
        conn.commit()
        with LOG.open("a", encoding="utf-8", newline="") as f:
            csv.DictWriter(f, fieldnames=["id", "chunk_key", "date_avant", "date_apres", "action"]).writerows(log)
    print(f"{len(changes)} documents, {n} passages {'à modifier' if args.dry_run else 'modifiés'}")
    for a in sorted({c[3] for c in changes}):
        print(f"  {a} : {sum(1 for c in changes if c[3] == a)} documents")


if __name__ == "__main__":
    main()

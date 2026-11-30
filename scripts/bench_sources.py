"""Banc de test des sources (docs/STRATEGIE.md, étape 3).

Pose chaque question de docs/evaluations/banc_sources.json à l'archiviste (premier tour, conversation neuve,
sans le narrateur) et mesure ce qu'il sert :
  - période : toutes les lettres servies, et les passages des Œuvres datés, tombent dans la période attendue ;
  - sujet : au moins une source attendue est présente (titre de lettre, ouvrage), quand la question en fixe ;
  - pas de source : rien n'est servi quand aucune source ne doit exister.
Écrit docs/evaluations/banc_sources_resultats.md (et le détail en JSON à côté).

    python scripts/bench_sources.py [--only id1,id2]

Coût : un tour d'archiviste par question (gpt-4.1-mini par défaut : AGENT_MODEL).
"""
import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
import napoleon_api as api                                   # noqa: E402  (charge les bases, sans lancer le serveur)
from napoleon_archivist import Archivist, passage_oeuvres, section_oeuvres     # noqa: E402

BANC = ROOT / "docs" / "evaluations" / "banc_sources.json"
OUT_MD = ROOT / "docs" / "evaluations" / "banc_sources_resultats.md"
OUT_JSON = ROOT / "docs" / "evaluations" / "banc_sources_resultats.json"


def borne(d: str, fin: bool) -> str:
    return d + ("-12-31" if fin else "-01-01") if len(d) == 4 else d + ("-31" if fin else "-01") if len(d) == 7 else d


def dans(date: str, periode) -> bool:
    lo, hi = periode
    return borne(date, False) <= hi and lo <= borne(date, True)


def chevauche(periode: str, per) -> bool:
    """Une section des Œuvres (« 1798-05 → 1799-10 ») recouvre-t-elle la période attendue ?"""
    bornes = [x.strip() for x in periode.split("→")]
    return borne(bornes[0], False) <= per[1] and per[0] <= borne(bornes[-1], True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    args = ap.parse_args()
    questions = json.loads(BANC.read_text(encoding="utf-8"))["questions"]
    if args.only:
        garde = set(args.only.split(","))
        questions = [q for q in questions if q["id"] in garde]
    arch = api.archivist
    resultats = []
    for q in questions:
        state = Archivist.new_state()
        t0 = time.time()
        try:
            dec = arch.decide(state, q["question"])
        except Exception as e:   # une question en erreur est notée en échec, le banc continue
            resultats.append({"id": q["id"], "question": q["question"], "erreur": str(e), "ok": False})
            continue
        lettres = dec.get("lettres") or []
        if dec.get("lettre_amorce"):
            lettres = lettres + [dec["lettre_amorce"]]
        meta = arch._meta(lettres) if lettres else {}
        srcs = [{"type": "lettre", "id": l, "date": meta[l][1] or "", "titre": (meta[l][2] or "")[:70]}
                for l in lettres if l in meta]
        for mid in dec.get("memoires") or []:
            row = arch.m_conn.execute("SELECT title FROM chunks WHERE id=?", (mid,)).fetchone()
            if row:
                sec = passage_oeuvres(mid, row[0]) or section_oeuvres(row[0])
                srcs.append({"type": "oeuvres", "id": mid, "titre": sec["ouvrage"],
                             "periode": sec.get("periode", "")})
        r = {"id": q["id"], "question": q["question"], "decision": dec.get("type"),
             "episode": (state.get("plan") or {}).get("sujet"), "sources": srcs,
             "secondes": round(time.time() - t0, 1)}
        if q.get("attendu") == "aucune":
            r["pas_de_source_ok"] = not srcs
            r["ok"] = r["pas_de_source_ok"]
        else:
            per = [borne(q["periode"][0], False), borne(q["periode"][1], True)]
            hors = [s for s in srcs if s["type"] == "lettre" and s["date"] and not dans(s["date"], per)]
            hors += [s for s in srcs if s["type"] == "oeuvres" and s["periode"]
                     and not chevauche(s["periode"], per)]
            r["sources_ok"] = bool(srcs)
            r["periode_ok"] = bool(srcs) and not hors
            r["hors_periode"] = hors
            attendus = []
            if q.get("titres"):
                attendus.append(any(any(t.lower() in s["titre"].lower() for t in q["titres"])
                                    for s in srcs if s["type"] == "lettre"))
            if q.get("ouvrages"):
                attendus.append(any(s["titre"] in q["ouvrages"] for s in srcs if s["type"] == "oeuvres"))
            r["sujet_ok"] = all(attendus) if attendus else None
            r["ok"] = r["periode_ok"] and r["sujet_ok"] is not False
        resultats.append(r)
        print(f"{'OK ' if r['ok'] else 'NON'} {q['id']:<14} {len(srcs)} sources  {r.get('episode') or ''}")

    n_ok = sum(r["ok"] for r in resultats)
    avec = [r for r in resultats if "periode_ok" in r]
    md = ["# Banc de test des sources : résultats", "",
          f"{time.strftime('%Y-%m-%d %H:%M')} — archiviste : {arch.model}. Produit par `scripts/bench_sources.py`.", "",
          f"**Score : {n_ok}/{len(resultats)}** — période {sum(r['periode_ok'] for r in avec)}/{len(avec)}, "
          f"sujet {sum(1 for r in avec if r['sujet_ok'])}/{sum(1 for r in avec if r['sujet_ok'] is not None)}, "
          f"pas de source {sum(1 for r in resultats if r.get('pas_de_source_ok'))}/"
          f"{sum(1 for r in resultats if 'pas_de_source_ok' in r)}.", "",
          "| | Question | Épisode | Sources servies | Problème |", "|---|---|---|---|---|"]
    for r in resultats:
        srcs = "<br>".join(f"{s.get('date') or s.get('periode') or ''} {s['titre'][:45]}" for s in r.get("sources", []))
        probleme = r.get("erreur") or ("; ".join(
            ([f"hors période : {len(r['hors_periode'])}"] if r.get("hors_periode") else [])
            + (["aucune source"] if r.get("sources_ok") is False else [])
            + (["source attendue absente"] if r.get("sujet_ok") is False else [])
            + (["sources servies alors qu'il n'y en a pas"] if r.get("pas_de_source_ok") is False else [])))
        md.append(f"| {'✅' if r['ok'] else '❌'} | {r['question']} | {r.get('episode') or '—'} | {srcs or '—'} | {probleme} |")
    OUT_MD.write_text("\n".join(md) + "\n", encoding="utf-8")
    OUT_JSON.write_text(json.dumps(resultats, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Score : {n_ok}/{len(resultats)}")


if __name__ == "__main__":
    main()

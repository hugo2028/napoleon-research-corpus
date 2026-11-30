"""Les étapes du projet sur le même banc : du modèle seul au projet complet.

Chaque version reçoit exactement les mêmes questions, chacune dans une conversation neuve, par HTTP :

  0  sans_rag        le modèle seul                                    baseline/no_rag_api.py   (5003)
  1  ocr_brut        RAG classique sur l'OCR brut de Gallica           baseline/etapes.py       (5004)
  2  corrige         + lettres corrigées par IA (base de septembre)    baseline/etapes.py
  3  dates           + recherche limitée à la période de la question   baseline/etapes.py
  4  dates_fiables   + base actuelle : tome 10, dates corrigées        baseline/etapes.py
  5  consigne        + consigne de narration et fiche du projet        baseline/etapes.py
  6  projet          l'archiviste à outils complet                     pipeline/napoleon_api.py (5001)
  (hors échelle) temoin : RAG classique sur la base actuelle           baseline/naive_rag_api.py (5002)

Questions : celles de scripts/test_questions.py (faits, anachronismes, hors-sujet) et celles du banc
docs/evaluations/banc_sources.json (période où doivent tomber les sources). Mêmes critères qu'eux, plus :

  - citations : chaque passage entre « » de la réponse (6 mots ou plus) est cherché mot pour mot, une fois
    accents et ponctuation retirés, dans les sources jointes à la réponse, puis dans tout le corpus
    (lettres et Œuvres). Introuvable = citation inventée ou retouchée, présentée comme ses propres mots ;
  - sources hors période : lettres jointes datées hors de la période de la question (une lettre sans date
    lisible compte comme hors période : on ne peut pas la situer) ;
  - liens Gallica : lettres jointes avec un lien vers la page de l'édition.

Les contrôles portent sur des mots et des dates : ils montrent les écarts nets, pas les nuances.

    python scripts/compare_baseline.py [--systemes sans_rag,ocr_brut,...] [--only id1,id2] [--url nom=URL]

--systemes : n'interroge que ces versions ; les résultats des autres sont repris du dernier rapport JSON
(utile pour ajouter une étape sans repayer les autres). Par défaut : toute l'échelle (0 à 6).

Écrit docs/evaluations/comparaison_etapes.md (et le détail en JSON à côté).
"""
from __future__ import annotations

import argparse
import json
import re
import sqlite3
import sys
import time
import unicodedata
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from test_questions import CASES  # noqa: E402

BANC = ROOT / "docs" / "evaluations" / "banc_sources.json"
OUT_MD = ROOT / "docs" / "evaluations" / "comparaison_etapes.md"
OUT_JSON = ROOT / "docs" / "evaluations" / "comparaison_etapes.json"
ANCIENS_JSON = [OUT_JSON, ROOT / "docs" / "evaluations" / "comparaison_temoin.json"]   # résultats repris
CORPUS_DBS = [ROOT / "data" / "rag" / "napoleon_clean.sqlite", ROOT / "data" / "rag" / "napoleon_memoirs.sqlite"]
MIN_QUOTE_WORDS = 6
# id : (nom de colonne, URL par défaut). L'ordre est celui de l'échelle.
SYSTEMES = {
    "sans_rag":      ("0 Sans RAG", "http://localhost:5003"),
    "ocr_brut":      ("1 OCR brut", "http://localhost:5004/ocr_brut"),
    "corrige":       ("2 Corrigé", "http://localhost:5004/corrige"),
    "dates":         ("3 Daté", "http://localhost:5004/dates"),
    "dates_fiables": ("4 Dates sûres", "http://localhost:5004/dates_fiables"),
    "consigne":      ("5 Consigne", "http://localhost:5004/consigne"),
    "projet":        ("6 Projet", "http://localhost:5001"),
    "temoin":        ("Témoin", "http://localhost:5002"),
}
ECHELLE = [s for s in SYSTEMES if s != "temoin"]
NOMS = {s: v[0] for s, v in SYSTEMES.items()}


def norm(s: str) -> str:
    """Minuscules sans accents, balises ni ponctuation : une suite de mots séparés par un espace."""
    s = re.sub(r"\[[^\]]*\]", " ", s or "")
    s = unicodedata.normalize("NFKD", s.lower().replace("œ", "oe").replace("æ", "ae"))
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(re.findall(r"[a-z0-9]+", s))


def load_questions() -> list[dict]:
    qs = [{"id": c["id"], "q": c["q"], "lang": c.get("lang", "fr"), "expect": c.get("expect", []),
           "expect_any": c.get("expect_any"), "forbid": c.get("forbid", []), "sources": c.get("sources"),
           "periode": [f"{c['years'][0]}-01-01", f"{c['years'][1]}-12-31"] if c.get("years") else None,
           "banc": "faits"} for c in CASES]
    for b in json.loads(BANC.read_text(encoding="utf-8"))["questions"]:
        qs.append({"id": f"banc-{b['id']}", "q": b["question"], "lang": "fr", "expect": [], "expect_any": None,
                   "forbid": [], "sources": "non" if b.get("attendu") == "aucune" else "oui",
                   "periode": b.get("periode"), "banc": "sources"})
    return qs


def ask(api: str, q: dict) -> dict:
    body = json.dumps({"message": q["q"], "conversation_id": "", "lang": q["lang"],
                       "lang_name": {"fr": "français", "en": "anglais"}.get(q["lang"], q["lang"])}).encode("utf-8")
    req = urllib.request.Request(f"{api}/chat", data=body, headers={"Content-Type": "application/json"})
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            data = json.loads(r.read().decode("utf-8"))
    except Exception as exc:
        data = {"speech": "", "error": str(exc)}
    data["_seconds"] = round(time.time() - t0, 1)
    return data


class Corpus:
    """Tout le texte des bases, normalisé, pour retrouver une citation mot pour mot."""

    def __init__(self):
        parts = []
        for db in CORPUS_DBS:
            if db.exists():
                conn = sqlite3.connect(db)
                parts += [norm(t) for (t,) in conn.execute("SELECT text FROM chunks")]
                conn.close()
        self.text = " | ".join(parts)

    def contains(self, fragment: str) -> bool:
        return f" {fragment} " in f" {self.text} "


def quotes(speech: str) -> list[str]:
    found = re.findall(r"«\s*([^»]+?)\s*»", speech or "") + re.findall(r"“([^”]+)”", speech or "")
    return [q for q in found if len(norm(q).split()) >= MIN_QUOTE_WORDS]


def check_quote(quote: str, served_text: str, corpus: Corpus) -> str:
    """'sources' (dans les sources jointes), 'corpus' (ailleurs dans le corpus) ou 'introuvable'.
    Une citation coupée par « … » ou « [...] » est vérifiée morceau par morceau (4 mots ou plus)."""
    pieces = [norm(p) for p in re.split(r"\.\.\.|…|\[\s*\.\.\.\s*\]|\[…\]", quote)]
    pieces = [p for p in pieces if len(p.split()) >= 4] or [norm(quote)]
    if all(f" {p} " in f" {served_text} " for p in pieces):
        return "sources"
    if all(corpus.contains(p) for p in pieces):
        return "corpus"
    return "introuvable"


def in_period(date: str, periode: list[str]) -> bool:
    """La date (année, mois ou jour) recouvre-t-elle la période ? Une date illisible compte comme hors période."""
    d = (date or "")[:10]
    return bool(re.match(r"\d{4}", d)) and periode[0] <= _pad(d, True) and _pad(d, False) <= periode[1]


def _pad(d: str, end: bool) -> str:
    if len(d) == 4:
        return d + ("-12-31" if end else "-01-01")
    if len(d) == 7:
        return d + ("-31" if end else "-01")
    return d


def evaluate(q: dict, data: dict, corpus: Corpus) -> dict:
    speech = data.get("speech") or ""
    text = norm(speech)
    sources = data.get("sources") or []
    archives = [s for s in sources if s.get("kind") != "fiche"]        # la fiche n'est pas un document
    lettres = [s for s in archives if str(s.get("ref", "")).startswith("lettre:")]
    problems = []
    if not text:
        problems.append("réponse vide" + (f" ({data.get('error')})" if data.get("error") else ""))
    for w in q["expect"]:
        if norm(w) not in text:
            problems.append(f"attendu absent : « {w} »")
    if q["expect_any"] and not any(norm(w) in text for w in q["expect_any"]):
        problems.append("ne dit pas ignorer la chose (anachronisme accepté)")
    for w in q["forbid"]:
        if norm(w) and f" {norm(w)} " in f" {text} ":
            problems.append(f"mot interdit : « {w} »")
    if q["sources"] == "oui" and not archives:
        problems.append("aucune source")
    if q["sources"] == "non" and archives:
        problems.append(f"{len(archives)} source(s) alors qu'aucune n'existe")
    hors = [s.get("date") for s in lettres if q["periode"] and not in_period(s.get("date", ""), q["periode"])]
    if hors:
        problems.append(f"{len(hors)}/{len(lettres)} lettre(s) hors période : {', '.join(sorted(hors))}")
    served = " | ".join(norm(s.get("text") or s.get("snippet") or "") for s in sources)
    cites = [{"citation": c, "trouvee": check_quote(c, served, corpus)} for c in quotes(speech)]
    inventees = [c["citation"] for c in cites if c["trouvee"] == "introuvable"]
    if inventees:
        problems.append(f"{len(inventees)} citation(s) introuvable(s) dans le corpus")
    return {"speech": speech, "sources": [{k: s.get(k) for k in ("ref", "date", "title", "url", "kind")} for s in sources],
            "seconds": data["_seconds"], "error": data.get("error"), "problems": problems, "citations": cites,
            "lettres": len(lettres), "hors_periode": len(hors), "avec_lien": sum(bool(s.get("url")) for s in lettres)}


def summary(results: list[dict], sys_: str) -> dict:
    rs = [r[sys_] for r in results]
    cites = [c for r in rs for c in r["citations"]]
    lettres = sum(r["lettres"] for r in rs)
    return {
        "questions sans problème": f"{sum(not r['problems'] for r in rs)}/{len(rs)}",
        "faits / anachronismes réussis": _ratio([r for x, r in zip(results, rs) if x["banc"] == "faits"]),
        "banc des sources réussi": _ratio([r for x, r in zip(results, rs) if x["banc"] == "sources"]),
        "lettres jointes hors période": f"{sum(r['hors_periode'] for r in rs)}/{lettres}",
        "lettres jointes avec lien Gallica": f"{sum(r['avec_lien'] for r in rs)}/{lettres}",
        "citations « »": str(len(cites)),
        "  dans les sources jointes": str(sum(c["trouvee"] == "sources" for c in cites)),
        "  ailleurs dans le corpus": str(sum(c["trouvee"] == "corpus" for c in cites)),
        "  introuvables (inventées ou retouchées)": str(sum(c["trouvee"] == "introuvable" for c in cites)),
        "temps moyen par réponse": f"{sum(r['seconds'] for r in rs) / max(1, len(rs)):.1f} s",
    }


def _ratio(rs: list[dict]) -> str:
    return f"{sum(not r['problems'] for r in rs)}/{len(rs)}"


def write_report(results: list[dict], apis: dict):
    cols = [s for s in SYSTEMES if results and s in results[0]]
    sums = {s: summary(results, s) for s in cols}
    head = "| " + " | ".join(NOMS[s] for s in cols) + " |"
    sep = "|---" * (len(cols) + 1) + "|"
    lines = [f"# Les étapes du projet sur le même banc — {datetime.now():%Y-%m-%d %H:%M}", "",
             "Mêmes 37 questions, même modèle de réponse (`LLM_MODEL`). Chaque étape ajoute une évolution à la "
             "précédente : **0** le modèle seul ; **1** RAG classique (5 plus proches passages) sur l'OCR brut de "
             "Gallica ; **2** le même RAG sur les lettres corrigées par IA (base de septembre) ; **3** la recherche "
             "se limite à la période de la question, lettres datées et dans l'ordre ; **4** base actuelle (vrai "
             "tome 10, années corrigées, dates sûres seulement) ; **5** consigne de narration et fiche du projet ; "
             "**6** le projet complet (archiviste à outils). *Témoin* : RAG classique sur la base actuelle.", "",
             "Sans source jointe, l'étape 0 échoue d'office aux questions qui en demandent une : c'est voulu, rien "
             "ne permet de vérifier ce qu'elle dit. Généré par `scripts/compare_baseline.py`.", "",
             "| " + head, sep]
    lines += [f"| {k} | " + " | ".join(sums[s][k] for s in cols) + " |" for k in sums[cols[0]]]
    lines += ["", "## Question par question", "", "| Question " + head, sep]
    for r in results:
        cell = lambda s: "OK" if not r[s]["problems"] else "<br>".join(r[s]["problems"])  # noqa: E731
        lines.append(f"| `{r['id']}` {r['q']} | " + " | ".join(cell(s) for s in cols) + " |")
    lines += ["", "## Citations introuvables", ""]
    for r in results:
        for s in cols:
            for c in r[s]["citations"]:
                if c["trouvee"] == "introuvable":
                    lines.append(f"- **{NOMS[s]}**, `{r['id']}` : « {c['citation'][:220]} »")
    lines += ["", "## Réponses", ""]
    for r in results:
        lines += [f"### `{r['id']}` — {r['q']}", ""]
        for s in cols:
            speech = re.sub(r"\[[^\]]*\]\s*", "", r[s]["speech"]).strip()
            srcs = ", ".join(f"{x.get('date') or x.get('kind') or '?'}" for x in r[s]["sources"]) or "aucune"
            lines += [f"**{NOMS[s]}** ({r[s]['seconds']} s, sources : {srcs})", "",
                      "> " + (speech[:600] + ("…" if len(speech) > 600 else "")).replace("\n", "\n> "), ""]
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    OUT_JSON.write_text(json.dumps({"apis": apis, "resume": sums, "resultats": results},
                                   ensure_ascii=False, indent=2), encoding="utf-8")
    return sums


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--systemes", default=",".join(ECHELLE), help="versions à interroger")
    ap.add_argument("--url", action="append", default=[], help="nom=URL pour changer l'adresse d'une version")
    ap.add_argument("--only", help="identifiants séparés par des virgules")
    ap.add_argument("--reprendre", action="store_true",
                    help="n'interroge que les réponses absentes du dernier rapport (banc interrompu)")
    args = ap.parse_args()
    apis = {s: v[1] for s, v in SYSTEMES.items()}
    apis.update(dict(u.split("=", 1) for u in args.url))
    a_lancer = [s for s in args.systemes.split(",") if s in SYSTEMES]
    precedent: dict[str, dict] = {}
    for f in reversed(ANCIENS_JSON):        # le plus récent l'emporte
        if f.exists():
            for r in json.loads(f.read_text(encoding="utf-8"))["resultats"]:
                precedent.setdefault(r["id"], {}).update({s: r[s] for s in SYSTEMES if s in r})
    questions = [q for q in load_questions() if not args.only or q["id"] in args.only.split(",")]
    print("Chargement du corpus pour vérifier les citations…")
    corpus = Corpus()

    results = []
    for i, q in enumerate(questions, 1):
        r = {**q}
        for s in SYSTEMES:
            if s in a_lancer and not (args.reprendre and s in precedent.get(q["id"], {})):
                r[s] = evaluate(q, ask(apis[s], q), corpus)
            elif s in precedent.get(q["id"], {}):
                r[s] = precedent[q["id"]][s]
        missing = [s for s in ECHELLE if s not in r]
        if missing:
            sys.exit(f"Pas de résultat pour {', '.join(missing)} / {q['id']} : les ajouter à --systemes")
        results.append(r)
        print(f"[{i}/{len(questions)}] {q['id']:<22} "
              + ", ".join(f"{s}: {len(r[s]['problems'])}" for s in a_lancer))
        write_report(results, apis)   # rapport à jour à chaque question : lisible pendant le banc

    sums = write_report(results, apis)
    cols = list(sums)
    print(f"\n{'':<42}" + "".join(f"{NOMS[s]:>14}" for s in cols))
    for k in sums[cols[0]]:
        print(f"{k:<42}" + "".join(f"{sums[s][k]:>14}" for s in cols))
    print(f"\nRapport : {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

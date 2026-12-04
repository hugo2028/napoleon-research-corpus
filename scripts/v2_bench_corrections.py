"""Banc gratuit des corrections d'OCR déjà payées (docs/V2_BASE_FINALE.md, étape b) : aucune requête.

Relit les corrections proposées par les modèles sur les essais « par sujet » (Austerlitz, campagne de 1805) et les
range par nature, pour repérer ce qu'un garde-fou par script doit arrêter avant application :
  - espaces ou césure seulement (« faitesle » → « faites-le ») ;
  - ponctuation seulement ;
  - accents seulement (« Sezanne » → « Sézanne » : modernisation possible d'un nom) ;
  - chiffres lus (confusions d'OCR i/l/o/a/h → 1/1/0/2/4 : « i8o5 » → « 1805 ») ;
  - **nombre changé de valeur** (« 3 ou 400 » → « 300 ou 400 ») : interdit par la consigne ;
  - mot remplacé par un mot assez différent (rapport de ressemblance < 0,6) : faute lourde ou réécriture, à relire ;
  - suppression ou ajout de texte ;
  - autre petite correction de lettres (le cas normal).
Compare aussi la date donnée par le modèle à la date v2 par règles.

Écrit docs/evaluations/v2_bench_corrections.md (et le JSON à côté).

    python scripts/v2_bench_corrections.py
"""
import difflib
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ESSAIS = ROOT / "data" / "v2" / "essais"
STRUCT = ROOT / "data" / "v2" / "documents_struct.jsonl"
OUT_MD = ROOT / "docs" / "evaluations" / "v2_bench_corrections.md"
OUT_JSON = ROOT / "docs" / "evaluations" / "v2_bench_corrections.json"
ESSAIS_LUS = ["sujet_campagne1805_gpt-6.1-terra_low", "sujet_austerlitz_gpt-6.1-terra_low",
              "sujet_austerlitz_gpt-6-luna_low"]
OCR_CHIFFRES = str.maketrans({"i": "1", "l": "1", "I": "1", "o": "0", "O": "0", "a": "2", "h": "4", "S": "5",
                              "g": "9", "B": "8", "z": "2", "f": "4", "t": "1"})


def sans_accents(s):
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def nature(av, ap):
    if not ap.strip():
        return "suppression"
    if not av.strip():
        return "ajout"
    if re.sub(r"[\s\-]", "", av) == re.sub(r"[\s\-]", "", ap):
        return "espaces ou césure"
    if re.sub(r"[^\w]", "", av) == re.sub(r"[^\w]", "", ap):
        return "ponctuation"
    if sans_accents(av) == sans_accents(ap) and av != ap:
        return "accents seulement"
    na, nb = re.findall(r"\d+", av.translate(OCR_CHIFFRES)), re.findall(r"\d+", ap)
    if re.search(r"\d", ap):
        if "".join(na) == "".join(nb):
            return "chiffres lus (OCR)"
        if re.search(r"\d", av) and re.sub(r"\D", "", av) and re.sub(r"\D", "", av) != re.sub(r"\D", "", ap) \
                and len(re.sub(r"\D", "", av)) >= len(re.sub(r"\D", "", ap)) - 1 \
                and not re.search(r"[a-zA-Z]", re.sub(r"\d", "", av.translate(OCR_CHIFFRES))):
            return "nombre changé de valeur"
    if difflib.SequenceMatcher(None, av.lower(), ap.lower()).ratio() < 0.6:
        return "mot remplacé (ressemblance < 0,6)"
    return "petite correction de lettres"


def main():
    regles = {}
    for l in STRUCT.open(encoding="utf-8"):
        d = json.loads(l)
        regles[d["id"]] = d.get("date")
    res = {}
    for nom in ESSAIS_LUS:
        f = ESSAIS / f"{nom}.json"
        if not f.exists():
            continue
        brut = json.loads(f.read_text(encoding="utf-8"))
        c, ex, dates, invalides = Counter(), {}, Counter(), 0
        for cle, contenu in brut.items():
            try:
                r = json.loads(contenu) if isinstance(contenu, str) else contenu
            except json.JSONDecodeError:
                invalides += 1
                continue
            for k in r.get("corrections") or []:
                n = nature(k.get("avant") or "", k.get("apres") or "")
                c[n] += 1
                ex.setdefault(n, []).append(f"{cle} : « {k.get('avant')} » → « {k.get('apres')} »")
            if "#" not in cle or cle.endswith("#1"):
                did = cle.split("#")[0]
                m, rg = r.get("date"), regles.get(did)
                if not m or not rg:
                    dates["une des deux absente"] += 1
                elif m == rg:
                    dates["identiques"] += 1
                elif m[:7] == rg[:7]:
                    dates["même mois, jour différent"] += 1
                else:
                    dates["différentes"] += 1
                    ex.setdefault("_dates", []).append(f"{did} : modèle {m}, règles {rg}")
        res[nom] = {"requetes": len(brut), "json_invalides": invalides, "corrections": sum(c.values()),
                    "natures": c.most_common(), "dates": dates.most_common(),
                    "exemples": {k: v[:6] for k, v in ex.items()}}
    OUT_JSON.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    L = ["# Banc des corrections d'OCR déjà payées (gratuit)", "",
         "Produit par `scripts/v2_bench_corrections.py`. Classement automatique par règles : une indication pour "
         "régler les garde-fous, pas une note de qualité (la qualité se mesure sur l'étalon).", ""]
    for nom, r in res.items():
        L += [f"## {nom}", "", f"{r['requetes']} requêtes, {r['corrections']} corrections, JSON invalides : "
              f"{r['json_invalides']}.", "", "| Nature | Corrections | Part |", "|---|---|---|"]
        L += [f"| {k} | {n} | {n / max(r['corrections'], 1):.1%} |" for k, n in r["natures"]]
        L += ["", "Date du modèle contre date v2 par règles : " + ", ".join(f"{k} {n}" for k, n in r["dates"]) + ".", ""]
        for k in ("nombre changé de valeur", "mot remplacé (ressemblance < 0,6)", "accents seulement", "suppression",
                  "_dates"):
            if r["exemples"].get(k):
                L.append(f"- *{'dates différentes' if k == '_dates' else k}* : " + " ; ".join(r["exemples"][k][:4]))
        L.append("")
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()

"""Un sujet de bout en bout, à échelle réduite (docs/EXEMPLES_AUSTERLITZ.md) : les pièces de la v2 d'une période
(Austerlitz, 25 novembre-8 décembre 1805), corrigées par deux modèles, puis lues pour le graphe par deux méthodes,
sur le texte brut et sur le texte corrigé.

Rien n'est appelé : la page reprend les essais déjà faits (data/v2/essais/sujet_<nom>_*, graphe/donnees/lectures_*).
Il n'y a pas d'étalon pour ces pièces : les chiffres comparent les méthodes entre elles (part des mentions
identifiées, doublons, liens, citations rejetées, coût) ; la justesse se juge sur les exemples.

    python scripts/v2_exemple_sujet.py
"""
from __future__ import annotations

import collections
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from v2_corrections import fusion  # noqa: E402

ESSAIS = ROOT / "data" / "v2" / "essais"
GDON = ROOT / "graphe" / "donnees"
SORTIE = ROOT / "docs" / "EXEMPLES_AUSTERLITZ.md"
CORRECTIONS = [("gpt-6.1-terra", "sujet_austerlitz_gpt-6.1-terra_low"), ("gpt-6-luna", "sujet_austerlitz_gpt-6-luna_low")]
LECTURES = [
    ("Texte brut (OCR)", "lecture simple gpt-6-luna", "lectures_simple_austerlitz_gpt-6-luna_low.jsonl"),
    ("Texte brut (OCR)", "lecteur outillé gpt-4.1-mini", "lectures_outille_austerlitz_gpt-4.1-mini.jsonl"),
    ("Corrigé par gpt-6-luna", "lecture simple gpt-6-luna", "lectures_simple_austerlitz_corrige_luna_gpt-6-luna_low.jsonl"),
    ("Corrigé par gpt-6.1-terra", "lecture simple gpt-6-luna", "lectures_simple_austerlitz_corrige_terra_gpt-6-luna_low.jsonl"),
    ("Corrigé par gpt-6.1-terra", "lecteur outillé gpt-4.1-mini",
     "lectures_outille_austerlitz_corrige_terra_gpt-4.1-mini.jsonl"),
]
ARTICLES = re.compile(r"^(?:le |la |les |l'|l’|du |des |de |d'|au |aux |general |marechal |prince |citoyen |m\. )+")


def plier(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower()).encode("ascii", "ignore").decode()
    return ARTICLES.sub("", s.replace("’", "'").strip(" .,;:")).strip()


def identifiee(e: str) -> bool:
    return bool(e) and e not in ("NIL", "A_CHERCHER")


def mesures(lignes: list[dict]) -> dict:
    M = [m for l in lignes for m in l.get("mentions") or []]
    ids = [m for m in M if identifiee(m.get("entite"))]
    # nœuds du graphe réuni : une entité identifiée = un nœud ; sinon une forme = un nœud
    noeuds = {m["entite"] if identifiee(m.get("entite")) else "?" + plier(m.get("nom_nil") or m.get("forme")) for m in M}
    non_id = sorted({n[1:] for n in noeuds if n.startswith("?") and n[1:]})
    # doublons probables : une forme non identifiée contenue dans une autre (« austerlitz » / « bataille d'austerlitz »)
    doublons = sum(1 for a in non_id if any(a != b and len(a) >= 5 and a in b for b in non_id))
    return {"pieces": len(lignes), "mentions": len(M), "identifiees": len(ids),
            "par_script": sum("Wikidata par script" in (m.get("indice") or "") for m in M),
            "noeuds": len(noeuds), "doublons": doublons, "liens": sum(len(l.get("liens") or []) for l in lignes),
            "rejetes": sum(len(l.get("liens_rejetes") or []) for l in lignes),
            "cout": sum(l.get("cout") or 0 for l in lignes)}


def main() -> None:
    md = ["# Un sujet de bout en bout : Austerlitz (25 novembre-8 décembre 1805)\n",
          "*Page produite par `scripts/v2_exemple_sujet.py` (aucun appel payant). Les 31 pièces de la Correspondance v2 "
          "de la période (lettres, proclamations, 30ᵉ bulletin entier, décrets), corrigées par deux modèles (méthode par "
          "corrections : le modèle liste, un script applique), puis lues pour le graphe par la lecture simple et par le "
          "lecteur outillé, sur le texte brut et sur le texte corrigé. Pas d'étalon pour ces pièces : les chiffres "
          "comparent les méthodes ; la justesse se juge sur les exemples, et sur la page interactive "
          "`web/graphe_lectures.html` (jeu « Austerlitz »).*\n"]
    # 1. Correction
    corr = {}
    for nom, f in CORRECTIONS:
        p = ESSAIS / f"{f}.json"
        if p.exists():
            corr[nom] = json.loads(p.read_text(encoding="utf-8"))
    dep = json.loads((ESSAIS / "depenses.json").read_text(encoding="utf-8"))
    md.append("## 1. Correction de l'OCR\n")
    md.append("| Modèle | Corrections | Coût (31 pièces, 11 609 mots) | Corpus entier (estimation) |\n|---|---|---|---|")
    ids = sorted({k.split("#")[0] for r in corr.values() for k in r})
    listes = {n: {i: (fusion(r, i) or {}).get("corrections") or [] for i in ids} for n, r in corr.items()}
    for nom, f in CORRECTIONS:
        if nom in corr:
            c = dep.get(f, {}).get("cout", 0)
            md.append(f"| {nom} | {sum(len(v) for v in listes[nom].values())} | {c:.3f} $ | ≈ {c * 6.38e6 / 11609 / 2:.0f} $ "
                      f"en API Batch |")
    md.append("\nPièce par pièce, ce que chaque modèle a corrigé (même faute sur la même ligne quand les deux l'ont vue) :\n")
    noms = [n for n, _ in CORRECTIONS if n in corr]
    for i in ids:
        par = collections.OrderedDict()
        for n in noms:
            for c in listes[n][i]:
                par.setdefault(c.get("avant", ""), {})[n] = c.get("apres", "")
        if not par:
            continue
        md.append(f"<details><summary><code>{i}</code> : {' · '.join(f'{n} {len(listes[n][i])}' for n in noms)}</summary>\n")
        md.append("| OCR | " + " | ".join(noms) + " |\n|---|" + "---|" * len(noms))
        for av, d in par.items():
            md.append(f"| `{av.replace('|', '/')}` | " + " | ".join(f"`{d[n]}`" if n in d else "—" for n in noms) + " |")
        md.append("\n</details>\n")
    # 2. Graphe
    md.append("## 2. Graphe : lecture des 31 pièces\n")
    md.append("| Texte lu | Lecture | Mentions | Identifiées | dont Wikidata par script | Nœuds | Doublons probables "
              "| Liens | Citations rejetées | Coût |\n|---|---|---|---|---|---|---|---|---|---|")
    for texte, lecture, f in LECTURES:
        p = GDON / f
        if not p.exists():
            continue
        m = mesures([json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()])
        md.append(f"| {texte} | {lecture} | {m['mentions']} | {m['identifiees']} ({m['identifiees'] / max(m['mentions'], 1):.0%}) "
                  f"| {m['par_script']} | {m['noeuds']} | {m['doublons']} | {m['liens']} | {m['rejetes']} | {m['cout']:.3f} $ |")
    md.append("\n*Identifiées* : rattachées à une entité Wikidata (registre, recherche du lecteur outillé, ou recherche "
              "par script quand un seul résultat porte exactement le nom donné). *Doublons probables* : formes non "
              "identifiées contenues dans une autre (« Austerlitz » / « bataille d'Austerlitz ») : autant de nœuds qui "
              "devraient n'en faire qu'un.\n")
    SORTIE.write_text("\n".join(md), encoding="utf-8")
    print(f"-> {SORTIE.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

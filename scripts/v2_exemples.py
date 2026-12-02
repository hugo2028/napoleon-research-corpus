"""Exemples à comparer : à quoi ressemblent les lettres et les graphes selon la méthode (docs/EXEMPLES_V2.md).

Rien n'est payé ici : la page est faite à partir des essais déjà lancés.
- Lettres : base actuelle (v1, retrouvée par alignement du texte), v2 brute (OCR), v2 corrigée par règles
  (gratuit), v2 corrigée par gpt-6.1-terra (méthode par corrections), avec la liste des corrections du modèle,
  marquées « étalon » quand elles figurent dans l'échantillon de référence annoté à la main.
- Graphes : liens lus dans une lettre par la lecture simple (gpt-6-luna) et par le lecteur outillé (gpt-4.1),
  dessinés en schémas Mermaid (affichés par GitHub), avec les identités retenues.

    python scripts/v2_exemples.py
"""
from __future__ import annotations

import collections
import json
import re
import sqlite3
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "graphe" / "scripts"))
from v2_corrections import fusion  # noqa: E402
from v2_evaluer_nettoyage import champs_entree  # noqa: E402

ECH = ROOT / "napoleon-corpus" / "metadata" / "v2_echantillon"
ESSAIS = ROOT / "data" / "v2" / "essais"
GDON = ROOT / "graphe" / "donnees"
SORTIE = ROOT / "docs" / "EXEMPLES_V2.md"
LETTRES = ["corr-06-05237", "corr-02-01496", "corr-03-01798", "corr-09-07698", "oeuvres-29-p01423"]
GRAPHES = [103, 25061, 6140]
EXTRAIT = 260                      # mots montrés par version (le reste est replié)
TOK = re.compile(r"\w+|[^\w\s]")


def plier(w: str) -> str:
    return unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode()


def v1_texte(texte: str, chunks, idx, ctoks) -> str:
    """Passages de la base actuelle qui partagent des suites de 4 mots avec la pièce, dans leur ordre."""
    w = [plier(x) for x in TOK.findall(texte) if x[0].isalnum()]
    score = collections.Counter()
    for j in range(len(w) - 3):
        g = " ".join(w[j:j + 4])
        if len(idx.get(g, ())) < 20:
            for i in idx.get(g, ()):
                score[i] += 1
    taille = lambda i: max(1, len([x for x in TOK.findall(chunks[i][3]) if x[0].isalnum()]) - 3)
    ids = sorted((i for i, s in score.items() if s >= 3 and s / taille(i) >= 0.3), key=lambda i: chunks[i][0])
    return "\n".join(chunks[i][3] for i in ids)


def extrait(t: str, n: int = EXTRAIT) -> str:
    mots = (t or "").split()
    return " ".join(mots[:n]) + (" […]" if len(mots) > n else "")


def bloc(titre: str, texte: str) -> str:
    return f"**{titre}**\n\n> " + extrait(texte).replace("\n", "\n> ") + "\n"


def lettres(md: list[str]) -> None:
    ech = {o["id"]: o for o in json.load(open(ECH / "echantillon.json", encoding="utf-8"))}
    ref = {r["id"]: r for r in json.load(open(ECH / "reference.json", encoding="utf-8"))}
    regles = json.load(open(ESSAIS / "regles_applique.json", encoding="utf-8"))
    terra = json.load(open(ESSAIS / "corr3_gpt-6.1-terra_low_applique.json", encoding="utf-8"))
    terra_brut = json.load(open(ESSAIS / "corr3_gpt-6.1-terra_low.json", encoding="utf-8"))
    c = sqlite3.connect(ROOT / "data" / "rag" / "napoleon_clean.sqlite")
    chunks = list(c.execute("SELECT chunk_key, source_type, title, text FROM chunks"))
    idx, ctoks = collections.defaultdict(set), None
    for i, (_, _, _, tx) in enumerate(chunks):
        w = [plier(x) for x in TOK.findall(tx) if x[0].isalnum()]
        for j in range(len(w) - 3):
            idx[" ".join(w[j:j + 4])].add(i)
    md.append("## 1. Lettres : quatre versions du même texte\n")
    md.append("Pour chaque pièce : la base actuelle (v1, nettoyée à l'époque par un modèle qui réécrivait le texte), "
              "le texte v2 tel que l'OCR de Gallica le donne, la v2 corrigée par les règles gratuites "
              "(`v2_corrections_regles.py`), et la v2 corrigée par gpt-6.1-terra (`v2_corrections.py` : le modèle liste "
              "ses corrections, un script les applique, rien d'autre ne change). Les premiers mots seulement ; la liste "
              "complète des corrections du modèle suit, chacune marquée ✓ si l'échantillon de référence (annoté à la main) "
              "la contient.\n")
    for i in LETTRES:
        o, r = ech[i], ref[i]
        brut = "\n".join(t for _, t in champs_entree(o))
        md.append(f"### {o.get('titre') or i} — `{i}` ({r.get('categorie')})\n")
        dates = (f"Date : étalon **{r.get('date')}** ; gpt-6.1-terra **{terra[i].get('date')}** "
                 f"(« {(terra[i].get('date_preuve') or '')[:160]} »)")
        md.append(dates + "\n")
        v1 = v1_texte(brut, chunks, idx, ctoks)
        md.append(bloc("Base actuelle (v1)", v1) if v1 else "**Base actuelle (v1)** : pièce absente.\n")
        md.append(bloc("v2 brute (OCR)", brut))
        md.append(bloc("v2 + règles gratuites", regles[i]["texte"]))
        md.append(bloc("v2 + gpt-6.1-terra", terra[i]["texte"]))
        notes = terra[i].get("notes_editeur") or []
        autres = terra[i].get("autres_auteurs") or []
        if notes or terra[i].get("provenance"):
            md.append("Mis à part par gpt-6.1-terra : " + "; ".join(
                [f"provenance « {extrait(terra[i]['provenance'], 25)} »"] if terra[i].get("provenance") else []
                + [f"note « {extrait(n, 25)} »" for n in notes]
                + [f"{a.get('auteur')} « {extrait(a.get('texte'), 25)} »" for a in autres]) + "\n")
        dec = fusion(terra_brut, i) or {}
        attendus = {(x["ocr"], x["attendu"]) for x in r["corrections_ocr"]}
        lignes = []
        for x in dec.get("corrections") or []:
            av, ap = x.get("avant", ""), x.get("apres", "")
            ok = any(g[0] in av and (g[1] or "") in ap or av in g[0] and ap in (g[1] or "") for g in attendus)
            lignes.append(f"| `{av.replace('|', '/')}` | `{ap.replace('|', '/')}` | {'✓' if ok else ''} |")
        rates = [g for g in attendus if not any(g[0] in (x.get("avant") or "") for x in dec.get("corrections") or [])]
        md.append(f"<details><summary>Corrections de gpt-6.1-terra : {len(lignes)} "
                  f"(fautes de l'étalon non corrigées : {len(rates)})</summary>\n\n| OCR | corrigé | étalon |\n|---|---|---|\n"
                  + "\n".join(lignes)
                  + ("\n\nNon corrigées : " + ", ".join(f"`{a}` → `{b}`" for a, b in rates) if rates else "")
                  + "\n\n</details>\n")


def nom(base, e: str) -> str:
    if e in ("NIL", "A_CHERCHER") or not e:
        return e or "?"
    x = base.ent.get(e)
    return (x.get("nom") if x else None) or e


def mermaid(base, lecture: dict) -> str:
    ids, lignes = {}, ["flowchart LR"]

    def n(forme):
        f = forme or "?"
        if f not in ids:
            ids[f] = f"n{len(ids)}"
            m = next((m for m in lecture.get("mentions") or [] if m.get("forme") == f), {})
            ent = m.get("entite")
            qui = f"à chercher : {m.get('nom_nil')}" if ent == "A_CHERCHER" and m.get("nom_nil") else nom(base, ent)
            lab = f if f == "Napoléon" else f"{f}<br/><i>{qui}</i>" if ent else f
            lignes.append(f'  {ids[f]}["{lab.replace(chr(34), chr(39))}"]')
        return ids[f]
    for l in lecture.get("liens") or []:
        a, b = n(l.get("de")), n(l.get("vers"))
        lignes.append(f'  {a} -->|"{(l.get("relation") or "").replace(chr(34), chr(39))}"| {b}')
    return "```mermaid\n" + "\n".join(lignes) + "\n```\n"


def graphes(md: list[str]) -> None:
    from lecteur import Base
    base = Base()
    A = {r["doc"]: r for r in map(json.loads, (GDON / "lectures_simple_mise_au_point_gpt-6-luna_low.jsonl")
                                  .read_text(encoding="utf-8").splitlines())}
    B = {r["doc"]: r for r in map(json.loads, (GDON / "lectures_mise_au_point_v5_41.jsonl")
                                  .read_text(encoding="utf-8").splitlines())}
    md.append("## 2. Graphes : ce qu'une lettre apporte au graphe\n")
    md.append("Chaque flèche est un lien que la lettre établit, avec une citation exacte vérifiée dans le texte (les "
              "citations sont dans les fichiers de lecture, `graphe/donnees/`). Sous chaque nom : l'entité retenue "
              "(registre Wikidata ; « A_CHERCHER » = nom donné par le modèle, à rattacher ensuite dans Wikidata ; "
              "« NIL » = absente de Wikidata). À gauche de chaque paire, la lecture simple (gpt-6-luna, un appel, "
              "≈ 0,001 $ la lettre) ; à droite, le lecteur outillé (gpt-4.1, ≈ 27 recherches, ≈ 0,10 $ la lettre). "
              "Le texte lu est celui de la base actuelle.\n")
    for d in GRAPHES:
        a, b = A.get(d), B.get(d)
        if not a or not b:
            continue
        md.append(f"### {a['titre']} ({a['date']})\n")
        doc = base.document(d)
        md.append(bloc("Texte", doc["texte"]))
        md.append("**Lecture simple (gpt-6-luna)**\n\n" + mermaid(base, a))
        md.append("**Lecteur outillé (gpt-4.1)**\n\n" + mermaid(base, b))
        fa = {m["forme"]: m.get("entite") for m in a["mentions"]}
        fb = {m["forme"]: m.get("entite") for m in b["mentions"]}
        lignes = [f"| {f} | {nom(base, fa.get(f)) if f in fa else '—'} | {nom(base, fb.get(f)) if f in fb else '—'} |"
                  for f in sorted(set(fa) | set(fb), key=str.lower)]
        md.append("<details><summary>Identités retenues</summary>\n\n| Forme dans la lettre | gpt-6-luna | gpt-4.1 outillé |\n"
                  "|---|---|---|\n" + "\n".join(lignes) + "\n\n</details>\n")


def main() -> None:
    md = ["# Exemples à comparer : lettres et graphes de la v2\n",
          "*Page produite par `scripts/v2_exemples.py` à partir des essais du 2 décembre 2026 (aucun appel payant). "
          "Méthode et chiffres : [`V2_NETTOYAGE_BILAN.md`](V2_NETTOYAGE_BILAN.md), "
          "[`PIPELINE_V2.md`](PIPELINE_V2.md), [`graphe/PROTOCOLE.md`](../graphe/PROTOCOLE.md).*\n"]
    lettres(md)
    graphes(md)
    SORTIE.write_text("\n".join(md), encoding="utf-8")
    print(f"-> {SORTIE.relative_to(ROOT)} ({SORTIE.stat().st_size // 1024} Ko)")


if __name__ == "__main__":
    main()

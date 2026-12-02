"""Données de la page de comparaison des lectures (web/graphe_lectures.html) : pour chaque lettre de l'échantillon de
mise au point, ce que chaque modèle en a lu (mentions et identités, liens avec leur citation), et le texte lu.

Rien n'est appelé : on reprend les fichiers de lecture déjà produits (graphe/donnees/). Écrit
web/src/graphe_lectures.json.

    python graphe/scripts/lectures_apercu.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lecteur import GRAPHE_DIR, Base  # noqa: E402

ROOT = GRAPHE_DIR.parent
OUT = ROOT / "web" / "src" / "graphe_lectures.json"
JEUX = [      # (clé, libellé) ; les fichiers de lecture du jeu, dans l'ordre de LECTURES puis SUJETS
    ("mise_au_point", "20 lettres d'essai (1794-1812), base actuelle"),
    ("austerlitz", "Austerlitz : 31 pièces de la v2 (25 nov.-8 déc. 1805), brut ou corrigé"),
]
SUJETS = [     # lectures d'un sujet (pièces de la v2), même format : (jeu, clé, libellé, fichier)
    ("austerlitz", "A-luna-brut", "Texte brut (OCR) · lecture simple gpt-6-luna", "lectures_simple_austerlitz_gpt-6-luna_low.jsonl"),
    ("austerlitz", "B-mini-brut", "Texte brut (OCR) · lecteur outillé gpt-4.1-mini", "lectures_outille_austerlitz_gpt-4.1-mini.jsonl"),
    ("austerlitz", "A-luna-terra", "Corrigé par gpt-6.1-terra · lecture simple gpt-6-luna",
     "lectures_simple_austerlitz_corrige_terra_gpt-6-luna_low.jsonl"),
    ("austerlitz", "B-mini-terra", "Corrigé par gpt-6.1-terra · lecteur outillé gpt-4.1-mini",
     "lectures_outille_austerlitz_corrige_terra_gpt-4.1-mini.jsonl"),
    ("austerlitz", "A-luna-luna", "Corrigé par gpt-6-luna · lecture simple gpt-6-luna",
     "lectures_simple_austerlitz_corrige_luna_gpt-6-luna_low.jsonl"),
]
LECTURES = [   # (clé, libellé, fichier) — jeu « mise_au_point »
    ("A-luna", "Lecture simple — gpt-6-luna (0,001 $ / lettre)", "lectures_simple_mise_au_point_gpt-6-luna_low.jsonl"),
    ("A-mini", "Lecture simple — gpt-4.1-mini (0,003 $ / lettre)", "lectures_simple_mise_au_point_gpt-4.1-mini.jsonl"),
    ("B-mini", "Lecteur outillé — gpt-4.1-mini (0,018 $ / lettre)", "lectures_mise_au_point_v5_mini.jsonl"),
    ("B-41", "Lecteur outillé — gpt-4.1 (0,10 $ / lettre)", "lectures_mise_au_point_v5_41.jsonl"),
]


def charger(base: Base, fichiers) -> tuple[list, list]:
    docs: dict = {}
    modeles = []
    for cle, libelle, fichier in fichiers:
        p = GRAPHE_DIR / "donnees" / fichier
        if not p.exists():
            continue
        modeles.append({"cle": cle, "libelle": libelle})
        for l in map(json.loads, p.read_text(encoding="utf-8").splitlines()):
            d = docs.setdefault(l["doc"], {"doc": l["doc"], "titre": l.get("titre"), "date": l.get("date"),
                                           "texte": l.get("texte"), "lectures": {}})
            mentions = []
            for m in l.get("mentions") or []:
                e = m.get("entite") or ""
                fiche = base.ent.get(e) or {}
                mentions.append({"forme": m.get("forme"), "entite": e, "type": m.get("type") or fiche.get("type"),
                                 "nom": fiche.get("nom") or (m.get("nom_nil") if e in ("NIL", "A_CHERCHER") else None),
                                 "qid": fiche.get("qid") or (e[3:] if e.startswith("wd:") else None),
                                 "notice": (fiche.get("notice") or "")[:140] or None,
                                 "certitude": m.get("certitude"), "indice": m.get("indice")})
            if l.get("texte") and l.get("texte") != d["texte"]:
                d.setdefault("textes", {})[cle] = l["texte"]          # texte lu par cette lecture (corrigé)
            d["lectures"][cle] = {"mentions": mentions,
                                  "liens": [{k: x.get(k) for k in ("de", "vers", "relation", "nature", "citation", "faible")}
                                            for x in l.get("liens") or []],
                                  "rejetes": len(l.get("liens_rejetes") or []),
                                  "difficile": l.get("difficile"), "cout": l.get("cout")}
    for d in docs.values():
        if not d["texte"]:
            d["texte"] = base.document(d["doc"])["texte"]
    return modeles, sorted(docs.values(), key=lambda d: d.get("date") or "")


def main() -> None:
    base = Base()
    jeux = []
    for cle, libelle in JEUX:
        fichiers = LECTURES if cle == "mise_au_point" else [(c, lib, f) for j, c, lib, f in SUJETS if j == cle]
        modeles, lettres = charger(base, fichiers)
        if lettres:
            jeux.append({"cle": cle, "libelle": libelle, "modeles": modeles, "lettres": lettres})
    OUT.write_text(json.dumps({"jeux": jeux}, ensure_ascii=False), encoding="utf-8")
    print(", ".join(f"{j['cle']} : {len(j['lettres'])} pièces, {len(j['modeles'])} lectures" for j in jeux)
          + f" -> {OUT.relative_to(ROOT)} ({OUT.stat().st_size // 1024} Ko)")


if __name__ == "__main__":
    main()

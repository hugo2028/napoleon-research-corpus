"""Pipeline v2, étape 1 sexies : les opuscules.

- Libri, *Souvenirs de la jeunesse de Napoléon* (1842, fichier jeunesse/hakem.html) : le commentaire de Libri
  alterne avec des extraits des manuscrits de jeunesse cités entre guillemets (« Le Masque prophète », l'histoire
  de Sampiero, la note sur le suicide, le dialogue sur l'amour, la réfutation de Rousseau). Chaque suite de
  paragraphes cités est une pièce (niveau 1, écrit de jeunesse) ; le paragraphe de Libri qui la précède est gardé
  comme contexte ; le reste du commentaire est de l'éditeur.
- *Campagnes de Napoléon Bonaparte… recueillis par l'auteur du Buonapartiana* (1815, proclamations/) : récit
  royaliste hostile, entrecoupé de proclamations, de mots rapportés et d'un dialogue dans la grande pyramide.
  Les citations et le dialogue sont des pièces de niveau 3 à fiabilité faible ; le récit n'est pas retenu.
- *Napoléon de lui-même* (synthèse, synthèse…/) : texte à la première personne, d'origine non établie ;
  une pièce de niveau 3 à fiabilité à établir.
- *Le Souper de Beaucaire* (éd. Driault, souper_beaucaire/) : comparé au texte relu de Panckoucke ; s'il y est,
  seule la présentation de Driault (éditeur) est notée.

Toute pièce dont le texte est déjà dans la v2 (≥ 50 % de groupes de 4 mots communs) est écartée et comptée.
Gratuit. Écrit data/v2/opuscules.jsonl.
"""
from __future__ import annotations

import html
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V2 = ROOT / "data" / "v2"
S = ROOT / "napoleon-corpus" / "sources"
CITE = re.compile(r"^\W{0,3}(?:cc\s|(?:cc|a|r)?\s?[«\"“])")       # « cc » : guillemet ouvrant mal lu
ADRESSEE_A_NAPOLEON = re.compile(r"(?:écrivit|adress\w+|répondit|lettre de [A-Z]\w+)[^.]{0,80}\bà (?:Napoléon|Bonaparte)")
LOCUTEUR = re.compile(r"^(?:BONAPARTE|BUNAPARTE|SULE1?IMAN|IBRAHIM|MUHAMED|[A-Z0-9 ,]{4,40})\s*[.,]+\s*$")
NUM_PAGE = re.compile(r"^\(?\s*\d{1,3}\s*\)?$")
NOTE = re.compile(r"^\(\d\)\s")


def mots(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return re.findall(r"[a-z]{2,}", "".join(c for c in s if not unicodedata.combining(c)))


def grams(ws):
    return {hash(" ".join(ws[i:i + 4])) for i in range(len(ws) - 3)}


def paragraphes(chemin: Path) -> list[str]:
    raw = chemin.read_text(encoding="utf-8", errors="replace")
    ps = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", p))).strip()
          for p in re.findall(r"<p[^>]*>(.*?)</p>", raw, re.S)]
    ps = [p for p in ps if p and not NUM_PAGE.match(p)]
    # la notice Gallica (« Titre : … », « Source : … ») précède le texte
    k = max((i for i, p in enumerate(ps[:40]) if re.match(r"^(?:Le texte affiché|Conservation numérique|Date de mise)", p)),
            default=-1)
    return ps[k + 1:]


def est_cite(p: str) -> bool:
    return bool(CITE.match(p)) or p.count("«") >= 2


def sans_guillemets(p: str) -> str:
    p = re.sub(r"^\W{0,3}(?:cc\s|(?:cc|a|r)?\s?[«\"“])\s*", "", p)
    return re.sub(r"\s*[«»\"“”]\s*", " ", p).strip()


def citations(paras: list[str], debut: int = 0, fin: int | None = None) -> list[dict]:
    """Suites de paragraphes cités ; le paragraphe non cité qui précède est le contexte."""
    out, k, fin = [], debut, len(paras) if fin is None else fin
    while k < fin:
        if CITE.match(paras[k]):                            # une pièce s'ouvre sur un guillemet
            j = k + 1
            while j < fin and (est_cite(paras[j]) or (paras[j - 1].rstrip()[-1:] not in ".!?»:"
                                                      and paras[j][:1].islower() and not NOTE.match(paras[j]))):
                j += 1
            ctx = next((paras[i] for i in range(k - 1, max(debut, k - 4) - 1, -1) if not NOTE.match(paras[i])), None)
            out.append({"debut": k, "corps": "\n".join(paras[k:j]), "contexte": ctx})
            k = j
        else:
            k += 1
    return out


def main() -> None:
    G = set()
    for fn in ("documents_struct.jsonl", "bulletins_complement.jsonl", "recueils.jsonl", "oeuvres.jsonl"):
        for l in open(V2 / fn, encoding="utf-8"):
            G |= grams(mots(json.loads(l)["corps"]))
    pan = [json.loads(l) for l in open(V2 / "panckoucke.jsonl", encoding="utf-8")]
    for d in pan:
        if d["etat"] != "déjà dans la v2":
            G |= grams(mots(d["corps"]))
    souper_pan = grams(mots(" ".join(d["corps"] for d in pan if "BEAUCAIRE" in d["section"].upper())))

    out, bilan = [], Counter()

    def garder(d: dict, ecarter_si_connu: bool = True):
        g = grams(mots(d["corps"]))
        part = len(g & G) / len(g) if g else 0
        if len(g) < 8:
            bilan[(d["source_cle"], "trop court")] += 1
            return
        if ecarter_si_connu and part >= 0.5:
            bilan[(d["source_cle"], "déjà dans la v2 ou chez Panckoucke")] += 1
            return
        d["deja_ailleurs"] = round(part, 2)
        d["mots_corps"] = len(d["corps"].split())
        out.append(d)
        bilan[(d["source_cle"], "gardé")] += 1

    # 1. Libri
    ps = paragraphes(S / "jeunesse" / "hakem.html")
    for k, c in enumerate(citations(ps), 1):
        titre = "Le Masque prophète" if ps[c["debut"] - 1].startswith("LE MASQUE PROPH") else None
        garder({"id": f"libri-p{c['debut']:04d}", "source_cle": "libri",
                "source": "G. Libri, Souvenirs de la jeunesse de Napoléon, tirés de ses manuscrits inédits (1842)",
                "titre": titre, "contexte_editeur": c["contexte"], "corps": c["corps"],
                **({"niveau": None, "auteur": "lettre adressée à Napoléon (d'après le contexte de Libri)"}
                   if ADRESSEE_A_NAPOLEON.search(c["contexte"] or "") else
                   {"niveau": 1, "auteur": "Napoléon, écrit de jeunesse (manuscrit cité par Libri)"})})
    bilan[("libri", "mots de commentaire (éditeur)")] = sum(len(p.split()) for p in ps if not est_cite(p))

    # 2. Compilation de 1815
    ps = paragraphes(S / "proclamations" / "proclamations.html")
    loc = [k for k, p in enumerate(ps) if LOCUTEUR.match(p) and re.search(r"BONAPARTE|SULE|IBRAHIM|MUHAMED", p)]
    blocs = []
    if loc:
        a, b = loc[0], loc[-1] + 1
        while b < len(ps) and not LOCUTEUR.match(ps[b]) and len(ps[b].split()) > 3 and b < loc[-1] + 3:
            b += 1
        texte = []
        for p in ps[a:b]:
            texte.append(p.rstrip(" .,") + " —" if LOCUTEUR.match(p) else p)
        dialogue = "\n".join(texte).replace(" —\n", " — ")
        garder({"id": "c1815-dialogue", "source_cle": "1815",
                "source": "Campagnes de Napoléon Bonaparte… recueillis par l'auteur du Buonapartiana (Paris, 1815)",
                "titre": "Conversation dans la grande pyramide", "contexte_editeur": ps[a - 1],
                "corps": dialogue, "niveau": 3, "fiabilite": "faible (compilation royaliste de 1815 ; dialogue "
                                                             "probablement arrangé)",
                "auteur": "paroles rapportées par un compilateur anonyme"})
        blocs = [(0, a), (b, len(ps))]
    for x, y in blocs or [(0, len(ps))]:
        for c in citations(ps, x, y):
            garder({"id": f"c1815-{c['debut']:04d}", "source_cle": "1815",
                    "source": "Campagnes de Napoléon Bonaparte… recueillis par l'auteur du Buonapartiana (Paris, 1815)",
                    "titre": None, "contexte_editeur": c["contexte"], "corps": c["corps"], "niveau": 3,
                    "fiabilite": "faible (compilation royaliste de 1815)",
                    "auteur": "proclamation ou mot rapporté par un compilateur anonyme"})
    bilan[("1815", "mots de récit (non retenus)")] = sum(len(p.split()) for p in ps if not est_cite(p))

    # 3. Synthèse
    ps = paragraphes(S / "synthèse napoléon de lui même" / "synthese_napoleon.html")
    ps = [p for p in ps if not re.search(r"IMPRIMERIE|Imprimerie", p)]
    garder({"id": "synthese-001", "source_cle": "synthese", "source": "Napoléon de lui-même (opuscule)",
            "titre": "Napoléon de lui-même", "contexte_editeur": None, "corps": "\n".join(ps), "niveau": 3,
            "fiabilite": "à établir (texte à la première personne d'origine non identifiée)",
            "auteur": "attribué à Napoléon"}, ecarter_si_connu=False)

    # 4. Souper de Beaucaire (Driault) : déjà relu chez Panckoucke ?
    ps = paragraphes(S / "souper_beaucaire" / "souper_beaucaire.html")
    g = grams(mots(" ".join(ps)))
    part = len(g & souper_pan) / len(g) if g else 0
    bilan[("souper", f"part du texte Driault présente chez Panckoucke : {part:.0%}")] = len(ps)
    if part < 0.5:
        garder({"id": "souper-driault", "source_cle": "souper", "source": "Le Souper de Beaucaire, éd. Driault",
                "titre": "Le Souper de Beaucaire", "contexte_editeur": None, "corps": "\n".join(ps), "niveau": 1,
                "auteur": "Napoléon (1793)"}, ecarter_si_connu=False)

    with open(V2 / "opuscules.jsonl", "w", encoding="utf-8") as f:
        for d in out:
            f.write(json.dumps({k: v for k, v in d.items() if k != "source_cle"}, ensure_ascii=False) + "\n")
    for (src, etat), n in bilan.items():
        print(f"  {src:8s} {etat} : {n}")
    print(f"{len(out)} pièces gardées, {sum(d['mots_corps'] for d in out)} mots")


if __name__ == "__main__":
    main()

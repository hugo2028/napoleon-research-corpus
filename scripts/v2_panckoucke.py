"""Pipeline v2, étape 1 quinquies : les Œuvres de Napoléon Bonaparte (Panckoucke, 1821-1822, 5 tomes, Projet
Gutenberg), découpées pièce par pièce.

Texte relu (pas d'OCR) et balisé : ligne de date en <p class="droite">, destinataire ou intitulé en
<p class="milieu">, corps, signature en <p class="droite">. Une pièce commence à une ligne « droite » datée ou à un
intitulé « milieu » quand la pièce en cours a déjà un corps ; ce qui suit la signature sans nouvel en-tête est le
récit de l'éditeur (« texte_editeur »).

Chaque pièce est comparée (groupes de 4 mots) :
- à la v2 (Correspondance découpée, bulletins, recueils, Œuvres de Sainte-Hélène) ;
- au texte OCR brut des 32 tomes et des bulletins : une pièce absente de la v2 mais présente dans l'OCR brut
  signale une perte du découpage v2 ; absente des deux, c'est un apport de Panckoucke.

Les pièces déjà présentes restent dans le fichier (« deja_v2 ») : texte relu, elles serviront de référence pour
mesurer le nettoyage de l'OCR. Le tome 1 s'ouvre sur des écrits de jeunesse (lettre à Buttafoco, Souper de
Beaucaire) et sur des pièces de l'éditeur (généalogie, précis chronologique), traités à part.

Gratuit. Écrit data/v2/panckoucke.jsonl.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from v2_metadonnees import lire_date  # noqa: E402

V2 = ROOT / "data" / "v2"
S = ROOT / "napoleon-corpus" / "sources"
EDIT = "texte de l'éditeur"
SIGNATURE = re.compile(r"^(?:BONAPARTE|NAPOLÉON|NAPOLEON|BUONAPARTE|N\.)\s*\.?$")
DATEE = re.compile(r"\b(?:1[78]\d\d|an\s+[1-9IVX]+|germinal|floréal|prairial|messidor|thermidor|fructidor|vendémiaire|"
                   r"brumaire|frimaire|nivôse|pluviôse|ventôse|janvier|février|mars|avril|mai|juin|juillet|août|"
                   r"septembre|octobre|novembre|décembre)\b", re.I)
# sections du tome 1 avant la Correspondance : (début du titre, genre, niveau)
OUVERTURE = [("LETTRE DE M. BUONAPARTE", "écrit de jeunesse (1791)", 1),
             ("TRADUCTION", "pièce d'un autre auteur", None),
             ("LE SOUPER DE BEAUCAIRE", "écrit de jeunesse (1793)", 1),
             ("GÉNÉALOGIE", "éditeur", None), ("PRÉCIS CHRONOLOGIQUE", "éditeur", None),
             ("GALERIE MILITAIRE", "éditeur", None), ("OEUVRES DE NAPOLÉON BONAPARTE. TOME", "éditeur", None)]


def mots(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return re.findall(r"[a-z]{2,}", "".join(c for c in s if not unicodedata.combining(c)))


def grams(ws):
    return {hash(" ".join(ws[i:i + 4])) for i in range(len(ws) - 3)}


def texte_html(chemin: Path) -> str:
    raw = chemin.read_text(encoding="utf-8", errors="replace")
    return raw[raw.find("<body"):] if "<body" in raw else raw


def elements(tome: int) -> list[tuple[str, str]]:
    """[(genre, texte)] : genre ∈ {h, droite, milieu, p} ; la licence Gutenberg (fin du fichier) est écartée."""
    raw = texte_html(S / "mémoires" / f"mémoires tome {tome}" / f"memoires_{tome}.html")
    fin = raw.find("*** END OF")
    raw = raw[:fin] if fin > 0 else raw
    debut = raw.find("*** START OF")
    raw = raw[debut:] if debut > 0 else raw
    out = []
    for m in re.finditer(r'<(h[1-6]|p)((?:\s[^>]*)?)>(.*?)</\1>', raw, re.S):
        t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", m.group(3)))).strip()
        if not t or t.startswith("*** START"):
            continue
        cls = re.search(r'class="([^"]+)"', m.group(2) or "")
        genre = "h" if m.group(1).startswith("h") else (cls.group(1) if cls and cls.group(1) in ("droite", "milieu") else "p")
        out.append((genre, t))
    return out


def decouper(tome: int) -> list[dict]:
    els = elements(tome)
    pieces, cur, section = [], None, None
    titres_h = []

    def nouvelle(**kw):
        nonlocal cur
        cur = {"tome": tome, "section": section, "ligne_date": None, "intitule": [], "corps": [], "signature": None,
               "texte_editeur": [], **kw}
        pieces.append(cur)

    precedent = None
    for genre, t in els:
        if genre == "h":
            # suite d'intertitres : un seul titre de section (« OEUVRES / DE NAPOLÉON / … / LE SOUPER / DE BEAUCAIRE »)
            if precedent == "h":
                titres_h[-1].append(t)
                cur["section"] = section = " ".join(titres_h[-1])
            else:
                titres_h.append([t])
                section = t
                nouvelle()
            precedent = genre
            continue
        precedent = genre
        if cur is None:
            nouvelle()
        fini = cur["signature"] is not None
        if genre == "droite" and SIGNATURE.match(t):
            cur["signature"] = t
            continue
        if genre == "droite" and DATEE.search(t) and len(t) < 200:
            if cur["corps"] or fini or cur["ligne_date"]:
                nouvelle()
            cur["ligne_date"] = t
            continue
        if genre == "milieu":
            if cur["corps"] or fini:
                nouvelle()
            cur["intitule"].append(t)
            continue
        if fini:
            cur["texte_editeur"].append(t)                  # après la signature, sans nouvel en-tête : l'éditeur
        else:
            cur["corps"].append(t)
    for p in pieces:
        p["section"] = p["section"] or ""
    return [p for p in pieces if p["corps"] or p["texte_editeur"] or p["intitule"]]


def main() -> None:
    G = set()
    for fn in ("documents_struct.jsonl", "bulletins_complement.jsonl", "recueils.jsonl", "oeuvres.jsonl"):
        for l in open(V2 / fn, encoding="utf-8"):
            G |= grams(mots(json.loads(l)["corps"]))
    H = set()                                               # OCR brut : 32 tomes et bulletins
    sources = [S / "correspondances" / "32 tomes" / f"correspondance_{t}.html" for t in range(1, 33)]
    sources += [S / "bulletin_armée" / f"bulletin_{t}.html" for t in range(1, 7)]
    for f in sources:
        H |= grams(mots(re.sub(r"<[^>]+>", " ", html.unescape(texte_html(f)))))

    # second test, robuste à l'OCR : la même pièce datée à ±2 jours dans la v2, par la part de ses mots (≥ 4 lettres)
    # qu'on y retrouve ; les groupes de 4 mots ratent les lettres courtes dont l'OCR est abîmé
    par_date = {}
    for l in open(V2 / "documents_meta.jsonl", encoding="utf-8"):
        d = json.loads(l)
        if d.get("date"):
            par_date.setdefault(d["date"], []).append((d["id"], {w for w in mots(d["texte"]) if len(w) >= 4}))

    def meme_piece(date: str | None, corps: str):
        if not date:
            return None
        try:
            j = dt.date.fromisoformat(date)
        except ValueError:
            return None
        ws = {w for w in mots(corps) if len(w) >= 4}
        if len(ws) < 8:
            return None
        best = (0.0, "")
        for k in range(-2, 3):
            for did, wd in par_date.get((j + dt.timedelta(days=k)).isoformat(), []):
                c = len(ws & wd) / len(ws)
                best = max(best, (c, did))
        return best if best[0] >= 0.7 else None

    out, bilan, mots_bilan = [], Counter(), Counter()
    for tome in range(1, 6):
        for k, p in enumerate(decouper(tome), 1):
            corps = "\n".join(p["corps"])
            g = grams(mots(corps))
            v2 = len(g & G) / len(g) if g else 0
            brut = len(g & H) / len(g) if g else 0
            sec = p["section"].upper()
            ouv = next(((genre, niv) for debut, genre, niv in OUVERTURE if debut in sec), None) \
                if (tome == 1 or "GALERIE" in sec) else None
            if ouv is None and tome == 1 and re.match(r"^1[78]\d\d\b", sec):
                ouv = ("éditeur", None)                     # précis chronologique, une section par année
            if ouv and ouv[0] == "éditeur" and "PREMIÈRE CAMPAGNE" in sec:
                ouv = None
            if not corps.strip():
                etat = "sans corps"
            elif ouv:
                etat = f"ouverture — {ouv[0]}"
            elif len(g) < 8:
                etat = "trop court"
            elif v2 >= 0.5:
                etat = "déjà dans la v2"
            else:
                etat = "dans l'OCR brut mais pas dans la v2" if brut >= 0.5 else "nouveau"
            lu = lire_date(p["ligne_date"] or "")
            doublon = meme_piece(lu.get("greg") or lu.get("rep"), corps) if etat != "déjà dans la v2" and not ouv else None
            if doublon:
                etat = "déjà dans la v2"                    # même date, mêmes mots : l'OCR masquait la correspondance
            auteur = None
            sig = (p["signature"] or "") + " " + " ".join(p["intitule"])
            if re.search(r"\b(?:BERTHIER|Berthier|par ordre)\b", sig):
                auteur = "par ordre (Berthier)"
            d = {"id": f"pan-{tome}-{k:04d}", "source": "Œuvres de Napoléon Bonaparte (Panckoucke, 1821-1822)",
                 "tome": tome, "section": p["section"], "ligne_date": p["ligne_date"],
                 "date": lu.get("greg") or lu.get("rep"), "intitule": " ".join(p["intitule"]) or None,
                 "corps": corps, "signature": p["signature"], "texte_editeur": p["texte_editeur"],
                 "mots_corps": len(corps.split()), "deja_v2": round(v2, 2), "dans_ocr_brut": round(brut, 2),
                 "etat": etat, **({"meme_piece_v2": doublon[1], "mots_communs": round(doublon[0], 2)} if doublon else {})}
            if ouv:
                d["genre"], d["niveau"] = ouv
            if auteur:
                d["auteur"] = auteur
            out.append(d)
            bilan[etat] += 1
            mots_bilan[etat] += d["mots_corps"]
            mots_bilan[EDIT] += sum(len(x.split()) for x in p["texte_editeur"])
    # numéros manquants de la Correspondance v2 : une pièce Panckoucke absente de la v2 et datée entre les voisines
    # d'un numéro manquant en est un candidat (proposition, à vérifier sur Gallica ; rien n'est fusionné)
    num = {}
    for l in open(V2 / "documents_meta.jsonl", encoding="utf-8"):
        d = json.loads(l)
        if isinstance(d.get("numero"), int) and d["numero"] > 0 and d.get("date"):
            num[d["numero"]] = dt.date.fromisoformat(d["date"])
    absentes = [d for d in out if d["etat"] in ("nouveau", "dans l'OCR brut mais pas dans la v2") and d.get("date")]
    for n in range(1, max(num) + 1):
        if n in num:
            continue
        a = next((num[k] for k in range(n - 1, n - 6, -1) if k in num), None)
        b = next((num[k] for k in range(n + 1, n + 6) if k in num), None)
        if not a or not b:
            continue
        for d in absentes:
            try:
                j = dt.date.fromisoformat(d["date"])
            except ValueError:
                continue
            if a - dt.timedelta(days=1) <= j <= b + dt.timedelta(days=1):
                d.setdefault("candidat_numero_manquant", []).append(n)
    print(f"  candidates à un numéro manquant de la Correspondance : "
          f"{sum(1 for d in out if d.get('candidat_numero_manquant'))} pièces")
    with open(V2 / "panckoucke.jsonl", "w", encoding="utf-8") as f:
        for d in out:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    print(f"{len(out)} pièces")
    for e, n in bilan.most_common():
        print(f"  {e} : {n} pièces, {mots_bilan[e]} mots")
    print(f"  texte de l'éditeur après les signatures : {mots_bilan[EDIT]} mots")


if __name__ == "__main__":
    main()

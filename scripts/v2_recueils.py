"""Pipeline v2, étape 1 ter : les recueils de lettres sans numéro (correspondance avec la Marine, avec le commandant
de l'artillerie, lettres à Joséphine, lettres inédites, adieux à Marie-Louise).

Rythme commun : ligne « Lieu, date » — corps — « NAPOLÉON. » (puis éventuellement « P. S. … »). Une pièce commence
à une ligne de date qui suit une fin de lettre (signature, post-scriptum, « Sur ce, etc. ») ou le début du recueil,
et se termine à la signature ; le post-scriptum reste dans sa lettre. Les pièces déjà dans la v2 (Correspondance,
bulletins) sont écartées (≥ 50 % de groupes de 4 mots communs).

Gratuit. Écrit data/v2/recueils.jsonl.
"""
from __future__ import annotations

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

S = ROOT / "napoleon-corpus" / "sources"
V2 = ROOT / "data" / "v2"
RECUEILS = {
    "marine-1": ("Correspondance avec le ministre de la Marine, t. 1", S / "correspondances/avec la marine/marine_1.html"),
    "marine-2": ("Correspondance avec le ministre de la Marine, t. 2", S / "correspondances/avec la marine/marine_2.html"),
    "artillerie": ("Correspondance avec le commandant de l'artillerie (1809-1812)",
                   S / "correspondances/chef_tirailleur/chef_tirailleur.html"),
    "josephine": ("Lettres à Joséphine (Gutenberg)", S / "tendresses impériales/pg19700-images.html"),
    "inedites": ("Quarante lettres inédites (1825)", S / "correspondances/inedites/inedites.html"),
    "adieux": ("Adieux à Marie-Louise", S / "correspondances/adieux/adieux_marie.html"),
}
SIGNATURE = re.compile(r"^(?:NAPOLÉON|NAPOLEON|Napoléon|Napoleon|BONAPARTE|Bonaparte|N\.)\s*\.?$")
FIN_LETTRE = re.compile(r"^(?:Sur ce,? etc\.?|Sur ce,.*garde\.?)$", re.I)
PS = re.compile(r"^P\.\s*S\.")


def mots(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return re.findall(r"[a-z]{2,}", "".join(c for c in s if not unicodedata.combining(c)))


def grams(ws):
    return {hash(" ".join(ws[i:i + 4])) for i in range(len(ws) - 3)}


def paragraphes(chemin: Path) -> list[str]:
    raw = chemin.read_text(encoding="utf-8", errors="replace")
    corps = raw[raw.find("<body"):] if "<body" in raw else raw
    ps = [html.unescape(re.sub(r"<[^>]+>", "", p)).replace("\xa0", " ") for p in re.findall(r"<p[^>]*>(.*?)</p>", corps, re.S)]
    return [re.sub(r"\s+", " ", p).strip() for p in ps if p.strip()]


def est_ligne_date(p: str) -> bool:
    if len(p) > 160:
        return False
    lu = lire_date(p)
    pos = min([x for x in (lu.get("greg_pos"), lu.get("rep_pos")) if x is not None], default=None)
    return pos is not None and pos < 70


def decouper(paras: list[str]) -> list[dict]:
    pieces, cur, fini = [], None, True
    for p in paras:
        if est_ligne_date(p) and (fini or cur is None):
            if cur:
                pieces.append(cur)
            cur = {"ligne_date": p, "lignes": [], "signature": None, "ps": []}
            fini = False
            continue
        if cur is None:
            continue
        if SIGNATURE.match(p):
            cur["signature"] = p
            fini = True
            continue
        if fini and PS.match(p):
            cur["ps"].append(p)
            continue
        if fini and not est_ligne_date(p):
            # texte après la signature sans nouvelle date : pièce jointe ou note ; rattaché à la lettre
            cur["lignes"].append(p)
            continue
        if FIN_LETTRE.match(p):
            cur["lignes"].append(p)
            fini = True
            continue
        cur["lignes"].append(p)
    if cur:
        pieces.append(cur)
    return pieces


def decouper_romains(paras: list[str]) -> list[dict]:
    """Recueil de l'artillerie : lettres numérotées « I. », « II. »…, citées entre guillemets, date à la fin."""
    tetes = [k for k, p in enumerate(paras) if re.fullmatch(r"[IVXLC]{1,7}\.", p)]
    pieces = []
    for a, b in zip(tetes, tetes[1:] + [len(paras)]):
        lignes = [p.strip() for p in paras[a + 1:b]]      # texte brut, guillemets gardés
        lignes = [l for l in lignes if l]
        sig = next((l for l in lignes if SIGNATURE.match(l)), None)
        corps = [l for l in lignes if l is not sig]
        dates = [l for l in corps if lire_date(l).get("greg") or lire_date(l).get("rep")]
        pieces.append({"ligne_date": dates[-1] if dates else "", "lignes": corps, "signature": sig, "ps": []})
    return pieces


def main() -> None:
    G = set()
    for f in ("documents_struct.jsonl", "bulletins_complement.jsonl"):
        for l in open(V2 / f, encoding="utf-8"):
            G |= grams(mots(json.loads(l)["corps"]))
    out, bilan = [], Counter()
    for cle, (titre_recueil, chemin) in RECUEILS.items():
        paras = paragraphes(chemin)
        pieces = decouper_romains(paras) if cle == "artillerie" else decouper(paras)
        for k, pc in enumerate(pieces, 1):
            corps = "\n".join(pc["lignes"] + pc["ps"])
            g = grams(mots(corps))
            if len(g) < 8:
                bilan[(cle, "trop court")] += 1
                continue
            part = len(g & G) / len(g)
            if part >= 0.5:
                bilan[(cle, "déjà dans la v2")] += 1
                continue
            lu = lire_date(pc["ligne_date"])
            out.append({"id": f"{cle}-{k:04d}", "source": titre_recueil, "ligne_date": pc["ligne_date"],
                        "date": lu.get("greg") or lu.get("rep"), "corps": corps, "signature": pc["signature"],
                        "mots_corps": len(corps.split()), "deja_dans_v2": round(part, 2),
                        **({"a_revoir": "pièce de plus de 3 000 mots (rapport, annexe ?)"} if len(corps.split()) > 3000 else {})})
            bilan[(cle, "gardé")] += 1
    with open(V2 / "recueils.jsonl", "w", encoding="utf-8") as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    for cle in RECUEILS:
        print(f"  {cle:11s} : " + ", ".join(f"{b} {n}" for (c, b), n in bilan.items() if c == cle))
    print(f"{len(out)} pièces gardées, {sum(o['mots_corps'] for o in out)} mots")


if __name__ == "__main__":
    main()

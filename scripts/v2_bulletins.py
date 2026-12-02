"""Pipeline v2, étape 1 bis : les pièces du recueil des bulletins (A. Pascal, 1841-1844) qui ne sont pas dans la
Correspondance (ex. le 18e bulletin, la Moskova).

Dans ce recueil, le texte officiel (bulletins, proclamations, ordres du jour, rapports, cités d'après le Moniteur)
a chaque paragraphe ouvert par un guillemet (« » ») ; le récit de l'éditeur et ses notices biographiques
(« (1) Bonaparte (Jérôme), roi de Westphalie… ») n'en ont pas. Une pièce = une suite continue de paragraphes
cités, avec l'en-tête et la ligne de date qui la précèdent. Seules les pièces dont le texte n'est pas déjà dans la
Correspondance v2 (moins de 50 % de groupes de 4 mots communs) sont gardées.

Gratuit. Lit data/v2/documents_struct.jsonl, écrit data/v2/bulletins_complement.jsonl.
"""
from __future__ import annotations

import html
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from v2_metadonnees import lire_date  # noqa: E402

SOURCES = ROOT / "napoleon-corpus" / "sources" / "bulletin_armée"
V2 = ROOT / "data" / "v2"
CITE = re.compile(r"^[»«]\s*")
EN_TETE = re.compile(r"^[-–—.\s]*[A-ZÀ-Ü0-9IVXL][A-ZÀ-Ü0-9 '’,.()\-]{3,70}\.?$")


def mots(s):
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return re.findall(r"[a-z]{2,}", "".join(c for c in s if not unicodedata.combining(c)))


def grams(ws):
    return {hash(" ".join(ws[i:i + 4])) for i in range(len(ws) - 3)}


def main() -> None:
    G = set()
    for l in open(V2 / "documents_struct.jsonl", encoding="utf-8"):
        G |= grams(mots(json.loads(l)["corps"]))
    out, vus, deja = [], 0, 0
    for vol in range(1, 7):
        raw = (SOURCES / f"bulletin_{vol}.html").read_text(encoding="utf-8", errors="replace")
        paras = [html.unescape(re.sub(r"<[^>]+>", "", p)).replace("\xa0", " ").strip()
                 for p in re.findall(r"<p>(.*?)</p>", raw, re.S)]
        paras = [p for p in paras if p]
        # en-têtes : paragraphes courts en capitales (« - XVIIIe BULLETIN. », « PROCLAMATION. », « SITUATION AU 12
        # MARS. », « RAPPORT DE BARRÈRE A LA CONVENTION ») ; la pièce va jusqu'à l'en-tête suivant
        sans_ordinal = lambda p: re.sub(r"(?<=[IVXLCl\d])(?:e|er|ème|me|E)\b", "", p)   # « XVIIIe », « Ier »
        tetes = [k for k, p in enumerate(paras) if 3 < len(p) < 90 and not CITE.match(p)
                 and sans_ordinal(p).upper() == sans_ordinal(p)
                 and re.search(r"[A-ZÀ-Ü]{4}", p) and not re.match(r"^[«»\s]*BONAPARTE\.?[»\s]*$", p)
                 and not re.match(r"^(CHAPITRE|SOMMAIRE|TOME|LES BULLETINS)", p.strip(" -."))
                 # seuls les en-têtes qui ouvrent une pièce ; « COMBAT DE … », « BATAILLE DE … » sont des intertitres
                 and re.search(r"BULLETIN|PROCLAMATION|ORDRE DU JOUR|SITUATION|NOUVELLES|RAPPORT|LETTRE|MESSAGE|"
                               r"DÉCRET|ADRESSE|DISCOURS|RÉPONSE|ALLOCUTION|^\W*(?:AU|AUX|A|À)\s|BONAPARTE|"
                               r"GÉNÉRAL EN CHEF|EMPEREUR|ARMÉE D", p)]
        for a, b in zip(tetes, tetes[1:] + [len(paras)]):
            bloc = paras[a + 1:b]
            guillemet = [bool(CITE.match(p)) for p in bloc]
            cite = list(guillemet)
            # le guillemet n'ouvre pas toujours le paragraphe : la suite d'une phrase coupée par une colonne ou une
            # page (« sous le comman- » | « dement du… ») et un court paragraphe pris entre deux citations en font
            # partie. Une seule passe, à partir des seuls paragraphes à guillemet (pas de cascade dans le récit).
            for k in range(1, len(bloc)):
                if guillemet[k]:
                    continue
                coupe = guillemet[k - 1] and re.search(r"[-\w,]$", bloc[k - 1].rstrip()) and bloc[k][:1].islower()
                entre = (guillemet[k - 1] and k + 1 < len(bloc) and guillemet[k + 1] and len(bloc[k]) < 300
                         and not bloc[k].lstrip().startswith("("))
                if coupe or entre:
                    cite[k] = True
            if not any(cite):
                continue
            cites = [p for p, c in zip(bloc, cite) if c]          # texte brut, guillemets gardés
            editeur = [p for p, c in zip(bloc, cite) if not c]
            titre = paras[a].strip(" -–—.")
            texte = "\n".join(cites)
            vus += 1
            g = grams(mots(texte))
            if len(g) < 30:
                continue
            part = len(g & G) / len(g)
            if part >= 0.5:
                deja += 1
                continue
            ligne_date = next((p for p in bloc[:3] if lire_date(p).get("greg") or lire_date(p).get("rep")), None)
            lu = lire_date((ligne_date or "") + "\n" + texte[:300])
            autre = re.search(r"\b(RAPPORT DE|RÉPONSE DU|DISCOURS DU|LE GÉNÉRAL (?!EN CHEF)\w+|LES REPRÉSENTANS|"
                              r"MANIFESTE|ADRESSE DE|LETTRE DE (?!L'EMPEREUR|BONAPARTE))", titre)
            out.append({"id": f"bull-{vol}-p{a:05d}", "source": "bulletins (Pascal)", "volume": vol,
                        "titre": titre, "ligne_date": ligne_date, "date": lu.get("greg") or lu.get("rep"),
                        "auteur_probable": "autre (d'après l'en-tête)" if autre else "Napoléon ou son état-major",
                        "corps": texte, "texte_editeur": editeur,
                        "bloc_ordre": [[p, "guillemet" if g else ("rattaché" if c else "récit")] for p, c, g in zip(bloc, cite, guillemet)], "mots_corps": len(texte.split()),
                        "deja_dans_correspondance": round(part, 2)})
    with open(V2 / "bulletins_complement.jsonl", "w", encoding="utf-8") as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    print(f"{vus} pièces citées dans le recueil ; {deja} déjà dans la Correspondance ; "
          f"{len(out)} gardées en complément ({sum(o['mots_corps'] for o in out)} mots)")


if __name__ == "__main__":
    main()

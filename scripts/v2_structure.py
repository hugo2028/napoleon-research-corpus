"""Pipeline v2, fin de l'étape 1 : chaque document est séparé en ses parties, par règles, sans rien jeter :

    destinataire  titre + lignes de suite en capitales (« MINISTRE DE LA GUERRE, À PARIS. »)
    ligne_date    « Saint-Cloud, 24 octobre 1808. » (déjà lue à l'étape 2 : lieu, date)
    corps         le texte de la pièce
    signature     « NAPOLÉON. », « BONAPARTE. »
    par_ordre     « Par ordre du général en chef. » / « Par ordre du Premier Consul. » : pièce écrite sur ordre
    provenance    « D'après la minute. Archives de l'Empire. », « Comm. par M. le duc de Bassano. »
    notes         notes de bas de page de l'éditeur (« 1 La place de la Concorde. »)

Le corps garde tout ce qui n'est pas reconnu avec certitude. Lit data/v2/documents_meta.jsonl, écrit
data/v2/documents_struct.jsonl et data/v2/structure.json (bilan).
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V2 = ROOT / "data" / "v2"

SIGNATURE = re.compile(r"^(?:NAPOLÉON|NAPOLEON|BONAPARTE|BUONAPARTE|BroNAPARTE|BOXAPARTE|NAPOLÉOx|N\.|B\.)\s*\.?$")
PAR_ORDRE = re.compile(r"^Par ordre (?:du|de l'|de la)\s.{3,60}$", re.I)
PROVENANCE = re.compile(r"^\(?\s*(?:Dépôt de la guerre|Archives?\s+(?:de l'Emp|des affaires|nationales|de la|du)|"
                        r"En minute aux Arch|Eu minute|D'après (?:la minute|l'original|la copie|une copie|"
                        r"l'expédition|le texte|le Moniteur|les minutes|un projet|une minute)|"
                        r"Comm(?:uniqu[ée]e?)?\.? par|Extrait du Moniteur|Moniteur du|Mémoires de Napoléon|"
                        r"Collection Napoléon|Collection |Bibliothèque |Recueil de pièces|Archives?\b)", re.I)
COLLEE = re.compile(r"(?<=[.!?»])\s+(?:D'après (?:la minute|l'original|la copie|une copie)|Archives de l'Empire|"
                    r"Dépôt de la guerre|Comm\. par|Collection Napoléon|Archives des affaires)[^.]*\.(?:\s+[A-Z][^.]{0,60}\.)*\s*$")
NOTE = re.compile(r"^(?:\d{1,2}|[¹²³*])\s+[A-ZÀ-Üa-zé«(]")
NUMERO_PAGE = re.compile(r"^\d{1,4}$")
SUITE_DESTINATAIRE = re.compile(r"^[A-ZÀ-Ü][A-ZÀ-Ü'’ ,.()\-]{5,}$")


def structurer(d: dict) -> dict:
    toutes = [l.strip() for l in d["texte"].split("\n") if l.strip()]
    lignes = [l for l in toutes if not NUMERO_PAGE.match(l)]
    pages = [l for l in toutes if NUMERO_PAGE.match(l)]                # numéros de page : gardés dans « residus »
    dest = [d["titre"]]
    i = 0
    while i < len(lignes) and i < 3 and SUITE_DESTINATAIRE.match(lignes[i]) and not re.search(r"\d", lignes[i]):
        dest.append(lignes[i])
        i += 1
    ligne_date = None
    if i < len(lignes) and d.get("date_texte") and d["date_texte"] in lignes[i][:200] and len(lignes[i]) < 160:
        ligne_date = lignes[i]
        i += 1
    # résidus de fin (« 8/115. », renvois de page) : mis à part, ils masquaient la signature et la provenance
    residus = []
    while len(lignes) > i and len(lignes[-1]) <= 12 and not re.search(r"[A-Za-zÀ-ÿ]{3}", lignes[-1]):
        residus.insert(0, lignes.pop())
    # provenance collée à la fin de la dernière phrase : « …à Bautzen. D'après la minute. Archives de l'Empire. »
    if len(lignes) > i:
        m = COLLEE.search(lignes[-1])
        if m and m.start() > 0:
            lignes[-1:] = [lignes[-1][:m.start()].rstrip(), m.group(0).strip()]
    # fin de pièce, en remontant : notes, provenance, signature, « par ordre »
    j = len(lignes)
    notes, provenance, signature, par_ordre = [], [], None, None
    while j > i:
        l = lignes[j - 1]
        if NOTE.match(l) and len(l) < 600 and notes is not None and not provenance and j < len(lignes) + 1:
            # une note n'est reconnue qu'après (sous) la provenance ou la signature : on la retient puis on vérifie
            notes.insert(0, l)
            j -= 1
            continue
        if PROVENANCE.match(l) and len(l) < 200:
            provenance.insert(0, l)
            j -= 1
            continue
        if SIGNATURE.match(l) and signature is None:
            signature = l
            j -= 1
            continue
        if PAR_ORDRE.match(l) and par_ordre is None:
            par_ordre = l
            j -= 1
            continue
        break
    if notes and not (provenance or signature or par_ordre):
        j += len(notes)                                # « 1 … » sans rien après : pas des notes, on rend au corps
        notes = []
    if j <= i and len(lignes) > i:
        # tout aurait été pris pour fin de pièce : c'est le texte lui-même (« ÉTAT DES OBJETS… Bibliothèque… »)
        j, notes, provenance, signature, par_ordre = len(lignes), [], [], None, None
    corps = lignes[i:j]
    return {**{k: v for k, v in d.items() if k != "texte"}, "destinataire": " ".join(dest).strip(),
            "ligne_date": ligne_date, "corps": "\n".join(corps), "signature": signature, "par_ordre": par_ordre,
            "provenance": " ".join(provenance) or None, "notes": notes, "residus": residus + pages, "mots_corps": sum(len(c.split()) for c in corps)}


def main() -> None:
    docs = [json.loads(l) for l in open(V2 / "documents_meta.jsonl", encoding="utf-8")]
    out = [structurer(d) for d in docs]
    st = Counter()
    for o in out:
        st["signature"] += bool(o["signature"])
        st["provenance"] += bool(o["provenance"])
        st["par ordre"] += bool(o["par_ordre"])
        st["notes"] += bool(o["notes"])
        st["ligne de date séparée"] += bool(o["ligne_date"])
        st["corps vide"] += o["mots_corps"] == 0
    with open(V2 / "documents_struct.jsonl", "w", encoding="utf-8") as f:
        for o in out:
            f.write(json.dumps(o, ensure_ascii=False) + "\n")
    bilan = {k: f"{v} ({v / len(out):.1%})" for k, v in st.items()}
    bilan["mots (corps)"] = sum(o["mots_corps"] for o in out)
    (V2 / "structure.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1), encoding="utf-8")
    for k, v in bilan.items():
        print(f"  {k} : {v}")


if __name__ == "__main__":
    main()

"""Pipeline v2 : contrôle d'intégrité des étapes 1-2, au caractère près.

Règle : les scripts découpent, rangent et signalent ; ils ne réécrivent jamais le texte. Toute correction (mot,
ponctuation, recollage) revient au nettoyage, qui voit le document entier.

Pour chaque tome de la Correspondance, les caractères (espaces exceptés) du texte OCR brut — jusqu'à la table de
fin de volume, écartée volontairement — sont comparés à ceux de tout ce qui en sort : pages préliminaires, en-têtes,
destinataire, ligne de date, corps, signature, « par ordre », provenance, notes, résidus (tomes 1-28) ; pièces,
titres, sommaires, références, notes, résidus (tomes 29-32). Attendu : 0 caractère absent, 0 ajouté.

Gratuit. Lit data/v2/, écrit data/v2/integrite.json.
"""
from __future__ import annotations

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from v2_documents import FIN_TOME, FIN_VOLUME, paragraphes  # noqa: E402
from v2_oeuvres import FIN, SOMMAIRE_TOME  # noqa: E402

V2 = ROOT / "data" / "v2"


def car(textes) -> Counter:
    return Counter(c for t in textes if t for c in t if not c.isspace())


def main() -> None:
    docs = defaultdict(list)
    for l in open(V2 / "documents_struct.jsonl", encoding="utf-8"):
        d = json.loads(l)
        docs[d["tome"]].append(d)
    pre = {json.loads(l)["tome"]: json.loads(l)["paragraphes"] for l in open(V2 / "preliminaires.jsonl", encoding="utf-8")}
    oeuv = defaultdict(list)
    for l in open(V2 / "oeuvres.jsonl", encoding="utf-8"):
        d = json.loads(l)
        oeuv[d["tome"]].append(d)
    bilan, total = {}, Counter()
    for t in range(1, 33):
        p = paragraphes(t)
        if t <= 28:
            fin = next((i for i, x in enumerate(p) if (FIN_TOME.match(x) or FIN_VOLUME.match(x)) and i > len(p) * 0.6),
                       len(p))
            sortie = car(pre.get(t, []))
            for d in docs[t]:
                dest = d.get("destinataire") or ""
                dest = dest[len(d["titre"]):] if dest.startswith(d["titre"]) else dest   # le titre est dans l'en-tête
                sortie += car([d.get("entete"), dest, d.get("ligne_date"), d.get("corps"), d.get("signature"),
                               d.get("par_ordre"), d.get("provenance")] + (d.get("notes") or []) + (d.get("residus") or []))
        else:
            ism = max(k for k, x in enumerate(p) if k > len(p) * 0.7 and SOMMAIRE_TOME.search(x))
            fin = max(k for k in range(ism) if FIN.match(p[k]))
            sortie = Counter()
            for d in oeuv[t]:
                sortie += car([d.get("corps"), d.get("reference")] + d.get("sommaire", []) + d.get("notes", [])
                              + d.get("residus", []) + d.get("lignes_titre", []))
        brut = car(x for x in p[:fin] if x != "\f")
        absents, ajoutes = sum((brut - sortie).values()), sum((sortie - brut).values())
        bilan[t] = {"caracteres": sum(brut.values()), "absents": absents, "ajoutes": ajoutes}
        total.update(bilan[t])
        if absents or ajoutes:
            print(f"  tome {t} : {absents} absents, {ajoutes} ajoutés — exemples {list((brut - sortie).items())[:5]}")
    (V2 / "integrite.json").write_text(json.dumps({"total": total, "tomes": bilan}, indent=1), encoding="utf-8")
    print(f"32 tomes : {total['caracteres']} caractères ; {total['absents']} absents, {total['ajoutes']} ajoutés")


if __name__ == "__main__":
    main()

"""Pipeline v2 : 50 documents tirés au hasard (tomes 1 à 28) à vérifier à la main sur Gallica : le début et la fin
du document découpé doivent être ceux de la pièce imprimée. Écrit docs/V2_VERIFICATION_DECOUPAGE.md."""
from __future__ import annotations

import json
import random
import re
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))


def main() -> None:
    meta_src = (ROOT / "pipeline" / "napoleon_api.py").read_text(encoding="utf-8")
    arks = {int(t): a for t, a in re.findall(r"^\s*(\d+):\s*\{\"ark\": \"(\w+)\"", meta_src, re.M)}
    pages = json.loads((ROOT / "napoleon-corpus" / "metadata" / "gallica_pages.json").read_text(encoding="utf-8"))
    docs = [json.loads(l) for l in open(ROOT / "data" / "v2" / "documents_meta.jsonl", encoding="utf-8")]
    random.seed(2026)
    lot = sorted(random.sample(docs, 50), key=lambda d: d["numero"])
    lignes = ["# Vérification manuelle du découpage v2", "",
              "50 pièces tirées au hasard dans les tomes 1 à 28 (`scripts/v2_verification_manuelle.py`). Pour chacune,",
              "ouvrir le lien Gallica et vérifier que la pièce imprimée **commence** et **finit** comme indiqué",
              "(hors notes de bas de page). Noter ✅ ou ❌ dans la dernière colonne. Les pièces « numéro déduit » sont",
              "celles dont l'OCR avait perdu le numéro : à regarder en priorité.", "",
              "| N° | Tome | Destinataire | Date lue | Commence par | Finit par | Lien | OK ? |", "|---|---|---|---|---|---|---|---|"]
    for d in lot:
        mots = d["texte"].split()
        debut, fin = " ".join(mots[:10]), " ".join(mots[-10:])
        vue = pages.get(str(d["tome"]), {}).get(str(d["numero"]))
        mots_titre = " ".join(re.findall(r"[^\W\d_][\w'’-]*", d["titre"])[:3])
        url = f"https://gallica.bnf.fr/ark:/12148/{arks.get(d['tome'], '')}"
        url += (f"/f{vue}.image" if vue else ".texteImage") + ".r=" + urllib.parse.quote(mots_titre)
        cellule = lambda s: s.replace("|", "/").replace("\n", " ")
        lignes.append(f"| {d['numero']}{' (déduit)' if d.get('numero_deduit') else ''} | {d['tome']} | "
                      f"{cellule(d['titre'][:45])} | {d.get('date') or '—'} | {cellule(debut)} | {cellule(fin)} | "
                      f"[Gallica]({url}) | |")
    (ROOT / "docs" / "V2_VERIFICATION_DECOUPAGE.md").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"{len(lot)} pièces → docs/V2_VERIFICATION_DECOUPAGE.md ({sum(bool(d.get('numero_deduit')) for d in lot)} déduites)")


if __name__ == "__main__":
    main()

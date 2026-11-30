"""Construit napoleon-corpus/metadata/oeuvres_passages.json : les passages des Œuvres gardés pour la recherche,
avec leur épisode, leur date et leur importance (docs/STRATEGIE.md, étape 5).

On ne garde que les passages datés avec précision : la date trouvée par le script (scripts/enrich_oeuvres.py) et
la lecture du modèle (épisode choisi, ou date des faits racontés) tombent dans le même épisode. Les autres
(désaccord, aucune date du script, aucun épisode), et les textes qui ne sont pas de Napoléon (éditeur, tiers),
sont écartés : la recherche ne les propose plus. Les ouvrages rattachés en entier à un épisode
(oeuvres_sections.json, champ « episode » : Le Souper de Beaucaire, la Lettre à Buttafoco) sont gardés tels quels.

    python scripts/build_oeuvres_passages.py
"""
import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from enrich_oeuvres import DB, EPISODES, META, OUT, SECTIONS, episode_de  # noqa: E402

SORTIE = META / "oeuvres_passages.json"


def main():
    ids_ep = {e["id"] for e in EPISODES}
    passages, bilan = {}, Counter()
    for l in OUT.read_text(encoding="utf-8").splitlines():
        if not l.strip():
            continue
        r = json.loads(l)
        if r.get("auteur") != "napoleon":
            bilan["écarté : pas de Napoléon (" + str(r.get("auteur")) + ")"] += 1
            continue
        ep_script = episode_de(r["date_script"]) if r.get("date_script") else None
        evoquee = (r.get("date_evoquee") or "").strip()[:10]
        ep_evoquee = episode_de(evoquee) if evoquee[:4].isdigit() else None
        eps_modele = [e for e in r.get("episodes") or [] if e in ids_ep]
        if not ep_script:
            bilan["écarté : aucune date du script"] += 1
            continue
        if ep_script not in eps_modele and ep_script != ep_evoquee:
            bilan["écarté : script et modèle en désaccord"] += 1
            continue
        # La date la plus précise des deux, quand elles s'accordent sur l'épisode
        date = evoquee if ep_evoquee == ep_script and len(evoquee) >= len(r["date_script"]) else r["date_script"]
        passages[str(r["id"])] = {"episode": ep_script, "date": date, "importance": r.get("importance") or 2,
                                  "nature": "retrospectif" if str(r.get("nature", "")).startswith("r")
                                  else "contemporain", "type": r.get("type") or "autre",
                                  "resume": r.get("resume") or ""}
        bilan["gardé"] += 1

    conn = sqlite3.connect(DB)
    for cid, title in conn.execute("SELECT id, title FROM chunks"):
        sec = SECTIONS.get((title or "").strip(), {})
        if sec.get("episode") and not sec.get("editeur"):
            passages[str(cid)] = {"episode": sec["episode"], "date": sec.get("debut") or "",
                                  "date_redaction": sec.get("redaction") or "", "importance": 2,
                                  "nature": sec.get("nature") or "contemporain", "type": "recit", "resume": ""}
            bilan["gardé : ouvrage rattaché à un épisode"] += 1

    SORTIE.write_text(json.dumps({"_doc": __doc__.strip().splitlines()[0] + " Produit par "
                                  "scripts/build_oeuvres_passages.py.", "passages": passages},
                                 ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"{len(passages)} passages gardés")
    for k, n in bilan.most_common():
        print(f"  {k} : {n}")


if __name__ == "__main__":
    main()

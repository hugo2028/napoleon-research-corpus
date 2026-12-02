"""Pipeline v2, étape 3 : note une sortie de nettoyage sur l'échantillon de référence (docs/PIPELINE_V2.md, § 3).

Mesures (seuils du plan) :
- JSON valide (100 %) ;
- mots ajoutés, absents de l'original et des corrections attendues (< 0,5 % des mots de sortie) ;
- mots perdus, présents dans l'original mais nulle part dans la sortie, hors mots fautifs corrigés (< 1 %) ;
- erreurs d'OCR corrigées (≥ 90 %) : la forme attendue est dans la sortie et la forme fautive n'y est plus ;
- notes de l'éditeur séparées (≥ 90 %) : dans `notes_editeur` ou `provenance`, plus dans `texte` ;
- date exacte au jour (≥ 97 %), sur les pièces dont l'étalon donne un jour ;
- en plus, non bloquant : niveau de source, voix séparées (texte de Napoléon / d'un autre auteur).

Une sortie = un fichier JSON {id: réponse du modèle (texte brut ou objet)}.
Deux sorties de contrôle, sans modèle :
  --temoin identite : le texte tel quel (point de départ) ;
  --temoin etalon   : l'étalon appliqué à l'original (doit approcher 100 % : valide la notation elle-même).

Gratuit. Écrit le rapport dans data/v2/evaluations/<nom>.json.
"""
from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from v2_nettoyage import COLLECTIONS  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ECH = ROOT / "napoleon-corpus" / "metadata" / "v2_echantillon"
SORTIES = ROOT / "data" / "v2" / "evaluations"
SEUILS = {"json_valide": 1.0, "mots_ajoutes": 0.005, "mots_perdus": 0.01, "ocr_corrigees": 0.90,
          "notes_separees": 0.90, "dates_exactes": 0.97}


def plat(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def mots(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", plat(s))


def esp(s: str) -> str:
    return re.sub(r"\s+", " ", s or "").strip()


def textes(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, list):
        for x in v:
            yield from textes(x)
    elif isinstance(v, dict):
        for x in v.values():
            yield from textes(x)


def entree_brute(o: dict) -> str:
    """Tout le texte donné au modèle pour cette pièce."""
    return "\n".join(t for _, t in champs_entree(o))


def champs_entree(o: dict) -> list[tuple[str, str]]:
    """Le texte donné au modèle, champ par champ (sans les étiquettes internes des bulletins)."""
    orig = o["original"]
    out = []
    if not orig.get("destinataire") and o.get("titre"):
        out.append(("titre", o["titre"]))
    for k, v in orig.items():
        if k == "bloc_ordre":                                   # bulletins Pascal : le bloc entier, dans l'ordre
            out += [("corps", p) for p, _ in v]
        elif k in ("corps", "texte_editeur") and orig.get("bloc_ordre"):
            continue
        else:
            out += [(k, t) for t in textes(v)]
    return out


def liste(x) -> list:
    return [] if not x else ([x] if isinstance(x, str) else list(x))


METADONNEES = ("date", "date_preuve", "niveau", "auteur", "doutes", "journal")   # écrits par le modèle : hors comptage des mots


def temoin(o: dict, r: dict, sorte: str) -> dict:
    ch = champs_entree(o)
    pris = lambda *ks: [t for k, t in ch if k in ks]
    autres = [t for k, t in ch if k not in ("destinataire", "titre", "ligne_date", "signature", "provenance", "notes",
                                             "reference")]
    sortie = {"en_tete": {"destinataire": " ".join(pris("destinataire", "titre")) or None,
                          "ligne_date": " ".join(pris("ligne_date")) or None},
              "texte": "\n".join(autres), "signature": " ".join(pris("signature")) or None,
              "provenance": " ".join(pris("provenance", "reference")) or None,
              "notes_editeur": pris("notes"), "autres_auteurs": [],
              "date": o["attendu"]["date"], "niveau": o["attendu"]["niveau"], "doutes": []}
    if sorte == "etalon":
        def corrige(s):
            for c in r["corrections_ocr"]:
                s = (s or "").replace(c["ocr"], c["attendu"] or "")
            return s
        sortie["texte"] = corrige(sortie["texte"])
        sortie["en_tete"] = {k: corrige(v) for k, v in sortie["en_tete"].items()}
        sortie["provenance"] = corrige(sortie["provenance"])
        sortie["signature"] = corrige(sortie["signature"])
        for n in r["notes_a_separer"]:
            sortie["texte"] = sortie["texte"].replace(n, "")
            if not any(esp(n)[:40] in esp(x) for x in sortie["notes_editeur"] + [sortie["provenance"] or ""]):
                sortie["notes_editeur"].append(n)
        for a in liste(r.get("texte_autre_auteur")):
            sortie["texte"] = sortie["texte"].replace(a, "")
            sortie["autres_auteurs"].append({"auteur": "autre", "texte": a})
        sortie["date"], sortie["niveau"] = r["date"], r["niveau"]
    return sortie


def lire(reponse) -> dict | None:
    if isinstance(reponse, dict):
        return reponse
    try:
        m = re.search(r"\{.*\}", reponse or "", re.S)
        return json.loads(m.group(0)) if m else None
    except (json.JSONDecodeError, TypeError):
        return None


def noter(echantillon: list[dict], reference: dict, sorties: dict) -> dict:
    c = Counter()
    details = []
    for o in echantillon:
        r = reference[o["id"]]
        s = lire(sorties.get(o["id"]))
        c["documents"] += 1
        if s is None:
            details.append({"id": o["id"], "json": "invalide"})
            continue
        c["json_valide"] += 1
        sans_meta = {k: v for k, v in s.items() if k not in METADONNEES}
        if isinstance(sans_meta.get("autres_auteurs"), list):   # l'étiquette « auteur » est une métadonnée, pas du texte
            sans_meta["autres_auteurs"] = [x.get("texte") if isinstance(x, dict) else x
                                           for x in sans_meta["autres_auteurs"]]
        avec_lieu = "\n".join(textes(sans_meta))                # pour les pertes : le lieu peut n'être que là
        if isinstance(sans_meta.get("en_tete"), dict):          # pour les ajouts : « lieu » répète la ligne de date
            sans_meta["en_tete"] = {k: v for k, v in sans_meta["en_tete"].items() if k != "lieu"}
        tout = "\n".join(textes(sans_meta))
        texte = s.get("texte") or ""
        attendus = Counter(w for x in r["corrections_ocr"] for w in mots(x["attendu"] or ""))
        fautifs = Counter(w for x in r["corrections_ocr"] for w in mots(x["ocr"]))
        # le contexte donné au modèle (collection, titre) peut être repris sans être un ajout
        contexte = Counter(mots(COLLECTIONS.get(o["source"], "") + " " + (o.get("titre") or "")
                                  + " sans rapport avec cette pièce"))   # mention demandée par la consigne
        entree, sortie = Counter(mots(entree_brute(o))), Counter(mots(tout))
        ajoutes = sortie - entree - attendus - contexte
        perdus = entree - Counter(mots(avec_lieu)) - fautifs
        tok = mots(tout)
        seq = " " + " ".join(tok) + " "
        c["mots_sortie"] += sum(sortie.values())
        c["mots_entree"] += sum(entree.values())
        c["ajoutes"] += sum(ajoutes.values())
        c["perdus"] += sum(perdus.values())
        d = {"id": o["id"], "categorie": o["categorie"], "ajoutes": sum(ajoutes.values()), "perdus": sum(perdus.values())}
        rates = []
        for x in r["corrections_ocr"]:
            c["ocr_total"] += 1
            # forme attendue présente (mots à la suite, sans tenir compte des capitales, accents et tirets) ;
            # forme fautive absente (telle quelle, sauf si elle est contenue dans la forme attendue)
            bon = (" " + " ".join(mots(x["attendu"])) + " ") in seq if mots(x["attendu"] or "") else True
            reste = esp(x["ocr"]).lower() in esp(tout).lower() and \
                esp(x["ocr"]).lower() not in esp(x["attendu"] or "").lower()
            if bon and not reste:
                c["ocr_ok"] += 1
            else:
                rates.append(x["ocr"])
        d["ocr_ratees"] = rates
        hors_texte = " " + " ".join(mots(" ".join(textes([s.get("notes_editeur"), s.get("provenance"),
                                                             s.get("signature")])))) + " "
        dans_texte = " " + " ".join(mots(texte)) + " "
        for n in r["notes_a_separer"]:
            c["notes_total"] += 1
            cle = " " + " ".join(mots(n)[:8]) + " "              # les 8 premiers mots, ponctuation ignorée
            if cle in hors_texte and cle not in dans_texte:
                c["notes_ok"] += 1
            else:
                d.setdefault("notes_ratees", []).append(n[:60])
        if r["date"] and len(r["date"]) == 10:
            c["dates_total"] += 1
            if s.get("date") == r["date"]:
                c["dates_ok"] += 1
            else:
                d["date"] = f"{s.get('date')} ≠ {r['date']}"
        c["niveau_total"] += 1
        c["niveau_ok"] += s.get("niveau") == r["niveau"]
        for a in liste(r.get("texte_autre_auteur")):
            c["voix_total"] += 1
            autres = esp(" ".join(textes(s.get("autres_auteurs"))))
            c["voix_ok"] += esp(a)[:50] in autres and esp(a)[:50] not in esp(texte)
        for a in liste(r.get("texte_napoleon")):
            c["voix_total"] += 1
            c["voix_ok"] += esp(a)[:50] in esp(texte)
        details.append(d)
    pct = lambda a, b: round(c[a] / c[b], 4) if c[b] else None
    mesures = {"json_valide": pct("json_valide", "documents"), "mots_ajoutes": pct("ajoutes", "mots_sortie"),
               "mots_perdus": pct("perdus", "mots_entree"), "ocr_corrigees": pct("ocr_ok", "ocr_total"),
               "notes_separees": pct("notes_ok", "notes_total"), "dates_exactes": pct("dates_ok", "dates_total"),
               "niveau_exact": pct("niveau_ok", "niveau_total"), "voix_separees": pct("voix_ok", "voix_total")}
    verdict = {k: (mesures[k] is not None and (mesures[k] <= v if k.startswith("mots_") else mesures[k] >= v))
               for k, v in SEUILS.items()}
    return {"mesures": mesures, "seuils": SEUILS, "passe": verdict, "tous_les_seuils": all(verdict.values()),
            "comptes": dict(c), "details": details}


def main() -> None:
    ap = argparse.ArgumentParser()
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--sortie", help="fichier JSON {id: réponse}")
    g.add_argument("--temoin", choices=["identite", "etalon"])
    args = ap.parse_args()
    echantillon = json.loads((ECH / "echantillon.json").read_text(encoding="utf-8"))
    reference = {r["id"]: r for r in json.loads((ECH / "reference.json").read_text(encoding="utf-8"))}
    if args.temoin:
        sorties = {o["id"]: temoin(o, reference[o["id"]], args.temoin) for o in echantillon}
        nom = f"temoin_{args.temoin}"
    else:
        sorties = json.loads(Path(args.sortie).read_text(encoding="utf-8"))
        nom = Path(args.sortie).stem
    rapport = noter(echantillon, reference, sorties)
    SORTIES.mkdir(parents=True, exist_ok=True)
    (SORTIES / f"{nom}.json").write_text(json.dumps(rapport, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{nom} :")
    for k, v in rapport["mesures"].items():
        seuil = SEUILS.get(k)
        etat = "" if seuil is None else ("  ok" if rapport["passe"][k] else f"  ÉCHEC (seuil {seuil})")
        print(f"  {k:15s} {v}{etat}")


if __name__ == "__main__":
    main()

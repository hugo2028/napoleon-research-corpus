"""Pipeline v2, étape 3, préparation : l'échantillon de référence (docs/PIPELINE_V2.md, § 3).

60 documents tirés (graine fixe) pour couvrir les cas difficiles, chacun dans une seule catégorie :
lettres courtes, longues, bulletins, ordres à tableaux, proclamations, pièces à notes de l'éditeur, OCR très abîmé,
dates républicaines, « par ordre », numéros déduits, dates douteuses, pièces retrouvées chez Panckoucke (texte
relu), Œuvres de Sainte-Hélène (dictées, témoins, captivité), complément des bulletins, recueils, texte déjà propre
(Panckoucke seul, pour vérifier que le nettoyage n'abîme pas un texte juste), Libri. Les tomes 1, 10, 15, 22, 28 et 32
sont couverts.

Pour chaque document, une pré-annotation, à relire avant de servir d'étalon :
- `corrections_ocr` : quand la pièce existe chez Panckoucke, les mots qui diffèrent, alignés mot à mot (texte relu
  d'une autre édition : une variante d'édition n'est pas une faute d'OCR, d'où la relecture) ; sinon les mots
  inconnus du lexique (mots du texte relu de Panckoucke + mots vus au moins 3 fois dans le corpus) ;
- `date_attendue`, `niveau_attendu`, `notes_attendues` : reprises des étapes 1-2, à confirmer.

Gratuit. Écrit napoleon-corpus/metadata/v2_echantillon/echantillon.json (versionné).
"""
from __future__ import annotations

import json
import random
import re
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V2 = ROOT / "data" / "v2"
SORTIE = ROOT / "napoleon-corpus" / "metadata" / "v2_echantillon"
GRAINE = 1769
MOT = re.compile(r"[A-Za-zÀ-ÿœŒæÆ0-9'’-]+")


def plat(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def mots_g(s):
    return re.findall(r"[a-z]{2,}", plat(s or ""))


def grams(ws):
    return {hash(" ".join(ws[i:i + 4])) for i in range(len(ws) - 3)}


def charger(fn):
    return [json.loads(l) for l in open(V2 / fn, encoding="utf-8")]


def main() -> None:
    corr = charger("documents_struct.jsonl")
    oeuv, bull, rec, pan, opus = (charger(f) for f in ("oeuvres.jsonl", "bulletins_complement.jsonl",
                                                       "recueils.jsonl", "panckoucke.jsonl", "opuscules.jsonl"))
    # lexique : texte relu + mots fréquents du corpus
    freq = Counter()
    for d in corr + oeuv:
        freq.update(plat(w) for w in MOT.findall(d["corps"]))
    lex = {w for w, n in freq.items() if n >= 3}
    for d in pan:
        lex.update(plat(w) for w in MOT.findall(d["corps"]))

    def suspects(texte: str) -> list[str]:
        return [w for w in MOT.findall(texte) if re.search(r"[A-Za-zÀ-ÿ]", w) and plat(w) not in lex]

    # pièces Panckoucke relues, indexées par groupes de 4 mots
    index = {}
    for d in pan:
        if d["etat"] == "déjà dans la v2":
            for g in grams(mots_g(d["corps"])):
                index.setdefault(g, d["id"])
    pan_par_id = {d["id"]: d for d in pan}

    def jumelle(texte: str):
        g = grams(mots_g(texte))
        c = Counter(index[x] for x in g if x in index)
        if not c:
            return None
        pid, n = c.most_common(1)[0]
        return pid if n / max(1, len(g)) >= 0.5 else None

    for d in corr:
        toks = MOT.findall(d["corps"])
        d["_abime"] = len(suspects(d["corps"])) / max(1, len(toks))
        d["_chiffres"] = sum(1 for t in toks if re.fullmatch(r"\d[\d.,]*", t)) / max(1, len(toks))

    rnd = random.Random(GRAINE)
    pris, choix = set(), []

    def tirer(cat: str, cands: list[dict], n: int, src: str):
        cands = [c for c in cands if c["id"] not in pris]
        rnd.shuffle(cands)
        for c in cands[:n]:
            pris.add(c["id"])
            choix.append((cat, src, c))

    seuil_abime = sorted(d["_abime"] for d in corr)[int(len(corr) * 0.95)]
    t = lambda d, *m: any(re.search(x, d.get("titre") or d.get("destinataire") or "", re.I) for x in m)
    tirer("OCR très abîmé", [d for d in corr if d["_abime"] >= seuil_abime and 80 <= d["mots_corps"] <= 1500], 6, "corr")
    tirer("bulletin", [d for d in corr if t(d, r"BULLETIN") and d["mots_corps"] <= 3000], 4, "corr")
    tirer("proclamation", [d for d in corr if t(d, r"PROCLAMATION")], 4, "corr")
    tirer("ordre à tableaux", [d for d in corr if d["_chiffres"] >= 0.08 and 100 <= d["mots_corps"] <= 2500], 4, "corr")
    tirer("notes de l'éditeur", [d for d in corr if d["notes"] and d["mots_corps"] <= 1500], 5, "corr")
    tirer("date républicaine", [d for d in corr if d.get("date_source") == "républicain"
                                 or (d.get("date_texte") or "").lower().find(" an ") >= 0], 5, "corr")
    tirer("par ordre", [d for d in corr if d.get("par_ordre")], 2, "corr")
    tirer("numéro déduit", [d for d in corr if d.get("numero_deduit")], 2, "corr")
    tirer("date douteuse", [d for d in corr if not d.get("date") or d.get("date_hors_suite") or d.get("date_conflit")], 3,
          "corr")
    tirer("longue (> 2 000 mots)", [d for d in corr if 2000 < d["mots_corps"] <= 6000], 4, "corr")
    tirer("courte (< 60 mots)", [d for d in corr if 8 <= d["mots_corps"] < 60], 5, "corr")
    # pièces avec texte relu chez Panckoucke (corrections objectives)
    jum = []
    for d in rnd.sample([d for d in corr if d["id"] not in pris and 60 <= d["mots_corps"] <= 800 and d["tome"] <= 25],
                        600):
        p = jumelle(d["corps"])
        if p:
            d["_jumelle"] = p
            jum.append(d)
        if len(jum) >= 12:
            break
    tirer("texte relu disponible (Panckoucke)", jum, 4, "corr")
    # tomes à couvrir
    for tome in (1, 10, 15, 22, 28):
        if not any(s == "corr" and c["tome"] == tome for _, s, c in choix):
            tirer(f"tome {tome}", [d for d in corr if d["tome"] == tome and 40 <= d["mots_corps"] <= 1200], 1, "corr")
    # autres sources
    tirer("Sainte-Hélène, dictée", [d for d in oeuv if d["niveau"] == 2 and 800 <= d["mots_corps"] <= 3000], 3, "oeuvres")
    tirer("Sainte-Hélène, témoin", [d for d in oeuv if d["niveau"] == 3 and 150 <= d["mots_corps"] <= 1500], 2, "oeuvres")
    tirer("Sainte-Hélène, captivité", [d for d in oeuv if d["niveau"] == 1 and 100 <= d["mots_corps"] <= 1500], 1,
          "oeuvres")
    tirer("bulletins (Pascal)", [d for d in bull if 100 <= d["mots_corps"] <= 2000], 2, "bulletins")
    tirer("recueil de lettres", [d for d in rec if 40 <= d["mots_corps"] <= 1500], 2, "recueils")
    tirer("texte déjà propre (Panckoucke)", [d for d in pan if d["etat"] == "nouveau" and 80 <= d["mots_corps"] <= 1200],
          1, "panckoucke")
    tirer("écrit de jeunesse (Libri)", [d for d in opus if d["id"].startswith("libri") and d["niveau"] == 1], 1,
          "opuscules")
    reste = 60 - len(choix)
    if reste > 0:
        tirer("complément", [d for d in corr if 40 <= d["mots_corps"] <= 1500], reste, "corr")

    # échantillon figé : une fois tiré, il ne change plus quand les étapes 1-2 sont corrigées (le contenu de chaque
    # document est relu à jour) ; seul un document disparu est remplacé, dans sa catégorie
    fige = SORTIE / "ids.json"
    if fige.exists():
        tous = {d["id"]: (s, d) for s, ds in (("corr", corr), ("oeuvres", oeuv), ("bulletins", bull),
                                               ("recueils", rec), ("panckoucke", pan), ("opuscules", opus))
                for d in ds}
        tires = {c["id"]: (cat, s, c) for cat, s, c in choix}
        nouveau = []
        for x in json.loads(fige.read_text(encoding="utf-8")):
            if x["id"] in tous:
                s, d = tous[x["id"]]
                if x["categorie"].startswith("texte relu"):
                    d["_jumelle"] = jumelle(d["corps"])
                nouveau.append((x["categorie"], s, d))
            else:
                rempl = next(((cat, s, c) for cat, s, c in choix if cat == x["categorie"]
                              and c["id"] not in {n[2]["id"] for n in nouveau} and c["id"] not in tous), None) \
                    or next(((cat, s, c) for cat, s, c in choix if cat == x["categorie"]
                             and c["id"] not in {n[2]["id"] for n in nouveau}), None)
                print(f"  {x['id']} a disparu ; remplacé par {rempl[2]['id'] if rempl else '—'}")
                if rempl:
                    nouveau.append(rempl)
        choix = nouveau
    else:
        fige.write_text(json.dumps([{"id": c["id"], "categorie": cat, "source": s} for cat, s, c in choix],
                                   ensure_ascii=False, indent=1), encoding="utf-8")

    out = []
    for k, (cat, src, d) in enumerate(choix, 1):
        corps = d["corps"]
        ann = {"corrections_ocr": [], "methode_corrections": None}
        pid = d.get("_jumelle")
        if pid:
            ref = pan_par_id[pid]["corps"]
            a, b = MOT.findall(corps), MOT.findall(ref)
            sm = SequenceMatcher(None, [plat(x) for x in a], [plat(x) for x in b], autojunk=False)
            for op, i1, i2, j1, j2 in sm.get_opcodes():
                if op == "replace" and i2 - i1 <= 2 and j2 - j1 <= 2:
                    ann["corrections_ocr"].append({"ocr": " ".join(a[i1:i2]), "attendu": " ".join(b[j1:j2]),
                                                   "contexte": " ".join(a[max(0, i1 - 4):i2 + 4])})
            ann["methode_corrections"] = f"alignement sur le texte relu de Panckoucke ({pid}) — à relire"
            ann["texte_relu"] = {"id": pid, "corps": ref}
        else:
            vus = set()
            toks = MOT.findall(corps)
            for i, w in enumerate(toks):
                if re.search(r"[A-Za-zÀ-ÿ]", w) and plat(w) not in lex and w not in vus:
                    vus.add(w)
                    ann["corrections_ocr"].append({"ocr": w, "attendu": None,
                                                   "contexte": " ".join(toks[max(0, i - 5):i + 6])})
            ann["methode_corrections"] = "mots inconnus du lexique — correction à établir à la relecture"
        out.append({
            "n": k, "id": d["id"], "categorie": cat, "source": src, "tome": d.get("tome"),
            "numero": d.get("numero"), "titre": d.get("titre") or d.get("destinataire") or d.get("intitule"),
            "ligne_date": d.get("ligne_date") or d.get("date_ligne"), "date_texte": d.get("date_texte"),
            "mots_corps": d.get("mots_corps") or len(corps.split()),
            "original": {k2: d.get(k2) for k2 in ("destinataire", "ligne_date", "corps", "signature", "par_ordre",
                                                   "provenance", "notes", "sommaire", "reference", "texte_editeur",
                                                   "contexte_editeur", "bloc_ordre") if d.get(k2)},
            "attendu": {"date": d.get("date"), "date_source_v2": d.get("date_source"),
                        "niveau": d.get("niveau", 1 if src == "corr" and not d.get("par_ordre") else None),
                        "auteur": d.get("auteur") or ("par ordre (état-major)" if d.get("par_ordre") else None),
                        "notes": d.get("notes") or [], **ann},
            "relu": False,
        })
    SORTIE.mkdir(parents=True, exist_ok=True)
    (SORTIE / "echantillon.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    cats = Counter(o["categorie"] for o in out)
    print(f"{len(out)} documents, {sum(o['mots_corps'] for o in out)} mots")
    for c, n in cats.items():
        print(f"  {c} : {n}")
    print("tomes :", sorted(Counter(o["tome"] for o in out if o["source"] in ("corr", "oeuvres")).items()))


if __name__ == "__main__":
    main()

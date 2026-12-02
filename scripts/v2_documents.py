"""Pipeline v2, étape 1 (docs/PIPELINE_V2.md) : découpage des tomes 1 à 28 de la Correspondance en documents
entiers, depuis le texte OCR de chaque tome (napoleon-corpus/sources/correspondances/32 tomes/*.html).

Un document commence à un en-tête numéroté, sous l'une de ses formes :
    « 1. » puis « AU COMITÉ DE SALUT PUBLIC. »          (numéro seul, destinataire au paragraphe suivant)
    « 12871. — NOTE POUR LE CONSEIL D'ÉTAT. »             (numéro — titre)
    « 21779. ALLOCUTION A L'ARMÉE »                       (numéro TITRE)
avec les numéros abîmés par l'OCR (« 19.61. », « 1048..— », « i5 »). Les listes numérotées à l'intérieur d'une
lettre (« 1. BATTERIE DES SANS-CULOTTES ») sont écartées en ne gardant que la plus longue suite croissante de
numéros du tome. La préface et la table de fin de tome sont exclues.

Gratuit (règles). Écrit data/v2/documents.jsonl et data/v2/decoupage.json (contrôles par tome).

Usage :
    python scripts/v2_documents.py
"""
from __future__ import annotations

import bisect
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "napoleon-corpus" / "sources" / "correspondances" / "32 tomes"
SORTIE = ROOT / "data" / "v2"
TOMES = range(1, 29)

CHIFFRES_OCR = str.maketrans({"i": "1", "l": "1", "I": "1", "o": "0", "O": "0", "T": "7", "G": "6", "S": "5",
                              "B": "8", "Z": "2", "J": "1"})
# En-tête « [numéro plus ou moins lisible] — DESTINATAIRE » : « 2034G. — AU PRINCE… », « •20355. —AU… »,
# « 1/i/JOO. - ÂU GÉNÉRAL CLARKE, … Saint-Cloud, 24 octobre 1808. » (la date parfois collée)
TIRET = re.compile(r"^[•·*'‘\s]*(?P<num>[\dIilOoTtGSBZJ/: ]{2,9}?)\s*[.,A]{0,3}\s*[—–-]+\s*(?P<titre>.{4,})$")
EN_TETE = re.compile(r"^(?P<num>[\dIilOoT](?:[\dIilOoT.,\s]{0,7}[\dIilOoT])?)\s*[.,]+\s*"
                     r"(?:(?P<tiret>[—–-]+)\s*(?P<titre1>.*)|(?P<titre2>[A-ZÀ-Ü][A-ZÀ-Ü'’ ,.()-]{3,}.*))?$")
# « TABLE DES PIÈCES CONTENUES DANS CE VOLUME. », « TABLE ANALYTIQU E DI: TOME XXI. », « TABLE » seul (majuscules)
FIN_VOLUME = re.compile(r"^\s*FIN\s+DU\s+.{0,30}VOLUME", re.I)
FIN_TOME = re.compile(r"^\s*TABLE\s*(?:DES\b|ANALYTIQ|CHRONOLOG|GÉNÉRAL|ALPHAB|\.?\s*$)")
COLLE = re.compile(r"^(?P<avant>.*\))\s*(?P<entete>[\dIilO]{2,5}\s*\.\s*(?:[—–-].*)?)$")
MOIS = (r"(?:janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|septembre|octobre|novembre|décembre|"
        r"decembre|vendémiaire|brumaire|frimaire|nivôse|pluviôse|ventôse|germinal|floréal|prairial|messidor|"
        r"thermidor|fructidor)")
LIGNE_DATE = re.compile(r"\b\d{1,2}\S{0,3}\s+" + MOIS + r"\b.{0,40}(1[78]\d\d|an\s+[IVXivxlnmu]+)", re.I)
DESTINATAIRE = re.compile(r"^(?:AU|AUX|A|À)\s+[A-ZÀ-Ü][A-ZÀ-Ü'’ ,.()-]{6,}")
# Ligne de provenance qui clôt presque chaque pièce de l'édition
PROVENANCE = re.compile(r"^\(?\s*(?:Dépôt de la guerre|Archives?\s+(?:de l'Emp|des affaires|nationales|de la)|"
                        r"En minute aux Arch|D'après (?:la minute|l'original|la copie|une copie)|Comm(?:uniqu[ée]e?)?\.? par|"
                        r"Extrait du Moniteur|Mémoires de Napoléon|Collection |Bibliothèque |Moniteur du)", re.I)
SIGNATURE = re.compile(r"^(?:NAPOLÉON|NAPOLEON|BONAPARTE|BUONAPARTE|BroNAPARTE|N\.|B\.)\s*\.?$")
NOTE_BAS = re.compile(r"^\d{1,2}\s+\S")
TITRE_SUIVANT = re.compile(r"^(?:AU|AUX|A|À|ORDRE|NOTE|DÉCRET|DECRET|ARRÊTÉ|ARRETE|PROCLAMATION|DÉCISION|DECISION|"
                           r"MESSAGE|LETTRE|INSTRUCTION|RAPPORT|ALLOCUTION|DISCOURS|BULLETIN|[IVXL]+e?\s+BULLETIN|"
                           r"OBSERVATIONS|NOTES|PROJET|CONVENTION|QUESTIONS|EXTRAIT|RÉPONSE|REPONSE|DICTÉE|ADRESSE)\b")


def paragraphes(tome: int) -> list[str]:
    raw = (SOURCES / f"correspondance_{tome}.html").read_text(encoding="utf-8", errors="replace")
    corps = raw[raw.find("<body"):] if "<body" in raw else raw
    out = []
    for bloc in re.findall(r"<p>(.*?)</p>|(<hr>)", corps, re.S):
        if bloc[1]:
            out.append("\f")                                   # saut de page
        else:
            t = html.unescape(re.sub(r"<[^>]+>", "", bloc[0])).replace("\xa0", " ").strip()
            if not t:
                continue
            m = COLLE.match(t)
            if m and len(t) < 260:                             # « (En minute aux Arch. de l'Emp.) 10557. »
                out += [m.group("avant").strip(), m.group("entete").strip()]
            else:
                out.append(t)
    return out


def lire_numero(s: str) -> str:
    """« 1/1339 » → 14339 et « 142/i6 » → 14246 (« /i », « /1 » : un 4) ; « 1425/4 » → 14254 (« / » seul : parasite) ;
    « 1418lt » → 14184 (« lt » : un 4, comme dans « 180lt »)."""
    s = re.sub(r"/[i1l]", "4", s).replace("lt", "4").replace("/", "")
    return s.translate(CHIFFRES_OCR)


def candidats(paras: list[str]) -> list[dict]:
    out = []
    for i, p in enumerate(paras):
        if p == "\f" or len(p) > 400:
            continue
        p = re.sub(r"^\W{1,4}(?=[\dIilO]{3})", "", p)          # parasites : « ■9904. — », « <9793. — », « -: 5718. — »
        p = re.sub(r"^[lIij]\s+(?=\d{4})", "", p)                # « l 14183. — A JOSEPH… »
        p = re.sub(r"^(\d{1,4})[:-](\d)", r"\1\2", p)           # « 15-489. — ORDRES. », « 15:88. — A JÉRÔME »
        t = TIRET.match(p)
        if t and TITRE_SUIVANT.match(t.group("titre").replace("Â", "A").lstrip(" .")):
            brut = re.sub(r"\D", "", lire_numero(t.group("num")))
            out.append({"i": i, "suite": i + 1, "num": int(brut) if 1 <= len(brut) <= 5 else -1,
                        "titre": t.group("titre").strip(), "tiret": True})
            continue
        if len(p) > 180:
            continue
        m = EN_TETE.match(p)
        if not m:
            continue
        num = re.sub(r"\D", "", lire_numero(m.group("num")))
        if not num or len(num) > 5:
            continue
        titre = (m.group("titre1") or m.group("titre2") or "").strip(" -—–")
        suite = i + 1
        if not titre:                                          # numéro seul : le titre est au paragraphe suivant
            j = i + 1
            while j < len(paras) and paras[j] == "\f":
                j += 1
            if j < len(paras) and TITRE_SUIVANT.match(paras[j]):
                titre, suite = paras[j], j + 1
            elif m.group("tiret") is None:
                continue                                       # « 3. » isolé sans titre : pas un en-tête
        elif m.group("titre2") and not TITRE_SUIVANT.match(titre):
            continue                                           # « 1. BATTERIE DES … » : article d'une liste
        out.append({"i": i, "suite": suite, "num": int(num), "titre": titre})
    return out


def plus_longue_suite(cands: list[dict]) -> list[dict]:
    """Plus longue sous-suite strictement croissante des numéros (en-têtes vrais, dans l'ordre du tome)."""
    fins, idx, prec = [], [], [-1] * len(cands)
    for k, c in enumerate(cands):
        p = bisect.bisect_left(fins, c["num"])
        if p == len(fins):
            fins.append(c["num"])
            idx.append(k)
        else:
            fins[p] = c["num"]
            idx[p] = k
        prec[k] = idx[p - 1] if p else -1
    k, out = idx[-1] if idx else -1, []
    while k >= 0:
        out.append(cands[k])
        k = prec[k]
    return out[::-1]


def decouper(tome: int, avant: int | None = None, apres: int | None = None) -> tuple[list[dict], dict]:
    """`avant` : dernier numéro du tome précédent, `apres` : premier du suivant (bornes de la numérotation)."""
    paras = paragraphes(tome)
    fin = next((i for i, p in enumerate(paras) if (FIN_TOME.match(p) or FIN_VOLUME.match(p)) and i > len(paras) * 0.6),
               len(paras))
    paras = paras[:fin]
    cands = candidats(paras)
    for c in cands:                                   # un numéro hors des bornes du tome est un numéro mal lu
        if (avant is not None and c["num"] <= avant) or (apres is not None and c["num"] >= apres):
            c["num"] = -1
    garde = plus_longue_suite([c for c in cands if c["num"] >= 0])
    while len(garde) > 2 and garde[1]["num"] - garde[0]["num"] > 200:       # faux premier en-tête
        garde.pop(0)
    while len(garde) > 2 and garde[-1]["num"] - garde[-2]["num"] > 200:     # faux dernier en-tête
        garde.pop()
    # Lettres dont l'OCR a perdu le numéro : un destinataire en capitales suivi d'une ligne de lieu et de date, au
    # milieu d'un document ; numérotées seulement si leur nombre égale celui des numéros manquants du trou
    ajouts, signales = [], 0
    gardes_i = {c["i"] for c in garde}
    # en-têtes « numéro — DESTINATAIRE » écartés de la suite (numéro illisible ou mal lu) : sûrs, rangés d'abord
    rejetes = [c for c in cands if c.get("tiret") and c["i"] not in gardes_i]
    # bornes virtuelles : fin du tome précédent (avant le premier en-tête) et début du suivant (après le dernier)
    debut = [{"num": avant, "i": -1, "suite": 0, "virtuel": "debut"}] if avant is not None and garde else []
    finv = [{"num": apres, "i": len(paras), "suite": len(paras), "virtuel": "fin"}] if apres is not None and garde else []
    suite_complete = debut + garde + finv
    for a, b in zip(suite_complete, suite_complete[1:]):
        trou = b["num"] - a["num"] - 1
        if trou <= 0:
            continue
        surs = [c["i"] for c in rejetes if a["i"] < c["i"] < b["i"]]
        if a.get("virtuel") == "debut":              # avant le premier en-tête : préface ; seuls les en-têtes sûrs
            if len(surs) == trou:
                for k, j in enumerate(surs, 1):
                    ajouts.append({"i": j, "suite": j + 1, "num": a["num"] + k, "titre": paras[j], "sans_numero": True})
            continue
        internes = []
        for j in range(a["suite"] + 2, b["i"]):
            if j in surs:
                continue
            prec = next((q for q in range(j - 1, a["i"], -1) if paras[q] != "\f"), None)
            if prec is not None and (prec in surs or prec == a["i"]):
                continue                                    # « … ROI D'ESPAGNE, » | « À VITORIA. » : suite d'en-tête
            if DESTINATAIRE.match(paras[j]) and len(paras[j]) < 200:
                apres = [q for q in paras[j + 1:j + 4] if q != "\f"]
                if (apres and LIGNE_DATE.search(apres[0])) or LIGNE_DATE.search(paras[j]):
                    internes.append(j)
        if len(surs) == trou:
            internes = surs
        elif len(surs) + len(internes) == trou:
            internes = sorted(surs + internes)
        if len(internes) != trou:
            # fins de pièce : ligne de provenance (puis signature) suivie d'un vrai texte, pas d'une note de bas de page
            for motif in (PROVENANCE, SIGNATURE):
                coupes = []
                for j in range(a["suite"], b["i"] - 1):
                    if not motif.match(paras[j]):
                        continue
                    k = j + 1
                    while k < b["i"] and (paras[k] == "\f" or PROVENANCE.match(paras[k]) or NOTE_BAS.match(paras[k])
                                          or SIGNATURE.match(paras[k])):
                        k += 1
                    reste = sum(len(q.split()) for q in paras[k:b["i"]] if q != "\f")
                    if k < b["i"] and reste >= 25 and (not coupes or k > coupes[-1]):
                        coupes.append(k)
                if len(coupes) == trou:
                    internes = coupes
                    break
        if len(internes) == trou:
            for k, j in enumerate(internes, 1):
                ajouts.append({"i": j, "suite": j + 1, "num": a["num"] + k, "titre": paras[j], "sans_numero": True})
        elif internes:
            signales += 1
    garde = sorted(garde + ajouts, key=lambda c: c["i"])
    docs = []
    for a, b in zip(garde, garde[1:] + [None]):
        corps = [p for p in paras[a["suite"]:(b["i"] if b else len(paras))]]
        texte = "\n".join(p for p in corps if p != "\f")
        docs.append({"id": f"corr-{tome:02d}-{a['num']:05d}", "tome": tome, "numero": a["num"], "titre": a["titre"],
                     "entete": "\n".join(p for p in paras[a["i"]:a["suite"]] if p != "\f") if a["i"] >= 0 else "",
                     "texte": texte, "mots": len(texte.split()), "pages": corps.count("\f") + 1,
                     **({"numero_deduit": True} if a.get("sans_numero") else {})})
    nums = [d["numero"] for d in docs]
    attendus = set(range(nums[0], nums[-1] + 1)) if nums else set()
    manquants = sorted(attendus - set(nums))
    stats = {"tome": tome, "documents": len(docs), "premier": nums[0] if nums else None,
             "dernier": nums[-1] if nums else None, "attendus": len(attendus), "manquants": len(manquants),
             "taux": round(len(nums) / len(attendus), 4) if attendus else 0, "exemples_manquants": manquants[:15],
             "plus_long": max(docs, key=lambda d: d["mots"])["id"] if docs else None,
             "mots_max": max((d["mots"] for d in docs), default=0), "table_exclue_au_paragraphe": fin,
             "numeros_deduits": len(ajouts), "trous_douteux": signales}
    # pages préliminaires (notice Gallica, titre, préface) : gardées à part, hors des lettres
    debut = garde[0]["i"] if garde else len(paras)
    stats["_preliminaires"] = [p for p in paras[:max(0, debut)] if p != "\f"]
    return docs, stats


def main() -> None:
    SORTIE.mkdir(parents=True, exist_ok=True)
    toutes, bilan = [], []
    # premier passage : bornes de chaque tome ; second : découpage borné par les tomes voisins
    bornes, dernier = {}, None
    for t in TOMES:                                   # dans l'ordre : chaque tome commence après le précédent
        _, st0 = decouper(t, avant=dernier)
        bornes[t] = (st0["premier"], st0["dernier"])
        dernier = st0["dernier"]
    for t in TOMES:
        avant = bornes.get(t - 1, (None, None))[1]
        apres = bornes.get(t + 1, (None, None))[0]
        docs, st = decouper(t, avant, apres)
        toutes += docs
        bilan.append(st)
        print(f"tome {t:2d} : {st['documents']:4d} documents, n° {st['premier']}–{st['dernier']}, "
              f"{st['taux']:.1%} trouvés ({st['manquants']} manquants, {st['numeros_deduits']} déduits), "
              f"le plus long {st['mots_max']} mots")
    # Continuité entre tomes : le premier numéro d'un tome suit le dernier du précédent
    for a, b in zip(bilan, bilan[1:]):
        if a["dernier"] and b["premier"] and b["premier"] != a["dernier"] + 1:
            print(f"  ! entre les tomes {a['tome']} et {b['tome']} : {a['dernier']} → {b['premier']}")
    with open(SORTIE / "documents.jsonl", "w", encoding="utf-8") as f:
        for d in toutes:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    with open(SORTIE / "preliminaires.jsonl", "w", encoding="utf-8") as f:
        for st in bilan:
            f.write(json.dumps({"tome": st["tome"], "paragraphes": st.pop("_preliminaires")}, ensure_ascii=False)
                    + "\n")
    tot_att = sum(s["attendus"] for s in bilan)
    tot_man = sum(s["manquants"] for s in bilan)
    print(f"\n{len(toutes)} documents ; {1 - tot_man / tot_att:.2%} des numéros trouvés ({tot_man} manquants)")
    (SORTIE / "decoupage.json").write_text(json.dumps(bilan, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()

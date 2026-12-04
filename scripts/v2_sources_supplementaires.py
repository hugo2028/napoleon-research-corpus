"""Pipeline v2, point 0 (docs/V2_BASE_FINALE.md) : découpage par règles des recueils supplémentaires téléchargés
d'Internet Archive (docs/SOURCES_SUPPLEMENTAIRES.md), sans modèle de langue, donc gratuit.

Recueils (napoleon-corpus/sources/texts/supplementaires/, non versionné : texte OCR « _djvu.txt » d'Internet Archive,
ou mode texte de Gallica converti par scripts/gallica_html_texte.py) :
  - Brotonne, Lettres inédites (1898) et Picard et Tuetey, Correspondance inédite (1912-1925, 5 t.), sur Gallica :
    pièces numérotées comme chez Lecestre ; une ligne par paragraphe ; le lien pointe vers la vue Gallica ; les lignes
    de provenance (« D'après l'original. Dépôt de la Guerre. ») vont avec les notes ; chez Picard et Tuetey la date
    est souvent après la signature : lue en fin de pièce si l'en-tête n'en a pas ;
  - Lecestre, Lettres inédites (1897, 2 t.) et Chuquet, Ordres et apostilles (1911-1912, 4 t.) : pièces numérotées
    (« 47. — AU CITOYEN LUCIEN BONAPARTE, », « 1317. — Paris, 10 vendémiaire an XII (3 octobre 1803). ») ; les
    numéros abîmés par l'OCR sont lus comme dans scripts/v2_documents.py, et seuls sont gardés les en-têtes qui
    forment la plus longue suite croissante de numéros ;
  - Pélissier, Registre de l'île d'Elbe (1897) : pièces sans numéro, une adresse en capitales (« AU GÉNÉRAL DROUOT »)
    suivie d'une date entre parenthèses (« (3 juillet 1814.) ») ;
  - L'Empereur et la Pologne (1908) : pièces numérotées en chiffres romains (« V. — Allocution de l'Empereur… »).

Le texte n'est JAMAIS corrigé (ce sera le nettoyage v2, payant) : on coupe et l'on annote. Les titres courants des
pages (« 32 LETTRES INÉDITES DE NAPOLÉON Iᵉʳ. — AN IX. ») sont retirés et donnent le numéro de page imprimé ; les
notes de bas de page (« (1) … », « 1. … ») sont mises à part, jamais mêlées au texte.

Pour chaque pièce : recueil, tome, numéro, en-tête, destinataire, lieu, date imprimée (grégorienne et républicaine),
date ISO et sa fiabilité (« concordent », « un seul calendrier », « conflit », « absente »), type (lettre, ordre,
apostille : pour Chuquet la date peut être celle du rapport annoté), texte OCR brut, notes de l'éditeur, page
imprimée et lien vers la page sur archive.org.

Recouvrement : chaque pièce est cherchée dans le corpus actuel (data/rag/napoleon_clean.sqlite, lecture seule) et
dans les pièces v2 (data/v2/*.jsonl) par suites de 6 mots communes, et entre recueils supplémentaires.

Écrit data/v2/sources_supplementaires/<recueil>.jsonl et docs/evaluations/v2_sources_supplementaires.md.

    python -I scripts/v2_sources_supplementaires.py [--controle 30]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import re
import sqlite3
import sys
import unicodedata
import zlib
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from v2_documents import lire_numero, plus_longue_suite  # noqa: E402
from v2_metadonnees import lieu_de, lire_date  # noqa: E402

SOURCES = ROOT / "napoleon-corpus" / "sources" / "texts" / "supplementaires"
V2 = ROOT / "data" / "v2"
SORTIE = V2 / "sources_supplementaires"
RAPPORT = ROOT / "docs" / "evaluations" / "v2_sources_supplementaires.md"
BASE_V1 = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
PRIX_MOT = 8.2 / 1e6          # nettoyage v2 en Batch : 8,2 $ par million de mots (pilote 1805, V2_BASE_FINALE)

RECUEILS = {
    "lecestre": {"titre": "Lecestre, Lettres inédites de Napoléon Iᵉʳ (1897)", "tomes": ["lecestre_t1", "lecestre_t2"],
                 "mode": "numeros", "courant": r"LETTRES\s+IN[ÉE]DITES"},
    "chuquet": {"titre": "Chuquet, Ordres et apostilles de Napoléon (1911-1912)",
                "tomes": ["chuquet_t1", "chuquet_t2", "chuquet_t3", "chuquet_t4"], "mode": "numeros",
                "courant": r"ORDRES\s+E[Tl]\s+APOSTILLES|Or[il]{1,2}res\s+e[lt]\s+apostilles"},
    "pelissier": {"titre": "Pélissier, Le Registre de l'île d'Elbe (1897)", "tomes": ["pelissier_elbe"],
                  "mode": "adresses", "courant": r"REGISTRE\s+DE\s+L.ILE|LE\s+REGISTRE"},
    "pologne": {"titre": "Supplément à la Correspondance : l'Empereur et la Pologne (1908)", "tomes": ["pologne_1908"],
                "mode": "romains", "courant": r"L.EMPEREUR\s+ET\s+LA\s+POLOGNE"},
    # Gallica : pages en mode texte enregistrées par l'utilisateur, converties par scripts/gallica_html_texte.py
    "brotonne": {"titre": "Brotonne, Lettres inédites de Napoléon Iᵉʳ (1898)", "tomes": ["brotonne_1898"],
                 "mode": "numeros", "courant": r"LETTRES\s+IN[ÉE]DITES"},
    "picard": {"titre": "Picard et Tuetey, Correspondance inédite conservée aux Archives de la guerre (1912-1925)",
               "tomes": [f"picard_tuetey_t{i}" for i in range(1, 6)], "mode": "numeros",
               "courant": r"CORRESPONDANCE\s+(?:IN[ÉE]DITE|DE\s+NAPOL)"},
}
# Lignes de provenance de l'éditeur (Brotonne, Picard et Tuetey) : mises avec les notes, jamais dans le texte
PROVENANCE = re.compile(r"^\s*(?:\(\d\)\s*)?(?:D'après|D’après|Archives|Arch\.|Dépôt|Original|Minute|Copie|"
                        r"Expédition|Collection|Bibliothèque|Publié|Cf\.)\b.{0,110}$")

# En-tête numéroté : « 47.  —  AU CITOYEN… », « 1:518.   —  Paris. », « 2034G. — … »
EN_TETE = re.compile(r"^[•·*'‘\s]*(?P<num>[\dIilOoTtGSBZJ/:îÎ]{1,7}?)\s*[.,)]{0,3}\s*[—–-]+\s*(?P<titre>.{3,})$")
# En-tête au numéro illisible et sans tiret : « lîîll).  Pari.s,  11  vendémiaire  an  XII  (4 octobre 1803). »
SANS_NUMERO = re.compile(r"^\S{2,7}[.)]\s+[A-ZÉ][\w'’ .-]{2,30},\s+\S{1,4}\s+\w{3,12}\.?\s+(?:an\s+\S{1,5}|\S{4,6}).{0,30}$")
# Numéro méconnaissable (« •.>7.  -  Paris, 11 frimaire an VIII », « '^411. — Ghjatsk, 2 septembre 1812. ») : un
# court préfixe, un tiret éventuel, puis « Lieu, date » (la date est vérifiée à part)
ORPHELIN = re.compile(r"^\S{0,7}[\d.,)>'^<!?•](?:\s*[.,)]\s*[—–-]*|\s+[—–-]+)\s*[A-ZÉ(][\w'’ .^()-]{2,30}[,.]\s+\S")
# Picard et Tuetey impriment aussi l'en-tête sans tiret : « 5406. AU GÉNÉRAL CLARKE. », « 5426. DÉCISION. »
# (titre abîmé compris : « 5045. .U GHNËRAL CLARKE. », « 5050. DËCÏSÏO\. ») : une ligne courte qui commence en
# capitales après le numéro
EN_TETE_SANS_TIRET = re.compile(r"^[•·*'‘\s]*(?P<num>\d[\dIilOoTtGSBZJ/:îÎ«»]{2,5}?)\s*[.,]\s+"
                                r"(?P<titre>[A-ZÀ-ÜË.\\(][^a-z\n]{2,}.{0,90})$")
ROMAIN = re.compile(r"^\s*(?P<num>[IVXL]{1,6})\.\s*[—–-]+\s*(?P<titre>.{3,})$")
ADRESSE = re.compile(r"^\s*(?:AU|AUX|A|À|ORDRE|NOTE|DÉCISION|DECISION|DÉCRET|DECRET|ARRÊTÉ|ARRETE|INSTRUCTION|"
                     r"LETTRE|PROCLAMATION|RÈGLEMENT|REGLEMENT)\b[A-ZÀ-Ü'’ ,.()\-`ÉÚ]{3,}$")
DATE_PAR = re.compile(r"^\s*\(\s*\d{1,2}\S{0,3}\s+\w+\s+1[78]\d\d\s*\.?\s*\)\s*\.?")
NOTE = re.compile(r"^\s*(?:\(\s*\d{1,2}\s*\)|\d{1,2}\s*[.,]\s+(?![—–-]))\s*\S")
ROMAINS = {"I": 1, "V": 5, "X": 10, "L": 50}
MOIS_TOUS = (r"(?:janvier|f[ée]vrier|mars|avril|mai|juin|juillet|ao[uûù][tl]|septembre|octobre|novembre|d[ée]cembre|"
             r"vend[ée]miaire|brumaire|frimaire|niv[ôo]se|pluvi[ôo]se|vent[ôo]se|germinal|flor[ée]al|prairial|"
             r"messidor|thermidor|fructidor)")


def romain_en_entier(s: str) -> int:
    v = [ROMAINS[c] for c in s]
    return sum(-x if i + 1 < len(v) and x < v[i + 1] else x for i, x in enumerate(v))


def paragraphes(nom: str, courant: str) -> list[dict]:
    """[{texte, page}] : lignes regroupées en paragraphes (séparés par une ligne vide), sans les titres courants."""
    titre_courant = re.compile(courant, re.I)
    out, bloc, page = [], [], None
    brut = (SOURCES / f"{nom}.txt").read_text(encoding="utf-8", errors="replace")
    if "\f" in brut:
        # Mode texte de Gallica : une ligne par paragraphe (<p>), une vue par saut de page, pas de titres courants ;
        # « page » est alors le numéro de vue Gallica (f<n>)
        # ; titres courants (« CORRESPONDANCE DE NAPOLÉON ») et numéros de page seuls retirés
        titre_courant = re.compile(courant, re.I)
        return [{"texte": l.strip(), "page": v} for v, vue in enumerate(brut.split("\f"), 1)
                for l in vue.split("\n") if l.strip()
                and not (len(l) < 70 and titre_courant.search(l))
                and not re.fullmatch(r"\s*[-—–]?\s*\d{1,4}\s*[-—–]?\s*", l)]

    def fin():
        if bloc:
            out.append({"texte": "\n".join(bloc), "page": page})
            bloc.clear()
    for ligne in brut.splitlines():
        l = ligne.rstrip()
        if not l.strip():
            fin()
            continue
        if len(l) < 110 and titre_courant.search(l):
            m = re.match(r"^\s*(\d{1,4})\b", l) or re.search(r"\b(\d{1,4})\s*$", l)
            if m:
                page = int(m.group(1))
            fin()
            continue
        if re.fullmatch(r"\s*[-—–]?\s*\d{1,4}\s*[-—–]?\s*", l):      # numéro de page seul (« ►- 21 - »)
            page = int(re.sub(r"\D", "", l))
            continue
        if (EN_TETE.match(l.strip()) and len(l) < 200 or SANS_NUMERO.match(l.strip())
                or (len(l) < 120 and ORPHELIN.match(l.strip()) and LIGNE_DATEE.search(l))):
            fin()                                          # en-tête collé au texte précédent : nouveau paragraphe
        bloc.append(l.strip())
    fin()
    return out


def candidats_numeros(paras: list[dict], sans_tiret: bool = False) -> list[dict]:
    out = []
    for i, p in enumerate(paras):
        premiere = p["texte"].split("\n", 1)[0]
        if len(premiere) > 200:
            continue
        m = EN_TETE.match(premiere) or (sans_tiret and EN_TETE_SANS_TIRET.match(premiere))
        if not m:
            continue
        brut = re.sub(r"\D", "", lire_numero(m.group("num").replace("î", "1").replace("Î", "1").replace(":", "")))
        if not 1 <= len(brut) <= 5:
            continue
        out.append({"i": i, "num": int(brut), "num_lu": m.group("num"), "titre": m.group("titre").strip()})
    suite = plus_longue_suite(out)
    # Numéro illisible : un en-tête « lieu, date » (avec ou sans tiret) entre deux en-têtes retenus dont les numéros
    # laissent un trou prend le numéro suivant ; sa lecture est notée « déduit de la suite »
    gardes = {c["i"] for c in suite}
    def tete(i):
        return paras[i]["texte"].split("\n", 1)[0]
    orphelins = [i for i in range(len(paras)) if i not in gardes and len(tete(i)) < 160
                 and ((SANS_NUMERO.match(tete(i)) or EN_TETE.match(tete(i)) or ORPHELIN.match(tete(i)))
                      and LIGNE_DATEE.search(tete(i))
                      # Picard et Tuetey : « 2039. DÉCISION. » au numéro mal lu, sans date sur la ligne
                      or sans_tiret and EN_TETE_SANS_TIRET.match(tete(i)))]
    ajout = []
    for a, b in zip(suite, suite[1:]):
        # pas le paragraphe qui suit un en-tête retenu : c'est sa ligne « lieu, date »
        dedans = [i for i in orphelins if a["i"] < i < b["i"] and i - 1 not in gardes][: max(0, b["num"] - a["num"] - 1)]
        for k, i in enumerate(dedans, 1):
            premiere = tete(i)
            ajout.append({"i": i, "num": a["num"] + k, "num_lu": "déduit de la suite",
                          "titre": re.sub(r"^\S{1,7}\s*[.,)]{0,3}\s*[—–-]*\s*", "", premiere)})
    return sorted(suite + ajout, key=lambda c: c["i"])


def candidats_romains(paras: list[dict]) -> list[dict]:
    out = []
    for i, p in enumerate(paras):
        m = ROMAIN.match(p["texte"].split("\n", 1)[0])
        if m:
            out.append({"i": i, "num": romain_en_entier(m.group("num")), "num_lu": m.group("num"),
                        "titre": m.group("titre").strip()})
    return plus_longue_suite(out)


def candidats_adresses(paras: list[dict]) -> list[dict]:
    """Une adresse en capitales suivie, dans les trois paragraphes, d'une date entre parenthèses."""
    out = []
    date_par = re.compile(r"^\s*\(\s*\d{1,2}\S{0,3}\s+" + MOIS_TOUS + r"\b", re.I)
    for i, p in enumerate(paras):
        lignes = p["texte"].split("\n")
        t = lignes[0].strip(" `'")
        if len(t) > 120 or not ADRESSE.match(t):
            continue
        suite = lignes[1:4] + [q["texte"].split("\n", 1)[0] for q in paras[i + 1:i + 4]]
        if any(date_par.match(l) for l in suite):
            out.append({"i": i, "num": None, "num_lu": None, "titre": t})
    return out


LIGNE_DATEE = re.compile(r"\b\d{1,2}\S{0,3}\s+" + MOIS_TOUS + r"\b|\(\s*\d{1,2}\S{0,3}\s+\w+\.?\s*(?:1[78]\d\d)?\s*\)",
                         re.I)
A_DEST = re.compile(r"^\s*(?:A|AU|AUX|À|Au|\.[41])\s+(?:[A-ZÀ-Ü]|(?:duc|prince|comte|général|maréchal|ministre))")   # « .4 Dejean. » : un « A » mal lu
# « Paris, 2 féuricr 1808. », « Saint-Cloiid. 1>G juillet 1811. » : ligne « lieu, date » entière, mois et année abîmés
LIGNE_LIEU_DATE = re.compile(r"^[^.()]{0,45}?[,.]?\s*(?P<j>\S{1,4})\s+(?P<m>[a-zA-Zéèêûôàùî'’^]{3,12})\.?,?\s+"
                             r"(?P<a>[\dIilSsOo»!>.\-]{3,6})\s*[.,]?\s*$")
MOIS_LISTE = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre",
              "novembre", "décembre"]
ANNEE_OCR = str.maketrans({"I": "1", "i": "1", "l": "1", "S": "8", "s": "8", "O": "0", "o": "0", "»": "8", "!": "1"})


def date_floue(entete: list[str]) -> str | None:
    """Date d'une ligne « lieu, date » abîmée par l'OCR : jour et année lus avec les confusions courantes, mois le
    plus proche (« féuricr » → février). Fiabilité moindre : contrôlée ensuite par les pièces voisines."""
    import difflib
    for l in entete[1:] + entete[:1]:
        l = re.sub(r"^\s*\S{1,7}\s*[.,)]{0,3}\s*[—–-]+\s*", "", l)      # « 2385. — » avant le lieu
        m = LIGNE_LIEU_DATE.search(l.strip())
        if not m:
            continue
        mois = difflib.get_close_matches(m.group("m").lower(), MOIS_LISTE, n=1, cutoff=0.6)
        jour = re.sub(r"\D", "", m.group("j").replace("er", "").translate(ANNEE_OCR).replace("G", "6"))
        an = re.sub(r"\D", "", m.group("a").translate(ANNEE_OCR))
        if not (mois and jour and len(an) == 4 and an[:2] in ("17", "18")):
            continue
        try:
            return dt.date(int(an), MOIS_LISTE.index(mois[0]) + 1, int(jour)).isoformat()
        except ValueError:
            continue
    return None


def decouper_entete(bloc: list[dict]) -> tuple[list[str], list[str]]:
    """En-tête (numéro, adresse, lieu et date, destinataire) et paragraphes du corps, coupés à la ligne : l'OCR colle
    souvent l'en-tête au début du texte, sans ligne vide. L'en-tête va jusqu'à la première ligne datée parmi les
    huit premières (puis une ligne « A Berthier. » qui la suit) ; sans ligne datée, l'adresse en capitales."""
    lignes = []                                            # (ligne, n° de paragraphe)
    for j, p in enumerate(bloc[:4]):
        lignes += [(l, j) for l in p["texte"].split("\n")]
    fin = next((k for k, (l, _) in enumerate(lignes[:6]) if len(l) < 100 and (LIGNE_DATEE.search(l) or
                                                                              LIGNE_LIEU_DATE.search(l.strip()))), None)
    if fin is None:
        fin = 0
        while fin + 1 < min(len(lignes), 4) and len(lignes[fin + 1][0]) < 90 and \
                re.fullmatch(r"[A-ZÀ-Ü0-9'’ ,.()\-^]+", lignes[fin + 1][0].strip()):
            fin += 1                                       # adresse en capitales sur plusieurs lignes
    if fin + 1 < len(lignes) and len(lignes[fin + 1][0]) < 90 and A_DEST.match(lignes[fin + 1][0]):
        fin += 1
    entete = [l for l, _ in lignes[:fin + 1]]
    reste = defaultdict(list)
    for l, j in lignes[fin + 1:]:
        reste[j].append(l)
    paras = ["\n".join(reste[j]) for j in sorted(reste)] + [p["texte"] for p in bloc[4:]]
    return entete, [p for p in paras if p.strip()]


def fiabilite(lu: dict) -> tuple[str | None, str]:
    def valide(x):
        try:
            return dt.date.fromisoformat(x)
        except (TypeError, ValueError):
            return None
    g, r = valide(lu.get("greg")), valide(lu.get("rep"))
    if g and r:
        return (r.isoformat(), "concordent") if abs((g - r).days) <= 1 else (r.isoformat(), "conflit")
    if g or r:
        ecrit_illisible = (lu.get("greg_texte") and not g) or (lu.get("rep_texte") and not r)
        return (g or r).isoformat(), ("un seul calendrier" if not ecrit_illisible else "un calendrier illisible")
    return None, "absente"


def pieces(recueil: str, cfg: dict) -> list[dict]:
    out, debut_tome = [], 0
    manifeste = json.loads((SOURCES / "manifeste.json").read_text(encoding="utf-8"))
    for nt_ordre, nom in enumerate(cfg["tomes"], 1):
        if not (SOURCES / f"{nom}.txt").exists():
            print(f"  {nom} : fichier absent, tome ignoré", flush=True)
            continue
        m_t = re.search(r"_t(\d+)$", nom)
        nt = int(m_t.group(1)) if m_t else nt_ordre
        paras = paragraphes(nom, cfg["courant"])
        if cfg["mode"] == "numeros":
            cands = candidats_numeros(paras, sans_tiret=bool(manifeste[nom].get("gallica")))
        else:
            cands = {"romains": candidats_romains, "adresses": candidats_adresses}[cfg["mode"]](paras)
        item, ark = manifeste[nom].get("archive_org"), manifeste[nom].get("gallica")
        for k, c in enumerate(cands):
            fin = cands[k + 1]["i"] if k + 1 < len(cands) else len(paras)
            bloc = paras[c["i"]:fin]
            # fin de volume : table des matières, index (« TABLE », « INDEX ») : la pièce s'arrête avant
            for j, p in enumerate(bloc[1:], 1):
                if re.match(r"^\s*(TABLE|INDEX|TABLE DES MATI|TABLE ANALYTIQUE)\b", p["texte"]) and len(p["texte"]) < 80:
                    bloc = bloc[:j]
                    break
            entete, paras_corps = decouper_entete(bloc)
            corps, notes = [], []
            for t in paras_corps:
                (notes if NOTE.match(t) or (ark and PROVENANCE.match(t)) else corps).append(t)
            tete = "\n".join(entete)
            if cfg["mode"] == "adresses" and not re.search(r"1[78]\d\d", tete) and out and out[-1].get("date"):
                # Registre d'Elbe : « (28 juin.) » sans année, celle de la pièce précédente (registre chronologique)
                tete_datee = re.sub(r"\(\s*([^()]*?)\s*\.?\s*\)", lambda m_: f"({m_.group(1)} {out[-1]['date'][:4]})",
                                    tete, count=1)
            else:
                tete_datee = None
            lu = lire_date((tete_datee or tete) + "\n" + "\n".join(corps)[:300])
            date, fiab = fiabilite(lu)
            if not date and ark and corps:
                # Picard et Tuetey : la ligne « Lieu, date » est souvent imprimée après la signature, en fin de pièce
                lu_fin = lire_date("\n".join(corps)[-300:])
                date_fin, fiab_fin = fiabilite(lu_fin)
                if date_fin:
                    lu, date, fiab = lu_fin, date_fin, fiab_fin + " ; lue en fin de pièce"
            if tete_datee and date:
                fiab = "année déduite de la pièce précédente"
            if not date:
                date = date_floue(entete)
                if date:
                    fiab = "lue malgré l'OCR"
            pos = [x for x in (lu.get("greg_pos"), lu.get("rep_pos")) if x is not None]
            lieu = lieu_de(tete + "\n" + "\n".join(corps)[:300], min(pos) if pos else None)
            dest = next((l for l in tete.replace("—", "\n").split("\n")
                         if re.match(r"^\s*(?:A|AU|AUX|À)\s+\S", l.strip(" `'"))), None)
            if dest is None and cfg["mode"] == "numeros" and re.match(r"^\s*(?:A|AU|AUX|À)\s", c["titre"]):
                dest = c["titre"]
            if recueil == "chuquet":
                typ = "ordre" if dest else "apostille"
            elif recueil == "pologne":
                typ = "allocution" if re.search(r"allocution|paroles|discours", c["titre"], re.I) else "pièce"
            else:
                typ = "lettre" if dest else "pièce"
            page = next((p["page"] for p in bloc if p["page"] is not None), None)
            texte = "\n".join(corps)
            out.append({
                "id": f"{recueil}-{nt}-{(c['num'] if c['num'] is not None else k + 1):05d}",
                "recueil": recueil, "tome": nt, "numero": c["num"], "numero_lu": c["num_lu"],
                "entete": tete, "destinataire": (dest or "").strip(" ,.`'") or None, "lieu": lieu,
                "date_imprimee": {"gregorien": lu.get("greg_texte"), "republicain": lu.get("rep_texte")},
                "date": date, "fiabilite_date": fiab,
                "hors_periode": bool(date and not 1785 <= int(date[:4]) <= 1821), "type": typ,
                **({"note_date": "la date peut être celle du rapport annoté, pas de la décision"}
                   if typ == "apostille" else {}),
                "texte": texte, "notes_editeur": notes, "mots": len(texte.split()),
                **({"vue_gallica": page,
                    "lien": f"https://gallica.bnf.fr/ark:/12148/{ark}" + (f"/f{page}.item" if page else "")}
                   if ark else
                   {"page_imprimee": page,
                    "lien": f"https://archive.org/details/{item}" + (f"/page/{page}" if page else "")}),
                "source_fichier": nom,
            })
        voisines(out, debut_tome)
        debut_tome = len(out)
    return out


def voisines(out: list[dict], debut: int) -> None:
    """Contrôle par l'ordre du tome (chronologique) : une date à plus d'un an de la médiane des six pièces voisines
    de chaque côté est signalée (date mal lue, ou pièce hors de son ordre)."""
    ps = out[debut:]
    dates = [dt.date.fromisoformat(p["date"]) if p["date"] else None for p in ps]
    for k, p in enumerate(ps):
        if not dates[k]:
            continue
        autour = sorted(d for d in dates[max(0, k - 6):k] + dates[k + 1:k + 7] if d)
        if len(autour) >= 4:
            ecart = abs((dates[k] - autour[len(autour) // 2]).days)
            if ecart > 366:
                p["fiabilite_date"] += " ; écart avec les voisines"
                p["ecart_voisines_jours"] = ecart


# ── Recouvrement : suites de 6 mots ─────────────────────────────────────────────────────────────────────────────
N, PAS, SEUIL = 6, 8, 0.3          # une suite sur 8 gardée (mémoire)


def mots(t: str) -> list[str]:
    t = unicodedata.normalize("NFKD", (t or "").lower())
    return re.findall(r"[a-z]{2,}", "".join(c for c in t if not unicodedata.combining(c)))


def empreintes(t: str) -> set[int]:
    m = mots(t)
    return {h for h in (zlib.crc32(" ".join(m[i:i + N]).encode()) for i in range(len(m) - N + 1)) if h % PAS == 0}


def index_corpus() -> tuple[dict, dict]:
    """{empreinte: {doc}} et {doc: (étiquette, date)} : corpus actuel (v1) et pièces v2."""
    idx, info = defaultdict(set), {}

    def ajouter(cle, texte, etiquette, date):
        info[cle] = (etiquette, date)
        for h in empreintes(texte):
            idx[h].add(cle)
    conn = sqlite3.connect(f"file:{BASE_V1}?mode=ro", uri=True)
    for i, titre, texte, date in conn.execute("SELECT id, title, text, date_iso FROM chunks"):
        ajouter(f"v1:{i}", texte, titre, date)
    conn.close()
    for f in ("documents_struct.jsonl", "recueils.jsonl", "panckoucke.jsonl", "bulletins_complement.jsonl",
              "opuscules.jsonl"):
        p = V2 / f
        if not p.exists():
            continue
        for l in p.open(encoding="utf-8"):
            d = json.loads(l)
            ajouter(f"v2:{d['id']}", (d.get("ligne_date") or "") + " " + (d.get("corps") or ""),
                    d.get("titre") or d.get("source"), d.get("date"))
    return idx, info


def recouvrement(toutes: list[dict]) -> None:
    idx, info = index_corpus()
    # les recueils supplémentaires entre eux (Chuquet ↔ Lecestre…)
    emp = {p["id"]: empreintes(p["texte"]) for p in toutes}
    idx_sup = defaultdict(set)
    for pid, es in emp.items():
        for h in es:
            idx_sup[h].add(pid)
    for p in toutes:
        es = emp[p["id"]]
        p["doublons"] = []
        if len(es) < 3:
            p["recouvrement"] = "trop court pour juger"
            continue
        compte = Counter(d for h in es for d in idx.get(h, ()))
        compte_sup = Counter(d for h in es for d in idx_sup.get(h, ()) if not d.startswith(p["recueil"] + "-"))
        for d, n in (compte + compte_sup).most_common(3):
            if n / len(es) >= SEUIL:
                etiquette, date = info.get(d, (d, None))
                p["doublons"].append({"doc": d, "part": round(n / len(es), 2), "titre": (etiquette or "")[:80],
                                      "date": date})
        p["recouvrement"] = "déjà présente" if p["doublons"] else "nouvelle"


# ── Rapport ─────────────────────────────────────────────────────────────────────────────────────────────────────
def rapport(par_recueil: dict[str, list[dict]], controle: list[dict]) -> None:
    L = ["# Recueils supplémentaires : découpage par règles (v2, point 0)", "",
         "Produit par `scripts/v2_sources_supplementaires.py`, sans modèle de langue. Texte OCR d'Internet Archive, "
         "jamais corrigé ici. Sources et choix : [SOURCES_SUPPLEMENTAIRES.md](../SOURCES_SUPPLEMENTAIRES.md). "
         "Détail par pièce : `data/v2/sources_supplementaires/<recueil>.jsonl` (non versionné).", "",
         "| Recueil | Pièces | Numéros attendus | Manquants | Date fiable | Date lue malgré l'OCR | Conflits | "
         "Écart avec les voisines | Absente | Hors 1785-1821 | Déjà dans le corpus | Mots | Nettoyage v2 |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    total_mots = 0
    details = []
    for r, ps in par_recueil.items():
        n = len(ps)
        nums = sorted({p["numero"] for p in ps if p["numero"] is not None})
        attendus = (nums[-1] - nums[0] + 1) if nums else None
        manquants = sorted(set(range(nums[0], nums[-1] + 1)) - set(nums)) if nums else []
        f = Counter(p["fiabilite_date"] for p in ps)
        fiables = f["concordent"] + f["un seul calendrier"]
        floues = sum(v for k, v in f.items() if not k.startswith(("concordent", "un seul calendrier", "absente",
                                                                   "conflit")) and "écart" not in k)
        ecarts = sum(v for k, v in f.items() if "écart" in k)
        dup = sum(1 for p in ps if p.get("recouvrement") == "déjà présente")
        m = sum(p["mots"] for p in ps)
        total_mots += m
        pc = lambda x: f"{x} ({round(100 * x / max(1, n))} %)"  # noqa: E731
        L.append(f"| {RECUEILS[r]['titre']} | {n} | {attendus or '—'} | {len(manquants) if nums else '—'} | "
                 f"{pc(fiables)} | {floues} | {f['conflit']} | {ecarts} | {f['absente']} | "
                 f"{sum(1 for p in ps if p['hors_periode'])} | {pc(dup)} | {f'{m:,}'.replace(',', ' ')} | "
                 f"≈ {f'{m * PRIX_MOT:.2f}'.replace('.', ',')} $ |")
        dates = sorted(p["date"] for p in ps if p["date"] and not p["hors_periode"])
        dest = Counter(re.sub(r"\s+", " ", p["destinataire"]).upper()[:60] for p in ps if p["destinataire"])
        types = Counter(p["type"] for p in ps)
        bloc = [f"## {RECUEILS[r]['titre']}", "",
                f"- Pièces : {n} ; types : " + ", ".join(f"{k} {v}" for k, v in types.most_common()) + ".",
                f"- Dates : de {dates[0] if dates else '?'} à {dates[-1] if dates else '?'} ; fiabilité : "
                + ", ".join(f"{k} {v}" for k, v in f.most_common()) + "."]
        if nums:
            bloc.append(f"- Numéros {nums[0]} à {nums[-1]} : {len(manquants)} manquants (en-têtes illisibles ou "
                        f"collés au texte) ; premiers : {', '.join(map(str, manquants[:25]))}"
                        + (" …" if len(manquants) > 25 else "") + ".")
        bloc.append("- Destinataires les plus fréquents : "
                    + "; ".join(f"{k.title()} ({v})" for k, v in dest.most_common(20)) + ".")
        hors = [p for p in ps if p["hors_periode"]]
        if hors:
            bloc.append(f"- Hors 1785-1821 (date mal lue ou pièce d'éditeur) : {len(hors)}, ex. "
                        + ", ".join(f"{p['id']} ({p['date']})" for p in hors[:8]) + ".")
        dups = [p for p in ps if p.get("doublons")]
        if dups:
            bloc.append("- Déjà présentes, exemples : " + "; ".join(
                f"{p['id']} → {p['doublons'][0]['doc']} « {p['doublons'][0]['titre'][:40]} » "
                f"({int(100 * p['doublons'][0]['part'])} %)" for p in dups[:6]) + ".")
        bloc += ["", "Exemples (début du texte OCR, non corrigé) :", ""]
        for p in random.Random(7).sample(ps, min(5, n)):
            bloc.append(f"- `{p['id']}` {p['date'] or 'sans date'} ({p['fiabilite_date']}) — "
                        f"{(p['destinataire'] or p['entete'].split(chr(10))[0])[:60]} — "
                        f"« {re.sub(r'\s+', ' ', p['texte'])[:110]}… »")
        details += bloc + [""]
    L += ["", f"Total : {total_mots:,} mots".replace(",", " ") + ", soit ≈ "
          + f"{total_mots * PRIX_MOT:.2f}".replace(".", ",") + " $ de nettoyage v2 en Batch (8,2 $ par million de mots, coût mesuré sur le pilote 1805).", "",
          "« Date fiable » : les deux calendriers concordent (± 1 jour) ou un seul est imprimé et lisible. "
          "« Déjà dans le corpus » : au moins 30 % des suites de 6 mots de la pièce se retrouvent dans un même passage "
          "du corpus actuel (v1), une même pièce v2 ou une pièce d'un autre recueil supplémentaire. Le texte OCR "
          "n'étant pas corrigé, ce chiffre est un minimum.", ""] + details
    L += ["## Contrôle à l'œil", "",
          f"{len(controle)} pièces tirées au hasard (graine 3) : numéro, première ligne de l'en-tête, début du texte. "
          "Verdict noté à la main dans la colonne de droite après lecture.", "",
          "| Pièce | En-tête | Début du texte |", "|---|---|---|"]
    for p in controle:
        L.append(f"| `{p['id']}` | {p['entete'].split(chr(10))[0][:70].replace('|', '/')} | "
                 f"{re.sub(r'\s+', ' ', p['texte'])[:80].replace('|', '/')} |")
    RAPPORT.write_text("\n".join(L) + "\n", encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--controle", type=int, default=30, help="pièces tirées au hasard pour le contrôle à l'œil")
    ap.add_argument("--sans-recouvrement", action="store_true")
    a = ap.parse_args()
    SORTIE.mkdir(parents=True, exist_ok=True)
    par_recueil = {r: pieces(r, cfg) for r, cfg in RECUEILS.items()}
    toutes = [p for ps in par_recueil.values() for p in ps]
    print(", ".join(f"{r} {len(ps)}" for r, ps in par_recueil.items()), "pièces", flush=True)
    if not a.sans_recouvrement:
        recouvrement(toutes)
    for r, ps in par_recueil.items():
        with (SORTIE / f"{r}.jsonl").open("w", encoding="utf-8") as f:
            for p in ps:
                f.write(json.dumps(p, ensure_ascii=False) + "\n")
    controle = random.Random(3).sample(toutes, min(a.controle, len(toutes)))
    for p in controle:
        print(f"{p['id']:18} {p['entete'].split(chr(10))[0][:60]!r:64} {re.sub(r'\s+', ' ', p['texte'])[:80]!r}")
    rapport(par_recueil, controle)
    print(f"-> {RAPPORT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

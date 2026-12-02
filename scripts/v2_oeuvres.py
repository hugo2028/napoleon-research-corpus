"""Pipeline v2, étape 1 quater : les Œuvres de Sainte-Hélène (Correspondance, tomes 29 à 32), découpées par
sections et chapitres, pas par lettres.

Chaque tome se termine par un sommaire (« SOMMAIRE DU TOME XXIX ») qui donne, dans l'ordre, chaque ouvrage, chaque
chapitre et chaque section, avec le résumé de ses sous-parties. Il sert deux fois :

- à valider les intertitres : un paragraphe en capitales n'ouvre une pièce que s'il retrouve un titre du sommaire
  (« CHAPITRE … » est toujours accepté) ; les capitales des tableaux (« INFANTERIE. CAVALERIE. ») ne coupent rien ;
- de contrôle indépendant : part des titres du sommaire retrouvés dans le corps, dans l'ordre.

Avant le découpage, chaque page est nettoyée sans rien jeter : les notes de bas de page (« ' Cette dictée est
reproduite d'après le manuscrit original… », en fin de page) sont mises à part, et une phrase coupée par un saut
de page est recollée. Le résumé qui suit un titre (« I. De l'Italie. — II. Des Alpes… ») va dans « sommaire ».

Niveaux de source : les dictées de Sainte-Hélène sont de niveau 2 ; les extraits de Las Cases, O'Meara, Montholon
et Antommarchi (tome 32) de niveau 3 (paroles rapportées) ; les lettres et protestations de la captivité et le
testament de niveau 1 ; le rapport de la Commission et ses notices sont de l'éditeur ; les pièces d'autres auteurs
citées dans un chapitre (« LETTRE DE L'AMIRAL BRUEYS… ») sont marquées comme telles.

Gratuit. Écrit data/v2/oeuvres.jsonl et data/v2/oeuvres.json (bilan, contrôle par le sommaire).
"""
from __future__ import annotations

import json
import re
import sys
import unicodedata
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from v2_documents import paragraphes  # noqa: E402

V2 = ROOT / "data" / "v2"
TOMES = (29, 30, 31, 32)
FIN = re.compile(r"^\s*FIN\s+DU\b")
SOMMAIRE_TOME = re.compile(r"TOME\s+[XIV]{2,6}\.?\s*$")
CHAPITRE = re.compile(r"^[-–—\s]*CHAPITRES?\b", re.I)
NOTE = re.compile(r"^(?:['’‘]|[1-4]|[¹²³])\s+[A-ZÀ-Ü«(]")      # « 10 », « 40 » : « 1° », « 4° » mal lus, pas des notes
DATE_SEULE = re.compile(r"^\(?[\d\s—–\-.,()IVXivx]+\)?\.?$")
RESUME = re.compile(r"(?:^|[—–-]\s*)(?:[IVXLl1]{1,5}|[A-Z])\.\s")
SIGNATURE = re.compile(r"^(?:NAPOLÉON|NAPOLEON|BONAPARTE|N\.)\s*\.?$")
PAGE = re.compile(r"^\d{1,4}$")
LIAISON = re.compile(r"^(?:DE|DU|DES|SUR|LA|LE|LES|À|A|AU|AUX|ET|PAR|EN|L')\.?$")
CONTENEUR = re.compile(r"^(?:EXTRAITS|LA CAPTIVIT|TESTAMENT)")
REFERENCE = re.compile(r"^\((?:[EÉ]dition|Tome|T\.|Page|Pages|Campagne)[^)]{0,80}\)\.?")
# auteur, pas destinataire : « LE COMTE DE MONTHOLON À SIR HUDSON LOWE », « NOTE … PAR LE COMTE DE MONTHOLON »
COMPAGNON = re.compile(r"(?:^(?:[A-ZÀ-Ü' ]+\.\s+)?(?:LE |NOTE DU |LETTRE DU )|\bPAR LE )(?:COMTE|GÉNÉRAL|GENERAL) (?:DE )?"
                       r"(?:MONTHOLON|BERTRAND|LAS CASES|GOURGAUD)\b", re.I)
NOTE_ORDINALE = re.compile(r"^\W*\d?\s*(?:PREMI|DEUXI|TROISI|QUATRI|CINQUI|SIXI|SEPTI|HUITI|NEUVI|DIXI|ONZI|DOUZI|TREIZI|"
                           r"QUATORZI|QUINZI|SEIZI|DIX-\w+)\w*\s+NOTE\b")
PARENTHESE = re.compile(r"^\(.{3,60}\)\.?$")
TABLEAU = re.compile(r"\.{4,}|\d+,\d{3}|^TOTAL")
PAGE_SOMMAIRE = re.compile(r",\s*p\.\s*\S{1,4}\.?$")

EDITEUR = re.compile(r"^(?:RAPPORT A L'EMPEREUR|RAPPORT À L'EMPEREUR|NOTES? BIOGRAPHIQUES|NOTE SUR (?:LES MÉMOIRES|LE COMTE|"
                     r"O'MEARA|M\. DE MONTHOLON|LE DOCTEUR)|NOTE SU[RN] )", re.I)
AUTRE_AUTEUR = re.compile(r"^(?:RAPPORT DU|RAPPORT DE (?!L'EMPEREUR)|LETTRE DU|LETTRE DE (?:L'AMIRAL|LA|M\.)|LE COMTE|"
                          r"LE GÉNÉRAL|LE GENERAL|MADAME|LORD|SIR|LETTRE DE L'AMIRAL)\b", re.I)
TEMOINS = [("MEMORIAL", "Las Cases, Mémorial de Sainte-Hélène"), ("EXIL", "O'Meara, Napoléon en exil"),
           ("RECITS DE LA CAPTIVITE", "Montholon, Récits de la captivité"),
           ("ANTOMMARCHI", "Antommarchi, Mémoires")]


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = re.sub(r"\bchapitres?\s+(?:[ivxlhtf1\[\]]{1,6}|premier)\b\.?", " ", s)
    return re.sub(r"[^a-z]+", " ", s).strip()


def capitales(p: str) -> bool:
    lettres = [c for c in p if c.isalpha()]
    return 4 <= len(lettres) and len(p) <= 170 and sum(c.isupper() for c in lettres) / len(lettres) >= 0.85


def nettoyer(paras: list[str]) -> list[tuple[str, str]]:
    """[(genre, texte)] avec genre ∈ {texte, note} : notes de fin de page à part, phrases coupées recollées."""
    out, page = [], []

    def vider():
        # notes : un bloc qui commence par un appel de note dans les 6 derniers paragraphes de la page
        debut = None
        for j in range(max(0, len(page) - 6), len(page)):
            if NOTE.match(page[j]) and not any(capitales(x) for x in page[j:]) \
                    and sum(len(x.split()) for x in page[j:]) <= 300:
                debut = j
                break
        corps, notes = (page[:debut], page[debut:]) if debut is not None else (page, [])
        for k, p in enumerate(corps):
            prec = next((i for i in range(len(out) - 1, -1, -1) if out[i][0] == "texte"), None)
            if k == 0 and prec is not None and not capitales(out[prec][1]) and not capitales(p) and (
                    p[:1].islower() or out[prec][1].endswith("-")):
                a = out[prec][1]
                out[prec] = ("texte", a + p if a.endswith("-") else a + " " + p)   # tiret gardé : « c'est-à-dire »
            else:
                out.append(("texte", p))
        out.extend(("note", n) for n in notes)
        page.clear()

    for p in paras:
        if p == "\f":
            vider()
        elif PAGE.match(p):
            out.append(("residu", p))                      # numéro de page (ou chiffre isolé) : gardé à part
        else:
            page.append(p)
    vider()
    return out


def lire_sommaire(paras: list[str]) -> tuple[list[str], list[str]]:
    """(titres en capitales du sommaire, regroupés par entrée ; tous les intitulés, sous-parties comprises)."""
    titres, intitules, cur = [], [], []

    def clore():
        if cur:
            t = " ".join(x for x in cur if not CHAPITRE.match(x)) or cur[0]
            titres.append(t)
            intitules.extend([norm(t)] + [norm(x) for x in cur])
            cur.clear()

    for p in paras:
        if capitales(p) and not RESUME.match(p):
            if CHAPITRE.match(p) and cur and not CHAPITRE.match(cur[-1]):
                clore()                                    # « PRÉCIS DES GUERRES DE TURENNE. » | « CHAPITRE PREMIER. »
            if PAGE_SOMMAIRE.search(p):                     # « NOTE SUR O'MEARA, p. 389. » : une entrée à elle seule
                clore()
                cur.append(PAGE_SOMMAIRE.sub("", p))
                clore()
                continue
            cur.append(p)
            continue
        clore()
        # sous-parties et pièces : « I. De l'Italie, p. 73. — II. Des Alpes, 75. »
        for it in re.split(r"\s[—–-]{1,2}\s*|—", p):
            it = re.sub(r"^\s*(?:[IVXLlf1]{1,5}|[A-Z])\.\s*", "", it)
            it = re.sub(r",?\s*(?:p\.|n\.)?\s*[\w]{1,4}\s*\.?\s*$", "", it)
            if len(norm(it).split()) >= 2:
                intitules.append(norm(it))
    clore()
    return titres, [i for i in intitules if i]


def est_resume(p: str) -> bool:
    """Ligne de résumé des sous-parties : « I. Défauts des plans de campagne… — II. Position des armées… »."""
    return len(re.findall(r"(?:^|[—–-]\s*)(?:[IVXLl1]{1,5}|[A-Z])\s?[.•]\s", p)) >= 2


def proche(a: str, choix: list[str], seuil: float = 0.8) -> bool:
    if a and a in choix:
        return True
    if len(a) < 6:
        return False
    for b in choix:
        if len(a) >= 15 and len(b) >= 15 and a[:25] == b[:25]:
            return True
        if len(a) >= 12 and len(b) >= 12 and (a in b or b in a) and min(len(a), len(b)) / max(len(a), len(b)) > 0.5:
            return True
        m = SequenceMatcher(None, a, b, autojunk=False)
        if m.real_quick_ratio() >= seuil and m.quick_ratio() >= seuil and m.ratio() >= seuil:
            return True
    return False


def decouper(tome: int) -> tuple[list[dict], dict]:
    paras = paragraphes(tome)
    ism = max(k for k, p in enumerate(paras) if k > len(paras) * 0.7 and SOMMAIRE_TOME.search(p))
    ifin = max(k for k in range(ism) if FIN.match(paras[k]))
    titres_sommaire, intitules = lire_sommaire([p for p in paras[ism + 1:] if p != "\f"])
    flux = nettoyer(paras[:ifin])
    mots_avant = sum(len(t.split()) for _, t in flux)

    # blocs d'intertitres : paragraphes en capitales consécutifs (+ date seule « (1796 — 1797.) »)
    blocs, k = [], 0
    textes = [(i, t) for i, (g, t) in enumerate(flux) if g == "texte"]
    while k < len(textes):
        i, t = textes[k]
        # titre illisible (« I L m; MOR E AU - 1 » pour « ULM. — MOREAU. ») : ligne courte suivie du résumé
        titre_abime = (not capitales(t) and len(t) < 60 and not est_resume(t) and not t.startswith("(")
                       and k + 1 < len(textes)
                       and est_resume(textes[k + 1][1]) and not t.rstrip().endswith((",", ";")))
        if (capitales(t) or titre_abime) and not SIGNATURE.match(t):
            lignes, j = [t], k + 1
            while j < len(textes) and (capitales(textes[j][1]) or DATE_SEULE.match(textes[j][1])
                                       or LIAISON.match(textes[j][1])
                                       or (PARENTHESE.match(textes[j][1]) and not REFERENCE.match(textes[j][1]))) \
                    and not SIGNATURE.match(textes[j][1]) and len(lignes) < 5 \
                    and not (CHAPITRE.match(textes[j][1]) and not CHAPITRE.match(lignes[0])
                             and not NOTE_ORDINALE.match(lignes[-1])) \
                    and not CONTENEUR.match(textes[j][1]) and not titre_abime \
                    and not re.search(r"H[ÉE]L[ÈE]NE\.?$", lignes[-1]) \
                    and not (CONTENEUR.match(lignes[0]) and (lignes[0] != "EXTRAITS"
                                                             or any(not LIAISON.match(x) for x in lignes[1:]))):
                lignes.append(textes[j][1])
                j += 1
            suite = textes[j][1] if j < len(textes) else ""
            blocs.append({"i": i, "fin": textes[j - 1][0], "lignes": lignes, "abime": titre_abime,
                          "suivi_du_resume": est_resume(suite) or bool(re.match(r"^\(Pages?\s", suite))})
            k = j
        else:
            k += 1

    captivite = False
    valides = []
    for b in blocs:
        titre = " ".join(l for l in b["lignes"] if not CHAPITRE.match(l) and not DATE_SEULE.match(l)
                         and not PARENTHESE.match(l))
        titre = re.sub(r"(?<=[A-ZÀ-Ü])[1Il\]'’]{1,2}(?=\.?(?:\s|$))", "", titre)    # appel de note collé « EXIL1 »
        n = norm(titre)
        if re.fullmatch(r"(?:la )?captivite", n):
            captivite = True
        if TABLEAU.search(" ".join(b["lignes"])) and not CHAPITRE.match(b["lignes"][0]):
            continue                                        # « TOTAL ........ 57,845 » : capitales d'un tableau
        if re.search(r"\bsainte helene$", n) and re.search(r"\b(?:oeuvres|napol\w*|premier)\b", n) \
                and not n.startswith("rapport") \
                or re.search(r"\b(?:imprimerie|m dccc)\b", n):
            continue                                        # page de titre du tome (« ŒUVRES DE NAPOLÉON PREMIER À SAINTE-HÉLÈNE »)
        ok = (CHAPITRE.match(b["lignes"][0]) or CONTENEUR.match(titre) or NOTE_ORDINALE.match(titre)
              or b["suivi_du_resume"] or proche(n, intitules)
              or any(proche(norm(l), intitules) for l in b["lignes"] if len(norm(l)) >= 10)
              or (captivite and (re.match(r"^(?:À|A|AU|AUX)\s", titre) or AUTRE_AUTEUR.match(titre)
                                 or re.match(r"^(?:NOTE|PREMI|DEUXI|TROISI|QUATRI|OBSERVATIONS|PROTESTATION|TESTAMENT)",
                                             titre))))
        if ok:
            b["titre"] = titre.strip(" .'’") or b["lignes"][0]
            valides.append(b)

    docs, ouvrage, ouvrage_genre = [], None, None
    for a, b in zip(valides, valides[1:] + [None]):
        fin = b["i"] if b else len(flux)
        contenu = flux[a["fin"] + 1:fin]
        corps, notes, resume, residus = [], [], [], []
        for g, t in contenu:
            if g == "note":
                notes.append(t)
            elif g == "residu":
                residus.append(t)
            elif not corps and (len(re.findall(r"[—–]\s*[IVXLl1]{1,5}\.\s", t)) >= 1 or (resume and t.startswith("—"))) \
                    and RESUME.match(t) or (resume and not corps and t.startswith("—")):
                resume.append(t)
            else:
                corps.append(t)
        reference = None                                    # « (Édition de 1823, tome I, pages 470-471.) »
        if corps and REFERENCE.match(corps[0]):
            m = REFERENCE.match(corps[0])
            reference, reste = m.group(0), corps[0][m.end():].strip()
            corps = ([reste] if reste else []) + corps[1:]
        n_mots = sum(len(t.split()) for t in corps)
        est_chap = bool(CHAPITRE.match(a["lignes"][0]))
        chapitre = a["lignes"][0].strip(" .-—") if est_chap else None
        if n_mots < 30 and b is not None and not notes:
            # titre d'ouvrage (« CAMPAGNES D'ITALIE. (1796-1797.) ») : il coiffe les pièces qui suivent
            ouvrage, ouvrage_genre = a["titre"], None
            docs.append({"pos": a["i"], "tome": tome, "ouvrage": ouvrage, "titre": a["titre"], "chapitre": None,
                         "lignes_titre": a["lignes"], "corps": "\n".join(corps), "sommaire": resume, "notes": notes,
                         "residus": residus, "intro_ouvrage": True})
            continue
        if ouvrage_genre is None and ouvrage:
            ouvrage_genre = "chapitres" if est_chap else "pièces"
        elif ouvrage_genre == "chapitres" and not est_chap:
            ouvrage = None                                  # section isolée après un ouvrage en chapitres
        docs.append({"pos": a["i"], "tome": tome, "ouvrage": ouvrage, "titre": a["titre"], "chapitre": chapitre,
                     "date_ligne": next((l for l in a["lignes"] if DATE_SEULE.match(l) or PARENTHESE.match(l) or re.search(r"1[78]\d\d", l)),
                                        None),
                     "lignes_titre": a["lignes"], "reference": reference,
                     "corps": "\n".join(corps), "sommaire": resume, "notes": notes, "residus": residus})

    # page de titre du tome (tout ce qui précède le premier intertitre) : gardée, marquée, hors recherche
    debut = flux[:valides[0]["i"]] if valides else flux
    docs.insert(0, {"pos": 0, "tome": tome, "ouvrage": None, "titre": "page de titre du tome", "chapitre": None,
                    "corps": "\n".join(t for g, t in debut if g == "texte"), "sommaire": [],
                    "notes": [t for g, t in debut if g == "note"], "residus": [t for g, t in debut if g == "residu"],
                    "page_de_titre": True})

    # attribution : niveau et auteur
    for d in docs:
        o, t = norm(d["ouvrage"] or ""), d["titre"]
        temoin = next((nom for cle, nom in TEMOINS if norm(cle) in o), None)
        if d.get("page_de_titre"):
            d["niveau"], d["auteur"] = None, "page de titre (éditeur, Gallica)"
        elif d.get("intro_ouvrage") and len(d["corps"].split()) < 30:
            d["niveau"], d["auteur"] = None, "titre d'ouvrage"
        elif EDITEUR.match(t) or norm(t).startswith("notes biographiques"):
            d["niveau"], d["auteur"] = None, "éditeur (Commission de la Correspondance)"
        elif temoin:
            d["niveau"], d["auteur"] = 3, f"paroles rapportées — {temoin}"
        elif any(COMPAGNON.search(l) for l in d.get("lignes_titre", [t])):
            d["niveau"], d["auteur"] = None, "signée par un compagnon de captivité (souvent sous la dictée de Napoléon)"
        elif any(AUTRE_AUTEUR.match(l) for l in d.get("lignes_titre", [t])):
            d["niveau"], d["auteur"] = None, "autre auteur (pièce citée)"
        elif "captivite" in o or norm(t).startswith("testament"):
            d["niveau"], d["auteur"] = 1, "Napoléon (Sainte-Hélène)"
        else:
            d["niveau"], d["auteur"] = 2, "Napoléon, dictée de Sainte-Hélène"
        d["mots_corps"] = len(d["corps"].split())

    # contrôle : titres du sommaire retrouvés parmi les pièces
    trouves = [norm(d["titre"]) for d in docs] + [norm(d["ouvrage"] or "") for d in docs]
    manquants = [t for t in titres_sommaire if norm(t) and not proche(norm(t), trouves, 0.75)
                 and not any(len(x) >= 8 and norm(t).startswith(x) for x in trouves)]
    mots_apres = sum(len(d["corps"].split()) + len((d.get("reference") or "").split())
                     + sum(len(x.split()) for x in d["sommaire"] + d["notes"] + d["residus"]) for d in docs)
    mots_titres = sum(len(" ".join(b["lignes"]).split()) for b in valides)
    debut = flux[:valides[0]["i"]] if valides else flux
    bilan = {"pieces": len(docs), "titres_sommaire": len(titres_sommaire),
             "titres_sommaire_retrouves": len(titres_sommaire) - len(manquants), "manquants": manquants,
             "intertitres_ecartes": len(blocs) - len(valides),
             "mots": {"avant": mots_avant, "pieces": mots_apres, "titres": mots_titres,
                      "page_de_titre": 0}}
    return docs, bilan


def main() -> None:
    tous, bilans = [], {}
    for t in TOMES:
        docs, bilan = decouper(t)
        for k, d in enumerate(docs, 1):
            d["id"] = f"oeuvres-{t}-p{d.pop('pos'):05d}"       # stable : position dans le tome
        tous += docs
        bilans[t] = bilan
        m = bilan["mots"]
        perte = m["avant"] - m["pieces"] - m["titres"] - m["page_de_titre"]
        print(f"tome {t} : {bilan['pieces']} pièces ; sommaire {bilan['titres_sommaire_retrouves']}/"
              f"{bilan['titres_sommaire']} titres retrouvés ; {bilan['intertitres_ecartes']} capitales écartées ; "
              f"mots {m['avant']} → pièces {m['pieces']} + titres {m['titres']} + page de titre {m['page_de_titre']}"
              f" (écart {perte})")
        for x in bilan["manquants"]:
            print("     manque :", x[:90])
    with open(V2 / "oeuvres.jsonl", "w", encoding="utf-8") as f:
        for d in tous:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")
    niv = Counter((d["niveau"], d["auteur"]) for d in tous)
    mots = Counter()
    for d in tous:
        mots[(d["niveau"], d["auteur"])] += d["mots_corps"]
    print()
    for k, v in niv.most_common():
        print(f"  niveau {k[0]} — {k[1]} : {v} pièces, {mots[k]} mots")
    (V2 / "oeuvres.json").write_text(json.dumps(bilans, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()

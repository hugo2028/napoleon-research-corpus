"""Corrections d'OCR par règles, sans modèle (gratuit) — essai sur l'échantillon de référence.

Ce n'est pas l'idéal (le contexte est réduit à la fréquence des mots dans le corpus et au mot voisin), mais cela ne
coûte rien. Comme pour la méthode par corrections (`v2_corrections.py`) :
- le texte brut n'est jamais modifié ; le script produit une **liste de corrections** (avant, après, règle, champ),
  appliquée à une copie, chaque correction journalisée et réversible ;
- une correction n'est faite que si le corpus entier la confirme (forme fautive rare, forme corrigée fréquente,
  et, quand c'est possible, le mot voisin attesté avec la forme corrigée).

Règles :
  chiffres   « 5oo » → « 500 », « 3o,ooo » → « 30,000 », « i5o » → « 150 » (lettres prises pour des chiffres
             dans un nombre qui contient déjà un vrai chiffre)
  lettres    mot rare dont une ou deux confusions d'OCR typiques (u/n, l/t, h/b, R/B, c/e, i/r…) donnent un mot
             fréquent : « eufin » → « enfin », « Hivoli » → « Rivoli », « côlé » → « côté »
  colles     mot rare fait de deux mots fréquents : « trèspetit » → « très petit », « dePesaro » → « de Pesaro »
  coupes     mot coupé par un tiret resté : « pren-drez », « pren- drez » → « prendrez »
  appels     appel de note collé : « magona1 » → « magona »
  tirets     tiret parasite avant la ponctuation : « expéditions-. » → « expéditions. »
  noms       (option --noms) nom propre abîmé réparé d'après le lexique daté Wikidata / Wikipédia
             (graphe/donnees/lexique_noms.json, graphe/scripts/lexique_noms.py) : « BERTH1ER » → « BERTHIER »,
             « DEGRÉS » → « DECRÈS ». Toutes les conditions doivent tenir :
             - la forme lue commence par une capitale, a au moins 4 lettres, est absente du lexique et de Panckoucke
               (graphie d'époque attestée : on n'y touche pas) et rare dans le corpus : ≤ 2 occurrences (forme
               corrigée ≥ 10 fois plus fréquente), ou faute répétée au plus 1/50 de la forme corrigée (« Hivoli »
               13, « Rivoli » 643 ; option --noms-strict pour s'en tenir à ≤ 2) ;
             - une forme du lexique, valable à la date de la pièce, est à distance d'édition pondérée faible (une
               confusion d'OCR connue coûte 0,5, toute autre opération 1 ; au plus 0,5 sous 6 lettres, 1 sous 8,
               1,5 au-delà ; au plus 2 opérations ; une opération hors confusion connue au plus, et seulement si
               le mot porte un indice d'OCR : chiffre, signe, capitales mêlées ; jamais un mot seulement allongé
               ou tronqué), et c'est la seule (sinon : pas de correction, ambiguïté notée) ;
             - la forme corrigée est attestée dans le corpus (≥ 3 fois),
               presque toujours avec une capitale (≥ 80 %), et ne diffère pas de la forme lue que par les accents
               (on ne modernise pas) ;
             - la forme lue n'est jamais écrite en minuscule dans le corpus (sinon c'est un mot commun) ; la
               première lettre ne change que par une confusion d'OCR connue ;
             - elle est écrite comme le corpus l'écrit le plus souvent (graphie d'époque), dans la casse de la
               forme lue. Chaque correction porte le QID et la provenance de la forme.

Lexique : tout le texte v2 (Correspondance, Œuvres, bulletins, recueils, opuscules) et Panckoucke (texte saisi à la
main par le projet Gutenberg, donc sans fautes d'OCR, qui sert de témoin des bonnes formes).

    python scripts/v2_corrections_regles.py            # lexique, corrections, notation contre l'étalon
    python scripts/v2_corrections_regles.py --noms     # idem, avec la règle « noms » (sorties regles_noms_*)
    python scripts/v2_corrections_regles.py --noms-strict   # règle « noms », rareté absolue seule
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from v2_evaluer_nettoyage import temoin  # noqa: E402

V2 = ROOT / "data" / "v2"
ECH = ROOT / "napoleon-corpus" / "metadata" / "v2_echantillon"
ESSAIS = V2 / "essais"
SOURCES = ["documents_struct", "oeuvres", "bulletins_complement", "recueils", "opuscules", "panckoucke"]
CHAMPS = ("titre", "destinataire", "ligne_date", "corps", "signature", "provenance", "notes", "texte_editeur",
          "bloc_ordre", "contexte_editeur", "intitule", "chapitre")
LETTRES = "A-Za-zÀ-ÖØ-öø-ÿŒœÆæ"
MOT = re.compile(rf"[{LETTRES}]+")

# confusions d'OCR typiques (forme lue → forme possible), à une ou deux positions par mot
CONFUSIONS = [("u", "n"), ("n", "u"), ("l", "t"), ("t", "l"), ("h", "b"), ("b", "h"), ("c", "e"), ("e", "c"),
              ("i", "r"), ("r", "i"), ("i", "l"), ("l", "i"), ("rn", "m"), ("m", "rn"), ("li", "h"), ("ii", "n"),
              ("ni", "m"), ("cl", "d"), ("R", "B"), ("B", "R"), ("H", "R"), ("v", "y"), ("y", "v"), ("f", "s"),
              ("s", "f"), ("o", "e"), ("e", "o"), ("e", "é"), ("à", "a"), ("â", "a"),
              ("è", "é"), ("é", "è"), ("ê", "é"), ("à", "â"), ("c", "o"), ("o", "c"), ("Rb", "Rh"), ("t", "f"),
              ("I", "l"), ("l", "I"), ("K", "R"), ("G", "C"), ("C", "G"), ("D", "B"), ("E", "F"), ("F", "E")]
CHIFFRES = str.maketrans({"o": "0", "O": "0", "i": "1", "I": "1", "l": "1"})


def textes(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, list):
        for x in v:
            yield from textes(x)
    elif isinstance(v, dict):
        for x in v.values():
            yield from textes(x)


def lexique(noms: bool = False):
    """Fréquences des mots (forme exacte et minuscule) et des paires de mots voisins (minuscules).
    Avec noms=True, en plus et dans la même lecture : fréquences des jetons de nom (lettres, avec les chiffres et
    signes que l'OCR met à la place d'une lettre : « Berth1er », « J)aru »), forme exacte, et l'ensemble des
    jetons pliés de Panckoucke (témoin sans OCR)."""
    f, fl, bi = Counter(), Counter(), Counter()
    ft, pan = Counter(), set()
    for s in SOURCES:
        for l in open(V2 / f"{s}.jsonl", encoding="utf-8"):
            o = json.loads(l)
            for k in CHAMPS:
                for t in textes(o.get(k)):
                    ws = MOT.findall(t)
                    f.update(ws)
                    lw = [w.lower() for w in ws]
                    fl.update(lw)
                    bi.update(zip(lw, lw[1:]))
                    if noms:
                        js = JETON.findall(t)
                        ft.update(js)
                        if s == "panckoucke":
                            pan.update(plier(j) for j in js)
    return (f, fl, bi, ft, pan) if noms else (f, fl, bi)


# --- règle « noms » : noms propres abîmés, réparés d'après le lexique daté Wikidata / Wikipédia ---------------------

def plier(s: str) -> str:
    s = unicodedata.normalize("NFKD", (s or "").lower().replace("’", "'"))
    return "".join(c for c in s if not unicodedata.combining(c))


LEXIQUE_NOMS = ROOT / "graphe" / "donnees" / "lexique_noms.json"
# jeton de nom : commence par une lettre ; chiffres et signes admis seulement entre deux lettres (« Berth1er ») ;
# un chiffre final est un appel de note (règle « appels »), pas une lettre ; une parenthèse finale après i, l, j est
# souvent un « d » mal lu (« TALLEYRANI) »)
JETON = re.compile(rf"(?<![\w|!\\])[{LETTRES}](?:[{LETTRES}]|[0-9|!\\)(>](?=[{LETTRES}]))*(?:(?<=[iIlJj1|])\)(?!\w))?")
# confusions d'OCR (forme lue → forme vraie), en minuscules sans accents : celles de CONFUSIONS, et les chiffres
# ou signes lus à la place d'une lettre ; coût 0,5 au lieu de 1
_SIMPLES = {(a.lower(), b.lower()) for a, b in CONFUSIONS if len(a) == 1 and len(b) == 1}
_SIMPLES |= {("1", "i"), ("1", "l"), ("1", "t"), ("l", "1"), ("|", "l"), ("|", "i"), ("!", "l"), ("!", "i"),
             ("0", "o"), ("5", "s"), ("6", "b"), ("8", "b"), ("x", "n"), ("q", "o"), ("q", "g"), ("v", "y"),
             ("k", "r"), ("g", "c"), ("c", "g"), ("d", "b"), ("b", "d"), ("j", "i"), ("i", "j")}
_MULTIPLES = {(a.lower(), b.lower()) for a, b in CONFUSIONS if len(a) + len(b) > 2}
_MULTIPLES |= {("in", "m"), ("ri", "n"), ("i)", "d"), ("j)", "d"), ("l)", "d"), ("vv", "w"), ("\\/", "v"),
               ("\\", "n"), ("ll", "u"), ("u", "ll"), ("h", "li"), ("u", "li"), ("li", "u")}
SIMPLES = {(plier(a), plier(b)) for a, b in _SIMPLES if plier(a) != plier(b)}
MULTIPLES = {(plier(a), plier(b)) for a, b in _MULTIPLES}


def distance_ocr(a: str, b: str) -> tuple[float, int]:
    """Distance d'édition pondérée de la forme lue a à la forme b (pliées) : (coût, nombre d'opérations).
    Confusion d'OCR connue 0,5 (une lettre, ou « rn » → « m », « li » → « h »…), autre opération 1."""
    n, m = len(a), len(b)
    D = [[(0.0, 0)] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        D[i][0] = (float(i), i)
    for j in range(1, m + 1):
        D[0][j] = (float(j), j)
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            c, o = D[i - 1][j - 1]
            if a[i - 1] == b[j - 1]:
                best = (c, o)
            else:
                best = (c + (0.5 if (a[i - 1], b[j - 1]) in SIMPLES else 1.0), o + 1)
            for (x, y), (cx, ox) in (((1, 0), D[i - 1][j]), ((0, 1), D[i][j - 1])):
                if (cx + 1, ox + 1) < best:
                    best = (cx + 1, ox + 1)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                ct, ot = D[i - 2][j - 2]
                if (ct + 1, ot + 1) < best:
                    best = (ct + 1, ot + 1)
            for x, y in MULTIPLES:
                lx, ly = len(x), len(y)
                if i >= lx and j >= ly and a[i - lx:i] == x and b[j - ly:j] == y:
                    ct, ot = D[i - lx][j - ly]
                    if (ct + 0.5, ot + 1) < best:
                        best = (ct + 0.5, ot + 1)
            D[i][j] = best
    return D[n][m]


def _effacements(s: str, n: int = 2) -> set[str]:
    out, front = {s}, {s}
    for _ in range(n):
        front = {x[:i] + x[i + 1:] for x in front for i in range(len(x))}
        out |= front
    return out


class Noms:
    """La règle « noms ». Index : formes du lexique en un mot (pliées) → entrées datées ; recherche des voisines
    par effacements (SymSpell, 2 au plus), puis distance pondérée."""
    RARE = 2                 # occurrences au plus de la forme lue dans tout le corpus (rareté absolue)
    RAPPORT = 10             # … et la forme corrigée au moins 10 fois plus fréquente
    RAPPORT_RELATIF = 50     # rareté relative : faute d'OCR répétée (« Hivoli » 13 fois, « Rivoli » 643), admise si
                             # la forme corrigée est au moins 50 fois plus fréquente (même rapport que « lettres »)
    ATTESTEE = 3             # occurrences au moins de la forme corrigée
    CAPITALE = 0.8           # part des occurrences de la forme corrigée qui commencent par une capitale

    def __init__(self, ft: Counter, pan: set, chemin: Path = LEXIQUE_NOMS, relatif: bool = True):
        lex = json.loads(chemin.read_text(encoding="utf-8"))["formes"]
        self.relatif = relatif
        self.pan = pan
        self.fc, self.cap = Counter(), Counter()
        graphies: dict[str, Counter] = {}
        for w, n in ft.items():
            k = plier(w)
            self.fc[k] += n
            if w[0].isupper():
                self.cap[k] += n
        self.entrees: dict[str, list[dict]] = {}
        self.graphie: dict[str, str] = {}
        for forme, es in lex.items():
            k = plier(forme)
            self.entrees.setdefault(k, []).extend(dict(e, forme=forme) for e in es)
            if re.fullmatch(rf"[{LETTRES}]+(?:-[{LETTRES}]+)*", forme) and len(k) >= 4:
                graphies.setdefault(k, Counter())[forme] += 0
        # graphie retenue : celle que le corpus emploie le plus (graphie d'époque), sinon celle du lexique
        for w, n in ft.items():
            k = plier(w)
            if k in graphies and w[0].isupper() and not w.isupper():
                graphies[k][w] += n
        for k, c in graphies.items():
            self.graphie[k] = c.most_common(1)[0][0]
        self.index: dict[str, list[str]] = {}
        for k in self.graphie:
            for e in _effacements(k):
                self.index.setdefault(e, []).append(k)
        self.ambigus: list[dict] = []

    @staticmethod
    def valable(e: dict, debut: int | None, fin: int | None) -> bool:
        """La forme vaut-elle pour toute la période [debut, fin] (années) ? Pièce sans date : valable à un moment
        de 1793–1821."""
        d = int(str(e["debut"])[:4]) if e.get("debut") else None
        f = int(str(e["fin"])[:4]) if e.get("fin") else None
        if debut is None and fin is None:
            return (d is None or d <= 1821) and (f is None or f >= 1793)
        a, b = (debut or fin), (fin or debut)
        return (d is None or d <= a) and (f is None or b <= f)

    def candidats(self, w: str, debut: int | None, fin: int | None) -> list[tuple[float, str, list[dict]]]:
        k = plier(w)
        # indice d'OCR : chiffre ou signe dans le mot, ou capitales mêlées (« MioUis », « NAroLÉoN »)
        indice = not k.isalpha() or bool(re.search(r"[^\W\d_][A-ZÀ-Þ]", w[1:]) and not w.isupper()) or \
            bool(re.search(r"[a-zà-ÿ]", w[1:]) and sum(ch.isupper() for ch in w) > len(w) / 2)
        vus, out = set(), []
        for e in _effacements(k):
            for c in self.index.get(e, ()):
                if c in vus or c == k:
                    continue
                vus.add(c)
                # première lettre : seulement une confusion d'OCR connue (« Hivoli », « Beggio »), jamais une
                # lettre ajoutée ou ôtée (« LEMPIRE » n'est pas « Empire » : l'apostrophe est perdue)
                if k[0] != c[0] and (k[0], c[0]) not in SIMPLES and                         not any(k.startswith(x) and c.startswith(y) for x, y in MULTIPLES):
                    continue
                if k.startswith(c) or c.startswith(k):     # mot allongé ou tronqué (« Léopol », « Lombardi ») :
                    continue                               # un autre mot, pas une lettre mal lue
                if k[:-1] == c[:-1] and k[-1] in "aeiouy" and c[-1] in "aeiouy":
                    continue                               # voyelle finale seule : autre langue (« Camillo »)
                cout, ops = distance_ocr(k, c)
                seuil = 0.5 if len(k) < 6 else 1.0 if len(k) < 8 else 1.5
                dures = round(2 * cout) - ops               # opérations hors confusions d'OCR connues
                # une opération hors confusion connue n'est admise que si le mot porte un indice d'OCR (chiffre ou
                # signe : « La6alle », ou capitales mêlées : « NAroLÉoN ») ; sinon c'est souvent un autre nom
                # (« Asperg », « Verdet ») ou une graphie d'époque (« Wirtemberg »)
                if cout > seuil or ops > 2 or dures > 1 or (dures and not indice):
                    continue
                ents = [x for x in self.entrees[c] if self.valable(x, debut, fin)]
                if ents:
                    out.append((cout, c, ents))
        return sorted(out, key=lambda x: x[0])

    def examiner(self, w: str, debut: int | None, fin: int | None) -> dict | None:
        """{forme, cout, qids, sources, entites} si la forme lue doit être corrigée, None sinon (ambiguïté notée)."""
        k = plier(w)
        lettres = sum(ch.isalpha() for ch in w)
        if lettres < 4 or not w[0].isupper() or k in self.entrees or k in self.pan:
            return None
        n = self.fc[k]
        if n > self.cap[k]:                     # aussi écrit en minuscule : un mot commun (« NAPPES »), pas un nom
            return None
        if n > self.RARE and not self.relatif:
            return None
        rapport = self.RAPPORT if n <= self.RARE else self.RAPPORT_RELATIF
        cs = self.candidats(w, debut, fin)
        cs = [c for c in cs if self.fc[c[1]] >= max(self.ATTESTEE, rapport * n)
              and self.cap[c[1]] >= self.CAPITALE * self.fc[c[1]]]
        if not cs:
            return None
        if len(cs) > 1:
            self.ambigus.append({"forme": w, "candidats": [self.graphie[c[1]] for c in cs[:6]],
                                 "debut": debut, "fin": fin})
            return None
        cout, c, ents = cs[0]
        g = self.graphie[c]
        if sum(ch.isupper() for ch in w) > sum(ch.islower() for ch in w):     # « BERTH1ER », « NAroLÉoN »
            g = g.upper()
        return {"forme": g, "cout": cout, "qids": sorted({e["qid"] for e in ents if e.get("qid")}),
                "sources": sorted({e["source"] for e in ents}), "entites": ents}

    def corriger(self, s: str, debut: int | None, fin: int | None, note) -> str:
        def f(m):
            r = self.examiner(m.group(0), debut, fin)
            if not r:
                return m.group(0)
            return note(m.group(0), r["forme"], "noms", qids=r["qids"], sources=r["sources"], cout=r["cout"])
        return JETON.sub(f, s)


class Correcteur:
    def __init__(self, f: Counter, fl: Counter, bi: Counter, noms: "Noms | None" = None):
        self.f, self.fl, self.bi = f, fl, bi
        self.noms = noms
        self.cache: dict[str, tuple[str, str] | None] = {}

    def rare(self, w: str) -> bool:
        return self.fl[w.lower()] <= 2

    def variantes(self, w: str, n: int = 2):
        """Mots obtenus par une ou deux confusions d'OCR."""
        vus = {w}
        front = [w]
        for _ in range(n):
            nouv = []
            for m in front:
                for a, b in CONFUSIONS:
                    i = m.find(a)
                    while i >= 0:
                        v = m[:i] + b + m[i + len(a):]
                        if v not in vus:
                            vus.add(v)
                            nouv.append(v)
                        i = m.find(a, i + 1)
            yield from ((v, _ + 1) for v in nouv)
            front = nouv

    def mot(self, w: str, avant: str | None, apres: str | None) -> tuple[str, str] | None:
        """Correction d'un mot isolé (lettres confondues ou deux mots collés), ou None."""
        if len(w) < 4 or not self.rare(w) or w.isupper():
            return None
        meilleur = None
        for v, n in self.variantes(w):
            fv = self.fl[v.lower()]
            seuil = 30 if n == 1 else 200
            if fv >= seuil and fv >= 50 * max(1, self.fl[w.lower()]):
                if w[0].isupper() != v[0].isupper():
                    continue
                if meilleur is None or (n, -fv) < (meilleur[2], -meilleur[1]):   # le moins de confusions d'abord
                    meilleur = (v, fv, n)
        if meilleur:
            v = meilleur[0]
            ctx = [(avant.lower(), v.lower()) if avant else None, (v.lower(), apres.lower()) if apres else None]
            ctx = [c for c in ctx if c]
            # le mot voisin doit être attesté avec la forme corrigée (sauf mot très fréquent et une seule confusion)
            if any(self.bi[c] for c in ctx) or (meilleur[2] == 1 and meilleur[1] >= 1000):
                return v, "lettres"
        # deux mots collés : coupure en deux mots fréquents, attestés ensemble
        for i in range(2, len(w) - 1):
            g, d = w[:i], w[i:]
            camel = g[-1].islower() and d[0].isupper()
            if w[0].isupper() and not camel:             # nom propre en un mot (« Hauteville ») : on ne coupe pas
                break
            if camel and g[0].isupper():                   # « HauteLoire » : trait d'union perdu, pas une espace
                break
            if (len(g) >= 2 or g.lower() in ("à", "a", "y")) and len(d) >= 2 and \
                    self.fl[g.lower()] >= 50 and self.fl[d.lower()] >= (5 if camel else 50) and \
                    (self.bi[(g.lower(), d.lower())] >= 3 or camel):
                return f"{g} {d}", "colles"
        return None

    def corriger(self, s: str, debut: int | None = None, fin: int | None = None) -> tuple[str, list[dict]]:
        """debut, fin : années de la pièce (pour la règle « noms ») ; None = pièce sans date."""
        if not s:
            return s, []
        journal = []

        def note(av, ap, regle, **plus):
            journal.append({"avant": av, "apres": ap, "regle": regle, **plus})
            return ap

        # 1. nombres : lettres prises pour des chiffres, dans un nombre qui contient un vrai chiffre
        def nombre(m):
            t = m.group(0)
            if not re.search(r"\d", t) or not re.search(r"[oOiIl]", t):
                return t
            corps, fin = re.match(r"(.*?)(e|er|re|me)?$", t).groups()
            if re.search(r"[oOiIl]{2,}$", corps) is None and not re.search(r"\d[oOiIl]|[oOiIl]\d", corps):
                return t
            return note(t, corps.translate(CHIFFRES) + (fin or ""), "chiffres")
        s = re.sub(r"(?<![\w])[\doOiIl]*\d[\doOiIl]*(?:[,.][\doOiIl]{3})*(?:e|er|re|me)?(?![\w])", nombre, s)
        s = re.sub(r"(?<![\w])[oOiIl]+\d[\doOiIl]*(?:[,.][\doOiIl]{3})*(?![\w])", nombre, s)

        # 2. mots coupés par un tiret resté (« pren-drez », « pren- drez »)
        def coupe(m):
            g, d = m.group(1), m.group(3)
            j = g + d
            if self.fl[j.lower()] >= 10 and (self.fl[g.lower()] < 20 or self.fl[d.lower()] < 20) and \
                    self.fl[j.lower()] >= 5 * self.bi[(g.lower(), d.lower())]:
                return note(m.group(0), j, "coupes")
            return m.group(0)
        s = re.sub(rf"([{LETTRES}]+)(-\s?|-\n)([{LETTRES}]+)", coupe, s)

        # 3. appels de note collés (« magona1 ») : mot connu suivi d'un chiffre 1 à 4
        def appel(m):
            w = m.group(1)
            if self.fl[w.lower()] >= 20 and len(w) >= 3:
                return note(m.group(0), w, "appels")
            return m.group(0)
        s = re.sub(rf"(?<![\w])([{LETTRES}]{{3,}})([1-4])(?![\w])", appel, s)

        # 4. tiret parasite avant la ponctuation
        s = re.sub(rf"(?<=[{LETTRES}])-(?=[.,;:])", lambda m: note("-", "", "tirets") or "", s)

        # 5. mots : lettres confondues, mots collés
        ws = list(MOT.finditer(s))
        out, last = [], 0
        for k, m in enumerate(ws):
            w = m.group(0)
            av = ws[k - 1].group(0) if k else None
            ap = ws[k + 1].group(0) if k + 1 < len(ws) else None
            r = self.mot(w, av, ap)
            out.append(s[last:m.start()])
            if r:
                out.append(note(w, r[0], r[1]))
            else:
                out.append(w)
            last = m.end()
        out.append(s[last:])
        s = "".join(out)

        # 6. noms propres abîmés (option --noms), d'après le lexique daté
        if self.noms is not None:
            s = self.noms.corriger(s, debut, fin, note)
        return s, journal


def appliquer(corr: Correcteur, ech: list[dict], ref: dict) -> tuple[dict, list[dict]]:
    """Corrige une copie de chaque pièce de l'échantillon ; renvoie les sorties et le journal."""
    sorties, journal = {}, []
    for o in ech:
        s = temoin(o, ref[o["id"]], "identite")
        d = ref[o["id"]].get("date_v2")                 # date des règles v2 (pas celle de l'étalon)
        an = int(d[:4]) if d else None
        avant = len(journal)
        for k in ("texte", "signature", "provenance"):
            s[k], j = corr.corriger(s[k], an, an)
            journal += [dict(x, id=o["id"], champ=k) for x in j]
        s["en_tete"] = dict(s["en_tete"])
        for k, v in s["en_tete"].items():
            s["en_tete"][k], j = corr.corriger(v, an, an)
            journal += [dict(x, id=o["id"], champ=k) for x in j]
        notes = []
        for n in s["notes_editeur"]:
            t, j = corr.corriger(n, an, an)
            notes.append(t)
            journal += [dict(x, id=o["id"], champ="notes") for x in j]
        s["notes_editeur"] = notes
        s["journal"] = {"corrections": len(journal) - avant}
        sorties[o["id"]] = s
    return sorties, journal


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--noms", action="store_true", help="ajoute la règle « noms » (lexique daté Wikidata/Wikipédia)")
    ap.add_argument("--noms-strict", action="store_true", help="règle « noms », forme lue ≤ 2 occurrences seulement")
    args = ap.parse_args()
    args.noms = args.noms or args.noms_strict
    ech = json.load(open(ECH / "echantillon.json", encoding="utf-8"))
    ref = {r["id"]: r for r in json.load(open(ECH / "reference.json", encoding="utf-8"))}
    print("lexique…", flush=True)
    if args.noms:
        f, fl, bi, ft, pan = lexique(noms=True)
        corr = Correcteur(f, fl, bi, Noms(ft, pan, relatif=not args.noms_strict))
    else:
        corr = Correcteur(*lexique())
    sorties, journal = appliquer(corr, ech, ref)
    nom = ("regles_noms_strict" if args.noms_strict else "regles_noms") if args.noms else "regles"
    ESSAIS.mkdir(parents=True, exist_ok=True)
    out = ESSAIS / f"{nom}_applique.json"
    out.write_text(json.dumps(sorties, ensure_ascii=False, indent=1), encoding="utf-8")
    (ESSAIS / f"{nom}_journal.json").write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(journal)} corrections : " + ", ".join(f"{k} {v}" for k, v in Counter(x['regle'] for x in journal).items()))
    if args.noms:
        print(f"{len(corr.noms.ambigus)} noms ambigus laissés tels quels")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "v2_evaluer_nettoyage.py"), "--sortie", str(out)])


if __name__ == "__main__":
    main()

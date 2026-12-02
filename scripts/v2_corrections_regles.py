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

Lexique : tout le texte v2 (Correspondance, Œuvres, bulletins, recueils, opuscules) et Panckoucke (texte saisi à la
main par le projet Gutenberg, donc sans fautes d'OCR, qui sert de témoin des bonnes formes).

    python scripts/v2_corrections_regles.py            # lexique, corrections, notation contre l'étalon
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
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


def lexique() -> tuple[Counter, Counter, Counter]:
    """Fréquences des mots (forme exacte et minuscule) et des paires de mots voisins (minuscules)."""
    f, fl, bi = Counter(), Counter(), Counter()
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
    return f, fl, bi


class Correcteur:
    def __init__(self, f: Counter, fl: Counter, bi: Counter):
        self.f, self.fl, self.bi = f, fl, bi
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

    def corriger(self, s: str) -> tuple[str, list[dict]]:
        if not s:
            return s, []
        journal = []

        def note(av, ap, regle):
            journal.append({"avant": av, "apres": ap, "regle": regle})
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
        return "".join(out), journal


def main() -> None:
    ech = json.load(open(ECH / "echantillon.json", encoding="utf-8"))
    ref = {r["id"]: r for r in json.load(open(ECH / "reference.json", encoding="utf-8"))}
    print("lexique…", flush=True)
    corr = Correcteur(*lexique())
    sorties, journal = {}, []
    for o in ech:
        s = temoin(o, ref[o["id"]], "identite")
        for k in ("texte", "signature", "provenance"):
            s[k], j = corr.corriger(s[k])
            journal += [dict(x, id=o["id"], champ=k) for x in j]
        s["en_tete"] = dict(s["en_tete"])
        for k, v in s["en_tete"].items():
            s["en_tete"][k], j = corr.corriger(v)
            journal += [dict(x, id=o["id"], champ=k) for x in j]
        notes = []
        for n in s["notes_editeur"]:
            t, j = corr.corriger(n)
            notes.append(t)
            journal += [dict(x, id=o["id"], champ="notes") for x in j]
        s["notes_editeur"] = notes
        s["journal"] = {"corrections": len([x for x in journal if x["id"] == o["id"]])}
        sorties[o["id"]] = s
    ESSAIS.mkdir(parents=True, exist_ok=True)
    out = ESSAIS / "regles_applique.json"
    out.write_text(json.dumps(sorties, ensure_ascii=False, indent=1), encoding="utf-8")
    (ESSAIS / "regles_journal.json").write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(journal)} corrections : " + ", ".join(f"{k} {v}" for k, v in Counter(x['regle'] for x in journal).items()))
    subprocess.run([sys.executable, str(ROOT / "scripts" / "v2_evaluer_nettoyage.py"), "--sortie", str(out)])


if __name__ == "__main__":
    main()

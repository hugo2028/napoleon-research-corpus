"""Les défis de la conversation (docs/JEU_MECANIQUES.md) : trois petits jeux tirés des lettres servies, sans modèle.

Napoléon (par le narrateur) propose un défi au détour d'un récit ; l'interface affiche une carte sous sa réponse. Le
défi part toujours des lettres du tour (ou de la période dont on parle), jamais d'un quiz détaché :

  - « frise »  (Timeline, Wikitrivia) : les lettres déjà racontées sont posées sur une frise, avec leur date ; le
               visiteur y replace, une à une, 3 lettres de la même époque dont la date est effacée. Chaque carte
               jouée rejoint la frise à sa vraie place (elle devient un repère pour la suivante). 100 points pour la
               bonne case, 50 pour la case voisine ;
  - « estime » (Heardle, Framed, Chronophoto, GeoGuessr) : une lettre de la même époque, dont la date est effacée,
               se découvre par étapes (deux phrases, puis davantage, puis le lieu d'en-tête) ; le visiteur place sa
               date sur une réglette où sont marquées les lettres racontées. Points selon l'écart en jours, multipliés
               par la part de lettre encore cachée. Trois essais, avec « plus tôt / plus tard » et « brûlant / froid » ;
  - « mot »    (Wordle, la citation à trou) : une phrase de la lettre que Napoléon vient de citer, un mot effacé.
               Six essais, retour lettre par lettre (bien placée, présente, absente), un indice (première lettre) ;
  - « tableau »: le jeu « ce que Napoléon n'a pas pu voir » du prototype, mais autour de l'œuvre épinglée au
               chevalet pendant le récit (elle est l'intruse si elle est postérieure à 1821, sinon l'une des œuvres
               qu'il a pu voir). Vérifié par la route de l'enquête (/enquete/verifier).

Pièces admises : celles du jeu d'enquête (napoleon_enquete.Enquetes.pieces() : date sûre, en-tête qui confirme la
date, aucune date restante après effacement) pour « frise » et « estime » ; pour « mot », une lettre servie de date
sûre (date_reliable = 1), dont la date est de toute façon montrée. La clé reste sur le serveur (jeton chiffré et
signé, même coffre que l'enquête). Aucun appel de modèle : génération et correction sont gratuites.

Essai et contrôle sans serveur (gratuit) :
    python pipeline/napoleon_defis.py --mecanique frise
    python pipeline/napoleon_defis.py --controle 50       # 50 défis par mécanique, contrôlés (jouabilité, fuites)
"""
from __future__ import annotations

import datetime as dt
import json
import math
import random
import re
import sqlite3
import sys
import time
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
ROOT_DEFIS = Path(__file__).resolve().parent.parent
from napoleon_enquete import (DB, EFFACE, Enquetes, ErreurEnquete, effacer_dates, fuites,  # noqa: E402
                              lire_en_tete, sans_accents, titre_sans_numero)

MECANIQUES = ("frise", "estime", "mot", "tableau")
# L'objet de la scène qui porte la loupe pour chaque mécanique (identifiants des objets d'avatar.js / decorScene.js),
# dans l'ordre de préférence : le premier présent dans le décor porte la loupe.
OBJETS = {"frise": ["cartonnier", "lettres"], "estime": ["lettres", "cartonnier"], "mot": ["lettres"],
          "tableau": ["tableau", "chevalet"]}

FRISE_CARTES = 3                 # lettres à replacer
FRISE_REPERES = 3                # lettres racontées posées sur la frise, au plus
FRISE_ECART = 3                  # jours d'écart minimal entre deux dates de la frise (case unique)
FRISE_EXTRAIT = 650
FENETRES = (30, 90, 180, 365, 730)   # élargissement de l'époque autour des lettres racontées, en jours

# « À ma place » : la situation et les trois choix sont rédigés par l'archiviste, qui lit la lettre ; le programme
# vérifie que la décision citée figure mot pour mot dans la lettre, mélange les choix et garde la clé dans le jeton.
TABLEAU_ECART = 5               # « Quel tableau ? » : années d'écart minimales des leurres
_TABLEAUX = ROOT_DEFIS / "napoleon-corpus" / "metadata" / "tableaux.json"
_IMAGES_TABLEAUX = ROOT_DEFIS / "web" / "decor" / "tableaux"


def _catalogue_tableaux() -> list[dict]:
    """Les œuvres que l'archiviste peut épingler, dont l'image est dans le décor."""
    try:
        cat = json.loads(_TABLEAUX.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return [t for t in cat if (_IMAGES_TABLEAUX / f"{t['id']}.jpg").exists()]


PLACE_OBJETS = ["lettres", "cartonnier"]
PLACE_CITATION_MIN = 25          # caractères : une décision, pas un mot isolé
PLACE_CHOIX_MAX = 160
PLACE_SITUATION_MAX = 600

ESTIME_ESSAIS = 3
ESTIME_JUSTE = 7                 # jours : à 7 jours près, l'estime est juste
ESTIME_MARGE = 365               # la réglette couvre les lettres racontées, plus un an de chaque côté
ESTIME_ETAPES = (220, 520, 1000, None)   # caractères montrés à chaque étape (None : toute la lettre)
ESTIME_FACTEURS = (1.0, 0.85, 0.7, 0.55, 0.4)   # part des points selon l'étape (la dernière : le lieu révélé)

MOT_ESSAIS = 6
MOT_POINTS = (100, 85, 70, 55, 40, 25)
MOT_INDICE = 20                  # points retirés pour la première lettre
MOT_LONGUEUR = (5, 10)
PHRASE = (50, 260)               # longueur d'une phrase à trou tirée de la lettre (sans citation choisie)

# Mots-outils et formes des verbes les plus courants : un mot à retrouver doit porter du sens. Liste linguistique,
# pas une connaissance du sujet.
MOTS_OUTILS = set("""
alors aussi autre autres avant avec avoir avais avait avaient avez aviez avions avons ayant ayez cela celle celles
celui ceux cette chaque comme comment contre dans depuis desquels devant devez devoir doivent donc dont elles encore
entre etaient etait etant etes etiez etions etre faire faisait fasse faut fera ferai ferez feront font jamais jusque
leurs lorsque mais meme memes moins notre nouveau nouvelle parce pendant peut peuvent peux plus plusieurs point
pourquoi pourra pourrai pourrez pourront pouvez pouvoir premier premiere puisque quand quel quelle quelles quels
quelque quelques sans sera serai serais serait seraient serez seront soient soit sont sous suis tandis tant toujours
toute toutes tous tres trop vers voici voila votre vouloir voulez vous nous leur elle mieux bien aucun aucune
quoique ainsi apres aupres autant autour chez combien deja desormais dessus dessous enfin ensuite environ hier
ici neanmoins parmi partout peu personne pres presque quiconque rien selon sinon surtout tard tot vite cependant
lequel laquelle lesquels lesquelles auquel auxquels duquel celui-ci celle-ci ceux-ci quoi ailleurs aujourd
demain monsieur madame citoyen cousin
""".split())

_RE_MOT = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿŒœ]+(?:-[A-Za-zÀ-ÖØ-öø-ÿŒœ]+)*")
_RE_PHRASE = re.compile(r"(?<=[.!?;])(?<!\b[A-Z]\.)\s+")      # « M. Mollien » ne coupe pas la phrase
_RE_LIGNE_EFFACEE = re.compile(r"^[\s\[\]…().,;:-]*$")


def _norm(s: str) -> str:
    """Minuscules, sans accents, œ → oe : la comparaison des mots ne dépend pas des accents."""
    s = (s or "").replace("œ", "oe").replace("Œ", "oe").replace("æ", "ae")
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn").lower()


def _date(s: str) -> dt.date:
    return dt.date.fromisoformat(s[:10])


def retour_lettres(proposition: str, mot: str) -> list[str]:
    """Retour façon Wordle, sur les formes sans accents : « juste » (bien placée), « present », « absent ».
    Une lettre répétée n'est marquée présente qu'autant de fois qu'elle figure dans le mot."""
    p, m = _norm(proposition), _norm(mot)
    out = ["absent"] * len(p)
    reste: dict[str, int] = {}
    for i, c in enumerate(p):
        if i < len(m) and c == m[i]:
            out[i] = "juste"
        elif i < len(m):
            reste[m[i]] = reste.get(m[i], 0) + 1
    for i, c in enumerate(p):
        if out[i] != "juste" and reste.get(c, 0) > 0:
            out[i] = "present"
            reste[c] -= 1
    return out


class Defis:
    """Générateur et vérificateur des défis. Partage les pièces admises et le coffre du jeu d'enquête."""

    def __init__(self, enquetes: Enquetes):
        self.E = enquetes
        self.conn = enquetes.conn
        self.coffre = enquetes.coffre
        self._lettre_de: dict[int, int] | None = None

    # ── Lettres ─────────────────────────────────────────────────────────────
    def lettre(self, cid) -> int:
        """Identifiant de la lettre entière à laquelle appartient un passage."""
        if self._lettre_de is None:
            self.E.pieces()                     # calcule aussi l'index des lettres
            self._lettre_de = {p: lid for lid, ps in self.E._passages.items() for p in ps}
        return self._lettre_de.get(int(cid), int(cid))

    def _datees(self, ids) -> list[dict]:
        """Lettres de date sûre parmi `ids` : [{id, date, titre}], sans doublon, dans l'ordre donné."""
        out, vus = [], set()
        for i in ids or []:
            try:
                lid = self.lettre(i)
            except (TypeError, ValueError):
                continue
            if lid in vus:
                continue
            vus.add(lid)
            row = self.conn.execute("SELECT date_iso, date_reliable, title FROM chunks WHERE id=?", (lid,)).fetchone()
            if row and row[1] == 1 and row[0] and len(row[0]) == 10:
                try:
                    _date(row[0])
                except ValueError:
                    continue
                out.append({"id": lid, "date": row[0], "titre": titre_sans_numero(row[2] or "")})
        return out

    def _revelation(self, lid: int) -> dict:
        return self.E._revelation_lettre(lid)

    @staticmethod
    def _doc(r: dict) -> dict:
        return {"ref": r["ref"], "genre": "lettre", "nom": r["titre"][:90], "date": r["date"]}

    def _fenetre(self, reperes: list[dict], periode, vus: set, besoin: int, ecart: int = 0, rnd=None):
        """Pièces admises de l'époque des repères (ou de la période), en élargissant la fenêtre jusqu'à en avoir
        `besoin`, chacune à plus de `ecart` jours des repères et des autres. Renvoie (pièces choisies, bornes)."""
        rnd = rnd or random.Random()
        dates = [_date(r["date"]) for r in reperes]
        if periode and periode[0] and periode[1]:
            try:
                dates += [_date(periode[0]), _date(periode[1])]
            except ValueError:
                pass
        if not dates:
            return [], None
        exclus = {r["id"] for r in reperes}
        pieces = self.E.pieces()
        for marge in FENETRES:
            a, b = min(dates) - dt.timedelta(days=marge), max(dates) + dt.timedelta(days=marge)
            cand = [p for p in pieces if a.isoformat() <= p["date"] <= b.isoformat() and p["id"] not in exclus]
            rnd.shuffle(cand)
            cand.sort(key=lambda p: f"lettre:{p['id']}" in vus)       # les pièces déjà vues en dernier
            pris: list[dict] = []
            prises = [_date(r["date"]) for r in reperes]
            for p in cand:
                d = _date(p["date"])
                if all(abs((d - q).days) >= ecart for q in prises):
                    pris.append(p)
                    prises.append(d)
                if len(pris) == besoin:
                    return pris, (a, b)
        return [], None

    # ── Génération ──────────────────────────────────────────────────────────
    def creer(self, mecanique: str, lettres=(), racontees=(), citations=(), periode=None, vus=(),
              graine=None, tableau: str | None = None) -> dict | None:
        """Un défi tiré des lettres servies (`lettres`, ce tour), de celles déjà racontées (`racontees`), des
        citations choisies ({lettre, texte}), de la période du récit ou de l'œuvre épinglée (`tableau`, son
        identifiant). None si le contexte ne s'y prête pas."""
        if mecanique not in MECANIQUES:
            raise ErreurEnquete(f"mécanique inconnue : {mecanique}")
        rnd = random.Random(graine)
        vus = {str(v) for v in vus or []}
        if mecanique == "tableau":
            d = self._tableau(rnd, tableau, vus)
        else:
            f = {"frise": self._frise, "estime": self._estime, "mot": self._mot}[mecanique]
            d = f(rnd, list(lettres or []), list(racontees or []), list(citations or []), periode, vus)
        if d:
            d["mecanique"] = mecanique
            d["objets"] = OBJETS[mecanique]
        return d

    def _reperes(self, lettres, racontees, rnd, periode=None) -> list[dict]:
        """Les lettres racontées posées sur la frise : celles du tour d'abord, puis les plus proches dans le temps.
        Sans lettre ni période (accès par le bouton) : une pièce admise tirée au hasard sert de premier repère."""
        servies = self._datees(lettres)
        autres = [r for r in self._datees(racontees) if r["id"] not in {s["id"] for s in servies}]
        if servies:
            centre = _date(servies[0]["date"])
            autres.sort(key=lambda r: abs((_date(r["date"]) - centre).days))
        reperes = (servies + autres)[:FRISE_REPERES]
        if not reperes and not (periode and periode[0]):
            p = rnd.choice(self.E.pieces())
            reperes = self._datees([p["id"]])
        return reperes

    def _frise(self, rnd, lettres, racontees, _citations, periode, vus) -> dict | None:
        reperes = self._reperes(lettres, racontees, rnd, periode)
        cartes, bornes = self._fenetre(reperes, periode, vus, FRISE_CARTES, FRISE_ECART, rnd)
        if not cartes:
            return None
        rnd.shuffle(cartes)
        montrees = [self.E._piece_masquee(p["id"], "moyen", FRISE_EXTRAIT) for p in cartes]
        cle = {"t": "frise", "reperes": [r["id"] for r in reperes], "cartes": [p["id"] for p in cartes]}
        return {"reperes": sorted(({"ref": f"lettre:{r['id']}", "date": r["date"], "titre": r["titre"][:90]}
                                   for r in reperes), key=lambda r: r["date"]),
                "cartes": [{"titre": m["titre"][:90], "texte": m["texte"]} for m in montrees],
                "jeton": self.coffre.fermer({**cle, "iat": int(time.time())})}

    def _estime(self, rnd, lettres, racontees, _citations, periode, vus) -> dict | None:
        reperes = self._reperes(lettres, racontees, rnd, periode)
        pris, _ = self._fenetre(reperes, periode, vus, 1, 0, rnd)
        if not pris:
            return None
        p = pris[0]
        dates = [_date(r["date"]) for r in reperes] + [_date(p["date"])]
        if periode and periode[0] and periode[1]:
            try:
                dates += [_date(periode[0]), _date(periode[1])]
            except ValueError:
                pass
        # La réglette déborde d'un an de part et d'autre, avec une marge tirée au hasard : la position de la
        # pièce sur la réglette ne trahit rien.
        a = min(dates) - dt.timedelta(days=ESTIME_MARGE + rnd.randint(0, 120))
        b = max(dates) + dt.timedelta(days=ESTIME_MARGE + rnd.randint(0, 120))
        a, b = max(a, dt.date(1785, 1, 1)), min(b, dt.date(1821, 5, 5))
        texte, meta = self.E._texte(p["id"])
        _, _, pos = lire_en_tete(texte)
        lieu = ""
        if pos:
            avant = texte[:pos[0]]
            coupe = max(avant.rfind("\n"), avant.rfind(". ")) + 1
            if len(avant) - coupe <= 80:
                lieu = avant[coupe:].strip(" ,;:-\n")
        masque = self.E._piece_masquee(p["id"], "difficile")       # lieu d'en-tête effacé aussi
        # Les lignes d'en-tête réduites à « […] » n'apprennent rien : la première étape commence au texte
        lignes = masque["texte"].split("\n")
        while len(lignes) > 1 and _RE_LIGNE_EFFACEE.match(lignes[0]):
            lignes.pop(0)
        corps = "\n".join(lignes).strip()
        etapes = []
        for n in ESTIME_ETAPES:
            t = corps
            if n and len(t) > n:
                t = t[:n].rsplit(" ", 1)[0] + " …"
            if not etapes or t != etapes[-1]:
                etapes.append(t)
        if lieu and fuites(lieu):
            lieu = ""
        cle = {"t": "estime", "id": p["id"], "a": a.isoformat(), "b": b.isoformat()}
        return {"titre": masque["titre"][:90], "etapes": etapes, "lieu": lieu or None,
                "bornes": [a.isoformat(), b.isoformat()], "essais": ESTIME_ESSAIS,
                "reperes": sorted(({"ref": f"lettre:{r['id']}", "date": r["date"], "titre": r["titre"][:90]}
                                   for r in reperes), key=lambda r: r["date"]),
                "jeton": self.coffre.fermer({**cle, "iat": int(time.time())})}

    def _candidats_mot(self, phrase: str, titre: str) -> list[str]:
        mots = _RE_MOT.findall(phrase)
        normes = [_norm(m) for m in mots]
        titre_n = _norm(titre)
        debut = _norm(phrase.lstrip(" «\"'(")[:1])
        out = []
        for i, m in enumerate(mots):
            n = normes[i]
            if not MOT_LONGUEUR[0] <= len(n) <= MOT_LONGUEUR[1] or "-" in m:
                continue
            if m[0].isupper() or n in MOTS_OUTILS or normes.count(n) != 1 or n in titre_n:
                continue
            if not re.search(r"[aeiouy]", n) or not n.isalpha():
                continue
            if i == 0 and debut:
                continue
            out.append(m)
        return out

    def _phrases(self, texte: str) -> list[str]:
        """Phrases d'une lettre bonnes pour un trou : ni en-tête, ni chiffres, ni date effacée."""
        corps = texte[200:] if len(texte) > 600 else texte
        out = []
        for s in _RE_PHRASE.split(corps.replace("\n", " ")):
            s = re.sub(r"\s+", " ", s).strip()
            if PHRASE[0] <= len(s) <= PHRASE[1] and not re.search(r"\d", s) and len(s.split()) >= 8 \
                    and not fuites(s) and s[:1].isupper():
                out.append(s)
        return out

    def _mot(self, rnd, lettres, _racontees, citations, _periode, vus) -> dict | None:
        servies = self._datees(list(lettres) + [c.get("lettre") for c in citations if c.get("lettre")])
        if not servies:
            if lettres:
                return None
            servies = self._datees([rnd.choice(self.E.pieces())["id"]])   # accès par le bouton, sans contexte
        datees = {s["id"]: s for s in servies}
        options = []      # (lettre, phrase, citée par Napoléon ?)
        for c in citations:
            try:
                lid = self.lettre(c.get("lettre"))
            except (TypeError, ValueError):
                continue
            if lid in datees and c.get("texte"):
                options.append((datees[lid], re.sub(r"\s+", " ", c["texte"]).strip(), True))
        if not options:
            for s in servies:
                texte, _ = self.E._texte(s["id"])
                options += [(s, ph, False) for ph in self._phrases(texte)]
        rnd.shuffle(options)
        options.sort(key=lambda o: not o[2])       # les phrases que Napoléon a citées d'abord
        for s, phrase, citee in options:
            mots = self._candidats_mot(phrase, s["titre"])
            if not mots:
                continue
            mots.sort(key=lambda m: (abs(len(m) - 7), rnd.random()))      # de préférence 6 à 8 lettres
            mot = mots[0]
            trou = "▁" * len(_norm(mot))
            montree = re.sub(r"(?<![\wÀ-ÿ])" + re.escape(mot) + r"(?![\wÀ-ÿ])", trou, phrase, count=1)
            if _norm(mot) in _norm(montree):
                continue
            cle = {"t": "mot", "id": s["id"], "mot": mot}
            return {"phrase": montree, "longueur": len(_norm(mot)), "citee": citee,
                    "lettre": {"ref": f"lettre:{s['id']}", "date": s["date"], "titre": s["titre"][:90]},
                    "essais": MOT_ESSAIS, "jeton": self.coffre.fermer({**cle, "iat": int(time.time())})}
        return None

    def _tableau(self, rnd, tableau_id, vus) -> dict | None:
        """L'œuvre épinglée et d'autres du catalogue : laquelle Napoléon n'a pas pu voir ? Seules les œuvres de
        date nette servent (comme l'enquête) ; une œuvre épinglée de date douteuse ne donne pas de défi."""
        avant, apres = self.E._tableaux_classes()
        if not tableau_id:
            return None
        epinglee = next((t for t in avant + apres if t["id"] == tableau_id), None)
        if epinglee is None or len(avant) < 3 or not apres:
            return None
        if epinglee in apres:
            intrus, autres = epinglee, rnd.sample([t for t in avant], 2)
        else:
            intrus = rnd.choice([t for t in apres if f"tableau:{t['id']}" not in vus] or apres)
            autres = [epinglee] + rnd.sample([t for t in avant if t is not epinglee], 1)
        oeuvres = autres + [intrus]
        rnd.shuffle(oeuvres)
        etiquettes = [chr(ord("A") + i) for i in range(len(oeuvres))]
        cle = {"t": "tableau", "d": "moyen", "ids": {et: t["id"] for et, t in zip(etiquettes, oeuvres)},
               "intrus": etiquettes[oeuvres.index(intrus)]}
        return {"oeuvres": [{"etiquette": et, "id": t["id"], "titre": t.get("titre", ""),
                             "epinglee": t is epinglee} for et, t in zip(etiquettes, oeuvres)],
                "jeton": self.coffre.fermer({**cle, "iat": int(time.time())})}

    # ── « À ma place » ──────────────────────────────────────────────────────
    def dilemme(self, d: dict, lettres=(), graine=None) -> dict | None:
        """Le dilemme rédigé par l'archiviste ({lettre, situation, choix[3], bon, citation}), vérifié : la lettre est
        servie à ce tour et de date sûre, la citation y figure mot pour mot (aux espaces et accents près), les trois
        choix sont distincts. Les choix sont mélangés ; la bonne réponse et la citation restent dans le jeton.
        None si quelque chose ne va pas : pas de jeu plutôt qu'un jeu faux."""
        if not isinstance(d, dict):
            return None
        try:
            lid = self.lettre(d.get("lettre"))
            servies = {self.lettre(x) for x in lettres or []}
        except (TypeError, ValueError):
            return None
        if lid not in servies:
            return None
        datee = self._datees([lid])
        if not datee:
            return None
        situation = re.sub(r"\s+", " ", str(d.get("situation") or "")).strip()[:PLACE_SITUATION_MAX]
        choix = [re.sub(r"\s+", " ", str(c or "")).strip()[:PLACE_CHOIX_MAX] for c in (d.get("choix") or [])]
        citation = re.sub(r"\s+", " ", str(d.get("citation") or "")).strip().strip("«»\"“” ")
        try:
            bon = int(d.get("bon"))
        except (TypeError, ValueError):
            return None
        if (not situation or len(choix) != 3 or not all(choix) or len({_norm(c) for c in choix}) != 3
                or not 0 <= bon < 3 or len(citation) < PLACE_CITATION_MIN):
            return None
        texte, _ = self.E._texte(lid)
        plat = lambda x: re.sub(r"[^a-z0-9]+", " ", _norm(x)).strip()   # noqa: E731
        if plat(citation) not in plat(texte):
            return None
        rnd = random.Random(graine)
        ordre = [0, 1, 2]
        rnd.shuffle(ordre)
        s = datee[0]
        cle = {"t": "a_ma_place", "id": lid, "bon": ordre.index(bon), "citation": citation}
        return {"mecanique": "a_ma_place", "situation": situation, "choix": [choix[i] for i in ordre],
                "lettre": {"ref": f"lettre:{lid}", "date": s["date"], "titre": s["titre"][:90]},
                "objets": PLACE_OBJETS, "jeton": self.coffre.fermer({**cle, "iat": int(time.time())})}

    # ── « Quel tableau ? » ──────────────────────────────────────────────────
    def quel_tableau(self, tableau_id: str, lettres=(), graine=None) -> dict | None:
        """L'œuvre que l'archiviste épingle pour ce moment du récit, et deux autres du catalogue, d'époques nettement
        différentes (au moins 5 ans d'écart avec l'œuvre et avec la lettre) : laquelle montre ce qu'il raconte ?
        Les titres restent cachés jusqu'à la réponse (ils la donneraient). None si l'œuvre ou les leurres manquent."""
        cat = {t["id"]: t for t in _catalogue_tableaux()}
        t = cat.get(tableau_id or "")
        if not t:
            return None
        servies = self._datees(lettres)
        annee_lettre = int(servies[0]["date"][:4]) if servies else None
        def an(x):          # l'année de l'œuvre (« vers 1806 », « fin 1799 »…) ; 0 si illisible
            m = re.search(r"\b(1[78]\d\d)\b", str(x.get("date") or ""))
            return int(m.group(1)) if m else 0
        # Un leurre ne doit pas montrer le même sujet (une autre Austerlitz peinte plus tard) : aucun mot du titre
        # de l'œuvre (6 lettres au moins) dans son titre ni dans sa description
        mots = {m for m in re.findall(r"[a-z]{6,}", _norm(t.get("titre", "")))} - {"bataille", "napoleon", "bonaparte"}
        meme_sujet = lambda x: any(m in _norm(f"{x.get('titre', '')} {x.get('sujet', '')}") for m in mots)  # noqa: E731
        loin = [x for x in cat.values() if x["id"] != t["id"] and an(x) and abs(an(x) - an(t)) >= TABLEAU_ECART
                and (annee_lettre is None or abs(an(x) - annee_lettre) >= TABLEAU_ECART) and not meme_sujet(x)]
        if len(loin) < 2:
            return None
        rnd = random.Random(graine)
        oeuvres = [t] + rnd.sample(loin, 2)
        rnd.shuffle(oeuvres)
        cle = {"t": "quel_tableau", "ids": [o["id"] for o in oeuvres], "bon": oeuvres.index(t)}
        s = servies[0] if servies else None
        return {"mecanique": "quel_tableau", "oeuvres": [{"id": o["id"]} for o in oeuvres],
                "lettre": {"ref": f"lettre:{s['id']}", "date": s["date"], "titre": s["titre"][:90]} if s else None,
                "objets": ["tableau", "chevalet"], "jeton": self.coffre.fermer({**cle, "iat": int(time.time())})}

    def _verifier_quel_tableau(self, cle, reponse) -> dict:
        try:
            i = int(reponse.get("choix"))
        except (TypeError, ValueError):
            raise ErreurEnquete("réponse illisible") from None
        cat = {t["id"]: t for t in _catalogue_tableaux()}
        oeuvres = [{k: cat.get(x, {}).get(k) for k in ("id", "titre", "peintre", "date")} for x in cle["ids"]]
        bonne = oeuvres[cle["bon"]]
        return {"juste": i == cle["bon"], "bon": cle["bon"], "oeuvres": oeuvres,
                "tableau": {**bonne, "ref": f"tableau:{bonne['id']}"},
                "deblocages": {"docs": [{"ref": f"tableau:{bonne['id']}", "genre": "tableau", "nom": bonne["titre"],
                                         "date": bonne.get("date") or ""}], "episodes": []}}

    def _verifier_place(self, cle, reponse) -> dict:
        try:
            i = int(reponse.get("choix"))
        except (TypeError, ValueError):
            raise ErreurEnquete("réponse illisible") from None
        rev = self._revelation(cle["id"])
        return {"juste": i == cle["bon"], "bon": cle["bon"], "citation": cle["citation"],
                "revelation": {"lettres": [rev]}, "deblocages": {"docs": [self._doc(rev)], "episodes": []}}

    # ── Vérification ────────────────────────────────────────────────────────
    def verifier(self, jeton: str, reponse: dict) -> dict:
        cle = self.coffre.ouvrir(jeton or "")
        reponse = reponse or {}
        if cle and cle.get("t") == "a_ma_place":
            return self._verifier_place(cle, reponse)
        if cle and cle.get("t") == "quel_tableau":
            return self._verifier_quel_tableau(cle, reponse)
        if not cle or cle.get("t") not in MECANIQUES:
            raise ErreurEnquete("jeton invalide ou expiré")
        if cle["t"] == "tableau":                    # le jeton est celui de l'enquête : même vérification
            return self.E.verifier(jeton, reponse, 1)
        return {"frise": self._verifier_frise, "estime": self._verifier_estime,
                "mot": self._verifier_mot}[cle["t"]](cle, reponse)

    def _date_de(self, lid: int) -> str:
        return self.E._texte(lid)[1]["date"]

    def _verifier_frise(self, cle, reponse) -> dict:
        try:
            k, place = int(reponse.get("carte")), int(reponse.get("place"))
        except (TypeError, ValueError):
            raise ErreurEnquete("réponse illisible") from None
        if not 0 <= k < len(cle["cartes"]):
            raise ErreurEnquete("carte inconnue")
        frise = sorted(self._date_de(i) for i in cle["reperes"] + cle["cartes"][:k])
        date = self._date_de(cle["cartes"][k])
        juste = sum(d < date for d in frise)
        score = 100 if place == juste else 50 if abs(place - juste) == 1 else 0
        rev = self._revelation(cle["cartes"][k])
        return {"score": score, "juste": score == 100, "place": juste, "date": date, "carte": k,
                "fin": k == len(cle["cartes"]) - 1, "revelation": {"lettres": [rev]},
                "deblocages": {"docs": [self._doc(rev)], "episodes": []}}

    def _verifier_estime(self, cle, reponse) -> dict:
        try:
            proposee = _date(str(reponse.get("date")))
            etape = max(0, min(int(reponse.get("etape") or 0), len(ESTIME_FACTEURS) - 1))
            essai = max(1, min(int(reponse.get("essai") or 1), 9))
        except (TypeError, ValueError):
            raise ErreurEnquete("réponse illisible") from None
        vraie = _date(self._date_de(cle["id"]))
        a, b = _date(cle["a"]), _date(cle["b"])
        jours = abs((proposee - vraie).days)
        tau = max(30.0, (b - a).days / 12)          # comme GeoGuessr : la décroissance suit l'échelle de la carte
        score = round(1000 * math.exp(-max(0, jours - ESTIME_JUSTE) / tau) * ESTIME_FACTEURS[etape])
        chaleur = ("juste" if jours <= ESTIME_JUSTE else "brulant" if jours <= 31 else "chaud" if jours <= 92
                   else "tiede" if jours <= 365 else "froid")
        out = {"score": score, "jours": jours, "sens": (proposee > vraie) - (proposee < vraie), "chaleur": chaleur,
               "juste": jours <= ESTIME_JUSTE}
        out["revele"] = out["juste"] or essai >= ESTIME_ESSAIS
        if out["revele"]:
            rev = self._revelation(cle["id"])
            out.update({"date": vraie.isoformat(), "revelation": {"lettres": [rev]},
                        "deblocages": {"docs": [self._doc(rev)], "episodes": []}})
        return out

    def _verifier_mot(self, cle, reponse) -> dict:
        prop = str(reponse.get("mot") or "").strip()
        try:
            essai = max(1, min(int(reponse.get("essai") or 1), 9))
        except (TypeError, ValueError):
            raise ErreurEnquete("réponse illisible") from None
        mot = cle["mot"]
        if reponse.get("indice"):
            return {"indice": _norm(mot)[0].upper()}
        if len(_norm(prop)) != len(_norm(mot)) or not _norm(prop).replace("-", "").isalpha():
            return {"longueur": len(_norm(mot)), "valide": False}
        juste = _norm(prop) == _norm(mot)
        score = (MOT_POINTS[essai - 1] if essai <= len(MOT_POINTS) else 0) if juste else 0
        if juste and reponse.get("indice_pris"):
            score = max(10, score - MOT_INDICE)
        out = {"valide": True, "lettres": retour_lettres(prop, mot), "juste": juste, "score": score}
        out["revele"] = juste or essai >= MOT_ESSAIS
        if out["revele"]:
            rev = self._revelation(cle["id"])
            out.update({"mot": mot, "revelation": {"lettres": [rev]},
                        "deblocages": {"docs": [self._doc(rev)], "episodes": []}})
        return out


# ---------------------------------------------------------------------------
# Points d'entrée (enregistrés par napoleon_api.py)
# ---------------------------------------------------------------------------

def creer_blueprint(defis: Defis):
    from flask import Blueprint, jsonify, request
    bp = Blueprint("defi", __name__)

    def _ids(v):
        return [int(x) for x in (v or []) if str(x).isdigit()][:12]

    @bp.post("/defi/nouveau")
    def defi_nouveau():
        """Accès par le bouton « Enquête » : un défi tiré des lettres de la dernière réponse (ou au hasard)."""
        d = request.json or {}
        try:
            periode = d.get("periode") if isinstance(d.get("periode"), list) else None
            q = defis.creer(str(d.get("mecanique") or "frise"), _ids(d.get("lettres")), _ids(d.get("racontees")),
                            [], periode, [str(v)[:120] for v in (d.get("vus") or [])][:3000], d.get("graine"),
                            str(d.get("tableau") or "")[:80] or None)
            if q is None:
                return jsonify({"error": "aucun défi possible avec ces lettres"}), 404
            return jsonify(q)
        except ErreurEnquete as e:
            return jsonify({"error": str(e)}), 400

    @bp.post("/defi/verifier")
    def defi_verifier():
        d = request.json or {}
        try:
            return jsonify(defis.verifier(str(d.get("jeton") or ""), d.get("reponse") or {}))
        except ErreurEnquete as e:
            return jsonify({"error": str(e)}), 400
        except (TypeError, ValueError):
            return jsonify({"error": "requête illisible"}), 400

    return bp


# ---------------------------------------------------------------------------
# Contrôle en ligne de commande
# ---------------------------------------------------------------------------

def _controle(D: Defis, n: int) -> int:
    """n défis par mécanique, tirés de lettres servies au hasard (comme dans une conversation) : chaque défi doit
    être jouable (réponse unique, indices cohérents), sans fuite de la réponse dans ce qui est montré, à date sûre."""
    erreurs = 0
    E = D.E
    pieces = E.pieces()
    # Lettres « servies » simulées : des lettres de date sûre, admises ou non, comme celles de l'archiviste
    toutes = [r[0] for r in D.conn.execute(
        "SELECT id FROM chunks WHERE source_kind IN ('napoleon_letter','napoleon_order') AND date_reliable = 1 "
        "AND length(date_iso) = 10 AND date_iso BETWEEN '1785-01-01' AND '1821-05-05'")]
    stats = {m: {"crees": 0, "impossibles": 0, "erreurs": 0} for m in MECANIQUES}

    def err(m, msg):
        nonlocal erreurs
        erreurs += 1
        stats[m]["erreurs"] += 1
        print(f"  ERREUR {m} : {msg}")

    for m in MECANIQUES:
        for k in range(n):
            rnd = random.Random(f"{m}-{k}")
            servies = [D.lettre(rnd.choice(toutes)) for _ in range(rnd.choice((1, 2)))]
            racontees = [D.lettre(rnd.choice(toutes))] if k % 3 == 0 else []
            epinglee = rnd.choice(E.tableaux)["id"] if m == "tableau" and E.tableaux else None
            citations = []
            if m == "mot" and k % 2 == 0:      # une phrase « citée par Napoléon » (verbatim, comme _choisir_citations)
                phrases = D._phrases(E._texte(servies[0])[0])
                if phrases:
                    citations = [{"lettre": servies[0], "texte": rnd.choice(phrases)}]
            q = D.creer(m, servies, racontees, citations, None, graine=f"{m}-{k}", tableau=epinglee)
            if q is None:
                stats[m]["impossibles"] += 1
                continue
            stats[m]["crees"] += 1
            cle = D.coffre.ouvrir(q["jeton"])
            if m == "frise":
                dates_rep = [D._date_de(i) for i in cle["reperes"]]
                dates_c = [D._date_de(i) for i in cle["cartes"]]
                admis = {p["id"] for p in pieces}
                if not all(i in admis for i in cle["cartes"]):
                    err(m, "carte non admise")
                for t in q["cartes"]:
                    if fuites(t["texte"]) or fuites(t["titre"]):
                        err(m, f"fuite {fuites(t['texte'] + t['titre'])[:3]}")
                toutes_d = [_date(x) for x in dates_rep + dates_c]
                for i, c in enumerate(dates_c):          # case unique : aucune autre date à moins de FRISE_ECART
                    if any(abs((_date(c) - o).days) < FRISE_ECART for j, o in enumerate(toutes_d)
                           if j != len(dates_rep) + i):
                        err(m, "deux dates trop proches : case ambiguë")
                for i, c in enumerate(dates_c):
                    frise = sorted(dates_rep + dates_c[:i])
                    bonne = sum(d < c for d in frise)
                    v = D.verifier(q["jeton"], {"carte": i, "place": bonne})
                    if v["score"] != 100:
                        err(m, f"bonne case notée {v['score']}")
                    for autre in range(len(frise) + 1):
                        if autre != bonne and D.verifier(q["jeton"], {"carte": i, "place": autre})["score"] == 100:
                            err(m, "deux cases justes")
            elif m == "estime":
                if not any(p["id"] == cle["id"] for p in pieces):
                    err(m, "pièce non admise")
                for t in q["etapes"] + [q["titre"]]:
                    if fuites(t):
                        err(m, f"fuite {fuites(t)[:3]}")
                if q["lieu"] and fuites(q["lieu"]):
                    err(m, "fuite dans le lieu")
                if len(q["etapes"]) < 2 and len(q["etapes"][0]) > ESTIME_ETAPES[0] + 10:
                    err(m, "étapes incohérentes")
                if any(len(a) > len(b) for a, b in zip(q["etapes"], q["etapes"][1:])):
                    err(m, "une étape montre moins que la précédente")
                vraie = D._date_de(cle["id"])
                if not q["bornes"][0] <= vraie <= q["bornes"][1]:
                    err(m, "la date est hors de la réglette")
                v = D.verifier(q["jeton"], {"date": vraie, "etape": 0, "essai": 1})
                if v["score"] != 1000 or not v["revele"]:
                    err(m, f"bonne date notée {v['score']}")
                loin = (_date(vraie) - dt.timedelta(days=200)).isoformat()
                v = D.verifier(q["jeton"], {"date": loin, "etape": 0, "essai": 1})
                if v["sens"] != -1 or v["revele"] or v["score"] >= 1000:
                    err(m, "indice « plus tard » incohérent")
            elif m == "tableau":
                avant, apres = E._tableaux_classes()
                ids_avant, ids_apres = {t["id"] for t in avant}, {t["id"] for t in apres}
                if epinglee not in cle["ids"].values():
                    err(m, "l'œuvre épinglée n'est pas dans le défi")
                if [et for et, i in cle["ids"].items() if i in ids_apres] != [cle["intrus"]]:
                    err(m, "intruse absente ou multiple")
                if any(i not in ids_avant | ids_apres for i in cle["ids"].values()):
                    err(m, "œuvre de date douteuse")
                for et in cle["ids"]:
                    v = D.verifier(q["jeton"], {"etiquette": et})
                    if (v["score"] == 100) != (et == cle["intrus"]):
                        err(m, "vérification incohérente")
            else:
                mot = cle["mot"]
                if _norm(mot) in _norm(q["phrase"]) and _norm(mot) not in _norm(q["phrase"].replace("▁", "")):
                    err(m, "le mot reste dans la phrase")
                if re.search(r"(?<![a-z])" + re.escape(_norm(mot)) + r"(?![a-z])", _norm(q["phrase"])):
                    err(m, "le mot reste dans la phrase")
                if q["phrase"].count("▁" * q["longueur"]) != 1:
                    err(m, "trou absent ou multiple")
                if not D._datees([cle["id"]]):
                    err(m, "lettre sans date sûre")
                if citations and not q["citee"]:
                    stats[m].setdefault("citation_non_utilisee", 0)
                    stats[m]["citation_non_utilisee"] += 1
                if q["lettre"]["ref"] not in {f"lettre:{i}" for i in servies}:
                    err(m, "le mot ne vient pas d'une lettre servie")
                v = D.verifier(q["jeton"], {"mot": mot, "essai": 1})
                if not v["juste"] or v["score"] != 100 or set(v["lettres"]) != {"juste"}:
                    err(m, "bonne réponse refusée")
                faux = ("z" * len(_norm(mot)))
                v = D.verifier(q["jeton"], {"mot": faux, "essai": 1})
                if v["juste"] or v["revele"]:
                    err(m, "mauvaise réponse acceptée")
                if D.verifier(q["jeton"], {"mot": "ab", "essai": 1}).get("valide") is not False:
                    err(m, "longueur fausse acceptée")
        s = stats[m]
        print(f"  {m:7s} : {s['crees']} défis créés et contrôlés, {s['impossibles']} impossibles "
              f"(lettres qui ne s'y prêtent pas), {s['erreurs']} erreur(s)"
              + (f", phrase citée sans mot jouable : {s['citation_non_utilisee']}" if s.get("citation_non_utilisee") else ""),
              flush=True)
    return erreurs


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--mecanique", choices=MECANIQUES, default="frise")
    ap.add_argument("--lettres", default="", help="identifiants de lettres servies, séparés par des virgules")
    ap.add_argument("--graine")
    ap.add_argument("--controle", type=int, default=0, help="n défis par mécanique, contrôlés")
    a = ap.parse_args()
    E = Enquetes(sqlite3.connect(DB, check_same_thread=False))
    t0 = time.time()
    print(f"{len(E.pieces())} pièces admises en {time.time() - t0:.1f} s")
    D = Defis(E)
    if a.controle:
        erreurs = _controle(D, a.controle)
        print("Contrôle : " + ("aucune erreur" if not erreurs else f"{erreurs} erreur(s)"))
        sys.exit(1 if erreurs else 0)
    ids = [int(x) for x in a.lettres.split(",") if x.strip().isdigit()]
    q = D.creer(a.mecanique, ids, graine=a.graine)
    print(json.dumps({k: v for k, v in (q or {}).items() if k != "jeton"}, ensure_ascii=False, indent=1)[:3000]
          if q else "aucun défi possible avec ces lettres")


if __name__ == "__main__":
    main()

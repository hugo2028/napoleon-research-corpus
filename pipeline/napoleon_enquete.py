"""Le jeu d'enquête, « Les liasses en désordre » (docs/JEU_ENQUETE.md) : tranche 0, sans aucun modèle de langage.

Le visiteur est secrétaire de cabinet à Longwood ; les copies des lettres ont perdu leur date. Trois types d'enquête,
tirés de la base par script et vérifiés par script :

  - « dater »    : une vraie lettre, dont la date est effacée (numéro d'édition, ligne de date, dates républicaines,
                   années, mois) ; le joueur retrouve l'année (facile), le mois (moyen) ou le jour (difficile, lieu
                   d'en-tête effacé aussi). Score dégressif selon l'écart en jours ;
  - « liasse »   : 4 à 6 lettres d'un même épisode (napoleon-corpus/metadata/episodes.json), datées à plus de 14, 7
                   ou 3 jours d'écart, à remettre dans l'ordre. Score : part des paires bien placées (Kendall) ;
  - « tableau »  : parmi 3 ou 4 œuvres du catalogue (tableaux.json), celle qui n'existait pas encore au printemps
                   1821. Seules des dates nettes servent : avant 1816, ou après 1821.

Pièces admises : lettres et ordres de Napoléon, de date sûre (date_reliable = 1), dont l'en-tête porte une date
(grégorienne ou républicaine) qui CONFIRME la date de l'édition (à un jour près) ; un en-tête dont les deux calendriers
se contredisent est écarté (cf. docs/DATES_A_VERIFIER.md). Après effacement, un contrôle indépendant vérifie qu'il ne
reste ni année, ni mois, ni date républicaine : sinon la pièce est écartée. Les sujets graves ne sont pas écartés
(décision du 3 décembre 2026) : l'interface rappelle que tout vient du point de vue des lettres.

La clé de chaque enquête ne quitte jamais le serveur en clair : le jeton remis au navigateur est chiffré et signé
(HMAC-SHA256, chiffrement en flux dérivé de HMAC), avec le secret ENQUETE_SECRET du .env ou, à défaut, un secret tiré
au démarrage (les enquêtes en cours ne survivent alors pas à un redémarrage). Rien n'est gardé en mémoire.

Le moment payant « Napoléon se souvient » (l'archiviste sert la pièce au narrateur) n'existe pas encore : voir
SOUVENIR_ACTIF et souvenir() ci-dessous, désactivés.

Essai sans serveur (gratuit) :
    python pipeline/napoleon_enquete.py --type dater --difficulte moyen
    python pipeline/napoleon_enquete.py --controle 50          # 50 enquêtes par type et par difficulté, contrôlées
"""
from __future__ import annotations

import base64
import datetime as dt
import hashlib
import hmac
import json
import os
import random
import re
import secrets
import sqlite3
import sys
import threading
import time
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from napoleon_archivist import build_letter_index  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
METADATA = ROOT / "napoleon-corpus" / "metadata"

TYPES = ("dater", "liasse", "tableau")
DIFFICULTES = ("facile", "moyen", "difficile")
ESSAIS = {"dater": 2, "liasse": 2, "tableau": 1}       # au-delà, la pièce est révélée
DUREE_JETON = 24 * 3600
TEXTE_MIN, TEXTE_MAX = 250, 7000                       # longueur d'une pièce à dater (lettre entière)
EXTRAIT_LIASSE = 900
LIASSE = {"facile": (4, 14), "moyen": (5, 7), "difficile": (6, 3)}   # (pièces, écart minimal en jours)
PRINTEMPS_1821 = 1821
DATES_ADMISES = ("1785-01-01", "1821-05-05")          # une date hors de la vie de Napoléon est une erreur de la base

# « Napoléon se souvient » : tranche 2 du plan (docs/JEU_ENQUETE.md, § 6). Payant (un tour d'archiviste et de
# narrateur) : ne sera activé qu'après un essai chiffré, accepté, avec un plafond par session.
SOUVENIR_ACTIF = False


# ---------------------------------------------------------------------------
# Dates : lecture de l'en-tête (même méthode que scripts/check_header_dates.py, recopiée ici pour que l'API ne
# dépende pas de scripts/)
# ---------------------------------------------------------------------------

MOIS = {"janvier": 1, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5, "juin": 6, "juillet": 7, "aout": 8,
        "septembre": 9, "octobre": 10, "novembre": 11, "decembre": 12}
MOIS_REP = ["vendemiaire", "brumaire", "frimaire", "nivose", "pluviose", "ventose", "germinal", "floreal",
            "prairial", "messidor", "thermidor", "fructidor"]
AN_DEBUT = {2: (1793, 9, 22), 3: (1794, 9, 22), 4: (1795, 9, 23), 5: (1796, 9, 22), 6: (1797, 9, 22),
            7: (1798, 9, 22), 8: (1799, 9, 23), 9: (1800, 9, 23), 10: (1801, 9, 23), 11: (1802, 9, 23),
            12: (1803, 9, 24), 13: (1804, 9, 23), 14: (1805, 9, 23)}   # 1er vendémiaire
ANS_LETTRES = {"deux": 2, "trois": 3, "quatre": 4, "cinq": 5, "six": 6, "sept": 7, "huit": 8, "neuf": 9,
               "dix": 10, "onze": 11, "douze": 12, "treize": 13, "quatorze": 14}
TETE = 260
_JOUR = r"(1er|premier|\d{1,2})"
_RE_GREG = re.compile(_JOUR + r"\s+(" + "|".join(MOIS) + r")\s+(1[78]\d\d)")
_RE_REP = re.compile(_JOUR + r"\s+(" + "|".join(MOIS_REP) + r")\s+an\s+([ivx]+|\d{1,2}|"
                     + "|".join(ANS_LETTRES) + r")\b")


def sans_accents(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s or "") if unicodedata.category(c) != "Mn").lower()


def _an_republicain(s: str) -> int | None:
    if s in ANS_LETTRES:
        return ANS_LETTRES[s]
    if s.isdigit():
        return int(s)
    romains, total = {"i": 1, "v": 5, "x": 10}, 0
    for i, c in enumerate(s):
        v = romains[c]
        total += -v if i + 1 < len(s) and romains[s[i + 1]] > v else v
    return total


def _jour(s: str) -> int:
    return 1 if s in ("1er", "premier") else int(s)


def lire_en_tete(texte: str) -> tuple[dt.date | None, dt.date | None, tuple[int, int] | None]:
    """(date grégorienne, date républicaine convertie, (début, fin) de la première date trouvée) en tête du texte.
    sans_accents ne change pas la longueur d'un texte français courant : les positions valent pour l'original."""
    t = sans_accents(texte[:TETE])
    greg = repu = None
    pos = None
    g = _RE_GREG.search(t)
    if g:
        try:
            greg = dt.date(int(g.group(3)), MOIS[g.group(2)], _jour(g.group(1)))
            pos = g.span()
        except ValueError:
            pass
    r = _RE_REP.search(t)
    if r:
        an = _an_republicain(r.group(3))
        if an in AN_DEBUT and 1 <= _jour(r.group(1)) <= 30:
            repu = dt.date(*AN_DEBUT[an]) + dt.timedelta(days=MOIS_REP.index(r.group(2)) * 30 + _jour(r.group(1)) - 1)
            pos = r.span() if pos is None or r.start() < pos[0] else pos
    return greg, repu, pos


# ---------------------------------------------------------------------------
# Effacement des dates, et contrôle indépendant qu'il n'en reste aucune
# ---------------------------------------------------------------------------

EFFACE = "[…]"
_M_GREG = r"janvier|f[ée]vrier|mars|avril|mai|juin|juillet|ao[ûu]t|septembre|octobre|novembre|d[ée]cembre|[789X]bre"
_M_REP = (r"vend[ée]miaire|brumaire|frimaire|niv[ôo]se|pluvi[ôo]se|vent[ôo]se|germinal|flor[ée]al|prairial|"
          r"messidor|thermidor|fructidor")
_JOURS_LETTRES = (r"premier|deux|trois|quatre|cinq|six|sept|huit|neuf|dix|onze|douze|treize|quatorze|quinze|seize|"
                  r"dix-sept|dix-huit|dix-neuf|vingt(?:[- ]et[- ]un|-deux|-trois|-quatre|-cinq|-six|-sept|-huit|-neuf)?|"
                  r"trente(?:[- ]et[- ]un)?")
_AN_REP = r"an\s+(?:[IVX]+|[ivx]+|\d{1,2}|" + "|".join(ANS_LETTRES) + r")\b"
_RE_DATE = re.compile(
    r"(?:(?:le\s+)?(?:1er|1\s*er|\d{1,2}|" + _JOURS_LETTRES + r")\s+)?"          # jour (facultatif)
    r"\b(?:" + _M_GREG + "|" + _M_REP + r")\b"                                     # mois, grégorien ou républicain
    r"(?:\s*,?\s*(?:de\s+l'|l')?\s*(?:" + _AN_REP + r"|1[78]\d\d\b))?",            # année (facultative)
    re.I)
_RE_AN_REP = re.compile(r"\b(?:l')?" + _AN_REP, re.I)
_RE_ANNEE = re.compile(r"(?<!\d)1[78]\d\d(?!\d)")
_RE_AN_OCR = re.compile(re.escape(EFFACE) + r"\s+(?:de\s+l')?an\s+[\w]{1,6}\b", re.I)
_RE_NUMERO = re.compile(r"^\s*\d{1,5}\s*[.\-]\s*")

# Contrôle : cherché dans le texte sans accents, en minuscules, avec des motifs plus larges que ceux de l'effacement
_FUITES = [
    re.compile(r"(?<!\d)1[78]\d\d(?!\d)"),
    re.compile(r"\b(?:" + "|".join(MOIS) + "|" + "|".join(MOIS_REP) + r")\b"),
    re.compile(r"\ban\s+(?:[ivx]+|\d{1,2}|" + "|".join(ANS_LETTRES) + r")\b"),
    re.compile(r"\b[789x]bre\b"),
]


# Un second en-tête daté plus loin dans le texte (« Peterswalde, 9 septembre 1813. ») : le découpage v1 a réuni deux
# lettres sous un même titre ; la pièce est écartée (la v2 sépare les lettres)
_RE_AUTRE_EN_TETE = re.compile(r"[A-Z][\w'’ -]{2,40},\s+(?:le\s+)?" + _JOUR + r"\s+(?:" + "|".join(MOIS) + "|"
                               + "|".join(MOIS_REP) + r")\s+(?:1[78]\d\d|an\b)")


def plusieurs_en_tetes(texte: str) -> bool:
    """Vrai si une ligne de date (« Lieu, jour mois année ») apparaît après l'en-tête. Accents retirés, casse gardée :
    le lieu commence par une majuscule."""
    reste = "".join(c for c in unicodedata.normalize("NFD", texte[TETE:]) if unicodedata.category(c) != "Mn")
    return bool(_RE_AUTRE_EN_TETE.search(reste))


def effacer_dates(texte: str) -> str:
    texte = _RE_DATE.sub(EFFACE, texte or "")
    texte = _RE_AN_REP.sub(EFFACE, texte)
    texte = _RE_ANNEE.sub(EFFACE, texte)
    # an républicain mal lu par l'OCR, juste après une date effacée (« 9 frimaire an vu » pour « an VII »)
    return _RE_AN_OCR.sub(EFFACE, texte)


def fuites(texte: str) -> list[str]:
    """Ce qui trahit encore une date après effacement (vide si rien)."""
    t = sans_accents(texte)
    return [m.group(0) for r in _FUITES for m in r.finditer(t)]


def titre_sans_numero(titre: str) -> str:
    return _RE_NUMERO.sub("", (titre or "").strip())


# ---------------------------------------------------------------------------
# Jeton : clé chiffrée et signée, sans état côté serveur
# ---------------------------------------------------------------------------

class Coffre:
    """Chiffrement en flux (HMAC-SHA256 en mode compteur) puis signature HMAC-SHA256 : la clé de l'enquête est
    illisible et infalsifiable pour le navigateur. Bibliothèque standard seulement."""

    def __init__(self, secret: bytes | None = None):
        brut = secret or (os.getenv("ENQUETE_SECRET") or "").encode() or secrets.token_bytes(32)
        self._k_chiffre = hmac.new(brut, b"enquete/chiffre", hashlib.sha256).digest()
        self._k_signe = hmac.new(brut, b"enquete/signe", hashlib.sha256).digest()

    def _flux(self, nonce: bytes, n: int) -> bytes:
        out = b""
        i = 0
        while len(out) < n:
            out += hmac.new(self._k_chiffre, nonce + i.to_bytes(4, "big"), hashlib.sha256).digest()
            i += 1
        return out[:n]

    def fermer(self, donnees: dict) -> str:
        clair = json.dumps(donnees, separators=(",", ":")).encode()
        nonce = secrets.token_bytes(16)
        chiffre = bytes(a ^ b for a, b in zip(clair, self._flux(nonce, len(clair))))
        corps = nonce + chiffre
        sig = hmac.new(self._k_signe, corps, hashlib.sha256).digest()
        return base64.urlsafe_b64encode(corps + sig).decode().rstrip("=")

    def ouvrir(self, jeton: str) -> dict | None:
        try:
            brut = base64.urlsafe_b64decode(jeton + "=" * (-len(jeton) % 4))
        except (ValueError, TypeError):
            return None
        if len(brut) < 16 + 32 + 2:
            return None
        corps, sig = brut[:-32], brut[-32:]
        if not hmac.compare_digest(sig, hmac.new(self._k_signe, corps, hashlib.sha256).digest()):
            return None
        nonce, chiffre = corps[:16], corps[16:]
        try:
            d = json.loads(bytes(a ^ b for a, b in zip(chiffre, self._flux(nonce, len(chiffre)))))
        except ValueError:
            return None
        if time.time() - d.get("iat", 0) > DUREE_JETON:
            return None
        return d


# ---------------------------------------------------------------------------
# Les enquêtes
# ---------------------------------------------------------------------------

class ErreurEnquete(ValueError):
    pass


def _annee_tableau(date: str) -> tuple[int | None, bool]:
    """(année, nette ?) : « 1807 » est nette ; « vers 1810 », « après 1840 » ne le sont pas ; « XIXe » : None."""
    m = re.search(r"(1[5-9]\d\d)", date or "")
    if not m:
        return None, False
    return int(m.group(1)), bool(re.fullmatch(r"\s*1[5-9]\d\d\s*", date or ""))


class Enquetes:
    """Générateur et vérificateur. `gallica_url(chunk_key, titre)` : lien vers la page de l'édition (fourni par
    napoleon_api), utilisé seulement à la révélation."""

    def __init__(self, conn: sqlite3.Connection, gallica_url=None, secret: bytes | None = None):
        self.conn = conn
        self.gallica_url = gallica_url or (lambda *_: None)
        self.coffre = Coffre(secret)
        self._verrou = threading.Lock()
        self._pieces: list[dict] | None = None
        self._passages: dict[int, list[int]] = {}
        ep = METADATA / "episodes.json"
        self.episodes = [e for e in json.loads(ep.read_text(encoding="utf-8"))["episodes"]
                         if e.get("debut") and e.get("fin")] if ep.exists() else []
        tb = METADATA / "tableaux.json"
        self.tableaux = json.loads(tb.read_text(encoding="utf-8")) if tb.exists() else []
        self.ecartees: dict[str, int] = {}

    # ── Pièces admises ──────────────────────────────────────────────────────
    def _texte(self, lid: int) -> tuple[str, dict]:
        ids = self._passages.get(lid, [lid])
        rows = {r[0]: r for r in self.conn.execute(
            f"SELECT id, chunk_key, title, date_iso, text FROM chunks WHERE id IN ({','.join('?' * len(ids))})", ids)}
        parts = [rows[i] for i in ids if i in rows]
        texte = "\n".join((r[4] or "").strip() for r in parts)
        p = parts[0]
        return texte, {"id": lid, "chunk_key": p[1] or "", "titre": p[2] or "", "date": p[3]}

    def pieces(self) -> list[dict]:
        """Les lettres admises (calculées une fois) : [{id, date, annee, episode}]."""
        with self._verrou:
            if self._pieces is not None:
                return self._pieces
            _, self._passages = build_letter_index(self.conn)
            rows = {r[0]: r for r in self.conn.execute(
                "SELECT id, source_kind, date_iso, date_reliable FROM chunks")}
            out, ecart = [], {}

            def non(raison):
                ecart[raison] = ecart.get(raison, 0) + 1
            for lid in self._passages:
                _, kind, date, fiable = rows[lid]
                if kind not in ("napoleon_letter", "napoleon_order"):
                    continue
                if fiable != 1 or not date or len(date) != 10 or not DATES_ADMISES[0] <= date <= DATES_ADMISES[1]:
                    non("date non sûre")
                    continue
                texte, meta = self._texte(lid)
                if not TEXTE_MIN <= len(texte) <= TEXTE_MAX:
                    non("longueur")
                    continue
                try:
                    d = dt.date.fromisoformat(date)
                except ValueError:
                    non("date illisible")
                    continue
                greg, repu, _ = lire_en_tete(texte)
                if greg and repu and abs((greg - repu).days) > 1:
                    non("en-tête contradictoire")
                    continue
                tete = greg or repu
                if tete is None:
                    non("pas de date en tête")
                    continue
                if abs((tete - d).days) > 1:
                    non("en-tête et édition en désaccord")
                    continue
                if plusieurs_en_tetes(texte):
                    non("plusieurs lettres réunies")
                    continue
                if fuites(effacer_dates(texte)) or fuites(effacer_dates(titre_sans_numero(meta["titre"]))):
                    non("date restante après effacement")
                    continue
                out.append({"id": lid, "date": date, "annee": d.year})
            for e in self.episodes:
                for p in out:
                    if e["debut"] <= p["date"] <= e["fin"]:
                        p.setdefault("episodes", []).append(e["id"])
            self._pieces, self.ecartees = out, ecart
            return out

    # ── Génération ──────────────────────────────────────────────────────────
    def nouvelle(self, type_: str, difficulte: str = "moyen", vus=(), graine=None) -> dict:
        if type_ not in TYPES:
            raise ErreurEnquete(f"type inconnu : {type_}")
        if difficulte not in DIFFICULTES:
            raise ErreurEnquete(f"difficulté inconnue : {difficulte}")
        rnd = random.Random(graine)
        vus = {str(v) for v in vus or []}
        enquete = {"dater": self._dater, "liasse": self._liasse, "tableau": self._tableau}[type_](difficulte, rnd, vus)
        enquete.update({"type": type_, "difficulte": difficulte, "essais": ESSAIS[type_]})
        return enquete

    def _piece_masquee(self, lid: int, difficulte: str, limite: int | None = None) -> dict:
        texte, meta = self._texte(lid)
        _, _, pos = lire_en_tete(texte)
        if difficulte == "difficile" and pos:
            # le lieu d'en-tête (« Saint-Cloud, 30 avril 1812. ») est effacé avec la date
            avant = texte[:pos[0]]
            coupe = max(avant.rfind("\n"), avant.rfind(". ")) + 1
            if len(avant) - coupe <= 80:
                texte = texte[:coupe] + EFFACE + texte[pos[0]:]
        masque = effacer_dates(texte)
        if limite and len(masque) > limite:
            masque = masque[:limite].rsplit(" ", 1)[0] + " …"
        return {"titre": effacer_dates(titre_sans_numero(meta["titre"])), "texte": masque}

    def _dater(self, difficulte, rnd, vus) -> dict:
        pool = [p for p in self.pieces() if f"lettre:{p['id']}" not in vus] or self.pieces()
        if not pool:
            raise ErreurEnquete("aucune pièce admise")
        p = rnd.choice(pool)
        annees = sorted({x["annee"] for x in self.pieces()})
        enquete = {"piece": self._piece_masquee(p["id"], difficulte), "bornes": [annees[0], annees[-1]]}
        cle = {"t": "dater", "d": difficulte, "id": p["id"]}
        if difficulte == "facile":
            leurres = [a for a in annees if abs(a - p["annee"]) >= 2]
            choix = rnd.sample(leurres, 2) + [p["annee"]]
            rnd.shuffle(choix)
            enquete["choix_annees"] = choix
        enquete["jeton"] = self.coffre.fermer({**cle, "iat": int(time.time())})
        return enquete

    def _liasse(self, difficulte, rnd, vus) -> dict:
        n, ecart = LIASSE[difficulte]
        par_episode: dict[str, list[dict]] = {}
        for p in self.pieces():
            for e in p.get("episodes", []):
                par_episode.setdefault(e, []).append(p)
        episodes = [e for e in self.episodes if len(par_episode.get(e["id"], [])) >= n]
        rnd.shuffle(episodes)
        for e in episodes:
            cand = par_episode[e["id"]][:]
            rnd.shuffle(cand)
            cand.sort(key=lambda p: f"lettre:{p['id']}" in vus)          # les pièces déjà vues en dernier
            pris = []
            for p in cand:
                d = dt.date.fromisoformat(p["date"])
                if all(abs((d - dt.date.fromisoformat(q["date"])).days) >= ecart for q in pris):
                    pris.append(p)
                if len(pris) == n:
                    break
            if len(pris) < n:
                continue
            rnd.shuffle(pris)
            etiquettes = [chr(ord("A") + i) for i in range(n)]
            pieces = [{"etiquette": et, **self._piece_masquee(p["id"], difficulte, EXTRAIT_LIASSE)}
                      for et, p in zip(etiquettes, pris)]
            cle = {"t": "liasse", "d": difficulte, "ep": e["id"], "ids": {et: p["id"] for et, p in zip(etiquettes, pris)}}
            return {"episode": {"id": e["id"], "titre": effacer_dates(e.get("titre") or "")}, "pieces": pieces,
                    "jeton": self.coffre.fermer({**cle, "iat": int(time.time())})}
        raise ErreurEnquete("aucun épisode n'a assez de pièces pour cette difficulté")

    def _tableaux_classes(self) -> tuple[list[dict], list[dict]]:
        avant, apres = [], []
        for t in self.tableaux:
            a, nette = _annee_tableau(t.get("date", ""))
            if a is None:
                continue
            if (nette and a <= 1815) or (not nette and a <= 1810 and not re.search(r"apr[èe]s", t["date"])):
                avant.append(t)
            elif (nette and a > PRINTEMPS_1821) or (not nette and a >= 1830 and not re.search(r"avant", t["date"])):
                apres.append(t)
        return avant, apres

    def _tableau(self, difficulte, rnd, vus) -> dict:
        avant, apres = self._tableaux_classes()
        n = 4 if difficulte == "difficile" else 3
        if len(avant) < n - 1 or not apres:
            raise ErreurEnquete("catalogue des tableaux insuffisant")
        intrus = rnd.choice([t for t in apres if f"tableau:{t['id']}" not in vus] or apres)
        oeuvres = rnd.sample(avant, n - 1) + [intrus]
        rnd.shuffle(oeuvres)
        etiquettes = [chr(ord("A") + i) for i in range(n)]
        choix = [{"etiquette": et, "id": t["id"], "titre": t.get("titre", ""),
                  **({"peintre": t.get("peintre", "")} if difficulte == "facile" else {})}
                 for et, t in zip(etiquettes, oeuvres)]
        cle = {"t": "tableau", "d": difficulte, "ids": {et: t["id"] for et, t in zip(etiquettes, oeuvres)},
               "intrus": etiquettes[oeuvres.index(intrus)]}
        return {"oeuvres": choix, "jeton": self.coffre.fermer({**cle, "iat": int(time.time())})}

    # ── Vérification ────────────────────────────────────────────────────────
    def verifier(self, jeton: str, reponse: dict, essai: int = 1) -> dict:
        cle = self.coffre.ouvrir(jeton or "")
        if not cle:
            raise ErreurEnquete("jeton invalide ou expiré")
        reponse = reponse or {}
        f = {"dater": self._verifier_dater, "liasse": self._verifier_liasse, "tableau": self._verifier_tableau}[cle["t"]]
        out = f(cle, reponse)
        out["juste"] = out["score"] == 100
        out["revele"] = out["juste"] or essai >= ESSAIS[cle["t"]]
        if not out["revele"]:
            out.pop("revelation", None)
            out.pop("deblocages", None)
        out["souvenir"] = {"disponible": SOUVENIR_ACTIF}
        return out

    def _revelation_lettre(self, lid: int) -> dict:
        texte, meta = self._texte(lid)
        _, _, pos = lire_en_tete(texte)
        return {"ref": f"lettre:{lid}", "titre": titre_sans_numero(meta["titre"]), "date": meta["date"],
                "texte": texte[:12000], "url": self.gallica_url(meta["chunk_key"], meta["titre"]),
                "en_tete": texte[max(0, pos[0] - 60):pos[1]].strip() if pos else ""}

    @staticmethod
    def _doc_lettre(r: dict) -> dict:
        return {"ref": r["ref"], "genre": "lettre", "nom": r["titre"][:90], "date": r["date"]}

    def _verifier_dater(self, cle, reponse) -> dict:
        _, meta = self._texte(cle["id"])
        vraie = dt.date.fromisoformat(meta["date"])
        d = cle["d"]
        try:
            if d == "facile":
                annee = int(reponse.get("annee"))
                score, sens = (100 if annee == vraie.year else 0), (annee > vraie.year) - (annee < vraie.year)
            elif d == "moyen":
                a, m = (int(x) for x in str(reponse.get("mois"))[:7].split("-"))
                proposee = dt.date(a, m, 15)
                if (a, m) == (vraie.year, vraie.month):
                    score = 100
                else:
                    e = abs((proposee - vraie).days)
                    score = 50 if e <= 92 else 25 if e <= 366 else 0
                sens = ((a, m) > (vraie.year, vraie.month)) - ((a, m) < (vraie.year, vraie.month))
            else:
                proposee = dt.date.fromisoformat(str(reponse.get("date"))[:10])
                e = abs((proposee - vraie).days)
                score = 100 if e <= 7 else 75 if e <= 31 else 50 if e <= 92 else 25 if e <= 366 else 0
                sens = (proposee > vraie) - (proposee < vraie)
        except (TypeError, ValueError):
            raise ErreurEnquete("réponse illisible") from None
        rev = self._revelation_lettre(cle["id"])
        return {"score": score, "indice": {"sens": sens}, "revelation": {"lettres": [rev]},
                "deblocages": {"docs": [self._doc_lettre(rev)], "episodes": []}}

    def _verifier_liasse(self, cle, reponse) -> dict:
        ordre = [str(x) for x in reponse.get("ordre") or []]
        ids = cle["ids"]
        if sorted(ordre) != sorted(ids):
            raise ErreurEnquete("l'ordre doit contenir chaque pièce une fois")
        dates = {et: self._texte(lid)[1]["date"] for et, lid in ids.items()}
        paires = bien = 0
        for i in range(len(ordre)):
            for j in range(i + 1, len(ordre)):
                paires += 1
                bien += dates[ordre[i]] < dates[ordre[j]]
        score = round(100 * bien / paires)
        lettres = [self._revelation_lettre(ids[et]) | {"etiquette": et} for et in sorted(ids, key=lambda k: dates[k])]
        return {"score": score, "indice": {"paires_bien_placees": bien, "paires": paires},
                "revelation": {"lettres": lettres, "ordre": sorted(ids, key=lambda k: dates[k])},
                "deblocages": {"docs": [self._doc_lettre(r) for r in lettres], "episodes": [f"episode:{cle['ep']}"]}}

    def _verifier_tableau(self, cle, reponse) -> dict:
        choix = str(reponse.get("etiquette") or "")
        if choix not in cle["ids"]:
            raise ErreurEnquete("choix inconnu")
        par_id = {t["id"]: t for t in self.tableaux}
        oeuvres = []
        for et, tid in cle["ids"].items():
            t = par_id.get(tid, {})
            commons = t.get("commons") or ""
            oeuvres.append({"etiquette": et, "id": tid, "ref": f"tableau:{tid}", "titre": t.get("titre", ""),
                            "peintre": t.get("peintre", ""), "date": t.get("date", ""), "intrus": et == cle["intrus"],
                            "commons": ("https://commons.wikimedia.org/wiki/" + commons.replace(" ", "_"))
                                       if commons else None})
        intrus = next(o for o in oeuvres if o["intrus"])
        return {"score": 100 if choix == cle["intrus"] else 0, "indice": {},
                "revelation": {"oeuvres": oeuvres},
                "deblocages": {"docs": [{"ref": intrus["ref"], "genre": "tableau", "nom": intrus["titre"],
                                         "date": intrus["date"], "image": f"/decor/tableaux/{intrus['id']}.jpg"}],
                               "episodes": []}}


def souvenir(*_args, **_kwargs):
    """« Napoléon se souvient » (tranche 2) : l'archiviste sert la pièce révélée et une ou deux lettres voisines au
    narrateur, qui raconte d'après elles. Payant : désactivé tant qu'un essai chiffré n'a pas été accepté."""
    raise NotImplementedError("Napoléon se souvient : désactivé dans le prototype (SOUVENIR_ACTIF = False)")


# ---------------------------------------------------------------------------
# Points d'entrée (enregistrés par napoleon_api.py)
# ---------------------------------------------------------------------------

def creer_blueprint(enquetes: Enquetes):
    from flask import Blueprint, jsonify, request
    bp = Blueprint("enquete", __name__)

    @bp.post("/enquete/nouvelle")
    def enquete_nouvelle():
        d = request.json or {}
        try:
            return jsonify(enquetes.nouvelle(str(d.get("type") or "dater"), str(d.get("difficulte") or "moyen"),
                                             [str(v)[:120] for v in (d.get("vus") or [])][:3000], d.get("graine")))
        except ErreurEnquete as e:
            return jsonify({"error": str(e)}), 400

    @bp.post("/enquete/verifier")
    def enquete_verifier():
        d = request.json or {}
        try:
            essai = max(1, min(int(d.get("essai") or 1), 9))
            return jsonify(enquetes.verifier(str(d.get("jeton") or ""), d.get("reponse") or {}, essai))
        except ErreurEnquete as e:
            return jsonify({"error": str(e)}), 400
        except (TypeError, ValueError):
            return jsonify({"error": "requête illisible"}), 400

    return bp


# ---------------------------------------------------------------------------
# Essai et contrôle en ligne de commande
# ---------------------------------------------------------------------------

def _controle(E: Enquetes, n: int) -> int:
    """n enquêtes par type et par difficulté : aucune fuite de date, clé relue, bonne réponse = 100."""
    erreurs = 0
    for type_ in TYPES:
        for diff in DIFFICULTES:
            for k in range(n):
                q = E.nouvelle(type_, diff, graine=f"{type_}-{diff}-{k}")
                textes = ([q["piece"]["titre"], q["piece"]["texte"]] if type_ == "dater" else
                          [x for p in q.get("pieces", []) for x in (p["titre"], p["texte"])])
                f = [x for t in textes for x in fuites(t)]
                if f:
                    erreurs += 1
                    print(f"  FUITE {type_}/{diff} : {f[:3]}")
                cle = E.coffre.ouvrir(q["jeton"])
                if type_ == "dater":
                    vraie = E._texte(cle["id"])[1]["date"]
                    rep = {"facile": {"annee": int(vraie[:4])}, "moyen": {"mois": vraie[:7]},
                           "difficile": {"date": vraie}}[diff]
                elif type_ == "liasse":
                    rep = {"ordre": sorted(cle["ids"], key=lambda et: E._texte(cle["ids"][et])[1]["date"])}
                else:
                    rep = {"etiquette": cle["intrus"]}
                v = E.verifier(q["jeton"], rep)
                if v["score"] != 100 or not v["revele"]:
                    erreurs += 1
                    print(f"  SCORE {type_}/{diff} : {v['score']}")
            print(f"  {type_:8s} {diff:9s} : {n} enquêtes contrôlées", flush=True)
    return erreurs


def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--type", choices=TYPES, default="dater")
    ap.add_argument("--difficulte", choices=DIFFICULTES, default="moyen")
    ap.add_argument("--graine")
    ap.add_argument("--controle", type=int, default=0, help="n enquêtes par type et difficulté, contrôlées")
    a = ap.parse_args()
    E = Enquetes(sqlite3.connect(DB, check_same_thread=False))
    t0 = time.time()
    print(f"{len(E.pieces())} pièces admises en {time.time() - t0:.1f} s ; écartées : {E.ecartees}")
    if a.controle:
        erreurs = _controle(E, a.controle)
        print("Contrôle : " + ("aucune erreur" if not erreurs else f"{erreurs} erreur(s)"))
        sys.exit(1 if erreurs else 0)
    q = E.nouvelle(a.type, a.difficulte, graine=a.graine)
    print(json.dumps({k: v for k, v in q.items() if k != "jeton"}, ensure_ascii=False, indent=1)[:3000])


if __name__ == "__main__":
    main()

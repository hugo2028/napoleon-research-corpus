"""Lecture au fil des visites : le graphe des lettres se remplit à mesure que l'archiviste les joint aux réponses.

Chaque lettre jointe à une réponse et pas encore lue est lue une seule fois par la lecture simple du protocole
(graphe/scripts/lecture_simple.py : un appel, candidats du registre donnés d'avance, citations vérifiées dans le
texte), en arrière-plan, après la réponse : le visiteur n'attend rien. Le résultat va dans une base à part
(data/rag/graphe_lu.sqlite), que napoleon_graphe.py superpose au graphe du corpus : la base du graphe n'est jamais
modifiée, et la lecture n'est jamais refaite (une lettre lue l'est pour tous les visiteurs suivants).

Coût : ≈ 0,001 $ par lettre avec gpt-6-luna (essai Austerlitz, docs/EXEMPLES_AUSTERLITZ.md). Plafond par jour
(LECTURE_PLAFOND_JOUR, 0,20 $ par défaut : ≈ 150 lettres) ; au-delà, les lettres attendent la visite suivante.

Réglages (.env) : LECTURE_AU_FIL=0 pour couper ; LECTURE_MODELE (gpt-6-luna) ; LECTURE_EFFORT (low) ;
LECTURE_PLAFOND_JOUR ; LECTURE_WIKIDATA=0 pour ne pas chercher dans Wikidata les entités hors registre.

Rattachement au graphe : une entité du registre garde son identifiant (le même que dans le graphe) ; une entité
trouvée dans Wikidata prend l'identifiant du registre qui porte le même QID, sinon un identifiant à elle ; une entité
non identifiée n'est rattachée que si son nom est déjà une forme connue du graphe, sinon elle n'est pas ajoutée (une
identité fausse est pire que pas d'identité). Napoléon lui-même n'est pas un nœud du graphe.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import queue
import sqlite3
import sys
import threading
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
LU = RACINE / "data" / "rag" / "graphe_lu.sqlite"
PRIX = {"gpt-6-luna": (0.10, 0.50), "gpt-6.1-terra": (1.00, 5.00), "gpt-4.1-mini": (0.40, 1.60),
        "gpt-4.1-nano": (0.10, 0.40), "gpt-4.1": (2.00, 8.00)}

SCHEMA = """
CREATE TABLE IF NOT EXISTS lectures (document TEXT PRIMARY KEY, jour TEXT, modele TEXT, cout REAL, tokens_in INTEGER,
    tokens_out INTEGER, difficile INTEGER, mentions INTEGER, liens INTEGER, rejetes INTEGER, reponse TEXT);
CREATE TABLE IF NOT EXISTS entites (id TEXT PRIMARY KEY, type TEXT, nom TEXT, notice TEXT, qid TEXT);
CREATE TABLE IF NOT EXISTS mentions (entite TEXT, document TEXT, forme TEXT, certitude TEXT);
CREATE TABLE IF NOT EXISTS relations (a TEXT, b TEXT, relation TEXT, nature TEXT, document TEXT, citation TEXT);
CREATE INDEX IF NOT EXISTS lu_mentions_doc ON mentions(document);
CREATE INDEX IF NOT EXISTS lu_relations_a ON relations(a);
CREATE INDEX IF NOT EXISTS lu_relations_b ON relations(b);
"""


def preparer(chemin: Path = LU) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(chemin) as c:
        c.executescript(SCHEMA)
        # Napoléon n'est pas un nœud du graphe du corpus (il est partout) ; or presque tous les liens lus partent de
        # lui (« ordonne à Murat de poursuivre l'ennemi ») : il en devient un ici, pour que ces liens se voient
        c.execute("INSERT OR IGNORE INTO entites VALUES ('napoleon', 'personne', 'Napoléon', "
                  "'Empereur des Français (1769-1821)', 'Q517')")


def depense_du_jour(c: sqlite3.Connection) -> float:
    return c.execute("SELECT COALESCE(SUM(cout), 0) FROM lectures WHERE jour=?", (dt.date.today().isoformat(),)).fetchone()[0]


class LectureAuFil:
    """Une file et un fil de travail : les lettres demandées sont lues une à une, en arrière-plan."""

    def __init__(self, cle_api: str | None, graphe=None, chemin: Path = LU):
        self.actif = bool(cle_api) and os.getenv("LECTURE_AU_FIL", "1") != "0"
        self.cle = cle_api
        self.graphe = graphe
        self.chemin = chemin
        self.modele = os.getenv("LECTURE_MODELE", "gpt-6-luna")
        self.effort = os.getenv("LECTURE_EFFORT", "low")
        self.plafond = float(os.getenv("LECTURE_PLAFOND_JOUR", "0.20"))
        self.wikidata = os.getenv("LECTURE_WIKIDATA", "1") != "0"
        self.file: queue.Queue = queue.Queue()
        self.en_cours: set[str] = set()
        self.verrou = threading.Lock()
        if self.actif:
            preparer(chemin)
            threading.Thread(target=self._travail, name="lecture-au-fil", daemon=True).start()

    # ── Appelé par l'API (fil de la requête) : ne fait qu'empiler ──
    def demander(self, refs: list[str]) -> None:
        if not self.actif:
            return
        with self.verrou:
            for r in refs:
                if r.startswith("lettre:") and r not in self.en_cours:
                    self.en_cours.add(r)
                    self.file.put(r)

    def etat(self) -> dict:
        if not self.actif:
            return {"actif": False}
        with sqlite3.connect(self.chemin) as c:
            n, cout = c.execute("SELECT COUNT(*), COALESCE(SUM(cout), 0) FROM lectures").fetchone()
            rel = c.execute("SELECT COUNT(*) FROM relations").fetchone()[0]
            jour = depense_du_jour(c)
        return {"actif": True, "modele": self.modele, "lettres_lues": n, "relations": rel, "cout_total": round(cout, 4),
                "cout_du_jour": round(jour, 4), "plafond_jour": self.plafond, "en_attente": self.file.qsize()}

    # ── Fil de travail : tout ce qui touche au registre et aux bases SQLite reste dans ce fil ──
    def _travail(self) -> None:
        base = outils = None
        while True:
            ref = self.file.get()
            try:
                c = sqlite3.connect(self.chemin)
                if c.execute("SELECT 1 FROM lectures WHERE document=?", (ref,)).fetchone():
                    continue
                if depense_du_jour(c) >= self.plafond:
                    print(f"[LECTURE] plafond du jour atteint ({self.plafond} $) : {ref} attendra")
                    continue
                if base is None:
                    base, outils = self._charger()
                self._lire(c, base, outils, ref)
            except Exception as e:      # une lettre qui échoue ne bloque pas les suivantes ; elle sera redemandée
                print(f"[LECTURE] {ref} : {type(e).__name__} {str(e)[:200]}")
            finally:
                c.close()
                with self.verrou:
                    self.en_cours.discard(ref)

    def _charger(self):
        sys.path.insert(0, str(RACINE / "graphe" / "scripts"))
        import lecture_simple as ls          # noqa: E402  (registre, candidats, contrôles du protocole)
        from openai import OpenAI
        if not self.wikidata:
            ls.rattacher_wikidata = lambda *a, **k: None
        base = ls.Base()
        par_qid = {v["qid"]: k for k, v in base.reg["entites"].items() if v.get("qid")}
        return base, {"ls": ls, "client": OpenAI(api_key=self.cle), "consigne": ls.CONSIGNE.read_text(encoding="utf-8"),
                      "par_qid": par_qid, "napoleon": __import__("lecteur").NAPOLEON_FORMES, "plier": ls.plier}

    def _lire(self, c: sqlite3.Connection, base, o: dict, ref: str) -> None:
        ls = o["ls"]
        doc = int(ref.split(":", 1)[1])
        d, texte = ls.entree(base, doc)
        reglage = {"reasoning_effort": self.effort} if self.modele.startswith(("gpt-5", "gpt-6")) else {"temperature": 0}
        r = o["client"].chat.completions.create(model=self.modele, **reglage, response_format={"type": "json_object"},
                                                messages=[{"role": "system", "content": o["consigne"]},
                                                          {"role": "user", "content": texte}])
        pi, po = PRIX.get(self.modele, (2.0, 8.0))
        cout = (r.usage.prompt_tokens * pi + r.usage.completion_tokens * po) / 1e6
        try:
            rep = json.loads(r.choices[0].message.content)
        except json.JSONDecodeError:
            rep = {"difficile": True, "raisons": ["JSON invalide"]}
        lu = ls.controler(base, d, rep)
        ids = self._rattacher(base, o, lu["mentions"])
        noms = {}
        with c:
            for m in lu["mentions"]:
                k = ids.get(m.get("forme"))
                if k:
                    c.execute("INSERT INTO mentions VALUES (?,?,?,?)", (k, ref, m.get("forme"), m.get("certitude")))
                    noms[o["plier"](m.get("forme") or "")] = k
            n_liens = 0
            for l in lu["liens"]:
                a, b = self._extremite(o, noms, l.get("de")), self._extremite(o, noms, l.get("vers"))
                if a and b and a != b:
                    n_liens += 1
                    c.execute("INSERT INTO relations VALUES (?,?,?,?,?,?)",
                              (a, b, (l.get("relation") or "")[:80], (l.get("nature") or "autre")[:20], ref,
                               (l.get("citation") or "")[:400]))
            c.execute("INSERT OR REPLACE INTO lectures VALUES (?,?,?,?,?,?,?,?,?,?,?)",
                      (ref, dt.date.today().isoformat(), self.modele, round(cout, 6), r.usage.prompt_tokens,
                       r.usage.completion_tokens, int(lu["difficile"]), len(lu["mentions"]), n_liens,
                       len(lu["liens_rejetes"]), json.dumps(lu, ensure_ascii=False)))
        if self.graphe is not None:
            self.graphe.rafraichir()
        print(f"[LECTURE] {ref} {d['date']} : {len(ids)} entités, {n_liens} liens, {cout:.4f} $")

    def _rattacher(self, base, o: dict, mentions: list) -> dict:
        """forme écrite → identifiant de nœud du graphe (voir l'en-tête du module) ; écrit les entités nouvelles."""
        out = {}
        for m in mentions:
            e, forme = m.get("entite") or "", m.get("forme") or ""
            if o["plier"](forme) in o["napoleon"]:
                continue
            k = None
            if e in base.reg["entites"]:
                k = e
            elif e.startswith("wd:") or "~" in e:
                qid = e.split(":", 1)[1] if e.startswith("wd:") else e.split("~", 1)[1]
                k = o["par_qid"].get(qid)
                fiche = base.ent.get(e) or {}
                nom = fiche.get("nom") or m.get("nom_nil") or forme
                if not k and self.graphe is not None:      # le graphe la connaît déjà sous ce nom exact
                    k = self.graphe.resoudre([nom]).get(nom)
                if not k:
                    k = f"{_cle(nom)}-{qid.lower()}"
                    with sqlite3.connect(self.chemin) as c:
                        c.execute("INSERT OR IGNORE INTO entites VALUES (?,?,?,?,?)",
                                  (k, m.get("type"), nom, (fiche.get("notice") or "")[:300], qid))
            elif self.graphe is not None:              # non identifiée : seulement une forme déjà connue du graphe
                k = self.graphe.resoudre([forme]).get(forme)
            if k:
                out[forme] = k
        return out

    @staticmethod
    def _extremite(o: dict, noms: dict, forme: str | None) -> str | None:
        f = o["plier"](forme or "")
        if f in o["napoleon"] or f in ("napoleon", "l'empereur"):
            return "napoleon"
        if f in noms:
            return noms[f]
        proches = [k for k in noms if len(k) >= 4 and len(f) >= 4 and (k in f or f in k)]
        return noms[proches[0]] if len(proches) == 1 else None


def _cle(nom: str) -> str:
    from napoleon_graphe import cle
    return cle(nom)

"""
etapes.py — Les étapes du projet, rejouées une à une pour mesurer ce que chacune apporte.

Chaque étape ajoute UNE évolution à la précédente ; même modèle de réponse (LLM_MODEL) partout.

  0  sans_rag        le modèle seul                                     → baseline/no_rag_api.py
  1  ocr_brut        RAG classique (5 plus proches) sur les 52 001 passages extraits de Gallica, OCR non corrigé
  2  corrige         le même RAG sur les lettres corrigées par IA (base de septembre : napoleon_clean.avant_tome10)
  3  dates           + la période de la question est lue par le modèle, la recherche s'y limite,
                     les lettres sont données datées et dans l'ordre chronologique
  4  dates_fiables   + base actuelle : vrai tome 10, 984 années corrigées, seules les dates sûres
  5  consigne        + consigne de narration du projet (Napoléon au printemps 1821, rien hors des sources,
                     citations mot pour mot) et fiche personnelle
  6  projet          l'archiviste à outils complet                      → pipeline/napoleon_api.py

Usage :
  python baseline/etapes.py index-ocr          # construit l'index de l'étape 1 (une fois, ~0,30 $ d'embeddings)
  python baseline/etapes.py serve              # étapes 1 à 5 sur le port 5004 : /<etape>/chat
  python baseline/etapes.py ask dates "Racontez-moi Austerlitz"
Le banc : python scripts/compare_baseline.py (voir son en-tête).
"""

from __future__ import annotations

import glob
import json
import os
import re
import sqlite3
import sys
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

MODEL = os.getenv("LLM_MODEL", "gpt-4.1-mini")
EMBEDDING_MODEL = "text-embedding-3-small"
TOP_K = 5
OCR_PASSAGES = ROOT / "napoleon-corpus" / "processed" / "passages"
OCR_DB = ROOT / "data" / "rag" / "etape1_ocr_brut.sqlite"          # local (data/rag/* est ignoré par git)
DB_SEPTEMBRE = ROOT / "data" / "rag" / "napoleon_clean.avant_tome10.sqlite"
DB_ACTUELLE = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
FICHE = ROOT / "napoleon-corpus" / "metadata" / "napoleon_fiche.md"

PROMPT_SIMPLE = ("Tu es Napoléon Bonaparte. Réponds aux questions de l'utilisateur à la première personne, "
                 "en t'appuyant sur les extraits de ta correspondance fournis.")

ETAPES = {
    "ocr_brut":      {"base": "ocr",      "dates": False, "fiables": False, "consigne": False},
    "corrige":       {"base": "septembre", "dates": False, "fiables": False, "consigne": False},
    "dates":         {"base": "septembre", "dates": True,  "fiables": False, "consigne": False},
    "dates_fiables": {"base": "actuelle", "dates": True,  "fiables": True,  "consigne": False},
    "consigne":      {"base": "actuelle", "dates": True,  "fiables": True,  "consigne": True},
}

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY"))


# --- Étape 1 : index de l'OCR brut -------------------------------------------
def _annee(date_text: str) -> str:
    """Année lisible dans la date brute (« 4 brumaire an II (25 octobre 1793) » → 1793), sinon « ? »."""
    m = re.findall(r"\b(1[78]\d\d)\b", date_text or "")
    return m[-1] if m else "?"


def index_ocr():
    passages = []
    for f in sorted(glob.glob(str(OCR_PASSAGES / "*.json"))):
        for p in json.load(open(f, encoding="utf-8")):
            if (p.get("text") or "").strip():
                passages.append((f"{Path(f).stem}:{p['id']}", (p.get("section") or "")[:200],
                                 _annee(p.get("date_text") or p.get("date") or ""), p["text"]))
    conn = sqlite3.connect(OCR_DB)
    conn.execute("CREATE TABLE IF NOT EXISTS chunks (id INTEGER PRIMARY KEY, cle TEXT UNIQUE, title TEXT, "
                 "date_iso TEXT, text TEXT, vector BLOB)")
    done = {r[0] for r in conn.execute("SELECT cle FROM chunks")}
    todo = [p for p in passages if p[0] not in done]
    print(f"{len(passages)} passages, {len(todo)} à indexer")

    def embed(batch):
        import time
        from openai import RateLimitError
        for attempt in range(8):
            try:
                resp = client.embeddings.create(model=EMBEDDING_MODEL, input=[p[3][:8000] for p in batch])
                return batch, [np.asarray(d.embedding, dtype=np.float32).tobytes() for d in resp.data]
            except RateLimitError:
                time.sleep(2 ** attempt)
        raise RuntimeError("limite de débit OpenAI : relancer index-ocr (il reprend où il s'est arrêté)")

    batches = [todo[i:i + 200] for i in range(0, len(todo), 200)]
    with ThreadPoolExecutor(4) as pool:
        for n, (batch, vecs) in enumerate(pool.map(embed, batches), 1):
            conn.executemany("INSERT INTO chunks (cle, title, date_iso, text, vector) VALUES (?,?,?,?,?)",
                             [(*p, v) for p, v in zip(batch, vecs)])
            conn.commit()
            if n % 20 == 0:
                print(f"  {n}/{len(batches)} lots")
    print("index OCR prêt :", OCR_DB)


# --- Bases ----------------------------------------------------------------------
class Base:
    def __init__(self, kind: str):
        if kind == "ocr":
            conn = sqlite3.connect(OCR_DB)
            rows = conn.execute("SELECT id, title, date_iso, text, 1, vector FROM chunks").fetchall()
        else:
            conn = sqlite3.connect(DB_SEPTEMBRE if kind == "septembre" else DB_ACTUELLE)
            rows = conn.execute("SELECT c.id, c.title, c.date_iso, c.text, c.date_reliable, e.vector "
                                "FROM chunks c JOIN embeddings e ON e.chunk_id = c.id").fetchall()
        self.chunks = [{"id": r[0], "title": r[1] or "", "date": r[2] or "?", "text": r[3], "fiable": bool(r[4])}
                       for r in rows]
        self.vectors = np.vstack([np.frombuffer(r[5], dtype=np.float32) for r in rows])
        self.vectors /= np.linalg.norm(self.vectors, axis=1, keepdims=True)
        self.dates = np.array([c["date"][:10] for c in self.chunks])
        self.fiables = np.array([c["fiable"] for c in self.chunks])
        print(f"[base {kind}] {len(self.chunks)} passages")

    def search(self, question: str, periode=None, fiables=False, k=TOP_K) -> list[dict]:
        q = np.asarray(client.embeddings.create(model=EMBEDDING_MODEL, input=question).data[0].embedding,
                       dtype=np.float32)
        scores = self.vectors @ (q / np.linalg.norm(q))
        mask = np.ones(len(scores), dtype=bool)
        if fiables:
            mask &= self.fiables
        if periode:
            mask &= (self.dates >= periode[0]) & (self.dates <= periode[1])
        if not mask.any():          # rien dans la période : on cherche partout plutôt que de ne rien servir
            mask = self.fiables if fiables else np.ones(len(scores), dtype=bool)
        scores = np.where(mask, scores, -np.inf)
        return [self.chunks[i] for i in np.argsort(scores)[::-1][:k]]


_bases: dict[str, Base] = {}


def base(kind: str) -> Base:
    if kind not in _bases:
        _bases[kind] = Base(kind)
    return _bases[kind]


# --- Étape 3 : la période de la question ----------------------------------------
def periode_question(question: str) -> list[str] | None:
    reply = client.chat.completions.create(
        model=MODEL, response_format={"type": "json_object"},
        messages=[{"role": "system", "content":
                   "On interroge Napoléon Bonaparte sur sa vie. Donne la période de sa vie que vise la question, "
                   "en JSON : {\"debut\": \"AAAA-MM-JJ\", \"fin\": \"AAAA-MM-JJ\"}, la plus resserrée possible "
                   "(une bataille : quelques semaines autour). Si la question ne vise aucune période précise, "
                   "{\"debut\": null, \"fin\": null}."},
                  {"role": "user", "content": question}])
    try:
        d = json.loads(reply.choices[0].message.content)
        return [d["debut"], d["fin"]] if d.get("debut") and d.get("fin") else None
    except (ValueError, KeyError, TypeError):
        return None


# --- Étape 5 : consigne et fiche du projet ---------------------------------------
def prompt_projet() -> str:
    sys.path.insert(0, str(ROOT / "pipeline"))
    from napoleon_agent import SYSTEM_PROMPT  # consigne de narration du projet, telle quelle
    faits = [l[2:] for l in FICHE.read_text(encoding="utf-8").splitlines() if l.startswith("- ")]
    return SYSTEM_PROMPT + "\n\nCe que tu sais de toi-même (fiche personnelle) :\n" + "\n".join(f"- {f}" for f in faits)


# --- Réponse --------------------------------------------------------------------
def answer(etape: str, history: list[dict], question: str) -> tuple[str, list[dict]]:
    cfg = ETAPES[etape]
    periode = periode_question(question) if cfg["dates"] else None
    passages = base(cfg["base"]).search(question, periode, cfg["fiables"])
    if cfg["dates"]:
        passages.sort(key=lambda p: p["date"])
    context = "\n\n".join(f"[{p['date']}] {p['title']}\n{p['text']}" for p in passages)
    intro = f"Période visée : du {periode[0]} au {periode[1]}.\n\n" if periode else ""
    system = prompt_projet() if cfg["consigne"] else PROMPT_SIMPLE
    messages = [{"role": "system", "content": system}, *history,
                {"role": "user", "content": f"{intro}Extraits :\n{context}\n\nQuestion : {question}"}]
    text = client.chat.completions.create(model=MODEL, messages=messages).choices[0].message.content or ""
    text = re.sub(r"\s*\[(?:anim|cam):[^\]]*\]\s*|\s*\[\s*pause\s*\]\s*", " ", text).strip()   # balises de l'avatar
    return text, passages


app = Flask(__name__)
sessions: dict[str, list[dict]] = {}


@app.post("/<etape>/chat")
def chat(etape):
    if etape not in ETAPES:
        return jsonify({"error": f"étape inconnue : {etape}"}), 404
    data = request.json or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "message requis"}), 400
    conv_id = data.get("conversation_id") or str(uuid.uuid4())
    history = sessions.setdefault(f"{etape}:{conv_id}", [])
    speech, passages = answer(etape, history, message)
    history += [{"role": "user", "content": message}, {"role": "assistant", "content": speech}]
    return jsonify({"conversation_id": conv_id, "speech": speech, "turn": len(history) // 2, "actions": [],
                    "sources": [{"ref": f"lettre:{p['id']}", "date": p["date"], "title": p["title"][:90],
                                 "snippet": p["text"][:100], "text": p["text"], "url": None} for p in passages]})


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cmd = sys.argv[1] if len(sys.argv) > 1 else "serve"
    if cmd == "index-ocr":
        index_ocr()
    elif cmd == "ask":
        text, used = answer(sys.argv[2], [], " ".join(sys.argv[3:]))
        print(text, "\n\n--- passages ---")
        for p in used:
            print(f"[{p['date']}] {p['title'][:80]}")
    else:
        for cfg in ETAPES.values():
            base(cfg["base"])
        prompt_projet()
        app.run(host="127.0.0.1", port=int(os.getenv("ETAPES_API_PORT", 5004)), threaded=True)

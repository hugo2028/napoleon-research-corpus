"""
naive_rag_api.py — Version témoin : « on a branché OpenAI sur une base de données ».

Même base (data/rag/napoleon_clean.sqlite), même modèle, même interface web, mais AUCUN
travail propre au projet : pas d'archiviste, pas de plan de récit, pas de filtre de dates,
pas de graphe, pas de règles de citation, pas de liens Gallica, pas de gestes.

Le tutoriel RAG classique, ni plus ni moins :
  1. embedding de la question (text-embedding-3-small)
  2. les 5 passages les plus proches (cosinus)
  3. on les colle dans le prompt d'un « Tu es Napoléon », et on appelle le modèle

Elle répond au même contrat HTTP que pipeline/napoleon_api.py : il suffit de lancer
le serveur web avec NAPOLEON_API_URL=http://localhost:5002 pour voir la différence
dans le même salon de Longwood.

Usage :
  python baseline/naive_rag_api.py              # API sur le port 5002
  python baseline/naive_rag_api.py "Que pensez-vous de Joséphine ?"   # une question en console
"""

from __future__ import annotations

import os
import sqlite3
import sys
import uuid
from pathlib import Path

import numpy as np
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

DB_PATH = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
MODEL = os.getenv("LLM_MODEL", "gpt-4.1-mini")      # même modèle que la version complète
EMBEDDING_MODEL = "text-embedding-3-small"           # celui qui a servi à indexer la base
TOP_K = 5

SYSTEM_PROMPT = (
    "Tu es Napoléon Bonaparte. Réponds aux questions de l'utilisateur à la première personne, "
    "en t'appuyant sur les extraits de ta correspondance fournis."
)

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY"))

# --- Chargement de la base -------------------------------------------------
conn = sqlite3.connect(DB_PATH, check_same_thread=False)
rows = conn.execute(
    "SELECT c.id, c.title, c.date_iso, c.text, e.vector "
    "FROM chunks c JOIN embeddings e ON e.chunk_id = c.id"
).fetchall()
CHUNKS = [{"id": r[0], "title": r[1] or "", "date": r[2] or "?", "text": r[3]} for r in rows]
VECTORS = np.vstack([np.frombuffer(r[4], dtype=np.float32) for r in rows])
VECTORS /= np.linalg.norm(VECTORS, axis=1, keepdims=True)
del rows
print(f"[naive] {len(CHUNKS)} passages chargés, modèle {MODEL}")


def retrieve(question: str, k: int = TOP_K) -> list[dict]:
    q = client.embeddings.create(model=EMBEDDING_MODEL, input=question).data[0].embedding
    q = np.asarray(q, dtype=np.float32)
    q /= np.linalg.norm(q)
    best = np.argsort(VECTORS @ q)[::-1][:k]
    return [CHUNKS[i] for i in best]


def answer(history: list[dict], question: str) -> tuple[str, list[dict]]:
    passages = retrieve(question)
    context = "\n\n".join(f"[{p['date']}] {p['title']}\n{p['text']}" for p in passages)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history,
                {"role": "user", "content": f"Extraits :\n{context}\n\nQuestion : {question}"}]
    reply = client.chat.completions.create(model=MODEL, messages=messages)
    return reply.choices[0].message.content or "", passages


# --- API (même contrat que pipeline/napoleon_api.py) -----------------------
app = Flask(__name__)
sessions: dict[str, list[dict]] = {}


@app.get("/config/status")
def config_status():
    return jsonify({"llm": True, "base_url": "https://api.openai.com/v1", "model": MODEL,
                    "agent_model": MODEL, "embeddings": True, "has_key": True})


@app.post("/chat")
def chat():
    data = request.json or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "message requis"}), 400
    conv_id = data.get("conversation_id") or str(uuid.uuid4())
    history = sessions.setdefault(conv_id, [])
    speech, passages = answer(history, message)
    history += [{"role": "user", "content": message}, {"role": "assistant", "content": speech}]
    return jsonify({
        "conversation_id": conv_id,
        "speech": speech,
        "event": "",
        "turn": len(history) // 2,
        "sources": [{"ref": f"lettre:{p['id']}", "date": p["date"], "title": p["title"][:90],
                     "snippet": p["text"][:100], "text": p["text"], "url": None} for p in passages],
        "actions": [],
    })


@app.delete("/chat")
def delete_chat():
    sessions.pop((request.json or {}).get("conversation_id", ""), None)
    return jsonify({"ok": True})


# Fonctions de la version complète qui n'existent pas ici : réponses vides.
@app.post("/entites")
def entites():
    return jsonify({"entites": [], "liens": []})


@app.route("/graphe/<path:_>", methods=["GET", "POST"])
def graphe(_):
    return jsonify({})


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.stdout.reconfigure(encoding="utf-8")
        text, used = answer([], " ".join(sys.argv[1:]))
        print(text, "\n\n--- passages ---")
        for p in used:
            print(f"[{p['date']}] {p['title'][:80]}")
    else:
        app.run(host="127.0.0.1", port=int(os.getenv("NAIVE_API_PORT", 5002)), threaded=True)

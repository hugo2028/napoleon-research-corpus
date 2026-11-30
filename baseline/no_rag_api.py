"""
no_rag_api.py — Version témoin sans aucun RAG : le modèle OpenAI seul, sans base de données.

Ce que le modèle sait de Napoléon par son entraînement, rien d'autre : pas de lettres, pas de
recherche, pas de sources. Même modèle (LLM_MODEL) et même contrat HTTP que les deux autres
versions, pour mesurer ce qu'apporte la base (naive_rag_api.py) puis le projet (napoleon_api.py).

Usage :
  python baseline/no_rag_api.py                                   # API sur le port 5003
  python baseline/no_rag_api.py "Que pensez-vous de Joséphine ?"  # une question en console
"""

from __future__ import annotations

import os
import sys
import uuid
from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, jsonify, request
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

MODEL = os.getenv("LLM_MODEL", "gpt-4.1-mini")
SYSTEM_PROMPT = ("Tu es Napoléon Bonaparte. Réponds aux questions de l'utilisateur "
                 "à la première personne.")

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY"))


def answer(history: list[dict], question: str) -> str:
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history, {"role": "user", "content": question}]
    reply = client.chat.completions.create(model=MODEL, messages=messages)
    return reply.choices[0].message.content or ""


app = Flask(__name__)
sessions: dict[str, list[dict]] = {}


@app.get("/config/status")
def config_status():
    return jsonify({"llm": True, "base_url": "https://api.openai.com/v1", "model": MODEL,
                    "agent_model": MODEL, "embeddings": False, "has_key": True})


@app.post("/chat")
def chat():
    data = request.json or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "message requis"}), 400
    conv_id = data.get("conversation_id") or str(uuid.uuid4())
    history = sessions.setdefault(conv_id, [])
    speech = answer(history, message)
    history += [{"role": "user", "content": message}, {"role": "assistant", "content": speech}]
    return jsonify({"conversation_id": conv_id, "speech": speech, "event": "",
                    "turn": len(history) // 2, "sources": [], "actions": []})


@app.delete("/chat")
def delete_chat():
    sessions.pop((request.json or {}).get("conversation_id", ""), None)
    return jsonify({"ok": True})


@app.post("/entites")
def entites():
    return jsonify({"entites": [], "liens": []})


@app.route("/graphe/<path:_>", methods=["GET", "POST"])
def graphe(_):
    return jsonify({})


if __name__ == "__main__":
    if len(sys.argv) > 1:
        sys.stdout.reconfigure(encoding="utf-8")
        print(answer([], " ".join(sys.argv[1:])))
    else:
        app.run(host="127.0.0.1", port=int(os.getenv("NO_RAG_API_PORT", 5003)), threaded=True)

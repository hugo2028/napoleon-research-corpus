#!/usr/bin/env python3
"""
Requête RAG chronologique sur napoleon_chron.sqlite.

Usage:
  python3 napoleon-corpus/scripts/rag_query_chron.py "Que pensait Napoléon de l'Angleterre ?"
  python3 napoleon-corpus/scripts/rag_query_chron.py "stratégie militaire" --period "Empire"
  python3 napoleon-corpus/scripts/rag_query_chron.py "Joséphine" --year-min 1796 --year-max 1800
  python3 napoleon-corpus/scripts/rag_query_chron.py "batailles" --top 10 --json
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sqlite3
import struct
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
DB_PATH = ROOT_DIR / "data" / "rag" / "napoleon_chron.sqlite"
EMBEDDING_MODEL = "text-embedding-3-small"

PERIODS = {
    "1": "Jeunesse",
    "2": "Révolution & Toulon",
    "3": "Première campagne d'Italie",
    "4": "Campagne d'Égypte",
    "5": "Consulat",
    "6": "Empire",
    "7": "Sainte-Hélène",
    "jeunesse": "Jeunesse",
    "révolution": "Révolution & Toulon",
    "toulon": "Révolution & Toulon",
    "italie": "Première campagne d'Italie",
    "égypte": "Campagne d'Égypte",
    "egypte": "Campagne d'Égypte",
    "consulat": "Consulat",
    "empire": "Empire",
    "helene": "Sainte-Hélène",
    "hélène": "Sainte-Hélène",
}


def normalize(v: list[float]) -> list[float]:
    norm = math.sqrt(sum(x * x for x in v))
    return [x / norm for x in v] if norm else v


def cosine(a: list[float], b: tuple) -> float:
    return sum(x * y for x, y in zip(a, b))


def unpack(blob: bytes, dim: int) -> tuple:
    return struct.unpack(f"{dim}f", blob)


def embed_query(question: str) -> list[float]:
    load_dotenv(ROOT_DIR / ".env")
    key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY")
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    if not key:
        raise RuntimeError("LLM_API_KEY introuvable dans .env")
    from openai import OpenAI
    client = OpenAI(api_key=key, base_url=base_url)
    resp = client.embeddings.create(model=EMBEDDING_MODEL, input=question)
    return normalize(resp.data[0].embedding)


def search(
    question: str,
    db_path: Path = DB_PATH,
    top: int = 6,
    period_filter: str | None = None,
    year_min: int | None = None,
    year_max: int | None = None,
) -> list[dict]:
    if not db_path.exists():
        raise FileNotFoundError(f"DB introuvable : {db_path}\nLancer d'abord build_rag_index_chron.py")

    query_vec = embed_query(question)

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row

    # Build WHERE clause for period/year filters
    where_parts = []
    params: list = []
    if period_filter:
        canonical = PERIODS.get(period_filter.lower())
        if canonical:
            where_parts.append("c.period = ?")
            params.append(canonical)
        else:
            where_parts.append("c.period LIKE ?")
            params.append(f"%{period_filter}%")
    if year_min:
        where_parts.append("c.date_year >= ?")
        params.append(year_min)
    if year_max:
        where_parts.append("c.date_year <= ?")
        params.append(year_max)

    where_sql = ("WHERE " + " AND ".join(where_parts)) if where_parts else ""

    rows = conn.execute(
        f"""
        select c.id, c.chunk_key, c.source_file, c.recipient, c.theme,
               c.text, c.word_count, c.date_iso, c.date_year, c.period, c.period_order,
               e.dim, e.vector
        from chunks c
        join embeddings e on e.chunk_id = c.id
        {where_sql}
        """,
        params,
    ).fetchall()
    conn.close()

    scored = []
    for row in rows:
        vec = unpack(row["vector"], row["dim"])
        score = cosine(query_vec, vec)
        scored.append({
            "id": row["chunk_key"],
            "recipient": row["recipient"],
            "theme": row["theme"],
            "text": row["text"],
            "word_count": row["word_count"],
            "date_iso": row["date_iso"],
            "date_year": row["date_year"],
            "period": row["period"],
            "period_order": row["period_order"],
            "score": round(score, 4),
        })

    scored.sort(key=lambda x: x["score"], reverse=True)
    return scored[:top]


def pretty_print(results: list[dict], question: str) -> None:
    print(f'\n🔍 Requête : "{question}"')
    print(f"   {len(results)} résultats\n")
    for i, r in enumerate(results, 1):
        print(f"{'─'*70}")
        print(f"[{i}] {r['date_iso']}  |  {r['period']}  |  score: {r['score']}")
        print(f"    À: {r['recipient'] or '—'}  |  thème: {r['theme']}")
        print(f"    {r['text'][:300]}{'…' if len(r['text']) > 300 else ''}")
    print(f"{'─'*70}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Requête RAG chronologique Napoléon")
    parser.add_argument("question", help="Question ou mots-clés")
    parser.add_argument("--db", default=str(DB_PATH))
    parser.add_argument("--top", type=int, default=6)
    parser.add_argument("--period", help="Filtrer par période (ex: Empire, Consulat, Italie)")
    parser.add_argument("--year-min", type=int)
    parser.add_argument("--year-max", type=int)
    parser.add_argument("--json", action="store_true", help="Sortie JSON brute")
    args = parser.parse_args()

    results = search(
        args.question,
        db_path=Path(args.db),
        top=args.top,
        period_filter=args.period,
        year_min=args.year_min,
        year_max=args.year_max,
    )

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        pretty_print(results, args.question)


if __name__ == "__main__":
    main()

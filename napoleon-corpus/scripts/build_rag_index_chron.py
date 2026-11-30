#!/usr/bin/env python3
"""
Construit un index RAG chronologique depuis chunks_chronological.jsonl.

Usage:
  python3 napoleon-corpus/scripts/build_rag_index_chron.py
  python3 napoleon-corpus/scripts/build_rag_index_chron.py --dry-run  # compte sans embedder
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sqlite3
import struct
import time
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
CHUNKS_FILE = ROOT_DIR / "napoleon-corpus" / "datasets" / "rag" / "chunks_chronological.jsonl"
DB_PATH = ROOT_DIR / "data" / "rag" / "napoleon_chron.sqlite"
EMBEDDING_MODEL = "text-embedding-3-small"
BATCH_SIZE = 96
MIN_WORDS = 40


def load_env():
    load_dotenv(ROOT_DIR / ".env")
    key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("EMBEDDING_API_KEY")
    base_url = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")
    if not key:
        raise RuntimeError("LLM_API_KEY introuvable dans .env")
    return key, base_url


def normalize(v: list[float]) -> list[float]:
    norm = math.sqrt(sum(x * x for x in v))
    return [x / norm for x in v] if norm else v


def pack(v: list[float]) -> bytes:
    return struct.pack(f"{len(v)}f", *v)


def embed_batch(texts: list[str], client) -> list[list[float]]:
    resp = client.embeddings.create(model=EMBEDDING_MODEL, input=texts)
    return [normalize(item.embedding) for item in resp.data]


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript("""
        drop table if exists embeddings;
        drop table if exists chunks;
        drop table if exists meta;

        create table meta (
            key   text primary key,
            value text not null
        );

        create table chunks (
            id           integer primary key autoincrement,
            chunk_key    text not null unique,
            source_file  text not null,
            section      text,
            recipient    text,
            theme        text,
            text         text not null,
            word_count   integer not null,
            date_raw     text,
            date_iso     text not null,
            date_year    integer not null,
            period       text not null,
            period_order integer not null
        );

        create index idx_period  on chunks(period_order);
        create index idx_year    on chunks(date_year);
        create index idx_date    on chunks(date_iso);

        create table embeddings (
            chunk_id integer primary key references chunks(id) on delete cascade,
            model    text not null,
            dim      integer not null,
            vector   blob not null
        );
    """)


def main(dry_run: bool = False) -> None:
    # Load chunks
    chunks = []
    with open(CHUNKS_FILE, encoding="utf-8") as f:
        for line in f:
            c = json.loads(line)
            if c.get("word_count", 0) >= MIN_WORDS:
                chunks.append(c)

    print(f"Chunks à indexer : {len(chunks)}")
    batches = math.ceil(len(chunks) / BATCH_SIZE)
    print(f"Batches embedding : {batches}  (modèle: {EMBEDDING_MODEL})")

    if dry_run:
        print("[dry-run] Aucun appel API, aucune écriture DB.")
        return

    api_key, base_url = load_env()
    from openai import OpenAI
    client = OpenAI(api_key=api_key, base_url=base_url)

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    init_db(conn)
    conn.execute("insert into meta values ('embedding_model', ?)", (EMBEDDING_MODEL,))
    conn.execute("insert into meta values ('source', 'chunks_chronological.jsonl')")
    conn.commit()

    inserted = 0
    for batch_i in range(batches):
        batch = chunks[batch_i * BATCH_SIZE : (batch_i + 1) * BATCH_SIZE]
        texts = [c["text"] for c in batch]

        vectors = embed_batch(texts, client)

        for c, vec in zip(batch, vectors):
            cursor = conn.execute(
                """insert into chunks
                   (chunk_key, source_file, section, recipient, theme,
                    text, word_count, date_raw, date_iso, date_year, period, period_order)
                   values (?,?,?,?,?,?,?,?,?,?,?,?)""",
                (
                    c["id"],
                    c.get("source_file", ""),
                    c.get("section", ""),
                    c.get("recipient", ""),
                    c.get("theme", ""),
                    c["text"],
                    c["word_count"],
                    c.get("date_raw", ""),
                    c["date_iso"],
                    c["date_year"],
                    c["period"],
                    c["period_order"],
                ),
            )
            chunk_id = cursor.lastrowid
            conn.execute(
                "insert into embeddings (chunk_id, model, dim, vector) values (?,?,?,?)",
                (chunk_id, EMBEDDING_MODEL, len(vec), pack(vec)),
            )
            inserted += 1

        conn.commit()
        pct = (batch_i + 1) / batches * 100
        print(f"  [{pct:5.1f}%] batch {batch_i+1}/{batches}  ({inserted} chunks)", end="\r")
        time.sleep(0.05)

    conn.close()
    size_mb = DB_PATH.stat().st_size / 1_048_576
    print(f"\n✓ Index créé : {DB_PATH}  ({size_mb:.1f} MB, {inserted} chunks)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true", help="Compte sans appeler l'API")
    args = parser.parse_args()
    main(dry_run=args.dry_run)

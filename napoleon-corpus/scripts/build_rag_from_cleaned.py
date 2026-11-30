"""
Construit l'index RAG depuis les cleaned_cpt.jsonl (texte corrigé par LLM).
Utilise uniquement les passages avec date_iso (sources pour SFT).

Usage:
  python3 napoleon-corpus/scripts/build_rag_from_cleaned.py
  python3 napoleon-corpus/scripts/build_rag_from_cleaned.py --dry-run
  python3 napoleon-corpus/scripts/build_rag_from_cleaned.py --memoirs
  python3 napoleon-corpus/scripts/build_rag_from_cleaned.py --memoirs --dry-run
"""

import argparse
import json
import os
import sqlite3
import time
from pathlib import Path

import numpy as np
from dotenv import load_dotenv

ROOT = Path(__file__).parent.parent.parent
BASE = ROOT / "napoleon-corpus" / "datasets"
OUTPUT_DB = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
MEMOIR_DB = ROOT / "data" / "rag" / "napoleon_memoirs.sqlite"

PERIODS = [
    (1769, 1792, 1, "Jeunesse"),
    (1793, 1795, 2, "Révolution & Toulon"),
    (1796, 1797, 3, "Première campagne d'Italie"),
    (1798, 1799, 4, "Campagne d'Égypte"),
    (1800, 1804, 5, "Consulat"),
    (1805, 1814, 6, "Empire"),
    (1815, 1821, 7, "Sainte-Hélène"),
]

EMBED_MODEL = "text-embedding-3-small"
BATCH_SIZE = 96


def get_period(year: int):
    for y1, y2, order, label in PERIODS:
        if y1 <= year <= y2:
            return label, order
    return "Inconnu", 99


def collect_cleaned_sources() -> list[Path]:
    """Retourne tous les cleaned_cpt.jsonl des sources avec dates (correspondance)."""
    sources = []
    # Shards correspondance
    for p in sorted((BASE / "llm_clean").glob("correspondance_*/cleaned_cpt.jsonl")):
        sources.append(p)
    # Batch correspondance
    p = BASE / "llm_clean" / "batch" / "cleaned_cpt.jsonl"
    if p.exists():
        sources.append(p)
    # Bulletins + campagnes (dossier llm_clean racine)
    p = BASE / "llm_clean" / "cleaned_cpt.jsonl"
    if p.exists():
        sources.append(p)
    # Lettres amour
    p = BASE / "llm_clean" / "lettres" / "cleaned_cpt.jsonl"
    if p.exists():
        sources.append(p)
    # Passages rescapés (date_conflict récupérés)
    p = BASE / "llm_clean" / "rescue" / "cleaned_cpt.jsonl"
    if p.exists():
        sources.append(p)
    return sources


def load_passages(sources: list[Path]) -> list[dict]:
    seen = set()
    passages = []
    for path in sources:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            pid = r.get("id", "")
            if pid in seen:
                continue
            seen.add(pid)
            date_iso = r.get("date_iso")
            if not date_iso or date_iso == "null":
                continue  # seulement les passages datés
            text = r.get("cleaned_text", "").strip()
            if len(text.split()) < 20:
                continue
            year = int(date_iso[:4])
            period, period_order = get_period(year)
            passages.append({
                "id": pid,
                "text": text,
                "date_iso": date_iso,
                "date_year": year,
                "period": period,
                "period_order": period_order,
                "source_type": r.get("source_type", ""),
                "source_kind": r.get("source_kind", ""),
                "title": r.get("title", ""),
            })
    return passages


def embed_batch(client, texts: list[str]) -> list[list[float]]:
    resp = client.embeddings.create(input=texts, model=EMBED_MODEL)
    return [e.embedding for e in resp.data]


def init_db(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS meta (
            key   text primary key,
            value text not null
        );
        CREATE TABLE IF NOT EXISTS chunks (
            id           integer primary key autoincrement,
            chunk_key    text not null unique,
            source_type  text,
            source_kind  text,
            title        text,
            text         text not null,
            date_iso     text not null,
            date_year    integer not null,
            period       text not null,
            period_order integer not null,
            -- 1 = date fiable (tous les passages retenus ici ont un date_iso) ;
            -- utilisé par napoleon_agent.py / embed_insert_missing.py (0 = date absente ou douteuse)
            date_reliable integer not null default 1
        );
        CREATE TABLE IF NOT EXISTS embeddings (
            chunk_id integer primary key references chunks(id) on delete cascade,
            model    text not null,
            dim      integer not null,
            vector   blob not null
        );
        CREATE INDEX IF NOT EXISTS idx_date_year    ON chunks(date_year);
        CREATE INDEX IF NOT EXISTS idx_period_order ON chunks(period_order);
    """)
    conn.commit()
    return conn


def load_memoir_passages() -> list[dict]:
    """Charge les passages mémoires (llm_clean_books) — sans filtre date."""
    source = BASE / "llm_clean_books" / "cleaned_cpt.jsonl"
    if not source.exists():
        raise FileNotFoundError(f"Source mémoires introuvable : {source}")
    seen = set()
    passages = []
    for line in source.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        pid = r.get("id", "")
        if pid in seen:
            continue
        seen.add(pid)
        text = r.get("cleaned_text", "").strip()
        if len(text.split()) < 20:
            continue
        passages.append({
            "id": pid,
            "text": text,
            "source_type": r.get("source_type", ""),
            "source_kind": r.get("source_kind", ""),
            "title": r.get("title", ""),
        })
    return passages


def init_memoir_db(db_path: Path) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS meta (
            key   text primary key,
            value text not null
        );
        CREATE TABLE IF NOT EXISTS chunks (
            id          integer primary key autoincrement,
            chunk_key   text not null unique,
            source_type text,
            source_kind text,
            title       text,
            text        text not null
        );
        CREATE TABLE IF NOT EXISTS embeddings (
            chunk_id integer primary key references chunks(id) on delete cascade,
            model    text not null,
            dim      integer not null,
            vector   blob not null
        );
    """)
    conn.commit()
    return conn


def cmd_memoirs(args):
    """Construit napoleon_memoirs.sqlite depuis llm_clean_books."""
    passages = load_memoir_passages()
    print(f"Passages mémoires : {len(passages)}")

    by_title = {}
    for p in passages:
        t = p["title"][:50]
        by_title[t] = by_title.get(t, 0) + 1
    for t, n in sorted(by_title.items(), key=lambda x: -x[1])[:10]:
        print(f"  {n:4d}  {t!r}")

    if args.dry_run:
        print("\n[dry-run] Rien écrit.")
        return

    load_dotenv(ROOT / ".env")
    key = os.getenv("OPEN_AI_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY")
    if not key:
        raise RuntimeError("Clé API introuvable dans .env")
    from openai import OpenAI
    client = OpenAI(api_key=key)

    output_db = Path(args.output) if args.output != str(OUTPUT_DB) else MEMOIR_DB
    conn = init_memoir_db(output_db)

    done_keys = {r[0] for r in conn.execute("SELECT chunk_key FROM chunks").fetchall()}
    to_index = [p for p in passages if p["id"] not in done_keys]
    print(f"\nDéjà indexés : {len(done_keys)} | À indexer : {len(to_index)}")

    if not to_index:
        print("Rien à faire.")
        return

    total = len(to_index)
    for i in range(0, total, BATCH_SIZE):
        batch = to_index[i:i + BATCH_SIZE]
        texts = [p["text"] for p in batch]
        vecs = embed_batch(client, texts)

        for p, vec in zip(batch, vecs):
            conn.execute(
                "INSERT INTO chunks (chunk_key, source_type, source_kind, title, text) VALUES (?,?,?,?,?)",
                (p["id"], p["source_type"], p["source_kind"], p["title"], p["text"])
            )
            chunk_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            vec_blob = np.array(vec, dtype=np.float32).tobytes()
            conn.execute(
                "INSERT INTO embeddings (chunk_id, model, dim, vector) VALUES (?,?,?,?)",
                (chunk_id, EMBED_MODEL, len(vec), vec_blob)
            )
        conn.commit()

        done = min(i + BATCH_SIZE, total)
        print(f"  {done}/{total} embeddings ({done/total*100:.1f}%)", end="\r")

    size_mb = output_db.stat().st_size / 1_048_576
    print(f"\n\n✓ Index mémoires : {output_db} ({size_mb:.1f} MB, {total} passages)")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--memoirs", action="store_true", help="Construire l'index mémoires Sainte-Hélène")
    parser.add_argument("--output", default=str(OUTPUT_DB))
    args = parser.parse_args()

    if args.memoirs:
        cmd_memoirs(args)
        return

    load_dotenv(ROOT / ".env")
    key = os.getenv("OPEN_AI_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("LLM_API_KEY")
    if not key:
        raise RuntimeError("Clé API introuvable dans .env")

    from openai import OpenAI
    client = OpenAI(api_key=key)

    # Collecter les passages
    sources = collect_cleaned_sources()
    print(f"Sources : {len(sources)} fichiers")
    passages = load_passages(sources)
    print(f"Passages avec date_iso : {len(passages)}")

    by_period = {}
    for p in passages:
        by_period[p["period"]] = by_period.get(p["period"], 0) + 1
    for period, count in sorted(by_period.items(), key=lambda x: x[1], reverse=True):
        print(f"  {period:<35} {count}")

    if args.dry_run:
        print("\n[dry-run] Rien écrit.")
        return

    output_db = Path(args.output)
    conn = init_db(output_db)

    # Récupérer les IDs déjà indexés
    done_keys = {r[0] for r in conn.execute("SELECT chunk_key FROM chunks").fetchall()}
    to_index = [p for p in passages if p["id"] not in done_keys]
    print(f"\nDéjà indexés : {len(done_keys)} | À indexer : {len(to_index)}")

    if not to_index:
        print("Rien à faire.")
        return

    # Embedder par batch
    total = len(to_index)
    for i in range(0, total, BATCH_SIZE):
        batch = to_index[i:i + BATCH_SIZE]
        texts = [p["text"] for p in batch]
        vecs = embed_batch(client, texts)

        for p, vec in zip(batch, vecs):
            conn.execute(
                "INSERT INTO chunks (chunk_key, source_type, source_kind, title, text, date_iso, date_year, period, period_order) "
                "VALUES (?,?,?,?,?,?,?,?,?)",
                (p["id"], p["source_type"], p["source_kind"], p["title"],
                 p["text"], p["date_iso"], p["date_year"], p["period"], p["period_order"])
            )
            chunk_id = conn.execute("SELECT last_insert_rowid()").fetchone()[0]
            vec_blob = np.array(vec, dtype=np.float32).tobytes()
            conn.execute(
                "INSERT INTO embeddings (chunk_id, model, dim, vector) VALUES (?,?,?,?)",
                (chunk_id, EMBED_MODEL, len(vec), vec_blob)
            )
        conn.commit()

        done = min(i + BATCH_SIZE, total)
        print(f"  {done}/{total} embeddings ({done/total*100:.1f}%)", end="\r")

    size_mb = output_db.stat().st_size / 1_048_576
    print(f"\n\n✓ Index RAG : {output_db} ({size_mb:.1f} MB, {total} passages)")


if __name__ == "__main__":
    main()

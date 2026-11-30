#!/usr/bin/env python3
"""
Build a chronologically sorted RAG dataset from the correspondance corpus.

Input:  napoleon-corpus/processed/passages/correspondance_*.json
Output: napoleon-corpus/datasets/rag/chunks_chronological.jsonl

Each chunk has:
  - id, text, word_count, recipient, source_file, section, theme
  - date_iso  : "YYYY-MM-DD" | "YYYY-MM" | "YYYY" (best effort)
  - date_year : int
  - period    : human-readable period name
  - period_order : int 1-7 for chronological sort
"""

import json
import re
import glob
import os
from collections import Counter

# ---------------------------------------------------------------------------
# Period mapping (year → period)
# ---------------------------------------------------------------------------
PERIODS = [
    (1769, 1792, 1, "Jeunesse"),
    (1793, 1795, 2, "Révolution & Toulon"),
    (1796, 1797, 3, "Première campagne d'Italie"),
    (1798, 1799, 4, "Campagne d'Égypte"),
    (1800, 1804, 5, "Consulat"),
    (1805, 1814, 6, "Empire"),
    (1815, 1821, 7, "Sainte-Hélène"),
]

def year_to_period(year):
    for start, end, order, name in PERIODS:
        if start <= year <= end:
            return order, name
    return None, None


# ---------------------------------------------------------------------------
# Date parser
# ---------------------------------------------------------------------------
MONTH_MAP = {
    "janvier": 1, "janvicr": 1,
    "février": 2, "fevrier": 2, "fèvrier": 2, "féurier": 2,
    "mars": 3,
    "avril": 4, "avrii": 4, "avni": 4,
    "mai": 5, "niai": 5, "tnai": 5, "rnai": 5,
    "juin": 6, "juiu": 6,
    "juillet": 7, "juiilet": 7, "juiliet": 7,
    "août": 8, "aout": 8, "aoùt": 8, "aoiit": 8,
    "septembre": 9,
    "octobre": 10,
    "novembre": 11,
    "décembre": 12, "decembre": 12,
}
MONTH_RE = re.compile(
    r"\b(" + "|".join(re.escape(k) for k in sorted(MONTH_MAP, key=len, reverse=True)) + r")\b",
    re.I,
)

# OCR character → digit (empty string = remove)
OCR = {
    "'": "1", "\u2019": "1", "`": "1",
    "t": "1", "T": "1",
    "h": "4", "H": "4",
    "/": "4", "\\": "4", "^": "4", "!": "4",
    "J": "9", "j": "9",
    "A": "4", "G": "6", "g": "6",
    "&": "4", "â": "4", "ä": "4",
    "o": "0", "O": "0", "S": "5",
    ",": "", "-": "", ".": "", "_": "", " ": "",
    "i": "1", "I": "1", "l": "1", "L": "1",
    "a": "2",
    "n": "",
}

PAREN_RE = re.compile(r"\(([^)]{3,50})\)")
DAY_RE = re.compile(r"\b(\d{1,2}|ier|1er|[aAiIlh][0-9oO]|[0-9][oO])\b")


def clean_digits(s):
    result = ""
    for c in s:
        result += OCR.get(c, c)
    return re.sub(r"[^\d]", "", result)


def find_year(digit_str):
    """Scan digit string for first valid Napoleon-era year."""
    # 4-digit year
    for i in range(len(digit_str) - 3):
        try:
            y = int(digit_str[i : i + 4])
            if 1769 <= y <= 1821:
                return y
        except Exception:
            pass
    # 3-digit partial year starting with 7 or 8 → prepend 1
    for i in range(len(digit_str) - 2):
        chunk = digit_str[i : i + 3]
        if chunk[0] in "78":
            try:
                y = int("1" + chunk)
                if 1769 <= y <= 1821:
                    return y
            except Exception:
                pass
    return None


def fix_day(raw):
    raw = raw.strip()
    if raw in ("ier", "1er"):
        return 1
    day_ocr = {"a": "2", "i": "1", "l": "1", "h": "4", "A": "2", "I": "1", "o": "0", "O": "0"}
    s = "".join(day_ocr.get(c, c) for c in raw)
    s = re.sub(r"[^\d]", "", s)
    try:
        d = int(s[:2])
        if 1 <= d <= 31:
            return d
    except Exception:
        pass
    return None


def parse_date(raw):
    """
    Parse a raw OCR date string.
    Returns (year, month, day) or None.
    """
    if not raw:
        return None

    m = MONTH_RE.search(raw)
    if not m:
        y = find_year(clean_digits(raw))
        return (y, None, None) if y else None

    month_num = MONTH_MAP[m.group(1).lower()]

    # Prefer year extracted from parenthesized section (Gregorian date)
    year = None
    pm = PAREN_RE.search(raw)
    if pm:
        year = find_year(clean_digits(pm.group(1)))
    if not year:
        year = find_year(clean_digits(raw))
    if not year:
        return None

    # Day: last plausible number token before the month
    day = None
    pre = raw[: m.start()]
    for dm in reversed(list(DAY_RE.finditer(pre))):
        d = fix_day(dm.group(1))
        if d:
            day = d
            break

    return (year, month_num, day)


def to_iso(r):
    if not r:
        return None
    y, m, d = r
    if m and d:
        return f"{y:04d}-{m:02d}-{d:02d}"
    if m:
        return f"{y:04d}-{m:02d}"
    return f"{y:04d}"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASSAGES_DIR = os.path.join(BASE, "processed", "passages")
OUT_FILE = os.path.join(BASE, "datasets", "rag", "chunks_chronological.jsonl")
MIN_WORDS = 40


def main():
    chunks = []
    stats = Counter()

    pattern = os.path.join(PASSAGES_DIR, "correspondance_*.json")
    files = sorted(glob.glob(pattern))
    print(f"Fichiers trouvés : {len(files)}")

    for fpath in files:
        fname = os.path.basename(fpath)
        data = json.load(open(fpath, encoding="utf-8"))
        passages = data if isinstance(data, list) else data.get("passages", [])

        for p in passages:
            # Min words filter
            if p.get("word_count", 0) < MIN_WORDS:
                stats["skip_short"] += 1
                continue

            raw_date = p.get("date", "")
            parsed = parse_date(raw_date)
            iso = to_iso(parsed)

            if not iso:
                stats["skip_no_date"] += 1
                continue

            year = parsed[0]
            period_order, period_name = year_to_period(year)

            chunk = {
                "id": f"{fname.replace('.json', '')}_{p['id']:06d}",
                "source_file": p.get("source_file", ""),
                "section": p.get("section", ""),
                "recipient": p.get("recipient", ""),
                "theme": p.get("theme", ""),
                "text": p.get("text", ""),
                "word_count": p.get("word_count", 0),
                "date_raw": raw_date,
                "date_iso": iso,
                "date_year": year,
                "period": period_name,
                "period_order": period_order,
            }
            chunks.append(chunk)
            stats["kept"] += 1

    # Sort chronologically
    chunks.sort(key=lambda c: (c["date_iso"], c["id"]))

    # Write output
    os.makedirs(os.path.dirname(OUT_FILE), exist_ok=True)
    with open(OUT_FILE, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(json.dumps(chunk, ensure_ascii=False) + "\n")

    print(f"\n=== Résultat ===")
    print(f"Chunks retenus   : {stats['kept']}")
    print(f"Skip (trop court): {stats['skip_short']}")
    print(f"Skip (pas de date): {stats['skip_no_date']}")
    print(f"Fichier écrit    : {OUT_FILE}")

    # Stats by period
    print(f"\n=== Par période ===")
    by_period = Counter()
    for c in chunks:
        by_period[f"{c['period_order']}. {c['period']}"] += 1
    for k in sorted(by_period):
        print(f"  {k:<35} : {by_period[k]:5d}")

    # Date coverage
    full = sum(1 for c in chunks if len(c["date_iso"]) == 10)
    ym = sum(1 for c in chunks if len(c["date_iso"]) == 7)
    y_only = sum(1 for c in chunks if len(c["date_iso"]) == 4)
    print(f"\n=== Précision des dates ===")
    print(f"  YYYY-MM-DD : {full}")
    print(f"  YYYY-MM    : {ym}")
    print(f"  YYYY       : {y_only}")


if __name__ == "__main__":
    main()

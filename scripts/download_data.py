"""Télécharge les données lourdes du corpus depuis la Release GitHub du dépôt, et les décompresse à leur place.

Les passages extraits, les textes nettoyés, les jeux de données et le manifeste du corpus (≈ 530 Mo une fois
décompressés) ne sont pas versionnés dans git : ils sont publiés comme fichiers de la Release « corpus-v1 ».

Usage :
    python scripts/download_data.py           # télécharge et décompresse ce qui manque
    python scripts/download_data.py --force   # retélécharge tout

Seule la bibliothèque standard est utilisée.
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import urllib.request
import zipfile
from pathlib import Path

RELEASE_URL = "https://github.com/hugo2028/napoleon-research-corpus/releases/download/corpus-v1"
ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "release"

# archive → (taille en octets, empreinte SHA-256, dossier ou fichier qu'elle contient)
FILES = {
    "corpus_processed.zip": (19_112_304, "e211be2e54ced71b477a5b3b9a26420064628a3bacf4fcc1a385aedaa80b0bfe",
                             "napoleon-corpus/processed"),
    "corpus_cleaned.zip": (18_987_944, "e2a7fd440509abfcb26e23094bc34046b7161fdda778d62882d412932d336252",
                           "napoleon-corpus/cleaned"),
    "corpus_datasets.zip": (67_375_602, "9c58aef5c45e099eea7732bc59d22b49613a0bcbb4373722df041da30e5e1a57",
                            "napoleon-corpus/datasets"),
    "corpus_manifest.zip": (1_466_431, "e975e048151cd45245c21c07eb168eb0ca2abdfb8e33e2ae8005b9f877b83e84",
                            "napoleon-corpus/metadata/manifest.jsonl"),
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--force", action="store_true", help="retélécharger même si les fichiers sont présents")
    args = parser.parse_args()
    CACHE.mkdir(parents=True, exist_ok=True)
    for nom, (taille, empreinte, cible) in FILES.items():
        archive = CACHE / nom
        if args.force or not archive.exists() or archive.stat().st_size != taille or sha256(archive) != empreinte:
            print(f"Téléchargement de {nom} ({taille / 1e6:.0f} Mo)…")
            urllib.request.urlretrieve(f"{RELEASE_URL}/{nom}", archive)
            if sha256(archive) != empreinte:
                print(f"Empreinte inattendue pour {nom} : fichier corrompu ou version différente.", file=sys.stderr)
                return 1
        if args.force or not (ROOT / cible).exists():
            with zipfile.ZipFile(archive) as z:
                z.extractall(ROOT)
            print(f"  → {cible}")
    print("Données en place.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

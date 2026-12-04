"""Téléchargement des portraits retenus dans le manifeste (docs/manifeste_portraits.md), accord du 4 décembre 2026.

Périmètre approuvé : UNE image par personne, domaine public ou CC0 seulement, en vignette (330 px de large, une taille
que Wikimedia sert déjà), après avoir écarté les icônes (SVG), les photographies et objets (verdict « à écarter ») et
les images en largeur (scènes de bataille plutôt que portraits). Ordre de préférence : un portrait d'époque (avant
1850), puis sans date, puis postérieur ; à verdict égal, le portrait Wikidata (P18), puis le plus ancien.

Sorties :
  - docs/portraits_selection.md : la liste retenue (et ce qui est écarté, et pourquoi), écrite AVANT tout téléchargement ;
  - web/public/portraits/<Qid>.jpg|png : les vignettes ;
  - graphe/donnees/portraits_telecharges.json : pour chaque vignette, le fichier Commons, l'auteur, la date, la licence
    et le lien, pour le crédit. Couche candidate : rien n'est branché dans l'application ni dans les bases.

Une requête par seconde au plus (API et images), User-Agent descriptif, pauses demandées par Wikimedia respectées.
Reprise : une vignette déjà présente n'est pas redemandée ; le journal est réécrit toutes les 25 images.

    python graphe/scripts/telecharger_portraits.py --liste     # la sélection seulement, sans rien télécharger
    python graphe/scripts/telecharger_portraits.py             # sélection puis téléchargement
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from appellations_wikipedia import RYTHME, UA, get  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "graphe" / "donnees" / "portraits.json"
SORTIE = ROOT / "web" / "public" / "portraits"
JOURNAL = ROOT / "graphe" / "donnees" / "portraits_telecharges.json"
SELECTION = ROOT / "docs" / "portraits_selection.md"
COMMONS = "https://commons.wikimedia.org/w/api.php"
LARGEUR = 330
RANG = {"d'époque": 0, "date inconnue": 1, "postérieure à 1850": 2}


def licence_libre(lic: str) -> bool:
    l = (lic or "").strip().lower()
    return l.startswith("public domain") or l.startswith("cc0") or l == "pd"


def raison_ecart(im: dict) -> str | None:
    if im.get("manquant"):
        return "fichier absent de Commons"
    if not licence_libre(im.get("licence")):
        return f"licence {im.get('licence') or '?'}"
    if (im.get("mime") or "") not in ("image/jpeg", "image/png"):
        return "icône ou format non photographique"
    if im.get("verdict") not in RANG:
        return im.get("verdict") or "verdict inconnu"
    w, h = im.get("largeur") or 0, im.get("hauteur") or 0
    if w < 120 or h < 150:
        return "trop petite"
    if w > h * 1.1:
        return "en largeur (scène, pas un portrait)"
    return None


def choisir(personne: dict):
    gardees, ecartees = [], []
    for im in personne.get("images") or []:
        r = raison_ecart(im)
        (ecartees if r else gardees).append((im, r))
    if not gardees:
        return None, ecartees
    gardees.sort(key=lambda x: (RANG[x[0]["verdict"]], "P18" not in (x[0].get("source") or ""),
                                x[0].get("annee") or 9999))
    return gardees[0][0], ecartees


def ecrire_selection(choix, sans):
    lignes = ["# Portraits : sélection avant téléchargement", "",
              "Produit par `graphe/scripts/telecharger_portraits.py` à partir de `docs/manifeste_portraits.md`. "
              "Une image par personne ; domaine public ou CC0 ; vignette de 330 px ; icônes, photographies, objets et "
              "images en largeur écartés.", "",
              f"**{len(choix)} portraits retenus**, {len(sans)} personnes sans image retenue.", "",
              "| Personne | Fichier | Date | Auteur | Verdict |", "|---|---|---|---|---|"]
    for qid, p, im in choix:
        url = "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(im["fichier"].replace(" ", "_"))
        lignes.append(f"| {p['nom']} ({qid}) | [{im['fichier'][:60]}]({url}) | {im.get('annee') or ''} | "
                      f"{(im.get('auteur') or '')[:40]} | {im['verdict']} |")
    lignes += ["", "## Sans image retenue", "", "| Personne | Raisons |", "|---|---|"]
    for qid, p, ecartees in sans:
        raisons = "; ".join(sorted({r for _, r in ecartees})) or "aucune image dans le manifeste"
        lignes.append(f"| {p['nom']} ({qid}) | {raisons} |")
    SELECTION.write_text("\n".join(lignes) + "\n", encoding="utf-8")


def telecharger(url: str, dest: Path):
    """Une image, au rythme des requêtes de l'API (pause partagée), en respectant les refus « trop de requêtes »."""
    for essai in range(6):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                dest.write_bytes(r.read())
            time.sleep(max(1.0, RYTHME["pause"]))
            return True
        except urllib.error.HTTPError as e:
            if e.code == 429:
                RYTHME["pause"] = min(10.0, RYTHME["pause"] * 2)
                attente = int(e.headers.get("Retry-After") or 0) or 60 * (essai + 1)
                print(f"  Wikimedia : trop de requêtes, pause de {attente} s", flush=True)
                time.sleep(attente)
            elif e.code in (500, 502, 503, 504):
                time.sleep(30 * (essai + 1))
            else:
                print(f"  refus HTTP {e.code} : {url}", flush=True)
                return False
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(20 * (essai + 1))
    return False


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--liste", action="store_true", help="écrire la sélection sans rien télécharger")
    args = ap.parse_args()
    personnes = json.loads(SOURCE.read_text(encoding="utf-8"))["personnes"]
    choix, sans = [], []
    for qid, p in personnes.items():
        im, ecartees = choisir(p)
        if im:
            choix.append((qid, p, im))
        else:
            sans.append((qid, p, ecartees))
    choix.sort(key=lambda x: x[1]["nom"])
    sans.sort(key=lambda x: x[1]["nom"])
    ecrire_selection(choix, sans)
    print(f"Sélection : {len(choix)} portraits, {len(sans)} personnes sans image retenue -> {SELECTION}", flush=True)
    if args.liste:
        return
    SORTIE.mkdir(parents=True, exist_ok=True)
    journal = json.loads(JOURNAL.read_text(encoding="utf-8")) if JOURNAL.exists() else {}
    faits = 0
    for n, (qid, p, im) in enumerate(choix, 1):
        ext = ".png" if im["mime"] == "image/png" else ".jpg"
        dest = SORTIE / f"{qid}{ext}"
        if dest.exists() and qid in journal:
            continue
        titre = "File:" + im["fichier"]
        d = get(COMMONS, {"action": "query", "titles": titre, "prop": "imageinfo", "iiprop": "url",
                          "iiurlwidth": LARGEUR, "format": "json"})
        page = next(iter((d.get("query") or {}).get("pages", {}).values()), {})
        info = (page.get("imageinfo") or [{}])[0]
        url = info.get("thumburl") or info.get("url")
        if not url or not telecharger(url, dest):
            print(f"  [{n}/{len(choix)}] {p['nom']} : échec", flush=True)
            continue
        journal[qid] = {"nom": p["nom"], "fichier_local": f"portraits/{dest.name}", "commons": im["fichier"],
                        "page_commons": info.get("descriptionurl"), "auteur": im.get("auteur"),
                        "date": im.get("annee"), "licence": im.get("licence"), "verdict": im["verdict"]}
        faits += 1
        if faits % 25 == 0:
            JOURNAL.write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
            print(f"  [{n}/{len(choix)}] {faits} vignettes téléchargées", flush=True)
    JOURNAL.write_text(json.dumps(journal, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Terminé : {len(journal)} vignettes dans {SORTIE}, crédits dans {JOURNAL}", flush=True)


if __name__ == "__main__":
    main()

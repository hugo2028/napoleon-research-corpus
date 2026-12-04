"""Manifeste des portraits des personnes du graphe et des destinataires : RIEN N'EST TÉLÉCHARGÉ.

Pour chaque personne (identifiant Wikidata) de graphe/donnees/appellations_wikipedia.json :
  - l'image principale de sa page Wikipédia en français (celle qu'affiche l'article : API pageimages) ;
  - le portrait de Wikidata (P18), s'il diffère ;
  - pour chaque fichier, sur Wikimedia Commons : licence, auteur, date de l'œuvre, dimensions et poids.
Une image est « d'époque » si sa date (ou celle de l'œuvre) est antérieure à 1850 ; une photographie ou une image
récente est signalée (statue moderne, timbre, photo de tombe) : à écarter du décor.

Écrit graphe/donnees/portraits.json et docs/manifeste_portraits.md (à relire avant tout téléchargement).

    python graphe/scripts/portraits.py
"""
import json
import re
import sys
import time
import urllib.parse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from appellations_wikipedia import get, nettoyer  # noqa: E402  (une requête par seconde, reprises)

ROOT = Path(__file__).resolve().parents[2]
DONNEES = ROOT / "graphe" / "donnees"
OUT = DONNEES / "portraits.json"
MANIFESTE = ROOT / "docs" / "manifeste_portraits.md"
WP = "https://fr.wikipedia.org/w/api.php"
WD = "https://www.wikidata.org/w/api.php"
COMMONS = "https://commons.wikimedia.org/w/api.php"
ANNEE_EPOQUE = 1850
TRANCHE = 200          # personnes par écriture de portraits.json (reprise)


def annee(s):
    m = re.search(r"\b(1[5-9]\d\d|20\d\d)\b", s or "")
    return int(m.group(1)) if m else None


def main():
    A = json.loads((DONNEES / "appellations_wikipedia.json").read_text(encoding="utf-8"))["personnes"]
    ancien = json.loads(OUT.read_text(encoding="utf-8"))["personnes"] if OUT.exists() else {}
    reste = [q for q in A if q not in ancien]
    res = dict(ancien)
    if ancien:
        print(f"  reprise : {len(ancien)} personnes déjà faites, {len(reste)} à faire", flush=True)
    # Par tranches de 200 personnes, écrites à chaque fois : un arrêt ne fait perdre que la tranche en cours
    for t in range(0, len(reste), TRANCHE):
        tranche(A, reste[t:t + TRANCHE], res)
        ecrire(res)
        print(f"  personnes {len(ancien) + min(t + TRANCHE, len(reste))}/{len(A)}", flush=True)
    ecrire(res)
    manifeste(res)


def ecrire(res):
    tmp = OUT.with_suffix(".tmp")
    tmp.write_text(json.dumps({"source": "Wikipédia (pageimages), Wikidata (P18), Wikimedia Commons (imageinfo), lu le "
                                         + time.strftime("%Y-%m-%d"),
                               "statut": "manifeste : rien n'est téléchargé", "personnes": res},
                              ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(OUT)


def tranche(A, qids, res):
    # 1. Image principale de la page Wikipédia (par lots de 50 titres) et P18 de Wikidata (par lots de 50)
    # page française, sinon page anglaise, allemande ou italienne (champ « langue » d'appellations_wikipedia.json)
    image_wp = {}
    par_langue = {}
    for q in qids:
        if A[q].get("page"):
            par_langue.setdefault(A[q].get("langue", "fr"), {})[q] = A[q]["page"]
    for langue, pages in par_langue.items():
        api = WP if langue == "fr" else f"https://{langue}.wikipedia.org/w/api.php"
        titres = list(pages.values())
        for i in range(0, len(titres), 50):
            r = get(api, {"action": "query", "prop": "pageimages", "piprop": "name", "redirects": 1, "format": "json",
                          "titles": "|".join(titres[i:i + 50])})
            norm = {x["from"]: x["to"] for x in r.get("query", {}).get("normalized", [])
                    + r.get("query", {}).get("redirects", [])}
            par_titre = {p["title"]: p.get("pageimage") for p in r.get("query", {}).get("pages", {}).values()}
            for q, t in pages.items():
                t2 = norm.get(t, t)
                t2 = norm.get(t2, t2)
                if t2 in par_titre:
                    image_wp[q] = par_titre[t2]
    p18 = {}
    for i in range(0, len(qids), 50):
        r = get(WD, {"action": "wbgetentities", "ids": "|".join(qids[i:i + 50]), "props": "claims", "format": "json"})
        for q, e in r.get("entities", {}).items():
            vals = [c["mainsnak"].get("datavalue", {}).get("value") for c in e.get("claims", {}).get("P18", [])]
            p18[q] = [v for v in vals if v]
    # 2. Commons : licence, auteur, date, taille de chaque fichier
    fichiers = sorted({f for f in image_wp.values() if f} | {f for v in p18.values() for f in v})
    info = {}
    for i in range(0, len(fichiers), 40):
        lot = ["File:" + f.replace("_", " ") for f in fichiers[i:i + 40]]
        r = get(COMMONS, {"action": "query", "prop": "imageinfo", "iiprop": "size|extmetadata|mime", "format": "json",
                          "titles": "|".join(lot)})
        norm = {x["to"]: x["from"] for x in r.get("query", {}).get("normalized", [])}
        for p in r.get("query", {}).get("pages", {}).values():
            ii = (p.get("imageinfo") or [{}])[0]
            m = ii.get("extmetadata") or {}
            v = lambda k: nettoyer(re.sub(r"<[^>]+>", "", (m.get(k) or {}).get("value", "")))[:160]   # noqa: E731
            nom = norm.get(p["title"], p["title"]).split(":", 1)[1]
            date = v("DateTimeOriginal")
            info[nom.replace("_", " ")] = {
                "licence": v("LicenseShortName"), "auteur": v("Artist"), "date": date,
                "annee": annee(date), "largeur": ii.get("width"), "hauteur": ii.get("height"),
                "octets": ii.get("size"), "mime": ii.get("mime"), "description": v("ImageDescription")[:160],
                "manquant": "missing" in p}
    for q in qids:
        imgs = []
        for f, src in [(image_wp.get(q), "wikipedia")] + [(f, "wikidata P18") for f in p18.get(q, [])]:
            if not f:
                continue
            f = f.replace("_", " ")
            if any(x["fichier"] == f for x in imgs):
                next(x for x in imgs if x["fichier"] == f)["source"] += " + " + src
                continue
            i_ = info.get(f, {})
            epoque = i_.get("annee") is not None and i_["annee"] < ANNEE_EPOQUE
            photo = (i_.get("mime") == "image/jpeg" and bool(re.search(r"photo|tombe|grave|statue|monument|timbre|"
                                                                        r"stamp|plaque|buste moderne",
                                                                        (f + " " + i_.get("description", "")).lower())))
            imgs.append({"fichier": f, "source": src, **i_,
                         "verdict": "d'époque" if epoque and not photo else
                                    "à écarter (photographie ou objet)" if photo else
                                    "date inconnue" if i_.get("annee") is None else "postérieure à 1850"})
        res[q] = {"nom": A[q].get("nom"), "page": A[q].get("page"), "images": imgs}


def manifeste(res):
    lignes = ["# Portraits : manifeste avant téléchargement", "",
              "Pour chaque personne : l'image principale de sa page Wikipédia et le portrait Wikidata (P18), avec la "
              "licence, l'auteur, la date et le poids indiqués par Wikimedia Commons. **Rien n'est téléchargé** ; "
              "« d'époque » = œuvre datée d'avant 1850. Produit par `graphe/scripts/portraits.py`.", ""]
    tout = [(p, i) for p in res.values() for i in p["images"]]
    from collections import Counter
    c = Counter(i["verdict"] for _, i in tout)
    lic = Counter((i.get("licence") or "?") for _, i in tout)
    lignes += [f"{len(res)} personnes ; {sum(1 for p in res.values() if p['images'])} avec au moins une image ; "
               f"{len(tout)} fichiers : " + ", ".join(f"{k} {n}" for k, n in c.most_common()) + ".", "",
               "Licences : " + ", ".join(f"{k} {n}" for k, n in lic.most_common(8)) + ".", "",
               "| Personne | Fichier | Source | Date | Auteur | Licence | Taille | Verdict |",
               "|---|---|---|---|---|---|---|---|"]
    for p in sorted(res.values(), key=lambda p: p.get("nom") or ""):
        for i in p["images"]:
            url = "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(i["fichier"].replace(" ", "_"))
            taille = f"{i.get('largeur')}×{i.get('hauteur')}, {round((i.get('octets') or 0) / 1e6, 1)} Mo"
            lignes.append(f"| {p.get('nom')} | [{i['fichier'][:60]}]({url}) | {i['source']} | {i.get('date', '')[:30]} | "
                          f"{(i.get('auteur') or '')[:40]} | {i.get('licence', '')} | {taille} | {i['verdict']} |")
    MANIFESTE.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(lignes[4])


if __name__ == "__main__":
    main()

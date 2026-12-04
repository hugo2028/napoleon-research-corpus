"""Titres, surnoms et appellations des personnes du graphe, d'après Wikipédia en français (encadré et introduction).

Wikidata ne donne souvent qu'un titre générique (« duc ») et quelques alias : une lettre « au duc de Rivoli » ou
« au prince d'Essling » n'est alors pas reliée à Masséna. Pour chaque personne de graphe/donnees/wikidata_lecteur.json
qui a un identifiant Wikidata, on lit la section d'introduction de sa page Wikipédia :
  - l'encadré : nom de naissance, surnom, titres et distinctions, grade, fonctions (avec leurs dates de début et fin) ;
  - la première phrase : le nom en gras et les titres liés (duc, prince, comte, baron, roi…).
Pour chaque titre nobiliaire, la page du titre (« Duc de Rivoli ») donne en général la liste des titulaires avec
leurs années : on y cherche la ligne qui nomme la personne, pour dater le titre (un titre passe parfois au fils).

Écrit graphe/donnees/appellations_wikipedia.json : une couche CANDIDATE, à relire, que rien n'utilise encore.
Rien n'est téléchargé à part le texte des pages (API de Wikipédia, une requête par seconde).

    python graphe/scripts/appellations_wikipedia.py [--limite N]
"""
import argparse
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DONNEES = ROOT / "graphe" / "donnees"
LECTEUR = DONNEES / "wikidata_lecteur.json"
OUT = DONNEES / "appellations_wikipedia.json"
UA = {"User-Agent": "NapoleonArchivesResearch/0.1 (non-commercial research; python-urllib)"}
WD = "https://www.wikidata.org/w/api.php"
WP = "https://fr.wikipedia.org/w/api.php"
TITRE_NOBILIAIRE = re.compile(r"^(grand-duc|grande-duchesse|archiduc|archiduchesse|duc|duchesse|prince|princesse|"
                              r"comte|comtesse|baron|baronne|marquis|marquise|vicomte|vicomtesse|roi|reine|"
                              r"vice-roi|empereur|impératrice)\b", re.I)


RYTHME = {"pause": 1.0, "suite": 0}


def get(url, params, pause=1.0):
    """Une requête par seconde. Sur « trop de requêtes » (429), on attend ce que demande Wikimedia (sinon une minute
    de plus à chaque refus) et l'on ralentit toutes les requêtes suivantes (pause doublée, jusqu'à 10 s), puis l'on
    revient peu à peu au rythme de départ après 50 réponses normales. Sur erreur réseau, attente croissante."""
    for essai in range(6):
        try:
            req = urllib.request.Request(url + "?" + urllib.parse.urlencode(params), headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                d = json.load(r)
            RYTHME["suite"] += 1
            if RYTHME["suite"] >= 50 and RYTHME["pause"] > pause:
                RYTHME["pause"], RYTHME["suite"] = max(pause, RYTHME["pause"] / 2), 0
            time.sleep(max(pause, RYTHME["pause"]))
            return d
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504):
                raise
            if e.code == 429:
                RYTHME["pause"], RYTHME["suite"] = min(10.0, RYTHME["pause"] * 2), 0
                attente = int(e.headers.get("Retry-After") or 0) or 60 * (essai + 1)
                print(f"  Wikimedia : trop de requêtes, pause de {attente} s (puis une requête toutes les "
                      f"{RYTHME['pause']:.1f} s)", flush=True)
                time.sleep(attente)
            else:
                time.sleep(30 * (essai + 1))
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            time.sleep(30 * (essai + 1))
    raise RuntimeError(f"échec répété : {url} {params}")


LANGUES_REPLI = ("en", "de", "it")   # sans page en français : introduction et image de la page dans l'une d'elles


GENERIQUE = re.compile(r"^\W*(comte|baron|chevalier|duc|prince|marquis)s?( et)?( de l['’]empire| d['’]empire)?\W*$", re.I)


def est_appellation(t):
    """Un titre qui nomme quelqu'un : « duc de Rivoli », « roi de Naples » ; pas « empereur », « baron »,
    « comte de l'Empire » (grades de la noblesse portés par des centaines de personnes)."""
    texte = nettoyer(t["titre"])
    return bool(TITRE_NOBILIAIRE.match(texte) and re.search(r"\b(de|d['’]|du|des)\b", texte, re.I)
                and not GENERIQUE.match(texte))


def nettoyer(s):
    """Wikicode → texte : liens, modèles simples, balises, références."""
    s = re.sub(r"<ref[^>]*/>|<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"\{\{(?:1er|1re)\}\}", "1er", s)
    s = re.sub(r"\{\{date[^|}]*\|([^}]*)\}\}", lambda m: m.group(1).replace("|", " "), s)
    s = re.sub(r"\{\{(?:lang|langue)\|[^|}]*\|([^}]*)\}\}", r"\1", s)
    s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"<br\s*/?>", " ; ", s)
    s = re.sub(r"<[^>]+>|'''?", "", s)
    return re.sub(r"\s+", " ", s).strip(" ;,")


def liens(s):
    """Les liens [[cible|texte]] d'un morceau de wikicode : (cible, texte)."""
    return [(m.group(1).strip(), (m.group(2) or m.group(1)).strip())
            for m in re.finditer(r"\[\[([^|\]#]+)(?:#[^|\]]*)?(?:\|([^\]]*))?\]\]", s)]


def encadre(wt):
    """Les champs de l'encadré (première accolade {{Infobox …}}), en wikicode brut."""
    i = wt.find("{{Infobox")
    if i < 0:
        return {}
    prof, j = 0, i
    while j < len(wt):
        if wt.startswith("{{", j):
            prof, j = prof + 1, j + 2
        elif wt.startswith("}}", j):
            prof, j = prof - 1, j + 2
            if prof == 0:
                break
        else:
            j += 1
    corps, champs, prof, cour = wt[i + 2:j - 2], {}, 0, ""
    for c in re.split(r"(\{\{|\}\}|\[\[|\]\]|\|)", corps):     # découpe aux « | » de premier niveau seulement
        if c in ("{{", "[["):
            prof += 1
        elif c in ("}}", "]]"):
            prof -= 1
        if c == "|" and prof == 0:
            if "=" in cour:
                k, v = cour.split("=", 1)
                champs[k.strip().lower()] = v.strip()
            cour = ""
        else:
            cour += c
    if "=" in cour:
        k, v = cour.split("=", 1)
        champs[k.strip().lower()] = v.strip()
    return champs


def premiere_phrase(wt):
    """Le paragraphe d'introduction : à partir du premier gras ''' hors encadré."""
    sans = re.sub(r"\{\{Infobox.*?\n\}\}", "", wt, count=1, flags=re.S)
    i = sans.find("'''")
    return sans[i:i + 1500] if i >= 0 else ""


def annees_du_titulaire(page, nom_famille):
    """Dans la page d'un titre, la ligne qui nomme la personne et ses années (« 1808-1817 : André Masséna »)."""
    if not page:
        return None
    for ligne in page.splitlines():
        if re.search(r"vignette\||thumb\||blason|logo|légende|^\s*\|\s*\w+\s*=", ligne, re.I):
            continue                                            # légende d'image ou champ d'encadré : pas une date
        if nom_famille and nom_famille.lower() in ligne.lower():
            a = re.findall(r"\b(1[78]\d\d)\b", ligne)
            if a:
                return {"ligne": nettoyer(ligne)[:200], "annees": sorted(set(a))}
    return None


def ecrire(res, cache_titres):
    OUT.write_text(json.dumps({"source": "Wikipédia en français (section d'introduction), "
                                         "lue le " + time.strftime("%Y-%m-%d"),
                               "statut": "candidat, à relire : rien n'utilise encore ce fichier",
                               "personnes": res, "pages_titres": cache_titres},
                              ensure_ascii=False, indent=1), encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limite", type=int, default=0)
    a = ap.parse_args()
    lecteur = json.loads(LECTEUR.read_text(encoding="utf-8"))
    personnes = {}
    for cle, cands in lecteur.items():
        for c in cands or []:
            if c.get("type") == "personne" and c.get("qid"):
                personnes.setdefault(c["qid"], c)
    # Les personnes du registre du graphe (citées dans les lettres), homonymes compris
    reg = DONNEES / "registre.json"
    if reg.exists():
        for e in json.loads(reg.read_text(encoding="utf-8"))["entites"].values():
            for p in [e] + (e.get("homonymes") or []):
                if p.get("type", e.get("type")) == "personne" and p.get("qid") and p["qid"] not in personnes:
                    personnes[p["qid"]] = {"qid": p["qid"], "nom": p.get("nom") or "", "alias": p.get("alias", [])}
    # Les destinataires des lettres rattachés à Wikidata (graphe/scripts/destinataires.py), homonymes compris
    dest = DONNEES / "destinataires.json"
    if dest.exists():
        for v in json.loads(dest.read_text(encoding="utf-8"))["formes"].values():
            for p in [v.get("personne")] + (v.get("homonymes") or []):
                if p and p.get("qid") and p["qid"] not in personnes:
                    personnes[p["qid"]] = {"qid": p["qid"], "nom": p.get("nom") or "", "alias": []}
    qids = list(personnes)[: a.limite or None]
    print(f"{len(qids)} personnes avec un identifiant Wikidata")

    # 1. Les titres des pages Wikipédia, par paquets de 50
    pages, repli = {}, {}
    for k in range(0, len(qids), 50):
        r = get(WD, {"action": "wbgetentities", "ids": "|".join(qids[k:k + 50]), "props": "sitelinks",
                     "sitefilter": "|".join(f"{l}wiki" for l in ("fr",) + LANGUES_REPLI), "format": "json"})
        for q, e in r.get("entities", {}).items():
            sl = e.get("sitelinks", {})
            t = sl.get("frwiki", {}).get("title")
            if t:
                pages[q] = t
            else:
                autre = next(((l, sl[f"{l}wiki"]["title"]) for l in LANGUES_REPLI if f"{l}wiki" in sl), None)
                if autre:
                    repli[q] = autre

    ancien = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res, titres_a_dater = {}, {}
    for n, q in enumerate(qids, 1):
        p = personnes[q]
        a = ancien.get("personnes", {}).get(q)
        if a and (a.get("page"), a.get("langue", "fr" if a.get("page") else None)) in \
                ((pages.get(q), "fr"), (repli.get(q, (None, None))[1], repli.get(q, (None, None))[0])):
            res[q] = a                                         # reprise : déjà lu (même page, même langue)
        elif q in repli:
            # Pas de page en français : l'introduction de la page anglaise, allemande ou italienne, telle quelle ;
            # titres et fonctions datés ne sont lus que dans l'encadré français, dont on connaît le modèle
            langue, titre = repli[q]
            w = get(f"https://{langue}.wikipedia.org/w/api.php",
                    {"action": "query", "prop": "extracts", "exintro": 1, "explaintext": 1, "redirects": 1,
                     "titles": titre, "format": "json"})
            texte = next(iter(w.get("query", {}).get("pages", {}).values()), {}).get("extract", "")
            res[q] = {"nom": p["nom"], "page": titre, "langue": langue, "noms_en_gras": [], "titres": [],
                      "fonctions": [], "introduction": nettoyer(texte)[:500], "alias_wikidata": p.get("alias", [])}
        elif q not in pages:
            res[q] = {"nom": p["nom"], "page": None}
        else:
            w = get(WP, {"action": "parse", "prop": "wikitext", "section": 0, "format": "json",
                         "redirects": 1, "page": pages[q]})
            wt = w.get("parse", {}).get("wikitext", {}).get("*", "")
            ib = encadre(wt)
            intro = premiere_phrase(wt)
            fonctions = []
            for k_, v in ib.items():
                m = re.fullmatch(r"fonction ?(\d*)", k_)
                if m and v:
                    i = m.group(1)
                    # selon le modèle d'encadré : « début fonction1 » / « fin fonction1 », ou
                    # « à partir du fonction1 » / « jusqu'au fonction1 »
                    bornes = {kk: nettoyer(vv) for kk, vv in ib.items() if re.fullmatch(rf".+fonction ?{i}", kk)}
                    fonctions.append({"fonction": nettoyer(v),
                                      "debut": next((vv for kk, vv in bornes.items()
                                                     if kk.startswith(("début", "à partir", "depuis"))), ""),
                                      "fin": next((vv for kk, vv in bornes.items()
                                                   if kk.startswith(("fin", "jusqu"))), "")})
            titres = []
            for champ in ("titre", "titres", "distinctions", "distinction", "titre de noblesse"):
                for cible, texte in liens(ib.get(champ, "")):
                    if TITRE_NOBILIAIRE.match(texte) or TITRE_NOBILIAIRE.match(cible):
                        titres.append({"titre": texte, "page": cible})
            phrase = intro.split("\n")[0]
            for cible, texte in liens(phrase[:900]):
                if (TITRE_NOBILIAIRE.match(texte) or TITRE_NOBILIAIRE.match(cible)) \
                        and cible not in {t["page"] for t in titres}:
                    titres.append({"titre": texte, "page": cible, "dans": "introduction"})
            gras = [nettoyer(g) for g in re.findall(r"'''(.+?)'''", phrase)]
            res[q] = {
                "nom": p["nom"], "page": pages[q], "langue": "fr",
                "noms_en_gras": [g for g in gras if g],
                "nom_de_naissance": nettoyer(ib.get("nom de naissance", "")) or None,
                "surnom": nettoyer(ib.get("surnom", "")) or None,
                "grade": nettoyer(ib.get("grade", "")) or None,
                "titres": titres,
                "fonctions": fonctions,
                "distinctions": nettoyer(ib.get("distinctions", ""))[:400] or None,
                "introduction": nettoyer(phrase)[:500],
                "alias_wikidata": p.get("alias", []),
            }
        if res[q].get("titres"):
            vus = set()
            res[q]["titres"] = [t for t in res[q]["titres"] if est_appellation(t)
                                and not (nettoyer(t["titre"]).lower() in vus or vus.add(nettoyer(t["titre"]).lower()))]
        for t in res[q].get("titres", []):
            titres_a_dater.setdefault(t["page"], []).append(q)
        if n % 10 == 0:
            print(f"  {n}/{len(qids)}", flush=True)
            ecrire(res, ancien.get("pages_titres", {}))           # reprise possible si le réseau coupe

    # 2. Dater les titres : la page de chaque titre, la ligne qui nomme le titulaire
    cache_titres = ancien.get("pages_titres", {})
    for page, qs in titres_a_dater.items():
        if page not in cache_titres:
            w = get(WP, {"action": "parse", "prop": "wikitext", "format": "json", "redirects": 1, "page": page})
            cache_titres[page] = w.get("parse", {}).get("wikitext", {}).get("*", "")[:60000] if "parse" in w else ""
        for q in qs:
            nom = res[q]["nom"].split()[-1] if res[q]["nom"] else ""
            for t in res[q]["titres"]:
                if t["page"] == page:
                    t["titulaire"] = annees_du_titulaire(cache_titres[page], nom)
        ecrire(res, cache_titres)
    ecrire(res, cache_titres)
    lus = [r for r in res.values() if r.get("page")]
    print(f"{len(lus)} pages lues ; {sum(1 for r in lus if r.get('titres'))} avec au moins un titre ; "
          f"{sum(len(r.get('titres', [])) for r in lus)} titres, "
          f"{sum(1 for r in lus for t in r.get('titres', []) if t.get('titulaire'))} datés ; "
          f"{sum(1 for r in lus if r.get('surnom'))} surnoms → {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()

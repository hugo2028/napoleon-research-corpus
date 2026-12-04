"""Niveau A du protocole (graphe/PROTOCOLE.md, § 5.3) : la lecture simple, en un seul appel, sans outils.

Le script donne d'avance au modèle les candidats du registre trouvés dans le texte, avec leur fiche courte (notice,
dates, coordonnées, homonymes, titres valides à la date) ; le modèle choisit, relève les liens avec leur citation,
et signale les documents difficiles (pour le lecteur outillé, niveau B). Les mêmes contrôles que le niveau B
s'appliquent (`lecteur.verifier` : identifiants, citations retrouvées, dates, géographie) ; une erreur n'est pas
renvoyée au modèle (un seul appel) : le document est marqué difficile.

Un seul appel par document : compatible avec l'API Batch (moitié prix) pour le corpus entier.

    python graphe/scripts/lecture_simple.py --echantillon mise_au_point --plafond 0.20 --oui
    python graphe/scripts/lecture_simple.py --comparer lectures_mise_au_point_v5_41.jsonl   # accord avec le niveau B
Sortie : graphe/donnees/lectures_simple_<échantillon>_<modèle>.jsonl ; manifeste dans graphe/runs/.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Lock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from lecteur import GRAPHE_DIR, REGISTRE, Base, coherence, plier, verifier  # noqa: E402

CONSIGNE = GRAPHE_DIR / "prompts" / "lecture_simple_v1.txt"
PRIX = {"gpt-4.1-mini": (0.40, 1.60), "gpt-4.1": (2.00, 8.00), "gpt-4.1-nano": (0.10, 0.40),
        "gpt-6-luna": (0.10, 0.50), "gpt-6.1-terra": (1.00, 5.00)}


def fiche(base: Base, k: str) -> dict:
    e = base.ent[k]
    f = {"id": k, "nom": e.get("nom"), "type": e.get("type")}
    if e.get("notice"):
        f["notice"] = e["notice"][:90]
    for c in ("naissance", "mort"):
        if e.get(c):
            f[c] = e[c]
    if e.get("lat") is not None:
        f["coord"] = [round(e["lat"], 1), round(e["lon"], 1)]
    return f


V2 = GRAPHE_DIR.parent / "data" / "v2" / "documents_struct.jsonl"


def pieces_v2(debut: str, fin: str, corrige: str | None = None) -> dict:
    """Pièces entières de la v2 (Correspondance) datées entre debut et fin : texte brut de l'OCR, ou, avec corrige,
    le texte corrigé (data/v2/essais/<corrige>_applique.json : destinataire, texte, signature ; les notes de
    l'éditeur et la provenance, mises à part par la correction, ne sont pas lues)."""
    cor = json.loads((GRAPHE_DIR.parent / "data" / "v2" / "essais" / f"{corrige}_applique.json")
                     .read_text(encoding="utf-8")) if corrige else {}
    out = {}
    for l in V2.open(encoding="utf-8"):
        o = json.loads(l)
        if debut <= (o.get("date") or "")[:10] <= fin:
            texte = "\n".join(x for x in (o.get("destinataire"), o.get("ligne_date"), o.get("corps"), o.get("signature"))
                              if isinstance(x, str) and x.strip())
            if corrige and o["id"] in cor:
                c = cor[o["id"]]
                texte = "\n".join(x for x in ((c.get("en_tete") or {}).get("destinataire"), c.get("texte"),
                                              c.get("signature")) if isinstance(x, str) and x.strip())
            out[o["id"]] = {"doc": o["id"], "titre": (o.get("titre") or o["id"]).strip(), "date": o.get("date") or "",
                            "texte": texte}
    return out


AVEC_DESTINATAIRES = False      # --destinataires : proposer le destinataire probable (table destinataires.json)


def destinataire_propose(base: Base, d: dict) -> dict | None:
    """Le destinataire probable d'après le titre et la date (graphe/scripts/destinataires.py), avec l'identifiant du
    registre si la personne y est, sinon « wd:Q… » (ajouté au registre de lecture pour que les contrôles l'acceptent).
    Une proposition : le modèle la confirme ou la rejette d'après la lettre."""
    from destinataires import proposer
    p = proposer(d.get("titre") or "", d.get("date") or "")
    if not p or not p["personnes"]:
        return p
    par_qid = {}
    for k, e in base.ent.items():
        if e.get("qid") and "~" not in k:
            par_qid.setdefault(e["qid"], k)
    for x in p["personnes"]:
        k = par_qid.get(x["qid"]) or f"wd:{x['qid']}"
        base.ent.setdefault(k, {"qid": x["qid"], "type": "personne", "nom": x.get("nom"), "notice": x.get("notice", ""),
                                "naissance": x.get("naissance"), "mort": x.get("mort"), "statut": "wikidata"})
        x["id"] = k
    return p


def entree(base: Base, doc, d: dict | None = None) -> tuple[dict, str]:
    d = d or base.document(doc)
    prop = destinataire_propose(base, d) if AVEC_DESTINATAIRES else None
    bloc = (f"\n\nDestinataire probable d'après le titre (proposition à vérifier : confirme-la si la lettre "
            f"s'accorde avec elle — formule d'adresse, sujet, signature —, sinon choisis un autre candidat ou "
            f"A_CHERCHER, et dis pourquoi dans « raisons ») :\n{json.dumps(prop, ensure_ascii=False)}") if prop else ""
    cands, vus = [], set()
    for c in base.candidats(d["texte"], d["date"]):
        k = c["id"]
        groupe = [k]
        if c.get("ambigu") or "~" in k:                      # tous les homonymes du registre, pour choisir
            racine = k.split("~")[0]
            groupe = [x for x in base.ent if x == racine or x.startswith(racine + "~")]
        for x in groupe:
            if (x, c.get("titre_vu")) in vus:
                continue
            vus.add((x, c.get("titre_vu")))
            f = fiche(base, x)
            if c.get("formes_vues"):
                f["formes_vues"] = c["formes_vues"]
            if c.get("titre_vu"):
                f.update(titre_vu=c["titre_vu"], depuis=c.get("depuis"), jusqu_a=c.get("jusqu_a"))
            if len(groupe) > 1:
                f["ambigu"] = True
            cands.append(f)
    texte = (f"Document {doc} — {d['titre']}\nDate : {d['date']}\n\nCandidats du registre :\n"
             f"{json.dumps(cands, ensure_ascii=False)}{bloc}\n\nTexte :\n{d['texte'][:40000]}")
    return d, texte


def controler(base: Base, d: dict, rep: dict) -> dict:
    mentions = rep.get("mentions") or []
    # « A_CHERCHER » : cherché ensuite dans Wikidata (étape 5), pas une erreur à ce niveau
    pour_verif = [{**m, "entite": "NIL"} if m.get("entite") == "A_CHERCHER" else m for m in mentions]
    erreurs, liens_ok, rejets = verifier(base, d, {"mentions": pour_verif, "liens": rep.get("liens") or []},
                                         appels=[{"outil": "chercher_wikidata", "args": {"nom": " ".join(
                                             m.get("forme", "") + " " + (m.get("nom_nil") or "") for m in mentions)}}])
    difficile = bool(rep.get("difficile")) or bool(erreurs)
    rattacher_wikidata(base, d, mentions)
    return {"mentions": mentions, "liens": liens_ok, "liens_rejetes": rejets, "erreurs": erreurs,
            "difficile": difficile, "raisons": (rep.get("raisons") or []) + erreurs}


def rattacher_wikidata(base: Base, d: dict, mentions: list) -> None:
    """Entités « à chercher » : recherche Wikidata par script (gratuite, réponses gardées en cache). Rattachée
    seulement si UN SEUL résultat porte exactement le nom proposé par le modèle (ou la forme de la lettre), comme
    nom ou alias ; sinon elle reste à chercher (lecteur outillé)."""
    for m in mentions:
        if m.get("entite") != "A_CHERCHER" or m.get("type") not in ("personne", "lieu", "evenement", "institution"):
            continue
        noms = {plier(x) for x in (m.get("nom_nil"), m.get("forme")) if x}
        res = base.chercher_wikidata(m.get("nom_nil") or m.get("forme"), m["type"], d.get("date", ""))["resultats"]
        exacts = [r for r in res if noms & {plier(r.get("nom") or "")}
                  | (noms & {plier(a) for a in (base.ent.get(r["id"], {}).get("alias") or [])})]
        if len(exacts) == 1:
            m.update(entite=exacts[0]["id"], certitude="probable",
                     indice=(m.get("indice") or "") + f" [Wikidata par script : nom exact « {exacts[0].get('nom')} »]")


ARTICLES = re.compile(r"^(?:le |la |les |l'|l’|du |des |de |d'|au |aux |general |citoyen |m\. |monsieur |sa majeste )+")


def noyau(forme: str) -> str:
    """Forme comparable : sans article ni titre de politesse en tête."""
    return ARTICLES.sub("", plier(forme).strip(" .,;:")).strip()


def comparer(sortie: Path, ref: Path) -> None:
    """Accord du niveau A avec une lecture de niveau B (gpt-4.1) des mêmes documents : identités par forme."""
    A = {r["doc"]: r for r in map(json.loads, sortie.read_text(encoding="utf-8").splitlines()) if r.get("mentions") is not None}
    B = {r["doc"]: r for r in map(json.loads, ref.read_text(encoding="utf-8").splitlines()) if r.get("mentions")}
    n = meme = a_chercher = absent = 0
    diff = []
    for doc, b in B.items():
        if doc not in A:
            continue
        ma = {noyau(m["forme"]): m.get("entite") for m in A[doc]["mentions"]}
        for m in b["mentions"]:
            n += 1
            f = noyau(m["forme"])
            ea = ma.get(f)
            if ea is None:                               # même mention écrite plus longue ou plus courte
                proches = [k for k in ma if len(f) >= 4 and len(k) >= 4 and (f in k or k in f)]
                ea = ma[proches[0]] if len(proches) == 1 else None
            if ea is None:
                absent += 1
            elif ea == m.get("entite") or (ea == "A_CHERCHER" and m.get("entite") == "NIL"):
                meme += 1
            elif ea == "A_CHERCHER":
                a_chercher += 1
            else:
                diff.append((doc, m["forme"], ea, m.get("entite")))
    print(f"Mentions du niveau B : {n} ; même identité en A : {meme} ({meme / max(n, 1):.0%}) ; "
          f"A les laisse à chercher : {a_chercher} ; identité différente : {len(diff)} ; non relevées par A : {absent}")
    for x in diff:
        print("   ", x)
    la = sum(len(r["liens"]) for r in A.values())
    lr = sum(len(r["liens_rejetes"]) for r in A.values())
    print(f"Liens A : {la} retenus, {lr} rejetés (citation introuvable) ; niveau B : "
          f"{sum(len(r['liens']) for r in B.values())} ; documents difficiles (pour B) : "
          f"{sum(r['difficile'] for r in A.values())}/{len(A)}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--echantillon", default="mise_au_point")
    ap.add_argument("--modele", default="gpt-4.1-mini")
    ap.add_argument("--plafond", type=float, default=0.20, help="dépense maximale de ce lancement ($)")
    ap.add_argument("--effort", help="réflexion (modèles gpt-5 / gpt-6), ex. low")
    ap.add_argument("--oui", action="store_true")
    ap.add_argument("--comparer", help="lecture de niveau B des mêmes documents (graphe/donnees/…)")
    ap.add_argument("--v2", nargs=2, metavar=("DEBUT", "FIN"), help="pièces de la v2 datées entre ces deux dates")
    ap.add_argument("--nom", help="nom du jeu (sortie), avec --v2")
    ap.add_argument("--lot", action="store_true", help="API Batch (moitié prix) : envoie le lot, sous plafond estimé")
    ap.add_argument("--recuperer", action="store_true", help="récupère le lot fini (≤ 24 h), puis contrôles et sortie")
    ap.add_argument("--corrige", help="texte corrigé à lire, avec --v2 (ex. sujet_austerlitz_gpt-6.1-terra_low)")
    ap.add_argument("--destinataires", action="store_true",
                    help="propose au modèle le destinataire probable d'après le titre (graphe/donnees/destinataires.json)"
                         " ; sortie suffixée _dest")
    a = ap.parse_args()
    global AVEC_DESTINATAIRES
    AVEC_DESTINATAIRES = a.destinataires
    jeu = (a.nom or a.echantillon) + ("_dest" if a.destinataires else "")
    sortie = GRAPHE_DIR / "donnees" / f"lectures_simple_{jeu}_{a.modele}{'_' + a.effort if a.effort else ''}.jsonl"
    brut = sortie.with_suffix(".brut.jsonl")
    if a.comparer and sortie.exists() and not a.oui:
        return comparer(sortie, GRAPHE_DIR / "donnees" / a.comparer)
    if not a.oui and not a.recuperer:
        sys.exit("Essai payant : confirmer avec --oui.")
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(GRAPHE_DIR.parent / ".env")
    client = OpenAI(api_key=os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_AI_KEY"))
    base = Base()
    v2 = pieces_v2(*a.v2, corrige=a.corrige) if a.v2 else {}
    docs = list(v2) if a.v2 else [d["doc"] for d in json.loads((GRAPHE_DIR / "evaluations" / f"{a.echantillon}.json")
                                                         .read_text(encoding="utf-8"))["documents"]]
    consigne = CONSIGNE.read_text(encoding="utf-8")
    pi, po = PRIX[a.modele]
    cout, verrou, lignes = [0.0], Lock(), {}
    debut = time.time()

    entrees = {doc: entree(base, doc, v2.get(doc)) for doc in docs}     # la base SQLite reste dans ce fil

    def un(doc):
        with verrou:
            if cout[0] >= a.plafond:
                return
        d, texte = entrees[doc]
        reglage = {"reasoning_effort": a.effort} if a.effort else {"temperature": 0}
        r = client.chat.completions.create(model=a.modele, **reglage, response_format={"type": "json_object"},
                                           messages=[{"role": "system", "content": consigne},
                                                     {"role": "user", "content": texte}])
        c = (r.usage.prompt_tokens * pi + r.usage.completion_tokens * po) / 1e6
        try:
            rep = json.loads(r.choices[0].message.content)
        except json.JSONDecodeError:
            rep = {"difficile": True, "raisons": ["JSON invalide"]}
        l = {"doc": doc, "titre": d["titre"], "date": d["date"], "niveau": "A", "modele": a.modele,
             **({"texte": d["texte"], "source": f"v2 corrigée ({a.corrige})" if a.corrige else "v2 (OCR brut)"}
               if a.v2 else {}),
             "_rep": rep, "tokens": [r.usage.prompt_tokens, r.usage.completion_tokens],
             "cout": round(c, 5)}
        with verrou:
            cout[0] += c
            lignes[doc] = l
        print(f"{doc} {d['date']} {d['titre'][:40]} : {r.usage.prompt_tokens}+{r.usage.completion_tokens} tokens, "
              f"{c:.4f} $", flush=True)

    reglage = {"reasoning_effort": a.effort} if a.effort else {"temperature": 0}

    def ligne(doc, contenu, pt, ct, c):
        d = entrees[doc][0]
        try:
            rep = json.loads(contenu)
        except (json.JSONDecodeError, TypeError):
            rep = {"difficile": True, "raisons": ["JSON invalide"]}
        return {"doc": doc, "titre": d["titre"], "date": d["date"], "niveau": "A", "modele": a.modele,
                **({"texte": d["texte"], "source": f"v2 corrigée ({a.corrige})" if a.corrige else "v2 (OCR brut)"}
                   if a.v2 else {}), "_rep": rep, "tokens": [pt, ct], "cout": round(c, 5)}

    if a.lot or a.recuperer:
        sys.path.insert(0, str(GRAPHE_DIR.parent / "scripts"))
        import lot_openai
        dossier, nom_lot = GRAPHE_DIR / "donnees", sortie.stem
        if a.lot:
            # estimation : ≈ 0,0012 $ par document avec gpt-6-luna en appel direct (essais du 2 décembre 2026),
            # proportionnelle à la longueur ; au prix Batch
            t_in = sum((len(consigne) + len(t)) / 3.6 for _, t in entrees.values())
            est = t_in * (pi + po * 0.25) / 1e6 * lot_openai.REMISE
            print(f"{len(docs)} documents, ≈ {t_in:,.0f} tokens d'entrée ; estimation {est:.2f} $ (plafond {a.plafond} $)")
            if est > a.plafond:
                sys.exit("Estimation au-dessus du plafond : rien n'est envoyé.")
            lot_openai.envoyer(client, {str(doc): {"model": a.modele, **reglage,
                                                   "response_format": {"type": "json_object"},
                                                   "messages": [{"role": "system", "content": consigne},
                                                                {"role": "user", "content": entrees[doc][1]}]}
                                        for doc in docs}, nom_lot, dossier, round(est, 3))
            return
        res = lot_openai.recuperer(client, nom_lot, dossier)
        if res is None:
            return
        cles = {str(doc): doc for doc in docs}
        for k, (contenu, u) in res.items():
            if k in cles:
                c = lot_openai.cout(u, pi, po)
                cout[0] += c
                lignes[cles[k]] = ligne(cles[k], contenu, u.get("prompt_tokens", 0), u.get("completion_tokens", 0), c)
    else:
        with ThreadPoolExecutor(max_workers=6) as ex:
            list(ex.map(un, docs))
    # Réponses du modèle gardées avant les contrôles et la recherche Wikidata (lente, freinée par Wikidata) : une
    # interruption ne perd rien de ce qui est payé ; --reprendre repart de ce fichier sans rappeler le modèle
    brut.write_text("\n".join(json.dumps(l, ensure_ascii=False) for l in lignes.values()), encoding="utf-8")
    for doc, l in lignes.items():                        # contrôles dans ce fil (base SQLite)
        l.update(controler(base, entrees[doc][0], l.pop("_rep")))
    with sortie.open("w", encoding="utf-8") as f:
        for doc in docs:
            if doc in lignes:
                f.write(json.dumps(lignes[doc], ensure_ascii=False) + "\n")
    n = len(lignes)
    manifeste = {"etape": "3-essai-lecture-A", "protocole": "1.7", "echantillon": jeu,
                 "sortie": sortie.name, "date": dt.datetime.now().isoformat(timespec="seconds"), "modele": a.modele,
                 "consigne_sha256": hashlib.sha256(consigne.encode("utf-8")).hexdigest(),
                 "registre_sha256": hashlib.sha256(REGISTRE.read_bytes()).hexdigest(), "documents": docs,
                 "lus": n, "cout": round(cout[0], 4), "duree_s": round(time.time() - debut)}
    (GRAPHE_DIR / "runs" / f"{dt.datetime.now():%Y-%m-%d_%H%M}_3-essai-lecture-A.json").write_text(
        json.dumps(manifeste, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{n} documents, {cout[0]:.4f} $ ({cout[0] / max(n, 1):.5f} $ par document ; API Batch : moitié)")
    if a.comparer:
        comparer(sortie, GRAPHE_DIR / "donnees" / a.comparer)


if __name__ == "__main__":
    main()

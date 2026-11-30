"""Enrichit les passages des Œuvres (docs/STRATEGIE.md, étapes 4 et 5) : épisode évoqué, dates, nature, auteur,
type, importance, résumé, personnes et lieux.

1. Script (gratuit) : date écrite dans le passage (« Gumbinnen, 20 juin 1812 », calendrier républicain), sinon
   la dernière date lue dans les passages précédents du même ouvrage.
2. Modèle (gpt-4.1-mini par défaut, sortie JSON) : le passage, la fin du passage précédent, la date du script,
   l'ouvrage et la liste des épisodes (napoleon-corpus/metadata/episodes.json).
3. Contrôle : accord entre la date du script et l'épisode choisi par le modèle.

Les ouvrages rattachés en entier à un épisode (oeuvres_sections.json, champ « episode ») et les textes d'éditeurs
sont exclus. Résultats dans napoleon-corpus/metadata/oeuvres_enrichi.jsonl (reprise possible : les passages
déjà traités sont sautés) ; bilan dans docs/evaluations/enrichissement_oeuvres.md.

    python scripts/enrich_oeuvres.py --echantillon 200      # essai, appels directs
    python scripts/enrich_oeuvres.py                        # tout, appels directs
    python scripts/enrich_oeuvres.py --batch                # tout, par l'API Batch d'OpenAI (moitié prix)

En mode --batch, le script envoie les passages restants en un lot, attend sa fin et récupère les réponses ; si
OpenAI refuse le lot (file d'attente de tokens pleine), il le coupe en deux et recommence. L'identifiant du lot
en cours est gardé dans napoleon-corpus/metadata/oeuvres_batch.json : relancer la commande reprend le suivi.
"""
import argparse
import io
import json
import os
import random
import sqlite3
import sys
import time
from collections import Counter
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from check_header_dates import lire_dates  # noqa: E402

load_dotenv(ROOT / ".env")
META = ROOT / "napoleon-corpus" / "metadata"
DB = ROOT / "data" / "rag" / "napoleon_memoirs.sqlite"
OUT = META / "oeuvres_enrichi.jsonl"
ETAT_BATCH = META / "oeuvres_batch.json"
BILAN = ROOT / "docs" / "evaluations" / "enrichissement_oeuvres.md"
EPISODES = json.loads((META / "episodes.json").read_text(encoding="utf-8"))["episodes"]
SECTIONS = {k: v for k, v in json.loads((META / "oeuvres_sections.json").read_text(encoding="utf-8")).items()
            if not k.startswith("_")}
# Prix indicatifs (dollars par million de tokens, entrée / sortie), pour estimer le coût ; l'API Batch : moitié
PRIX = {"gpt-4.1-mini": (0.40, 1.60), "gpt-4.1": (2.00, 8.00)}

PROMPT = """Tu es archiviste, spécialiste de Napoléon. On te donne un passage des « Œuvres de Napoléon » (recueil \
de ses écrits : récits de campagne, bulletins, proclamations, lettres, notes), l'ouvrage dont il vient, la fin du \
passage précédent, une date trouvée par un script et la liste des épisodes de sa vie.

La date du script est un indice, pas une vérité : quand elle est « reportée d'un passage précédent », le passage \
peut appartenir à une autre date ; le titre de l'ouvrage peut aussi être trompeur. Fie-toi d'abord au contenu \
(faits, lieux, personnes, fonctions, dates citées).

Réponds UNIQUEMENT en JSON :
{
 "episodes": ["id", ...],                    // 1 à 3 identifiants copiés EXACTEMENT de la liste, du plus au moins central
 "date_evoquee": "YYYY-MM-DD, YYYY-MM ou YYYY", // date des faits racontés (vide si impossible)
 "date_redaction": "YYYY-MM-DD, YYYY-MM, YYYY ou vide", // quand le texte a été écrit, si on peut le savoir
 "nature": "contemporain" | "retrospectif",  // écrit sur le moment, ou après coup
 "auteur": "napoleon" | "editeur" | "tiers", // qui parle : Napoléon, l'éditeur du recueil (notes, sommaires, \
transitions), un autre (rapport d'un général, traité, pièce adverse)
 "type": "bulletin" | "proclamation" | "lettre" | "ordre" | "decret" | "recit" | "note" | "discours" | "autre",
 "importance": 1 | 2 | 3,
 "resume": "une phrase",
 "personnes": ["..."], "lieux": ["..."]
}

Importance — à quel point ce passage aide à raconter l'épisode à quelqu'un qui pose une question dessus :
 3 : passage qu'on citerait en premier : récit ou bulletin d'une bataille, d'un siège, d'un coup d'État ; décision \
majeure et ses raisons ; proclamation célèbre ; jugement personnel de Napoléon sur un homme ou un événement. \
Environ un passage sur cinq.
 2 : éclaire l'épisode sans en être le cœur : mouvements de troupes, négociations, situation politique, \
correspondance de fond.
 1 : routine ou fragment : logistique, nominations, comptabilité, ordres de détail, listes, liaison sans contenu, \
texte d'éditeur. Note 1 sans hésiter."""


def episodes_txt() -> str:
    return "\n".join(f"{e['id']} : {e['titre']} ({e['debut']} → {e['fin']})" for e in EPISODES)


def episode_de(date: str) -> str | None:
    d = date + ("-01-01" if len(date) == 4 else "-01" if len(date) == 7 else "")
    for e in EPISODES:
        fin = e["fin"] + ("-31" if len(e["fin"]) == 7 else "")
        if e["debut"] <= d <= fin:
            return e["id"]
    return None


def charger_passages(conn):
    """Les passages à traiter, avec la date du script (écrite, ou reportée dans l'ordre de l'ouvrage)."""
    passages, courant = [], {}
    for cid, title, text in conn.execute("SELECT id, title, text FROM chunks ORDER BY id"):
        sec = SECTIONS.get((title or "").strip(), {})
        if sec.get("editeur") or sec.get("episode"):
            continue
        greg, repu = lire_dates(text or "")
        lue = repu or greg
        if lue:
            courant[title] = lue.isoformat()
        passages.append({"id": cid, "ouvrage": sec.get("titre") or title, "titre_brut": title, "texte": text or "",
                         "date_script": lue.isoformat() if lue else courant.get(title, ""),
                         "date_ecrite": bool(lue)})
    for k, p in enumerate(passages):
        p["precedent"] = (passages[k - 1]["texte"][-300:]
                          if k and passages[k - 1]["titre_brut"] == p["titre_brut"] else "")
    return passages


def messages(p, liste_ep):
    origine = (" (écrite dans le passage)" if p["date_ecrite"]
               else " (reportée d'un passage précédent)" if p["date_script"] else "")
    contenu = (f"Ouvrage : {p['ouvrage']}\nDate du script : {p['date_script'] or 'aucune'}{origine}\n\n"
               f"Fin du passage précédent : {p['precedent'] or '—'}\n\nPassage :\n{p['texte'][:4000]}\n\n"
               f"Épisodes :\n{liste_ep}")
    return [{"role": "system", "content": PROMPT}, {"role": "user", "content": contenu}]


def ligne(p, rep, model):
    rep.update({"id": p["id"], "ouvrage": p["ouvrage"], "date_script": p["date_script"],
                "date_ecrite": p["date_ecrite"], "modele": model})
    return json.dumps(rep, ensure_ascii=False) + "\n"


def direct(client, cibles, model, liste_ep):
    tokens = [0, 0]
    with OUT.open("a", encoding="utf-8") as f:
        for k, p in enumerate(cibles, 1):
            try:
                r = client.chat.completions.create(model=model, temperature=0,
                                                   response_format={"type": "json_object"},
                                                   messages=messages(p, liste_ep))
            except Exception as e:  # un passage en erreur sera repris au prochain lancement
                print(f"[{k}] {p['id']} : erreur {e}")
                continue
            tokens[0] += r.usage.prompt_tokens
            tokens[1] += r.usage.completion_tokens
            f.write(ligne(p, json.loads(r.choices[0].message.content), model))
            f.flush()
            if k % 20 == 0:
                print(f"[{k}/{len(cibles)}]")
    return tokens, 1.0


def par_batch(client, cibles, model, liste_ep):
    """Envoie les passages restants par l'API Batch ; coupe le lot en deux tant qu'OpenAI le refuse."""
    par_id = {p["id"]: p for p in cibles}
    tokens = [0, 0]
    taille = len(cibles)
    etat = json.loads(ETAT_BATCH.read_text(encoding="utf-8")) if ETAT_BATCH.exists() else {}
    restants = list(cibles)
    while restants or etat.get("batch"):
        if not etat.get("batch"):
            lot = restants[:taille]
            corps = "".join(json.dumps({"custom_id": str(p["id"]), "method": "POST", "url": "/v1/chat/completions",
                                        "body": {"model": model, "temperature": 0,
                                                 "response_format": {"type": "json_object"},
                                                 "messages": messages(p, liste_ep)}}, ensure_ascii=False) + "\n"
                            for p in lot)
            fichier = client.files.create(file=("oeuvres.jsonl", io.BytesIO(corps.encode("utf-8"))),
                                          purpose="batch")
            b = client.batches.create(input_file_id=fichier.id, endpoint="/v1/chat/completions",
                                      completion_window="24h", metadata={"projet": "oeuvres"})
            etat = {"batch": b.id, "n": len(lot)}
            ETAT_BATCH.write_text(json.dumps(etat), encoding="utf-8")
            print(f"Lot {b.id} envoyé : {len(lot)} passages")
        b = client.batches.retrieve(etat["batch"])
        if b.status in ("validating", "in_progress", "finalizing"):
            rc = b.request_counts
            print(f"  {time.strftime('%H:%M')} {b.status} {rc.completed if rc else 0}/{rc.total if rc else '?'}",
                  flush=True)
            time.sleep(60)
            continue
        if b.status == "failed":
            erreurs = [e.code for e in (b.errors.data if b.errors else [])]
            n = etat["n"]
            ETAT_BATCH.unlink()
            etat = {}
            if "token_limit_exceeded" in erreurs and n > 50:
                taille = max(50, n // 2)
                print(f"  refusé (file d'attente pleine) : nouveaux lots de {taille} passages")
                continue
            raise SystemExit(f"Lot refusé : {erreurs or b.status}")
        # completed, expired, cancelled : on récupère ce qui a été fait, le reste repart au tour suivant
        faits = set()
        if b.output_file_id:
            with OUT.open("a", encoding="utf-8") as f:
                for l in client.files.content(b.output_file_id).text.splitlines():
                    if not l.strip():
                        continue
                    r = json.loads(l)
                    rep = (r.get("response") or {}).get("body") or {}
                    if (r.get("response") or {}).get("status_code") != 200 or not rep.get("choices"):
                        continue
                    try:
                        contenu = json.loads(rep["choices"][0]["message"]["content"])
                    except (json.JSONDecodeError, KeyError):
                        continue
                    p = par_id[int(r["custom_id"])]
                    tokens[0] += rep["usage"]["prompt_tokens"]
                    tokens[1] += rep["usage"]["completion_tokens"]
                    f.write(ligne(p, contenu, model))
                    faits.add(p["id"])
        print(f"Lot {b.id} : {b.status}, {len(faits)} réponses récupérées")
        n = etat["n"]
        ETAT_BATCH.unlink()
        etat = {}
        echecs = [p for p in restants[:n] if p["id"] not in faits]
        restants = restants[n:]
        if echecs and not faits:
            raise SystemExit(f"Aucune réponse utilisable dans le lot {b.id}")
        restants = echecs + restants   # les réponses en erreur repartent une fois de plus
    return tokens, 0.5


def bilan(res, model, nb_passages, tokens, facteur, n_lance):
    ids_ep = {e["id"] for e in EPISODES}
    accord = Counter()
    for r in res:
        ep_script = episode_de(r["date_script"]) if r["date_script"] else None
        eps = [e for e in r.get("episodes") or [] if e in ids_ep]
        if not ep_script:
            accord["pas de date du script"] += 1
        elif ep_script in eps:
            accord["accord" + (" (date écrite)" if r["date_ecrite"] else " (date reportée)")] += 1
        else:
            accord["désaccord" + (" (date écrite)" if r["date_ecrite"] else " (date reportée)")] += 1
    inconnus = sum(1 for r in res for e in r.get("episodes") or [] if e not in ids_ep)
    cout = ""
    if tokens[0] and model in PRIX:
        pin, pout = PRIX[model]
        total = (tokens[0] * pin + tokens[1] * pout) / 1e6 * facteur
        cout = (f"Coût de ce lancement ({n_lance} passages{', API Batch' if facteur < 1 else ''}) : "
                f"{tokens[0]:,} tokens en entrée, {tokens[1]:,} en sortie, soit environ {total:.2f} $.")

    def tableau(c):
        return ["| Valeur | Passages |", "|---|---:|"] + [f"| {k} | {n} |" for k, n in c.most_common()]
    md = ["# Enrichissement des Œuvres", "",
          f"{len(res)} passages traités par {model} sur {nb_passages} à traiter (scripts/enrich_oeuvres.py). "
          "L'essai sur 200 passages, avec la consigne précédente, est dans enrichissement_oeuvres_essai.md.", "",
          cout, "",
          "## Accord entre la date du script et l'épisode choisi par le modèle", ""] + tableau(accord) + [
          "", f"Épisodes inconnus renvoyés par le modèle : {inconnus}.", "",
          "## Nature", ""] + tableau(Counter(r.get("nature") for r in res)) + [
          "", "## Auteur", ""] + tableau(Counter(r.get("auteur") for r in res)) + [
          "", "## Type", ""] + tableau(Counter(r.get("type") for r in res)) + [
          "", "## Importance", ""] + tableau(Counter(str(r.get("importance")) for r in res)) + [
          "", "## Désaccords (date écrite dans le passage)", "",
          "| id | Ouvrage | Date du script | Épisodes du modèle | Date évoquée | Résumé |", "|---|---|---|---|---|---|"]
    for r in res:
        ep_script = episode_de(r["date_script"]) if r["date_script"] else None
        if r["date_ecrite"] and ep_script and ep_script not in (r.get("episodes") or []):
            md.append(f"| {r['id']} | {r['ouvrage']} | {r['date_script']} | {', '.join(r.get('episodes') or [])} | "
                      f"{r.get('date_evoquee', '')} | {(r.get('resume') or '')[:110]} |")
    BILAN.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"{len(res)} passages ; {dict(accord)} ; épisodes inconnus : {inconnus}")
    if cout:
        print(cout)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--echantillon", type=int, default=0)
    ap.add_argument("--model", default="gpt-4.1-mini")
    ap.add_argument("--graine", type=int, default=1821)
    ap.add_argument("--batch", action="store_true", help="passer par l'API Batch d'OpenAI (moitié prix)")
    args = ap.parse_args()
    client = OpenAI(api_key=os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_AI_KEY"))
    passages = charger_passages(sqlite3.connect(DB))

    cibles = passages
    if args.echantillon:
        random.Random(args.graine).shuffle(cibles := list(passages))
        cibles = cibles[:args.echantillon]
    faits = set()
    if OUT.exists():
        faits = {json.loads(l)["id"] for l in OUT.read_text(encoding="utf-8").splitlines() if l.strip()}
    cibles = [p for p in cibles if p["id"] not in faits]
    print(f"{len(cibles)} passages à traiter ({len(faits)} déjà faits)")
    tokens, facteur = (par_batch if args.batch else direct)(client, cibles, args.model, episodes_txt())

    res = [json.loads(l) for l in OUT.read_text(encoding="utf-8").splitlines() if l.strip()] if OUT.exists() else []
    bilan(res, args.model, len(passages), tokens, facteur, len(cibles))


if __name__ == "__main__":
    main()

"""Fait trancher par un modèle à grand contexte (gpt-4.1 par défaut) les dates que les témoins automatiques
ne départagent pas (scripts/check_header_dates.py), et examiner la collection des « lettres inédites ».

Pour chaque document : son texte, les candidats (date en base, dates lues en tête, médiane des voisines) et les
lettres voisines du même tome (numéro, date, titre, début). Le modèle répond en JSON : date retenue,
fiable ou non, confiance, raison. Écrit napoleon-corpus/metadata/date_arbitrage.csv, à appliquer ensuite avec
`python scripts/apply_date_check.py --llm napoleon-corpus/metadata/date_arbitrage.csv` (seules les réponses de
confiance « haute » changent une date).

Le recueil « lettres inédites » (chunk_key correspondance_inedites_inedites_*) est examiné en entier, en un seul
appel : cohérence interne avec la vie connue de Napoléon, pour décider s'il faut le garder dans les recherches.
Résultat dans docs/LETTRES_INEDITES.md.

    python scripts/arbitrate_dates.py [--model gpt-4.1] [--limit N]
"""
import argparse
import csv
import json
import os
import sqlite3
import sys
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "pipeline"))
from napoleon_archivist import build_letter_index  # noqa: E402

load_dotenv(ROOT / ".env")
DB = ROOT / "data" / "rag" / "napoleon_clean.sqlite"
CHECK = ROOT / "napoleon-corpus" / "metadata" / "date_check.csv"
OUT = ROOT / "napoleon-corpus" / "metadata" / "date_arbitrage.csv"
INEDITES_MD = ROOT / "docs" / "LETTRES_INEDITES.md"
A_TRANCHER = ("sans en-tête, loin des voisines", "désaccord à trancher", "en-tête contradictoire, non tranché",
              "base fausse (en-tête confirmé par les voisines)", "date lue, absente en base")

PROMPT_DATE = """Tu es archiviste, spécialiste de la Correspondance de Napoléon Ier (édition du Second Empire, \
numérotée dans l'ordre chronologique). On te donne un document dont la date est douteuse, les dates candidates \
et les documents voisins du même tome. Le texte vient d'un OCR : les chiffres de l'en-tête sont parfois mal lus \
(1/7, 3/8, h/4…), et la date grégorienne entre parenthèses peut contredire la date républicaine. Les faits cités \
dans le texte (lieux, batailles, personnes, fonctions) sont souvent le meilleur indice.

Réponds UNIQUEMENT en JSON :
{"date": "YYYY-MM-DD ou YYYY-MM ou YYYY, ou vide si impossible", "fiable": true|false, \
"confiance": "haute"|"moyenne"|"basse", "raison": "une ou deux phrases : les indices décisifs"}
« fiable » : false si le document ne peut pas être daté (texte sans indice, fragment, document d'un tiers mal \
rattaché). « haute » seulement si les indices concordent sans ambiguïté."""

PROMPT_INEDITES = """Tu es historien, spécialiste de Napoléon Bonaparte. Voici un recueil de « lettres inédites » \
attribuées au jeune Bonaparte et adressées à une femme (« Madame V*** »), datées par la base de 1790 à 1792. \
Rappels : de 1789 à 1792, Bonaparte passe l'essentiel de son temps en Corse (congés successifs), avec des séjours \
à Auxonne (1791), Valence (1791) et Paris (1792).

Examine la cohérence de ces lettres avec ce que l'on sait de sa vie, de ses lieux et de son style, et dis si ce \
recueil est connu (titre, éditeur, date de publication) et s'il est tenu pour authentique ou apocryphe. Distingue \
ce que tu sais avec certitude de ce que tu supposes.

Réponds UNIQUEMENT en JSON :
{"verdict": "authentique"|"apocryphe probable"|"incertain", "recueil": "ce que tu sais de sa publication, ou \
vide", "incoherences": ["…"], "raison": "trois à cinq phrases", "garder_dans_les_recherches": true|false}"""


def appel(client, model, systeme, contenu):
    r = client.chat.completions.create(
        model=model, temperature=0, response_format={"type": "json_object"},
        messages=[{"role": "system", "content": systeme}, {"role": "user", "content": contenu}])
    return json.loads(r.choices[0].message.content)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="gpt-4.1")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()
    key = os.getenv("LLM_API_KEY") or os.getenv("OPENAI_API_KEY") or os.getenv("OPEN_AI_KEY")
    client = OpenAI(api_key=key)

    conn = sqlite3.connect(DB)
    _, passages = build_letter_index(conn)

    def texte(doc, limite=3000):
        ids = passages.get(doc, [doc])
        t = "\n".join(conn.execute("SELECT text FROM chunks WHERE id=?", (i,)).fetchone()[0] or "" for i in ids)
        return t[:limite]

    lignes = list(csv.DictReader(open(CHECK, encoding="utf-8")))
    par_tome = {}
    for r in lignes:
        if r["numero"]:
            par_tome.setdefault(r["chunk_key"].rsplit("_", 1)[0], []).append(r)
    for membres in par_tome.values():
        membres.sort(key=lambda r: int(r["numero"]))

    # Une lettre découpée en plusieurs documents (même tome, même numéro) n'est tranchée qu'une fois
    cas, vus = [], set()
    for r in lignes:
        if r["verdict"] not in A_TRANCHER or r["chunk_key"].startswith("correspondance_inedites_inedites"):
            continue
        cle = (r["chunk_key"].rsplit("_", 1)[0], r["numero"]) if r["numero"] else r["id"]
        if cle in vus:
            continue
        vus.add(cle)
        r["autres_ids"] = [x["id"] for x in lignes if x["numero"] and x["id"] != r["id"]
                           and (x["chunk_key"].rsplit("_", 1)[0], x["numero"]) == cle]
        cas.append(r)
    if args.limit:
        cas = cas[:args.limit]
    deja = {}
    if OUT.exists():
        deja = {r["id"]: r for r in csv.DictReader(open(OUT, encoding="utf-8"))}
    resultats = list(deja.values())
    for k, r in enumerate(cas, 1):
        if r["id"] in deja:
            continue
        tome = par_tome.get(r["chunk_key"].rsplit("_", 1)[0], [])
        pos = next((i for i, x in enumerate(tome) if x["id"] == r["id"]), None)
        voisins = tome[max(0, pos - 5):pos] + tome[pos + 1:pos + 6] if pos is not None else []
        contenu = (f"Document n° {r['numero'] or '?'} — {r['titre']}\n"
                   f"Date en base : {r['date_base'] or 'aucune'}\n"
                   f"Date grégorienne lue en tête : {r['gregorienne'] or 'aucune'}\n"
                   f"Date républicaine lue en tête (convertie) : {r['republicaine'] or 'aucune'}\n"
                   f"Médiane des voisins : {r['date_voisines'] or 'inconnue'}\n\n"
                   "Voisins du même tome :\n" + "\n".join(
                       f"- n° {v['numero']} [{v['date_base']}] {v['titre'][:60]} — {v['debut'][:100]}" for v in voisins)
                   + "\n\nTexte du document :\n" + "\n".join(texte(int(i)) for i in [r["id"]] + r["autres_ids"])[:5000])
        try:
            rep = appel(client, args.model, PROMPT_DATE, contenu)
        except Exception as e:  # une erreur ponctuelle n'arrête pas le lot : le document sera repris au prochain passage
            print(f"[{k}/{len(cas)}] {r['id']} : erreur {e}")
            continue
        ligne = {"id": r["id"], "autres_ids": " ".join(r["autres_ids"]), "titre": r["titre"],
                 "verdict": r["verdict"], "date_base": r["date_base"], "gregorienne": r["gregorienne"],
                 "republicaine": r["republicaine"], "date_voisines": r["date_voisines"],
                 "date": rep.get("date") or "", "fiable": "1" if rep.get("fiable") else "0",
                 "confiance": rep.get("confiance", ""), "raison": rep.get("raison", "")}
        resultats.append(ligne)
        print(f"[{k}/{len(cas)}] {r['id']} {r['date_base']} → {ligne['date']} ({ligne['confiance']})")
        with OUT.open("w", encoding="utf-8", newline="") as f:     # écrit au fur et à mesure : reprise possible
            w = csv.DictWriter(f, fieldnames=list(ligne))
            w.writeheader()
            w.writerows(resultats)

    # Le recueil des « lettres inédites », examiné en entier
    docs = sorted({passages_doc for passages_doc in (
        r["id"] for r in lignes if r["chunk_key"].startswith("correspondance_inedites_inedites"))}, key=int)
    if docs and not INEDITES_MD.exists():
        recueil = "\n\n".join(f"[{r['titre']} — base : {r['date_base']}]\n{texte(int(r['id']), 2500)}"
                              for r in lignes if r["id"] in docs)
        rep = appel(client, args.model, PROMPT_INEDITES, recueil[:150000])
        INEDITES_MD.write_text(
            "# Le recueil des « lettres inédites » à Madame V***\n\n"
            f"Examen par {args.model} (scripts/arbitrate_dates.py), {len(docs)} lettres. Un avis de modèle, "
            "à confirmer par une source bibliographique avant toute décision définitive.\n\n"
            f"- **Verdict** : {rep.get('verdict')}\n- **Recueil** : {rep.get('recueil') or '—'}\n"
            f"- **Garder dans les recherches** : {'oui' if rep.get('garder_dans_les_recherches') else 'non'}\n\n"
            f"{rep.get('raison', '')}\n\n**Incohérences relevées**\n\n"
            + "\n".join(f"- {i}" for i in rep.get("incoherences") or []) + "\n", encoding="utf-8")
        print(f"Lettres inédites : {rep.get('verdict')}")


if __name__ == "__main__":
    main()

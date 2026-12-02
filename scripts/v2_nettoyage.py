"""Pipeline v2, étape 3 : nettoyage d'un document entier par appel (consigne :
napoleon-corpus/metadata/v2_consigne_nettoyage.md).

    python scripts/v2_nettoyage.py entrees                 # prépare les entrées de l'échantillon (gratuit)
    python scripts/v2_nettoyage.py estimer                 # tokens et coût estimés par modèle (gratuit)
    python scripts/v2_nettoyage.py essai --modele M --oui  # PAYANT : nettoie l'échantillon avec M, puis le note

Chaque entrée : la pièce telle que découpée (champs bruts, jamais retouchés), la date proposée par les règles avec
sa source, les dates des pièces voisines dans l'édition (classée chronologiquement), le contexte de la collection.
Rien n'est envoyé sans --oui.
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
V2 = ROOT / "data" / "v2"
ECH = ROOT / "napoleon-corpus" / "metadata" / "v2_echantillon"
CONSIGNE = ROOT / "napoleon-corpus" / "metadata" / "v2_consigne_nettoyage.md"
ESSAIS = V2 / "essais"
# prix publics en $ par million de tokens (entrée, sortie), appel direct ; l'API Batch divise par deux
PRIX = {"gpt-5-nano": (0.05, 0.40), "gpt-5-mini": (0.25, 2.00), "gpt-4.1-mini": (0.40, 1.60),
        "gpt-4.1": (2.00, 8.00), "gpt-5": (1.25, 10.00),
        "gpt-6-luna": (0.10, 0.50), "gpt-6.1-terra": (1.00, 5.00)}
COLLECTIONS = {"corr": "Correspondance de Napoléon Ier, éd. Napoléon III (1858-1869), OCR Gallica",
               "oeuvres": "Œuvres de Napoléon à Sainte-Hélène (Correspondance, t. 29-32), OCR Gallica",
               "bulletins": "Les bulletins de la Grande Armée, éd. A. Pascal (1841-1844), OCR Gallica : texte officiel "
                            "cité, mêlé au récit et aux notices biographiques de l'éditeur",
               "recueils": "recueil de lettres (texte relu ou OCR)", "panckoucke": "Œuvres de Napoléon Bonaparte, éd. "
                           "Panckoucke (1821), texte relu", "opuscules": "G. Libri, Souvenirs de la jeunesse de "
                           "Napoléon (1842) : extraits de manuscrits cités dans le commentaire de Libri"}


def tokens(s: str) -> int:
    return int(len(s) / 3.6) + 1                     # français : environ 3,6 caractères par token


def voisines() -> dict:
    """numéro → date, pour la Correspondance."""
    out = {}
    for l in open(V2 / "documents_meta.jsonl", encoding="utf-8"):
        d = json.loads(l)
        out[d["numero"]] = d.get("date")
    return out


def entree(o: dict, vois: dict) -> dict:
    e = {"collection": COLLECTIONS.get(o["source"], o["source"]), "titre_v2": o.get("titre"), **o["original"]}
    if "bloc_ordre" in e:
        e.pop("corps", None)
        e.pop("texte_editeur", None)
        e["bloc_ordre"] = [p for p, _ in e["bloc_ordre"]]
        e["note_bloc"] = "Paragraphes du recueil dans l'ordre de l'OCR : texte officiel et texte de l'éditeur mêlés."
    e["date_proposee"] = {"date": o["attendu"]["date"], "source": o["attendu"].get("date_source_v2")}
    if o["source"] == "corr" and o.get("numero"):
        n = o["numero"]
        e["dates_voisines"] = {str(k): vois.get(k) for k in range(n - 3, n + 4) if k != n and k in vois}
    return e


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("etape", choices=["entrees", "estimer", "essai"])
    ap.add_argument("--modele")
    ap.add_argument("--effort", choices=["minimal", "low", "medium", "high"])
    ap.add_argument("--oui", action="store_true", help="confirme l'envoi payant")
    ap.add_argument("--plafond", type=float, default=5.0, help="dépense totale maximale des essais, en $")
    a = ap.parse_args()
    ech = json.loads((ECH / "echantillon.json").read_text(encoding="utf-8"))
    vois = voisines()
    entrees = {o["id"]: entree(o, vois) for o in ech}
    consigne = CONSIGNE.read_text(encoding="utf-8")
    if a.etape == "entrees":
        ESSAIS.mkdir(parents=True, exist_ok=True)
        (ESSAIS / "entrees_echantillon.json").write_text(json.dumps(entrees, ensure_ascii=False, indent=1),
                                                          encoding="utf-8")
        print(f"{len(entrees)} entrées écrites dans {ESSAIS / 'entrees_echantillon.json'}")
        return
    t_in = sum(tokens(consigne) + tokens(json.dumps(e, ensure_ascii=False)) for e in entrees.values())
    t_texte = sum(tokens(json.dumps(e, ensure_ascii=False)) for e in entrees.values())
    if a.etape == "estimer":
        print(f"échantillon : {len(entrees)} documents, ≈ {t_in:,} tokens d'entrée (consigne comprise), "
              f"≈ {t_texte:,} tokens de texte à rendre")
        for m, (pi, po) in PRIX.items():
            for raisonnement in ((0, 1.0, 3.0) if m.startswith("gpt-5") else (0,)):
                t_out = int(t_texte * 1.1 * (1 + raisonnement))
                cout = t_in / 1e6 * pi + t_out / 1e6 * po
                lib = f"réflexion ≈ {raisonnement:.0f}× la sortie" if m.startswith("gpt-5") else "sans réflexion"
                print(f"  {m:13s} {lib:28s} ≈ {cout:6.2f} $ l'échantillon")
        return
    # essai payant
    if not (a.oui and a.modele):
        sys.exit("Essai payant : préciser --modele et confirmer avec --oui.")
    import threading
    from concurrent.futures import ThreadPoolExecutor
    from dotenv import load_dotenv
    from openai import OpenAI
    load_dotenv(ROOT / ".env")
    client = OpenAI()
    ESSAIS.mkdir(parents=True, exist_ok=True)
    nom = f"{a.modele}{'_' + a.effort if a.effort else ''}"
    fichier = ESSAIS / f"{nom}.json"
    reponses = json.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else {}
    registre = ESSAIS / "depenses.json"                 # dépenses cumulées de tous les essais (plafond commun)
    dep = json.loads(registre.read_text(encoding="utf-8")) if registre.exists() else {}
    pi, po = PRIX[a.modele]
    verrou = threading.Lock()
    usage = dep.setdefault(nom, {"entree": 0, "sortie": 0, "reflexion": 0, "cout": 0.0})

    def total():
        return sum(v["cout"] for v in dep.values())

    def un(i, e):
        with verrou:
            if total() >= a.plafond:
                return
        params = {"model": a.modele, "response_format": {"type": "json_object"},
                  "messages": [{"role": "system", "content": consigne},
                               {"role": "user", "content": json.dumps(e, ensure_ascii=False)}]}
        if a.effort:
            params["reasoning_effort"] = a.effort
        t0 = time.time()
        try:
            r = client.chat.completions.create(**params)
        except Exception as x:                          # noqa: BLE001 — on note et on continue
            print(f"  {i} : erreur {type(x).__name__} {str(x)[:120]}")
            return
        with verrou:
            reponses[i] = r.choices[0].message.content
            usage["entree"] += r.usage.prompt_tokens
            usage["sortie"] += r.usage.completion_tokens
            det = getattr(r.usage, "completion_tokens_details", None)
            usage["reflexion"] += getattr(det, "reasoning_tokens", 0) or 0
            usage["cout"] = round(usage["entree"] / 1e6 * pi + usage["sortie"] / 1e6 * po, 4)
            fichier.write_text(json.dumps(reponses, ensure_ascii=False, indent=1), encoding="utf-8")
            registre.write_text(json.dumps(dep, indent=1), encoding="utf-8")
            print(f"  {len(reponses)}/{len(entrees)} {i} ({time.time() - t0:.0f} s) — cumul {total():.2f} $")

    with ThreadPoolExecutor(max_workers=8) as ex:
        for i, e in entrees.items():
            if i not in reponses:
                ex.submit(un, i, e)
    print(f"{nom} : {len(reponses)}/{len(entrees)} réponses ; tokens {usage['entree']} en entrée, {usage['sortie']} "
          f"en sortie dont {usage['reflexion']} de réflexion ; coût {usage['cout']:.2f} $ ; tous essais {total():.2f} $")
    if total() >= a.plafond:
        print(f"PLAFOND DE {a.plafond} $ ATTEINT : arrêt.")
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "scripts" / "v2_evaluer_nettoyage.py"), "--sortie", str(fichier)])


if __name__ == "__main__":
    main()

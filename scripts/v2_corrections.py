"""Pipeline v2, étape 3, méthode par corrections : le modèle décide, un programme applique.

Le modèle reçoit la pièce en paragraphes numérotés et rend des décisions (consigne :
napoleon-corpus/metadata/v2_consigne_corrections.md) : corrections d'OCR citées mot pour mot, classement des
paragraphes (en-tête, texte, signature, provenance, note, autre auteur, déchet), date, niveau. Ce script les
applique : une correction dont le texte « avant » est introuvable ou ambigu n'est pas appliquée et est notée ;
aucun mot ne peut être ajouté ou perdu en dehors des corrections. La sortie a la forme attendue par
v2_evaluer_nettoyage.py.

    python scripts/v2_corrections.py estimer
    python scripts/v2_corrections.py essai --modele gpt-4.1-mini --oui [--plafond 5.5]
    python scripts/v2_corrections.py appliquer --modele gpt-4.1-mini     # gratuit : réapplique et note
    python scripts/v2_corrections.py lot --modele gpt-6.1-terra --effort low --v2 1805-08-25 1805-12-31         --nom campagne1805 --oui --plafond 2.2      # API Batch (moitié prix) : envoie le lot, sous plafond estimé
    python scripts/v2_corrections.py recuperer --modele gpt-6.1-terra --effort low --v2 … --nom campagne1805
                                                    # quand le lot est fini (≤ 24 h) : récupère, applique (gratuit)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from v2_evaluer_nettoyage import champs_entree  # noqa: E402
from v2_nettoyage import COLLECTIONS, PRIX, voisines  # noqa: E402

ECH = ROOT / "napoleon-corpus" / "metadata" / "v2_echantillon"
CONSIGNE = ROOT / "napoleon-corpus" / "metadata" / "v2_consigne_corrections.md"
ESSAIS = ROOT / "data" / "v2" / "essais"
TYPES = ("en_tete", "signature", "provenance", "note", "autre_auteur", "dechet")


def paragraphes(o: dict) -> list[str]:
    return [l for _, t in champs_entree(o) for l in t.split("\n") if l.strip()]


TRANCHE = 350                                           # mots par appel : au-delà, le modèle relit moins bien


def tranches(ps: list[str]) -> list[list[int]]:
    """Numéros de paragraphes (à partir de 1) regroupés par tranches d'environ TRANCHE mots."""
    out, cur, n = [], [], 0
    for k, p in enumerate(ps, 1):
        w = len(p.split())
        if cur and n + w > TRANCHE:
            out.append(cur)
            cur, n = [], 0
        cur.append(k)
        n += w
    return out + ([cur] if cur else [])


def entrees_de(o: dict, vois: dict) -> dict:
    """{clé: entrée} : une seule pour une pièce courte, une par tranche pour une longue (« id#2 »…)."""
    ps = paragraphes(o)
    base = {"collection": COLLECTIONS.get(o["source"], o["source"]),
            "date_proposee": {"date": o["attendu"]["date"], "source": o["attendu"].get("date_source_v2")}}
    if o["source"] == "corr" and o.get("numero"):
        n = o["numero"]
        base["dates_voisines"] = {str(k): vois.get(k) for k in range(n - 3, n + 4) if k != n and k in vois}
    tr = tranches(ps)
    out = {}
    for t, nums in enumerate(tr, 1):
        e = dict(base)
        if len(tr) > 1:
            e["tranche"] = f"{t}/{len(tr)} (paragraphes §{nums[0]} à §{nums[-1]})"
            if t > 1:
                e["en_tete_piece"] = "\n".join(f"§{k} {ps[k - 1]}" for k in range(1, min(4, nums[0])))
        e["paragraphes"] = "\n".join(f"§{k} {ps[k - 1]}" for k in nums)
        out[o["id"] if len(tr) == 1 else f"{o['id']}#{t}"] = e
    return out


def fusion(reponses: dict, i: str):
    """Décisions de toutes les tranches d'une pièce ; date et niveau : ceux de la première tranche."""
    cles = [i] if i in reponses else sorted((k for k in reponses if k.startswith(i + "#")),
                                            key=lambda k: int(k.split("#")[1]))
    decs = [lire_json(reponses[k]) for k in cles]
    if not decs or any(d is None for d in decs):
        return None
    dec = dict(decs[0])
    dec["corrections"] = [c for d in decs for c in d.get("corrections") or []]
    dec["a_part"] = [x for d in decs for x in d.get("a_part") or []]
    dec["doutes"] = [x for d in decs for x in d.get("doutes") or []]
    return dec


def appliquer(ps: list[str], dec: dict) -> dict:
    """Applique les décisions ; renvoie la sortie au format de l'évaluateur, avec un journal."""
    journal = {"corrections_appliquees": 0, "non_appliquees": [], "classements_ignores": []}
    # 1. segments : (n° de paragraphe, texte, type), découpés selon « depuis » / « jusqua »
    segs = [[k, p, "texte", None] for k, p in enumerate(ps, 1)]
    for a in dec.get("a_part") or []:
        t = a.get("type")
        nums = a.get("p") if isinstance(a.get("p"), list) else [a.get("p")]
        if t not in TYPES:
            journal["classements_ignores"].append(a)
            continue
        for n in nums:
            for s in [s for s in segs if s[0] == n and s[2] == "texte"]:
                cut = None
                if a.get("depuis") and a["depuis"] in s[1]:
                    cut = ("depuis", s[1].index(a["depuis"]))
                elif a.get("jusqua") and a["jusqua"] in s[1]:
                    cut = ("jusqua", s[1].index(a["jusqua"]) + len(a["jusqua"]))
                elif a.get("depuis") or a.get("jusqua"):
                    journal["classements_ignores"].append(a)
                    continue
                if cut is None:
                    s[2], s[3] = t, a.get("auteur")
                    continue
                i = segs.index(s)
                avant_, apres_ = s[1][:cut[1]], s[1][cut[1]:]
                if cut[0] == "depuis":
                    nouv = [[n, avant_, "texte", None], [n, apres_, t, a.get("auteur")]]
                else:
                    nouv = [[n, avant_, t, a.get("auteur")], [n, apres_, "texte", None]]
                segs[i:i + 1] = [x for x in nouv if x[1].strip()]
    # 2. corrections : dans les segments du paragraphe p (ou, à défaut, dans l'unique segment qui contient « avant »)
    for c in dec.get("corrections") or []:
        av, ap = c.get("avant") or "", c.get("apres") if c.get("apres") is not None else ""
        if not av or av == ap:
            continue
        if "\n" in av:                                  # mot coupé entre deux paragraphes
            g, d = av.split("\n", 1)
            for i in range(len(segs) - 1):
                if segs[i][1].endswith(g) and segs[i + 1][1].startswith(d):
                    segs[i][1] = segs[i][1][:-len(g)] + ap + segs[i + 1][1][len(d):]
                    segs[i + 1][1] = ""
                    journal["corrections_appliquees"] += 1
                    break
            else:
                journal["non_appliquees"].append(c)
            continue
        cibles = [s for s in segs if s[0] == c.get("p") and av in s[1]] or \
                 ([s for s in segs if av in s[1]] if sum(av in s[1] for s in segs) == 1 else [])
        if not cibles:
            journal["non_appliquees"].append(c)
            continue
        for s in cibles:
            s[1] = s[1].replace(av, ap)
        journal["corrections_appliquees"] += 1
    segs = [s for s in segs if s[1].strip()]
    pris = lambda t: [s[1].strip() for s in segs if s[2] == t]
    return {"en_tete": {"destinataire": "\n".join(pris("en_tete")) or None},
            "texte": "\n".join(pris("texte")), "signature": " ".join(pris("signature")) or None,
            "provenance": " ".join(pris("provenance")) or None, "notes_editeur": pris("note"),
            "autres_auteurs": [{"auteur": s[3], "texte": s[1].strip()} for s in segs if s[2] == "autre_auteur"],
            "residus": pris("dechet"), "date": dec.get("date"), "date_preuve": dec.get("date_preuve"),
            "niveau": dec.get("niveau"), "auteur": dec.get("auteur"), "doutes": dec.get("doutes") or [],
            "journal": journal}


def pieces_sujet(debut: str, fin: str) -> list[dict]:
    """Pièces de la Correspondance v2 datées entre debut et fin, au format de l'échantillon (sans étalon)."""
    out = []
    for l in open(ROOT / "data" / "v2" / "documents_struct.jsonl", encoding="utf-8"):
        o = json.loads(l)
        if debut <= (o.get("date") or "")[:10] <= fin:
            orig = {k: o[k] for k in ("destinataire", "ligne_date", "corps", "signature", "provenance", "notes")
                    if o.get(k)}
            out.append({"id": o["id"], "source": "corr", "tome": o.get("tome"), "numero": o.get("numero"),
                        "titre": o.get("titre"), "original": orig,
                        "attendu": {"date": o.get("date"), "date_source_v2": o.get("date_source")}})
    return out


def lire_json(t):
    import re
    try:
        m = re.search(r"\{.*\}", t or "", re.S)
        return json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        return None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("etape", choices=["estimer", "essai", "lot", "recuperer", "appliquer"])
    ap.add_argument("--modele", default="gpt-4.1-mini")
    ap.add_argument("--effort", choices=["none", "minimal", "low", "medium", "high"])
    ap.add_argument("--oui", action="store_true")
    ap.add_argument("--plafond", type=float, default=5.5)
    ap.add_argument("--version", default="2", help="suffixe des fichiers d'essai (consigne/découpage)")
    ap.add_argument("--tranche", type=int, default=350, help="mots par appel ; 0 = pièce entière")
    ap.add_argument("--v2", nargs=2, metavar=("DEBUT", "FIN"),
                    help="corriger les pièces de la v2 datées entre ces deux dates (pas d'étalon : pas de notation)")
    ap.add_argument("--nom", help="nom du jeu, avec --v2 (fichiers sujet_<nom>_<modèle>…)")
    a = ap.parse_args()
    ech = pieces_sujet(*a.v2) if a.v2 else json.loads((ECH / "echantillon.json").read_text(encoding="utf-8"))
    global TRANCHE
    TRANCHE = a.tranche or 10 ** 9
    vois = voisines()
    consigne = CONSIGNE.read_text(encoding="utf-8")
    entrees = {k: e for o in ech for k, e in entrees_de(o, vois).items()}
    nom = (f"sujet_{a.nom}_" if a.v2 else f"corr{a.version}_") + f"{a.modele}{'_' + a.effort if a.effort else ''}"
    brut, applique = ESSAIS / f"{nom}.json", ESSAIS / f"{nom}_applique.json"
    if a.etape == "estimer":
        t_in = sum((len(consigne) + len(json.dumps(e, ensure_ascii=False))) / 3.6 for e in entrees.values())
        print(f"{len(entrees)} documents, ≈ {t_in:,.0f} tokens d'entrée ; sortie ≈ 150-400 tokens par document")
        for m, (pi, po) in PRIX.items():
            print(f"  {m:13s} ≈ {t_in / 1e6 * pi + len(entrees) * 300 / 1e6 * po:.2f} $ (sans réflexion)")
        return
    def corps(e: dict) -> dict:
        params = {"model": a.modele, "response_format": {"type": "json_object"},
                  "messages": [{"role": "system", "content": consigne},
                               {"role": "user", "content": json.dumps(e, ensure_ascii=False)}]}
        if a.effort:
            params["reasoning_effort"] = a.effort
        elif not a.modele.startswith(("gpt-5", "gpt-6")):
            params["temperature"] = 0
        return params

    if a.etape in ("lot", "recuperer"):
        import lot_openai
        from dotenv import load_dotenv
        from openai import OpenAI
        load_dotenv(ROOT / ".env")
        client = OpenAI()
        reponses = json.loads(brut.read_text(encoding="utf-8")) if brut.exists() else {}
        registre = ESSAIS / "depenses.json"
        dep = json.loads(registre.read_text(encoding="utf-8")) if registre.exists() else {}
        pi, po = PRIX[a.modele]
        if a.etape == "lot":
            if not a.oui:
                sys.exit("Lot payant : confirmer avec --oui.")
            reste = {i: e for i, e in entrees.items() if i not in reponses}
            # estimation : coût mesuré par token d'entrée sur les essais du même modèle et du même effort
            # (réflexion et sortie comprises), au prix Batch
            mes = [v for k, v in dep.items() if k.endswith(f"_{a.modele}{'_' + a.effort if a.effort else ''}")
                   and v.get("entree")]
            par_token = (sum(v["cout"] for v in mes) / sum(v["entree"] for v in mes)) if mes else (pi + po) / 1e6
            t_in = sum((len(consigne) + len(json.dumps(e, ensure_ascii=False))) / 3.6 for e in reste.values())
            est = t_in * par_token * lot_openai.REMISE
            print(f"{len(reste)} requêtes, ≈ {t_in:,.0f} tokens d'entrée ; estimation {est:.2f} $ (plafond {a.plafond} $)")
            if est > a.plafond:
                sys.exit("Estimation au-dessus du plafond : rien n'est envoyé.")
            lot_openai.envoyer(client, {i: corps(e) for i, e in reste.items()}, nom, ESSAIS, round(est, 3))
            return
        res = lot_openai.recuperer(client, nom, ESSAIS)
        if res is None:
            return
        usage = dep.setdefault(nom, {"entree": 0, "sortie": 0, "reflexion": 0, "cout": 0.0})
        for i, (contenu, u) in res.items():
            reponses[i] = contenu
            usage["entree"] += u.get("prompt_tokens", 0)
            usage["sortie"] += u.get("completion_tokens", 0)
            usage["reflexion"] += (u.get("completion_tokens_details") or {}).get("reasoning_tokens", 0) or 0
            usage["cout"] = round(usage["cout"] + lot_openai.cout(u, pi, po), 4)
        brut.write_text(json.dumps(reponses, ensure_ascii=False, indent=1), encoding="utf-8")
        registre.write_text(json.dumps(dep, indent=1), encoding="utf-8")
        print(f"{nom} : {len(reponses)}/{len(entrees)} réponses ; coût du lot {usage['cout']:.3f} $ (prix Batch) ; "
              f"tokens {usage['entree']} entrée, {usage['sortie']} sortie ({usage['reflexion']} réflexion)")
    if a.etape == "essai":
        if not a.oui:
            sys.exit("Essai payant : confirmer avec --oui.")
        from dotenv import load_dotenv
        from openai import OpenAI
        load_dotenv(ROOT / ".env")
        client = OpenAI()
        reponses = json.loads(brut.read_text(encoding="utf-8")) if brut.exists() else {}
        registre = ESSAIS / "depenses.json"
        dep = json.loads(registre.read_text(encoding="utf-8")) if registre.exists() else {}
        usage = dep.setdefault(nom, {"entree": 0, "sortie": 0, "reflexion": 0, "cout": 0.0})
        pi, po = PRIX[a.modele]
        verrou = threading.Lock()
        total = lambda: sum(v["cout"] for v in dep.values())

        def un(i, e):
            with verrou:
                if total() >= a.plafond:
                    return
            params = {"model": a.modele, "response_format": {"type": "json_object"},
                      "messages": [{"role": "system", "content": consigne},
                                   {"role": "user", "content": json.dumps(e, ensure_ascii=False)}]}
            if a.effort:
                params["reasoning_effort"] = a.effort
            elif not a.modele.startswith(("gpt-5", "gpt-6")):
                params["temperature"] = 0
            try:
                r = client.chat.completions.create(**params)
            except Exception as x:                      # noqa: BLE001
                print(f"  {i} : erreur {type(x).__name__} {str(x)[:120]}")
                return
            with verrou:
                reponses[i] = r.choices[0].message.content
                usage["entree"] += r.usage.prompt_tokens
                usage["sortie"] += r.usage.completion_tokens
                det = getattr(r.usage, "completion_tokens_details", None)
                usage["reflexion"] += getattr(det, "reasoning_tokens", 0) or 0
                usage["cout"] = round(usage["entree"] / 1e6 * pi + usage["sortie"] / 1e6 * po, 4)
                brut.write_text(json.dumps(reponses, ensure_ascii=False, indent=1), encoding="utf-8")
                registre.write_text(json.dumps(dep, indent=1), encoding="utf-8")

        t0 = time.time()
        with ThreadPoolExecutor(max_workers=8) as ex:
            for i, e in entrees.items():
                if i not in reponses:
                    ex.submit(un, i, e)
        print(f"{nom} : {len(reponses)}/{len(entrees)} en {time.time() - t0:.0f} s ; tokens {usage['entree']} entrée, "
              f"{usage['sortie']} sortie ({usage['reflexion']} réflexion) ; coût {usage['cout']:.3f} $ ; "
              f"tous essais {total():.2f} $")
    # application et notation (gratuit)
    reponses = json.loads(brut.read_text(encoding="utf-8"))
    sorties, journal = {}, {"appliquees": 0, "non_appliquees": 0, "json_invalide": 0}
    for o in ech:
        dec = fusion(reponses, o["id"])
        if dec is None:
            journal["json_invalide"] += 1
            continue
        s = appliquer(paragraphes(o), dec)
        journal["appliquees"] += s["journal"]["corrections_appliquees"]
        journal["non_appliquees"] += len(s["journal"]["non_appliquees"])
        sorties[o["id"]] = s
    applique.write_text(json.dumps(sorties, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"corrections appliquées {journal['appliquees']}, non appliquées (introuvables ou ambiguës) "
          f"{journal['non_appliquees']}, JSON invalides {journal['json_invalide']}")
    if not a.v2:                                         # notation contre l'étalon (échantillon seulement)
        subprocess.run([sys.executable, str(ROOT / "scripts" / "v2_evaluer_nettoyage.py"), "--sortie", str(applique)])


if __name__ == "__main__":
    main()

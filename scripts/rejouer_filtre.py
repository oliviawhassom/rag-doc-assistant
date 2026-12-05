"""Rejoue une évaluation avec le filtre des phrases sans citation (D35), sans relancer le LLM.

    python scripts/rejouer_filtre.py rapports/eval/<dossier> \
        --config configs/experiences/filtre-citations.yaml

Le filtre ne dépend que du texte produit par le LLM, qui est enregistré dans
``resultats.json`` : l'appliquer après coup donne exactement ce que ``rag eval``
aurait donné avec ``generation.phrases_sans_citation: retirer`` (mêmes passages,
même texte, même latence, le filtre prenant moins d'une milliseconde). Le résultat
va dans ``<dossier>-filtre`` ; ``notation.csv`` y est repris pour les éléments
inchangés (même question, élément, numéro et texte), les autres restent à noter.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from rag.config import load_config
from rag.evaluation.campagne import produire_rapport, recalculer_affirmations
from rag.evaluation.metriques import ecrire_notation, lignes_notation
from rag.generation.analyse import retirer_phrases_sans_citation


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dossier", type=Path)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()

    cfg = load_config(args.config)
    if cfg.generation.phrases_sans_citation != "retirer":
        print(
            "Erreur : la configuration doit avoir phrases_sans_citation: retirer", file=sys.stderr
        )
        return 2
    source = args.dossier
    donnees = json.loads((source / "resultats.json").read_text(encoding="utf-8"))
    c = donnees["contexte"]
    if cfg.generation.version_prompt != c["version_prompt"]:
        print(
            "Erreur : le prompt de la configuration diffère de celui de l'exécution",
            file=sys.stderr,
        )
        return 2

    modifiees = 0
    for d in donnees["details"]:
        if d["statut_llm"] != "repondu":
            continue
        texte, retirees = retirer_phrases_sans_citation(d["llm"]["texte_brut"])
        d["controles"]["phrases_retirees"] = retirees
        if not retirees:
            continue
        modifiees += 1
        d["llm"]["texte_retenu"] = texte
        reponse = d["reponse"]
        for phrase in retirees:  # sans citation : identique dans le texte converti
            reponse = reponse.replace(phrase, "", 1)
        d["reponse"] = (
            " ".join(p for p in reponse.split(" ") if p != "").replace(" \n", "\n").strip()
        )
        d["controles"]["phrases_sans_citation"] = []
    recalculer_affirmations(donnees["details"])
    c["chemin_config"] = args.config.as_posix()
    c["configuration"] = cfg.model_dump(mode="json")
    c["rejeu"] = {"source": source.name, "filtre": "phrases_sans_citation: retirer (D35)"}

    cible = source.with_name(source.name + "-filtre")
    cible.mkdir(exist_ok=True)
    (cible / "resultats.json").write_text(
        json.dumps(donnees, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    anciennes = {}
    if (source / "notation.csv").exists():
        t = (source / "notation.csv").read_text(encoding="utf-8-sig")
        for lg in csv.DictReader(t.splitlines(), delimiter=";"):
            anciennes[(lg["question_id"], lg["element"], lg["ref"], lg["texte"])] = lg
    lignes = lignes_notation(donnees["details"])
    a_noter = 0
    for lg in lignes:
        if lg["note"]:
            continue
        a = anciennes.get((lg["question_id"], lg["element"], lg["ref"], lg["texte"]))
        retouchee = bool(
            next(d for d in donnees["details"] if d["question_id"] == lg["question_id"])
            .get("controles", {})
            .get("phrases_retirees")
        )
        if a and a["note"] and not (lg["element"] == "exactitude" and retouchee):
            lg["note"], lg["commentaire"] = a["note"], a["commentaire"]
        else:
            a_noter += 1
    ecrire_notation(cible / "notation.csv", lignes)
    if (source / "juge.json").exists():
        (cible / "juge.json").write_text(
            (source / "juge.json").read_text(encoding="utf-8"), encoding="utf-8"
        )
    produire_rapport(cible)
    print(f"{modifiees} réponse(s) filtrée(s) · {a_noter} élément(s) à noter · {cible}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

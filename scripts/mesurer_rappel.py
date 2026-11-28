"""Recall@k et MRR de la recherche sur un jeu de questions, sans LLM.

Prérequis : l'index construit (rag ingest).

    python scripts/mesurer_rappel.py --jeu data/jeux/calibration-v1.jsonl --k 3 5

Résultats dans rapports/rappel/<date>-<jeu>/ : resultats.json (tout, dont les
passages retrouvés pour chaque question) et rapport.md.

Le jeu de test est gelé et réservé à la mesure finale : un fichier dont le nom
contient « test » n'est mesuré qu'avec --jeu-de-test, pour qu'il ne serve pas
par mégarde à régler le système.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from datetime import datetime
from pathlib import Path

from rag.chunking import PassageStore
from rag.config import load_config
from rag.evaluation import charger_jeu, evaluer, rapport_markdown, references_introuvables
from rag.index import (
    IndexPerime,
    MoteurRecherche,
    charger_encodeur,
    charger_index_a_jour,
    resoudre_revision,
)
from rag.models import Passage

RACINE = Path(__file__).resolve().parent.parent


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", type=Path, default=RACINE / "configs" / "default.yaml")
    parser.add_argument("--jeu", type=Path, required=True, help="fichier JSONL de questions")
    parser.add_argument("--k", type=int, nargs="+", default=[5], help="une ou plusieurs valeurs")
    parser.add_argument("--jeu-de-test", action="store_true", help="autoriser le jeu de test gelé")
    parser.add_argument("--sortie", type=Path, default=RACINE / "rapports" / "rappel")
    args = parser.parse_args()

    if "test" in args.jeu.name.lower() and not args.jeu_de_test:
        print(
            f"Erreur : « {args.jeu.name} » ressemble au jeu de test, réservé à la mesure finale. "
            "Ajouter --jeu-de-test pour le mesurer quand même.",
            file=sys.stderr,
        )
        return 2

    cfg = load_config(args.config)
    jeu = charger_jeu(args.jeu)
    passages = PassageStore(cfg.stockage.dossier, cfg.decoupage.identifiant).lire_tous()

    # Une source qu'aucun passage ne couvre fausserait le Recall : on s'arrête.
    erreurs = references_introuvables(jeu, passages)
    if erreurs:
        print(
            "Erreur : sources de référence couvertes par aucun passage du store :", file=sys.stderr
        )
        for e in erreurs:
            print(f"  {e}", file=sys.stderr)
        return 2

    revision = resoudre_revision(cfg.embeddings.modele, cfg.embeddings.revision)
    index, meta_index = charger_index_a_jour(passages, cfg, revision)
    moteur = MoteurRecherche(
        index, passages, charger_encodeur(cfg.embeddings, revision), cfg.embeddings
    )

    def rechercher(question: str, k: int) -> Sequence[tuple[Passage, float]]:
        return [(r.passage, r.score) for r in moteur.rechercher(question, k)]

    resultat = evaluer(jeu, rechercher, args.k)

    contexte = {
        "jeu": jeu.nom,
        "chemin_jeu": args.jeu.as_posix(),
        "empreinte_jeu": jeu.empreinte,
        "nb_questions": len(jeu.questions),
        "date": datetime.now().isoformat(timespec="seconds"),
        "index": f"{meta_index['modele']} {meta_index['revision'][:10]}",
        "decoupage": cfg.decoupage.identifiant,
    }
    dossier = args.sortie / f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-{jeu.nom}"
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "resultats.json").write_text(
        json.dumps({"contexte": contexte, **resultat}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (dossier / "rapport.md").write_text(rapport_markdown(resultat, contexte), encoding="utf-8")

    g = resultat["global"]
    print(f"{jeu.nom} : {g['questions']} questions avec source")
    for k in resultat["ks"]:
        print(f"  Recall@{k} = {g[f'recall@{k}']:.2f} · MRR@{k} = {g[f'mrr@{k}']:.2f}")
    for langue, m in resultat["par_langue"].items():
        if not m["questions"]:
            continue
        valeurs = " · ".join(f"@{k} {m[f'recall@{k}']:.2f}" for k in resultat["ks"])
        print(f"  {langue} ({m['questions']}) : {valeurs}")
    print(f"\nRapport : {dossier / 'rapport.md'}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (IndexPerime, ValueError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        sys.exit(2)

"""Mesure des variantes de génération sur ce poste (décision D13).

Prérequis : Ollama lancé, les modèles téléchargés (ollama pull <modèle>), et
l'index construit (rag ingest).

Série complète, décrite par un plan :

    python scripts/mesurer_llm.py --plan configs/mesures/serie-2a.yaml

Mesure ponctuelle (chaque modèle avec les mêmes réglages) :

    python scripts/mesurer_llm.py --modeles gemma3:4b qwen3.5:4b --version-prompt p2 --k 3

Un plan peut ajouter aux 8 questions de mesure celles d'un jeu (champ « jeux »),
comme la série 2b avec le jeu de calibration ; en mesure ponctuelle : --jeu.

Résultats dans rapports/mesure-llm/<date>-<plan>/ : resultats.json (tout) et
rapport.md (alertes, tableaux de latence et de qualité, réponses à relire).

Les options de génération non couvertes par une variante (num_ctx, température,
graine, keep_alive…) sont celles de la configuration.
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from datetime import datetime
from pathlib import Path

from rag.chunking import PassageStore
from rag.config import load_config
from rag.evaluation import charger_jeu
from rag.generation import (
    LLMIndisponible,
    OllamaGenerateur,
    charger_version,
    construire_prompt,
    langue_question,
)
from rag.index import MoteurRecherche, charger_encodeur, charger_index_a_jour, resoudre_revision
from rag.mesure_llm import (
    QUESTIONS_MESURE,
    Plan,
    QuestionMesure,
    Variante,
    alertes,
    charger_plan,
    mesurer_modele,
    questions_depuis_jeu,
    rapport_markdown,
)

RACINE = Path(__file__).resolve().parent.parent


def _plan_depuis_options(args: argparse.Namespace) -> Plan:
    variantes = [
        Variante(
            nom=modele.replace(":", "-").lower(),
            modele=modele,
            reflexion=args.reflexion,
            version_prompt=args.version_prompt,
            k=args.k,
            gpu=args.gpu,
        )
        for modele in args.modeles
    ]
    jeux = [str(args.jeu)] if args.jeu else []
    return Plan(nom="mesure-ponctuelle", jeux=jeux, variantes=variantes)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--config", type=Path, default=RACINE / "configs" / "default.yaml")
    groupe = parser.add_mutually_exclusive_group(required=True)
    groupe.add_argument("--plan", type=Path, help="plan YAML de variantes (configs/mesures/)")
    groupe.add_argument("--modeles", nargs="+", help="étiquettes Ollama, mêmes réglages pour tous")
    parser.add_argument("--version-prompt", default="p1")
    parser.add_argument("--k", type=int, default=5)
    parser.add_argument("--gpu", action="store_true", help="laisser Ollama utiliser le GPU")
    parser.add_argument(
        "--reflexion", choices=["defaut", "desactivee", "activee"], default="defaut"
    )
    parser.add_argument("--jeu", type=Path, help="jeu de questions ajouté (mesure ponctuelle)")
    parser.add_argument("--sortie", type=Path, default=RACINE / "rapports" / "mesure-llm")
    args = parser.parse_args()
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s : %(message)s")

    cfg = load_config(args.config)
    g = cfg.generation
    plan = charger_plan(args.plan) if args.plan else _plan_depuis_options(args)
    questions: list[QuestionMesure] = list(QUESTIONS_MESURE)
    empreintes_jeux = {}
    for chemin_jeu in plan.jeux:
        chemin = Path(chemin_jeu)
        jeu = charger_jeu(chemin if chemin.is_absolute() else RACINE / chemin)
        questions += questions_depuis_jeu(jeu)
        empreintes_jeux[jeu.nom] = jeu.empreinte[:12]

    # 1. Recherche faite une seule fois, avec le plus grand k du plan : chaque
    #    variante prend les k premiers passages, dans le même ordre.
    passages = PassageStore(cfg.stockage.dossier, cfg.decoupage.identifiant).lire_tous()
    revision = resoudre_revision(cfg.embeddings.modele, cfg.embeddings.revision)
    index, meta_index = charger_index_a_jour(passages, cfg, revision)
    moteur = MoteurRecherche(
        index, passages, charger_encodeur(cfg.embeddings, revision), cfg.embeddings
    )
    k_max = max(v.k for v in plan.variantes)
    retrouves = {
        q.identifiant: [r.passage for r in moteur.rechercher(q.texte, k_max)] for q in questions
    }
    versions = {nom: charger_version(nom) for nom in {v.version_prompt for v in plan.variantes}}
    print(f"{len(questions)} questions · {len(plan.variantes)} variante(s) · plan {plan.nom}\n")

    # 2. Chaque variante.
    resultats = []
    for variante in plan.variantes:
        print(f"Variante {variante.nom} ({variante.modele})…", flush=True)
        prompts = []
        for q in questions:
            langue, _ = langue_question(q.texte, g.langue_defaut)
            prompts.append(
                (
                    q,
                    construire_prompt(
                        q.texte,
                        retrouves[q.identifiant][: variante.k],
                        langue,
                        versions[variante.version_prompt],
                    ),
                )
            )
        reglages = {
            "modele": variante.modele,
            # La mesure compare des modèles : l'empreinte attendue du modèle retenu
            # ne s'applique pas ici ; chaque empreinte est relevée dans le rapport.
            "empreinte_attendue": None,
            "reflexion": variante.reflexion_ollama,
            "num_gpu": variante.num_gpu,
        }
        resultat = mesurer_modele(OllamaGenerateur(g.model_copy(update=reglages)), prompts)
        # Un modèle sans mode de réflexion refuse le paramètre « think » : on le
        # mesure alors sans ce paramètre, et on le signale.
        if variante.reflexion_ollama is not None and "think" in resultat.get("erreur", "").lower():
            reglages["reflexion"] = None
            resultat = mesurer_modele(OllamaGenerateur(g.model_copy(update=reglages)), prompts)
            resultat["reflexion_refusee"] = True
        resultat["variante"] = variante.nom
        resultat["alertes"] = alertes(resultat, variante)
        resultats.append(resultat)

        if "erreur" in resultat:
            print(f"  erreur : {resultat['erreur']}")
            continue
        s = resultat["synthese"]
        print(
            f"  latence médiane {s['latence_mediane_s']} s, p95 {s['latence_p95_s']} s, "
            f"max {s['latence_max_s']} s · "
            f"premier mot {s['premier_mot_median_s']} s · "
            f"chargement {resultat['chargement_s']} s · "
            f"GPU {resultat['taille_gpu']} · réflexion {s['reflexion_caracteres_moyen']} car."
        )
        print(
            f"  bonne langue {s['bonne_langue']}/{s['reponses_dans_corpus']} · langues mélangées "
            f"{s['reponses_langues_melangees']} · éléments manquants {s['elements_manquants']} · "
            f"abstentions hors corpus {s['abstentions_hors_corpus']}/{s['questions_hors_corpus']}"
        )
        for alerte in resultat["alertes"]:
            print(f"  ALERTE : {alerte}")

    # 3. Rapport.
    contexte = {
        "plan": plan.nom,
        "description": plan.description,
        "date": datetime.now().isoformat(timespec="seconds"),
        "num_ctx": g.num_ctx,
        "keep_alive": g.keep_alive,
        "index": f"{meta_index['modele']} {meta_index['revision'][:10]}",
        "prompts": ", ".join(
            f"{v.version} (système {v.empreinte_systeme[:12]}, gabarit {v.empreinte_gabarit[:12]})"
            for v in versions.values()
        ),
        "options": g.options_ollama(),
        "questions": len(questions),
        "jeux": empreintes_jeux,
        "variantes": [v.model_dump() for v in plan.variantes],
    }
    dossier = args.sortie / f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-{plan.nom}"
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "resultats.json").write_text(
        json.dumps({"contexte": contexte, "resultats": resultats}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    (dossier / "rapport.md").write_text(rapport_markdown(resultats, contexte), encoding="utf-8")
    print(f"\nRapport : {dossier / 'rapport.md'}")
    return 0 if all("erreur" not in r for r in resultats) else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except LLMIndisponible as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        sys.exit(2)

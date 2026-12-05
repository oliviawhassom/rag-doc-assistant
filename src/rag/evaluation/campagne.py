"""Une évaluation complète : exécution, fichiers produits, rapport (EF22, EF26, D26).

Dossier produit (``rapports/eval/<date>-<jeu>/``) :

- ``resultats.json`` : contexte (configuration, versions, empreintes, graine) et
  détail de chaque question ; c'est la source de tout le reste ;
- ``notation.csv`` : les éléments à noter à la main (jamais écrasé s'il existe) ;
- ``notation.md`` : la fiche lisible qui accompagne le CSV ;
- ``rapport.md`` : le rapport, régénéré par ``rag eval --rapport <dossier>`` à
  chaque avancée de la notation, sans relancer le LLM.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

from rag.evaluation.juge import bilan_juge
from rag.evaluation.metriques import (
    avancement_notation,
    calculer,
    courbe,
    ecrire_notation,
    lignes_notation,
    lire_notation,
    par_groupe,
)
from rag.evaluation.rapport_eval import rapport_markdown
from rag.generation.analyse import phrases_factuelles

RACINE = Path(__file__).resolve().parents[3]


def commit_git() -> str | None:
    """Commit du dépôt, si git est disponible (reproductibilité, section 7.3)."""
    try:
        sortie = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=RACINE,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=5,
            check=True,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    return sortie.stdout.strip() or None


def ecrire_execution(dossier: Path, contexte: dict[str, Any], execution: dict[str, Any]) -> None:
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / "resultats.json").write_text(
        json.dumps({"contexte": contexte, **execution}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    notation = dossier / "notation.csv"
    if not notation.exists():
        ecrire_notation(notation, lignes_notation(execution["details"]))


def recalculer_affirmations(details: list[dict[str, Any]]) -> None:
    """Redécoupe les affirmations depuis le texte brut du LLM, avec l'analyse actuelle.

    Une correction du découpage en phrases (D28) s'applique ainsi aux évaluations
    déjà faites, sans relancer le LLM ; ``resultats.json`` reste tel qu'enregistré.
    """
    for d in details:
        llm = d.get("llm") or {}
        texte = llm.get("texte_retenu", llm.get("texte_brut"))
        if d.get("statut_llm") == "repondu" and texte:
            d["affirmations"] = [
                {"numero": n, "phrase": phrase, "cite": list(numeros)}
                for n, (phrase, numeros) in enumerate(phrases_factuelles(texte), start=1)
            ]


def produire_rapport(dossier: Path) -> dict[str, Any]:
    """(Re)calcule les métriques depuis resultats.json et notation.csv ; écrit rapport.md."""
    donnees = json.loads((dossier / "resultats.json").read_text(encoding="utf-8"))
    contexte = donnees["contexte"]
    contexte["dossier"] = dossier.as_posix()
    details = donnees["details"]
    recalculer_affirmations(details)
    notation = dossier / "notation.csv"
    notes = lire_notation(notation) if notation.exists() else {}
    seuil = contexte["seuil_abstention"]
    graine = contexte["graine"]
    m = calculer(details, seuil, notes, graine)
    groupes = {
        "type": par_groupe(details, seuil, notes, "type", graine),
        "langue": par_groupe(details, seuil, notes, "langue", graine),
    }
    points = courbe(details, seuil, notes, graine)
    avancement = avancement_notation(lignes_notation(details), notes)
    juge = bilan_juge(dossier)
    (dossier / "rapport.md").write_text(
        rapport_markdown(donnees, m, groupes, points, avancement, contexte, juge), encoding="utf-8"
    )
    (dossier / "metriques.json").write_text(
        json.dumps(
            {
                "metriques": m,
                "groupes": groupes,
                "courbe": points,
                "notation": avancement,
                "juge": juge,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    return {"metriques": m, "avancement": avancement, "juge": juge}

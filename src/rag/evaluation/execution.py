"""Exécution d'un jeu de questions par la chaîne de réponse (EF22, D26).

Chaque question passe par la même chaîne que ``rag ask`` (``repondre``), avec une
seule différence : **la règle du score est appliquée après coup**. Le LLM répond
donc à toutes les questions, et le score du meilleur passage est relevé. Comme la
règle s'applique avant tout appel au LLM et que la génération est déterministe
(température 0, graine fixe), le résultat au seuil de la configuration est
exactement celui de ``rag ask`` ; on obtient en plus, sans relancer le LLM, la
courbe sur plusieurs seuils (section 7.4).

Latence. Une question de chauffe charge le modèle en mémoire ; elle n'est pas
comptée, et son temps de chargement est rapporté à part (comme en série 2, D19).
Pour une question écartée par la règle du score, la latence retenue est celle de
la recherche seule, puisque ``rag ask`` n'aurait pas appelé le LLM.
"""

from __future__ import annotations

import time
from collections.abc import Callable
from typing import Any

from rag.config import Config
from rag.evaluation.jeu import Jeu
from rag.evaluation.rappel import Recherche, evaluer_question
from rag.generation.analyse import phrases_factuelles, phrases_hors_langue
from rag.generation.chaine import Resultat, repondre
from rag.generation.langue import detecter_langue
from rag.generation.llm import Generateur, LLMIndisponible
from rag.generation.prompt import VersionPrompt, construire_prompt
from rag.models import Passage

QUESTION_CHAUFFE = "What is a Pod?"


def _chauffer(
    cfg: Config, rechercher: Recherche, generateur: Generateur, version: VersionPrompt
) -> dict[str, Any]:
    """Charge le modèle en mémoire avant les mesures ; non comptée."""
    passages = [p for p, _ in rechercher(QUESTION_CHAUFFE, cfg.recherche.k)]
    prompt = construire_prompt(QUESTION_CHAUFFE, passages, "en", version)
    debut = time.perf_counter()
    try:
        r = generateur.generer(prompt)
    except LLMIndisponible as exc:
        return {"erreur": str(exc), "duree_s": round(time.perf_counter() - debut, 3)}
    return {
        "duree_s": round(time.perf_counter() - debut, 3),
        "chargement_s": r.durees.get("chargement"),
    }


def executer(
    jeu: Jeu,
    cfg: Config,
    rechercher: Recherche,
    generateur: Generateur,
    version: VersionPrompt,
    noms: dict[str, str],
    progression: Callable[[int, int, dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    """Pose chaque question ; renvoie la chauffe et le détail de chaque question."""
    sans_seuil = cfg.model_copy(
        update={"recherche": cfg.recherche.model_copy(update={"seuil_abstention": 0.0})}
    )
    chauffe = _chauffer(cfg, rechercher, generateur, version)
    details = []
    for i, q in enumerate(jeu.questions, start=1):
        trouves = list(rechercher(q.question, cfg.recherche.k))
        recherche = evaluer_question(q, trouves)

        def recherche_figee(
            _q: str, _k: int, t: list[tuple[Passage, float]] = trouves
        ) -> list[tuple[Passage, float]]:
            return t

        r = repondre(q.question, sans_seuil, recherche_figee, generateur, version, noms)
        detail = _detail(q.question_id, q.type, q.langue, recherche, r, trouves)
        details.append(detail)
        if progression:
            progression(i, len(jeu.questions), detail)
    return {"chauffe": chauffe, "details": details}


def _detail(
    question_id: str,
    type_: str,
    langue: str,
    recherche: dict[str, Any],
    r: Resultat,
    trouves: list[tuple[Passage, float]],
) -> dict[str, Any]:
    llm = r.llm or {}
    texte = llm.get("texte_retenu", llm.get("texte_brut", "")) if r.statut == "repondu" else ""
    langue_reponse = detecter_langue(r.reponse) if r.statut == "repondu" else None
    return {
        "question_id": question_id,
        "type": type_,
        "langue": langue,
        "question": r.question,
        # Recherche (comme scripts/mesurer_rappel.py)
        "rang": recherche["rang"],
        "rangs_sources": recherche["rangs_sources"],
        "sources": recherche["sources"],
        "score_premier": recherche["score_premier"],
        "passages": recherche["passages"],
        # Réponse, sans la règle du score (appliquée après coup)
        "statut_llm": r.statut,
        "reponse": r.reponse,
        "raison_abstention": r.raison_abstention,
        "erreur": r.erreur,
        "citations": r.citations,
        # Texte complet des passages cités : la fiche de notation le montre en entier.
        "textes_cites": {str(c["numero"]): trouves[c["numero"] - 1][0].texte for c in r.citations},
        "controles": r.controles,
        "langue_reponse": langue_reponse,
        "phrases_hors_langue": phrases_hors_langue(r.reponse, r.langue) if langue_reponse else [],
        # Affirmations à noter : phrases du texte brut, avec les numéros qu'elles citent
        "affirmations": [
            {"numero": n, "phrase": phrase, "cite": list(numeros)}
            for n, (phrase, numeros) in enumerate(phrases_factuelles(texte), start=1)
        ],
        "latence_ms": r.latence_ms,
        "durees_ms": r.durees_ms,
        "llm": r.llm,
    }


def statut_au_seuil(detail: dict[str, Any], seuil: float) -> str:
    """Statut qu'aurait donné ``rag ask`` avec ce seuil de score."""
    score = detail["score_premier"]
    if score is None or score < seuil:
        return "abstention"
    return str(detail["statut_llm"])


def latence_au_seuil(detail: dict[str, Any], seuil: float) -> int:
    if statut_au_seuil(detail, seuil) == "abstention" and (
        detail["score_premier"] is None or detail["score_premier"] < seuil
    ):
        return int(detail["durees_ms"].get("recherche", 0))
    return int(detail["latence_ms"])

"""Chaîne de réponse : de la question à la réponse citée (EF15–EF18, EF20, D23).

Étapes, dans l'ordre :

1. Contrôle de la question : vide, ou plus longue que
   ``recherche.question_max_caracteres`` (ENF10) → ``QuestionInvalide``.
2. Langue de la question, détectée par le code (EF20) ; langue par défaut si
   la détection est incertaine.
3. Recherche des k passages.
4. Première règle d'abstention (EF18) : le meilleur score est sous
   ``recherche.seuil_abstention`` → abstention, sans appeler le LLM.
5. Génération. Toute panne (Ollama arrêté, délai dépassé, réponse vide, prompt
   trop long, modèle aux poids inattendus, mode local violé) donne le statut
   ``erreur``, avec un message clair et aucune réponse (ENF14).
6. Seconde règle d'abstention : le modèle écrit le marqueur, ou dit que les
   passages ne contiennent pas l'information sans citer aucun passage valide
   (abstention implicite, D23).
7. Réponse : les numéros ``[n]`` deviennent ``[fichier, section]`` ou
   ``[fichier, p. n]`` (EF16, D14) ; les citations invalides sont retirées et
   comptées ; les phrases sans citation sont comptées (contrôle d'EF16).

Les messages d'abstention sont fixes, jamais générés par le LLM (D15).

Le résultat suit le format de la section 6.2 (``statut``, ``reponse``,
``citations``, ``passages_retrouves``, ``latence_ms``, ``version_config``,
``version_prompt``), avec en plus le statut ``erreur`` et les informations du
journal (raison de l'abstention, contrôles, modèle, empreintes).
"""

from __future__ import annotations

import time
from collections import Counter
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from pathlib import PurePosixPath
from typing import Any, Literal

from rag.chunking import chemin_affiche
from rag.config import Config
from rag.generation.analyse import (
    abstention_implicite,
    contient_marqueur,
    convertir_citations,
    extraire_citations,
    phrases_sans_citation,
    retirer_phrases_sans_citation,
)
from rag.generation.langue import Langue, langue_question
from rag.generation.llm import (
    ContexteInsuffisant,
    Generateur,
    LLMIndisponible,
    ModeLocalViole,
    ReponseLLM,
)
from rag.generation.prompt import VersionPrompt, construire_prompt
from rag.models import Document, Passage

MESSAGES_ABSTENTION: dict[Langue, str] = {
    "fr": "Information introuvable dans le corpus",
    "en": "Information not found in the corpus",
}
LONGUEUR_EXTRAIT = 300

Statut = Literal["repondu", "abstention", "erreur"]
# Une recherche : (question, k) -> passages classés, avec leur score.
Recherche = Callable[[str, int], Sequence[tuple[Passage, float]]]


class QuestionInvalide(ValueError):
    """Question vide ou trop longue (ENF10) : refusée avant toute recherche."""


@dataclass
class Resultat:
    question: str
    langue: Langue
    langue_detectee: bool
    statut: Statut
    reponse: str
    citations: list[dict[str, Any]] = field(default_factory=list)
    passages_retrouves: list[dict[str, Any]] = field(default_factory=list)
    latence_ms: int = 0
    durees_ms: dict[str, int] = field(default_factory=dict)
    version_config: str = ""
    version_prompt: str = ""
    raison_abstention: dict[str, Any] | None = None
    erreur: str | None = None
    controles: dict[str, Any] = field(default_factory=dict)
    llm: dict[str, Any] | None = None

    def format_api(self) -> dict[str, Any]:
        """Le format de la section 6.2, plus les champs propres au projet."""
        return {
            "statut": self.statut,
            "reponse": self.reponse,
            "citations": self.citations,
            "passages_retrouves": [
                {"passage_id": p["passage_id"], "score": p["score"]}
                for p in self.passages_retrouves
            ],
            "latence_ms": self.latence_ms,
            "version_config": self.version_config,
            "version_prompt": self.version_prompt,
            "langue": self.langue,
            "raison_abstention": self.raison_abstention,
            "erreur": self.erreur,
            "controles": self.controles,
        }


# --- Noms affichés -------------------------------------------------------------------------------


def noms_affiches(documents: Sequence[Document]) -> dict[str, str]:
    """document_id -> nom court pour les citations : le nom du fichier, ou
    « dossier/nom » quand plusieurs fichiers portent le même nom (``_index.md``)."""
    chemins = {d.document_id: PurePosixPath(d.nom_fichier.replace("\\", "/")) for d in documents}
    doublons = Counter(c.name for c in chemins.values())
    noms = {}
    for document_id, chemin in chemins.items():
        if doublons[chemin.name] > 1 and len(chemin.parts) > 1:
            noms[document_id] = f"{chemin.parent.name}/{chemin.name}"
        else:
            noms[document_id] = chemin.name
    return noms


def etiquette(passage: Passage, nom: str) -> str:
    """« fichier, section » (Markdown) ou « fichier, p. n » (PDF), EF16."""
    if passage.titre_section:
        return f"{nom}, {chemin_affiche(passage.titre_section)}"
    if passage.page_debut == passage.page_fin:
        return f"{nom}, p. {passage.page_debut}"
    return f"{nom}, p. {passage.page_debut}-{passage.page_fin}"


def _extrait(texte: str) -> str:
    extrait = " ".join(texte.split())
    return extrait if len(extrait) <= LONGUEUR_EXTRAIT else extrait[:LONGUEUR_EXTRAIT] + "…"


# --- La chaîne -----------------------------------------------------------------------------------


def _ms(secondes: float) -> int:
    return round(secondes * 1000)


def repondre(
    question: str,
    cfg: Config,
    rechercher: Recherche,
    generateur: Generateur,
    version: VersionPrompt,
    noms: dict[str, str],
) -> Resultat:
    debut = time.perf_counter()
    q = question.strip()
    if not q:
        raise QuestionInvalide("question vide")
    maximum = cfg.recherche.question_max_caracteres
    if len(q) > maximum:
        raise QuestionInvalide(
            f"question trop longue : {len(q)} caractères, {maximum} au plus (ENF10)"
        )

    langue, detectee = langue_question(q, cfg.generation.langue_defaut)
    resultat = Resultat(
        question=q,
        langue=langue,
        langue_detectee=detectee,
        statut="abstention",
        reponse=MESSAGES_ABSTENTION[langue],
        version_config=cfg.version,
        version_prompt=version.version,
    )

    def terminer() -> Resultat:
        resultat.latence_ms = _ms(time.perf_counter() - debut)
        return resultat

    # Recherche.
    t = time.perf_counter()
    trouves = list(rechercher(q, cfg.recherche.k))
    resultat.durees_ms["recherche"] = _ms(time.perf_counter() - t)
    resultat.passages_retrouves = [
        {
            "rang": rang,
            "passage_id": p.passage_id,
            "document_id": p.document_id,
            "source": etiquette(p, noms.get(p.document_id, p.document_id)),
            "score": round(score, 4),
        }
        for rang, (p, score) in enumerate(trouves, start=1)
    ]

    # Première règle : le score.
    seuil = cfg.recherche.seuil_abstention
    meilleur = trouves[0][1] if trouves else None
    if meilleur is None or meilleur < seuil:
        resultat.raison_abstention = {
            "regle": "score",
            "score": round(meilleur, 4) if meilleur is not None else None,
            "seuil": seuil,
        }
        return terminer()

    # Génération.
    passages = [p for p, _ in trouves]
    prompt = construire_prompt(q, passages, langue, version)
    t = time.perf_counter()
    try:
        reponse_llm = generateur.generer(prompt)
    except (LLMIndisponible, ContexteInsuffisant, ModeLocalViole) as exc:
        resultat.durees_ms["generation"] = _ms(time.perf_counter() - t)
        resultat.statut = "erreur"
        resultat.reponse = ""
        resultat.erreur = str(exc)
        return terminer()
    resultat.durees_ms["generation"] = _ms(time.perf_counter() - t)
    resultat.llm = _infos_llm(reponse_llm)

    # Seconde règle : le modèle juge les passages insuffisants.
    texte = reponse_llm.texte
    citations = extraire_citations(texte, len(passages))
    if contient_marqueur(texte):
        resultat.raison_abstention = {"regle": "modele", "forme": "marqueur", "texte": texte}
        return terminer()
    if not citations.valides and abstention_implicite(texte):
        resultat.raison_abstention = {"regle": "modele", "forme": "implicite", "texte": texte}
        return terminer()

    # D35 : les phrases sans citation sont retirées si la configuration le demande.
    retirees: list[str] = []
    if cfg.generation.phrases_sans_citation == "retirer":
        texte, retirees = retirer_phrases_sans_citation(texte)
        if retirees:
            resultat.llm["texte_retenu"] = texte

    # Réponse citée.
    etiquettes = {
        i: etiquette(p, noms.get(p.document_id, p.document_id))
        for i, p in enumerate(passages, start=1)
    }
    resultat.statut = "repondu"
    resultat.reponse = convertir_citations(texte, etiquettes)
    resultat.citations = [
        {
            "numero": n,
            "document_id": passages[n - 1].document_id,
            "nom_fichier": noms.get(passages[n - 1].document_id, passages[n - 1].document_id),
            "section": passages[n - 1].titre_section,
            "page": passages[n - 1].page_debut,
            "passage_id": passages[n - 1].passage_id,
            "extrait": _extrait(passages[n - 1].texte),
        }
        for n in citations.valides
    ]
    sans_citation = phrases_sans_citation(texte)
    resultat.controles = {
        "citations_valides": len(citations.valides),
        "citations_invalides": list(citations.invalides),
        "phrases_sans_citation": sans_citation,
        "phrases_retirees": retirees,
        "tronquee": reponse_llm.tronquee,
    }
    return terminer()


def _infos_llm(r: ReponseLLM) -> dict[str, Any]:
    return {
        "modele": r.modele,
        "empreinte_modele": r.empreinte_modele,
        "tokens_prompt": r.tokens_prompt,
        "tokens_generes": r.tokens_generes,
        "duree_s": round(r.duree_s, 3),
        # Durées internes d'Ollama : un « chargement » de plusieurs secondes signale une
        # question posée alors que le modèle n'était pas en mémoire (démarrage à froid).
        "durees_ollama_s": r.durees,
        "premier_mot_s": round(r.premier_mot_s, 3) if r.premier_mot_s is not None else None,
        "fin": r.fin,
        "texte_brut": r.texte,
    }

"""Chaîne de réponse (module 4b, D23) : recherche et LLM factices, chaque chemin testé."""

from __future__ import annotations

from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

import pytest

from rag.config import Config, StockageConfig
from rag.generation import LLMIndisponible, ReponseLLM, charger_version
from rag.generation.analyse import (
    abstention_implicite,
    convertir_citations,
    phrases_sans_citation,
)
from rag.generation.chaine import (
    MESSAGES_ABSTENTION,
    QuestionInvalide,
    etiquette,
    noms_affiches,
    repondre,
)
from rag.generation.prompt import PromptConstruit
from rag.models import Document, Passage

VERSION = charger_version("p2")


def _passage(
    i: int, section: str | None = "Writing a CronJob spec > Concurrency policy"
) -> Passage:
    return Passage(
        passage_id=f"doc_a_c{i:04d}",
        document_id="doc_a",
        page_debut=1,
        page_fin=1,
        titre_section=section,
        texte=f"Texte du passage {i}. Forbid skips the new run.",
        nb_tokens=10,
        config_decoupage="c",
    )


PASSAGES = [_passage(1), _passage(2, "Writing a CronJob spec > Jobs history limits")]
NOMS = {"doc_a": "cron-jobs.md"}


def _cfg(tmp_path: Path, **recherche: object) -> Config:
    cfg = Config(version="v-test", stockage=StockageConfig(dossier=tmp_path / "store"))
    if recherche:
        cfg = cfg.model_copy(update={"recherche": cfg.recherche.model_copy(update=recherche)})
    return cfg


def _recherche(score: float = 0.9) -> object:
    def rechercher(question: str, k: int) -> Sequence[tuple[Passage, float]]:
        return [(p, score - 0.01 * i) for i, p in enumerate(PASSAGES[:k])]

    return rechercher


class LLMFactice:
    def __init__(self, texte: str = "", erreur: Exception | None = None, fin: str = "stop"):
        self.texte, self.erreur, self.fin = texte, erreur, fin
        self.prompts: list[PromptConstruit] = []

    def generer(self, prompt: PromptConstruit) -> ReponseLLM:
        self.prompts.append(prompt)
        if self.erreur:
            raise self.erreur
        return ReponseLLM(self.texte, "qwen3.5:4b", "sha256:d8b0", 900, 40, 12.0, fin=self.fin)


def _repondre(
    tmp_path: Path, question: str, llm: LLMFactice, score: float = 0.9, **reglages: object
):  # type: ignore[no-untyped-def]
    return repondre(question, _cfg(tmp_path, **reglages), _recherche(score), llm, VERSION, NOMS)  # type: ignore[arg-type]


# --- Réponse citée -------------------------------------------------------------------------------


def test_reponse_citee_convertie(tmp_path: Path) -> None:
    llm = LLMFactice("With Forbid, the CronJob skips the new run [1]. It keeps history [2, 7].")
    r = _repondre(tmp_path, "What does the Forbid concurrency policy do?", llm)
    assert r.statut == "repondu" and r.langue == "en"
    assert r.reponse == (
        "With Forbid, the CronJob skips the new run "
        "[cron-jobs.md, Writing a CronJob spec > Concurrency policy]. It keeps history "
        "[cron-jobs.md, Writing a CronJob spec > Jobs history limits]."
    )
    assert [c["passage_id"] for c in r.citations] == ["doc_a_c0001", "doc_a_c0002"]
    assert r.citations[0]["nom_fichier"] == "cron-jobs.md"
    assert r.citations[0]["extrait"].startswith("Texte du passage 1.")
    assert r.controles["citations_invalides"] == [7], "citation [7] retirée mais comptée"
    assert r.controles["phrases_sans_citation"] == []
    assert r.version_prompt == "p2" and r.version_config == "v-test"
    assert set(r.durees_ms) == {"recherche", "generation"}
    api = r.format_api()
    assert api["passages_retrouves"] == [
        {"passage_id": "doc_a_c0001", "score": 0.9},
        {"passage_id": "doc_a_c0002", "score": 0.89},
    ]
    assert set(api) >= {"statut", "reponse", "citations", "latence_ms", "version_prompt"}


def test_question_francaise_message_et_prompt_en_francais(tmp_path: Path) -> None:
    llm = LLMFactice("La politique Forbid saute la nouvelle exécution [1].")
    r = _repondre(tmp_path, "Que fait la politique Forbid d'un CronJob ?", llm)
    assert r.langue == "fr" and r.statut == "repondu"
    assert "Answer in French" in llm.prompts[0].message


def test_phrases_sans_citation_comptees_sans_bloquer(tmp_path: Path) -> None:
    llm = LLMFactice("The CronJob skips the run [1]. Kubernetes is a very popular platform today.")
    r = _repondre(tmp_path, "What does Forbid do?", llm)
    assert r.statut == "repondu"
    assert r.controles["phrases_sans_citation"] == ["Kubernetes is a very popular platform today."]


# --- Abstentions ---------------------------------------------------------------------------------


def test_abstention_par_le_score_sans_appeler_le_llm(tmp_path: Path) -> None:
    llm = LLMFactice("ne doit pas être appelé [1]")
    r = _repondre(tmp_path, "What is the capital city of Australia?", llm, score=0.75)
    assert r.statut == "abstention"
    assert r.reponse == MESSAGES_ABSTENTION["en"]
    assert r.raison_abstention == {"regle": "score", "score": 0.75, "seuil": 0.8}
    assert llm.prompts == [], "le LLM n'est pas appelé"
    assert r.citations == []


def test_question_francaise_reelle_au_dessus_du_seuil(tmp_path: Path) -> None:
    """Cas réel (D24) : « Que fait la politique de concurrence Forbid d'un CronJob ? »
    obtient 0,8385 avec e5 ; le seuil ne doit pas la refuser."""
    llm = LLMFactice("Forbid saute la nouvelle exécution [1].")
    r = _repondre(
        tmp_path, "Que fait la politique de concurrence Forbid d'un CronJob ?", llm, 0.8385
    )
    assert r.statut == "repondu"


def test_seuil_zero_desactive_la_regle(tmp_path: Path) -> None:
    llm = LLMFactice("Forbid skips the run [1].")
    r = _repondre(tmp_path, "What does Forbid do?", llm, score=0.10, seuil_abstention=0.0)
    assert r.statut == "repondu"


@pytest.mark.parametrize(
    "texte",
    [
        "INTROUVABLE_DANS_LES_PASSAGES",
        "The provided passages do not contain this.\n[INTROUVABLE_DANS_LES_PASSAGES]",
        "**Réponse :** `introuvable dans les passages`.",
    ],
)
def test_abstention_par_le_marqueur(tmp_path: Path, texte: str) -> None:
    r = _repondre(tmp_path, "Comment configurer Istio ?", LLMFactice(texte))
    assert r.statut == "abstention"
    assert r.reponse == "Information introuvable dans le corpus"
    assert r.raison_abstention is not None
    assert r.raison_abstention["regle"] == "modele"
    assert r.raison_abstention["forme"] == "marqueur"


def test_abstention_implicite_sans_citation(tmp_path: Path) -> None:
    """Cas observé chez qwen (série 2b) : la phrase dit que l'information manque."""
    texte = "L'information sur le prix mensuel n'est pas disponible dans les passages fournis."
    r = _repondre(tmp_path, "Quel est le prix mensuel d'un cluster ?", LLMFactice(texte))
    assert r.statut == "abstention"
    assert r.raison_abstention is not None and r.raison_abstention["forme"] == "implicite"
    assert r.reponse == "Information introuvable dans le corpus"


def test_reponse_citee_qui_signale_un_manque_reste_une_reponse(tmp_path: Path) -> None:
    texte = "A CronJob creates Jobs [1]. The passages do not specify the default history limit."
    r = _repondre(tmp_path, "What does a CronJob create?", LLMFactice(texte))
    assert r.statut == "repondu", "une citation valide : ce n'est pas une abstention"


# --- Erreurs et refus ----------------------------------------------------------------------------


def test_panne_du_llm_statut_erreur_sans_reponse(tmp_path: Path) -> None:
    llm = LLMFactice(erreur=LLMIndisponible("Ollama ne répond pas sur http://localhost:11434"))
    r = _repondre(tmp_path, "What does Forbid do?", llm)
    assert r.statut == "erreur"
    assert r.reponse == "" and r.citations == []
    assert r.erreur is not None and "Ollama ne répond pas" in r.erreur
    assert r.passages_retrouves, "les passages restent journalisés"


@pytest.mark.parametrize(("question", "motif"), [("   ", "vide"), ("x" * 1001, "trop longue")])
def test_question_refusee(tmp_path: Path, question: str, motif: str) -> None:
    llm = LLMFactice("jamais")
    with pytest.raises(QuestionInvalide, match=motif):
        _repondre(tmp_path, question, llm)
    assert llm.prompts == []


def test_question_de_1000_caracteres_acceptee(tmp_path: Path) -> None:
    r = _repondre(tmp_path, "What does Forbid do? " + "x" * 979, LLMFactice("Forbid [1]."))
    assert r.statut == "repondu"


def test_reponse_tronquee_signalee(tmp_path: Path) -> None:
    r = _repondre(tmp_path, "What does Forbid do?", LLMFactice("Forbid skips [1]", fin="length"))
    assert r.controles["tronquee"] is True


# --- Noms, étiquettes, conversion, EF16 ----------------------------------------------------------


def _document(document_id: str, nom: str) -> Document:
    return Document(
        document_id=document_id,
        nom_fichier=nom,
        source_url="",
        licence="",
        empreinte="0" * 64,
        nb_pages=1,
        date_ingestion=datetime(2026, 11, 29, tzinfo=UTC),
    )


def test_noms_affiches_distinguent_les_index() -> None:
    noms = noms_affiches(
        [
            _document("a", "en/concepts/workloads/pods/_index.md"),
            _document("b", "en/concepts/services-networking/_index.md"),
            _document("c", "en/concepts/workloads/controllers/cron-jobs.md"),
            _document("d", "manuel.pdf"),
        ]
    )
    assert noms == {
        "a": "pods/_index.md",
        "b": "services-networking/_index.md",
        "c": "cron-jobs.md",
        "d": "manuel.pdf",
    }


def test_etiquettes_section_et_page() -> None:
    long = "Writing a Deployment Spec > Strategy > Rolling Update Deployment > Max Surge"
    assert etiquette(_passage(1, long), "deployment.md") == (
        "deployment.md, … > Rolling Update Deployment > Max Surge"
    )
    pdf = _passage(1, None).model_copy(update={"page_debut": 3, "page_fin": 4})
    assert etiquette(pdf, "manuel.pdf") == "manuel.pdf, p. 3-4"


def test_convertir_citations() -> None:
    etiquettes = {1: "a.md, S", 2: "b.md, T"}
    assert convertir_citations("A [1]. B [2, 9][2], c [1][1]. D [9]. E [1] [1].", etiquettes) == (
        "A [a.md, S]. B [b.md, T], c [a.md, S]. D. E [a.md, S]."
    )


def test_convertir_ne_touche_ni_au_code_ni_a_la_typographie() -> None:
    texte = "Pour l'activer : [1]\n```yaml\nspec:\n  concurrencyPolicy: Forbid\n```"
    assert convertir_citations(texte, {1: "a.md, S"}) == (
        "Pour l'activer : [a.md, S]\n```yaml\nspec:\n  concurrencyPolicy: Forbid\n```"
    )


def test_phrases_sans_citation_hors_code_et_listes() -> None:
    texte = (
        "To create a Pod, run the following command:\n```shell\nkubectl apply -f pod.yaml\n"
        "```\n[1]\n\nPods are generally not created directly [1]. "
        "This sentence has no citation at all.\n*   `BestEffort`\n*   `Burstable` [2]"
    )
    assert phrases_sans_citation(texte) == ["This sentence has no citation at all."]


@pytest.mark.parametrize(
    ("texte", "attendu"),
    [
        ("The passages do not specify the maximum number of nodes.", True),
        ("Les passages fournis ne contiennent pas cette information.", True),
        ("A Secret does not contain plain text by default [1].", False),
    ],
)
def test_abstention_implicite(texte: str, attendu: bool) -> None:
    assert abstention_implicite(texte) is attendu


@pytest.mark.parametrize(
    "texte",
    [
        "Il n'est pas possible de répondre à cette question en utilisant les passages fournis. "
        "Les textes mentionnent des outils comme kubeadm et kubectl, mais ne contiennent aucune "
        "information sur la configuration de Jenkins.",
        "I cannot answer this question from the passages.",
        "The passages contain no information about Jenkins.",
    ],
)
def test_abstention_implicite_formes_observees_en_demo(tmp_path: Path, texte: str) -> None:
    """D29 : refus écrits sans marqueur ni citation → message fixe (question Jenkins)."""
    assert abstention_implicite(texte)
    r = _repondre(tmp_path, "Comment configurer Jenkins ?", LLMFactice(texte))
    assert r.statut == "abstention"
    assert r.reponse == MESSAGES_ABSTENTION["fr"]


def test_filtre_des_phrases_sans_citation(tmp_path: Path) -> None:
    """D35 : avec phrases_sans_citation: retirer, la réponse affichée n'a plus que du cité."""
    texte = "Forbid prevents concurrent runs of the same CronJob.\nThe new run is skipped [1]."
    cfg = _cfg(tmp_path)
    cfg = cfg.model_copy(
        update={
            "generation": cfg.generation.model_copy(update={"phrases_sans_citation": "retirer"})
        }
    )
    r = repondre("What does Forbid do?", cfg, _recherche(), LLMFactice(texte), VERSION, NOMS)  # type: ignore[arg-type]
    assert r.statut == "repondu"
    assert "prevents concurrent" not in r.reponse and "skipped" in r.reponse
    assert r.controles["phrases_retirees"] == [
        "Forbid prevents concurrent runs of the same CronJob."
    ]
    assert r.llm is not None and r.llm["texte_retenu"] == "The new run is skipped [1]."
    garde = _repondre(tmp_path, "What does Forbid do?", LLMFactice(texte))
    assert "prevents concurrent" in garde.reponse and garde.controles["phrases_retirees"] == []

"""Mesure des variantes (D13, D19) : logique testée avec un générateur factice."""

from __future__ import annotations

import dataclasses
from pathlib import Path
from typing import Any

import pytest
from pydantic import ValidationError

from rag.evaluation import charger_jeu
from rag.generation import LLMIndisponible, ReponseLLM, charger_version, construire_prompt
from rag.generation.analyse import abstention_implicite
from rag.generation.prompt import PromptConstruit
from rag.mesure_llm import (
    QUESTIONS_MESURE,
    Plan,
    Variante,
    alertes,
    charger_plan,
    mesurer_modele,
    questions_depuis_jeu,
    rapport_markdown,
    synthese,
)
from rag.models import Passage

RACINE = Path(__file__).resolve().parent.parent

PASSAGE = Passage(
    passage_id="d_c0000",
    document_id="d",
    page_debut=1,
    page_fin=1,
    titre_section="S",
    texte="Create a Pod with kubectl apply.",
    nb_tokens=7,
    config_decoupage="c",
)


def _prompts() -> list[tuple[Any, PromptConstruit]]:
    v = charger_version("p1")
    return [(q, construire_prompt(q.texte, [PASSAGE], q.langue, v)) for q in QUESTIONS_MESURE]


class GenerateurFactice:
    """Répond dans la langue demandée ; s'abstient hors corpus ; options de défauts."""

    def __init__(
        self,
        absent: bool = False,
        cache: bool = False,
        melange: bool = False,
        reflexion: int = 0,
        rechargement: bool = False,
        tronquee: bool = False,
        gpu: int = 0,
    ) -> None:
        self.modele = "factice:4b"
        self._absent = absent
        self._cache = cache
        self._melange = melange
        self._reflexion = reflexion
        self._rechargement = rechargement
        self._tronquee = tronquee
        self._gpu = gpu
        self._vus: set[str] = set()
        self._appels = 0

    def empreinte_modele(self) -> str:
        if self._absent:
            raise LLMIndisponible("modèle « factice:4b » absent d'Ollama")
        return "sha256:abc"

    def modeles_charges(self) -> list[dict[str, Any]]:
        return [{"name": "factice:4b", "size": 4_000_000_000, "size_vram": self._gpu}]

    def generer(self, prompt: PromptConstruit) -> ReponseLLM:
        self._appels += 1
        message = prompt.message
        if "Australia" in message or "prix mensuel" in message:
            texte = "INTROUVABLE_DANS_LES_PASSAGES"
        elif "Answer in French" in message:
            texte = (
                "Créez un Pod avec la commande `kubectl apply`, puis vérifiez qu'il est "
                "bien démarré dans le cluster [1]."
            )
            if self._melange:
                texte += " As nodes are added to the cluster, Pods are added to them [1]."
        else:
            texte = "Create a Pod with kubectl apply [1]."
        tokens = 500
        if self._cache and message in self._vus:
            tokens = 20
        self._vus.add(message)
        # Chargement à la chauffe (1er appel) ; puis 0, sauf rechargement simulé au 4e appel.
        chargement = 3.0 if self._appels == 1 or (self._rechargement and self._appels == 4) else 0.0
        durees = {"chargement": chargement, "lecture_prompt": 2.0, "generation": 1.0}
        return ReponseLLM(
            texte,
            self.modele,
            "sha256:abc",
            tokens,
            20,
            3.0,
            durees,
            premier_mot_s=2.2,
            reflexion_caracteres=self._reflexion,
            fin="length" if self._tronquee else "stop",
        )


# --- Mesure et synthèse --------------------------------------------------------------------------


def test_mesure_complete() -> None:
    r = mesurer_modele(GenerateurFactice(), _prompts())
    s = r["synthese"]
    assert r["empreinte"] == "sha256:abc"
    assert r["taille_gpu"] == 0
    assert r["chargement_s"] == 3.0  # mesuré à la chauffe, à part
    assert s["questions"] == 8 and s["erreurs"] == 0
    assert s["bonne_langue"] == 6 and s["reponses_dans_corpus"] == 6
    assert s["reponses_langues_melangees"] == 0
    assert s["abstentions_hors_corpus"] == 2 and s["questions_hors_corpus"] == 2
    assert s["abstentions_a_tort"] == 0 and s["reponses_sans_citation"] == 0
    assert s["latence_mediane_s"] == 3.0
    assert s["premier_mot_median_s"] == 2.2
    assert s["lecture_prompt_tokens_s"] == 250.0
    assert s["generation_tokens_s"] == 20.0
    assert s["rechargements"] == 0 and s["reponses_tronquees"] == 0
    assert r["determinisme"]["texte_identique"] is True


def test_elements_attendus() -> None:
    """« kubectl apply » attendu pour en-pod, « NodePort » et « LoadBalancer » pour fr-service."""
    r = mesurer_modele(GenerateurFactice(), _prompts())
    manquants = {rep["question"]: rep["elements_manquants"] for rep in r["reponses"]}
    assert manquants["en-pod"] == []
    assert manquants["fr-service"] == ["NodePort", "LoadBalancer"]
    assert r["synthese"]["elements_manquants"] == 2


def test_langues_melangees_detectees() -> None:
    r = mesurer_modele(GenerateurFactice(melange=True), _prompts())
    s = r["synthese"]
    assert s["bonne_langue"] == 6, "la langue globale reste correcte…"
    assert s["reponses_langues_melangees"] == 3, "…mais les 3 réponses françaises mélangent"


def test_effet_du_cache_sur_le_compte_de_tokens() -> None:
    r = mesurer_modele(GenerateurFactice(cache=True), _prompts())
    assert r["determinisme"]["tokens_prompt_reprise"] < 500


def test_modele_absent_signale_sans_mesure() -> None:
    r = mesurer_modele(GenerateurFactice(absent=True), _prompts())
    assert "absent" in r["erreur"]
    assert "reponses" not in r


def test_synthese_compte_les_ecarts() -> None:
    reponses = [
        {
            "question": "a",
            "langue_attendue": "fr",
            "langue_reponse": "en",
            "phrases_hors_langue": ["Some English sentence here."],
            "elements_manquants": ["kubectl apply"],
            "hors_corpus": False,
            "abstention": True,
            "citations_valides": [],
            "citations_invalides": [9],
            "duree_s": 12.0,
            "premier_mot_s": None,
            "reflexion_caracteres": 400,
            "tronquee": True,
            "tokens_prompt": 100,
            "tokens_generes": 10,
            "durees": {"chargement": 2.5},
            "texte": "x",
        },
        {"question": "b", "erreur": "délai dépassé"},
    ]
    s = synthese(reponses)
    assert s["erreurs"] == 1
    assert s["bonne_langue"] == 0 and s["reponses_langues_melangees"] == 1
    assert s["elements_manquants"] == 1
    assert s["abstentions_a_tort"] == 1
    assert s["citations_invalides"] == 1
    assert s["latence_max_s"] == 12.0
    assert s["premier_mot_median_s"] is None
    assert s["reflexion_caracteres_moyen"] == 400
    assert s["rechargements"] == 1 and s["reponses_tronquees"] == 1
    assert s["lecture_prompt_tokens_s"] is None


# --- Alertes -------------------------------------------------------------------------------------


def _variante(**options: Any) -> Variante:
    return Variante(nom="v", modele="factice:4b", **options)


def test_alerte_gpu_demande_mais_non_utilise() -> None:
    r = mesurer_modele(GenerateurFactice(gpu=0), _prompts())
    assert any("sans objet" in a for a in alertes(r, _variante(gpu=True)))
    assert alertes(r, _variante(gpu=False)) == []


def test_alerte_gpu_utilise_en_processeur_seul() -> None:
    r = mesurer_modele(GenerateurFactice(gpu=1_000_000), _prompts())
    assert any("processeur seul demandé" in a for a in alertes(r, _variante(gpu=False)))
    assert alertes(r, _variante(gpu=True)) == []


def test_alerte_reflexion_non_desactivee() -> None:
    r = mesurer_modele(GenerateurFactice(reflexion=800), _prompts())
    assert any("réflexion" in a for a in alertes(r, _variante(reflexion="desactivee")))
    assert alertes(r, _variante(reflexion="defaut")) == []


def test_alertes_rechargement_et_troncature() -> None:
    r = mesurer_modele(GenerateurFactice(rechargement=True, tronquee=True), _prompts())
    messages = " ".join(alertes(r, _variante()))
    assert "rechargement" in messages
    assert "coupée(s) par num_predict" in messages


# --- Plans ---------------------------------------------------------------------------------------


def test_plan_serie_2a_du_depot() -> None:
    plan = charger_plan(RACINE / "configs" / "mesures" / "serie-2a.yaml")
    noms = [v.nom for v in plan.variantes]
    assert noms[:2] == ["qwen-reflexion-defaut", "qwen-reference"], "réflexion de qwen en premier"
    par_nom = {v.nom: v for v in plan.variantes}
    # Chaque variante de levier ne diffère de sa référence que par ce levier.
    for modele, reference in (("qwen", "qwen-reference"), ("gemma", "gemma-reference")):
        ref = par_nom[reference].model_dump(exclude={"nom"})
        for levier, champ in (("p2", "version_prompt"), ("k3", "k"), ("gpu", "gpu")):
            v = par_nom[f"{modele}-{levier}"].model_dump(exclude={"nom"})
            differences = {c for c in ref if ref[c] != v[c]}
            assert differences == {champ}, (modele, levier, differences)
    assert par_nom["qwen-reflexion-defaut"].reflexion_ollama is None
    assert par_nom["qwen-reference"].reflexion_ollama is False
    assert all(v.num_gpu == 0 for v in plan.variantes if not v.gpu)


def test_plan_reference_et_erreurs(tmp_path: Path) -> None:
    chemin = tmp_path / "plan.yaml"
    chemin.write_text(
        "nom: essai\nreference: {k: 3}\nvariantes:\n"
        "  - {nom: a, modele: 'm:1b'}\n  - {nom: b, modele: 'm:1b', k: 5}\n",
        encoding="utf-8",
    )
    plan = charger_plan(chemin)
    assert [v.k for v in plan.variantes] == [3, 5]

    chemin.write_text("nom: x\nvariantes:\n  - {nom: a, modele: m}\n  - {nom: a, modele: m}\n")
    with pytest.raises(ValueError, match="double"):
        charger_plan(chemin)

    chemin.write_text("nom: x\nvariantes:\n  - {nom: a, modele: m, temperatur: 0.5}\n")
    with pytest.raises(ValidationError, match="temperatur"):
        charger_plan(chemin)


# --- Rapport -------------------------------------------------------------------------------------


def test_rapport_markdown() -> None:
    bon = mesurer_modele(GenerateurFactice(), _prompts())
    bon["variante"] = "factice-reference"
    bon["alertes"] = []
    mauvais = mesurer_modele(GenerateurFactice(melange=True, tronquee=True), _prompts())
    mauvais["variante"] = "factice-p2"
    mauvais["alertes"] = alertes(mauvais, _variante())
    absent = mesurer_modele(GenerateurFactice(absent=True), _prompts())
    absent["variante"] = "absent"
    contexte = {
        "plan": "serie-test",
        "description": "Essai.",
        "date": "2026-11-14",
        "num_ctx": 16384,
        "keep_alive": "30m",
        "index": "e5",
        "prompts": "p1",
        "variantes": [
            {
                "nom": "factice-reference",
                "reflexion": "defaut",
                "version_prompt": "p1",
                "k": 5,
                "gpu": False,
            },
            {
                "nom": "factice-p2",
                "reflexion": "defaut",
                "version_prompt": "p2",
                "k": 5,
                "gpu": False,
            },
        ],
    }
    md = rapport_markdown([bon, mauvais, absent], contexte)
    assert "# Mesure des LLM : serie-test" in md
    assert "## Alertes" in md and "coupée(s) par num_predict" in md
    debut = "| factice-reference | factice:4b | defaut | p1 | 5 | non "
    assert debut + "| 0.0 Go | 3.0 s | 8 | 2.2 s | 3.0 s | 3.0 s | 3.0 s |" in md
    assert "| factice-p2 | 6/6 | 3 | 2 | 2/2 | 0 | 0 |" in md
    assert "erreur : modèle « factice:4b » absent" in md
    assert "**1 phrase(s) dans l'autre langue**" in md
    assert "> Créez un Pod avec la commande `kubectl apply`, puis vérifiez" in md


# --- Série 2b : jeux de questions, p95, abstentions implicites -----------------------------------


def test_p95_au_rang_le_plus_proche() -> None:
    def rep(duree: float) -> dict[str, Any]:
        return {
            "question": "q",
            "langue_attendue": "en",
            "langue_reponse": "en",
            "hors_corpus": False,
            "abstention": False,
            "citations_valides": [1],
            "citations_invalides": [],
            "duree_s": duree,
            "tokens_prompt": 1,
            "tokens_generes": 1,
            "durees": {},
        }

    huit = synthese([rep(float(d)) for d in range(1, 9)])
    assert huit["latence_p95_s"] == 8.0 == huit["latence_max_s"], "8 valeurs : p95 = max"
    trente_huit = synthese([rep(float(d)) for d in range(1, 39)])
    assert trente_huit["latence_p95_s"] == 37.0, "38 valeurs : 37e valeur (⌈0,95 × 38⌉)"
    assert trente_huit["latence_max_s"] == 38.0


def test_questions_depuis_le_jeu_de_calibration() -> None:
    jeu = charger_jeu(RACINE / "data" / "jeux" / "calibration-v1.jsonl")
    questions = questions_depuis_jeu(jeu)
    assert len(questions) == 30
    assert sum(q.hors_corpus for q in questions) == 6, "les questions sans_reponse"
    assert {q.identifiant for q in questions}.isdisjoint(q.identifiant for q in QUESTIONS_MESURE)


def test_plan_serie_2b_du_depot() -> None:
    plan = charger_plan(RACINE / "configs" / "mesures" / "serie-2b.yaml")
    assert plan.jeux == ["data/jeux/calibration-v1.jsonl"]
    assert {(v.modele, v.version_prompt, v.k, v.gpu) for v in plan.variantes} == {
        ("qwen3.5:4b", "p2", 5, False),
        ("gemma3:4b", "p2", 5, False),
    }
    qwen = next(v for v in plan.variantes if v.modele.startswith("qwen"))
    assert qwen.reflexion_ollama is False, "réflexion de qwen désactivée (série 2a)"


def test_plan_refuse_le_jeu_de_test() -> None:
    with pytest.raises(ValidationError, match="jeu de test"):
        Plan(nom="x", jeux=["data/jeux/test-v1.jsonl"], variantes=[_variante()])


def test_abstention_implicite_relevee() -> None:
    class SansMarqueur(GenerateurFactice):
        def generer(self, prompt: PromptConstruit) -> ReponseLLM:
            r = super().generer(prompt)
            if r.texte == "INTROUVABLE_DANS_LES_PASSAGES":
                texte = (
                    "Le prix mensuel n'est pas mentionné dans les passages fournis."
                    if "prix" in prompt.message
                    else "The provided passages do not contain this information."
                )
                return dataclasses.replace(r, texte=texte)
            return r

    r = mesurer_modele(SansMarqueur(), _prompts())
    s = r["synthese"]
    assert s["abstentions_hors_corpus"] == 0, "sans le marqueur, pas d'abstention reconnue…"
    assert s["abstentions_implicites"] == 2, "…mais la réponse le dit : c'est relevé"
    md = rapport_markdown([r], {"date": "d", "num_ctx": 1, "index": "e5"})
    assert "**abstention sans marqueur**" in md


@pytest.mark.parametrize(
    ("texte", "attendu"),
    [
        ("The passages do not specify the maximum number of nodes [2].", True),
        ("The provided passages do not contain information about Istio.", True),
        ("L'information n'est pas disponible dans les passages fournis.", True),
        ("Les passages fournis ne contiennent pas cette information.", True),
        ("Si la ressource n'est pas présente, le Pod échoue [1].", False),
        ("A Secret does not contain plain text by default [1].", False),
    ],
)
def test_motif_abstention_implicite(texte: str, attendu: bool) -> None:
    assert abstention_implicite(texte) is attendu

"""Évaluation (module 5, D26) : chaque métrique de la section 7.2 sur un petit exemple
calculé à la main (EF23), notation, bootstrap, exécution et commande ``rag eval``."""

from __future__ import annotations

import csv
import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest
import yaml

import rag.cli
from rag.cli import main
from rag.config import Config, StockageConfig
from rag.evaluation import charger_jeu
from rag.evaluation.execution import executer, latence_au_seuil, statut_au_seuil
from rag.evaluation.metriques import (
    calculer,
    courbe,
    ecrire_notation,
    intervalle,
    lignes_notation,
    lire_notation,
    seuils_courbe,
)
from rag.generation import ReponseLLM, charger_version
from rag.generation.prompt import PromptConstruit
from rag.models import Passage
from tests.conftest import EncodeurFactice, creer_tokenizer_factice

# --- Un petit exemple calculé à la main ---------------------------------------------------------
#
#   q1 un_passage    rang 1, score 0,90, répond ; exacte ; 2 affirmations citées (oui, non) ;
#                    citations [1] oui, [2] non
#   q2 un_passage    rang 4, score 0,78, répond (écartée au seuil 0,80) ; exacte
#   q3 multi         rang —, score 0,85, s'abstient (modèle)
#   q4 sans_reponse  score 0,79 : abstention par le score au seuil 0,80
#   q5 sans_reponse  score 0,88, répond (invente) ; 1 affirmation sans citation
#   q6 ambigue       rang 2, score 0,86, erreur du LLM
#
# Au seuil 0,80 : q1 répond, q2 abstention (score), q3 abstention, q4 abstention,
# q5 répond, q6 erreur.


def _d(
    qid: str,
    type_: str,
    rang: int | None,
    score: float,
    statut: str,
    affirmations: list[tuple[int, list[int]]] | None = None,
    citations: list[int] | None = None,
    latence_ms: int = 10000,
    langue: str = "en",
) -> dict[str, Any]:
    return {
        "question_id": qid,
        "type": type_,
        "langue": langue,
        "question": f"question {qid}",
        "rang": rang,
        "rangs_sources": [rang],
        "sources": [],
        "score_premier": score,
        "passages": [],
        "statut_llm": statut,
        "reponse": "texte" if statut == "repondu" else "",
        "raison_abstention": None,
        "erreur": "panne" if statut == "erreur" else None,
        "citations": [
            {"numero": n, "nom_fichier": "a.md", "section": "S", "page": 1}
            for n in (citations or [])
        ],
        "textes_cites": {str(n): f"passage {n}" for n in (citations or [])},
        "controles": {
            "citations_valides": len(citations or []),
            "citations_invalides": [9] if qid == "q1" else [],
        },
        "langue_reponse": langue if statut == "repondu" else None,
        "phrases_hors_langue": [],
        "affirmations": [
            {"numero": n, "phrase": f"phrase {n} de {qid}", "cite": cite}
            for n, cite in (affirmations or [])
        ],
        "latence_ms": latence_ms,
        "durees_ms": {"recherche": 50, "generation": latence_ms - 50},
        "llm": None,
    }


DETAILS = [
    _d("q1", "un_passage", 1, 0.90, "repondu", [(1, [1]), (2, [2])], [1, 2], 12000),
    _d("q2", "un_passage", 4, 0.78, "repondu", [(1, [1])], [1], 15000),
    _d("q3", "multi_passages", None, 0.85, "abstention", latence_ms=9000),
    _d("q4", "sans_reponse", None, 0.79, "abstention", latence_ms=8000),
    _d("q5", "sans_reponse", None, 0.88, "repondu", [(1, [])], [], 20000),
    _d("q6", "ambigue", 2, 0.86, "erreur", latence_ms=3000),
]
NOTES = {
    ("q1", "exactitude", ""): True,
    ("q1", "affirmation", "1"): True,
    ("q1", "affirmation", "2"): False,
    ("q1", "citation", "1"): True,
    ("q1", "citation", "2"): False,
    ("q2", "exactitude", ""): True,
    ("q5", "affirmation", "1"): False,
}


def test_statut_et_latence_au_seuil() -> None:
    assert [statut_au_seuil(d, 0.80) for d in DETAILS] == [
        "repondu",
        "abstention",
        "abstention",
        "abstention",
        "repondu",
        "erreur",
    ]
    assert statut_au_seuil(DETAILS[1], 0.0) == "repondu"
    assert latence_au_seuil(DETAILS[1], 0.80) == 50, "écartée par le score : recherche seule"
    assert latence_au_seuil(DETAILS[1], 0.0) == 15000
    assert latence_au_seuil(DETAILS[2], 0.80) == 9000, "abstention du modèle : LLM appelé"


def test_metriques_calculees_a_la_main() -> None:
    m = calculer(DETAILS, 0.80, NOTES, graine=42)
    # Recherche, sur les 4 questions avec référence (q1, q2, q3, q6).
    assert m["recall@5"]["valeur"] == 0.75  # q1 (1), q2 (4), q6 (2) ; q3 non
    assert m["mrr@5"]["valeur"] == round((1 + 1 / 4 + 1 / 2) / 4, 4)
    # Abstention : q4 s'abstient, q5 répond.
    assert m["rappel_abstention"]["valeur"] == 0.5
    # Abstentions à tort : q2 (score) et q3 (modèle) sur q1, q2, q3, q6.
    assert m["abstentions_a_tort"]["valeur"] == 0.5
    # Exactitude des réponses données : seule q1 est donnée et notée → 1/1.
    assert m["exactitude"]["valeur"] == 1.0
    # Sur l'ensemble : q1 exacte, q2 et q3 abstentions, q6 erreur → 1/4.
    assert m["exactitude_ensemble"]["valeur"] == 0.25
    # Fidélité : q1 (1 sur 2) et q5 (0 sur 1, sans citation) → 1/3.
    assert m["fidelite"]["valeur"] == round(1 / 3, 4)
    # Précision des citations : q1 [1] oui, [2] non → 1/2.
    assert m["precision_citations"]["valeur"] == 0.5
    # Latence, erreurs comprises : q1 12 ; q2 0,05 et q4 0,05 (écartées par le score :
    # recherche seule) ; q3 9 ; q5 20 ; q6 3 → médiane (3 + 9) / 2, p95 = 6e valeur triée.
    assert m["latence_p95_s"] == 20.0 and m["latence_mediane_s"] == 6.0
    assert m["cout_par_question"] == 0.0
    assert m["statuts"] == {"repondu": 2, "abstention": 3, "erreur": 1}
    assert m["citations_invalides"]["valeur"] == round(1 / 3, 4)  # q1 : [9] sur 3
    assert m["phrases_sans_citation"]["valeur"] == round(1 / 3, 4)  # q5 sur q1 + q5


def test_question_a_moitie_notee_ne_compte_pas() -> None:
    notes = {k: v for k, v in NOTES.items() if k != ("q1", "affirmation", "2")}
    m = calculer(DETAILS, 0.80, notes, graine=42)
    assert m["fidelite"]["valeur"] == 0.0, "q1 incomplète, exclue : reste q5 (0/1)"
    sans_exactitude = {k: v for k, v in NOTES.items() if k != ("q1", "exactitude", "")}
    m = calculer(DETAILS, 0.80, sans_exactitude, graine=42)
    assert m["exactitude_ensemble"]["valeur"] is None, "q1 répond mais n'est pas notée"
    assert m["exactitude_ensemble"]["reste_a_noter"] == 1
    sans_notes = calculer(DETAILS, 0.80, {}, graine=42)
    assert sans_notes["fidelite"]["valeur"] is None, "rien de noté : pas de chiffre"
    assert sans_notes["exactitude"]["valeur"] is None


def test_bootstrap() -> None:
    paires = [(1.0, 1.0)] * 8 + [(0.0, 1.0)] * 2
    ic = intervalle(paires, graine=42)
    assert ic is not None and ic[0] <= 0.8 <= ic[1]
    assert ic == intervalle(paires, graine=42), "même graine, même intervalle"
    assert intervalle([(1.0, 1.0)] * 5, graine=1) == [1.0, 1.0]
    assert intervalle([], graine=1) is None


def test_courbe_cinq_seuils_au_moins() -> None:
    assert len(seuils_courbe(0.80)) >= 5 and 0.80 in seuils_courbe(0.80)
    points = {p["seuil"]: p for p in courbe(DETAILS, 0.80, NOTES, graine=42)}
    assert points[0.0]["repondu"] == 3  # q1, q2, q5
    assert points[0.80]["repondu"] == 2
    assert points[0.86]["repondu"] == 2  # q1 (0,90), q5 (0,88)


def test_notation_csv_aller_retour(tmp_path: Path) -> None:
    lignes = lignes_notation(DETAILS)
    elements = [(lg["question_id"], lg["element"], lg["ref"]) for lg in lignes]
    assert ("q1", "exactitude", "") in elements and ("q1", "citation", "2") in elements
    assert ("q5", "exactitude", "") not in elements, "sans référence : pas d'exactitude"
    assert next(lg for lg in lignes if lg["question_id"] == "q5")["note"] == "non"
    chemin = tmp_path / "notation.csv"
    ecrire_notation(chemin, lignes)
    # Comme Excel en « CSV (séparateur : point-virgule) » : Windows-1252, notes variées.
    contenu = list(
        csv.DictReader(chemin.read_text(encoding="utf-8-sig").splitlines(), delimiter=";")
    )
    for ligne in contenu:
        if ligne["element"] == "exactitude":
            ligne["note"] = "Oui"
    with chemin.open("w", encoding="cp1252", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(contenu[0]), delimiter=";")
        w.writeheader()
        w.writerows(contenu)
    notes = lire_notation(chemin)
    assert notes[("q1", "exactitude", "")] is True
    assert notes[("q5", "affirmation", "1")] is False
    assert ("q1", "citation", "1") not in notes, "case vide : non notée"

    contenu[0]["note"] = "peut-être"
    with chemin.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(contenu[0]), delimiter=",")
        w.writeheader()
        w.writerows(contenu)
    with pytest.raises(ValueError, match=r"ligne 2 .*peut-être"):
        lire_notation(chemin)


# --- Exécution ---------------------------------------------------------------------------------


def _passage(i: int) -> Passage:
    return Passage(
        passage_id=f"d_c{i}",
        document_id="d",
        page_debut=1,
        page_fin=1,
        titre_section=f"S{i}",
        texte=f"Texte complet du passage {i}.",
        nb_tokens=5,
        config_decoupage="c",
    )


class LLMCompteur:
    def __init__(self) -> None:
        self.appels: list[str] = []

    def generer(self, prompt: PromptConstruit) -> ReponseLLM:
        self.appels.append(prompt.message)
        if "Argo" in prompt.message:
            return ReponseLLM("INTROUVABLE_DANS_LES_PASSAGES", "m", "e", 10, 2, 1.0)
        return ReponseLLM(
            "La réponse est citée ici [1]. Deuxième phrase sans source ici.",
            "m",
            "e",
            10,
            5,
            1.0,
            {"chargement": 3.0},
        )


def _jeu(tmp_path: Path) -> Any:
    lignes = [
        {
            "question_id": "t1",
            "question": "What is S1?",
            "type": "un_passage",
            "langue": "en",
            "reponse_reference": "r",
            "sources_reference": [{"document_id": "d", "titre_section": "S1"}],
        },
        {
            "question_id": "t2",
            "question": "How do I configure Argo CD?",
            "type": "sans_reponse",
            "langue": "en",
            "reponse_reference": "",
            "sources_reference": [],
        },
    ]
    chemin = tmp_path / "jeu.jsonl"
    chemin.write_text("\n".join(json.dumps(x) for x in lignes) + "\n", encoding="utf-8")
    return charger_jeu(chemin)


def test_executer_regle_du_score_apres_coup(tmp_path: Path) -> None:
    cfg = Config(version="t", stockage=StockageConfig(dossier=tmp_path))

    def rechercher(question: str, k: int) -> Sequence[tuple[Passage, float]]:
        score = 0.70 if "Argo" in question else 0.90  # Argo : sous le seuil 0,80
        return [(_passage(i), score - 0.01 * i) for i in range(1, k + 1)]

    llm = LLMCompteur()
    vus: list[str] = []
    execution = executer(
        _jeu(tmp_path),
        cfg,
        rechercher,
        llm,
        charger_version("p2"),
        {"d": "d.md"},
        lambda i, n, d: vus.append(d["question_id"]),
    )
    assert len(llm.appels) == 3, "chauffe + les 2 questions, même celle sous le seuil"
    assert execution["chauffe"]["chargement_s"] == 3.0
    assert vus == ["t1", "t2"]
    t1, t2 = execution["details"]
    assert t1["rang"] == 1 and t1["statut_llm"] == "repondu"
    assert t1["textes_cites"] == {"1": "Texte complet du passage 1."}
    assert [a["cite"] for a in t1["affirmations"]] == [[1], []]
    assert t2["statut_llm"] == "abstention" and t2["score_premier"] == 0.69
    assert statut_au_seuil(t2, 0.80) == "abstention"


# --- Commande rag eval -------------------------------------------------------------------------


class LLMFactice:
    def __init__(self, cfg: object) -> None:
        pass

    def empreinte_modele(self) -> str:
        return "sha256:d8b0"

    def version_ollama(self) -> str:
        return "0.40.15"

    def generer(self, prompt: PromptConstruit) -> ReponseLLM:
        return ReponseLLM(
            "Create a Pod with kubectl apply [1].", "qwen3.5:4b", "sha256:d8b0", 100, 10, 1.0
        )


def test_commande_eval_puis_rapport(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(rag.cli, "charger_tokenizer", lambda cfg: creer_tokenizer_factice())
    monkeypatch.setattr(rag.cli, "resoudre_revision", lambda modele, revision: "e" * 40)
    monkeypatch.setattr(rag.cli, "charger_encodeur", lambda cfg, rev: EncodeurFactice(revision=rev))
    monkeypatch.setattr(rag.cli, "OllamaGenerateur", LLMFactice)
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    (corpus / "pods.md").write_text(
        "# Pods\n\n## Creating a Pod\n\nCreate a Pod with kubectl apply.", encoding="utf-8"
    )
    config = tmp_path / "config.yaml"
    config.write_text(
        yaml.safe_dump(
            {
                "version": "test",
                "stockage": {"dossier": str(tmp_path / "store")},
                "recherche": {"seuil_abstention": 0.0},
            }
        ),
        encoding="utf-8",
    )
    assert main(["ingest", str(corpus), "--config", str(config)]) == 0
    document = json.loads(
        (tmp_path / "store" / "documents.jsonl").read_text(encoding="utf-8").splitlines()[0]
    )
    jeu = tmp_path / "jeu.jsonl"
    jeu.write_text(
        json.dumps(
            {
                "question_id": "t1",
                "question": "How do I create a Pod?",
                "type": "un_passage",
                "langue": "en",
                "reponse_reference": "kubectl apply",
                "sources_reference": [
                    {"document_id": document["document_id"], "titre_section": "Creating a Pod"}
                ],
            }
        )
        + "\n",
        encoding="utf-8",
    )
    sortie = tmp_path / "eval"
    capsys.readouterr()
    assert (
        main(["eval", "--dataset", str(jeu), "--config", str(config), "--sortie", str(sortie)]) == 0
    )
    texte = capsys.readouterr().out
    assert "Recall@5 1.00" in texte and "Exactitude à noter" in texte
    (dossier,) = sortie.iterdir()
    assert {f.name for f in dossier.iterdir()} == {
        "resultats.json",
        "notation.csv",
        "notation.md",
        "rapport.md",
        "metriques.json",
    }
    contexte = json.loads((dossier / "resultats.json").read_text(encoding="utf-8"))["contexte"]
    assert contexte["empreinte_modele"] == "sha256:d8b0" and contexte["graine"] == 42
    assert contexte["version_ollama"] == "0.40.15"
    assert "| Exactitude (réponses données) | à noter |" in (dossier / "rapport.md").read_text(
        encoding="utf-8"
    )

    # Notation, puis rapport recalculé sans LLM.
    notation = dossier / "notation.csv"
    lignes = list(
        csv.DictReader(notation.read_text(encoding="utf-8-sig").splitlines(), delimiter=";")
    )
    for ligne in lignes:
        ligne["note"] = "oui"
    with notation.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0]), delimiter=";")
        w.writeheader()
        w.writerows(lignes)
    assert main(["eval", "--rapport", str(dossier)]) == 0
    assert (
        "Exactitude 1.00 · fidélité 1.00 · précision des citations 1.00" in capsys.readouterr().out
    )
    assert "| Exactitude (réponses données) | 1.00 |" in (dossier / "rapport.md").read_text(
        encoding="utf-8"
    )


def test_commande_eval_jeu_illisible(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    config = tmp_path / "config.yaml"
    config.write_text(
        yaml.safe_dump({"version": "t", "stockage": {"dossier": str(tmp_path)}}), encoding="utf-8"
    )
    (tmp_path / "jeu.jsonl").write_text("{pas du json}\n", encoding="utf-8")
    assert main(["eval", "--dataset", str(tmp_path / "jeu.jsonl"), "--config", str(config)]) == 2
    assert main(["eval", "--rapport", str(tmp_path)]) == 2


def test_fidelite_pas_a_zero_avant_la_notation() -> None:
    """Une réponse dont toutes les phrases sont sans citation n'est pas comptée avant d'être lue."""
    from rag.evaluation.metriques import paires_par_metrique

    d = {
        "question_id": "q1", "type": "un_passage", "langue": "fr", "statut_llm": "repondu",
        "score_premier": 0.9, "rang": 1, "langue_reponse": "fr", "citations": [],
        "controles": {"citations_valides": 0, "citations_invalides": []},
        "affirmations": [{"numero": 1, "phrase": "Une phrase sans citation ici.", "cite": []}],
    }  # fmt: skip
    auto = {("q1", "affirmation", "1"): False}
    assert paires_par_metrique([d], 0.8, auto)["fidelite"] == []
    lue = {**auto, ("q1", "exactitude", ""): True}
    assert paires_par_metrique([d], 0.8, lue)["fidelite"] == [(0.0, 1.0)]


def test_atteinte_tient_compte_de_l_intervalle() -> None:
    from rag.evaluation.metriques import atteinte

    assert atteinte("fidelite", 0.91, [0.84, 0.97]) == "estimation seulement"
    assert atteinte("exactitude", 0.87, [0.76, 0.97]) == "oui"
    assert atteinte("fidelite", 0.85, [0.80, 0.90]) == "**non**"
    assert atteinte("latence_p95_s", 19.6, [16.5, 21.3]) == "estimation seulement"
    assert atteinte("latence_p95_s", 15.0, [12.0, 18.0]) == "oui"
    assert atteinte("fidelite", 0.91) == "oui"


def test_intervalle_exact_quand_tout_reussit() -> None:
    from rag.evaluation.metriques import _metrique

    m = _metrique([(1.0, 1.0)] * 10, 42)
    assert m["ic_methode"] == "exacte"
    assert m["ic95"][0] == pytest.approx(0.025 ** (1 / 10), abs=1e-4)  # ≈ 0,69
    assert m["ic95"][1] == 1.0
    zero = _metrique([(0.0, 1.0)] * 10, 42)
    assert zero["ic95"][0] == 0.0 and zero["ic95"][1] == pytest.approx(0.3085, abs=1e-4)
    melange = _metrique([(1.0, 1.0)] * 9 + [(0.0, 1.0)], 42)
    assert melange["ic_methode"] == "bootstrap"


def test_intervalle_de_la_latence_p95() -> None:
    from rag.evaluation.metriques import intervalle_p95

    valeurs = [float(v) for v in range(1, 51)]
    ic = intervalle_p95(valeurs, 42)
    assert ic is not None and ic[0] <= 48.0 <= ic[1]
    assert intervalle_p95(valeurs, 42) == ic
    assert intervalle_p95([], 42) is None

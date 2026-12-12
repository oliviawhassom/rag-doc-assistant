"""Jeux de questions et Recall@k (section 7) : sans LLM, sans modèle d'embeddings."""

from __future__ import annotations

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Any

import pytest

from rag.config import Config, StockageConfig
from rag.evaluation import (
    SourceReference,
    charger_jeu,
    correspond,
    evaluer,
    rapport_markdown,
    references_introuvables,
)
from rag.index import MoteurRecherche, indexer
from rag.models import Passage
from tests.conftest import EncodeurFactice

RACINE = Path(__file__).resolve().parent.parent


def _p(pid: str, doc: str, section: str | None, page: tuple[int, int] = (1, 1)) -> Passage:
    return Passage(
        passage_id=pid,
        document_id=doc,
        page_debut=page[0],
        page_fin=page[1],
        titre_section=section,
        texte=f"texte de {pid}",
        nb_tokens=3,
        config_decoupage="c",
    )


def _ligne(qid: str, type_: str = "un_passage", langue: str = "en", **champs: Any) -> str:
    q: dict[str, Any] = {
        "question_id": qid,
        "question": f"question {qid} ?",
        "type": type_,
        "langue": langue,
        "reponse_reference": "" if type_ == "sans_reponse" else "réponse",
        "sources_reference": []
        if type_ == "sans_reponse"
        else [{"document_id": "d1", "titre_section": "A"}],
    }
    q.update(champs)
    return json.dumps(q, ensure_ascii=False)


def _jeu(tmp_path: Path, *lignes: str) -> Path:
    chemin = tmp_path / "jeu.jsonl"
    chemin.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    return chemin


# --- Correspondance ------------------------------------------------------------------------------


def test_correspondance_section_et_sous_sections() -> None:
    ref = SourceReference(document_id="d1", titre_section="Reclaiming")
    assert correspond(_p("x", "d1", "Reclaiming"), ref)
    assert correspond(_p("x", "d1", "Reclaiming > Retain"), ref)
    assert not correspond(_p("x", "d1", "Reclaiming policy"), ref), "préfixe sans séparateur"
    assert not correspond(_p("x", "d1", "Lifecycle > Reclaiming"), ref), "section parente"
    assert not correspond(_p("x", "d2", "Reclaiming"), ref), "autre document"
    assert not correspond(_p("x", "d1", None), ref)


def test_correspondance_par_page() -> None:
    ref = SourceReference(document_id="d1", page=4)
    assert correspond(_p("x", "d1", None, (3, 5)), ref)
    assert not correspond(_p("x", "d1", None, (5, 6)), ref)


def test_source_exige_section_ou_page() -> None:
    with pytest.raises(ValueError, match="exactement l'un"):
        SourceReference(document_id="d1")
    with pytest.raises(ValueError, match="exactement l'un"):
        SourceReference(document_id="d1", titre_section="A", page=2)


# --- Chargement du jeu ---------------------------------------------------------------------------


def test_chargement_strict(tmp_path: Path) -> None:
    jeu = charger_jeu(_jeu(tmp_path, _ligne("q1"), "", _ligne("q2", "sans_reponse")))
    assert [q.question_id for q in jeu.questions] == ["q1", "q2"]
    assert len(jeu.empreinte) == 64

    with pytest.raises(ValueError, match=r"ligne 2 .*en double"):
        charger_jeu(_jeu(tmp_path, _ligne("q1"), _ligne("q1")))
    with pytest.raises(ValueError, match=r"(?s)ligne 1 .*reponse_ref"):
        charger_jeu(_jeu(tmp_path, _ligne("q1", reponse_ref="x")))
    with pytest.raises(ValueError, match="ligne 1"):
        charger_jeu(_jeu(tmp_path, _ligne("q1", type="facile")))
    with pytest.raises(ValueError, match="sans_reponse n'a ni"):
        charger_jeu(_jeu(tmp_path, _ligne("q1", "sans_reponse", reponse_reference="oui")))
    with pytest.raises(ValueError, match="au moins une source"):
        charger_jeu(_jeu(tmp_path, _ligne("q1", sources_reference=[])))
    with pytest.raises(ValueError, match="deux sources distinctes"):
        charger_jeu(_jeu(tmp_path, _ligne("q1", "multi_passages")))


def test_jeu_de_calibration_du_depot() -> None:
    """Répartition du cahier des charges (50/20/20/10) et ~20 % de français (D2)."""
    jeu = charger_jeu(RACINE / "data" / "jeux" / "calibration-v1.jsonl")
    types = [q.type for q in jeu.questions]
    assert len(types) == 30
    assert [
        types.count(t) for t in ("un_passage", "multi_passages", "sans_reponse", "ambigue")
    ] == [
        15,
        6,
        6,
        3,
    ]
    assert sum(q.langue == "fr" for q in jeu.questions) == 6
    assert all(q.question_id.startswith("cal-") for q in jeu.questions)


# Empreinte du jeu de test gelé (D25). Ne pas la mettre à jour pour faire passer ce
# test : une correction du jeu crée test-v2.jsonl, avec sa propre empreinte.
EMPREINTE_TEST_V1 = "a77b2239b63194307c9b52957461328f0a3013e73958b1791c3ce79947a28d46"


def test_jeu_de_test_gele() -> None:
    jeu = charger_jeu(RACINE / "data" / "jeux" / "test-v1.jsonl")
    assert jeu.empreinte == EMPREINTE_TEST_V1, "test-v1 est gelé : créer test-v2 pour le corriger"


# Empreintes de test-v2 et test-v2-fr, gelés ensemble le 12 décembre 2026 (D39). Même règle :
# une correction crée test-v3, on ne met jamais ces valeurs à jour.
EMPREINTES_TEST_V2 = {
    "test-v2": "a22f957f8188ba12d6b4a4dceef87e2086a12283c25897f14bb0161104b1119c",
    "test-v2-fr": "1f07cf89efc2ce39d0e61f63eb184d87d7e622db1e9be3bf0d51e33e2520429b",
}


def test_jeux_de_test_v2_geles() -> None:
    for nom, empreinte in EMPREINTES_TEST_V2.items():
        jeu = charger_jeu(RACINE / "data" / "jeux" / f"{nom}.jsonl")
        assert jeu.empreinte == empreinte, f"{nom} est gelé : créer test-v3 pour le corriger"


def test_jeu_de_test_du_depot() -> None:
    """Jeu de test (D25) : 50 questions, répartition de la section 7, 20 % de français,
    et aucune source principale (la première de chaque question) partagée avec le jeu
    de calibration. Une source de rechange peut l'être : le corpus dit parfois la même
    chose au même endroit pour deux questions différentes (test-50 et cal-30)."""
    test = charger_jeu(RACINE / "data" / "jeux" / "test-v1.jsonl")
    calibration = charger_jeu(RACINE / "data" / "jeux" / "calibration-v1.jsonl")
    types = [q.type for q in test.questions]
    assert len(types) == 50
    assert [
        types.count(t) for t in ("un_passage", "multi_passages", "sans_reponse", "ambigue")
    ] == [
        25,
        10,
        10,
        5,
    ]
    assert sum(q.langue == "fr" for q in test.questions) == 10
    assert all(q.question_id.startswith("test-") for q in test.questions)

    def principales(jeu: Any) -> set[SourceReference]:
        return {q.sources_reference[0] for q in jeu.questions if q.sources_reference}

    def toutes(jeu: Any) -> set[SourceReference]:
        return {s for q in jeu.questions for s in q.sources_reference}

    assert principales(test).isdisjoint(principales(calibration))
    communes = toutes(test) & toutes(calibration)
    assert {s.titre_section for s in communes} == {"Pod lifetime > Pods and fault recovery"}


# --- Recall@k et MRR ------------------------------------------------------------------------------


def _recherche_fixe(classements: dict[str, list[Passage]]) -> Any:
    def rechercher(question: str, k: int) -> Sequence[tuple[Passage, float]]:
        passages = classements[question][:k]
        return [(p, 0.9 - 0.1 * i) for i, p in enumerate(passages)]

    return rechercher


def test_recall_et_mrr_calcules_a_la_main(tmp_path: Path) -> None:
    autre = [_p(f"z{i}", "d9", "Z") for i in range(5)]
    bon = _p("a", "d1", "A > Détail")
    b2 = _p("b", "d1", "B")
    jeu = charger_jeu(
        _jeu(
            tmp_path,
            _ligne("q1"),  # rang 1
            _ligne("q2", langue="fr"),  # rang 4
            _ligne("q3"),  # absent des 5
            _ligne(
                "q4",
                "multi_passages",
                sources_reference=[
                    {"document_id": "d1", "titre_section": "A"},
                    {"document_id": "d1", "titre_section": "B"},
                ],
            ),  # A au rang 2, B au rang 5
            _ligne("q5", "sans_reponse"),
        )
    )
    classements = {
        "question q1 ?": [bon, *autre],
        "question q2 ?": [*autre[:3], bon, autre[3]],
        "question q3 ?": autre,
        "question q4 ?": [autre[0], bon, *autre[1:3], b2],
        "question q5 ?": autre,
    }
    r = evaluer(jeu, _recherche_fixe(classements), [5, 3])
    assert r["ks"] == [3, 5]
    g = r["global"]
    assert g["questions"] == 4, "la question sans réponse est hors moyenne"
    assert g["recall@3"] == 0.5  # q1, q4
    assert g["recall@5"] == 0.75  # + q2
    assert g["mrr@3"] == round((1 + 1 / 2) / 4, 4)
    assert g["mrr@5"] == round((1 + 1 / 4 + 1 / 2) / 4, 4)
    assert r["par_langue"]["fr"]["recall@3"] == 0.0 and r["par_langue"]["fr"]["recall@5"] == 1.0
    assert r["par_type"]["multi_passages"]["couverture_complete@3"] == 0.0
    assert r["par_type"]["multi_passages"]["couverture_complete@5"] == 1.0
    assert r["sans_reponse"] == 1
    assert r["score_premier"]["sans_reponse"]["n"] == 1
    q4 = next(d for d in r["details"] if d["question_id"] == "q4")
    assert q4["rang"] == 2 and q4["rangs_sources"] == [2, 5]

    md = rapport_markdown(
        r,
        {
            "jeu": "essai",
            "chemin_jeu": "jeu.jsonl",
            "empreinte_jeu": "0" * 64,
            "nb_questions": 5,
            "date": "2026-11-14",
            "index": "e5",
            "decoupage": "taille_fixe-256",
        },
    )
    assert "| Toutes | 4 | 0.50 (2) | 0.75 (3) | 0.38 | 0.44 |" in md
    assert "### q3 (non trouvée dans les 5 premiers)" in md
    assert "### q2 (trouvée au rang 4 dans les 5 premiers)" in md
    assert "4. `d1` :: A > Détail (0.6) ✔" in md


def test_une_seule_recherche_par_question_avec_le_plus_grand_k(tmp_path: Path) -> None:
    appels: list[int] = []

    def rechercher(question: str, k: int) -> Sequence[tuple[Passage, float]]:
        appels.append(k)
        return []

    jeu = charger_jeu(_jeu(tmp_path, _ligne("q1"), _ligne("q2")))
    r = evaluer(jeu, rechercher, [3, 5, 1])
    assert appels == [5, 5]
    assert r["global"]["recall@5"] == 0.0
    with pytest.raises(ValueError):
        evaluer(jeu, rechercher, [0])


def test_references_introuvables(tmp_path: Path) -> None:
    jeu = charger_jeu(
        _jeu(
            tmp_path,
            _ligne("q1"),
            _ligne("q2", sources_reference=[{"document_id": "d1", "titre_section": "Absente"}]),
        )
    )
    assert references_introuvables(jeu, [_p("a", "d1", "A > X")]) == ["q2 : d1 :: Absente"]


def test_avec_le_vrai_moteur_de_recherche(tmp_path: Path) -> None:
    """De bout en bout avec l'index FAISS et l'encodeur factice (mots partagés)."""
    passages = [
        Passage(
            passage_id=f"d_{i}",
            document_id="d",
            page_debut=1,
            page_fin=1,
            titre_section=section,
            texte=texte,
            nb_tokens=len(texte.split()),
            config_decoupage="cfg",
        )
        for i, (section, texte) in enumerate(
            [
                ("Pods", "A Pod is the smallest deployable unit of computing."),
                ("Jobs > Backoff", "The backoffLimit of a Job defaults to six retries."),
                ("Volumes", "An emptyDir volume is deleted when the Pod leaves the node."),
            ]
        )
    ]
    cfg = Config(version="t", stockage=StockageConfig(dossier=tmp_path / "store"))
    encodeur = EncodeurFactice(revision="a" * 40)
    resultat = indexer(passages, cfg, "a" * 40, lambda: encodeur)
    moteur = MoteurRecherche(resultat.index, passages, encodeur, cfg.embeddings)
    jeu = charger_jeu(
        _jeu(
            tmp_path,
            _ligne(
                "q1",
                question="What is the default backoffLimit of a Job?",
                sources_reference=[{"document_id": "d", "titre_section": "Jobs"}],
            ),
        )
    )
    r = evaluer(jeu, lambda q, k: [(x.passage, x.score) for x in moteur.rechercher(q, k)], [1, 3])
    assert r["details"][0]["rang"] == 1
    assert r["global"]["recall@1"] == 1.0


def test_jeux_de_test_v2_du_depot() -> None:
    """test-v2 (D39) : même répartition que test-v1 ; test-v2-fr : 20 questions en français,
    mêmes proportions. Aucune source, principale ou de rechange, partagée avec test-v1,
    retours-v1 ou entre les deux jeux ; avec la calibration, une seule source de rechange
    est commune (« Taint based Evictions », qui dit aussi pourquoi les Pods d'un DaemonSet
    restent sur un nœud NotReady)."""
    data = RACINE / "data" / "jeux"
    v2 = charger_jeu(data / "test-v2.jsonl")
    fr = charger_jeu(data / "test-v2-fr.jsonl")

    def repartition(jeu: Any) -> list[int]:
        types = [q.type for q in jeu.questions]
        return [types.count(t) for t in ("un_passage", "multi_passages", "sans_reponse", "ambigue")]

    assert len(v2.questions) == 50 and repartition(v2) == [25, 10, 10, 5]
    assert sum(q.langue == "fr" for q in v2.questions) == 10
    assert len(fr.questions) == 20 and repartition(fr) == [10, 4, 4, 2]
    assert all(q.langue == "fr" for q in fr.questions)
    assert all(q.question_id.startswith("t2-") for q in v2.questions)
    assert all(q.question_id.startswith("t2fr-") for q in fr.questions)

    def toutes(jeu: Any) -> list[SourceReference]:
        return [s for q in jeu.questions for s in q.sources_reference]

    nouvelles = toutes(v2) + toutes(fr)
    assert len(nouvelles) == len(set(nouvelles)), "une section sert deux fois dans test-v2"
    for ancien in ("test-v1", "retours-v1"):
        assert set(nouvelles).isdisjoint(toutes(charger_jeu(data / f"{ancien}.jsonl")))
    calibration = charger_jeu(data / "calibration-v1.jsonl")
    communes = set(nouvelles) & set(toutes(calibration))
    assert {s.titre_section for s in communes} == {"Taint based Evictions"}
    principales = {q.sources_reference[0] for q in calibration.questions if q.sources_reference}
    assert principales.isdisjoint(
        q.sources_reference[0] for q in (*v2.questions, *fr.questions) if q.sources_reference
    )

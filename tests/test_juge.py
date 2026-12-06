"""Juge IA vérifié par un humain (D27)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from rag.evaluation.juge import (
    accord,
    bilan_juge,
    ecrire_verification,
    lire_verification,
    tirer_questions,
)
from rag.evaluation.rapport_eval import _section_juge


def _ligne(qid: str, note: str, acc: str, texte: str = "x") -> dict[str, str]:
    return {
        "question_id": qid,
        "element": "affirmation",
        "ref": "A1",
        "texte": texte,
        "note_juge": note,
        "justification": "parce que",
        "accord": acc,
    }


def test_tirage_reproductible_et_dans_l_ordre() -> None:
    ids = [f"q{i:02d}" for i in range(38)]
    a = tirer_questions(ids, 8, 42)
    assert a == tirer_questions(ids, 8, 42)
    assert len(a) == 8 and a == sorted(a)
    assert tirer_questions(ids, 8, 7) != a
    assert tirer_questions(ids[:3], 8, 42) == ids[:3]


def test_kappa_calcule_a_la_main() -> None:
    # 10 éléments : juge oui 6, humain oui 5 ; accord 8/10.
    paires = [(True, True)] * 5 + [(True, False)] + [(False, True)] * 0 + [(False, False)] * 3
    paires += [(False, True)]  # 10e : désaccord
    # juge oui = 6/10, humain oui = 6/10, observé = 8/10
    # attendu = .6*.6 + .4*.4 = .52 ; kappa = (.8-.52)/(.48) = .5833
    r = accord(paires)
    assert r["elements"] == 10 and r["desaccords"] == 2
    assert r["accord"] == pytest.approx(0.8)
    assert r["kappa"] == pytest.approx(0.5833, abs=1e-4)


def test_kappa_non_defini_si_tout_identique() -> None:
    assert accord([(True, True)] * 4)["kappa"] is None
    assert accord([])["accord"] is None


def test_lecture_verification(tmp_path: Path) -> None:
    chemin = tmp_path / "verification.csv"
    ecrire_verification(
        chemin,
        [
            _ligne("q1", "oui", "oui", "texte avec ; point-virgule\net retour"),
            _ligne("q1", "non", "non"),
            _ligne("q2", "oui", ""),
            _ligne("q2", "non", "d'accord"),
        ],
    )
    assert chemin.read_bytes().startswith(b"\xef\xbb\xbf")
    assert lire_verification(chemin) == [(True, True), (False, True), (False, False)]


def test_lecture_excel_cp1252_virgules(tmp_path: Path) -> None:
    chemin = tmp_path / "verification.csv"
    chemin.write_bytes(
        "question_id,element,ref,texte,note_juge,justification,accord\n"
        "q1,affirmation,A1,é,oui,ok,Non\n".encode("cp1252")
    )
    assert lire_verification(chemin) == [(True, False)]


def test_accord_illisible(tmp_path: Path) -> None:
    chemin = tmp_path / "verification.csv"
    ecrire_verification(chemin, [_ligne("q1", "oui", "peut-être")])
    with pytest.raises(ValueError, match="ligne 2"):
        lire_verification(chemin)


def test_bilan_juge_et_section(tmp_path: Path) -> None:
    assert bilan_juge(tmp_path) is None
    (tmp_path / "juge.json").write_text(
        json.dumps({"juge": "Juge X", "date": "2026-11-29", "methode": "lecture."}),
        encoding="utf-8",
    )
    sans = bilan_juge(tmp_path)
    assert sans is not None and "verification" not in sans
    assert "juge seul" in "\n".join(_section_juge(sans))

    lignes = [_ligne("q1", "oui", ""), _ligne("q2", "non", "")]
    ecrire_verification(tmp_path / "verification.csv", lignes)
    attente = bilan_juge(tmp_path)
    assert attente is not None
    assert attente["verification"]["elements_a_verifier"] == 2
    assert "en attente" in "\n".join(_section_juge(attente))

    lignes = [_ligne("q1", "oui", "oui"), _ligne("q2", "non", "oui")]
    ecrire_verification(tmp_path / "verification.csv", lignes)
    fait = bilan_juge(tmp_path)
    assert fait is not None
    v = fait["verification"]
    assert v["questions"] == ["q1", "q2"] and v["accord"] == 1.0 and v["kappa"] == 1.0
    texte = "\n".join(_section_juge(fait))
    assert "accord **100%**" in texte and "Juge X" in texte and "indication" in texte


def test_recalcul_des_affirmations_depuis_le_texte_brut() -> None:
    from rag.evaluation.campagne import recalculer_affirmations

    details = [
        {
            "statut_llm": "repondu",
            "llm": {"texte_brut": "Two hooks are exposed to Containers: `A` and `B`. [4]"},
            "affirmations": [
                {"numero": 1, "phrase": "Two hooks are exposed to Containers:", "cite": []}
            ],
        },
        {"statut_llm": "abstention", "llm": {"texte_brut": "x"}, "affirmations": []},
    ]
    recalculer_affirmations(details)
    assert details[0]["affirmations"][0]["cite"] == [4]
    assert details[1]["affirmations"] == []


def test_notation_a_l_aveugle(tmp_path: Path) -> None:
    from rag.evaluation.juge import ecrire_aveugle, lire_aveugle

    (tmp_path / "juge.json").write_text(json.dumps({"juge": "J", "date": "d"}), encoding="utf-8")
    (tmp_path / "notation.csv").write_text(
        "question_id;type;element;ref;texte;note;commentaire\n"
        "q1;un_passage;exactitude;;?;oui;ok\n"
        "q1;un_passage;affirmation;1;a;non;ajout\n"
        "q1;un_passage;citation;1;c;oui;ok\n",
        encoding="utf-8",
    )
    lignes = [
        {"question_id": "q1", "element": e, "ref": r, "texte": "t", "note_humaine": n}
        for e, r, n in [
            ("exactitude", "", "oui"),
            ("affirmation", "1", "oui"),
            ("citation", "1", ""),
        ]
    ]
    ecrire_aveugle(tmp_path / "verification-aveugle.csv", lignes)
    notes = {("q1", "exactitude", ""): True, ("q1", "affirmation", "1"): False}
    assert lire_aveugle(tmp_path / "verification-aveugle.csv", notes) == [
        (True, True),
        (False, True),
    ]
    a = bilan_juge(tmp_path)
    assert a is not None
    v = a["verification_aveugle"]
    assert v["elements"] == 2 and v["elements_a_noter"] == 3 and v["desaccords"] == 1
    assert v["non_juge"] == 1 and v["non_humain"] == 0
    texte = "\n".join(_section_juge(a))
    assert "à l'aveugle" in texte and "Aucune vérification" not in texte

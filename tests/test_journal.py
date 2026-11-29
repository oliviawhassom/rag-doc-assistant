"""Journal des requêtes (EF27) et absence de secrets (EF28)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from rag.config import Config, StockageConfig
from rag.generation import charger_version
from rag.generation.chaine import Resultat
from rag.journal import chemin_journal, entree, entree_refus, journaliser, masquer

VERSION = charger_version("p2")
CLE = "sk-ant-api03-AbCdEfGhIjKlMnOpQrStUvWxYz0123456789"


def _cfg(tmp_path: Path) -> Config:
    return Config(version="v-test", stockage=StockageConfig(dossier=tmp_path / "store"))


def _resultat(question: str = "What does Forbid do?") -> Resultat:
    return Resultat(
        question=question,
        langue="en",
        langue_detectee=True,
        statut="repondu",
        reponse="Forbid skips the new run [cron-jobs.md, Concurrency policy].",
        citations=[{"passage_id": "doc_a_c0001", "extrait": "…"}],
        passages_retrouves=[
            {"rang": 1, "passage_id": "doc_a_c0001", "source": "cron-jobs.md, X", "score": 0.9}
        ],
        latence_ms=15234,
        durees_ms={"recherche": 40, "generation": 15190},
        version_config="v-test",
        version_prompt="p2",
        controles={"citations_invalides": [], "phrases_sans_citation": []},
        llm={"modele": "qwen3.5:4b", "empreinte_modele": "sha256:d8b0", "texte_brut": "…"},
    )


def test_une_ligne_par_requete_avec_les_champs_d_ef27(tmp_path: Path) -> None:
    cfg = _cfg(tmp_path)
    journaliser(entree(_resultat(), cfg, VERSION), cfg)
    journaliser(entree(_resultat("Second?"), cfg, VERSION), cfg)
    lignes = chemin_journal(cfg).read_text(encoding="utf-8").splitlines()
    assert len(lignes) == 2
    e = json.loads(lignes[0])
    # EF27 : question, passages retrouvés, réponse, statut, latence et configuration.
    assert e["question"] == "What does Forbid do?"
    assert e["passages_retrouves"][0]["score"] == 0.9
    assert e["reponse"].startswith("Forbid skips")
    assert e["statut"] == "repondu" and e["latence_ms"] == 15234
    c = e["configuration"]
    assert c["version_prompt"] == "p2" and c["version_config"] == "v-test"  # EF21
    assert c["empreinte_prompt_systeme"] == VERSION.empreinte_systeme[:12]
    assert c["k"] == 5 and c["seuil_abstention"] == 0.80
    assert chemin_journal(cfg) == tmp_path / "store" / "journal" / "requetes.jsonl"


def test_journal_desactivable(tmp_path: Path) -> None:
    cfg = _cfg(tmp_path)
    cfg = cfg.model_copy(
        update={"journalisation": cfg.journalisation.model_copy(update={"actif": False})}
    )
    assert journaliser(entree(_resultat(), cfg, VERSION), cfg) is None
    assert not chemin_journal(cfg).exists()


def test_ef28_aucune_cle_ni_donnee_personnelle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Une clé dans l'environnement et des secrets collés dans la question, la
    réponse brute et les passages : aucun ne doit atteindre le fichier."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "valeur-secrete-de-l-environnement")
    question = (
        f"Pourquoi ma clé {CLE} échoue-t-elle ? api_key=abc123xyz789, token: tok_998877, "
        "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.payload.sig, "
        "URL https://olivia:motdepasse@registry.example.com/v2, écrire à jane.doe@example.com, "
        "et la variable vaut valeur-secrete-de-l-environnement"
    )
    r = _resultat(question)
    assert r.llm is not None
    r.llm["texte_brut"] = f"Use {CLE} [1]"
    r.passages_retrouves[0]["source"] = "password=hunter2-long"
    cfg = _cfg(tmp_path)
    journaliser(entree(r, cfg, VERSION), cfg)
    journaliser(entree_refus(question, "question trop longue", cfg), cfg)

    contenu = chemin_journal(cfg).read_text(encoding="utf-8")
    for secret in (
        CLE,
        "abc123xyz789",
        "tok_998877",
        "eyJhbGciOiJIUzI1NiJ9",
        "motdepasse",
        "jane.doe@example.com",
        "valeur-secrete-de-l-environnement",
        "hunter2-long",
    ):
        assert secret not in contenu, secret
    assert "[masqué]" in contenu and "[courriel masqué]" in contenu
    assert "Pourquoi ma clé" in contenu, "le reste de la question est gardé"


def test_masquer_laisse_le_texte_ordinaire() -> None:
    texte = "kubectl apply -f pod.yaml ; empreinte sha256:d8b0f5e9760cd1682034f292d7ef72ec"
    assert masquer(texte, []) == texte


def test_refus_journalise_avec_question_tronquee(tmp_path: Path) -> None:
    cfg = _cfg(tmp_path)
    journaliser(entree_refus("x" * 5000, "question trop longue", cfg), cfg)
    e = json.loads(chemin_journal(cfg).read_text(encoding="utf-8"))
    assert e["statut"] == "erreur" and e["longueur_question"] == 5000
    assert len(e["question"]) == 1001

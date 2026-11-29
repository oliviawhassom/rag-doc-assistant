"""``rag ask`` de bout en bout, avec le vrai index et le vrai LLM (module 4b, D23).

Marqués « slow » ; sautés si l'index du dépôt (``store/``, construit par
``rag ingest``) ou le modèle d'Ollama manquent. Les lancer avec :

    python -m pytest -m slow tests/test_ask_reel.py

Le journal est désactivé pour ces tests : ils ne doivent pas écrire dans le
journal réel de l'utilisatrice.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
import yaml

from rag.chunking import PassageStore
from rag.cli import main
from rag.config import load_config
from rag.generation import LLMIndisponible, OllamaGenerateur

pytestmark = pytest.mark.slow

RACINE = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def config(tmp_path_factory: pytest.TempPathFactory) -> str:
    chemin_defaut = RACINE / "configs" / "default.yaml"
    cfg = load_config(chemin_defaut)
    store = RACINE / cfg.stockage.dossier
    if not PassageStore(store, cfg.decoupage.identifiant).existe():
        pytest.skip("index absent : lancer « rag ingest data/corpus/kubernetes »")
    try:
        OllamaGenerateur(cfg.generation).empreinte_modele()
    except LLMIndisponible as exc:
        pytest.skip(f"Ollama ou le modèle indisponible : {exc}")

    brut = yaml.safe_load(chemin_defaut.read_text(encoding="utf-8"))
    brut["stockage"]["dossier"] = str(store)
    brut["journalisation"]["actif"] = False
    chemin = tmp_path_factory.mktemp("config") / "config.yaml"
    chemin.write_text(yaml.safe_dump(brut, allow_unicode=True), encoding="utf-8")
    return str(chemin)


def _demander(question: str, config: str, capsys: pytest.CaptureFixture[str]) -> dict[str, Any]:
    code = main(["ask", question, "--config", config, "--json"])
    sortie = capsys.readouterr().out
    assert code == 0, sortie
    resultat: dict[str, Any] = json.loads(sortie)
    return resultat


def test_question_francaise_reponse_citee_en_francais(
    config: str, capsys: pytest.CaptureFixture[str]
) -> None:
    r = _demander("Que fait la politique de concurrence Forbid d'un CronJob ?", config, capsys)
    assert r["statut"] == "repondu", r
    assert r["langue"] == "fr"
    assert any(c["nom_fichier"] == "cron-jobs.md" for c in r["citations"]), r["citations"]
    assert "[cron-jobs.md, " in r["reponse"]
    assert r["controles"]["citations_invalides"] == []


def test_question_hors_corpus_abstention(config: str, capsys: pytest.CaptureFixture[str]) -> None:
    r = _demander("Quelle est la capitale de l'Australie ?", config, capsys)
    assert r["statut"] == "abstention", r
    assert r["reponse"] == "Information introuvable dans le corpus"
    assert r["citations"] == []

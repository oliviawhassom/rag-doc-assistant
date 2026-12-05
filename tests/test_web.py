"""Démo web (D29) : page, API, limites ; LLM et recherche factices, vrai serveur HTTP."""

from __future__ import annotations

import json
import threading
import urllib.error
import urllib.request
from collections.abc import Iterator
from pathlib import Path

import pytest

from rag.config import Config, StockageConfig
from rag.generation import ReponseLLM, charger_version
from rag.generation.chaine import Resultat, repondre
from rag.generation.prompt import PromptConstruit
from rag.models import Passage
from rag.web import (
    Assistant,
    File,
    Limiteur,
    ServiceIndisponible,
    charger_assistant,
    creer_serveur,
)

PASSAGE = Passage(
    passage_id="doc_a_c0001",
    document_id="doc_a",
    page_debut=1,
    page_fin=1,
    titre_section="Concurrency policy",
    texte="Forbid skips the new run if the previous one has not finished.",
    nb_tokens=12,
    config_decoupage="c",
)


class LLM:
    def __init__(self, texte: str) -> None:
        self.texte = texte

    def generer(self, prompt: PromptConstruit) -> ReponseLLM:
        return ReponseLLM(self.texte, "qwen3.5:4b", "sha256:d8b0", 900, 40, 1.0)


def _assistant(tmp_path: Path, texte: str, score: float = 0.9) -> Assistant:
    cfg = Config(version="v-test", stockage=StockageConfig(dossier=tmp_path / "store"))
    version = charger_version("p2")

    def rechercher(q: str, k: int) -> list[tuple[Passage, float]]:
        return [(PASSAGE, score)]

    def repondre_question(q: str) -> Resultat:
        return repondre(q, cfg, rechercher, LLM(texte), version, {"doc_a": "cron-jobs.md"})

    return Assistant(cfg, repondre_question)


@pytest.fixture
def serveur(tmp_path: Path) -> Iterator[str]:
    s = creer_serveur(_assistant(tmp_path, "Forbid skips the new run [1]."), "127.0.0.1", 0)
    fil = threading.Thread(target=s.serve_forever, daemon=True)
    fil.start()
    yield f"http://127.0.0.1:{s.server_address[1]}"
    s.shutdown()
    s.server_close()


def _post(url: str, corps: bytes, entetes: dict[str, str] | None = None) -> tuple[int, dict]:  # type: ignore[type-arg]
    requete = urllib.request.Request(
        url + "/api/ask",
        data=corps,
        headers={"Content-Type": "application/json", **(entetes or {})},
    )
    try:
        with urllib.request.urlopen(requete, timeout=10) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read())


def _question(texte: str) -> bytes:
    return json.dumps({"question": texte}).encode()


def test_page_et_sante(serveur: str) -> None:
    with urllib.request.urlopen(serveur + "/", timeout=10) as r:
        page = r.read().decode("utf-8")
        assert r.headers["Content-Type"].startswith("text/html")
    assert "je ne sais pas" in page and "/api/ask" in page
    with urllib.request.urlopen(serveur + "/api/sante", timeout=10) as r:
        assert json.loads(r.read()) == {"statut": "ok", "modele": "qwen3.5:4b"}


def test_reponse_citee_format_6_2(serveur: str) -> None:
    code, donnees = _post(serveur, _question("What does Forbid do?"))
    assert code == 200
    assert donnees["statut"] == "repondu"
    assert "[cron-jobs.md, Concurrency policy]" in donnees["reponse"]
    assert donnees["citations"][0]["nom_fichier"] == "cron-jobs.md"


@pytest.mark.parametrize(
    "corps",
    [
        b"",
        b"pas du json",
        json.dumps({"question": 3}).encode(),
        _question("  "),
        _question("x" * 1001),
    ],
)
def test_requetes_invalides_400(serveur: str, corps: bytes) -> None:
    code, donnees = _post(serveur, corps)
    assert code == 400 and donnees["erreur"]


def test_route_inconnue_404(serveur: str) -> None:
    with pytest.raises(urllib.error.HTTPError) as exc:
        urllib.request.urlopen(serveur + "/secret", timeout=10)
    assert exc.value.code == 404


def test_limite_par_adresse_429(serveur: str) -> None:
    entetes = {"X-Forwarded-For": "1.2.3.4, 203.0.113.9"}
    codes = [_post(serveur, _question("Forbid?"), entetes)[0] for _ in range(5)]
    assert codes == [200, 200, 200, 200, 429]
    # Une autre adresse (dernière du X-Forwarded-For, ajoutée par le proxy) n'est pas bloquée,
    # même si le client falsifie la première.
    assert (
        _post(serveur, _question("Forbid?"), {"X-Forwarded-For": "1.2.3.4, 198.51.100.7"})[0] == 200
    )


def test_limiteur_fenetres() -> None:
    t = [0.0]
    lim = Limiteur(par_minute=2, par_heure=3, horloge=lambda: t[0])
    assert lim.autoriser("a") and lim.autoriser("a") and not lim.autoriser("a")
    t[0] = 61
    assert lim.autoriser("a") and not lim.autoriser("a")  # 3 dans l'heure
    t[0] = 3700
    assert lim.autoriser("a")


def test_file_refuse_au_dela_de_l_attente() -> None:
    f = File(attente_max=1)
    assert f.entrer()  # en cours
    entree_attente: list[bool] = []
    fil = threading.Thread(target=lambda: entree_attente.append(f.entrer()))
    fil.start()  # en attente
    for _ in range(100):
        if f._presents == 2:
            break
        threading.Event().wait(0.01)
    assert not f.entrer()  # une en cours + une en attente : refusée
    f.sortir()
    fil.join(timeout=2)
    assert entree_attente == [True]
    f.sortir()


def test_assistant_sans_index(tmp_path: Path) -> None:
    cfg = Config(version="v-test", stockage=StockageConfig(dossier=tmp_path / "vide"))
    with pytest.raises(ServiceIndisponible, match="rag ingest"):
        charger_assistant(cfg)

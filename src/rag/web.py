"""Démo web de l'assistant : ``rag serve`` (D29).

Une page (question, réponse citée, sources) et une API JSON, servies par la
bibliothèque standard (``http.server``) : aucune dépendance ajoutée.

- ``GET /`` : la page ;
- ``POST /api/ask`` avec ``{"question": "..."}`` : la réponse au format de la
  section 6.2 (``Resultat.format_api``) ;
- ``GET /api/sante`` : état du service (pour Coolify / Docker).

Ouvert au public, le service se protège :

- **une génération à la fois** : sur processeur, deux générations simultanées
  ralentissent les deux ; les suivantes attendent, au plus ``ATTENTE_MAX``,
  au-delà le service répond 503 « occupé » ;
- **limite par adresse** : ``LIMITE_MINUTE`` questions par minute et
  ``LIMITE_HEURE`` par heure (429 au-delà) ;
- **taille des requêtes** : corps de ``CORPS_MAX`` octets au plus, question de
  ``recherche.question_max_caracteres`` au plus (ENF10).

Chaque question est journalisée comme avec ``rag ask`` (EF27, secrets masqués) ;
la page le dit.
"""

from __future__ import annotations

import json
import logging
import threading
import time
from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass, field
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib import resources
from typing import Any

from rag.chunking import PassageStore
from rag.config import Config
from rag.generation import OllamaGenerateur, charger_version
from rag.generation.chaine import QuestionInvalide, Resultat, noms_affiches, repondre
from rag.index import MoteurRecherche, charger_encodeur, charger_index_a_jour, resoudre_revision
from rag.ingestion import DocumentStore
from rag.journal import entree, entree_refus, journaliser
from rag.models import Passage

log = logging.getLogger(__name__)

ATTENTE_MAX = 3  # questions qui peuvent attendre la génération en cours
LIMITE_MINUTE = 4
LIMITE_HEURE = 30
CORPS_MAX = 8_192


class ServiceIndisponible(Exception):
    """L'index ou le modèle n'a pas pu être chargé : le service ne démarre pas."""


@dataclass
class Assistant:
    """Ce qu'il faut pour répondre : chargé une fois au démarrage."""

    cfg: Config
    repondre: Callable[[str], Resultat]


def charger_assistant(cfg: Config) -> Assistant:
    """Charge passages, index, encodeur et client LLM, comme ``rag ask``."""
    store = PassageStore(cfg.stockage.dossier, cfg.decoupage.identifiant)
    if not store.existe():
        raise ServiceIndisponible("aucun passage pour cette configuration : lancer « rag ingest »")
    passages = store.lire_tous()
    e = cfg.embeddings
    try:
        version = charger_version(cfg.generation.version_prompt)
        generateur = OllamaGenerateur(cfg.generation)
        revision = resoudre_revision(e.modele, e.revision)
        index, _ = charger_index_a_jour(passages, cfg, revision)
        encodeur = charger_encodeur(e, revision)
    except Exception as exc:  # message clair au démarrage, quelle que soit la cause
        raise ServiceIndisponible(str(exc)) from exc
    noms = noms_affiches(DocumentStore(cfg.stockage.dossier).list_documents())
    moteur = MoteurRecherche(index, passages, encodeur, e)

    def rechercher(texte: str, nombre: int) -> list[tuple[Passage, float]]:
        return [(r.passage, r.score) for r in moteur.rechercher(texte, nombre)]

    def repondre_question(question: str) -> Resultat:
        resultat = repondre(question, cfg, rechercher, generateur, version, noms)
        journaliser(entree(resultat, cfg, version), cfg)
        return resultat

    return Assistant(cfg, repondre_question)


@dataclass
class Limiteur:
    """Fenêtres glissantes par adresse : ``par_minute`` et ``par_heure``."""

    par_minute: int = LIMITE_MINUTE
    par_heure: int = LIMITE_HEURE
    horloge: Callable[[], float] = time.monotonic
    _vus: dict[str, deque[float]] = field(default_factory=lambda: defaultdict(deque))
    _verrou: threading.Lock = field(default_factory=threading.Lock)

    def autoriser(self, adresse: str) -> bool:
        maintenant = self.horloge()
        with self._verrou:
            vus = self._vus[adresse]
            while vus and maintenant - vus[0] > 3600:
                vus.popleft()
            derniere_minute = sum(1 for t in vus if maintenant - t <= 60)
            if derniere_minute >= self.par_minute or len(vus) >= self.par_heure:
                return False
            vus.append(maintenant)
            return True


class File:
    """Une génération à la fois ; au plus ``attente_max`` questions en attente."""

    def __init__(self, attente_max: int = ATTENTE_MAX) -> None:
        self._verrou = threading.Lock()
        self._compte = threading.Lock()
        self._presents = 0
        self.attente_max = attente_max

    def entrer(self) -> bool:
        with self._compte:
            if self._presents > self.attente_max:  # une en cours + attente_max en attente
                return False
            self._presents += 1
        self._verrou.acquire()
        return True

    def sortir(self) -> None:
        self._verrou.release()
        with self._compte:
            self._presents -= 1


def _page() -> bytes:
    return resources.files("rag").joinpath("web_page.html").read_bytes()


def creer_serveur(
    assistant: Assistant,
    hote: str = "0.0.0.0",
    port: int = 8000,
    limiteur: Limiteur | None = None,
    file: File | None = None,
) -> ThreadingHTTPServer:
    limites: Limiteur = limiteur or Limiteur()
    attente: File = file or File()
    cfg = assistant.cfg
    page = _page()

    class Gestionnaire(BaseHTTPRequestHandler):
        server_version = "rag-doc-assistant"

        def log_message(self, format: str, *args: Any) -> None:
            log.info("%s %s", self.address_string(), format % args)

        def _adresse(self) -> str:
            # Derrière le proxy de Coolify (Traefik) : la DERNIÈRE adresse transmise,
            # celle qu'ajoute le proxy ; les premières viennent du client et se falsifient.
            transmise = self.headers.get("X-Forwarded-For", "")
            return transmise.split(",")[-1].strip() or self.client_address[0]

        def _envoyer(self, code: int, corps: bytes, type_: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", type_)
            self.send_header("Content-Length", str(len(corps)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(corps)

        def _json(self, code: int, donnees: dict[str, Any]) -> None:
            corps = json.dumps(donnees, ensure_ascii=False).encode("utf-8")
            self._envoyer(code, corps, "application/json; charset=utf-8")

        def do_GET(self) -> None:
            if self.path in ("/", "/index.html"):
                self._envoyer(HTTPStatus.OK, page, "text/html; charset=utf-8")
            elif self.path == "/api/sante":
                self._json(HTTPStatus.OK, {"statut": "ok", "modele": cfg.generation.modele})
            else:
                self._json(HTTPStatus.NOT_FOUND, {"erreur": "introuvable"})

        def do_POST(self) -> None:
            if self.path != "/api/ask":
                self._json(HTTPStatus.NOT_FOUND, {"erreur": "introuvable"})
                return
            try:
                taille = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                taille = -1
            if not 0 < taille <= CORPS_MAX:
                self._json(HTTPStatus.BAD_REQUEST, {"erreur": "requête vide ou trop grande"})
                return
            try:
                question = json.loads(self.rfile.read(taille)).get("question", "")
            except (ValueError, AttributeError):
                self._json(HTTPStatus.BAD_REQUEST, {"erreur": 'JSON attendu : {"question": …}'})
                return
            if not isinstance(question, str):
                self._json(HTTPStatus.BAD_REQUEST, {"erreur": "la question doit être un texte"})
                return
            q = question.strip()
            maximum = cfg.recherche.question_max_caracteres
            if not q or len(q) > maximum:
                motif = "question vide" if not q else f"question de plus de {maximum} caractères"
                journaliser(entree_refus(question, motif, cfg), cfg)
                self._json(HTTPStatus.BAD_REQUEST, {"erreur": motif})
                return
            if not limites.autoriser(self._adresse()):
                self._json(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    {"erreur": "trop de questions d'affilée : réessayez dans une minute"},
                )
                return
            if not attente.entrer():
                self._json(
                    HTTPStatus.SERVICE_UNAVAILABLE,
                    {"erreur": "l'assistant est occupé : réessayez dans un instant"},
                )
                return
            try:
                resultat = assistant.repondre(q)
            except QuestionInvalide as exc:
                self._json(HTTPStatus.BAD_REQUEST, {"erreur": str(exc)})
                return
            finally:
                attente.sortir()
            code = HTTPStatus.BAD_GATEWAY if resultat.statut == "erreur" else HTTPStatus.OK
            self._json(code, resultat.format_api())

    return ThreadingHTTPServer((hote, port), Gestionnaire)

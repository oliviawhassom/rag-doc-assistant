"""Journal des requêtes (EF27, EF28, D18, D23).

Une ligne JSON par question posée, ajoutée à ``<stockage>/<journalisation.fichier>``
(par défaut ``store/journal/requetes.jsonl``) :

- la question et sa langue ;
- les passages retrouvés (identifiant, source, score) ;
- la réponse, le statut (``repondu``, ``abstention``, ``erreur``) et la raison
  d'une abstention (règle, score, seuil) ou d'une erreur ;
- les contrôles (citations invalides, phrases sans citation) ;
- la latence ;
- la configuration : versions de la configuration et du prompt, empreintes du
  prompt, modèle et empreinte de ses poids, k, seuil, découpage, embeddings.

EF28 : aucune clé ni donnée personnelle. Le journal n'enregistre que des champs
choisis, jamais la configuration entière. Toutes ses chaînes passent en outre par
``masquer`` : clés d'API (« sk-… »), jetons « Bearer », valeurs de
« api_key= », « token: », « password= »…, identifiants dans une URL, adresses
électroniques, et toute valeur d'une variable d'environnement dont le nom évoque
un secret (``*KEY*``, ``*TOKEN*``, ``*SECRET*``, ``*PASSWORD*``). Une question
qui contient une clé collée par erreur est donc journalisée sans elle.
"""

from __future__ import annotations

import json
import os
import re
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from rag.config import Config
from rag.generation.chaine import Resultat
from rag.generation.prompt import VersionPrompt

MASQUE = "[masqué]"

_MOTIFS_SECRETS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}"), MASQUE),
    (re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/\-]+=*"), f"Bearer {MASQUE}"),
    (
        re.compile(
            r"(?i)\b(api[_\-]?key|access[_\-]?key|secret|token|password|passwd|mot[_ ]de[_ ]passe)"
            r"(\s*[:=]\s*)(\"[^\"]*\"|'[^']*'|\S+)"
        ),
        rf"\1\2{MASQUE}",
    ),
    (re.compile(r"(?i)\b(https?://)[^/\s:@]+:[^/\s@]+@"), rf"\1{MASQUE}@"),
    (re.compile(r"[\w.+\-]+@[\w\-]+(\.[\w\-]+)+"), "[courriel masqué]"),
)
_NOM_SECRET = re.compile(r"KEY|TOKEN|SECRET|PASSWORD|PASSWD", re.IGNORECASE)
LONGUEUR_MIN_SECRET_ENV = 8


def _secrets_environnement() -> list[str]:
    return sorted(
        (
            valeur
            for nom, valeur in os.environ.items()
            if _NOM_SECRET.search(nom) and len(valeur) >= LONGUEUR_MIN_SECRET_ENV
        ),
        key=len,
        reverse=True,
    )


def masquer(texte: str, secrets_env: list[str] | None = None) -> str:
    for valeur in secrets_env if secrets_env is not None else _secrets_environnement():
        texte = texte.replace(valeur, MASQUE)
    for motif, remplacement in _MOTIFS_SECRETS:
        texte = motif.sub(remplacement, texte)
    return texte


def _masquer_tout(valeur: Any, secrets_env: list[str]) -> Any:
    if isinstance(valeur, str):
        return masquer(valeur, secrets_env)
    if isinstance(valeur, dict):
        return {k: _masquer_tout(v, secrets_env) for k, v in valeur.items()}
    if isinstance(valeur, list | tuple):
        return [_masquer_tout(v, secrets_env) for v in valeur]
    return valeur


def _configuration(cfg: Config, version: VersionPrompt | None) -> dict[str, Any]:
    g = cfg.generation
    return {
        "version_config": cfg.version,
        "version_prompt": version.version if version else g.version_prompt,
        "empreinte_prompt_systeme": version.empreinte_systeme[:12] if version else None,
        "empreinte_prompt_gabarit": version.empreinte_gabarit[:12] if version else None,
        "modele": g.modele,
        "empreinte_attendue": g.empreinte_attendue,
        "k": cfg.recherche.k,
        "seuil_abstention": cfg.recherche.seuil_abstention,
        "decoupage": cfg.decoupage.identifiant,
        "embeddings": f"{cfg.embeddings.modele}@{(cfg.embeddings.revision or '')[:10]}",
    }


def _horodatage() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def entree(resultat: Resultat, cfg: Config, version: VersionPrompt | None) -> dict[str, Any]:
    brute = {
        "horodatage": _horodatage(),
        "question": resultat.question,
        "langue": resultat.langue,
        "langue_detectee": resultat.langue_detectee,
        "statut": resultat.statut,
        "reponse": resultat.reponse,
        "raison_abstention": resultat.raison_abstention,
        "erreur": resultat.erreur,
        "passages_retrouves": resultat.passages_retrouves,
        "citations": [c["passage_id"] for c in resultat.citations],
        "controles": resultat.controles,
        "latence_ms": resultat.latence_ms,
        "durees_ms": resultat.durees_ms,
        "llm": resultat.llm,
        "configuration": _configuration(cfg, version),
    }
    return dict(_masquer_tout(brute, _secrets_environnement()))


def entree_refus(question: str, motif: str, cfg: Config) -> dict[str, Any]:
    """Une question refusée avant toute recherche (ENF10) est aussi journalisée."""
    maximum = cfg.recherche.question_max_caracteres
    tronquee = question if len(question) <= maximum else question[:maximum] + "…"
    brute = {
        "horodatage": _horodatage(),
        "question": tronquee,
        "longueur_question": len(question),
        "statut": "erreur",
        "erreur": motif,
        "configuration": _configuration(cfg, None),
    }
    return dict(_masquer_tout(brute, _secrets_environnement()))


def chemin_journal(cfg: Config) -> Path:
    return cfg.stockage.dossier / cfg.journalisation.fichier


def journaliser(ligne: dict[str, Any], cfg: Config) -> Path | None:
    if not cfg.journalisation.actif:
        return None
    chemin = chemin_journal(cfg)
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
    return chemin

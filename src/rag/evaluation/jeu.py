"""Jeux de questions (section 4.2 du cahier des charges, modèle « Question de test »).

Un jeu est un fichier JSONL versionné, une question par ligne. Les champs sont
ceux du cahier des charges, plus ``langue`` (décision D2) :

    {"question_id": "cal-01", "question": "…", "type": "un_passage", "langue": "en",
     "reponse_reference": "…",
     "sources_reference": [{"document_id": "doc_…", "titre_section": "A > B"}]}

Une source de référence désigne un document et, au choix, un titre de section
(chemin complet, séparateur « > », décision D3) ou une page (PDF sans titres).

Le chargement est strict : un champ inconnu, un type hors énumération ou un
identifiant en double arrête tout, avec le numéro de ligne. Un jeu à moitié lu
donnerait des chiffres faux sans que personne ne le voie.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

TypeQuestion = Literal["un_passage", "multi_passages", "sans_reponse", "ambigue"]
TYPES: tuple[TypeQuestion, ...] = ("un_passage", "multi_passages", "sans_reponse", "ambigue")


class SourceReference(BaseModel):
    """Un endroit du corpus où se trouve (une partie de) la réponse."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    document_id: str = Field(min_length=1)
    titre_section: str | None = None
    page: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def _section_ou_page(self) -> SourceReference:
        if (self.titre_section is None) == (self.page is None):
            raise ValueError("indiquer soit titre_section, soit page (exactement l'un des deux)")
        return self

    def decrire(self) -> str:
        lieu = self.titre_section if self.titre_section is not None else f"page {self.page}"
        return f"{self.document_id} :: {lieu}"


class QuestionTest(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")

    question_id: str = Field(min_length=1)
    question: str = Field(min_length=1)
    type: TypeQuestion
    langue: Literal["fr", "en"]
    reponse_reference: str
    sources_reference: tuple[SourceReference, ...]

    @model_validator(mode="after")
    def _coherence(self) -> QuestionTest:
        if self.type == "sans_reponse":
            if self.sources_reference or self.reponse_reference.strip():
                raise ValueError("une question sans_reponse n'a ni réponse ni source de référence")
        else:
            if not self.sources_reference:
                raise ValueError(f"une question {self.type} a au moins une source de référence")
            if not self.reponse_reference.strip():
                raise ValueError(f"une question {self.type} a une réponse de référence")
        if self.type == "multi_passages" and len(set(self.sources_reference)) < 2:
            raise ValueError("une question multi_passages a au moins deux sources distinctes")
        return self


@dataclass(frozen=True)
class Jeu:
    nom: str
    empreinte: str  # SHA-256 du fichier : prouve dans le rapport quel jeu a servi
    questions: tuple[QuestionTest, ...]


def charger_jeu(chemin: Path) -> Jeu:
    contenu = chemin.read_bytes()
    questions: list[QuestionTest] = []
    vus: set[str] = set()
    for numero, ligne in enumerate(contenu.decode("utf-8").splitlines(), start=1):
        if not ligne.strip():
            continue
        try:
            q = QuestionTest.model_validate(json.loads(ligne))
        except (json.JSONDecodeError, ValidationError) as exc:
            raise ValueError(f"{chemin.name}, ligne {numero} : {exc}") from exc
        if q.question_id in vus:
            raise ValueError(
                f"{chemin.name}, ligne {numero} : question_id « {q.question_id} » en double"
            )
        vus.add(q.question_id)
        questions.append(q)
    if not questions:
        raise ValueError(f"{chemin.name} : aucune question")
    return Jeu(chemin.stem, hashlib.sha256(contenu).hexdigest(), tuple(questions))

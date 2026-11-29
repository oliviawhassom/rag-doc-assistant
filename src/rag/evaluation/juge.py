"""Notation par un juge IA, vérifiée par un humain sur un échantillon (section 7.3, D27).

Les notes de ``notation.csv`` peuvent venir d'un juge IA plutôt que d'un humain.
Le dossier de l'évaluation contient alors :

- ``juge.json`` : qui a noté, quand, comment ;
- ``verification.csv`` : un échantillon de questions tirées au hasard (graine fixe),
  avec la note du juge, sa justification, et une colonne « accord » que l'humain
  remplit (oui / non) ;
- ``verification.md`` : la fiche lisible de cet échantillon.

Le rapport donne alors l'accord observé et le kappa de Cohen entre le juge et
l'humain. Le label humain d'un élément est la note du juge s'il y a accord,
l'inverse sinon. La section 7.3 demande 50 réponses notées à la main et un kappa
d'au moins 0,6 pour se fier au juge seul ; un échantillon plus petit donne une
indication, que le rapport présente comme telle.

Limite : l'humain voit la note du juge avant de se prononcer (vérification, pas
notation à l'aveugle) ; l'accord peut s'en trouver surestimé.
"""

from __future__ import annotations

import csv
import json
import random
from pathlib import Path
from typing import Any

from rag.evaluation.metriques import FAUX, VRAI

COLONNES_VERIFICATION = [
    "question_id",
    "element",
    "ref",
    "texte",
    "note_juge",
    "justification",
    "accord",
]


def tirer_questions(question_ids: list[str], n: int, graine: int) -> list[str]:
    """Échantillon reproductible, dans l'ordre du jeu."""
    tirees = set(random.Random(graine).sample(sorted(question_ids), min(n, len(question_ids))))
    return [q for q in question_ids if q in tirees]


def ecrire_verification(chemin: Path, lignes: list[dict[str, str]]) -> None:
    with chemin.open("w", encoding="utf-8-sig", newline="") as f:
        ecrivain = csv.DictWriter(f, fieldnames=COLONNES_VERIFICATION, delimiter=";")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)


def _oui_non(valeur: str, ligne: int, colonne: str) -> bool | None:
    v = valeur.strip().lower()
    if not v:
        return None
    if v in VRAI or v == "d'accord":
        return True
    if v in FAUX or v == "pas d'accord":
        return False
    raise ValueError(f"verification.csv, ligne {ligne} : « {valeur} » illisible ({colonne})")


def lire_verification(chemin: Path) -> list[tuple[bool, bool]]:
    """(note du juge, label humain) pour chaque élément où l'accord est renseigné."""
    brut = chemin.read_bytes()
    try:
        texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        texte = brut.decode("cp1252")
    entete = texte.splitlines()[0]
    separateur = ";" if entete.count(";") >= entete.count(",") else ","
    paires = []
    for numero, ligne in enumerate(csv.DictReader(texte.splitlines(), delimiter=separateur), 2):
        accord = _oui_non(ligne.get("accord") or "", numero, "accord")
        juge = _oui_non(ligne.get("note_juge") or "", numero, "note_juge")
        if accord is None or juge is None:
            continue
        paires.append((juge, juge if accord else not juge))
    return paires


def accord(paires: list[tuple[bool, bool]]) -> dict[str, Any]:
    """Accord observé et kappa de Cohen (None si non défini : tout identique)."""
    n = len(paires)
    if not n:
        return {"elements": 0, "accord": None, "kappa": None}
    observe = sum(1 for j, h in paires if j == h) / n
    juge_oui = sum(1 for j, _ in paires if j) / n
    humain_oui = sum(1 for _, h in paires if h) / n
    attendu = juge_oui * humain_oui + (1 - juge_oui) * (1 - humain_oui)
    kappa = None if attendu >= 1 else (observe - attendu) / (1 - attendu)
    return {
        "elements": n,
        "accord": round(observe, 4),
        "kappa": round(kappa, 4) if kappa is not None else None,
        "desaccords": sum(1 for j, h in paires if j != h),
    }


def bilan_juge(dossier: Path) -> dict[str, Any] | None:
    """Ce que le rapport dit du juge, ou None si la notation est humaine."""
    chemin_juge = dossier / "juge.json"
    if not chemin_juge.exists():
        return None
    juge = json.loads(chemin_juge.read_text(encoding="utf-8"))
    verification = dossier / "verification.csv"
    if verification.exists():
        texte = verification.read_text(encoding="utf-8-sig", errors="replace")
        lignes = list(csv.DictReader(texte.splitlines(), delimiter=";"))
        juge["verification"] = {
            **accord(lire_verification(verification)),
            "questions": sorted({ligne["question_id"] for ligne in lignes}),
            "elements_a_verifier": len(lignes),
        }
    return dict(juge)

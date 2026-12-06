"""Métriques de la section 7.2, intervalles de confiance et fiche de notation (D26).

Métriques calculées par le code, à partir de l'exécution :

- **Recall@5** et **MRR** (recherche) ;
- **rappel d'abstention** : part des questions ``sans_reponse`` où le système
  s'abstient ;
- **abstentions à tort** : part des questions qui ont une réponse de référence
  (``un_passage``, ``multi_passages``, ``ambigue``) où il s'abstient ;
- **latence** médiane, p95 (rang ⌈0,95 n⌉) et maximale ; **coût** (0 en local) ;
- en plus : bonne langue, phrases dans l'autre langue, citations invalides,
  phrases sans citation, erreurs.

Métriques notées à la main, dans la fiche ``notation.csv`` :

- **exactitude** : part des réponses données (questions avec référence)
  équivalentes à la référence ; l'« exactitude sur l'ensemble » compte en plus
  une abstention ou une erreur comme une réponse fausse ;
- **fidélité** : part des affirmations (phrases factuelles) soutenues par un
  passage cité ; une phrase sans citation est notée « non » d'office ;
- **précision des citations** : part des passages cités qui contiennent bien
  l'information.

Une métrique ne compte que les éléments notés ; le rapport dit combien le sont.

Intervalles à 95 % : bootstrap (section 7.3), 1 000 rééchantillonnages des
questions avec la graine de la configuration. Chaque métrique est un rapport
Σ numérateurs / Σ dénominateurs sur les questions concernées, ce qui traite de la
même façon une part de questions et une part d'affirmations.
"""

from __future__ import annotations

import csv
import math
import random
import statistics
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from rag.evaluation.execution import latence_au_seuil, statut_au_seuil

AVEC_REFERENCE = ("un_passage", "multi_passages", "ambigue")
COLONNES = ["question_id", "type", "element", "ref", "texte", "note", "commentaire"]
VRAI = {"oui", "o", "yes", "y", "1", "vrai", "true", "x"}
FAUX = {"non", "n", "no", "0", "faux", "false"}
REPLICATIONS = 1000

# Cibles initiales de la section 7.2 ; ENF01 révisé à 20 s (D22).
CIBLES: dict[str, tuple[str, float]] = {
    "recall@5": (">=", 0.80),
    "mrr@5": (">=", 0.60),
    "exactitude": (">=", 0.70),
    "fidelite": (">=", 0.90),
    "precision_citations": (">=", 0.90),
    "rappel_abstention": (">=", 0.80),
    "abstentions_a_tort": ("<=", 0.10),
    "latence_p95_s": ("<=", 20.0),
}

Paires = list[tuple[float, float]]


# --- Fiche de notation ---------------------------------------------------------------------------


def lignes_notation(details: Sequence[dict[str, Any]]) -> list[dict[str, str]]:
    """Les éléments à noter, pour chaque question à laquelle le LLM a répondu (sans
    la règle du score : on note aussi ce qu'un seuil plus bas laisserait passer)."""
    lignes = []
    for d in details:
        if d["statut_llm"] != "repondu":
            continue
        base = {"question_id": d["question_id"], "type": d["type"]}
        if d["type"] in AVEC_REFERENCE:
            lignes.append(
                {
                    **base,
                    "element": "exactitude",
                    "ref": "",
                    "texte": "réponse équivalente à la référence ?",
                    "note": "",
                    "commentaire": "",
                }
            )
        for a in d["affirmations"]:
            sans = not a["cite"]
            lignes.append(
                {
                    **base,
                    "element": "affirmation",
                    "ref": str(a["numero"]),
                    "texte": a["phrase"],
                    "note": "non" if sans else "",
                    "commentaire": "sans citation (non d'office)" if sans else "",
                }
            )
        for c in d["citations"]:
            lieu = c["section"] or f"p. {c['page']}"
            lignes.append(
                {
                    **base,
                    "element": "citation",
                    "ref": str(c["numero"]),
                    "texte": f"[{c['numero']}] {c['nom_fichier']} › {lieu}",
                    "note": "",
                    "commentaire": "",
                }
            )
    return lignes


def ecrire_notation(chemin: Path, lignes: list[dict[str, str]]) -> None:
    # UTF-8 avec BOM et « ; » : Excel en français l'ouvre directement, accents compris.
    with chemin.open("w", encoding="utf-8-sig", newline="") as f:
        ecrivain = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)


def _valeur(note: str, ligne: int) -> bool | None:
    n = note.strip().lower()
    if not n:
        return None
    if n in VRAI:
        return True
    if n in FAUX:
        return False
    raise ValueError(f"notation.csv, ligne {ligne} : note « {note} » illisible (oui ou non)")


def lire_notation(chemin: Path) -> dict[tuple[str, str, str], bool]:
    """(question_id, element, ref) -> note. Accepte « ; » ou « , », UTF-8 ou Windows-1252
    (selon la façon dont Excel a enregistré le fichier)."""
    brut = chemin.read_bytes()
    try:
        texte = brut.decode("utf-8-sig")
    except UnicodeDecodeError:
        texte = brut.decode("cp1252")
    separateur = (
        ";" if texte.splitlines()[0].count(";") >= texte.splitlines()[0].count(",") else ","
    )
    lecteur = csv.DictReader(texte.splitlines(), delimiter=separateur)
    manquantes = {"question_id", "element", "ref", "note"} - set(lecteur.fieldnames or [])
    if manquantes:
        raise ValueError(f"notation.csv : colonnes manquantes {sorted(manquantes)}")
    notes: dict[tuple[str, str, str], bool] = {}
    for numero, ligne in enumerate(lecteur, start=2):
        valeur = _valeur(ligne.get("note") or "", numero)
        if valeur is not None:
            notes[(ligne["question_id"], ligne["element"], (ligne["ref"] or "").strip())] = valeur
    return notes


# --- Calcul -------------------------------------------------------------------------------------


def _rapport(paires: Paires) -> float | None:
    den = sum(d for _, d in paires)
    return sum(n for n, _ in paires) / den if den else None


def intervalle(paires: Paires, graine: int, replications: int = REPLICATIONS) -> list[float] | None:
    """Intervalle à 95 % par bootstrap des questions (percentiles 2,5 et 97,5)."""
    if not paires or not sum(d for _, d in paires):
        return None
    hasard = random.Random(graine)
    valeurs = []
    for _ in range(replications):
        tirage = [paires[hasard.randrange(len(paires))] for _ in paires]
        v = _rapport(tirage)
        if v is not None:
            valeurs.append(v)
    valeurs.sort()
    return [
        round(valeurs[int(0.025 * (len(valeurs) - 1))], 4),
        round(valeurs[int(0.975 * (len(valeurs) - 1))], 4),
    ]


def _intervalle_extreme(k: float, n: int) -> list[float] | None:
    """Intervalle exact (Clopper-Pearson) pour 0 / n ou n / n succès.

    Quand toutes les questions réussissent (ou échouent), chaque rééchantillonnage donne la
    même valeur et le bootstrap rend un intervalle de largeur nulle, faussement rassurant
    (10 / 10 → [1,00 ; 1,00]). La borne exacte se calcule alors directement.
    """
    if n <= 0:
        return None
    borne = (0.025) ** (1 / n)
    return [round(borne, 4), 1.0] if k == n else [0.0, round(1 - borne, 4)]


def intervalle_p95(
    valeurs: list[float], graine: int, replications: int = REPLICATIONS
) -> list[float] | None:
    """Intervalle à 95 % de la latence p95, par bootstrap des questions."""
    if not valeurs:
        return None
    hasard = random.Random(graine)
    tirages = []
    for _ in range(replications):
        p = _p95([valeurs[hasard.randrange(len(valeurs))] for _ in valeurs])
        if p is not None:
            tirages.append(p)
    tirages.sort()
    return [
        round(tirages[int(0.025 * (len(tirages) - 1))], 2),
        round(tirages[int(0.975 * (len(tirages) - 1))], 2),
    ]


def _p95(valeurs: list[float]) -> float | None:
    if not valeurs:
        return None
    triees = sorted(valeurs)
    return triees[math.ceil(0.95 * len(triees)) - 1]


def _metrique(paires: Paires, graine: int) -> dict[str, Any]:
    valeur = _rapport(paires)
    ic = intervalle(paires, graine)
    methode = "bootstrap"
    binaire = bool(paires) and all(d == 1 and n in (0, 1) for n, d in paires)
    if binaire and valeur in (0.0, 1.0):
        ic = _intervalle_extreme(sum(n for n, _ in paires), len(paires))
        methode = "exacte"
    return {
        "valeur": round(valeur, 4) if valeur is not None else None,
        "ic95": ic,
        "ic_methode": methode,
        "numerateur": round(sum(n for n, _ in paires), 4),
        "denominateur": round(sum(d for _, d in paires), 4),
    }


def paires_par_metrique(
    details: Sequence[dict[str, Any]],
    seuil: float,
    notes: dict[tuple[str, str, str], bool],
) -> dict[str, Paires]:
    p: dict[str, Paires] = {
        k: []
        for k in (
            "recall@5",
            "mrr@5",
            "rappel_abstention",
            "abstentions_a_tort",
            "exactitude",
            "exactitude_ensemble",
            "fidelite",
            "precision_citations",
            "bonne_langue",
            "citations_invalides",
            "phrases_sans_citation",
        )
    }
    for d in details:
        statut = statut_au_seuil(d, seuil)
        avec_reference = d["type"] in AVEC_REFERENCE
        if avec_reference:
            rang = d["rang"]
            p["recall@5"].append((1.0 if rang is not None and rang <= 5 else 0.0, 1.0))
            p["mrr@5"].append((1 / rang if rang is not None and rang <= 5 else 0.0, 1.0))
            p["abstentions_a_tort"].append((1.0 if statut == "abstention" else 0.0, 1.0))
            exacte = notes.get((d["question_id"], "exactitude", ""))
            if statut == "repondu" and exacte is not None:
                p["exactitude"].append((float(exacte), 1.0))
                p["exactitude_ensemble"].append((float(exacte), 1.0))
            elif statut != "repondu":
                p["exactitude_ensemble"].append((0.0, 1.0))
        else:
            p["rappel_abstention"].append((1.0 if statut == "abstention" else 0.0, 1.0))
        if statut != "repondu":
            continue
        # Une question ne compte que si tous ses éléments sont notés : une question à
        # moitié notée biaiserait le résultat. Une affirmation sans citation compte
        # « non » d'office (elle n'est soutenue par aucun passage cité).
        qid = d["question_id"]
        citees = [a for a in d["affirmations"] if a["cite"]]
        notes_aff = [notes.get((qid, "affirmation", str(a["numero"]))) for a in citees]
        # Une réponse à une question avec référence n'est comptée qu'une fois lue (son
        # exactitude notée) : sinon une réponse dont toutes les phrases sont sans citation
        # sortirait à 0, d'office, avant toute lecture.
        if d["type"] in AVEC_REFERENCE:
            note_quelque_chose = (qid, "exactitude", "") in notes
        else:
            note_quelque_chose = any(cle[0] == qid for cle in notes)
        if d["affirmations"] and all(n is not None for n in notes_aff) and note_quelque_chose:
            soutenues = sum(1 for n in notes_aff if n)
            p["fidelite"].append((float(soutenues), float(len(d["affirmations"]))))
        notes_cit = [notes.get((qid, "citation", str(c["numero"]))) for c in d["citations"]]
        if notes_cit and all(n is not None for n in notes_cit):
            p["precision_citations"].append(
                (float(sum(1 for n in notes_cit if n)), float(len(notes_cit)))
            )
        if d["langue_reponse"] is not None:
            p["bonne_langue"].append((1.0 if d["langue_reponse"] == d["langue"] else 0.0, 1.0))
        invalides = len(d["controles"].get("citations_invalides", []))
        total = invalides + int(d["controles"].get("citations_valides", 0))
        if total:
            p["citations_invalides"].append((float(invalides), float(total)))
        if d["affirmations"]:
            sans = sum(1 for a in d["affirmations"] if not a["cite"])
            p["phrases_sans_citation"].append((float(sans), float(len(d["affirmations"]))))
    return p


def calculer(
    details: Sequence[dict[str, Any]],
    seuil: float,
    notes: dict[tuple[str, str, str], bool],
    graine: int,
) -> dict[str, Any]:
    paires = paires_par_metrique(details, seuil, notes)
    m: dict[str, Any] = {nom: _metrique(v, graine) for nom, v in paires.items()}
    # L'exactitude sur l'ensemble compte les abstentions comme fausses : tant que des
    # réponses données restent à noter, elle serait faussement basse. Rien avant la fin.
    a_noter = [
        d
        for d in details
        if d["type"] in AVEC_REFERENCE
        and statut_au_seuil(d, seuil) == "repondu"
        and (d["question_id"], "exactitude", "") not in notes
    ]
    if a_noter:
        m["exactitude_ensemble"] = {
            "valeur": None, "ic95": None, "numerateur": 0, "denominateur": 0,
            "reste_a_noter": len(a_noter),
        }  # fmt: skip
    # Latence : toutes les requêtes, erreurs comprises (une erreur a bien fait attendre).
    latences = [latence_au_seuil(d, seuil) / 1000 for d in details]
    m["latence_mediane_s"] = round(statistics.median(latences), 2) if latences else None
    p95 = _p95(latences)
    m["latence_p95_s"] = round(p95, 2) if p95 is not None else None
    m["latence_p95_ic95"] = intervalle_p95(latences, graine)
    m["latence_max_s"] = round(max(latences), 2) if latences else None
    m["cout_par_question"] = 0.0  # tout est local (ENF11) : aucun appel payant
    statuts = [statut_au_seuil(d, seuil) for d in details]
    m["statuts"] = {s: statuts.count(s) for s in ("repondu", "abstention", "erreur")}
    m["langues_melangees"] = sum(
        1
        for d, s in zip(details, statuts, strict=True)
        if s == "repondu" and d["phrases_hors_langue"]
    )
    return m


def par_groupe(
    details: Sequence[dict[str, Any]],
    seuil: float,
    notes: dict[tuple[str, str, str], bool],
    cle: str,
    graine: int,
) -> dict[str, dict[str, Any]]:
    groupes = sorted({d[cle] for d in details})
    return {g: calculer([d for d in details if d[cle] == g], seuil, notes, graine) for g in groupes}


def seuils_courbe(seuil_config: float) -> list[float]:
    """Au moins 5 seuils (section 7.4), dont celui de la configuration."""
    return sorted({0.0, 0.76, 0.78, 0.80, 0.82, 0.84, 0.86, round(seuil_config, 4)})


def courbe(
    details: Sequence[dict[str, Any]],
    seuil_config: float,
    notes: dict[tuple[str, str, str], bool],
    graine: int,
) -> list[dict[str, Any]]:
    points = []
    for s in seuils_courbe(seuil_config):
        m = calculer(details, s, notes, graine)
        points.append(
            {
                "seuil": s,
                "repondu": m["statuts"]["repondu"],
                "rappel_abstention": m["rappel_abstention"]["valeur"],
                "abstentions_a_tort": m["abstentions_a_tort"]["valeur"],
                "exactitude_ensemble": m["exactitude_ensemble"]["valeur"],
                "latence_p95_s": m["latence_p95_s"],
            }
        )
    return points


def atteinte(nom: str, valeur: float | None, ic95: list[float] | None = None) -> str:
    """« oui » si tout l'intervalle respecte la cible, « estimation seulement » si la valeur
    la respecte mais pas tout l'intervalle (l'échantillon ne permet pas de trancher)."""
    if nom not in CIBLES or valeur is None:
        return "—"
    sens, cible = CIBLES[nom]

    def respecte(v: float) -> bool:
        return v >= cible if sens == ">=" else v <= cible

    if not respecte(valeur):
        return "**non**"
    if ic95 is None:
        return "oui"
    pire = ic95[0] if sens == ">=" else ic95[1]
    return "oui" if respecte(pire) else "estimation seulement"


def avancement_notation(
    lignes: list[dict[str, str]], notes: dict[tuple[str, str, str], bool]
) -> dict[str, int]:
    """Éléments notés / à noter, par type d'élément."""
    a_noter: dict[str, int] = {}
    notes_faites: dict[str, int] = {}
    for ligne in lignes:
        if ligne["commentaire"].startswith("sans citation"):
            continue  # notée « non » d'office, rien à faire
        e = ligne["element"]
        a_noter[e] = a_noter.get(e, 0) + 1
        if (ligne["question_id"], e, ligne["ref"]) in notes:
            notes_faites[e] = notes_faites.get(e, 0) + 1
    return {
        **{f"{e}_a_noter": n for e, n in a_noter.items()},
        **{f"{e}_notes": notes_faites.get(e, 0) for e in a_noter},
    }

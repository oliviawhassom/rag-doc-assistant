"""Qualité de la recherche seule : Recall@k et MRR (section 7 du cahier des charges).

Aucun appel au LLM : on pose chaque question au moteur de recherche et on
regarde à quel rang arrive le premier passage qui correspond à une source de
référence.

Correspondance d'un passage et d'une source (même document dans les deux cas) :

- source par section : le titre de section du passage est égal à la référence,
  ou en est une sous-section (il commence par « référence > »). Une référence
  « Reclaiming » accepte donc un passage de « Reclaiming > Retain », mais pas
  de « Reclaiming policy » ;
- source par page : la page est comprise entre page_debut et page_fin.

Définitions :

- Recall@k : part des questions dont au moins une source de référence est dans
  les k premiers passages (définition du cahier des charges) ;
- MRR@k : moyenne de 1/rang du premier passage pertinent, 0 s'il n'est pas dans
  les k premiers ;
- couverture complète@k (questions multi_passages) : part des questions dont
  toutes les sources sont dans les k premiers passages. Le Recall ne dit pas si
  la seconde moitié de la réponse a été retrouvée ; ce chiffre-là, si.

Les questions sans_reponse n'entrent pas dans ces moyennes (elles n'ont pas de
source). On relève en revanche, pour toutes les questions, le score du premier
passage : c'est la matière du seuil d'abstention, choisi sur la calibration.
"""

from __future__ import annotations

import statistics
from collections.abc import Callable, Sequence
from typing import Any

from rag.evaluation.jeu import TYPES, Jeu, QuestionTest, SourceReference
from rag.models import Passage

SEPARATEUR = " > "

# Une recherche : (question, k) -> passages classés, avec leur score.
Recherche = Callable[[str, int], Sequence[tuple[Passage, float]]]


def correspond(passage: Passage, source: SourceReference) -> bool:
    if passage.document_id != source.document_id:
        return False
    if source.titre_section is not None:
        titre = passage.titre_section
        return titre is not None and (
            titre == source.titre_section or titre.startswith(source.titre_section + SEPARATEUR)
        )
    assert source.page is not None
    return passage.page_debut <= source.page <= passage.page_fin


def references_introuvables(jeu: Jeu, passages: Sequence[Passage]) -> list[str]:
    """Sources qu'aucun passage du store ne couvre : faute de frappe, section
    renommée par une nouvelle version du nettoyage, section exclue… Une telle
    question ne pourrait jamais être retrouvée et fausserait le Recall."""
    erreurs = []
    for q in jeu.questions:
        for source in q.sources_reference:
            if not any(correspond(p, source) for p in passages):
                erreurs.append(f"{q.question_id} : {source.decrire()}")
    return erreurs


def _evaluer_question(
    q: QuestionTest, resultats: Sequence[tuple[Passage, float]]
) -> dict[str, Any]:
    rangs_sources: list[int | None] = []
    for source in q.sources_reference:
        r = next((i for i, (p, _) in enumerate(resultats, 1) if correspond(p, source)), None)
        rangs_sources.append(r)
    trouves = [r for r in rangs_sources if r is not None]
    rang = min(trouves) if trouves else None
    return {
        "question_id": q.question_id,
        "type": q.type,
        "langue": q.langue,
        "question": q.question,
        "rang": rang,
        "rangs_sources": rangs_sources,
        "score_premier": round(resultats[0][1], 4) if resultats else None,
        "passages": [
            {
                "rang": i,
                "passage_id": p.passage_id,
                "document_id": p.document_id,
                "titre_section": p.titre_section,
                "score": round(s, 4),
                "pertinent": any(correspond(p, src) for src in q.sources_reference),
            }
            for i, (p, s) in enumerate(resultats, 1)
        ],
        "sources": [s.decrire() for s in q.sources_reference],
    }


def _metriques(details: list[dict[str, Any]], ks: Sequence[int]) -> dict[str, Any]:
    avec_source = [d for d in details if d["type"] != "sans_reponse"]
    n = len(avec_source)
    m: dict[str, Any] = {"questions": n}
    for k in ks:
        dans_k = [d for d in avec_source if d["rang"] is not None and d["rang"] <= k]
        m[f"recall@{k}"] = round(len(dans_k) / n, 4) if n else None
        m[f"trouvees@{k}"] = len(dans_k)
        m[f"mrr@{k}"] = round(sum(1 / d["rang"] for d in dans_k) / n, 4) if n else None
        multi = [d for d in avec_source if d["type"] == "multi_passages"]
        if multi:
            completes = [
                d for d in multi if all(r is not None and r <= k for r in d["rangs_sources"])
            ]
            m[f"couverture_complete@{k}"] = round(len(completes) / len(multi), 4)
    return m


def _distribution(valeurs: list[float]) -> dict[str, float] | None:
    if not valeurs:
        return None
    return {
        "n": len(valeurs),
        "min": round(min(valeurs), 4),
        "mediane": round(statistics.median(valeurs), 4),
        "max": round(max(valeurs), 4),
    }


def evaluer(jeu: Jeu, rechercher: Recherche, ks: Sequence[int]) -> dict[str, Any]:
    """Une recherche par question, avec le plus grand k : les k plus petits en
    sont les premiers rangs (la recherche exacte est déterministe)."""
    ks = sorted(set(ks))
    if not ks or ks[0] < 1:
        raise ValueError("k doit valoir au moins 1")
    details = [_evaluer_question(q, rechercher(q.question, ks[-1])) for q in jeu.questions]
    langues = sorted({d["langue"] for d in details})
    types = [t for t in TYPES if t != "sans_reponse" and any(d["type"] == t for d in details)]
    scores_avec = [d["score_premier"] for d in details if d["type"] != "sans_reponse"]
    scores_sans = [d["score_premier"] for d in details if d["type"] == "sans_reponse"]
    return {
        "ks": ks,
        "global": _metriques(details, ks),
        "par_langue": {
            lg: _metriques([d for d in details if d["langue"] == lg], ks) for lg in langues
        },
        "par_type": {t: _metriques([d for d in details if d["type"] == t], ks) for t in types},
        "sans_reponse": sum(d["type"] == "sans_reponse" for d in details),
        "score_premier": {
            "avec_reponse": _distribution([s for s in scores_avec if s is not None]),
            "sans_reponse": _distribution([s for s in scores_sans if s is not None]),
        },
        "details": details,
    }


# --- Rapport -------------------------------------------------------------------------------------


def _pct(x: float | None) -> str:
    return "—" if x is None else f"{x:.2f}"


def _ligne_metriques(nom: str, m: dict[str, Any], ks: Sequence[int]) -> str:
    cellules = [nom, str(m["questions"])]
    for k in ks:
        cellules.append(f"{_pct(m[f'recall@{k}'])} ({m[f'trouvees@{k}']})")
    for k in ks:
        cellules.append(_pct(m[f"mrr@{k}"]))
    return "| " + " | ".join(cellules) + " |"


def rapport_markdown(resultat: dict[str, Any], contexte: dict[str, Any]) -> str:
    ks = resultat["ks"]
    k_max = ks[-1]
    entete = (
        "| | Questions | "
        + " | ".join(f"Recall@{k}" for k in ks)
        + " | "
        + " | ".join(f"MRR@{k}" for k in ks)
        + " |"
    )
    separation = "|" + "---|" * (2 + 2 * len(ks))
    md = [
        f"# Recall@k : {contexte['jeu']}\n",
        f"- Date : {contexte['date']}",
        f"- Jeu : `{contexte['chemin_jeu']}` (SHA-256 `{contexte['empreinte_jeu'][:12]}`), "
        f"{contexte['nb_questions']} questions dont {resultat['sans_reponse']} sans réponse "
        "(hors moyennes)",
        f"- Index : {contexte['index']}",
        f"- Découpage : {contexte['decoupage']}",
        "- Recall@k : part des questions dont une source de référence est dans les k premiers "
        "passages ; entre parenthèses, le nombre de questions trouvées. Cible : Recall@5 ≥ 0,80, "
        "MRR ≥ 0,60.\n",
        "## Ensemble\n",
        entete,
        separation,
        _ligne_metriques("Toutes", resultat["global"], ks),
        "",
        "## Par langue\n",
        entete,
        separation,
        *(_ligne_metriques(lg, m, ks) for lg, m in resultat["par_langue"].items()),
        "",
        "## Par type\n",
        entete,
        separation,
        *(_ligne_metriques(t, m, ks) for t, m in resultat["par_type"].items()),
        "",
    ]
    multi = resultat["par_type"].get("multi_passages")
    if multi:
        md.append(
            "Couverture complète (toutes les sources d'une question multi_passages retrouvées) : "
            + ", ".join(f"@{k} = {_pct(multi[f'couverture_complete@{k}'])}" for k in ks)
            + "\n"
        )
    sp = resultat["score_premier"]
    md += [
        "## Score du premier passage\n",
        "Matière du seuil d'abstention (choisi sur la calibration, au module 4b). Un seuil ne "
        "sépare bien que si les deux plages se recouvrent peu.\n",
        "| Questions | n | min | médiane | max |",
        "|---|---|---|---|---|",
    ]
    for nom, d in (("avec réponse", sp["avec_reponse"]), ("sans réponse", sp["sans_reponse"])):
        if d:
            md.append(f"| {nom} | {d['n']} | {d['min']} | {d['mediane']} | {d['max']} |")
    md += [
        "",
        "## Détail\n",
        "| Question | Type | Langue | Rang | Score 1er | 1er passage |",
        "|---|---|---|---|---|---|",
    ]
    for d in resultat["details"]:
        premier = d["passages"][0] if d["passages"] else None
        md.append(
            f"| {d['question_id']} | {d['type']} | {d['langue']} | "
            f"{d['rang'] if d['rang'] is not None else '—'} | {d['score_premier']} | "
            f"{premier['titre_section'] if premier else '—'} |"
        )
    rates = [d for d in resultat["details"] if d["type"] != "sans_reponse" and d["rang"] is None]
    tardifs = [d for d in resultat["details"] if d["rang"] is not None and d["rang"] > ks[0]]
    if rates or tardifs:
        md.append(f"\n## Questions manquées ou trouvées après le rang {ks[0]}\n")
        for d in rates + tardifs:
            etat = "non trouvée" if d["rang"] is None else f"trouvée au rang {d['rang']}"
            md.append(f"### {d['question_id']} ({etat} dans les {k_max} premiers)\n")
            md.append(f"> {d['question']}\n")
            md.append("Attendu : " + " ; ".join(f"`{s}`" for s in d["sources"]) + "\n")
            md.append("Retrouvé :\n")
            for p in d["passages"]:
                marque = " ✔" if p["pertinent"] else ""
                md.append(
                    f"{p['rang']}. `{p['document_id']}` :: {p['titre_section']} "
                    f"({p['score']}){marque}"
                )
            md.append("")
    return "\n".join(md) + "\n"

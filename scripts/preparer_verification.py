"""Prépare la vérification humaine d'une notation faite par un juge IA (D27).

    python scripts/preparer_verification.py rapports/eval/<dossier> --juge "Claude (Anthropic)"

Lit ``notation.csv`` (notes et justifications du juge, colonne « commentaire »),
tire au hasard ``--n`` questions notées (graine de l'évaluation) et écrit dans le
dossier :

- ``juge.json`` : qui a noté, quand, comment ;
- ``verification.csv`` : les éléments de ces questions, avec la note du juge et sa
  justification ; la colonne « accord » est à remplir (oui / non) ;
- ``verification.md`` : la fiche à lire pour vérifier.

Ensuite : remplir « accord », puis ``rag eval --rapport <dossier>``.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

from rag.evaluation import charger_jeu
from rag.evaluation.juge import ecrire_verification, tirer_questions

RACINE = Path(__file__).resolve().parent.parent
METHODE = (
    "chaque réponse a été lue avec le texte complet des passages cités ; exactitude jugée par "
    "rapport à la réponse de référence, fidélité phrase par phrase sur les seuls passages cités, "
    "précision des citations passage par passage. Une phrase sans citation vaut « non » d'office."
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("dossier", type=Path)
    parser.add_argument("--juge", required=True, help="qui a proposé les notes")
    parser.add_argument("--n", type=int, default=8, help="questions à vérifier")
    args = parser.parse_args()

    donnees = json.loads((args.dossier / "resultats.json").read_text(encoding="utf-8"))
    contexte = donnees["contexte"]
    jeu = charger_jeu(RACINE / contexte["chemin_jeu"])
    references = {q.question_id: q.reponse_reference for q in jeu.questions}
    details = {d["question_id"]: d for d in donnees["details"]}

    texte = (args.dossier / "notation.csv").read_text(encoding="utf-8-sig")
    lignes = list(csv.DictReader(texte.splitlines(), delimiter=";"))
    a_verifier = [lg for lg in lignes if not lg["commentaire"].startswith("sans citation")]
    if any(not lg["note"].strip() for lg in a_verifier):
        print("Erreur : notation.csv n'est pas entièrement noté", file=sys.stderr)
        return 2
    questions = tirer_questions(
        list(dict.fromkeys(lg["question_id"] for lg in a_verifier)), args.n, contexte["graine"]
    )
    choisies = [lg for lg in a_verifier if lg["question_id"] in questions]
    ecrire_verification(
        args.dossier / "verification.csv",
        [
            {
                "question_id": lg["question_id"],
                "element": lg["element"],
                "ref": lg["ref"],
                "texte": lg["texte"],
                "note_juge": lg["note"],
                "justification": lg["commentaire"],
                "accord": "",
            }
            for lg in choisies
        ],
    )
    (args.dossier / "juge.json").write_text(
        json.dumps(
            {
                "juge": args.juge,
                "date": date.today().isoformat(),
                "methode": METHODE,
                "echantillon": {"questions": questions, "graine": contexte["graine"]},
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    md = [
        "# Vérification de la notation\n",
        f"{len(questions)} questions tirées au hasard (graine {contexte['graine']}) parmi les "
        f"{len({lg['question_id'] for lg in a_verifier})} notées par {args.juge}.\n",
        "Pour chaque ligne de `verification.csv`, lire ici la question, la réponse et le passage, "
        "puis la note proposée et sa justification. Dans la colonne **accord**, écrire **oui** si "
        "la note te paraît juste, **non** sinon. Il ne s'agit pas de tout refaire : il suffit de "
        "vérifier que la justification tient debout.\n",
    ]
    for qid in questions:
        d = details[qid]
        md += [
            f"\n## {qid} · {d['type']} · {d['langue']}\n",
            f"**Question** : {d['question']}\n",
            f"**Réponse attendue** : {references.get(qid) or '(aucune)'}\n",
            "**Réponse de l'assistant** :\n",
            *(f"> {ligne}" for ligne in d["reponse"].splitlines()),
            "",
            "**Notes proposées** :\n",
        ]
        for lg in choisies:
            if lg["question_id"] != qid:
                continue
            nom = {"exactitude": "Exactitude", "affirmation": f"Phrase {lg['ref']}",
                   "citation": f"Citation [{lg['ref']}]"}[lg["element"]]  # fmt: skip
            texte_ligne = "" if lg["element"] == "exactitude" else f" — « {lg['texte']} »"
            md.append(f"- **{nom}**{texte_ligne} → **{lg['note']}** : {lg['commentaire']}")
        md += ["", "**Passages cités** :\n"]
        for c in d["citations"]:
            lieu = c["section"] or f"p. {c['page']}"
            passage = " ".join(d["textes_cites"].get(str(c["numero"]), "").split())
            md += [f"- **[{c['numero']}] {c['nom_fichier']} › {lieu}**", "", f"  > {passage}", ""]
    (args.dossier / "verification.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Questions à vérifier : {', '.join(questions)} ({len(choisies)} éléments)")
    print(f"Fiche : {args.dossier / 'verification.md'}")
    print("À remplir : verification.csv (colonne accord)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

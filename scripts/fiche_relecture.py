"""Écrit la fiche de relecture d'un jeu de questions (D25, D39).

    python scripts/fiche_relecture.py data/jeux/test-v2.jsonl --config configs/default.yaml

Pour chaque question : la réponse de référence, puis chaque section de référence avec son
texte dans le corpus nettoyé (celui de l'index, lu dans le stockage de la configuration).
La fiche est écrite à côté du jeu : ``<jeu>-relecture.md``. Il faut avoir lancé
``rag ingest`` avec la même configuration.

La fiche ne lance pas l'assistant : un jeu de test se relit sans jamais voir ce que le
système répond à ses questions.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from rag.chunking.sections import decouper_sections
from rag.config import load_config
from rag.evaluation.jeu import charger_jeu
from rag.ingestion import DocumentStore

MAX_CARACTERES = 3000

ENTETE = """# {nom} : fiche de relecture

Généré depuis `{chemin}`. Pour chaque question : la réponse de référence, puis chaque section \
de référence avec son texte dans le corpus nettoyé (jusqu'à {max} caractères). À vérifier : \
la question est-elle claire, la réponse est-elle bien dans l'extrait, la section est-elle la \
bonne ? Pour une question `sans_reponse`, vérifier que le corpus ne répond pas.

Sens des sources : pour une question `multi_passages`, chaque source est une **partie** de la \
réponse ; pour les autres types, les sources sont des **alternatives** (une seule suffit, comme \
pour le Recall). Si une autre section du corpus répond aussi, il faut l'ajouter comme \
alternative : sinon le Recall compterait à tort cette réponse comme manquée.

**Ce jeu sert à la mesure finale.** Une fois relu et validé, il est gelé : il ne sert jamais \
à régler le système, et l'assistant n'est lancé sur ses questions qu'au moment de la mesure.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("jeu", type=Path)
    parser.add_argument("--config", type=Path, default=Path("configs/default.yaml"))
    args = parser.parse_args()

    cfg = load_config(args.config)
    jeu = charger_jeu(args.jeu)
    store = DocumentStore(cfg.stockage.dossier)
    documents = {d.document_id: d for d in store.list_documents()}
    if not documents:
        print("Stockage vide : lancer d'abord « rag ingest »", file=sys.stderr)
        return 2

    sections: dict[tuple[str, str], str] = {}
    for doc_id in {s.document_id for q in jeu.questions for s in q.sources_reference}:
        if doc_id not in documents:
            print(f"Document introuvable dans le stockage : {doc_id}", file=sys.stderr)
            return 1
        texte = "\n\n".join(p.texte for p in store.load_pages(doc_id))
        for s in decouper_sections(texte):
            sections[(doc_id, s.chemin)] = s.texte

    md = [ENTETE.format(nom=jeu.nom, chemin=args.jeu.as_posix(), max=MAX_CARACTERES)]
    manquantes = 0
    for q in jeu.questions:
        md += [
            f"## {q.question_id} · {q.type} · {q.langue}\n",
            f"**Question** : {q.question}\n",
            "**Réponse de référence** : "
            + (q.reponse_reference or "(aucune : le corpus ne répond pas)")
            + "\n",
        ]
        for s in q.sources_reference:
            doc = documents[s.document_id]
            texte = sections.get((s.document_id, s.titre_section))
            if texte is None:
                manquantes += 1
                md.append(f"- **SECTION INTROUVABLE** : `{s.document_id}` :: {s.titre_section}\n")
                continue
            brut = " ".join(texte.split())
            extrait = brut[:MAX_CARACTERES] + (" […]" if len(brut) > MAX_CARACTERES else "")
            md += [
                f"- `{doc.nom_fichier}` :: **{s.titre_section}** "
                f"(`{s.document_id}`, {len(texte.split())} mots)\n",
                f"  > {extrait}\n",
            ]
        md.append("")
    sortie = args.jeu.with_name(f"{args.jeu.stem}-relecture.md")
    sortie.write_text("\n".join(md), encoding="utf-8")
    print(f"Fiche : {sortie} ({len(jeu.questions)} questions)")
    if manquantes:
        print(f"{manquantes} section(s) introuvable(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

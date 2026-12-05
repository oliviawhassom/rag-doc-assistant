"""Ligne de commande ``rag`` (section 6.1).

``rag ingest <chemin> --config <fichier>``
    Importe les documents, découpe tout le corpus en passages, puis construit
    l'index (ou le recharge s'il est à jour).

``rag ask "<question>" --config <fichier> [--k N] [--json] [--passages]``
    Répond à la question avec ses citations, ou s'abstient (module 4b, D23).
    ``--json`` : format de la section 6.2 ; ``--passages`` : affiche aussi les
    passages retrouvés et leurs scores. Chaque question est journalisée (EF27).

``rag eval --dataset <jeu.jsonl> --config <fichier>``
    Pose toutes les questions du jeu et produit le rapport de la section 7 dans
    ``rapports/eval/<date>-<jeu>/``, avec la fiche de notation manuelle (D26).
``rag eval --rapport <dossier>``
    Recalcule le rapport après notation, sans relancer le LLM.

``rag serve --config <fichier> [--hote H] [--port P]``
    Démo web : une page et une API JSON (``POST /api/ask``), une génération à la
    fois, questions limitées par adresse (D29, ``rag.web``).

``compare`` viendra avec les expériences (V2).

Codes de sortie :
    0  succès
    1  ingest : au moins un fichier rejeté (les autres sont importés et indexés)
    2  erreur d'utilisation : configuration invalide, chemin introuvable,
       tokenizer ou modèle impossible à obtenir, index absent ou périmé,
       question vide ou trop longue (ENF10)
    3  ask : le LLM n'a pas pu répondre (statut « erreur », ENF14) ; aucune
       réponse n'est affichée
"""

from __future__ import annotations

import argparse
import json
import logging
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from rag.chunking import (
    PassageStore,
    TokenizerIndisponible,
    charger_tokenizer,
    decouper_corpus,
)
from rag.config import Config, load_config
from rag.evaluation import charger_jeu, references_introuvables
from rag.evaluation.campagne import commit_git, ecrire_execution, produire_rapport
from rag.evaluation.execution import executer
from rag.evaluation.rapport_eval import notation_markdown
from rag.generation import (
    LLMIndisponible,
    ModeLocalViole,
    OllamaGenerateur,
    charger_version,
)
from rag.generation.chaine import Resultat, noms_affiches, repondre
from rag.index import (
    IndexPerime,
    ModeleIndisponible,
    MoteurRecherche,
    charger_encodeur,
    charger_index_a_jour,
    indexer,
    resoudre_revision,
)
from rag.ingestion import DocumentStore, ingest_path
from rag.journal import entree, entree_refus, journaliser
from rag.models import Passage

# Au-delà, le temps de chargement du modèle par Ollama est affiché : la question a
# été posée alors que le modèle n'était pas en mémoire (premier appel, ou plus de
# generation.keep_alive après le précédent).
SEUIL_DEMARRAGE_FROID_S = 1.0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="rag", description="Assistant RAG pour documentation technique"
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="journalisation détaillée")
    sous = parser.add_subparsers(dest="commande", required=True)

    ingest = sous.add_parser("ingest", help="importe, découpe et indexe les documents")
    ingest.add_argument("chemin", type=Path, help="dossier (ou fichier) à importer")
    ingest.add_argument("--config", type=Path, required=True, help="fichier de configuration YAML")

    ask = sous.add_parser("ask", help="pose une question et affiche la réponse citée")
    ask.add_argument("question", help="la question, entre guillemets")
    ask.add_argument("--config", type=Path, required=True, help="fichier de configuration YAML")
    ask.add_argument(
        "--k", type=int, default=None, help="nombre de passages (défaut : recherche.k)"
    )
    ask.add_argument("--json", action="store_true", help="sortie JSON (format de la section 6.2)")
    ask.add_argument("--passages", action="store_true", help="affiche aussi les passages retrouvés")

    ev = sous.add_parser("eval", help="pose toutes les questions d'un jeu et produit le rapport")
    mode = ev.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dataset", type=Path, help="jeu de questions JSONL (data/jeux/)")
    mode.add_argument(
        "--rapport",
        type=Path,
        help="dossier d'une évaluation : recalcule le rapport avec la notation, sans LLM",
    )
    ev.add_argument("--config", type=Path, help="fichier de configuration YAML (avec --dataset)")
    ev.add_argument(
        "--sortie", type=Path, default=Path("rapports/eval"), help="dossier des évaluations"
    )
    serve = sous.add_parser("serve", help="démo web : page et API JSON (D29)")
    serve.add_argument("--config", type=Path, required=True, help="fichier de configuration YAML")
    serve.add_argument("--hote", default="0.0.0.0", help="adresse d'écoute (défaut : 0.0.0.0)")
    serve.add_argument("--port", type=int, default=8000, help="port (défaut : 8000)")
    return parser


def _cmd_serve(args: argparse.Namespace) -> int:
    from rag.web import ServiceIndisponible, charger_assistant, creer_serveur

    cfg = _charger_config(args.config)
    if cfg is None:
        return 2
    print("Chargement de l'index et des modèles…", flush=True)
    try:
        assistant = charger_assistant(cfg)
    except ServiceIndisponible as exc:
        print(f"Démarrage impossible : {exc}", file=sys.stderr)
        return 2
    serveur = creer_serveur(assistant, args.hote, args.port)
    print(f"Démo prête : http://{args.hote}:{args.port}/", flush=True)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        serveur.server_close()
    return 0


def _charger_config(chemin: Path) -> Config | None:
    try:
        return load_config(chemin)
    except (OSError, ValueError, ValidationError) as exc:
        print(f"Configuration invalide ({chemin}) :\n{exc}", file=sys.stderr)
        return None


def _cmd_ingest(chemin: Path, chemin_config: Path, detaille: bool) -> int:
    cfg = _charger_config(chemin_config)
    if cfg is None:
        return 2
    documents = DocumentStore(cfg.stockage.dossier)
    try:
        resultats = ingest_path(chemin, cfg, documents)
    except (FileNotFoundError, ValueError) as exc:
        print(f"Erreur : {exc}", file=sys.stderr)
        return 2

    for r in resultats:
        if r.statut == "rejete":
            print(f"REJETÉ   {r.chemin} [{r.code_erreur}] {r.message}")
        elif r.statut == "mis_a_jour" or (r.statut == "doublon" and detaille):
            libelle = "MIS À JOUR" if r.statut == "mis_a_jour" else "DOUBLON"
            print(f"{libelle:<11}{r.chemin} : {r.message}")
        for avertissement in r.avertissements:
            print(f"AVERTISSEMENT  {r.chemin} : {avertissement}")

    compte = Counter(r.statut for r in resultats)
    pages = sum(r.document.nb_pages for r in resultats if r.statut == "importe" and r.document)
    print(
        f"\nImportés : {compte['importe']} ({pages} pages) · "
        f"Mis à jour : {compte['mis_a_jour']} · "
        f"Doublons : {compte['doublon']} · Rejetés : {compte['rejete']} · "
        f"Stockage : {cfg.stockage.dossier}"
    )

    # --- Découpage (module 2) ---
    d = cfg.decoupage
    try:
        tok = charger_tokenizer(d.tokenizer)
    except TokenizerIndisponible as exc:
        print(f"Découpage impossible : {exc}", file=sys.stderr)
        return 2
    stats = decouper_corpus(documents, d, tok, tok.revision)
    exclusions = ", ".join(f"{t} : {n}" for t, n in sorted(stats.exclusions_par_titre.items()))
    print(
        f"Découpage {d.identifiant} : {stats.passages} passages · "
        f"{stats.sections} sections, dont {stats.sections_plus_longues} "
        f"({100 * stats.proportion_sections_longues:.1f} %) plus longues que {d.taille} tokens · "
        f"{stats.sections_exclues} sections exclues" + (f" ({exclusions})" if exclusions else "")
    )
    if stats.chemins_ambigus:
        print(
            f"ATTENTION : {len(stats.chemins_ambigus)} chemin(s) de section ambigu(s), "
            "voir le journal"
        )

    # --- Embeddings et index (module 3) ---
    e = cfg.embeddings
    passages = PassageStore(cfg.stockage.dossier, d.identifiant).lire_tous()
    try:
        revision = resoudre_revision(e.modele, e.revision)
        resultat = indexer(
            passages, cfg, revision, lambda: charger_encodeur(e, revision), progression=True
        )
    except ModeleIndisponible as exc:
        print(f"Indexation impossible : {exc}", file=sys.stderr)
        return 2

    m = resultat.meta
    if resultat.statut == "recharge":
        print(
            f"Index {e.modele} : rechargé en {resultat.duree_s:.2f} s "
            f"({m['passages']} passages, empreinte identique)"
        )
    else:
        print(
            f"Index {e.modele} : construit ({resultat.raison}) · {m['passages']} passages "
            f"en {m['duree_encodage_s']:.1f} s ({m['passages_par_seconde']} passages/s) · "
            f"{m['dimension']} dimensions · {m['passages_tronques']} passage(s) tronqué(s)"
        )
    if m["passages_tronques"]:
        print(
            f"ATTENTION : {m['passages_tronques']} passage(s) dépassent la limite de "
            f"{m['longueur_max_modele']} tokens du modèle, voir le journal"
        )
    return 1 if compte["rejete"] else 0


def _cmd_ask(question: str, chemin_config: Path, k: int | None, options: argparse.Namespace) -> int:
    cfg = _charger_config(chemin_config)
    if cfg is None:
        return 2
    if k is not None:
        cfg = cfg.model_copy(update={"recherche": cfg.recherche.model_copy(update={"k": k})})

    # ENF10 : une question refusée l'est avant tout chargement, et journalisée.
    q = question.strip()
    maximum = cfg.recherche.question_max_caracteres
    if not q or len(q) > maximum:
        motif = (
            "question vide"
            if not q
            else (f"question trop longue : {len(q)} caractères, {maximum} au plus (ENF10)")
        )
        journaliser(entree_refus(question, motif, cfg), cfg)
        print(f"Question refusée : {motif}", file=sys.stderr)
        return 2

    store_passages = PassageStore(cfg.stockage.dossier, cfg.decoupage.identifiant)
    if not store_passages.existe():
        print("Aucun passage pour cette configuration : lancer « rag ingest »", file=sys.stderr)
        return 2
    passages = store_passages.lire_tous()
    e = cfg.embeddings
    try:
        version = charger_version(cfg.generation.version_prompt)
        generateur = OllamaGenerateur(cfg.generation)
        revision = resoudre_revision(e.modele, e.revision)
        index, _ = charger_index_a_jour(passages, cfg, revision)
        encodeur = charger_encodeur(e, revision)
    except (ModeleIndisponible, IndexPerime, FileNotFoundError, ValueError) as exc:
        print(f"Recherche impossible : {exc}", file=sys.stderr)
        return 2
    except (LLMIndisponible, ModeLocalViole) as exc:
        print(f"Génération impossible : {exc}", file=sys.stderr)
        return 2

    documents = DocumentStore(cfg.stockage.dossier).list_documents()
    noms = noms_affiches(documents)
    moteur = MoteurRecherche(index, passages, encodeur, e)

    def rechercher(texte: str, nombre: int) -> list[tuple[Passage, float]]:
        return [(r.passage, r.score) for r in moteur.rechercher(texte, nombre)]

    if not options.json:
        print(
            f"Recherche, puis rédaction avec {cfg.generation.modele} "
            "(une vingtaine de secondes sur processeur)…",
            file=sys.stderr,
            flush=True,
        )
    resultat = repondre(q, cfg, rechercher, generateur, version, noms)
    journaliser(entree(resultat, cfg, version), cfg)

    if options.json:
        print(json.dumps(resultat.format_api(), ensure_ascii=False, indent=2))
    else:
        _afficher(resultat, cfg, options.passages)
    return 3 if resultat.statut == "erreur" else 0


def _afficher(r: Resultat, cfg: Config, avec_passages: bool) -> None:
    print(f"Question : {r.question}\n")
    if r.statut == "erreur":
        print(f"Erreur : {r.erreur}", file=sys.stderr)
        print("Aucune réponse n'a été produite (ENF14).", file=sys.stderr)
    else:
        print(r.reponse)
    raison = r.raison_abstention
    if raison and raison["regle"] == "score":
        score = "aucun passage" if raison["score"] is None else f"meilleur score {raison['score']}"
        print(f"\n(Abstention : {score}, sous le seuil {raison['seuil']}.)")
    elif raison:
        print("\n(Abstention : le modèle juge les passages insuffisants.)")
    if r.citations:
        print("\nSources :")
        for c in r.citations:
            lieu = c["section"] if c["section"] else f"p. {c['page']}"
            print(f"  · {c['nom_fichier']} › {lieu}")
            print(f"    « {c['extrait']} »")
    alertes = []
    if r.controles.get("citations_invalides"):
        invalides = ", ".join(str(n) for n in r.controles["citations_invalides"])
        alertes.append(f"citation(s) invalide(s) retirée(s) : [{invalides}]")
    if r.controles.get("phrases_sans_citation"):
        alertes.append(f"{len(r.controles['phrases_sans_citation'])} phrase(s) sans citation")
    if r.controles.get("tronquee"):
        alertes.append("réponse coupée par generation.num_predict")
    for alerte in alertes:
        print(f"Attention : {alerte}")
    if avec_passages:
        print("\nPassages retrouvés :")
        for p in r.passages_retrouves:
            print(f"  {p['rang']}. {p['score']:.4f}  {p['source']}")
    libelles = {"recherche": "recherche", "generation": "génération"}
    durees = ", ".join(
        f"{libelles.get(nom, nom)} {ms / 1000:.1f} s" for nom, ms in r.durees_ms.items()
    )
    chargement = (r.llm or {}).get("durees_ollama_s", {}).get("chargement", 0)
    if chargement >= SEUIL_DEMARRAGE_FROID_S:
        durees += f", dont {chargement:.1f} s de chargement du modèle en mémoire"
    print(
        f"\n{cfg.generation.modele} · prompt {r.version_prompt} · "
        f"{r.latence_ms / 1000:.1f} s ({durees})"
    )


def _cmd_eval(args: argparse.Namespace) -> int:
    if args.rapport:
        if not (args.rapport / "resultats.json").exists():
            print(f"Pas de resultats.json dans {args.rapport}", file=sys.stderr)
            return 2
        try:
            bilan = produire_rapport(args.rapport)
        except ValueError as exc:
            print(f"Notation illisible : {exc}", file=sys.stderr)
            return 2
        _afficher_bilan(bilan, args.rapport)
        return 0
    if args.config is None:
        print("--config est obligatoire avec --dataset", file=sys.stderr)
        return 2
    cfg = _charger_config(args.config)
    if cfg is None:
        return 2
    try:
        jeu = charger_jeu(args.dataset)
    except (OSError, ValueError) as exc:
        print(f"Jeu de questions illisible : {exc}", file=sys.stderr)
        return 2
    store_passages = PassageStore(cfg.stockage.dossier, cfg.decoupage.identifiant)
    if not store_passages.existe():
        print("Aucun passage pour cette configuration : lancer « rag ingest »", file=sys.stderr)
        return 2
    passages = store_passages.lire_tous()
    erreurs = references_introuvables(jeu, passages)
    if erreurs:
        print("Sources de référence couvertes par aucun passage du store :", file=sys.stderr)
        for erreur in erreurs:
            print(f"  {erreur}", file=sys.stderr)
        return 2
    e = cfg.embeddings
    try:
        version = charger_version(cfg.generation.version_prompt)
        generateur = OllamaGenerateur(cfg.generation)
        empreinte = generateur.empreinte_modele()
        version_ollama = generateur.version_ollama()
        revision = resoudre_revision(e.modele, e.revision)
        index, _ = charger_index_a_jour(passages, cfg, revision)
        encodeur = charger_encodeur(e, revision)
    except (ModeleIndisponible, IndexPerime, FileNotFoundError, ValueError) as exc:
        print(f"Évaluation impossible : {exc}", file=sys.stderr)
        return 2
    except (LLMIndisponible, ModeLocalViole) as exc:
        print(f"Évaluation impossible : {exc}", file=sys.stderr)
        return 2

    moteur = MoteurRecherche(index, passages, encodeur, e)

    def rechercher(texte: str, nombre: int) -> list[tuple[Passage, float]]:
        return [(r.passage, r.score) for r in moteur.rechercher(texte, nombre)]

    maintenant = datetime.now()
    dossier = args.sortie / f"{maintenant.strftime('%Y%m%d-%H%M%S')}-{jeu.nom}"
    contexte = {
        "jeu": jeu.nom,
        "chemin_jeu": args.dataset.as_posix(),
        "empreinte_jeu": jeu.empreinte,
        "nb_questions": len(jeu.questions),
        "date": maintenant.isoformat(timespec="seconds"),
        "commit": commit_git(),
        "graine": cfg.generation.seed,
        "chemin_config": args.config.as_posix(),
        "version_config": cfg.version,
        "configuration": cfg.model_dump(mode="json"),
        "k": cfg.recherche.k,
        "seuil_abstention": cfg.recherche.seuil_abstention,
        "modele": cfg.generation.modele,
        "empreinte_modele": empreinte,
        "version_ollama": version_ollama,
        "version_prompt": version.version,
        "empreinte_systeme": version.empreinte_systeme,
        "empreinte_gabarit": version.empreinte_gabarit,
        "embeddings": f"{e.modele}@{revision[:10]}",
        "decoupage": cfg.decoupage.identifiant,
    }

    def progression(i: int, n: int, d: dict[str, Any]) -> None:
        print(
            f"[{i:>2}/{n}] {d['question_id']:<8} {d['statut_llm']:<10} "
            f"{d['latence_ms'] / 1000:5.1f} s  rang {d['rang'] if d['rang'] else '—'}",
            flush=True,
        )

    print(
        f"{len(jeu.questions)} questions · {cfg.generation.modele} · chauffe du modèle…",
        flush=True,
    )
    noms = noms_affiches(DocumentStore(cfg.stockage.dossier).list_documents())
    execution = executer(jeu, cfg, rechercher, generateur, version, noms, progression)
    ecrire_execution(dossier, contexte, execution)
    (dossier / "notation.md").write_text(notation_markdown(execution, jeu), encoding="utf-8")
    bilan = produire_rapport(dossier)
    _afficher_bilan(bilan, dossier)
    return 0


def _afficher_bilan(bilan: dict[str, Any], dossier: Path) -> None:
    m = bilan["metriques"]

    def v(nom: str) -> str:
        valeur = m[nom]["valeur"]
        return "à noter" if valeur is None else f"{valeur:.2f}"

    print(
        f"\nRecall@5 {v('recall@5')} · MRR {v('mrr@5')} · rappel d'abstention "
        f"{v('rappel_abstention')} · abstentions à tort {v('abstentions_a_tort')} · "
        f"latence p95 {m['latence_p95_s']} s"
    )
    print(
        f"Exactitude {v('exactitude')} · fidélité {v('fidelite')} · précision des citations "
        f"{v('precision_citations')}"
    )
    print(f"\nRapport : {dossier / 'rapport.md'}")
    av = bilan["avancement"]
    reste = sum(n for k, n in av.items() if k.endswith("_a_noter")) - sum(
        n for k, n in av.items() if k.endswith("_notes")
    )
    if reste:
        print(f"À noter : {dossier / 'notation.csv'} (fiche : {dossier / 'notation.md'})")


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s %(name)s : %(message)s",
    )
    if args.commande == "ingest":
        return _cmd_ingest(args.chemin, args.config, args.verbose)
    if args.commande == "ask":
        return _cmd_ask(args.question, args.config, args.k, args)
    if args.commande == "eval":
        return _cmd_eval(args)
    if args.commande == "serve":
        return _cmd_serve(args)
    return 2  # inaccessible : argparse exige une sous-commande


if __name__ == "__main__":
    sys.exit(main())

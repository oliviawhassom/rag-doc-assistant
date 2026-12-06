"""Rapport d'évaluation (EF26) et fiche de notation lisible (D26)."""

from __future__ import annotations

from typing import Any

from rag.evaluation.execution import statut_au_seuil
from rag.evaluation.jeu import Jeu
from rag.evaluation.metriques import CIBLES, atteinte

LIBELLES = {
    "recall@5": "Recall@5",
    "mrr@5": "MRR",
    "exactitude": "Exactitude (réponses données)",
    "fidelite": "Fidélité",
    "precision_citations": "Précision des citations",
    "rappel_abstention": "Rappel d'abstention",
    "abstentions_a_tort": "Abstentions à tort",
}
NOTEES = {"exactitude", "fidelite", "precision_citations"}
SANS_REFERENCE = "(aucune : le corpus ne répond pas)"


def _v(x: Any, suffixe: str = "") -> str:
    if x is None:
        return "—"
    return f"{x:.2f}{suffixe}" if isinstance(x, float) else f"{x}{suffixe}"


def _ic(m: dict[str, Any]) -> str:
    if not m.get("ic95"):
        return "—"
    exacte = " (exact)" if m.get("ic_methode") == "exacte" else ""
    return f"[{m['ic95'][0]:.2f} ; {m['ic95'][1]:.2f}]{exacte}"


def _ic_latence(ic: list[float] | None) -> str:
    return f"[{ic[0]:.1f} ; {ic[1]:.1f}] s" if ic else "—"


def _cible(nom: str) -> str:
    if nom not in CIBLES:
        return "—"
    sens, valeur = CIBLES[nom]
    return f"{'≥' if sens == '>=' else '≤'} {valeur:g}"


def _section_aveugle(a: dict[str, Any]) -> list[str]:
    if not a["elements"]:
        return [
            f"Notation humaine à l'aveugle en attente (D38) : {len(a['questions'])} questions "
            f"({a['elements_a_noter']} éléments), colonne « note_humaine » de "
            "`verification-aveugle.csv` à remplir.\n"
        ]
    kappa = "non défini (notes toutes identiques)" if a["kappa"] is None else f"{a['kappa']:.2f}"
    return [
        f"Notation humaine **à l'aveugle** (D38) sur {len(a['questions'])} autres questions : "
        f"{a['elements']} / {a['elements_a_noter']} éléments notés sans voir la note du juge, "
        f"accord **{a['accord']:.0%}**, {a['desaccords']} désaccord(s), kappa de Cohen "
        f"**{kappa}** ; « non » donnés : {a['non_juge']} par le juge, {a['non_humain']} par "
        "l'humain.\n",
        "Presque toutes les notes sont « oui » : le kappa dépend alors de très peu "
        "d'éléments, et les désaccords sur les « non » comptent plus que l'accord global.\n",
    ]


def _section_juge(juge: dict[str, Any]) -> list[str]:
    md = [
        "## Notation : juge IA vérifié par un humain (D27)\n",
        f"Exactitude, fidélité et précision des citations : notes proposées par **{juge['juge']}** "
        f"le {juge.get('date', '?')}, chacune avec une justification (colonne « commentaire » de "
        "`notation.csv`). Méthode : " + juge.get("methode", "—") + "\n",
    ]
    if juge.get("verification_aveugle"):
        md += _section_aveugle(juge["verification_aveugle"])
    v = juge.get("verification")
    if not v:
        if juge.get("verification_aveugle"):
            return md
        md.append(
            "Aucune vérification humaine n'est encore faite : ces trois chiffres sont ceux du "
            "juge seul.\n"
        )
        return md
    if not v["elements"]:
        md.append(
            f"Vérification humaine en attente : {len(v['questions'])} questions tirées au "
            f"hasard ({v['elements_a_verifier']} éléments), colonne « accord » de "
            "`verification.csv` à remplir.\n"
        )
        return md
    kappa = "non défini (notes toutes identiques)" if v["kappa"] is None else f"{v['kappa']:.2f}"
    md += [
        f"Vérification humaine sur {len(v['questions'])} questions tirées au hasard "
        f"({', '.join(v['questions'])}) : {v['elements']} / {v['elements_a_verifier']} éléments "
        f"vérifiés, accord **{v['accord']:.0%}**, {v['desaccords']} désaccord(s), kappa de Cohen "
        f"**{kappa}**.\n",
        "La section 7.3 demande 50 réponses notées à la main et un kappa d'au moins 0,6 pour se "
        "fier au juge seul : avec cet échantillon, l'accord est une indication, pas une "
        "validation. Limite : la note du juge était visible pendant la vérification.\n",
    ]
    return md


def _ensemble(m: dict[str, Any]) -> str:
    if m["valeur"] is None:
        reste = m.get("reste_a_noter")
        return f"à noter ({reste} réponse(s) restante(s))" if reste else "—"
    return f"{_v(m['valeur'])} {_ic(m)}"


def _ligne(nom: str, m: dict[str, Any]) -> str:
    if nom in NOTEES and m["valeur"] is None:
        return f"| {LIBELLES[nom]} | à noter | — | {_cible(nom)} | — | notation.csv |"
    detail = f"{round(m['numerateur'], 2):g} / {m['denominateur']:g}"
    return (
        f"| {LIBELLES[nom]} | {_v(m['valeur'])} | {_ic(m)} | {_cible(nom)} | "
        f"{atteinte(nom, m['valeur'], m.get('ic95'))} | {detail} |"
    )


def rapport_markdown(
    execution: dict[str, Any],
    m: dict[str, Any],
    groupes: dict[str, dict[str, dict[str, Any]]],
    points: list[dict[str, Any]],
    avancement: dict[str, int],
    contexte: dict[str, Any],
    juge: dict[str, Any] | None = None,
) -> str:
    details = execution["details"]
    seuil = contexte["seuil_abstention"]
    c = contexte
    md = [
        f"# Évaluation : {c['jeu']}\n",
        f"- Date : {c['date']} · graine {c['graine']} · commit {c.get('commit') or 'inconnu'}",
        f"- Jeu : `{c['chemin_jeu']}`, {c['nb_questions']} questions, SHA-256 "
        f"`{c['empreinte_jeu'][:12]}`",
        f"- Configuration : `{c['chemin_config']}` (version {c['version_config']}) · k = {c['k']} "
        f"· seuil d'abstention {seuil}",
        f"- LLM : {c['modele']} (empreinte `{(c.get('empreinte_modele') or '')[:19]}`) · prompt "
        f"{c['version_prompt']} (système `{c['empreinte_systeme'][:12]}`, gabarit "
        f"`{c['empreinte_gabarit'][:12]}`) · Ollama {c.get('version_ollama') or 'inconnue'}",
        f"- Recherche : {c['embeddings']} · découpage {c['decoupage']}",
        f"- Chauffe (non comptée) : {_v(execution['chauffe'].get('duree_s'), ' s')}, dont "
        f"chargement du modèle {_v(execution['chauffe'].get('chargement_s'), ' s')}",
        "",
        "Intervalles à 95 % : bootstrap sur les questions, 1 000 rééchantillonnages (section "
        "7.3) ; « (exact) » : toutes les questions réussissent ou échouent, le bootstrap ne "
        "donnerait aucune largeur, l'intervalle est celui de Clopper-Pearson. Cibles de la "
        "section 7.2 ; latence : ENF01 révisé à 20 s sur processeur (D22). Atteinte : « oui » "
        "si tout l'intervalle respecte la cible, « estimation seulement » si la valeur la "
        "respecte mais pas tout l'intervalle (D38).\n",
        "## Résultats\n",
        "| Métrique | Valeur | IC 95 % | Cible | Atteinte | Détail |",
        "|---|---|---|---|---|---|",
        *(_ligne(nom, m[nom]) for nom in LIBELLES),
        f"| Latence p95 (erreurs comprises) | {_v(m['latence_p95_s'], ' s')} | "
        f"{_ic_latence(m.get('latence_p95_ic95'))} | ≤ 20 s | "
        f"{atteinte('latence_p95_s', m['latence_p95_s'], m.get('latence_p95_ic95'))} | médiane "
        f"{_v(m['latence_mediane_s'], ' s')}, max {_v(m['latence_max_s'], ' s')} |",
        "| Coût par question | 0 € | — | mesuré | — | tout est local (ENF11) |",
        "",
    ]
    # Notation
    a_noter = {
        k.removesuffix("_a_noter"): v for k, v in avancement.items() if k.endswith("_a_noter")
    }
    if a_noter:
        faits = ", ".join(
            f"{e} {avancement.get(e + '_notes', 0)}/{n}" for e, n in sorted(a_noter.items())
        )
        md += _section_juge(juge) if juge else []
        md += [
            "## Notation manuelle\n" if not juge else "### Avancement de la notation\n",
            f"Éléments notés : {faits}. Les affirmations sans citation sont notées « non » "
            "d'office et ne figurent pas dans ce compte. Une question ne compte dans la "
            "fidélité ou la précision des citations que si tous ses éléments sont notés. "
            "Pour mettre à jour : remplir la colonne « note » de `notation.csv`, puis lancer "
            f"`rag eval --rapport {c['dossier']}`.\n",
        ]
    # Autres contrôles
    s = m["statuts"]
    md += [
        "## Autres contrôles\n",
        f"- Statuts au seuil {seuil} : {s['repondu']} réponses, {s['abstention']} abstentions, "
        f"{s['erreur']} erreurs",
        f"- Exactitude sur l'ensemble des questions avec référence (abstention ou erreur = "
        f"fausse) : {_ensemble(m['exactitude_ensemble'])}",
        f"- Réponses dans la langue de la question : {_v(m['bonne_langue']['valeur'])} "
        f"({m['bonne_langue']['numerateur']:g} / {m['bonne_langue']['denominateur']:g}) ; "
        f"réponses avec des phrases dans l'autre langue : {m['langues_melangees']}",
        f"- Citations invalides : {_v(m['citations_invalides']['valeur'])} "
        f"({m['citations_invalides']['numerateur']:g} / "
        f"{m['citations_invalides']['denominateur']:g})",
        f"- Phrases sans citation : {_v(m['phrases_sans_citation']['valeur'])} "
        f"({m['phrases_sans_citation']['numerateur']:g} / "
        f"{m['phrases_sans_citation']['denominateur']:g})",
        "",
    ]
    # Par type et par langue
    for titre, cle in (("Par type", "type"), ("Par langue", "langue")):
        md += [
            f"## {titre}\n",
            "| | Questions | Recall@5 | MRR | Rappel d'abstention | Abstentions à tort | "
            "Exactitude | Latence p95 |",
            "|---|---|---|---|---|---|---|---|",
        ]
        for nom, g in groupes[cle].items():
            n = sum(1 for d in details if d[cle] == nom)
            md.append(
                f"| {nom} | {n} | {_v(g['recall@5']['valeur'])} | {_v(g['mrr@5']['valeur'])} | "
                f"{_v(g['rappel_abstention']['valeur'])} | {_v(g['abstentions_a_tort']['valeur'])} "
                f"| {_v(g['exactitude']['valeur'])} | {_v(g['latence_p95_s'], ' s')} |"
            )
        md.append("")
    # Courbe
    md += [
        "## Seuil d'abstention : courbe (section 7.4)\n",
        "Le LLM a répondu à toutes les questions ; chaque seuil est appliqué après coup, ce qui "
        "donne exactement le résultat de `rag ask` avec ce seuil.\n",
        "| Seuil | Réponses | Rappel d'abstention | Abstentions à tort | Exactitude (ensemble) "
        "| Latence p95 |",
        "|---|---|---|---|---|---|",
        *(
            f"| {p['seuil']:g}{' (config.)' if p['seuil'] == seuil else ''} | {p['repondu']} | "
            f"{_v(p['rappel_abstention'])} | {_v(p['abstentions_a_tort'])} | "
            f"{_v(p['exactitude_ensemble'])} | {_v(p['latence_p95_s'], ' s')} |"
            for p in points
        ),
        "",
    ]
    # Points à examiner
    a_tort = [
        d
        for d in details
        if d["type"] != "sans_reponse" and statut_au_seuil(d, seuil) == "abstention"
    ]
    inventees = [
        d for d in details if d["type"] == "sans_reponse" and statut_au_seuil(d, seuil) == "repondu"
    ]
    manquees = [
        d for d in details if d["type"] != "sans_reponse" and (d["rang"] is None or d["rang"] > 5)
    ]
    erreurs = [d for d in details if d["statut_llm"] == "erreur"]
    md.append("## Points à examiner\n")
    for titre, liste in (
        ("Abstentions à tort", a_tort),
        ("Réponses à des questions sans réponse dans le corpus", inventees),
        ("Recherche : aucune source de référence dans les 5 premiers passages", manquees),
        ("Erreurs", erreurs),
    ):
        md.append(f"### {titre} ({len(liste)})\n")
        for d in liste:
            raison = d.get("raison_abstention") or {}
            if d["score_premier"] is not None and d["score_premier"] < seuil:
                pourquoi = f"score {d['score_premier']} < {seuil}"
            elif raison:
                pourquoi = f"modèle ({raison.get('forme')})"
            else:
                pourquoi = d.get("erreur") or ""
            md.append(f"- **{d['question_id']}** ({d['type']}, {d['langue']}) : {d['question']}")
            if titre.startswith("Abstentions"):
                md.append(f"  - raison : {pourquoi}")
            elif titre.startswith("Réponses"):
                md.append(f"  - réponse : {' '.join(d['reponse'].split())[:400]}")
            elif titre.startswith("Recherche"):
                md.append(f"  - attendu : {'; '.join(d['sources'])}")
            else:
                md.append(f"  - {d.get('erreur')}")
        md.append("")
    # Détail
    md += [
        "## Détail par question\n",
        "| Question | Type | Langue | Rang | Score 1er | Statut | Latence |",
        "|---|---|---|---|---|---|---|",
        *(
            f"| {d['question_id']} | {d['type']} | {d['langue']} | "
            f"{d['rang'] if d['rang'] is not None else '—'} | {d['score_premier']} | "
            f"{statut_au_seuil(d, seuil)} | {d['latence_ms'] / 1000:.1f} s |"
            for d in details
        ),
        "",
    ]
    return "\n".join(md) + "\n"


def _cites(affirmation: dict[str, Any], valides: set[int]) -> str:
    if not affirmation["cite"]:
        return "rien (notée non d'office)"
    return ", ".join(
        f"[{n}]" if n in valides else f"[{n}] (invalide : aucun passage)"
        for n in affirmation["cite"]
    )


def notation_markdown(execution: dict[str, Any], jeu: Jeu) -> str:
    """Fiche lisible pour remplir notation.csv : pour chaque réponse, la référence,
    les affirmations numérotées et le texte complet des passages cités."""
    references = {q.question_id: q.reponse_reference for q in jeu.questions}
    md = [
        "# Fiche de notation\n",
        "À lire à côté de `notation.csv` (s'ouvre dans Excel). Pour chaque ligne du CSV, "
        "écrire **oui** ou **non** dans la colonne « note » :\n",
        "- **exactitude** : la réponse de l'assistant est-elle équivalente à la référence ? "
        "Une réponse incomplète sur un point essentiel, ou qui ajoute une erreur, vaut non. "
        "Pour une question piège, la réponse doit corriger la prémisse fausse.",
        "- **affirmation n** : la phrase est-elle soutenue par au moins un des passages "
        "qu'elle cite (texte complet ci-dessous) ? Juger sur le passage, pas sur ses "
        "connaissances. Les phrases sans citation sont déjà notées non.",
        "- **citation [n]** : le passage [n] contient-il bien l'information pour laquelle il "
        "est cité ?\n",
        "Les cases vides ne comptent pas : on peut noter en plusieurs fois.\n",
    ]
    for d in execution["details"]:
        if d["statut_llm"] != "repondu":
            continue
        valides = {c["numero"] for c in d["citations"]}
        md += [
            f"\n## {d['question_id']} · {d['type']} · {d['langue']}\n",
            f"**Question** : {d['question']}\n",
            f"**Référence** : {references.get(d['question_id']) or SANS_REFERENCE}\n",
            "**Réponse de l'assistant** :\n",
            *(f"> {ligne}" for ligne in d["reponse"].splitlines()),
            "",
            "**Affirmations** :\n",
            *(
                f"{a['numero']}. {a['phrase']} — cite : {_cites(a, valides)}"
                for a in d["affirmations"]
            ),
            "",
            "**Passages cités** :\n",
        ]
        for c in d["citations"]:
            lieu = c["section"] or f"p. {c['page']}"
            texte = " ".join(d["textes_cites"].get(str(c["numero"]), "").split())
            md += [f"- **[{c['numero']}] {c['nom_fichier']} › {lieu}**", "", f"  > {texte}", ""]
    return "\n".join(md) + "\n"

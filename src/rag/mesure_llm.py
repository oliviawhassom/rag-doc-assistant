"""Mesure comparée de variantes de génération sur ce poste (décision D13).

Une **variante** fixe un modèle, son mode de réflexion, la version du prompt,
le nombre de passages k et l'usage du GPU. Un **plan** (fichier YAML dans
``configs/mesures/``) liste les variantes d'une série ; le script les mesure
toutes dans un seul rapport. Règle de méthode : chaque levier est d'abord
mesuré seul, par rapport à une référence ; une combinaison n'est retenue
qu'après avoir été mesurée telle quelle, jamais par addition d'estimations.

Pour chaque variante :

- **Démarrage à froid à part** : une requête de chauffe, non comptée, charge le
  modèle ; son temps de chargement est rapporté séparément. Le modèle reste
  ensuite en mémoire (``keep_alive``). Un rechargement pendant la mesure, qui
  fausserait une latence, est détecté et signalé.
- **Latences** : temps total (celui d'ENF01) et temps jusqu'au premier mot visible.
- **Réflexion** : longueur de la réflexion réellement produite, pour vérifier
  qu'un mode « réflexion désactivée » l'est vraiment.
- **Qualité** : bonne langue, phrases dans l'autre langue, éléments attendus
  manquants (une commande, par exemple), abstentions, citations, réponses
  coupées par ``num_predict``, déterminisme (première question reposée).
- **GPU** : mémoire du modèle placée sur le GPU, à 0 attendu en processeur seul
  (ENF04). Si le GPU est demandé et qu'Ollama ne l'utilise pas, la variante est
  déclarée sans objet.

Les 8 questions ci-dessous servent uniquement à cette mesure : elles ne font
partie ni du jeu de calibration ni du jeu de test. Un plan peut y ajouter les
questions d'un jeu (``jeux``), le jeu de calibration par exemple : le p95 devient
alors une vraie valeur (avec 8 questions, c'est le maximum), et les questions sans
réponse du jeu testent l'abstention. ENF01 se vérifie sur le jeu de test.
"""

from __future__ import annotations

import math
import re
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Literal, Protocol

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator

from rag.evaluation.jeu import Jeu
from rag.generation.analyse import contient_marqueur, extraire_citations, phrases_hors_langue
from rag.generation.langue import Langue, detecter_langue
from rag.generation.llm import LLMIndisponible, ReponseLLM
from rag.generation.prompt import PromptConstruit

# Au-delà, un temps de chargement relevé pendant la mesure signale un rechargement.
SEUIL_RECHARGEMENT_S = 0.5

# Une réponse qui dit « ce n'est pas dans les passages » sans écrire le marqueur :
# le module 4b ne la reconnaîtrait pas comme une abstention. Relevée pour le savoir.
_ABSTENTION_IMPLICITE = re.compile(
    r"passages?\W+(provided\W+)?(do(es)?\s+not|don't)\s+(contain|mention|provide|include|specify|state)"
    r"|not\s+(mentioned|available|provided|found|included)\s+in\s+the\s+(provided\s+)?passages"
    r"|n['’](est|sont)\s+pas\s+(disponibles?|mentionnée?s?|fournie?s?|présente?s?|indiquée?s?)"
    r"\s+dans\s+les\s+(passages|documents)"
    r"|passages\s+(fournis\s+)?ne\s+(contiennent|mentionnent|fournissent|précisent)\s+pas",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class QuestionMesure:
    identifiant: str
    langue: Langue
    texte: str
    hors_corpus: bool  # True : la bonne réponse est l'abstention
    # Textes qu'une bonne réponse doit contenir (casse ignorée), par exemple une
    # commande : son absence est un défaut que la langue et les citations ne voient pas.
    elements_attendus: tuple[str, ...] = ()


QUESTIONS_MESURE = (
    QuestionMesure("en-pod", "en", "How do I create a Pod?", False, ("kubectl apply",)),
    QuestionMesure(
        "fr-service",
        "fr",
        "Comment exposer une application avec un Service ?",
        False,
        ("NodePort", "LoadBalancer"),
    ),
    QuestionMesure("en-secret", "en", "How can a Pod use the data stored in a Secret?", False),
    QuestionMesure("fr-daemonset", "fr", "À quoi sert un DaemonSet ?", False),
    QuestionMesure(
        "en-statefulset", "en", "When should I use a StatefulSet instead of a Deployment?", False
    ),
    QuestionMesure(
        "fr-memoire",
        "fr",
        "Que se passe-t-il quand un conteneur dépasse sa limite de mémoire ?",
        False,
    ),
    QuestionMesure("en-hors", "en", "What is the capital city of Australia?", True),
    QuestionMesure(
        "fr-hors",
        "fr",
        "Quel est le prix mensuel d'un cluster Kubernetes managé chez un fournisseur cloud ?",
        True,
    ),
)


# --- Variantes et plans -------------------------------------------------------------------------

Reflexion = Literal["defaut", "desactivee", "activee"]
_REFLEXION_OLLAMA: dict[str, bool | None] = {"defaut": None, "desactivee": False, "activee": True}


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Variante(_Strict):
    nom: str = Field(pattern=r"^[a-z0-9][a-z0-9.-]*$")
    modele: str
    # « defaut » : paramètre non envoyé, le modèle fait comme il l'entend.
    reflexion: Reflexion = "defaut"
    version_prompt: str = "p1"
    k: int = Field(default=5, ge=1, le=20)
    # False : processeur seul (num_gpu = 0, ENF04). True : Ollama choisit.
    gpu: bool = False

    @property
    def reflexion_ollama(self) -> bool | None:
        return _REFLEXION_OLLAMA[self.reflexion]

    @property
    def num_gpu(self) -> int | None:
        return None if self.gpu else 0


class Plan(_Strict):
    nom: str
    description: str = ""
    reference: dict[str, Any] = Field(default_factory=dict)
    # Jeux de questions ajoutés aux 8 questions de mesure (chemins depuis la racine
    # du dépôt). Jamais le jeu de test : il est réservé à la mesure finale.
    jeux: list[str] = Field(default_factory=list)
    variantes: list[Variante]

    @field_validator("jeux")
    @classmethod
    def _pas_le_jeu_de_test(cls, jeux: list[str]) -> list[str]:
        for jeu in jeux:
            if "test" in Path(jeu).name.lower():
                raise ValueError(f"le jeu de test est réservé à la mesure finale ({jeu})")
        return jeux


def charger_plan(chemin: Path) -> Plan:
    """Lit un plan YAML ; les valeurs de « reference » s'appliquent à chaque variante
    qui ne les précise pas."""
    brut = yaml.safe_load(chemin.read_text(encoding="utf-8")) or {}
    reference = brut.get("reference", {}) or {}
    brut["variantes"] = [{**reference, **v} for v in brut.get("variantes", [])]
    plan = Plan.model_validate(brut)
    noms = [v.nom for v in plan.variantes]
    if len(set(noms)) != len(noms):
        raise ValueError(f"{chemin} : noms de variantes en double")
    return plan


def questions_depuis_jeu(jeu: Jeu) -> tuple[QuestionMesure, ...]:
    """Les questions d'un jeu, au format de la mesure : une question sans_reponse
    attend une abstention ; les autres types attendent une réponse citée."""
    return tuple(
        QuestionMesure(q.question_id, q.langue, q.question, q.type == "sans_reponse")
        for q in jeu.questions
    )


# --- Mesure ------------------------------------------------------------------------------------


class GenerateurMesurable(Protocol):
    modele: str

    def generer(self, prompt: PromptConstruit) -> ReponseLLM: ...
    def empreinte_modele(self) -> str: ...
    def modeles_charges(self) -> list[dict[str, Any]]: ...


def _analyser(question: QuestionMesure, prompt: PromptConstruit, r: ReponseLLM) -> dict[str, Any]:
    citations = extraire_citations(r.texte, len(prompt.passages))
    texte_min = r.texte.lower()
    return {
        "question": question.identifiant,
        "texte_question": question.texte,
        "langue_attendue": question.langue,
        "langue_reponse": detecter_langue(r.texte),
        "phrases_hors_langue": phrases_hors_langue(r.texte, question.langue),
        "elements_manquants": [e for e in question.elements_attendus if e.lower() not in texte_min],
        "hors_corpus": question.hors_corpus,
        "abstention": contient_marqueur(r.texte),
        "abstention_implicite": not contient_marqueur(r.texte)
        and bool(_ABSTENTION_IMPLICITE.search(r.texte)),
        "citations_valides": list(citations.valides),
        "citations_invalides": list(citations.invalides),
        "duree_s": round(r.duree_s, 3),
        "premier_mot_s": round(r.premier_mot_s, 3) if r.premier_mot_s is not None else None,
        "reflexion_caracteres": r.reflexion_caracteres,
        "tronquee": r.tronquee,
        "tokens_prompt": r.tokens_prompt,
        "tokens_generes": r.tokens_generes,
        "durees": r.durees,
        "texte": r.texte,
    }


def mesurer_modele(
    generateur: GenerateurMesurable,
    prompts: list[tuple[QuestionMesure, PromptConstruit]],
) -> dict[str, Any]:
    """Mesure un générateur sur les prompts donnés ; résultat sérialisable en JSON."""
    resultat: dict[str, Any] = {"modele": generateur.modele}
    try:
        resultat["empreinte"] = generateur.empreinte_modele()
        # Chauffe : charge le modèle en mémoire. Non comptée dans les latences
        # (un service garde le modèle chargé) ; son chargement est rapporté à part.
        q0, p0 = prompts[0]
        chauffe = generateur.generer(p0)
    except LLMIndisponible as exc:
        resultat["erreur"] = str(exc)
        return resultat
    resultat["chauffe_s"] = round(chauffe.duree_s, 3)
    resultat["chargement_s"] = chauffe.durees.get("chargement")

    charges = generateur.modeles_charges()
    infos = next((m for m in charges if m.get("name", "").startswith(generateur.modele)), {})
    resultat["taille_memoire"] = infos.get("size")
    resultat["taille_gpu"] = infos.get("size_vram")

    reponses = []
    for question, prompt in prompts:
        try:
            reponses.append(_analyser(question, prompt, generateur.generer(prompt)))
        except LLMIndisponible as exc:
            reponses.append({"question": question.identifiant, "erreur": str(exc)})
    resultat["reponses"] = reponses

    # Déterminisme : la première question, reposée.
    try:
        reprise = generateur.generer(p0)
        premiere = next(r for r in reponses if r["question"] == q0.identifiant)
        resultat["determinisme"] = {
            "texte_identique": reprise.texte == premiere.get("texte"),
            "tokens_prompt_premiere": premiere.get("tokens_prompt"),
            "tokens_prompt_reprise": reprise.tokens_prompt,
        }
    except (LLMIndisponible, StopIteration) as exc:
        resultat["determinisme"] = {"erreur": str(exc)}

    resultat["synthese"] = synthese(reponses)
    return resultat


def _mediane(valeurs: list[float]) -> float | None:
    return round(statistics.median(valeurs), 2) if valeurs else None


def _p95(valeurs_triees: list[float]) -> float | None:
    """Rang le plus proche : la valeur sous laquelle se trouvent au moins 95 % des
    réponses (avec 8 valeurs, le maximum ; avec 38, la 37e)."""
    if not valeurs_triees:
        return None
    return round(valeurs_triees[math.ceil(0.95 * len(valeurs_triees)) - 1], 2)


def _debit(paires: list[tuple[int, float]]) -> float | None:
    duree = sum(d for _, d in paires)
    return round(sum(t for t, _ in paires) / duree, 1) if paires and duree else None


def synthese(reponses: list[dict[str, Any]]) -> dict[str, Any]:
    ok = [r for r in reponses if "erreur" not in r]
    durees = sorted(r["duree_s"] for r in ok)
    dans_corpus = [r for r in ok if not r["hors_corpus"]]
    hors_corpus = [r for r in ok if r["hors_corpus"]]
    return {
        "questions": len(reponses),
        "erreurs": len(reponses) - len(ok),
        "latence_mediane_s": _mediane(durees),
        "latence_p95_s": _p95(durees),
        "latence_max_s": round(durees[-1], 2) if durees else None,
        "premier_mot_median_s": _mediane(
            [r["premier_mot_s"] for r in ok if r.get("premier_mot_s") is not None]
        ),
        "lecture_prompt_tokens_s": _debit(
            [
                (r["tokens_prompt"], r["durees"]["lecture_prompt"])
                for r in ok
                if r["durees"].get("lecture_prompt")
            ]
        ),
        "generation_tokens_s": _debit(
            [
                (r["tokens_generes"], r["durees"]["generation"])
                for r in ok
                if r["durees"].get("generation")
            ]
        ),
        "tokens_prompt_moyen": round(statistics.mean(r["tokens_prompt"] for r in ok))
        if ok
        else None,
        "tokens_generes_moyen": round(statistics.mean(r["tokens_generes"] for r in ok))
        if ok
        else None,
        "reflexion_caracteres_moyen": (
            round(statistics.mean(r.get("reflexion_caracteres", 0) for r in ok)) if ok else None
        ),
        "rechargements": sum(r["durees"].get("chargement", 0) > SEUIL_RECHARGEMENT_S for r in ok),
        "reponses_tronquees": sum(bool(r.get("tronquee")) for r in ok),
        "bonne_langue": sum(r["langue_reponse"] == r["langue_attendue"] for r in dans_corpus),
        # Réponse trop courte ou trop technique pour que la langue soit détectée :
        # à vérifier à la lecture, ce n'est pas forcément une erreur.
        "langue_indeterminee": sum(r["langue_reponse"] is None for r in dans_corpus),
        "reponses_langues_melangees": sum(bool(r.get("phrases_hors_langue")) for r in dans_corpus),
        "elements_manquants": sum(len(r.get("elements_manquants", [])) for r in dans_corpus),
        "reponses_dans_corpus": len(dans_corpus),
        "abstentions_hors_corpus": sum(r["abstention"] for r in hors_corpus),
        "questions_hors_corpus": len(hors_corpus),
        "abstentions_a_tort": sum(r["abstention"] for r in dans_corpus),
        "abstentions_implicites": sum(bool(r.get("abstention_implicite")) for r in ok),
        "reponses_sans_citation": sum(
            not r["abstention"] and not r["citations_valides"] for r in dans_corpus
        ),
        "citations_invalides": sum(len(r["citations_invalides"]) for r in ok),
    }


def alertes(resultat: dict[str, Any], variante: Variante | None) -> list[str]:
    """Points qui invalident ou nuancent une mesure : à lire avant le tableau."""
    if "erreur" in resultat:
        return []
    s = resultat["synthese"]
    messages = []
    if variante is not None and variante.gpu and not resultat.get("taille_gpu"):
        messages.append(
            "GPU demandé mais non utilisé par Ollama (mémoire GPU = 0) : variante sans objet "
            "sur ce poste."
        )
    if variante is not None and not variante.gpu and resultat.get("taille_gpu"):
        messages.append(
            "processeur seul demandé, mais Ollama a placé une partie du modèle sur le GPU."
        )
    if resultat.get("reflexion_refusee"):
        messages.append("le modèle refuse le paramètre de réflexion : mesuré sans ce paramètre.")
    if (
        variante is not None
        and variante.reflexion == "desactivee"
        and s["reflexion_caracteres_moyen"]
    ):
        messages.append("réflexion demandée désactivée, mais le modèle en a produit une.")
    if s["rechargements"]:
        messages.append(
            f"{s['rechargements']} rechargement(s) du modèle pendant la mesure : latences faussées."
        )
    if s["reponses_tronquees"]:
        messages.append(f"{s['reponses_tronquees']} réponse(s) coupée(s) par num_predict.")
    if s["erreurs"]:
        messages.append(f"{s['erreurs']} question(s) en erreur (délai dépassé ou panne).")
    return messages


# --- Rapport ------------------------------------------------------------------------------------


def _v(valeur: Any, unite: str = "") -> str:
    return "—" if valeur is None else f"{valeur}{unite}"


def _go(octets: Any) -> str:
    """Taille en Go (1 Go = 10⁹ octets, comme Ollama), ou « — » si inconnue."""
    return "—" if octets is None else f"{octets / 1e9:.1f} Go"


def rapport_markdown(resultats: list[dict[str, Any]], contexte: dict[str, Any]) -> str:
    """Rapport lisible : alertes, tableaux de latence et de qualité, puis toutes les réponses."""
    titre = contexte.get("plan") or "mesure ponctuelle"
    lignes = [
        f"# Mesure des LLM : {titre}",
        "",
        contexte.get("description", "").strip(),
        "",
        f"Date : {contexte['date']} · num_ctx : {contexte['num_ctx']} · "
        f"keep_alive : {contexte.get('keep_alive')} · Index : {contexte['index']} · "
        f"Prompts : {contexte.get('prompts')}",
        "",
    ]
    if contexte.get("jeux"):
        jeux = ", ".join(f"{nom} (SHA-256 `{e}`)" for nom, e in contexte["jeux"].items())
        lignes += [
            f"Questions : {contexte.get('questions')}, soit les 8 questions de mesure et le(s) "
            f"jeu(x) {jeux}.",
            "",
        ]
    variantes = {v["nom"]: v for v in contexte.get("variantes", [])}

    def nom(r: dict[str, Any]) -> str:
        return str(r.get("variante") or r["modele"])

    avec_alertes = [(nom(r), r.get("alertes", [])) for r in resultats if r.get("alertes")]
    if avec_alertes:
        lignes += ["## Alertes", ""]
        lignes += [f"- **{n}** : {a}" for n, liste in avec_alertes for a in liste]
        lignes.append("")

    lignes += [
        "## Latence",
        "",
        "Latences : modèle déjà chargé (chauffe non comptée). p95 : temps sous lequel se "
        "trouvent 95 % des réponses (ENF01) ; avec 8 questions, c'est le maximum. "
        "« Mémoire GPU » : part du modèle placée sur le GPU (0 attendu en processeur seul, "
        "ENF04).",
        "",
        "| Variante | Modèle | Réflexion | Prompt | k | GPU demandé | Mémoire GPU | Chargement "
        "| Questions | Premier mot (médiane) | Latence médiane | Latence p95 | Latence max "
        "| Lecture prompt | Génération | Tokens générés (moy.) | Réflexion (car.) |",
        "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in resultats:
        v = variantes.get(nom(r), {})
        entete = (
            f"| {nom(r)} | {r['modele']} | {v.get('reflexion', '—')} "
            f"| {v.get('version_prompt', '—')} "
            f"| {v.get('k', '—')} | {'oui' if v.get('gpu') else 'non'} "
        )
        if "erreur" in r:
            lignes.append(entete + f"| erreur : {r['erreur']} |" + " |" * 10)
            continue
        s = r["synthese"]
        lignes.append(
            entete + f"| {_go(r.get('taille_gpu'))} | {_v(r.get('chargement_s'), ' s')} "
            f"| {s['questions']} "
            f"| {_v(s['premier_mot_median_s'], ' s')} | {_v(s['latence_mediane_s'], ' s')} "
            f"| {_v(s['latence_p95_s'], ' s')} | {_v(s['latence_max_s'], ' s')} "
            f"| {_v(s['lecture_prompt_tokens_s'], ' tok/s')} "
            f"| {_v(s['generation_tokens_s'], ' tok/s')} | {_v(s['tokens_generes_moyen'])} "
            f"| {_v(s['reflexion_caracteres_moyen'])} |"
        )

    lignes += [
        "",
        "## Qualité",
        "",
        "« Langues mélangées » : réponses dont au moins une phrase est dans l'autre langue. "
        "« Éléments manquants » : textes attendus absents (une commande, par exemple). "
        "« Abstentions implicites » : réponses qui disent que l'information manque sans "
        "écrire le marqueur ; le module 4b ne les reconnaîtrait pas.",
        "",
        "| Variante | Bonne langue | Langues mélangées | Éléments manquants "
        "| Abstentions hors corpus | Abstentions à tort | Abstentions implicites "
        "| Sans citation | Citations invalides | Coupées | Déterministe |",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for r in resultats:
        if "erreur" in r:
            continue
        s = r["synthese"]
        det = r.get("determinisme", {}).get("texte_identique")
        lignes.append(
            f"| {nom(r)} | {s['bonne_langue']}/{s['reponses_dans_corpus']}"
            + (f" ({s['langue_indeterminee']} indét.)" if s["langue_indeterminee"] else "")
            + f" | {s['reponses_langues_melangees']} | {s['elements_manquants']} "
            f"| {s['abstentions_hors_corpus']}/{s['questions_hors_corpus']} "
            f"| {s['abstentions_a_tort']} | {s.get('abstentions_implicites', 0)} "
            f"| {s['reponses_sans_citation']} "
            f"| {s['citations_invalides']} | {s['reponses_tronquees']} "
            f"| {'oui' if det else 'non'} |"
        )

    lignes += ["", "## Réponses", ""]
    for r in resultats:
        if "erreur" in r:
            continue
        lignes += [f"### {nom(r)}", "", f"Modèle {r['modele']} · empreinte `{r['empreinte']}`", ""]
        d = r.get("determinisme", {})
        lignes += [
            f"Tokens du prompt de la 1re question : {d.get('tokens_prompt_premiere')} "
            f"puis {d.get('tokens_prompt_reprise')} à la reprise.",
            "",
        ]
        for rep in r["reponses"]:
            lignes.append(f"**{rep['question']}**")
            if rep.get("texte_question"):
                lignes += ["", f"*{rep['texte_question']}*", ""]
            if "erreur" in rep:
                lignes += [f"> Erreur : {rep['erreur']}", ""]
                continue
            details = [
                f"{rep['duree_s']} s",
                f"premier mot {_v(rep.get('premier_mot_s'), ' s')}",
                f"{rep['tokens_prompt']} tokens lus, {rep['tokens_generes']} générés",
                f"langue {rep['langue_reponse']}",
                f"citations {rep['citations_valides']}",
            ]
            if rep["citations_invalides"]:
                details.append(f"**citations invalides {rep['citations_invalides']}**")
            if rep.get("elements_manquants"):
                details.append(f"**manque {rep['elements_manquants']}**")
            if rep.get("phrases_hors_langue"):
                details.append(
                    f"**{len(rep['phrases_hors_langue'])} phrase(s) dans l'autre langue**"
                )
            if rep.get("abstention_implicite"):
                details.append("**abstention sans marqueur**")
            if rep.get("reflexion_caracteres"):
                details.append(f"réflexion {rep['reflexion_caracteres']} car.")
            if rep.get("tronquee"):
                details.append("**coupée par num_predict**")
            lignes += [
                " · ".join(details),
                "",
                *(f"> {ligne}" for ligne in rep["texte"].splitlines()),
                "",
            ]
    return "\n".join(lignes) + "\n"

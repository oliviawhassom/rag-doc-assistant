"""Lecture de la réponse du LLM : marqueur d'abstention et citations (D14, D15).

Marqueur d'abstention. Le prompt demande au modèle de répondre exactement
``INTROUVABLE_DANS_LES_PASSAGES`` quand les passages ne suffisent pas. Un
modèle ajoute souvent du texte ou de la mise en forme autour : « **Réponse :**
`INTROUVABLE_DANS_LES_PASSAGES`. », minuscules, tirets ou espaces au lieu des
soulignés. La détection normalise donc le texte (majuscules, toute suite de
caractères non alphanumériques remplacée par « _ ») avant de chercher le
marqueur. Une phrase française comme « l'information est introuvable dans les
passages » est aussi reconnue, et c'est voulu : elle exprime la même chose.

Citations. Le modèle cite les passages par numéro : ``[1]``, ``[2][3]``,
``[2, 3]``. Un numéro hors de 1..n (aucun passage ne le porte) est une citation
invalide : retirée de l'affichage, mais comptée et journalisée (D14).
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from rag.generation.langue import detecter_langue

MARQUEUR = "INTROUVABLE_DANS_LES_PASSAGES"

_NON_ALPHANUM = re.compile(r"[^0-9A-Z]+")
_CITATION = re.compile(r"\[\s*(\d+(?:\s*[,;]\s*\d+)*)\s*\]")


def contient_marqueur(texte: str) -> bool:
    normalise = _NON_ALPHANUM.sub("_", texte.upper())
    return MARQUEUR in normalise


@dataclass(frozen=True)
class Citations:
    valides: tuple[int, ...]  # numéros valides, dans l'ordre de première apparition
    invalides: tuple[int, ...]  # numéros cités qui ne correspondent à aucun passage


def extraire_citations(texte: str, nb_passages: int) -> Citations:
    valides: list[int] = []
    invalides: list[int] = []
    for groupe in _CITATION.finditer(texte):
        for brut in re.split(r"[,;]", groupe.group(1)):
            numero = int(brut)
            cible = valides if 1 <= numero <= nb_passages else invalides
            if numero not in cible:
                cible.append(numero)
    return Citations(tuple(valides), tuple(invalides))


# --- Langue phrase par phrase -------------------------------------------------------------------

_BLOC_CODE = re.compile(r"```.*?(```|\Z)", re.DOTALL)
_CODE_EN_LIGNE = re.compile(r"`[^`\n]*`")
_FIN_DE_PHRASE = re.compile(r"(?<=[.!?:;])\s+|\n+")
MOTS_MINIMUM_PHRASE = 5  # en dessous, la langue d'une phrase n'est pas jugée


def phrases_hors_langue(texte: str, langue: str) -> list[str]:
    """Phrases écrites dans l'autre langue que celle attendue.

    Une réponse peut être « en français » dans l'ensemble et contenir des phrases
    anglaises recopiées telles quelles d'un passage : la détection sur la réponse
    entière ne le voit pas. On découpe donc en phrases, hors blocs de code et
    code en ligne (une commande n'a pas de langue), et on juge chaque phrase d'au
    moins ``MOTS_MINIMUM_PHRASE`` mots.
    """
    prose = _CODE_EN_LIGNE.sub(" ", _BLOC_CODE.sub(" ", texte))
    phrases = [p.strip() for p in _FIN_DE_PHRASE.split(prose) if p and p.strip()]
    hors = []
    for phrase in phrases:
        if len(phrase.split()) < MOTS_MINIMUM_PHRASE:
            continue
        detectee = detecter_langue(phrase)
        if detectee is not None and detectee != langue:
            hors.append(phrase)
    return hors


# --- Abstention implicite (D21, D23) ------------------------------------------------------------

# Une réponse qui dit « ce n'est pas dans les passages » sans écrire le marqueur.
# Observée chez qwen3.5:4b (série 2b) : 2 abstentions sur 8 prennent cette forme.
# La chaîne de réponse (D23) la traite comme une abstention, mais seulement si la
# réponse ne cite aucun passage valide : une réponse citée qui précise qu'un détail
# manque (« the passages do not specify the default ») reste une réponse.
_ABSTENTION_IMPLICITE = re.compile(
    r"passages?\W+(provided\W+)?(do(es)?\s+not|don't)\s+"
    r"(contain|mention|provide|include|specify|state)"
    r"|not\s+(mentioned|available|provided|found|included)\s+in\s+the\s+(provided\s+)?passages"
    r"|n['’](est|sont)\s+pas\s+(disponibles?|mentionnée?s?|fournie?s?|présente?s?|indiquée?s?)"
    r"\s+dans\s+les\s+(passages|documents)"
    r"|passages\s+(fournis\s+)?ne\s+(contiennent|mentionnent|fournissent|précisent)\s+pas"
    # D29 : formes observées en démo (« Il n'est pas possible de répondre à cette question
    # en utilisant les passages fournis. … ne contiennent aucune information sur … »).
    r"|(impossible|pas\s+possible)\s+de\s+répondre"
    r"|ne\s+(contiennent|contient|mentionnent|mentionne|fournissent|fournit)\s+aucune\s+information"
    r"|(cannot|can't|unable\s+to)\s+answer\s+(this|the)\s+question"
    r"|(contain|contains|provide|provides)\s+no\s+information",
    re.IGNORECASE,
)


def abstention_implicite(texte: str) -> bool:
    """Le texte dit que les passages ne contiennent pas l'information."""
    return bool(_ABSTENTION_IMPLICITE.search(texte))


# --- Conversion des citations (D14, D23) ---------------------------------------------------------


def convertir_citations(texte: str, etiquettes: dict[int, str]) -> str:
    """Remplace chaque groupe ``[1]``, ``[2, 3]`` par ``[étiquette]`` pour chaque
    numéro valide (``etiquettes``), et retire les numéros invalides. Un même
    passage cité deux fois de suite n'est écrit qu'une fois ; un groupe retiré
    l'est avec l'espace qui le précédait. Le reste du texte n'est pas modifié."""

    def remplacer(groupe: re.Match[str]) -> str:
        vus: list[str] = []
        for brut in re.split(r"[,;]", groupe.group(1)):
            etiquette = etiquettes.get(int(brut))
            if etiquette is not None and etiquette not in vus:
                vus.append(etiquette)
        # Groupe entièrement invalide : un repère, pour retirer aussi l'espace
        # qui le précédait, sans toucher aux autres espaces (code indenté, « : »).
        return "".join(f"[{e}]" for e in vus) or _RETIRE

    converti = _CITATION.sub(remplacer, texte)
    converti = re.sub(rf"[ \t]*{_RETIRE}", "", converti)
    # « [a][a] » produit par « [1][1] » ou « [1] [1] » : une seule fois.
    converti = re.sub(r"(\[[^\[\]]+\])([ \t]*\1)+", r"\1", converti)
    return converti.strip()


_RETIRE = "\x00"


# --- EF16 : chaque phrase factuelle porte une citation -------------------------------------------

MOTS_MINIMUM_FACTUELLE = 4  # en dessous (« `BestEffort` », « Burstable »), pas jugée


_CITATIONS_EN_TETE = re.compile(r"^(?:\s*\[\d+(?:\s*[,;]\s*\d+)*\])+\s*")
# Mots qui renvoient à la phrase précédente : une phrase qui commence ainsi perd son
# sens si la précédente est retirée (D36).
_ANAPHORE = re.compile(
    r"^(?:This|That|These|Those|It|They|Its|Their|Such|Ce|Cela|Ceci|Ces|Cette|Il|Elle|Ils|Elles)\b"
)


def phrases_factuelles(texte: str) -> list[tuple[str, tuple[int, ...]]]:
    """Les phrases d'au moins ``MOTS_MINIMUM_FACTUELLE`` mots, avec les numéros
    qu'elles citent (D14). Ce sont les « affirmations » dont on juge la fidélité.

    Les blocs de code sont exclus ; un « [1] » placé seul après un bloc de code
    ou en fin de paragraphe est rattaché à la phrase qui le précède, car c'est
    ainsi que les modèles citent une commande. Le code en ligne compte pour un mot.
    """
    prose = _BLOC_CODE.sub(" ", texte)
    phrases = [p.strip() for p in _FIN_DE_PHRASE.split(prose) if p and p.strip()]
    # Rattache les « phrases » faites seulement de citations à la précédente.
    fusionnees: list[str] = []
    for phrase in phrases:
        if fusionnees and not _CITATION.sub("", phrase).strip(" .,;:*-"):
            fusionnees[-1] += " " + phrase
        else:
            fusionnees.append(phrase)
    # « … exposed to Containers: `PostStart` and `PreStop`. [4] » (D28) ou « … supports
    # three modes for namespaces: `enforce`, `audit`, and `warn` [1][2]. » (D32) : une
    # phrase coupée au deux-points ou au point-virgule (D35), sans citation, est recollée
    # à sa suite si celle-ci porte la citation. Les éléments de liste restent à part.
    recollees: list[str] = []
    for phrase in fusionnees:
        if (
            recollees
            and recollees[-1].endswith((":", ";"))
            and _CITATION.search(recollees[-1]) is None
            and _CITATION.search(phrase) is not None
            and not phrase.lstrip().startswith(("-", "*"))
        ):
            recollees[-1] += " " + phrase
        else:
            recollees.append(phrase)
    fusionnees = recollees
    # « … directly. [1][3] They explain … » : les citations placées en tête d'une phrase,
    # juste après le point de la précédente, appartiennent à la précédente (D36).
    deplacees: list[str] = []
    for phrase in fusionnees:
        tete = _CITATIONS_EN_TETE.match(phrase)
        if deplacees and tete and phrase[tete.end() :].strip():
            deplacees[-1] += " " + tete.group(0).strip()
            phrase = phrase[tete.end() :].strip()
        deplacees.append(phrase)
    fusionnees = deplacees
    resultat = []
    for phrase in fusionnees:
        if len(_CITATION.sub(" ", phrase).split()) < MOTS_MINIMUM_FACTUELLE:
            continue
        numeros: list[int] = []
        for groupe in _CITATION.finditer(phrase):
            for brut in re.split(r"[,;]", groupe.group(1)):
                if int(brut) not in numeros:
                    numeros.append(int(brut))
        resultat.append((phrase, tuple(numeros)))
    return resultat


def phrases_sans_citation(texte: str) -> list[str]:
    """Phrases factuelles qui ne portent aucune citation (contrôle d'EF16)."""
    return [phrase for phrase, numeros in phrases_factuelles(texte) if not numeros]


def retirer_phrases_sans_citation(texte: str) -> tuple[str, list[str]]:
    """Retire du texte les phrases factuelles sans citation (D35).

    Renvoie le texte et les phrases retirées. Une phrase qu'on ne retrouve pas telle
    quelle dans le texte (recollée à partir de morceaux) est laissée en place. Si plus
    aucune citation ne resterait, le texte est rendu inchangé : la réponse n'est pas
    vidée, elle garde ses phrases signalées.
    """
    phrases = phrases_factuelles(texte)
    # De la fin vers le début : une phrase sans citation est gardée si la phrase qui la
    # suit, et qui reste, commence par « This », « It », « Cela »… (D36) : sans elle,
    # la suite ne veut plus rien dire. Elle reste alors signalée « sans citation ».
    a_retirer: list[str] = []
    suivante_gardee: str | None = None
    for phrase, numeros in reversed(phrases):
        if not numeros and not (suivante_gardee and _ANAPHORE.match(suivante_gardee)):
            a_retirer.append(phrase)
        else:
            suivante_gardee = phrase
    retirees: list[str] = []
    resultat = texte
    for phrase in reversed(a_retirer):
        if phrase in resultat:
            resultat = resultat.replace(phrase, "", 1)
            retirees.append(phrase)
    if not retirees or not _CITATION.search(resultat):
        return texte, []
    resultat = re.sub(r"[ \t]{2,}", " ", resultat)
    resultat = re.sub(r"[ \t]+\n", "\n", resultat)
    resultat = re.sub(r"\n{3,}", "\n\n", resultat)
    return resultat.strip(), retirees

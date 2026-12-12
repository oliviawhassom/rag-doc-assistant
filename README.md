# Assistant RAG pour documentation technique


https://github.com/user-attachments/assets/d636ce69-d474-4421-b013-d0ac57f2fb72


Un assistant qui répond en français ou en anglais à des questions sur la documentation Kubernetes (section « Concepts » : 166 fichiers, environ 259 000 mots). Il cite la source de chaque information et répond « Information introuvable dans le corpus » plutôt que d'inventer. Tout tourne en local, sans clé d'API ni coût par question, et la qualité est mesurée de façon reproductible.

**Stack** : Python · embeddings multilingues (`multilingual-e5-small`) · FAISS · LLM local avec Ollama (`qwen3.5:4b`) · pydantic · pytest, ruff, mypy.

## Exemple

```text
> rag ask "Peut-on faire tourner le plan de contrôle Kubernetes sur Windows ?"
Non, le plan de contrôle Kubernetes ne peut être exécuté que sur Linux
[intro.md, Windows nodes in Kubernetes]. Les nœuds travailleurs peuvent fonctionner
sous Windows ou Linux, mais l'orchestration doit se faire exclusivement sur un
système d'exploitation Linux [intro.md, Windows nodes in Kubernetes].

Sources :
  · intro.md › Windows nodes in Kubernetes
    « To enable the orchestration of Windows containers in Kubernetes, include Windows nodes… »

> rag ask "Comment configurer Jenkins pour déployer automatiquement sur un cluster Kubernetes ?"
Information introuvable dans le corpus

(Abstention : le modèle juge les passages insuffisants.)
```

## Fonctionnement

```text
documents ──► nettoyage ──► découpage ──► embeddings ──► index FAISS
                           (256 tokens)    (e5-small)
question ──► embedding ──► 5 passages les plus proches ──► score trop bas ? ──► abstention
                                                       └─► LLM local + prompt ──► réponse citée
                                                           (contrôle des citations et de la langue)
```

## Résultats

Évaluation sur 50 questions écrites à la main et gelées avant la mesure (40 avec réponse dans le corpus, 10 hors sujet ; 40 en anglais, 10 en français). Version 1.2, configuration `configs/default.yaml`. Le rapport complet est dans [rapports/eval/20261205-134149-test-v1-filtre](rapports/eval/20261205-134149-test-v1-filtre/rapport.md).

| Mesure | Estimation | IC 95 % | Objectif | Lecture |
|---|---|---|---|---|
| Réponses exactes | **0,87** | [0,76 ; 0,97] | ≥ 0,70 | atteint : tout l'intervalle est au-dessus |
| Bonne source parmi les 5 passages (Recall@5) | **0,88** | [0,78 ; 0,97] | ≥ 0,80 | estimation au-dessus, intervalle à cheval |
| Rang de la bonne source (MRR) | **0,71** | [0,59 ; 0,83] | ≥ 0,60 | estimation au-dessus, intervalle à cheval |
| Citations pertinentes | **0,94** | [0,88 ; 0,99] | ≥ 0,90 | estimation au-dessus, intervalle à cheval ; notation humaine : 0,93 [0,86 ; 0,99] |
| Phrases fidèles aux passages cités | **0,91** | [0,84 ; 0,97] | ≥ 0,90 | estimation au-dessus, intervalle à cheval ; **notation humaine : 0,89 [0,82 ; 0,95], sous l'objectif** |
| Questions hors sujet refusées | **10 / 10** | [0,69 ; 1,00] | ≥ 0,80 | estimation au-dessus, intervalle à cheval |
| Refus à tort | **2 / 40** | [0,00 ; 0,12] | ≤ 0,10 | estimation en dessous, intervalle à cheval |
| Temps de réponse (p95) | **19,6 s** | [16,5 ; 21,3] s | ≤ 20 s | estimation en dessous, intervalle à cheval |

Intervalles à 95 % par bootstrap sur les questions (1 000 tirages) ; pour 10 / 10, où le bootstrap ne donne aucune largeur, intervalle exact de Clopper-Pearson. **Avec 50 questions, seul l'objectif d'exactitude est atteint avec certitude** ; pour les autres, l'estimation respecte l'objectif mais l'intervalle contient aussi des valeurs qui ne le respectent pas : l'échantillon ne permet pas de trancher (D38).

Temps de réponse mesuré sur l'ordinateur de développement (Windows, AMD Ryzen AI 7 350 à 8 cœurs, 32 Go de mémoire, processeur seul, sans GPU) ; il varie d'une exécution à l'autre sur la même machine (17,7 s pour la v1, 20,6 s sur la calibration un autre soir). Il sera mesuré à nouveau sur le serveur de la démo.

**Par langue** (questions avec réponse) :

| | Questions | Recall@5 | MRR | Refus à tort |
|---|---|---|---|---|
| Anglais | 32 | 0,91 [0,81 ; 1,00] | 0,75 [0,61 ; 0,86] | 0 / 32 |
| Français | 8 | 0,75 [0,38 ; 1,00] | 0,56 [0,31 ; 0,81] | 2 / 8 |

**Évolution** (même jeu de test) :

| | v1 (29 nov.) | v1.2 (6 déc.) |
|---|---|---|
| Fidélité | 0,90 [0,83 ; 0,95] (112 / 125), objectif **non** atteint (0,896) | 0,91 [0,84 ; 0,97] (112 / 123) |
| Exactitude | 0,87 (33 / 38) | 0,87 (33 / 38) |
| Temps de réponse (p95) | 17,7 s | 19,6 s |

La hausse de fidélité est **mécanique** : le filtre de la v1.1 (D35) retire les phrases sans citation, et toutes ont la note « non » d'office. Les 112 phrases fidèles sont les mêmes ; seules 2 phrases non fidèles ont disparu. L'exactitude n'a pas baissé sur le test (mêmes 33 réponses exactes sur 38). Sur la calibration, en revanche, elle est passée de 0,91 à 0,87 : une réponse a perdu la seule phrase, non citée, qui corrigeait la prémisse fausse de la question.

**Notation.** Exactitude, fidélité et citations ont été notées par un juge IA, avec une justification pour chaque note. Un humain les a ensuite contrôlées sur **les 38 réponses données** :

- 8 questions vérifiées en voyant la note du juge (D27) : accord sur 49 éléments sur 49 ;
- les **30 autres notées à l'aveugle**, sans voir la note du juge (D38) : accord sur 185 éléments sur 191 (97 %), **kappa de Cohen 0,83**.

Selon la règle fixée avant la notation (kappa ≥ 0,6), le juge est jugé fiable, et les chiffres du tableau restent les siens. Mais les 6 désaccords vont presque tous dans le même sens : 5 fois, le juge a mis « oui » là où l'humain a vu un détail ajouté ou mal attribué. **Le juge est un peu indulgent sur la fidélité.** Avec les notes humaines, la fidélité est de **0,89** [0,82 ; 0,95], sous l'objectif de 0,90, et la précision des citations de 0,93. L'exactitude est la même (aucun désaccord).

### Utilisation du jeu de test

Un jeu de test s'use à chaque fois qu'on le regarde. Voici, honnêtement, comment test-v1 a servi (détail dans le [journal des décisions](docs/decisions.md)) :

- **Note de la v1** (29 novembre) : l'usage prévu, une seule exécution.
- **Corrections de mesure** (D28, D32, D35, D36 point 1) : des erreurs de l'outil de mesure (phrases mal coupées, citations mal rattachées) ont été trouvées en relisant des réponses du test. Elles changent la mesure, pas l'assistant, et s'appliquent pareil à toutes les versions.
- **Décisions prises sans le test** : D31 (retours d'utilisateurs), D33, D34, D37 (calibration et retours).
- **Décisions où le test a pesé** :
  - D35 : le résultat du filtre sur le test était connu avant que la règle de confirmation soit écrite ;
  - D36 point 2 : il est parti de deux réponses du test (test-21, test-50) devenues illisibles après le filtre.

Les chiffres de la v1.2 sur test-v1 peuvent donc être **un peu optimistes**. Un **nouveau jeu de test, test-v2** (50 questions, même répartition), et un jeu de **20 questions en français** ont été écrits puis **gelés le 12 décembre 2026**, avant toute mesure (D39). Ils ne serviront qu'une fois par version.

## Limites connues

- **Fidélité au niveau de l'objectif, pas au-dessus** : 0,91 selon le juge, 0,89 selon la notation humaine, intervalles à cheval sur 0,90. Le petit modèle ajoute parfois une phrase juste mais sans citation, ou un détail absent de la source. Le filtre retire les phrases sans citation (D35, D36) ; contrepartie : une réponse peut perdre une phrase utile. Les prompts plus stricts essayés (D33, D34) avaient des effets de bord.
- **Le français est moins bien servi** (Recall@5 de 0,75 sur 8 questions contre 0,91 sur 32 en anglais, voir le tableau par langue), car la documentation est en anglais. Les deux refus à tort sont des questions en français. Avec 8 questions, l'écart est net mais imprécis. Piste : un modèle d'embeddings plus fort en multilingue, ou une recherche hybride.
- **Notation humaine faite par une seule personne** : 30 réponses à l'aveugle, 8 en voyant la note du juge. Un second annotateur dirait si les cas limites sont tranchés de façon stable.
- **Jeu de test déjà utilisé plusieurs fois** (voir plus haut) : test-v2 et test-v2-fr gelés, première mesure à venir (D39).

## Démarche

Le projet suit un cahier des charges (exigences EF/ENF), module par module. Chaque choix est daté et justifié dans le [journal des décisions](docs/decisions.md) (D1 à D39). Le choix du LLM, du seuil d'abstention et du prompt de départ s'est fait sur un jeu de calibration séparé ; ce que le jeu de test a influencé ensuite est dit dans « Utilisation du jeu de test ». Documentation par module : [ingestion](docs/01-ingestion.md), [découpage](docs/02-decoupage.md), [embeddings et index](docs/03-embeddings-index.md), [génération](docs/04-generation.md), [évaluation](docs/05-evaluation.md).

| Module | Exigences | État |
|---|---|---|
| Ingestion : import, extraction par page, nettoyage, doublons | EF01–EF05 | ✅ |
| Découpage en passages : sections, taille fixe ou par titres | EF06, EF07 | ✅ |
| Embeddings, index FAISS et recherche | EF08, EF09, EF11 | ✅ |
| Génération, citations, abstention | EF15–EF18, EF20, EF21 | ✅ |
| Évaluation | EF22, EF23, EF26 | ✅ (D25–D27) |
| Journalisation sans secrets | EF27, EF28 | ✅ |

## Installation

Python 3.11 ou plus récent, et git (pour télécharger le corpus). Une commande par ligne : elles fonctionnent telles quelles sous Windows PowerShell, macOS et Linux.

```bash
python -m venv .venv
pip install --upgrade pip
pip install -r requirements-dev.txt
pip install -e .
```

Entre la première et la deuxième ligne, activer l'environnement virtuel :

| Système | Commande d'activation |
|---|---|
| Windows PowerShell | `.venv\Scripts\Activate.ps1` |
| Windows cmd | `.venv\Scripts\activate.bat` |
| macOS / Linux | `source .venv/bin/activate` |

Une fois activé, l'invite commence par `(.venv)`. Si PowerShell refuse d'exécuter le script d'activation (« l'exécution de scripts est désactivée »), autoriser les scripts locaux pour l'utilisateur courant puis réessayer :

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

## Utilisation

```bash
# 1. Télécharger le corpus (documentation Kubernetes, CC BY 4.0, commit figé)
python scripts/download_corpus.py

# 2. Importer, nettoyer, découper et indexer les documents
rag ingest data/corpus/kubernetes --config configs/default.yaml

# 3. Poser une question (Ollama lancé, modèle téléchargé : ollama pull qwen3.5:4b)
rag ask "Que fait la politique de concurrence Forbid d'un CronJob ?" --config configs/default.yaml
rag ask "How do I create a Pod?" --config configs/default.yaml --json   # format 6.2
```

`rag ask` répond avec ses citations `[fichier, section]`, ou affiche « Information introuvable dans le corpus » (D23). Une réponse prend une quinzaine de secondes sur processeur. Chaque question est journalisée dans `store/journal/requetes.jsonl`. Codes de sortie : 0 (réponse ou abstention), 2 (configuration, index absent, question vide ou de plus de 1 000 caractères), 3 (le LLM n'a pas pu répondre ; aucune réponse n'est affichée).

`python -m rag` est équivalent à `rag` et fonctionne même si le dossier des commandes Python n'est pas dans le PATH.

La commande importe les documents, puis découpe tout le corpus en passages selon la section `decoupage` de la configuration. Le résultat est écrit dans `store/` :
- `documents.jsonl` et `pages/` : les documents et le texte nettoyé de chaque page ;
- `passages/<configuration>/` : les passages et un `meta.json` avec les statistiques du découpage.

Relancer la commande ne réimporte que ce qui a changé : les fichiers déjà connus sont comptés comme doublons, et ceux nettoyés par une ancienne version du nettoyage sont retraités.

**Premier lancement** : il faut un accès à huggingface.co, une fois. Sont téléchargés le tokenizer de `BAAI/bge-m3` (environ 17 Mo) et le modèle `intfloat/multilingual-e5-small` (environ 470 Mo), aux révisions figées dans `configs/default.yaml`. Ensuite, le cache local suffit. Sur un ordinateur portable sans GPU, l'indexation du corpus prend environ 2 minutes.

**Expériences** : `configs/experiences/` contient des configurations complètes qui ne diffèrent de la configuration par défaut que par les paramètres étudiés. Chaque configuration a ses propres passages et son propre index dans `store/`.

## Démo web

```bash
rag serve --config configs/default.yaml            # puis ouvrir http://localhost:8000
```

Une page pour poser une question et lire la réponse avec ses sources, et une API JSON (`POST /api/ask` avec `{"question": "…"}`). Une génération à la fois, et des questions limitées par adresse (D29).

**En ligne, avec Docker** : à chaque push sur `main`, GitHub Actions lance les tests, puis publie l'image `ghcr.io/oliviawhassom/rag-doc-assistant:latest` (corpus, index et embeddings inclus, D30). `docker-compose.yml` la déploie ; le LLM (3,4 Go) est téléchargé au premier démarrage dans un volume. Il faut au moins 8 Go de mémoire libre ; avec 4 cœurs sans GPU, une réponse prend 20 à 30 s. Pour construire l'image soi-même : `docker build -t rag-doc-assistant .`

## Mesure des LLM

Le LLM tourne en local avec [Ollama](https://ollama.com). Les mesures qui ont conduit au choix de qwen3.5:4b (D19 à D22) se refont ainsi :

```bash
ollama pull gemma3:4b
ollama pull qwen3.5:4b
ollama pull granite4.2:3b
python scripts/mesurer_llm.py --modeles gemma3:4b qwen3.5:4b granite4.2:3b   # série 1
python scripts/mesurer_llm.py --plan configs/mesures/serie-2a.yaml          # série 2a (D19)
python scripts/mesurer_llm.py --plan configs/mesures/serie-2b.yaml          # série 2b (D21)
```

Le rapport (alertes, latences, premier mot, débit, langue phrase par phrase, éléments manquants, abstentions, citations, réponses complètes) est écrit dans `rapports/mesure-llm/`.

## Évaluation

```bash
rag eval --dataset data/jeux/test-v1.jsonl --config configs/default.yaml   # environ 15 min
rag eval --rapport rapports/eval/<date>-test-v1                              # après notation
```

`rag eval` pose les 50 questions du jeu de test gelé (D25) et écrit, dans `rapports/eval/<date>-<jeu>/`, le rapport de la section 7 : Recall@5, MRR, abstention, latence, intervalles à 95 % et courbe des seuils. Il écrit aussi `notation.csv`, à remplir (oui ou non) pour l'exactitude, la fidélité et la précision des citations, à la main ou par un juge IA vérifié sur un échantillon (`scripts/preparer_verification.py`, D27). `rag eval --rapport` recalcule ensuite le rapport sans relancer le LLM (D26, `docs/05-evaluation.md`).

## Qualité de la recherche

Recall@k et MRR de la recherche seule, sans LLM, sur un jeu de questions (D20) :

```bash
python scripts/mesurer_rappel.py --jeu data/jeux/calibration-v1.jsonl --k 3 5
```

Le rapport (ensemble, par langue, par type, score du premier passage, questions manquées avec les passages retrouvés) est écrit dans `rapports/rappel/`. Le jeu de test, gelé, n'est mesuré qu'avec `--jeu-de-test`.

## Vérifications

```bash
python -m pytest       # tests + couverture (sans les tests « slow »)
python -m pytest -m slow   # tests avec les vrais modèles (e5, et le LLM si Ollama est lancé)
ruff check .
ruff format --check .
mypy
```

## Structure

```
configs/default.yaml        tous les réglages (ENF15)
data/README.md              sources et licences du corpus
data/jeux/                  jeux de questions versionnés (calibration, puis test)
scripts/download_corpus.py  téléchargement reproductible du corpus
scripts/mesurer_llm.py      mesure des LLM candidats (D13, D19)
scripts/mesurer_rappel.py   Recall@k et MRR de la recherche (D20)
scripts/preparer_verification.py  vérification humaine d'un juge IA (D27)
scripts/demarrer_serveur.sh  démarrage de la démo dans Docker (D29)
scripts/rejouer_filtre.py   rejoue une évaluation avec le filtre des citations (D35)
Dockerfile, docker-compose.yml  image de la démo en ligne (D29)
.github/workflows/image.yml  tests et publication de l'image à chaque push (D30)
src/rag/
  config.py                 chargement et validation de la configuration
  models.py                 Document, Page, Passage
  cli.py                    commande « rag »
  journal.py                journal des requêtes, sans secrets (EF27, EF28)
  web.py, web_page.html     démo web : page, API, limites (D29)
  ingestion/                validation, extraction, nettoyage, stockage
  chunking/                 sections, découpage, tokenizer, stockage des passages
  index/                    encodeur, index FAISS, indexation, recherche
  generation/               prompts, client Ollama, langue, citations, abstention,
                            chaîne de réponse de « rag ask » (chaine.py)
  evaluation/               jeux de questions, Recall@k, MRR, « rag eval »,
                            notation et juge vérifié (juge.py)
prompts/                    prompts versionnés (p1, …)
rapports/                   mesures et rapports produits par les scripts
tests/                      un test par critère d'acceptation
docs/                       explications des choix, module par module
```

## Licence

Code sous licence MIT. Le corpus a sa propre licence : voir [data/README.md](data/README.md).

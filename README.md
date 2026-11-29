# Assistant RAG pour documentation technique

Répond en langage naturel à des questions sur un corpus de documentation technique, cite le document et la page de chaque information, et s'abstient quand le corpus ne contient pas la réponse. La qualité est mesurée de façon reproductible.

> **État : V1 en construction, module par module.** Ingestion (EF01–EF05), découpage (EF06–EF07), embeddings, index et recherche (EF08, EF09, EF11) livrés ; génération en cours (4a : client LLM et mesure des modèles). Voir `docs/` : [ingestion](docs/01-ingestion.md), [découpage](docs/02-decoupage.md), [embeddings et index](docs/03-embeddings-index.md), [génération](docs/04-generation.md), et le [journal des décisions](docs/decisions.md).

| Module | Exigences | État |
|---|---|---|
| Ingestion : import, extraction par page, nettoyage, doublons | EF01–EF05 | ✅ |
| Découpage en passages : sections, taille fixe ou par titres | EF06, EF07 | ✅ |
| Embeddings, index FAISS et recherche | EF08, EF09, EF11 | ✅ |
| Génération, citations, abstention | EF15–EF18, EF20, EF21 | ✅ (qwen3.5:4b, D22 ; chaîne `rag ask`, D23) |
| Évaluation | EF22, EF23, EF26 | `rag eval` livré (D26) ; jeu de test gelé (D25) |
| Journalisation | EF27, EF28 | journal des requêtes livré (D23) ; complété au module 6 |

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

`rag eval` pose les 50 questions du jeu de test gelé (D25) et écrit, dans `rapports/eval/<date>-<jeu>/`, le rapport de la section 7 : Recall@5, MRR, abstention, latence, intervalles à 95 % et courbe des seuils. Il écrit aussi `notation.csv`, à remplir dans Excel (oui ou non) pour l'exactitude, la fidélité et la précision des citations. `rag eval --rapport` recalcule ensuite le rapport sans relancer le LLM (D26, `docs/05-evaluation.md`).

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
src/rag/
  config.py                 chargement et validation de la configuration
  models.py                 Document, Page, Passage
  cli.py                    commande « rag »
  journal.py                journal des requêtes, sans secrets (EF27, EF28)
  ingestion/                validation, extraction, nettoyage, stockage
  chunking/                 sections, découpage, tokenizer, stockage des passages
  index/                    encodeur, index FAISS, indexation, recherche
  generation/               prompts, client Ollama, langue, citations, abstention,
                            chaîne de réponse de « rag ask » (chaine.py)
  evaluation/               jeux de questions, Recall@k, MRR
prompts/                    prompts versionnés (p1, …)
rapports/                   mesures et rapports produits par les scripts
tests/                      un test par critère d'acceptation
docs/                       explications des choix, module par module
```

## Licence

Code sous licence MIT. Le corpus a sa propre licence : voir [data/README.md](data/README.md).

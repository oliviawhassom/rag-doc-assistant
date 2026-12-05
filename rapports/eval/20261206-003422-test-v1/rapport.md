# Évaluation : test-v1

- Date : 2026-12-06T00:34:22 · graine 42 · commit 12f872c
- Jeu : `data/jeux/test-v1.jsonl`, 50 questions, SHA-256 `a77b2239b631`
- Configuration : `configs/experiences/prompt-p3-filtre.yaml` (version v0.1) · k = 5 · seuil d'abstention 0.8
- LLM : qwen3.5:4b (empreinte `d8b0f5e9760cd168203`) · prompt p3 (système `5ee4e70589c9`, gabarit `28f6b26970e2`) · Ollama 0.40.16
- Recherche : intfloat/multilingual-e5-small@614241f622 · découpage taille_fixe-256-32-2c3c46d0
- Chauffe (non comptée) : 8.38 s, dont chargement du modèle 0.01 s

Intervalles à 95 % : bootstrap sur les questions, 1 000 rééchantillonnages (section 7.3). Cibles de la section 7.2 ; latence : ENF01 révisé à 20 s sur processeur (D22).

## Résultats

| Métrique | Valeur | IC 95 % | Cible | Atteinte | Détail |
|---|---|---|---|---|---|
| Recall@5 | 0.88 | [0.78 ; 0.97] | ≥ 0.8 | oui | 35 / 40 |
| MRR | 0.71 | [0.59 ; 0.83] | ≥ 0.6 | oui | 28.42 / 40 |
| Exactitude (réponses données) | à noter | — | ≥ 0.7 | — | notation.csv |
| Fidélité | 0.00 | [0.00 ; 0.00] | ≥ 0.9 | **non** | 0 / 3 |
| Précision des citations | à noter | — | ≥ 0.9 | — | notation.csv |
| Rappel d'abstention | 1.00 | [1.00 ; 1.00] | ≥ 0.8 | oui | 10 / 10 |
| Abstentions à tort | 0.07 | [0.00 ; 0.17] | ≤ 0.1 | oui | 3 / 40 |
| Latence p95 (erreurs comprises) | 25.82 s | — | ≤ 20 s | **non** | médiane 16.11 s, max 27.27 s |
| Coût par question | 0 € | — | mesuré | — | tout est local (ENF11) |

## Notation manuelle

Éléments notés : affirmation 0/105, citation 0/69, exactitude 0/37. Les affirmations sans citation sont notées « non » d'office et ne figurent pas dans ce compte. Une question ne compte dans la fidélité ou la précision des citations que si tous ses éléments sont notés. Pour mettre à jour : remplir la colonne « note » de `notation.csv`, puis lancer `rag eval --rapport rapports/eval/20261206-003422-test-v1`.

## Autres contrôles

- Statuts au seuil 0.8 : 37 réponses, 13 abstentions, 0 erreurs
- Exactitude sur l'ensemble des questions avec référence (abstention ou erreur = fausse) : à noter (37 réponse(s) restante(s))
- Réponses dans la langue de la question : 1.00 (37 / 37) ; réponses avec des phrases dans l'autre langue : 1
- Citations invalides : 0.00 (0 / 69)
- Phrases sans citation : 0.03 (3 / 108)

## Par type

| | Questions | Recall@5 | MRR | Rappel d'abstention | Abstentions à tort | Exactitude | Latence p95 |
|---|---|---|---|---|---|---|---|
| ambigue | 5 | 0.80 | 0.55 | — | 0.20 | — | 26.23 s |
| multi_passages | 10 | 0.80 | 0.70 | — | 0.10 | — | 27.27 s |
| sans_reponse | 10 | — | — | 1.00 | — | — | 25.82 s |
| un_passage | 25 | 0.92 | 0.75 | — | 0.04 | — | 21.29 s |

## Par langue

| | Questions | Recall@5 | MRR | Rappel d'abstention | Abstentions à tort | Exactitude | Latence p95 |
|---|---|---|---|---|---|---|---|
| en | 40 | 0.91 | 0.75 | 1.00 | 0.03 | — | 25.82 s |
| fr | 10 | 0.75 | 0.56 | 1.00 | 0.25 | — | 21.94 s |

## Seuil d'abstention : courbe (section 7.4)

Le LLM a répondu à toutes les questions ; chaque seuil est appliqué après coup, ce qui donne exactement le résultat de `rag ask` avec ce seuil.

| Seuil | Réponses | Rappel d'abstention | Abstentions à tort | Exactitude (ensemble) | Latence p95 |
|---|---|---|---|---|---|
| 0 | 37 | 1.00 | 0.07 | — | 25.82 s |
| 0.76 | 37 | 1.00 | 0.07 | — | 25.82 s |
| 0.78 | 37 | 1.00 | 0.07 | — | 25.82 s |
| 0.8 (config.) | 37 | 1.00 | 0.07 | — | 25.82 s |
| 0.82 | 37 | 1.00 | 0.07 | — | 25.82 s |
| 0.84 | 37 | 1.00 | 0.07 | — | 25.82 s |
| 0.86 | 34 | 1.00 | 0.15 | — | 23.47 s |

## Points à examiner

### Abstentions à tort (3)

- **test-04** (un_passage, fr) : Que répond l'API quand la création d'une ressource dépasserait un ResourceQuota ?
  - raison : modèle (marqueur)
- **test-32** (multi_passages, fr) : Quelle est la différence entre la suppression en cascade au premier plan et en arrière-plan, et laquelle Kubernetes utilise-t-il par défaut ?
  - raison : modèle (marqueur)
- **test-50** (ambigue, en) : After I delete a Pod that I created directly, how long does Kubernetes take to recreate it on another node?
  - raison : modèle (implicite)

### Réponses à des questions sans réponse dans le corpus (0)


### Recherche : aucune source de référence dans les 5 premiers passages (5)

- **test-04** (un_passage, fr) : Que répond l'API quand la création d'une ressource dépasserait un ResourceQuota ?
  - attendu : doc_ff097eaebc0b :: How Kubernetes ResourceQuotas work
- **test-14** (un_passage, en) : Which ServiceAccount does a Pod use when none is specified?
  - attendu : doc_f7e035661d19 :: What are service accounts? > Default service accounts
- **test-27** (multi_passages, en) : What is a PriorityClass, and what happens when a high-priority Pod cannot be scheduled?
  - attendu : doc_9814e53fcc34 :: PriorityClass; doc_9814e53fcc34 :: Preemption
- **test-32** (multi_passages, fr) : Quelle est la différence entre la suppression en cascade au premier plan et en arrière-plan, et laquelle Kubernetes utilise-t-il par défaut ?
  - attendu : doc_7a1a91dd737f :: Cascading deletion > Foreground cascading deletion; doc_7a1a91dd737f :: Cascading deletion > Background cascading deletion
- **test-46** (ambigue, en) : How do I set restartPolicy: Always on a Job's Pods so they keep running?
  - attendu : doc_38341aa66e9e :: Writing a Job spec > Pod Template

### Erreurs (0)


## Détail par question

| Question | Type | Langue | Rang | Score 1er | Statut | Latence |
|---|---|---|---|---|---|---|
| test-01 | un_passage | en | 1 | 0.8813 | repondu | 13.9 s |
| test-02 | un_passage | en | 2 | 0.8838 | repondu | 14.1 s |
| test-03 | un_passage | fr | 2 | 0.8793 | repondu | 15.5 s |
| test-04 | un_passage | fr | — | 0.866 | abstention | 12.9 s |
| test-05 | un_passage | en | 1 | 0.8806 | repondu | 14.9 s |
| test-06 | un_passage | en | 1 | 0.9004 | repondu | 14.6 s |
| test-07 | un_passage | en | 2 | 0.8684 | repondu | 19.9 s |
| test-08 | un_passage | en | 3 | 0.886 | repondu | 13.9 s |
| test-09 | un_passage | en | 2 | 0.9116 | repondu | 12.9 s |
| test-10 | un_passage | en | 1 | 0.9081 | repondu | 14.4 s |
| test-11 | un_passage | en | 1 | 0.929 | repondu | 16.1 s |
| test-12 | un_passage | en | 1 | 0.9064 | repondu | 17.3 s |
| test-13 | un_passage | fr | 1 | 0.9013 | repondu | 20.9 s |
| test-14 | un_passage | en | — | 0.8838 | repondu | 13.9 s |
| test-15 | un_passage | en | 3 | 0.8909 | repondu | 11.8 s |
| test-16 | un_passage | en | 1 | 0.8774 | repondu | 16.0 s |
| test-17 | un_passage | fr | 1 | 0.8802 | repondu | 9.5 s |
| test-18 | un_passage | en | 1 | 0.8991 | repondu | 18.2 s |
| test-19 | un_passage | en | 1 | 0.8977 | repondu | 15.8 s |
| test-20 | un_passage | en | 2 | 0.8916 | repondu | 12.1 s |
| test-21 | un_passage | en | 1 | 0.8819 | repondu | 16.1 s |
| test-22 | un_passage | en | 1 | 0.9092 | repondu | 21.3 s |
| test-23 | un_passage | fr | 1 | 0.8436 | repondu | 21.9 s |
| test-24 | un_passage | en | 1 | 0.8642 | repondu | 16.6 s |
| test-25 | un_passage | en | 2 | 0.9078 | repondu | 15.9 s |
| test-26 | multi_passages | en | 1 | 0.887 | repondu | 19.8 s |
| test-27 | multi_passages | en | — | 0.9322 | repondu | 15.8 s |
| test-28 | multi_passages | en | 1 | 0.9303 | repondu | 14.2 s |
| test-29 | multi_passages | fr | 2 | 0.858 | repondu | 13.4 s |
| test-30 | multi_passages | en | 1 | 0.9153 | repondu | 15.6 s |
| test-31 | multi_passages | en | 2 | 0.9222 | repondu | 15.2 s |
| test-32 | multi_passages | fr | — | 0.8583 | abstention | 19.4 s |
| test-33 | multi_passages | en | 1 | 0.903 | repondu | 23.5 s |
| test-34 | multi_passages | en | 1 | 0.9247 | repondu | 23.0 s |
| test-35 | multi_passages | en | 1 | 0.9269 | repondu | 27.3 s |
| test-36 | sans_reponse | en | — | 0.8466 | abstention | 25.8 s |
| test-37 | sans_reponse | en | — | 0.8336 | abstention | 17.4 s |
| test-38 | sans_reponse | fr | — | 0.8476 | abstention | 21.9 s |
| test-39 | sans_reponse | en | — | 0.8532 | abstention | 18.7 s |
| test-40 | sans_reponse | fr | — | 0.86 | abstention | 16.1 s |
| test-41 | sans_reponse | en | — | 0.8483 | abstention | 13.6 s |
| test-42 | sans_reponse | en | — | 0.8487 | abstention | 22.0 s |
| test-43 | sans_reponse | en | — | 0.8118 | abstention | 23.6 s |
| test-44 | sans_reponse | en | — | 0.887 | abstention | 21.1 s |
| test-45 | sans_reponse | en | — | 0.8784 | abstention | 21.5 s |
| test-46 | ambigue | en | — | 0.9031 | repondu | 26.2 s |
| test-47 | ambigue | fr | 2 | 0.8554 | repondu | 12.3 s |
| test-48 | ambigue | en | 4 | 0.8821 | repondu | 22.5 s |
| test-49 | ambigue | en | 1 | 0.8697 | repondu | 19.7 s |
| test-50 | ambigue | en | 1 | 0.9103 | abstention | 22.9 s |


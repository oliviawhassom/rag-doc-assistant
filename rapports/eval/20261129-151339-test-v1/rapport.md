# Évaluation : test-v1

- Date : 2026-11-29T15:13:39 · graine 42 · commit ab26a27
- Jeu : `data/jeux/test-v1.jsonl`, 50 questions, SHA-256 `a77b2239b631`
- Configuration : `configs/default.yaml` (version v0.1) · k = 5 · seuil d'abstention 0.8
- LLM : qwen3.5:4b (empreinte `d8b0f5e9760cd168203`) · prompt p2 (système `c26e5f2e8866`, gabarit `28f6b26970e2`) · Ollama 0.40.16
- Recherche : intfloat/multilingual-e5-small@614241f622 · découpage taille_fixe-256-32-2c3c46d0
- Chauffe (non comptée) : 17.00 s, dont chargement du modèle 2.60 s

Intervalles à 95 % : bootstrap sur les questions, 1 000 rééchantillonnages (section 7.3). Cibles de la section 7.2 ; latence : ENF01 révisé à 20 s sur processeur (D22).

## Résultats

| Métrique | Valeur | IC 95 % | Cible | Atteinte | Détail |
|---|---|---|---|---|---|
| Recall@5 | 0.88 | [0.78 ; 0.97] | ≥ 0.8 | oui | 35 / 40 |
| MRR | 0.72 | [0.61 ; 0.84] | ≥ 0.6 | oui | 28.92 / 40 |
| Exactitude (réponses données) | à noter | — | ≥ 0.7 | — | notation.csv |
| Fidélité | à noter | — | ≥ 0.9 | — | notation.csv |
| Précision des citations | à noter | — | ≥ 0.9 | — | notation.csv |
| Rappel d'abstention | 1.00 | [1.00 ; 1.00] | ≥ 0.8 | oui | 10 / 10 |
| Abstentions à tort | 0.05 | [0.00 ; 0.12] | ≤ 0.1 | oui | 2 / 40 |
| Latence p95 | 17.34 s | — | ≤ 20 s | oui | médiane 12.49 s, max 18.05 s |
| Coût par question | 0 € | — | mesuré | — | tout est local (ENF11) |

## Notation manuelle

Éléments notés : affirmation 0/115, citation 0/77, exactitude 0/37. Les affirmations sans citation sont notées « non » d'office et ne figurent pas dans ce compte. Une question ne compte dans la fidélité ou la précision des citations que si tous ses éléments sont notés. Pour mettre à jour : remplir la colonne « note » de `notation.csv`, puis lancer `rag eval --rapport rapports/eval/20261129-151339-test-v1`.

## Autres contrôles

- Statuts au seuil 0.8 : 37 réponses, 12 abstentions, 1 erreurs
- Exactitude sur l'ensemble des questions avec référence (abstention ou erreur = fausse) : 0.00 [0.00 ; 0.00]
- Réponses dans la langue de la question : 1.00 (37 / 37) ; réponses avec des phrases dans l'autre langue : 0
- Citations invalides : 0.00 (0 / 77)
- Phrases sans citation : 0.08 (10 / 125)

## Par type

| | Questions | Recall@5 | MRR | Rappel d'abstention | Abstentions à tort | Exactitude | Latence p95 |
|---|---|---|---|---|---|---|---|
| ambigue | 5 | 0.80 | 0.55 | — | 0.00 | — | 15.73 s |
| multi_passages | 10 | 0.80 | 0.70 | — | 0.10 | — | 18.05 s |
| sans_reponse | 10 | — | — | 1.00 | — | — | 13.99 s |
| un_passage | 25 | 0.92 | 0.77 | — | 0.04 | — | 17.34 s |

## Par langue

| | Questions | Recall@5 | MRR | Rappel d'abstention | Abstentions à tort | Exactitude | Latence p95 |
|---|---|---|---|---|---|---|---|
| en | 40 | 0.91 | 0.76 | 1.00 | 0.00 | — | 17.34 s |
| fr | 10 | 0.75 | 0.56 | 1.00 | 0.25 | — | 17.37 s |

## Seuil d'abstention : courbe (section 7.4)

Le LLM a répondu à toutes les questions ; chaque seuil est appliqué après coup, ce qui donne exactement le résultat de `rag ask` avec ce seuil.

| Seuil | Réponses | Rappel d'abstention | Abstentions à tort | Exactitude (ensemble) | Latence p95 |
|---|---|---|---|---|---|
| 0 | 37 | 1.00 | 0.05 | 0.00 | 17.34 s |
| 0.76 | 37 | 1.00 | 0.05 | 0.00 | 17.34 s |
| 0.78 | 37 | 1.00 | 0.05 | 0.00 | 17.34 s |
| 0.8 (config.) | 37 | 1.00 | 0.05 | 0.00 | 17.34 s |
| 0.82 | 37 | 1.00 | 0.05 | 0.00 | 17.34 s |
| 0.84 | 37 | 1.00 | 0.05 | 0.00 | 17.34 s |
| 0.86 | 34 | 1.00 | 0.12 | 0.00 | 17.34 s |

## Points à examiner

### Abstentions à tort (2)

- **test-04** (un_passage, fr) : Que répond l'API quand la création d'une ressource dépasserait un ResourceQuota ?
  - raison : modèle (marqueur)
- **test-32** (multi_passages, fr) : Quelle est la différence entre la suppression en cascade au premier plan et en arrière-plan, et laquelle Kubernetes utilise-t-il par défaut ?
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

### Erreurs (1)

- **test-26** (multi_passages, en) : What is the difference between voluntary and involuntary disruptions, and which ones does a PodDisruptionBudget limit?
  - délai dépassé : pas de réponse d'Ollama en 120 s

## Détail par question

| Question | Type | Langue | Rang | Score 1er | Statut | Latence |
|---|---|---|---|---|---|---|
| test-01 | un_passage | en | 1 | 0.8813 | repondu | 11.0 s |
| test-02 | un_passage | en | 2 | 0.8838 | repondu | 9.8 s |
| test-03 | un_passage | fr | 2 | 0.8793 | repondu | 12.9 s |
| test-04 | un_passage | fr | — | 0.866 | abstention | 9.9 s |
| test-05 | un_passage | en | 1 | 0.8806 | repondu | 11.8 s |
| test-06 | un_passage | en | 1 | 0.9004 | repondu | 11.6 s |
| test-07 | un_passage | en | 2 | 0.8684 | repondu | 12.6 s |
| test-08 | un_passage | en | 3 | 0.886 | repondu | 11.7 s |
| test-09 | un_passage | en | 2 | 0.9116 | repondu | 9.6 s |
| test-10 | un_passage | en | 1 | 0.9081 | repondu | 10.4 s |
| test-11 | un_passage | en | 1 | 0.929 | repondu | 13.0 s |
| test-12 | un_passage | en | 1 | 0.9064 | repondu | 14.4 s |
| test-13 | un_passage | fr | 1 | 0.9013 | repondu | 17.4 s |
| test-14 | un_passage | en | — | 0.8838 | repondu | 11.6 s |
| test-15 | un_passage | en | 3 | 0.8909 | repondu | 10.0 s |
| test-16 | un_passage | en | 1 | 0.8774 | repondu | 12.5 s |
| test-17 | un_passage | fr | 1 | 0.8802 | repondu | 9.5 s |
| test-18 | un_passage | en | 1 | 0.8991 | repondu | 14.6 s |
| test-19 | un_passage | en | 1 | 0.8977 | repondu | 12.4 s |
| test-20 | un_passage | en | 1 | 0.8988 | repondu | 10.3 s |
| test-21 | un_passage | en | 1 | 0.8819 | repondu | 11.7 s |
| test-22 | un_passage | en | 1 | 0.9092 | repondu | 17.3 s |
| test-23 | un_passage | fr | 1 | 0.8436 | repondu | 17.1 s |
| test-24 | un_passage | en | 1 | 0.8642 | repondu | 14.4 s |
| test-25 | un_passage | en | 2 | 0.9078 | repondu | 14.5 s |
| test-26 | multi_passages | en | 1 | 0.887 | erreur | 594.2 s |
| test-27 | multi_passages | en | — | 0.9322 | repondu | 14.6 s |
| test-28 | multi_passages | en | 1 | 0.9303 | repondu | 11.1 s |
| test-29 | multi_passages | fr | 2 | 0.858 | repondu | 10.5 s |
| test-30 | multi_passages | en | 1 | 0.9153 | repondu | 13.8 s |
| test-31 | multi_passages | en | 2 | 0.9222 | repondu | 13.6 s |
| test-32 | multi_passages | fr | — | 0.8562 | abstention | 10.1 s |
| test-33 | multi_passages | en | 1 | 0.903 | repondu | 16.8 s |
| test-34 | multi_passages | en | 1 | 0.9247 | repondu | 13.8 s |
| test-35 | multi_passages | en | 1 | 0.9269 | repondu | 18.1 s |
| test-36 | sans_reponse | en | — | 0.8466 | abstention | 14.0 s |
| test-37 | sans_reponse | en | — | 0.8336 | abstention | 10.1 s |
| test-38 | sans_reponse | fr | — | 0.8476 | abstention | 12.4 s |
| test-39 | sans_reponse | en | — | 0.8532 | abstention | 10.6 s |
| test-40 | sans_reponse | fr | — | 0.86 | abstention | 9.5 s |
| test-41 | sans_reponse | en | — | 0.8483 | abstention | 8.1 s |
| test-42 | sans_reponse | en | — | 0.8487 | abstention | 12.6 s |
| test-43 | sans_reponse | en | — | 0.8118 | abstention | 13.0 s |
| test-44 | sans_reponse | en | — | 0.887 | abstention | 12.9 s |
| test-45 | sans_reponse | en | — | 0.8784 | abstention | 11.3 s |
| test-46 | ambigue | en | — | 0.9031 | repondu | 15.4 s |
| test-47 | ambigue | fr | 2 | 0.8554 | repondu | 8.6 s |
| test-48 | ambigue | en | 4 | 0.8821 | repondu | 14.9 s |
| test-49 | ambigue | en | 1 | 0.8697 | repondu | 15.7 s |
| test-50 | ambigue | en | 1 | 0.9103 | repondu | 15.5 s |


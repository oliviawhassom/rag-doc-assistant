# Évaluation : calibration-v1

- Date : 2026-12-06T00:14:37 · graine 42 · commit daa9297
- Jeu : `data/jeux/calibration-v1.jsonl`, 30 questions, SHA-256 `45106695ab0e`
- Configuration : `configs/experiences/prompt-p4.yaml` (version v0.1) · k = 5 · seuil d'abstention 0.8
- LLM : qwen3.5:4b (empreinte `d8b0f5e9760cd168203`) · prompt p4 (système `03e6d0a37730`, gabarit `28f6b26970e2`) · Ollama 0.40.16
- Recherche : intfloat/multilingual-e5-small@614241f622 · découpage taille_fixe-256-32-2c3c46d0
- Chauffe (non comptée) : 24.60 s, dont chargement du modèle 0.02 s

Intervalles à 95 % : bootstrap sur les questions, 1 000 rééchantillonnages (section 7.3). Cibles de la section 7.2 ; latence : ENF01 révisé à 20 s sur processeur (D22).

## Résultats

| Métrique | Valeur | IC 95 % | Cible | Atteinte | Détail |
|---|---|---|---|---|---|
| Recall@5 | 0.83 | [0.67 ; 0.96] | ≥ 0.8 | oui | 20 / 24 |
| MRR | 0.67 | [0.50 ; 0.82] | ≥ 0.6 | oui | 16.12 / 24 |
| Exactitude (réponses données) | à noter | — | ≥ 0.7 | — | notation.csv |
| Fidélité | à noter | — | ≥ 0.9 | — | notation.csv |
| Précision des citations | à noter | — | ≥ 0.9 | — | notation.csv |
| Rappel d'abstention | 1.00 | [1.00 ; 1.00] | ≥ 0.8 | oui | 6 / 6 |
| Abstentions à tort | 0.12 | [0.00 ; 0.25] | ≤ 0.1 | **non** | 3 / 24 |
| Latence p95 (erreurs comprises) | 19.52 s | — | ≤ 20 s | oui | médiane 15.22 s, max 21.57 s |
| Coût par question | 0 € | — | mesuré | — | tout est local (ENF11) |

## Notation manuelle

Éléments notés : affirmation 0/49, citation 0/36, exactitude 0/21. Les affirmations sans citation sont notées « non » d'office et ne figurent pas dans ce compte. Une question ne compte dans la fidélité ou la précision des citations que si tous ses éléments sont notés. Pour mettre à jour : remplir la colonne « note » de `notation.csv`, puis lancer `rag eval --rapport rapports/eval/20261206-001437-calibration-v1`.

## Autres contrôles

- Statuts au seuil 0.8 : 21 réponses, 9 abstentions, 0 erreurs
- Exactitude sur l'ensemble des questions avec référence (abstention ou erreur = fausse) : à noter (21 réponse(s) restante(s))
- Réponses dans la langue de la question : 1.00 (21 / 21) ; réponses avec des phrases dans l'autre langue : 0
- Citations invalides : 0.00 (0 / 36)
- Phrases sans citation : 0.11 (6 / 55)

## Par type

| | Questions | Recall@5 | MRR | Rappel d'abstention | Abstentions à tort | Exactitude | Latence p95 |
|---|---|---|---|---|---|---|---|
| ambigue | 3 | 0.33 | 0.07 | — | 1.00 | — | 16.65 s |
| multi_passages | 6 | 0.67 | 0.56 | — | 0.00 | — | 21.57 s |
| sans_reponse | 6 | — | — | 1.00 | — | — | 15.25 s |
| un_passage | 15 | 1.00 | 0.84 | — | 0.00 | — | 19.52 s |

## Par langue

| | Questions | Recall@5 | MRR | Rappel d'abstention | Abstentions à tort | Exactitude | Latence p95 |
|---|---|---|---|---|---|---|---|
| en | 24 | 0.84 | 0.68 | 1.00 | 0.11 | — | 19.52 s |
| fr | 6 | 0.80 | 0.64 | 1.00 | 0.20 | — | 18.96 s |

## Seuil d'abstention : courbe (section 7.4)

Le LLM a répondu à toutes les questions ; chaque seuil est appliqué après coup, ce qui donne exactement le résultat de `rag ask` avec ce seuil.

| Seuil | Réponses | Rappel d'abstention | Abstentions à tort | Exactitude (ensemble) | Latence p95 |
|---|---|---|---|---|---|
| 0 | 21 | 1.00 | 0.12 | — | 19.52 s |
| 0.76 | 21 | 1.00 | 0.12 | — | 19.52 s |
| 0.78 | 21 | 1.00 | 0.12 | — | 19.52 s |
| 0.8 (config.) | 21 | 1.00 | 0.12 | — | 19.52 s |
| 0.82 | 21 | 1.00 | 0.12 | — | 19.52 s |
| 0.84 | 21 | 1.00 | 0.12 | — | 19.52 s |
| 0.86 | 20 | 1.00 | 0.17 | — | 19.52 s |

## Points à examiner

### Abstentions à tort (3)

- **cal-28** (ambigue, en) : Since the kubelet needs Docker on every node, how should Docker be configured for it?
  - raison : modèle (marqueur)
- **cal-29** (ambigue, fr) : Comment le kubelet choisit-il le nœud sur lequel placer un nouveau Pod ?
  - raison : modèle (implicite)
- **cal-30** (ambigue, en) : How do I live-migrate a running Pod to another node without restarting it?
  - raison : modèle (marqueur)

### Réponses à des questions sans réponse dans le corpus (0)


### Recherche : aucune source de référence dans les 5 premiers passages (4)

- **cal-16** (multi_passages, en) : What does a CronJob create on its schedule, and how many finished Jobs does it keep by default?
  - attendu : doc_1c6d72a8c480 :: (introduction); doc_1c6d72a8c480 :: Writing a CronJob spec > Jobs history limits
- **cal-20** (multi_passages, fr) : Que se passe-t-il pour les Pods quand un nœud ne répond plus ?
  - attendu : doc_cc7d33ca0b88 :: Node heartbeats; doc_ca66753e66c2 :: Taint based Evictions
- **cal-28** (ambigue, en) : Since the kubelet needs Docker on every node, how should Docker be configured for it?
  - attendu : doc_afccba196224 :: (introduction)
- **cal-30** (ambigue, en) : How do I live-migrate a running Pod to another node without restarting it?
  - attendu : doc_718b844c12c5 :: Pod lifetime > Pods and fault recovery

### Erreurs (0)


## Détail par question

| Question | Type | Langue | Rang | Score 1er | Statut | Latence |
|---|---|---|---|---|---|---|
| cal-01 | un_passage | en | 1 | 0.8847 | repondu | 19.5 s |
| cal-02 | un_passage | en | 4 | 0.8743 | repondu | 15.3 s |
| cal-03 | un_passage | fr | 1 | 0.8652 | repondu | 19.0 s |
| cal-04 | un_passage | en | 1 | 0.9171 | repondu | 13.9 s |
| cal-05 | un_passage | en | 1 | 0.9283 | repondu | 15.1 s |
| cal-06 | un_passage | fr | 1 | 0.8589 | repondu | 11.5 s |
| cal-07 | un_passage | en | 1 | 0.8797 | repondu | 17.5 s |
| cal-08 | un_passage | en | 1 | 0.9159 | repondu | 15.2 s |
| cal-09 | un_passage | en | 1 | 0.8642 | repondu | 12.3 s |
| cal-10 | un_passage | en | 2 | 0.8619 | repondu | 16.4 s |
| cal-11 | un_passage | fr | 1 | 0.8961 | repondu | 14.5 s |
| cal-12 | un_passage | en | 1 | 0.912 | repondu | 13.8 s |
| cal-13 | un_passage | en | 3 | 0.8788 | repondu | 14.0 s |
| cal-14 | un_passage | en | 1 | 0.9125 | repondu | 16.3 s |
| cal-15 | un_passage | en | 2 | 0.8799 | repondu | 16.8 s |
| cal-16 | multi_passages | en | — | 0.8858 | repondu | 17.2 s |
| cal-17 | multi_passages | en | 1 | 0.9347 | repondu | 16.8 s |
| cal-18 | multi_passages | en | 3 | 0.9181 | repondu | 21.6 s |
| cal-19 | multi_passages | en | 1 | 0.8866 | repondu | 15.7 s |
| cal-20 | multi_passages | fr | — | 0.8659 | repondu | 17.3 s |
| cal-21 | multi_passages | en | 1 | 0.9233 | repondu | 16.4 s |
| cal-22 | sans_reponse | en | — | 0.8729 | abstention | 13.3 s |
| cal-23 | sans_reponse | en | — | 0.8718 | abstention | 12.4 s |
| cal-24 | sans_reponse | en | — | 0.875 | abstention | 11.3 s |
| cal-25 | sans_reponse | fr | — | 0.8665 | abstention | 15.2 s |
| cal-26 | sans_reponse | en | — | 0.8722 | abstention | 14.4 s |
| cal-27 | sans_reponse | en | — | 0.8528 | abstention | 11.3 s |
| cal-28 | ambigue | en | — | 0.8942 | abstention | 13.7 s |
| cal-29 | ambigue | fr | 5 | 0.8578 | abstention | 16.7 s |
| cal-30 | ambigue | en | — | 0.8902 | abstention | 12.7 s |


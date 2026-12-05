# Évaluation : calibration-v1

- Date : 2026-12-05T23:51:46 · graine 42 · commit e9aef10
- Jeu : `data/jeux/calibration-v1.jsonl`, 30 questions, SHA-256 `45106695ab0e`
- Configuration : `configs/experiences/prompt-p3-filtre.yaml` (version v0.1) · k = 5 · seuil d'abstention 0.8
- LLM : qwen3.5:4b (empreinte `d8b0f5e9760cd168203`) · prompt p3 (système `5ee4e70589c9`, gabarit `28f6b26970e2`) · Ollama 0.40.16
- Recherche : intfloat/multilingual-e5-small@614241f622 · découpage taille_fixe-256-32-2c3c46d0
- Chauffe (non comptée) : 21.38 s, dont chargement du modèle 0.01 s

Intervalles à 95 % : bootstrap sur les questions, 1 000 rééchantillonnages (section 7.3). Cibles de la section 7.2 ; latence : ENF01 révisé à 20 s sur processeur (D22).

## Résultats

| Métrique | Valeur | IC 95 % | Cible | Atteinte | Détail |
|---|---|---|---|---|---|
| Recall@5 | 0.83 | [0.67 ; 0.96] | ≥ 0.8 | oui | 20 / 24 |
| MRR | 0.67 | [0.50 ; 0.82] | ≥ 0.6 | oui | 16.12 / 24 |
| Exactitude (réponses données) | 0.91 | [0.77 ; 1.00] | ≥ 0.7 | oui | 20 / 22 |
| Fidélité | 0.93 | [0.83 ; 1.00] | ≥ 0.9 | oui | 51 / 55 |
| Précision des citations | 0.97 | [0.91 ; 1.00] | ≥ 0.9 | oui | 34 / 35 |
| Rappel d'abstention | 1.00 | [1.00 ; 1.00] | ≥ 0.8 | oui | 6 / 6 |
| Abstentions à tort | 0.08 | [0.00 ; 0.21] | ≤ 0.1 | oui | 2 / 24 |
| Latence p95 (erreurs comprises) | 21.54 s | — | ≤ 20 s | **non** | médiane 15.24 s, max 21.75 s |
| Coût par question | 0 € | — | mesuré | — | tout est local (ENF11) |

## Notation : juge IA vérifié par un humain (D27)

Exactitude, fidélité et précision des citations : notes proposées par **Claude (Anthropic, modèle claude-opus-5-5), dans la conversation du projet** le 2026-12-06, chacune avec une justification (colonne « commentaire » de `notation.csv`). Méthode : chaque réponse lue avec le texte complet des passages cités ; mêmes critères pour p2 et p3 (D33). Une phrase sans citation vaut « non » d'office.

Aucune vérification humaine n'est encore faite : ces trois chiffres sont ceux du juge seul.

### Avancement de la notation

Éléments notés : affirmation 53/53, citation 35/35, exactitude 22/22. Les affirmations sans citation sont notées « non » d'office et ne figurent pas dans ce compte. Une question ne compte dans la fidélité ou la précision des citations que si tous ses éléments sont notés. Pour mettre à jour : remplir la colonne « note » de `notation.csv`, puis lancer `rag eval --rapport rapports/eval/20261205-235146-calibration-v1-filtre`.

## Autres contrôles

- Statuts au seuil 0.8 : 22 réponses, 8 abstentions, 0 erreurs
- Exactitude sur l'ensemble des questions avec référence (abstention ou erreur = fausse) : 0.83 [0.67 ; 0.96]
- Réponses dans la langue de la question : 1.00 (22 / 22) ; réponses avec des phrases dans l'autre langue : 0
- Citations invalides : 0.00 (0 / 35)
- Phrases sans citation : 0.04 (2 / 55)

## Par type

| | Questions | Recall@5 | MRR | Rappel d'abstention | Abstentions à tort | Exactitude | Latence p95 |
|---|---|---|---|---|---|---|---|
| ambigue | 3 | 0.33 | 0.07 | — | 0.67 | 1.00 | 21.54 s |
| multi_passages | 6 | 0.67 | 0.56 | — | 0.00 | 0.83 | 20.14 s |
| sans_reponse | 6 | — | — | 1.00 | — | — | 14.96 s |
| un_passage | 15 | 1.00 | 0.84 | — | 0.00 | 0.93 | 21.75 s |

## Par langue

| | Questions | Recall@5 | MRR | Rappel d'abstention | Abstentions à tort | Exactitude | Latence p95 |
|---|---|---|---|---|---|---|---|
| en | 24 | 0.84 | 0.68 | 1.00 | 0.11 | 0.88 | 19.34 s |
| fr | 6 | 0.80 | 0.64 | 1.00 | 0.00 | 1.00 | 21.75 s |

## Seuil d'abstention : courbe (section 7.4)

Le LLM a répondu à toutes les questions ; chaque seuil est appliqué après coup, ce qui donne exactement le résultat de `rag ask` avec ce seuil.

| Seuil | Réponses | Rappel d'abstention | Abstentions à tort | Exactitude (ensemble) | Latence p95 |
|---|---|---|---|---|---|
| 0 | 22 | 1.00 | 0.08 | 0.83 | 21.54 s |
| 0.76 | 22 | 1.00 | 0.08 | 0.83 | 21.54 s |
| 0.78 | 22 | 1.00 | 0.08 | 0.83 | 21.54 s |
| 0.8 (config.) | 22 | 1.00 | 0.08 | 0.83 | 21.54 s |
| 0.82 | 22 | 1.00 | 0.08 | 0.83 | 21.54 s |
| 0.84 | 22 | 1.00 | 0.08 | 0.83 | 21.54 s |
| 0.86 | 20 | 1.00 | 0.17 | 0.75 | 20.14 s |

## Points à examiner

### Abstentions à tort (2)

- **cal-28** (ambigue, en) : Since the kubelet needs Docker on every node, how should Docker be configured for it?
  - raison : modèle (marqueur)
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
| cal-01 | un_passage | en | 1 | 0.8847 | repondu | 19.3 s |
| cal-02 | un_passage | en | 4 | 0.8743 | repondu | 15.1 s |
| cal-03 | un_passage | fr | 1 | 0.8652 | repondu | 21.8 s |
| cal-04 | un_passage | en | 1 | 0.9171 | repondu | 14.0 s |
| cal-05 | un_passage | en | 1 | 0.9283 | repondu | 18.7 s |
| cal-06 | un_passage | fr | 1 | 0.8589 | repondu | 11.7 s |
| cal-07 | un_passage | en | 1 | 0.8797 | repondu | 17.7 s |
| cal-08 | un_passage | en | 1 | 0.9159 | repondu | 15.8 s |
| cal-09 | un_passage | en | 1 | 0.8642 | repondu | 12.4 s |
| cal-10 | un_passage | en | 2 | 0.8619 | repondu | 16.6 s |
| cal-11 | un_passage | fr | 1 | 0.8961 | repondu | 13.2 s |
| cal-12 | un_passage | en | 1 | 0.912 | repondu | 15.4 s |
| cal-13 | un_passage | en | 3 | 0.8788 | repondu | 13.7 s |
| cal-14 | un_passage | en | 1 | 0.9125 | repondu | 14.8 s |
| cal-15 | un_passage | en | 2 | 0.8799 | repondu | 16.0 s |
| cal-16 | multi_passages | en | — | 0.8858 | repondu | 17.1 s |
| cal-17 | multi_passages | en | 1 | 0.9347 | repondu | 15.7 s |
| cal-18 | multi_passages | en | 3 | 0.9181 | repondu | 20.1 s |
| cal-19 | multi_passages | en | 1 | 0.8866 | repondu | 15.4 s |
| cal-20 | multi_passages | fr | — | 0.8659 | repondu | 18.1 s |
| cal-21 | multi_passages | en | 1 | 0.9233 | repondu | 18.3 s |
| cal-22 | sans_reponse | en | — | 0.8729 | abstention | 13.3 s |
| cal-23 | sans_reponse | en | — | 0.8718 | abstention | 12.6 s |
| cal-24 | sans_reponse | en | — | 0.875 | abstention | 11.7 s |
| cal-25 | sans_reponse | fr | — | 0.8665 | abstention | 15.0 s |
| cal-26 | sans_reponse | en | — | 0.8722 | abstention | 14.3 s |
| cal-27 | sans_reponse | en | — | 0.8528 | abstention | 11.6 s |
| cal-28 | ambigue | en | — | 0.8942 | abstention | 14.2 s |
| cal-29 | ambigue | fr | 5 | 0.8578 | repondu | 21.5 s |
| cal-30 | ambigue | en | — | 0.8902 | abstention | 12.9 s |


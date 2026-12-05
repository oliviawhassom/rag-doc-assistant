# Évaluation : retours-v1

- Date : 2026-12-06T00:24:21 · graine 42 · commit daa9297
- Jeu : `data/jeux/retours-v1.jsonl`, 2 questions, SHA-256 `e49d5f369838`
- Configuration : `configs/experiences/prompt-p4.yaml` (version v0.1) · k = 5 · seuil d'abstention 0.8
- LLM : qwen3.5:4b (empreinte `d8b0f5e9760cd168203`) · prompt p4 (système `03e6d0a37730`, gabarit `28f6b26970e2`) · Ollama 0.40.16
- Recherche : intfloat/multilingual-e5-small@614241f622 · découpage taille_fixe-256-32-2c3c46d0
- Chauffe (non comptée) : 9.35 s, dont chargement du modèle 0.01 s

Intervalles à 95 % : bootstrap sur les questions, 1 000 rééchantillonnages (section 7.3). Cibles de la section 7.2 ; latence : ENF01 révisé à 20 s sur processeur (D22).

## Résultats

| Métrique | Valeur | IC 95 % | Cible | Atteinte | Détail |
|---|---|---|---|---|---|
| Recall@5 | 1.00 | [1.00 ; 1.00] | ≥ 0.8 | oui | 2 / 2 |
| MRR | 0.62 | [0.25 ; 1.00] | ≥ 0.6 | oui | 1.25 / 2 |
| Exactitude (réponses données) | à noter | — | ≥ 0.7 | — | notation.csv |
| Fidélité | à noter | — | ≥ 0.9 | — | notation.csv |
| Précision des citations | à noter | — | ≥ 0.9 | — | notation.csv |
| Rappel d'abstention | — | — | ≥ 0.8 | — | 0 / 0 |
| Abstentions à tort | 0.00 | [0.00 ; 0.00] | ≤ 0.1 | oui | 0 / 2 |
| Latence p95 (erreurs comprises) | 15.41 s | — | ≤ 20 s | oui | médiane 14.43 s, max 15.41 s |
| Coût par question | 0 € | — | mesuré | — | tout est local (ENF11) |

## Notation manuelle

Éléments notés : affirmation 0/7, citation 0/3, exactitude 0/2. Les affirmations sans citation sont notées « non » d'office et ne figurent pas dans ce compte. Une question ne compte dans la fidélité ou la précision des citations que si tous ses éléments sont notés. Pour mettre à jour : remplir la colonne « note » de `notation.csv`, puis lancer `rag eval --rapport rapports/eval/20261206-002421-retours-v1`.

## Autres contrôles

- Statuts au seuil 0.8 : 2 réponses, 0 abstentions, 0 erreurs
- Exactitude sur l'ensemble des questions avec référence (abstention ou erreur = fausse) : à noter (2 réponse(s) restante(s))
- Réponses dans la langue de la question : 1.00 (2 / 2) ; réponses avec des phrases dans l'autre langue : 0
- Citations invalides : 0.00 (0 / 3)
- Phrases sans citation : 0.00 (0 / 7)

## Par type

| | Questions | Recall@5 | MRR | Rappel d'abstention | Abstentions à tort | Exactitude | Latence p95 |
|---|---|---|---|---|---|---|---|
| un_passage | 2 | 1.00 | 0.62 | — | 0.00 | — | 15.41 s |

## Par langue

| | Questions | Recall@5 | MRR | Rappel d'abstention | Abstentions à tort | Exactitude | Latence p95 |
|---|---|---|---|---|---|---|---|
| en | 1 | 1.00 | 0.25 | — | 0.00 | — | 15.41 s |
| fr | 1 | 1.00 | 1.00 | — | 0.00 | — | 13.44 s |

## Seuil d'abstention : courbe (section 7.4)

Le LLM a répondu à toutes les questions ; chaque seuil est appliqué après coup, ce qui donne exactement le résultat de `rag ask` avec ce seuil.

| Seuil | Réponses | Rappel d'abstention | Abstentions à tort | Exactitude (ensemble) | Latence p95 |
|---|---|---|---|---|---|
| 0 | 2 | — | 0.00 | — | 15.41 s |
| 0.76 | 2 | — | 0.00 | — | 15.41 s |
| 0.78 | 2 | — | 0.00 | — | 15.41 s |
| 0.8 (config.) | 2 | — | 0.00 | — | 15.41 s |
| 0.82 | 2 | — | 0.00 | — | 15.41 s |
| 0.84 | 2 | — | 0.00 | — | 15.41 s |
| 0.86 | 2 | — | 0.00 | — | 15.41 s |

## Points à examiner

### Abstentions à tort (0)


### Réponses à des questions sans réponse dans le corpus (0)


### Recherche : aucune source de référence dans les 5 premiers passages (0)


### Erreurs (0)


## Détail par question

| Question | Type | Langue | Rang | Score 1er | Statut | Latence |
|---|---|---|---|---|---|---|
| retour-01 | un_passage | en | 4 | 0.8995 | repondu | 15.4 s |
| retour-02 | un_passage | fr | 1 | 0.8835 | repondu | 13.4 s |


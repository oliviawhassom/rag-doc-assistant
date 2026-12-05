# Recall@k : retours-v1

- Date : 2026-12-05T13:38:57
- Jeu : `data/jeux/retours-v1.jsonl` (SHA-256 `e49d5f369838`), 2 questions dont 0 sans réponse (hors moyennes)
- Index : intfloat/multilingual-e5-small 614241f622
- Découpage : taille_fixe-256-32-2c3c46d0
- Recall@k : part des questions dont une source de référence est dans les k premiers passages ; entre parenthèses, le nombre de questions trouvées. Cible : Recall@5 ≥ 0,80, MRR ≥ 0,60.

## Ensemble

| | Questions | Recall@5 | MRR@5 |
|---|---|---|---|
| Toutes | 2 | 0.50 (1) | 0.10 |

## Par langue

| | Questions | Recall@5 | MRR@5 |
|---|---|---|---|
| en | 1 | 1.00 (1) | 0.20 |
| fr | 1 | 0.00 (0) | 0.00 |

## Par type

| | Questions | Recall@5 | MRR@5 |
|---|---|---|---|
| un_passage | 2 | 0.50 (1) | 0.10 |

## Score du premier passage

Matière du seuil d'abstention (choisi sur la calibration, au module 4b). Un seuil ne sépare bien que si les deux plages se recouvrent peu.

| Questions | n | min | médiane | max |
|---|---|---|---|---|
| avec réponse | 2 | 0.8744 | 0.8869 | 0.8995 |

## Détail

| Question | Type | Langue | Rang | Score 1er | 1er passage |
|---|---|---|---|---|---|
| retour-01 | un_passage | en | 5 | 0.8995 | Infrastructure |
| retour-02 | un_passage | fr | — | 0.8744 | (introduction) |

## Questions manquées ou trouvées après le rang 5

### retour-02 (non trouvée dans les 5 premiers)

> Qu'est-ce que Kubernetes et à quoi sert-il ?

Attendu : `doc_57da3db16f0e :: (introduction)` ; `doc_57da3db16f0e :: Why you need Kubernetes and what it can do`

Retrouvé :

1. `doc_00640b33ddd6` :: (introduction) (0.8744)
2. `doc_00ca113e3b15` :: Infrastructure (0.8726)
3. `doc_1ddb2aa884aa` :: Operators in Kubernetes (0.8714)
4. `doc_12051903c398` :: (introduction) (0.8683)
5. `doc_4a9ca9b6ebb4` :: Understanding Kubernetes objects (0.8665)


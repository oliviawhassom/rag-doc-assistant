# Recall@k : retours-v1

- Date : 2026-12-06T10:48:11
- Jeu : `data/jeux/retours-v1.jsonl` (SHA-256 `e49d5f369838`), 2 questions dont 0 sans réponse (hors moyennes)
- Index : intfloat/multilingual-e5-small 614241f622
- Découpage : taille_fixe-256-32-79945be1
- Recall@k : part des questions dont une source de référence est dans les k premiers passages ; entre parenthèses, le nombre de questions trouvées. Cible : Recall@5 ≥ 0,80, MRR ≥ 0,60.

## Ensemble

| | Questions | Recall@5 | MRR@5 |
|---|---|---|---|
| Toutes | 2 | 1.00 (2) | 0.62 |

## Par langue

| | Questions | Recall@5 | MRR@5 |
|---|---|---|---|
| en | 1 | 1.00 (1) | 0.25 |
| fr | 1 | 1.00 (1) | 1.00 |

## Par type

| | Questions | Recall@5 | MRR@5 |
|---|---|---|---|
| un_passage | 2 | 1.00 (2) | 0.62 |

## Score du premier passage

Matière du seuil d'abstention (choisi sur la calibration, au module 4b). Un seuil ne sépare bien que si les deux plages se recouvrent peu.

| Questions | n | min | médiane | max |
|---|---|---|---|---|
| avec réponse | 2 | 0.8848 | 0.8921 | 0.8995 |

## Détail

| Question | Type | Langue | Rang | Score 1er | 1er passage |
|---|---|---|---|---|---|
| retour-01 | un_passage | en | 4 | 0.8995 | Infrastructure |
| retour-02 | un_passage | fr | 1 | 0.8848 | (introduction) |

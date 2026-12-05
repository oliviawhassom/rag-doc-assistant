# Recall@k : calibration-v1

- Date : 2026-12-05T13:38:45
- Jeu : `data/jeux/calibration-v1.jsonl` (SHA-256 `45106695ab0e`), 30 questions dont 6 sans réponse (hors moyennes)
- Index : intfloat/multilingual-e5-small 614241f622
- Découpage : taille_fixe-256-32-2c3c46d0
- Recall@k : part des questions dont une source de référence est dans les k premiers passages ; entre parenthèses, le nombre de questions trouvées. Cible : Recall@5 ≥ 0,80, MRR ≥ 0,60.

## Ensemble

| | Questions | Recall@5 | MRR@5 |
|---|---|---|---|
| Toutes | 24 | 0.83 (20) | 0.67 |

## Par langue

| | Questions | Recall@5 | MRR@5 |
|---|---|---|---|
| en | 19 | 0.84 (16) | 0.68 |
| fr | 5 | 0.80 (4) | 0.64 |

## Par type

| | Questions | Recall@5 | MRR@5 |
|---|---|---|---|
| un_passage | 15 | 1.00 (15) | 0.84 |
| multi_passages | 6 | 0.67 (4) | 0.56 |
| ambigue | 3 | 0.33 (1) | 0.07 |

Couverture complète (toutes les sources d'une question multi_passages retrouvées) : @5 = 0.33

## Score du premier passage

Matière du seuil d'abstention (choisi sur la calibration, au module 4b). Un seuil ne sépare bien que si les deux plages se recouvrent peu.

| Questions | n | min | médiane | max |
|---|---|---|---|---|
| avec réponse | 24 | 0.8578 | 0.8866 | 0.9347 |
| sans réponse | 6 | 0.8528 | 0.872 | 0.875 |

## Détail

| Question | Type | Langue | Rang | Score 1er | 1er passage |
|---|---|---|---|---|---|
| cal-01 | un_passage | en | 1 | 0.8847 | Writing a CronJob spec > Concurrency policy |
| cal-02 | un_passage | en | 4 | 0.8743 | Job termination and cleanup |
| cal-03 | un_passage | fr | 1 | 0.8652 | Cleanup for finished Jobs |
| cal-04 | un_passage | en | 1 | 0.9171 | Writing a Deployment Spec > Strategy > Rolling Update Deployment > Max Surge |
| cal-05 | un_passage | en | 1 | 0.9283 | Quality of Service classes > Guaranteed > Criteria |
| cal-06 | un_passage | fr | 1 | 0.8589 | Quality of Service classes > Guaranteed |
| cal-07 | un_passage | en | 1 | 0.8797 | Types of probe > Liveness probe |
| cal-08 | un_passage | en | 1 | 0.9159 | Initial namespaces |
| cal-09 | un_passage | en | 1 | 0.8642 | Syntax and character set |
| cal-10 | un_passage | en | 2 | 0.8619 | Taint Nodes by Condition |
| cal-11 | un_passage | fr | 1 | 0.8961 | Lifecycle of a volume and claim > Reclaiming > Retain |
| cal-12 | un_passage | en | 1 | 0.912 | Types of volumes > emptyDir |
| cal-13 | un_passage | en | 3 | 0.8788 | ConfigMap object |
| cal-14 | un_passage | en | 1 | 0.9125 | Updating images > Image pull policy > Default image pull policy |
| cal-15 | un_passage | en | 2 | 0.8799 | Data Plane Isolation > Network isolation |
| cal-16 | multi_passages | en | — | 0.8831 | CronJob limitations > Job creation |
| cal-17 | multi_passages | en | 1 | 0.9347 | Immutable ConfigMaps |
| cal-18 | multi_passages | en | 3 | 0.9181 | Requests and limits |
| cal-19 | multi_passages | en | 1 | 0.8886 | (introduction) |
| cal-20 | multi_passages | fr | — | 0.8659 | Alternatives > Bare Pods |
| cal-21 | multi_passages | en | 1 | 0.9233 | Lifecycle of a volume and claim > Reclaiming > Retain |
| cal-22 | sans_reponse | en | — | 0.8729 | Enabling bin packing using RequestedToCapacityRatio > Tuning the score function |
| cal-23 | sans_reponse | en | — | 0.8718 | Types of resource quota > Quota on object count > Specialized syntax |
| cal-24 | sans_reponse | en | — | 0.875 | (introduction) |
| cal-25 | sans_reponse | fr | — | 0.8665 | Using labels effectively |
| cal-26 | sans_reponse | en | — | 0.8722 | Set up a node to support user namespaces |
| cal-27 | sans_reponse | en | — | 0.8528 | Job termination and cleanup |
| cal-28 | ambigue | en | — | 0.8942 | Configurations for local ephemeral storage |
| cal-29 | ambigue | fr | 5 | 0.8578 | Non-Template Pod acquisitions |
| cal-30 | ambigue | en | — | 0.8902 | Pod lifetime |

## Questions manquées ou trouvées après le rang 5

### cal-16 (non trouvée dans les 5 premiers)

> What does a CronJob create on its schedule, and how many finished Jobs does it keep by default?

Attendu : `doc_1c6d72a8c480 :: (introduction)` ; `doc_1c6d72a8c480 :: Writing a CronJob spec > Jobs history limits`

Retrouvé :

1. `doc_1c6d72a8c480` :: CronJob limitations > Job creation (0.8831)
2. `doc_1c6d72a8c480` :: CronJob limitations > Job creation (0.8829)
3. `doc_1c6d72a8c480` :: CronJob limitations > Job creation (0.8826)
4. `doc_1c6d72a8c480` :: CronJob limitations > Job creation (0.8793)
5. `doc_38341aa66e9e` :: (introduction) (0.8739)

### cal-20 (non trouvée dans les 5 premiers)

> Que se passe-t-il pour les Pods quand un nœud ne répond plus ?

Attendu : `doc_cc7d33ca0b88 :: Node heartbeats` ; `doc_ca66753e66c2 :: Taint based Evictions`

Retrouvé :

1. `doc_38341aa66e9e` :: Alternatives > Bare Pods (0.8659)
2. `doc_38341aa66e9e` :: (introduction) (0.8531)
3. `doc_718b844c12c5` :: Termination of Pods > Forced Pod termination (0.8509)
4. `doc_718b844c12c5` :: (introduction) (0.847)
5. `doc_38341aa66e9e` :: Handling Pod and container failures (0.8461)

### cal-28 (non trouvée dans les 5 premiers)

> Since the kubelet needs Docker on every node, how should Docker be configured for it?

Attendu : `doc_afccba196224 :: (introduction)`

Retrouvé :

1. `doc_0aa59a4a33fb` :: Configurations for local ephemeral storage (0.8942)
2. `doc_b21439ef0511` :: Container runtime socket > Mitigations (0.894)
3. `doc_7f648da2a799` :: Node to Control Plane (0.8872)
4. `doc_4bdb32d8092f` :: Cluster-level logging architectures > Using a sidecar container with the logging agent > Streaming sidecar container (0.8872)
5. `doc_7f648da2a799` :: Node to Control Plane (0.8866)

### cal-30 (non trouvée dans les 5 premiers)

> How do I live-migrate a running Pod to another node without restarting it?

Attendu : `doc_718b844c12c5 :: Pod lifetime > Pods and fault recovery`

Retrouvé :

1. `doc_718b844c12c5` :: Pod lifetime (0.8902)
2. `doc_8d7b9847187b` :: Pre-scheduled Pods (0.8869)
3. `doc_9fe43833e202` :: Persistent Volumes > Node Affinity > Updates to node affinity (0.8862)
4. `doc_38341aa66e9e` :: Alternatives > Bare Pods (0.886)
5. `doc_718b844c12c5` :: Pod behavior during kubelet restarts > Detection of kubelet restarts (0.884)


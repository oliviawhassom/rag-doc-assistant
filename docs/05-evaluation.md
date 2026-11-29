# Module 5 : évaluation (début)

Le jeu de test v1 (50 questions, D25) est décrit dans [decisions.md](decisions.md#d25--jeu-de-test-v1) et dans `data/README.md`.

Ce premier morceau du module 5 mesure **la recherche seule**, sans appeler le LLM. Il répond à une question de la série 2 (D19, levier B) : que coûte k = 3 par rapport à k = 5 ? Il prépare aussi le seuil d'abstention du module 4b. Le jeu de test de 50 questions, le juge par API et l'évaluation des réponses viendront ensuite.

## Fichiers

| Fichier | Rôle |
|---|---|
| `src/rag/evaluation/jeu.py` | modèle `QuestionTest`, chargement strict d'un jeu JSONL |
| `src/rag/evaluation/rappel.py` | correspondance passage / source, Recall@k, MRR, rapport |
| `scripts/mesurer_rappel.py` | la commande : charge l'index, pose les questions, écrit le rapport |
| `data/jeux/calibration-v1.jsonl` | le jeu de calibration (30 questions) |
| `data/jeux/calibration-v1-relecture.md` | la fiche de relecture du jeu |
| `tests/test_evaluation.py` | les tests, avec une recherche factice et le vrai index FAISS |

## Format d'une question

Les champs sont ceux du modèle « Question de test » du cahier des charges (section 4.2), avec `langue` en plus (D2) :

```json
{"question_id": "cal-02", "question": "What is the default value of backoffLimit for a Job?",
 "type": "un_passage", "langue": "en", "reponse_reference": "6. …",
 "sources_reference": [{"document_id": "doc_…",
                        "titre_section": "Handling Pod and container failures > Pod backoff failure policy"}]}
```

- **Une source** désigne un document, plus soit un titre de section (chemin complet, D3), soit une page (pour un PDF sans titres). Les deux ensemble, ou aucun des deux, sont refusés.
- **Cohérence imposée au chargement** :
  - une question `sans_reponse` n'a ni réponse ni source ;
  - les autres types ont une réponse et au moins une source ;
  - une question `multi_passages` a au moins deux sources distinctes.
- **Chargement strict** : un champ inconnu, un type hors énumération ou un identifiant en double arrêtent le chargement, avec le numéro de ligne. Un jeu lu à moitié donnerait des chiffres faux sans que personne ne le voie.

## Correspondance d'un passage et d'une source

Un passage correspond à une source s'il vient du même document, et :

- pour une source par section : son titre de section est **égal** à la référence, ou en est une **sous-section** (il commence par « référence > »). La référence « Reclaiming » accepte « Reclaiming > Retain », mais pas « Reclaiming policy » ni la section parente ;
- pour une source par page : la page est comprise entre `page_debut` et `page_fin` du passage.

**Pourquoi accepter les sous-sections.** Une réponse tient souvent dans une section et ses sous-sections. Désigner la section parente évite de lister chaque sous-section.

**Avant toute mesure, le script vérifie que chaque source est couverte par au moins un passage du store.** Si une section a été renommée par une nouvelle version du nettoyage, mal recopiée ou exclue (« What's next »), la question ne pourrait jamais être retrouvée. Le Recall baisserait alors sans que la recherche y soit pour rien. Dans ce cas, le script s'arrête et liste les sources fautives.

## Métriques

| Métrique | Définition | Cible (section 7) |
|---|---|---|
| Recall@k | part des questions dont **au moins une** source est dans les k premiers passages | Recall@5 ≥ 0,80 |
| MRR@k | moyenne de 1/rang du premier passage pertinent, 0 s'il n'est pas dans les k premiers | ≥ 0,60 |
| Couverture complète@k | pour les questions `multi_passages` : part de celles dont **toutes** les sources sont dans les k premiers | — (ajout) |

- **Le Recall suit la définition du cahier des charges** : une source suffit. Il ne dit donc pas si la seconde moitié d'une réponse en deux parties a été retrouvée. La couverture complète le dit. C'est elle qui montre le mieux ce que coûte k = 3.
- **Les questions `sans_reponse` sont hors des moyennes**, puisqu'elles n'ont pas de source. Pour toutes les questions, on relève en revanche **le score du premier passage**. Le rapport en donne la plage pour les questions avec réponse et pour les questions sans réponse : c'est la matière du seuil d'abstention par score (module 4b). Un seuil ne sépare bien les deux groupes que si leurs plages se recouvrent peu.
- **Une seule recherche par question**, avec le plus grand k demandé. La recherche est exacte et déterministe (D9), donc les k plus petits en sont exactement les premiers rangs. Recall@3 et Recall@5 portent ainsi sur les mêmes classements.
- **Détail par langue et par type**, comme le demande D2.

## Sens des sources selon le type

- **`multi_passages`** : chaque source est une **partie** de la réponse.
- **Autres types** : les sources sont des **alternatives**. Le corpus dit parfois la même chose à deux endroits ; par exemple, le résultat d'une sonde liveness en échec figure dans `liveness-readiness-startup-probes.md` et dans `pod-lifecycle.md`. Une section qui répond mais n'est pas listée ferait compter à tort la question comme manquée. La relecture du jeu sert aussi à repérer ces cas.

**Limite connue.** Le format du cahier des charges ne permet pas d'écrire « partie 1, au choix A ou B ». Pour une question `multi_passages`, une partie qui se trouve aussi ailleurs est sous-comptée par la couverture complète. C'est le cas, par exemple, de la note « Ingress est figé », qui figure aussi dans `ingress-controllers.md`. Le Recall, lui, n'est pas touché.

## Le jeu de calibration v1

- **Taille et répartition** : 30 questions, réparties comme le jeu de test (section 7) : 15 `un_passage`, 6 `multi_passages`, 6 `sans_reponse`, 3 `ambigue`.
- **Langue** : 6 questions en français (20 %, D2). Certaines contiennent des termes anglais (PersistentVolumeClaim, QoS), d'autres non.
- **Moment d'écriture** : avant le jeu de test, qui n'est pas encore écrit. Le réglage ne peut donc pas s'y être adapté.
- **Pas de recoupement** avec les 8 questions de la mesure des LLM.

Méthode :

1. **Chaque réponse a été vérifiée dans le texte nettoyé du corpus** (nettoyage v4), section par section. La fiche de relecture montre l'extrait de chaque source.
2. **Questions sans réponse : l'absence a été vérifiée** par recherche dans tout le corpus. Plusieurs sont des **quasi-pièges** : Helm, Istio, kubeadm et etcd sont *mentionnés* dans le corpus, mais la question posée n'y trouve pas de réponse. Ce sont les cas où une recherche par score se trompe le plus volontiers.
3. **Questions `ambigue`** : elles reposent sur une **prémisse fausse**, que la réponse attendue doit corriger avec sa source (Docker obligatoire, le kubelet qui planifie, la migration à chaud d'un Pod). C'est une lecture du type « ambiguë » à confirmer : une question à plusieurs interprétations en serait une autre.

**Jeu de test gelé** : `scripts/mesurer_rappel.py` refuse un fichier dont le nom contient « test », sauf avec `--jeu-de-test`. Le jeu de test ne doit pas servir, par mégarde, à régler k ou le seuil.

## `rag eval` : l'évaluation complète (D26)

```bash
rag eval --dataset data/jeux/test-v1.jsonl --config configs/default.yaml   # ~15 min, Ollama lancé
rag eval --rapport rapports/eval/<date>-test-v1                              # après notation, sans LLM
```

### Fichiers

| Fichier | Rôle |
|---|---|
| `src/rag/evaluation/execution.py` | pose chaque question par la chaîne de `rag ask`, avec la règle du score appliquée après coup |
| `src/rag/evaluation/metriques.py` | métriques de la section 7.2, bootstrap, courbe des seuils, fiche `notation.csv` |
| `src/rag/evaluation/rapport_eval.py` | `rapport.md` et `notation.md` |
| `src/rag/evaluation/campagne.py` | fichiers produits, recalcul du rapport |
| `tests/test_eval.py` | chaque métrique sur un petit exemple calculé à la main (EF23), notation, bootstrap, exécution, commande |

### Ce que produit une évaluation

Le dossier `rapports/eval/<date>-<jeu>/` contient cinq fichiers :

| Fichier | Contenu |
|---|---|
| `resultats.json` | contexte et détail de chaque question ; c'est la source de tout le reste |
| `notation.csv` | les éléments à noter à la main ; il n'est jamais écrasé |
| `notation.md` | la fiche qui accompagne le CSV |
| `rapport.md` | le rapport |
| `metriques.json` | les chiffres du rapport |

Le contexte enregistré dans `resultats.json` comprend :
- la configuration complète ;
- l'empreinte du jeu, la graine et le commit ;
- le modèle et l'empreinte de ses poids ;
- la version d'Ollama ;
- la version et les empreintes du prompt ;
- les embeddings et le découpage.

### Choix de conception

- **La règle du score est appliquée après coup.** Le LLM répond à toutes les questions, et le score du meilleur passage est relevé. La règle s'applique avant tout appel au LLM, et la génération est déterministe. Le résultat au seuil de la configuration est donc exactement celui de `rag ask`. La courbe sur 8 seuils (section 7.4) s'obtient en plus sans relancer le LLM. Pour une question écartée par le score, la latence retenue est celle de la recherche seule.
- **Une question de chauffe** charge le modèle ; elle n'est pas comptée, et le temps de chargement est rapporté à part (D19).
- **Métriques calculées par le code** :
  - Recall@5 et MRR ;
  - rappel d'abstention, sur les questions `sans_reponse` ;
  - abstentions à tort, sur les questions qui ont une référence, pièges compris ;
  - latence médiane, p95 et maximale ;
  - coût : 0, tout est local ;
  - en plus : bonne langue, citations invalides, phrases sans citation, erreurs.
- **Métriques notées à la main** dans `notation.csv` :
  - **exactitude**, par question ;
  - **fidélité**, par affirmation : une phrase d'au moins 4 mots, hors code, comme pour le contrôle d'EF16 ;
  - **précision des citations**, par passage cité.

  Une affirmation sans citation est notée « non » d'office : elle n'est soutenue par aucun passage cité.

  **Une question ne compte que si tous ses éléments sont notés.** Une question à moitié notée pèserait sur le résultat selon l'ordre de notation. On peut donc noter en plusieurs fois, et le rapport dit combien d'éléments le sont.
- **Toutes les réponses du LLM sont à noter**, y compris celles qu'un seuil plus haut écarterait, et celles données à des questions sans réponse. Ces dernières comptent dans la fidélité : une réponse inventée a des affirmations non soutenues.
- **Latence, erreurs comprises** : une requête en erreur a fait attendre l'utilisateur.
- **Exactitude, deux chiffres.** La cible porte sur les **réponses données** (« part des réponses équivalentes à la référence »). Le rapport donne aussi l'exactitude **sur l'ensemble** des questions qui ont une référence, où une abstention ou une erreur compte comme fausse. Le premier chiffre ne doit pas masquer un système qui s'abstiendrait beaucoup.
- **Intervalles à 95 %** (section 7.3, prévus en V2, ajoutés dès maintenant) : bootstrap sur les questions, 1 000 rééchantillonnages, avec la graine de la configuration. Chaque métrique est un rapport Σ numérateurs / Σ dénominateurs, ce qui traite de la même façon une part de questions et une part d'affirmations.
- **CSV pour Excel en français** : UTF-8 avec BOM et point-virgule. La relecture accepte aussi un fichier réenregistré par Excel en Windows-1252, ou avec des virgules. Les notes peuvent s'écrire oui, non, o, n, 1 ou 0, en majuscules ou en minuscules.
- **Points à examiner** : le rapport liste les abstentions à tort, les réponses données à des questions sans réponse, les recherches sans source de référence dans les 5 premiers passages, et les erreurs.

**Ces notes manuelles serviront aussi à valider un juge automatique** en V2 : 50 réponses notées à la main, puis accord mesuré par le kappa de Cohen (section 7.3).

## Notation par un juge IA vérifié par un humain (D27)

Quand le dossier d'une évaluation contient `juge.json`, le rapport considère que les notes de `notation.csv` viennent d'un juge IA. Il ajoute une section « Notation : juge IA vérifié par un humain » : qui a noté, la méthode, puis l'accord avec l'humain.

**Préparer la vérification** (une fois `notation.csv` entièrement noté, justifications dans « commentaire ») :

```
python scripts/preparer_verification.py rapports/eval/<dossier> --juge "Nom du juge"
```

Le script tire 8 questions au hasard (graine de l'évaluation, option `--n`), et écrit `juge.json`, `verification.csv` et `verification.md`.

**Vérifier.** Lire `verification.md` ; dans `verification.csv`, colonne `accord`, écrire `oui` ou `non` pour chaque ligne. Puis `rag eval --rapport rapports/eval/<dossier>`.

**Calcul.** Pour chaque élément vérifié, le label humain est la note du juge en cas d'accord, son inverse sinon. Le rapport donne l'accord observé et le kappa de Cohen (`src/rag/evaluation/juge.py`). Le kappa n'est pas défini si toutes les notes sont identiques des deux côtés.

**Portée.** Avec 8 questions, l'accord est une indication. La section 7.3 demande 50 réponses notées à la main et κ ≥ 0,6 avant de se fier au juge seul. La vérification n'est pas à l'aveugle : l'accord peut être surestimé.

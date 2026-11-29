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

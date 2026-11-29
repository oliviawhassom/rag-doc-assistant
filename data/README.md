# Données : sources et licences

Le corpus n'est pas stocké dans ce dépôt. `scripts/download_corpus.py` le télécharge depuis sa source officielle, toujours au même commit, et écrit `data/corpus/kubernetes/manifest.jsonl` (URL d'origine et licence de chaque fichier). L'ingestion lit ce manifeste pour remplir les champs `source_url` et `licence` de chaque document.

| Corpus | Source | Version figée | Licence | Contenu retenu |
|---|---|---|---|---|
| Documentation Kubernetes | [github.com/kubernetes/website](https://github.com/kubernetes/website) | commit `8817d358864b` (branche `release-1.35`) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | `content/en/docs/concepts/` : 166 fichiers, ~259 000 mots après nettoyage, soit ~520 pages équivalentes. Anglais seul (décision D2) |

## Attribution (exigée par CC BY 4.0)

Contenu : documentation Kubernetes, © The Kubernetes Authors, licence CC BY 4.0. Le texte est modifié par le système (nettoyage des balises Hugo, découpage en passages) ; chaque réponse renvoie à l'URL du fichier d'origine.

## Notion de « page » et citations

Les fichiers sont en Markdown et n'ont pas de pages : un fichier est une page (`page` = 1). Comme certains fichiers sont longs, une citation désigne toujours le fichier **et la section** : `[en/concepts/workloads/pods/pod-qos.md, section]`. Le jeu de test suit le même format (décision D3, `docs/decisions.md`).

## Jeux de questions (`data/jeux/`)

Contrairement au corpus, les jeux de questions sont écrits pour ce projet et **versionnés** : un résultat d'évaluation n'a de sens qu'avec le jeu exact qui l'a produit (son empreinte SHA-256 figure dans chaque rapport). Format : section 4.2 du cahier des charges, plus le champ `langue` (D2) ; voir `docs/05-evaluation.md`.

| Fichier | Rôle | Questions |
|---|---|---|
| `calibration-v1.jsonl` | régler le système (k, seuil d'abstention…) ; écrit avant le jeu de test | 30 : 15 un_passage, 6 multi_passages, 6 sans_reponse, 3 ambigue ; 6 en français |
| `calibration-v1-relecture.md` | fiche de relecture : chaque question, sa réponse et l'extrait du corpus de chaque source | — |
| `test-v1.jsonl` | **mesure finale** (section 7) ; **gelé** le 29 novembre 2026 (SHA-256 `a77b2239b631`), ne sert jamais à régler le système (D25) | 50 : 25 un_passage, 10 multi_passages, 10 sans_reponse, 5 ambigue ; 10 en français |
| `test-v1-relecture.md` | fiche de relecture du jeu de test, avec le texte complet de chaque section de référence | — |

Une modification d'un jeu crée une nouvelle version (`-v2`) : on ne réécrit pas un jeu qui a déjà servi à une mesure.

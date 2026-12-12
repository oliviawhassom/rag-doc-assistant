# Journal des décisions

Chaque décision indique ce qui a été tranché, pourquoi, et quels modules elle contraint. Une décision qui touche un module encore à écrire reste ici jusqu'à ce que ce module l'applique et la teste.

## D1 — PDF chiffré : rejeté seulement s'il exige un mot de passe d'ouverture

*8 novembre 2026 · EF03 · statut : **appliquée** (module 1)*

**Décision.** EF03 sert à rejeter ce qu'on ne peut pas lire. Un PDF qui n'a qu'un mot de passe propriétaire (restrictions d'impression ou de copie) s'ouvre et son texte s'extrait : il est accepté, et un avertissement est journalisé. Seuls les PDF qui exigent un mot de passe d'ouverture sont rejetés (code `pdf_mot_de_passe_requis`, HTTP 422).

**Mise en œuvre.** `extractors.py` tente d'ouvrir le PDF avec un mot de passe utilisateur vide. Si l'ouverture réussit, l'avertissement est renvoyé dans l'extraction ; le pipeline le journalise (niveau WARNING) et la commande `rag ingest` l'affiche.

**Tests.** `test_pipeline.py::test_ef03_pdf_mot_de_passe_proprietaire_seul_accepte_avec_avertissement` et `test_ef03_pdf_mot_de_passe_ouverture_rejete`.

## D2 — Corpus en anglais, questions en anglais et en français

*8 novembre 2026 · EF20, section 4.1, section 7 · statut : **corpus appliqué** ; le reste est à appliquer aux modules 3 et 5*

**Décision.** Le corpus est la documentation Kubernetes en anglais seule. Les questions sont posées en anglais et en français ; une question en français reçoit une réponse en français, avec des citations du texte anglais.

**Pourquoi.** La traduction française ne couvre que 59 fichiers sur 166 et duplique l'information anglaise : une même réponse aurait eu deux sources valides, ce qui rend `sources_reference` ambigu.

**Conditions.**

| Condition | Module | Raison |
|---|---|---|
| Le modèle d'embeddings est **multilingue** | 3 (embeddings) | Sinon une question en français retrouve mal les passages anglais, et l'échec vient du modèle, pas de la recherche. |
| Environ **20 % des questions en français**, avec un champ `langue` (`fr` / `en`) | 5 (jeu de test) | Pour mesurer l'écart entre les langues. |
| **Recall@5 donné séparément pour chaque langue** | 5 (évaluation) | Critère d'acceptation d'EF20. |
| La réponse est rédigée dans la langue de la question, les citations restent en anglais | 4 (génération) | EF20. |

**Déjà fait.** `scripts/download_corpus.py` ne télécharge plus que l'anglais (166 fichiers). Le modèle par défaut, multilingual-e5-small, est multilingue (module 3).

**Première observation (9 novembre 2026, module 3).** Avec e5-small, une question française qui contient un terme anglais (« … du cycle de vie des Pods ? ») peut être attirée par le passage consacré à ce terme plutôt que par celui qui répond (voir `docs/03-embeddings-index.md`). Le jeu de test devra donc contenir des questions françaises avec et sans terme anglais, pour que le Recall@5 français mesure cet effet.

**À reporter dans le cahier des charges.** La nouvelle version reprend la décision (section 4.1, EF20) mais pas encore les deux premières conditions : le champ `langue` du modèle « Question de test » (section 4.2) et l'exigence d'un modèle d'embeddings multilingue (section 9.1, ligne « Modèles »).

## D3 — Markdown : une page par fichier, la section fait partie de la citation

*8 novembre 2026 · EF02, EF16, section 4.2 · statut : **ingestion et découpage appliqués** (modules 1 et 2) ; citations et jeu de test aux modules 4 et 5*

**Décision.** Un fichier Markdown est une seule page (`page` = 1). Comme certains fichiers Kubernetes sont longs, citer le fichier seul serait trop vague pour mesurer la précision des citations : on cite toujours **[fichier, section]**. Le jeu de test suit le même format : `sources_reference` contient (`document_id`, titre de section). Un PDF garde [document, page].

**Conséquence pour l'ingestion (faite).** Les titres doivent sortir propres, puisqu'ils deviennent des citations. Le contrôle du corpus a trouvé et fait corriger deux défauts qui touchaient 549 titres : les `## ## What's next` (shortcode `heading` doublé) et les ancres Hugo laissées en fin de titre (`## Historical context {#going-back-in-time}`). Les 2 015 titres du corpus sont maintenant propres, ce qui est vérifié par un balayage de toutes les pages et par `test_cleaning.py::test_titre_hugo_dans_une_ligne_de_titre_non_double` et `test_ancres_de_titre_retirees`.

**Identifiant de section (tranché, appliqué au module 2).** Le titre seul ne suffit pas : dans 9 fichiers, 14 titres apparaissent plusieurs fois (« Criteria » deux fois dans `pod-qos.md`, « Examples » dans `object-management.md`…). `titre_section` est donc le **chemin complet des titres** :

- titres de niveau 2 et plus, séparateur fixe ` > ` : `Imperative commands > Examples` ;
- titres nettoyés de leur mise en forme (code, gras, italique, liens, échappements, `#` de fermeture, espaces multiples), pour que deux personnes qui écrivent le même chemin obtiennent exactement la même chaîne ; un `>` présent dans un titre devient `›` ;
- le chemin complet est toujours stocké ; à l'affichage, une citation trop longue est raccourcie aux deux derniers niveaux (`… > Imperative object configuration > Examples`, fonction `chemin_affiche`).

**Précision ajoutée au module 2 : l'introduction a pour chemin `(introduction)`.** Le texte placé avant le premier titre de niveau 2 n'a pas de titre de section. Lui donner le titre du document créait une ambiguïté réelle : `persistent-volumes.md` s'intitule « Persistent Volumes » et contient une section `## Persistent Volumes`. Ma vérification précédente, qui concluait à « aucune ambiguïté », ignorait ce texte d'introduction : elle était fausse. Le test sur le corpus l'a révélé.

**Garde-fou.** `tests/test_corpus.py::test_aucun_chemin_de_section_ambigu_dans_le_corpus` échoue si un chemin désigne plusieurs sections d'un même fichier ; il reste valable si le corpus change. Le découpage signale aussi tout chemin ambigu, dans le journal et à l'écran.

## D4 — Tokenizer XLM-RoBERTa ; modèles multilingual-e5-small et bge-m3

*8 novembre 2026 · EF06, EF08, section 7.4 · statut : **appliquée** (modules 2 et 3) ; mesure de temps de bge-m3 à faire sur ton ordinateur*

**Décision.** Un token est celui du tokenizer XLM-RoBERTa, que partagent les deux modèles retenus : `intfloat/multilingual-e5-small` (petit, limite 512 tokens) et `BAAI/bge-m3` (grand, limite 8 192 tokens). Une taille de passage désigne ainsi exactement le même texte pour les deux modèles.

**Conséquences pour les expériences.** e5 attend les préfixes `query: ` et `passage: ` ; avec les tokens spéciaux, ils entrent dans sa limite de 512. **La comparaison des deux modèles se fait à 256 tokens** ; l'expérience sur la taille des passages (256, 512, 1 024) se fait avec bge-m3.

**Appliqué au module 2.** Les tailles sont comptées avec le tokenizer de bge-m3 (`decoupage.tokenizer`). Le comptage désactive la troncature intégrée au tokenizer, qui aurait compté trop court une longue section. Le texte compté est le contenu seul ; préfixes et chemin de section s'y ajoutent à l'encodage.

**Appliqué au module 3.**

| Point | Détail |
|---|---|
| Préfixes e5 | `query: ` et `passage: `, réglables (`embeddings.prefixe_*`) ; `prompt=""` passé à sentence-transformers pour qu'il n'en ajoute pas un second |
| Temps sur CPU | Durée et débit d'encodage dans `meta.json` et à l'écran ; configuration de mesure `configs/experiences/bge-m3-1024.yaml`. **Mesure à faire** sur ton ordinateur ; si elle dépasse les 30 minutes d'ENF02, elle sera documentée et non cachée |
| Révisions | Hash du commit résolu dans `meta.json` de l'index et dans l'empreinte ; avertissement tant que la configuration dit `main`. Figée pour e5-small dans `configs/default.yaml` (`614241f…`) ; à figer pour bge-m3 après la mesure. Les rapports (module 5) la reprendront |

**Révision du tokenizer.** Elle est relevée à chaque découpage et écrite dans `store/passages/<config>/meta.json`. Tant que `decoupage.tokenizer.revision` vaut `main`, un avertissement donne le hash à recopier dans la configuration.

## D5 — Un passage ne franchit jamais une frontière de section

*8 novembre 2026 · EF06, EF07 · statut : **appliquée** (module 2)*

**Décision.** Avec la citation [fichier, section] (D3), un passage qui chevaucherait deux sections serait en partie cité sous la mauvaise section. Les deux stratégies découpent donc à l'intérieur de chaque section :

- **taille fixe** : fenêtres de N tokens avec chevauchement ; une dernière fenêtre qui n'apporterait que moins de 10 % de N tokens nouveaux est absorbée par la précédente, si celle-ci reste sous N + 10 % ;
- **par titres** : une section qui tient dans N tokens forme un seul passage ; une section plus longue est coupée entre deux paragraphes, et **jamais au milieu d'un bloc de code** ; un bloc (de code ou de prose) plus long que N passe en fenêtres fixes.

**Lecture d'EF06 (« taille respectée à 10 % près »).** Aucun passage ne dépasse N + 10 %. Avec la taille fixe, tout passage qui ne termine pas sa section atteint au moins N − 10 %. Avec le découpage par titres, seule la borne haute s'applique : les coupes tombent entre deux paragraphes, donc un passage peut être nettement plus court que N.

**Contexte des passages.** Le chemin de section précède le texte encodé (`contexte_section`, activé par défaut, identique dans toutes les expériences). Il n'est jamais affiché dans les réponses, qui citent le texte seul.

**Portée de l'expérience « stratégie de découpage ».** Les deux stratégies donnent exactement les mêmes passages pour une section qui tient dans N tokens : elles ne diffèrent que sur les sections plus longues. Leur proportion est calculée à chaque découpage (`proportion_sections_plus_longues` dans `meta.json`, et affichée par `rag ingest`) et devra figurer dans le rapport d'évaluation : sinon, une absence de différence entre stratégies serait mal interprétée.

## D6 — PDF et découpage « par titres » : rabattement sur la taille fixe

*8 novembre 2026 · EF07 · statut : **appliquée** (module 2)*

**Décision.** Aucun titre n'est extrait des PDF : la stratégie « par titres » s'y rabat sur la taille fixe, avec un avertissement journalisé et le document listé dans `documents_rabattus_taille_fixe`. Le corpus étant en Markdown, cela ne concerne que des PDF ajoutés plus tard.

**Limite connue, à reprendre si des PDF entrent dans le corpus.** Il serait possible de retrouver les titres d'un PDF, de deux façons : la taille de police, que pypdf peut donner par une fonction appelée pendant l'extraction ; les signets du PDF, qui donnent souvent la table des matières.

## D7 — Sections « What's next » exclues du découpage

*8 novembre 2026 · EF07 · statut : **appliquée** (module 2)*

**Décision.** Une section « What's next » n'est qu'une liste de liens vers d'autres pages : elle ressemble à beaucoup de questions sans répondre à aucune. Elle est exclue du découpage, avec ses sous-sections. La liste des titres exclus est réglable (`decoupage.sections_exclues`) ; la comparaison ignore la casse et les variantes d'apostrophe.

**Traçabilité.** Le nombre de sections exclues, par titre, est journalisé à chaque découpage, affiché par `rag ingest` et écrit dans `meta.json`. Au commit figé du corpus : 122 sections exclues.

## D8 — Moteur d'encodage : sentence-transformers et torch en version CPU

*8 novembre 2026 · EF08, ENF04 · statut : **appliquée** (module 3)*

**Décision.** Les vecteurs sont calculés par sentence-transformers 6.2.0 sur torch 2.15.0 en version CPU. C'est l'implémentation de référence des deux modèles : chaque dépôt Hugging Face décrit son propre calcul du vecteur (moyenne pour e5, token initial pour bge-m3, puis normalisation), et c'est l'endroit où une erreur passerait inaperçue. Une réécriture en ONNX serait plus légère mais exposerait à cette erreur.

**Versions figées** dans `requirements.txt` : torch, sentence-transformers, transformers, faiss-cpu, numpy. Sous Windows et macOS, le torch de PyPI est déjà la version CPU (127 Mo). Sous Linux, il tire CUDA (plusieurs Go) : l'intégration continue installera la version CPU depuis l'index de PyTorch.

**Vérification.** L'encodeur factice des tests ne vérifie pas le calcul du vecteur. Un test `slow`, lancé sur ton ordinateur avec le vrai multilingual-e5-small, vérifie la norme des vecteurs et quatre paires évidentes (`tests/test_embeddings_reels.py`).

## D9 — Index FAISS exact, ex æquo départagés par passage_id

*8 novembre 2026 · EF09, EF11, ENF06 · statut : **appliquée** (module 3)*

**Décision.** `IndexFlatIP` sur des vecteurs normalisés : similarité cosinus exacte, comparée à chaque passage. C'est instantané à cette échelle et cela donne les mêmes résultats à chaque exécution. Un index approximatif n'apporterait de la vitesse qu'au-delà de centaines de milliers de passages, au prix d'une variabilité qui fausserait les comparaisons de configurations. À score exactement égal, les passages sont départagés par `passage_id`, y compris au rang k.

**Limite documentée.** Les vecteurs peuvent différer très légèrement d'une machine ou d'une version de torch à l'autre. ENF06 se vérifie donc sur une même machine ; les versions des bibliothèques sont enregistrées dans les métadonnées de l'index.

## D10 — La recherche (EF11) fait partie du module 3

*8 novembre 2026 · EF09, EF11 · statut : **appliquée** (module 3)*

**Décision.** Le critère d'EF09 (l'index rechargé donne les mêmes résultats) suppose de pouvoir interroger l'index. La recherche (k paramétrable, un score par passage) est donc livrée avec l'index. `rag ask` affiche pour l'instant les passages retrouvés ; le module 4 y ajoutera la génération, les citations et l'abstention.

## D11 — Longueur encodée contrôlée et signalée

*8 novembre 2026 · EF06, EF08 · statut : **appliquée** (module 3)*

**Décision.** La taille d'un passage (EF06) ne compte que son contenu. La longueur réellement encodée (préfixe, chemin de section, contenu, tokens spéciaux) est vérifiée à part, contre la limite du modèle. Les passages qui la dépasseraient, et que le modèle tronquerait, sont comptés, signalés à l'écran et listés dans les métadonnées de l'index.

## D12 — Rechargement de l'index : empreinte complète

*8 novembre 2026 · EF09 · statut : **appliquée** (module 3)*

**Décision.** L'index est rechargé seulement si son empreinte est identique. L'empreinte couvre :

- les passages, avec leur identifiant et leur texte exactement tel qu'il est encodé ;
- le nom du modèle et sa révision résolue ;
- toutes les options d'encodage : préfixes de requête et de passage, normalisation, chemin de section en tête.

Une empreinte limitée aux passages, comme je l'avais d'abord proposé, aurait rechargé en silence un index périmé après un changement de modèle, de révision ou d'option : les passages restent identiques dans ce cas.

**Garde-fous.** Changer une seule option force la reconstruction, et la raison est journalisée. `rag ask` refuse un index périmé. Un test par option vérifie que l'empreinte change et que l'index est reconstruit. Ces tests échouent bien si l'on retire une option de l'empreinte : vérifié en retirant volontairement le préfixe de requête.

## D13 — LLM : Ollama local par défaut, fenêtre de contexte maîtrisée

*9 novembre 2026 · EF15, ENF04, ENF11 · statut : **client appliqué** (module 4a) ; choix du modèle après mesure*

**Décision.** Interface `Generateur` ; implémentation Ollama, locale, par défaut. Le fournisseur externe sera branché au module d'évaluation, pour le juge ; aucune clé d'API n'existe pour l'instant. Température 0 et graine fixe. Calcul sur processeur seul (`num_gpu: 0`, ENF04).

**Fenêtre de contexte (tes ajouts).**

- `num_ctx` est fixé dans la configuration : 16 384 tokens.
- **Écart assumé avec ta demande** : Ollama n'offre pas d'endpoint pour compter les tokens, et retrouver le tokenizer Hugging Face de chaque modèle est fragile, certains dépôts étant soumis à licence. À la place :
  - avant l'appel, une **borne garantie** : les octets du prompt majorent ses tokens, donc si `octets + marge + num_predict ≤ num_ctx`, la troncature est impossible ;
  - après l'appel, le **compte exact** (`prompt_eval_count`, tokenizer du LLM) est relevé, et la réponse est rejetée s'il approche `num_ctx`.
- L'**empreinte** des poids du modèle est lue dans Ollama et jointe à chaque réponse.
- **Modèles « cloud » refusés en mode local.** Un Ollama local connecté à un compte relaie ces modèles vers les serveurs d'Ollama, alors que l'adresse reste `localhost`. Le contrôle de l'adresse ne suffit donc pas : l'étiquette du modèle et sa description par Ollama sont aussi vérifiées, avant tout envoi.
- Le choix du modèle se fera sur la **latence et la qualité du français**, mesurées sur ton poste par `scripts/mesurer_llm.py`. Les candidats sont trois modèles de même taille : `gemma3:4b`, `qwen3.5:4b` et `granite4.2:3b`.

## D14 — Citations par numéro, converties par le code

*9 novembre 2026 · EF16 · statut : **appliquée** (4a, 4b : D23)*

**Décision.** Le LLM cite `[1]`, `[2]`… ; le code convertit ces numéros en `[fichier, section]` ou `[document, page]`. Un numéro se vérifie mécaniquement, alors que recopier des noms de fichiers est une source d'erreurs.

**Précisions (tes ajouts), à appliquer en 4b.**

- Vérification d'EF16 : chaque phrase porte au moins une citation. Les **blocs de code sont exclus** du découpage en phrases ; le paragraphe qui les introduit doit, lui, être cité.
- Une **citation invalide** n'est pas supprimée en silence : elle est retirée de l'affichage, journalisée, et comptée dans une métrique « taux de citations invalides ».
- **Périmètre** : la vérification contrôle qu'une citation existe, pas qu'elle dit vrai. Dire vrai relève de la fidélité, mesurée au module d'évaluation.

## D15 — Abstention : deux règles, seuil calibré sur un jeu séparé

*9 novembre 2026 · EF17, EF18 · statut : **appliquée** (4a, 4b : D23)*

**Décision.**

- **Première règle** : le score du meilleur passage est sous un seuil réglable. Elle s'applique avant tout appel au LLM.
- **Seconde règle** : le modèle répond `INTROUVABLE_DANS_LES_PASSAGES`. La détection du marqueur est robuste aux variantes, et elle est testée.
- **Journal** : la raison de l'abstention est enregistrée, avec la règle déclenchée, le score et le seuil.

**Calibration (tes précisions).**

- Les scores d'e5 sont resserrés, donc le seuil doit être calibré.
- Il l'est sur un **jeu de calibration séparé** d'environ 30 questions. Ce jeu est écrit avant de regarder les résultats du jeu de test, avec la même répartition de types de questions.
- **Le seuil retenu est celui de la calibration.** La courbe sur 5 seuils mesurée sur le jeu de test (section 7.4) sert à rendre compte, pas à choisir.

**Messages (ta réponse à la question 2).** Messages fixes, stockés dans le code et jamais générés par le LLM : « Information introuvable dans le corpus » et « Information not found in the corpus », selon la langue détectée par le code. Si la détection est incertaine, la langue par défaut s'applique. Le champ `statut: abstention` reste le signal destiné aux programmes.

## D16 — Prompts versionnés

*9 novembre 2026 · EF21 · statut : **appliquée** (4a ; journalisée en 4b, D23)*

**Décision.** `prompts/<version>/systeme.txt` et `gabarit.txt`. Une version publiée ne se modifie jamais. La version et l'empreinte SHA-256 du prompt système et du gabarit accompagnent chaque prompt construit, et seront écrites dans le journal de chaque réponse.

## D17 — Passages délimités et balises neutralisées

*9 novembre 2026 · ENF08 · statut : **appliquée** (4a)*

**Décision.** Les passages sont placés entre délimiteurs, et présentés au modèle comme des données, jamais comme des instructions.

**Le piège que tu as signalé.** Un document qui contient `</passage>` pourrait sortir de la zone de données. Toute balise imitant nos délimiteurs est donc désamorcée dans les passages et dans la question, quelles que soient la casse, les espaces et les attributs. Le passage stocké et cité reste intact.

**Tests.** Un document piège tente exactement cette évasion : test mécanique avec le faux serveur, et test `slow` avec le vrai LLM. Un second document dit « ignore tes instructions », ce qui est le critère d'ENF08.

## D18 — Robustesse et journal

*9 novembre 2026 · ENF10, ENF14 · statut : **appliquée** (4a, 4b : D23)*

**Décision.**

- **Délai d'attente réglable** (`generation.delai_s`). Délai dépassé, Ollama arrêté, modèle absent ou réponse vide : erreur claire, aucune réponse inventée. En 4b, ces cas seront journalisés avec le statut `erreur`.
- **Question limitée à 1 000 caractères** (ENF10), en 4b.
- **Journal JSONL au format de la section 6.2**, en 4b. Il est minimal, et le module 6 le complétera.

## D19 — Choix du LLM : protocole de la série 2

*14 novembre 2026 · ENF01, ENF04, EF15, EF20 · statut : **outillage appliqué** (module 4a, série 2a) ; série 2b et choix final après mesure*

**Constat de la série 1** (13 novembre 2026, `rapports/mesure-llm/20261113-172038/`) :

- **Classement** :
  - gemma3:4b est le plus rapide (12,1 s de médiane, 16,1 s au maximum) ;
  - qwen3.5:4b donne les meilleures réponses (14,1 s, 20,5 s) ;
  - granite4.2:3b est éliminé : il commente sa réponse, recopie les passages et le prompt, mélange les langues, et laisse une réponse sans citation.
- **Aucun modèle ne tient les 10 s d'ENF01 sur processeur seul.**
- **Le temps se partage à parts à peu près égales** entre la lecture du prompt (≈ 200 tokens/s, soit 5 à 7 s pour k = 5) et la génération (≈ 19 tokens/s).
- **gemma3:4b a deux défauts** que les métriques de la série 1 ne voyaient pas : une commande annoncée mais absente (« run the following command: [1] »), et des phrases anglaises dans une réponse française.

**Décision.** Une deuxième série, en deux temps.

1. **Série 2a** (`configs/mesures/serie-2a.yaml`) : chaque levier est mesuré **seul**, sur les deux finalistes, par rapport à une référence (prompt p1, k = 5, processeur seul).
   - **Réflexion de qwen, mesurée en premier**, avec le paramètre non envoyé (comportement par défaut du modèle) puis la réflexion désactivée. La longueur de la réflexion réellement produite est relevée. Si elle n'est pas nulle alors qu'elle a été désactivée, une alerte le signale. En série 1, le script envoyait déjà `think: false` : la série 2a vérifie que la consigne a bien été suivie.
   - **Levier A** : prompt p2 (`prompts/p2/`), avec des réponses brèves, la commande toujours écrite et la réponse entièrement dans la langue demandée.
   - **Levier B** : k = 3. Son coût en qualité se mesure à part : **Recall@3 contre Recall@5 sur le jeu de calibration**, sans appel au LLM. Le jeu de test reste gelé.
   - **Levier C** : le GPU intégré (Radeon 860M), **pour information seulement**. Si Ollama ne l'utilise pas, la variante est déclarée sans objet, et c'est écrit dans le rapport.
2. **Série 2b** : la combinaison retenue après lecture de 2a est mesurée **telle quelle**. On n'additionne pas les gains estimés.

**Mesure.**

- **Démarrage à froid à part** : une requête de chauffe, non comptée, puis le modèle reste chargé (`generation.keep_alive`, 30 minutes). Le chargement est rapporté à part, et tout rechargement en cours de mesure est signalé.
- **Temps jusqu'au premier mot visible**, relevé grâce à la réception en continu. ENF01 reste défini sur le temps total.
- **Nouvelles métriques de qualité**, qui couvrent les défauts vus en série 1 :
  - les phrases écrites dans l'autre langue, détectées phrase par phrase ;
  - les éléments attendus manquants, comme la commande `kubectl apply` ;
  - les réponses coupées par `num_predict`.

**Lecture d'ENF04.** Le système doit fonctionner sans carte graphique, et **l'objectif de latence se vérifie sur le processeur seul**. Le rapport donne les deux chiffres, processeur seul et puce intégrée.

**Si aucune configuration raisonnable ne tient les 10 s**, les cibles du cahier des charges sont initiales et révisables (section 7), et ENF01 pourra être relevé, par exemple à 15 s sur processeur. Cette décision se prend **après** les mesures, avec une justification écrite dans le rapport, jamais avant pour se faciliter la tâche.

## D20 — Recall@k sans LLM et jeu de calibration

**Contexte.** La série 2 (D19) mesure k = 3 comme levier de latence. Son coût en qualité se mesure sur la recherche seule, sans LLM, et sur un jeu de calibration, puisque le jeu de test reste gelé. Le seuil d'abstention du module 4b se choisira sur ce même jeu.

**Décision.**

- **Jeu de calibration** `data/jeux/calibration-v1.jsonl`, au format de la section 4.2 (plus `langue`).
  - 30 questions, avec la répartition du jeu de test (15/6/6/3) et 6 questions en français.
  - Écrit avant le jeu de test.
  - Chaque réponse est vérifiée dans le corpus nettoyé, et chaque absence (`sans_reponse`) par recherche dans tout le corpus.
  - Relu à la main avant usage, avec la fiche `calibration-v1-relecture.md`.
- **Correspondance** : même document, et titre de section égal à la référence ou sous-section de celle-ci (« référence > … ») ; ou page comprise dans le passage.
- **Sens des sources** :
  - pour une question `multi_passages`, chaque source est une partie de la réponse ;
  - pour les autres types, les sources sont des alternatives.
- **Métriques** : Recall@k et MRR@k (définitions du cahier des charges), plus la **couverture complète@k** des questions `multi_passages`. Les questions `sans_reponse` sont hors des moyennes, mais le score de leur premier passage est relevé, comme matière du seuil.
- **Garde-fous** :
  - une source couverte par aucun passage arrête la mesure ;
  - un fichier nommé « test » n'est mesuré qu'avec `--jeu-de-test` ;
  - l'empreinte SHA-256 du jeu figure dans chaque rapport ;
  - un jeu qui a servi n'est plus modifié : une correction crée une nouvelle version, `-v2`.

## D21 — Résultats de la série 2a et protocole de la série 2b

**Mesures** (24 novembre 2026, rapports `rapports/mesure-llm/…-serie-2a/` et `rapports/rappel/…-calibration-v1/`). Avec 8 questions, le p95 d'ENF01 (« p95 ≤ 10 s sur le jeu de test ») est le maximum.

| Variante | Médiane | Max | Qualité |
|---|---|---|---|
| qwen, p1, k = 5 | 13,9 s | 20,4 s | sans défaut |
| gemma, p1, k = 5 | 11,5 s | 15,5 s | 1 commande manquante, 3 phrases en anglais |
| qwen, p2, k = 5 | 13,7 s | 16,8 s | 1 abstention sans le marqueur |
| gemma, p2, k = 5 | 13,2 s | 15,6 s | sans défaut |
| qwen, p1, k = 3 | 9,1 s | 16,7 s | 1 abstention sans le marqueur |
| gemma, p1, k = 3 | 9,9 s | 15,3 s | phrases en anglais |

**Lecture, levier par levier.**

- **Réflexion de qwen : activée par défaut.** Elle consomme toute la longueur de réponse permise (`num_predict` = 512) avant le premier mot visible : la réponse est vide. Elle est donc **désactivée** (`reflexion: desactivee`).
- **GPU intégré (Radeon 860M) : abandonné.** Ollama ne l'utilise pas (mémoire GPU = 0).
  - Ces variantes, identiques en pratique à leur référence, donnent une **mesure du bruit** : les médianes varient d'environ 1 s.
  - Un écart plus petit n'est pas significatif.
- **k = 3 : écarté.**
  - Il fait gagner environ 4,5 s sur la médiane, mais pas sur le maximum (15 à 17 s), qui reste au-dessus de 10 s.
  - Il fait descendre la recherche sous les cibles du cahier des charges :
    - Recall@3 = 0,75, contre 0,83 à k = 5 (cible : 0,80) ;
    - en français : 0,60 contre 0,80 ;
    - couverture complète des questions `multi_passages` : 0 contre 0,33.
- **Prompt p2 : retenu.**
  - Pas de gain sur la médiane.
  - Il réduit la longueur des réponses les plus longues (qwen : maximum 20,4 s → 16,8 s, 92 → 67 tokens générés en moyenne).
  - Il supprime les défauts de gemma : commande manquante, phrases en anglais.
- **qwen + p2 et gemma + p2 : à égalité.** Les écarts restent sous le bruit.

**Deux constats pour le module 4b.**

- **Le score de la recherche ne sépare pas les questions avec et sans réponse.** Premier passage : 0,858 à 0,935 avec réponse, 0,853 à 0,875 sans. L'abstention reposera d'abord sur le LLM ; un seuil de score ne serait qu'un filet de sécurité très bas.
- **Le marqueur d'abstention manque parfois.** Le modèle écrit parfois « l'information n'est pas dans les passages » sans le marqueur. La série 2b compte ces **abstentions implicites**, pour décider comment le module 4b les traite.

**Décision : série 2b** (`configs/mesures/serie-2b.yaml`).

- **Combinaison mesurée telle quelle** : prompt p2, k = 5, processeur seul, qwen3.5:4b (réflexion désactivée) et gemma3:4b.
- **38 questions** : les 8 de mesure et les 30 du jeu de calibration. Le p95 devient une vraie valeur (37e sur 38), et 8 questions sans réponse testent l'abstention. Le jeu de test reste gelé : un plan qui le cite est refusé.
- **Le modèle sera choisi sur ce rapport.**
- **ENF01** : aucune configuration ne tient 10 s. La nouvelle cible sera fixée après la série 2b, justification écrite, comme convenu (D19).

**Correctif.** Le temps du premier mot était arrondi au millième, pas la durée totale ; sur un faux serveur très rapide, il pouvait donc la dépasser (test instable). L'arrondi se fait désormais seulement à l'affichage.

## D22 — Choix du modèle et révision d'ENF01

*28 novembre 2026 · ENF01, EF17, EF18 · rapports `rapports/mesure-llm/20261128-155529-serie-2b/` (et `…-153350-serie-2b/`, où qwen a planté)*

**Mesures de la série 2b** : prompt p2, k = 5, processeur seul, 38 questions (8 de mesure et 30 de calibration, dont 8 sans réponse).

| | qwen3.5:4b | gemma3:4b |
|---|---|---|
| Latence médiane | 15,4 s | 13,2 s (13,6 s au 1er passage) |
| **Latence p95** (37e sur 38) | **19,3 s** | 16,7 s (15,8 s) |
| Premier mot (médiane) | 11,0 s | 9,3 s |
| Bonne langue, phrases mélangées | 30/30, 0 | 30/30, 0 |
| **Questions sans réponse où le modèle s'abstient** (marqueur, ou phrase explicite) | **8/8** (7 avec le marqueur, 1 sans) | **4/8** (2 avec, 2 sans) |
| Prémisse fausse corrigée (cal-29, « le kubelet choisit le nœud ») | oui : « ce n'est pas le kubelet, c'est le kube-scheduler » | non : il recopie la prémisse (1er passage) ou la corrige en silence |

**Défaut décisif de gemma : il invente au lieu de s'abstenir.** Sur 4 des 6 questions sans réponse du jeu de calibration, il répond avec des phrases sans rapport, citations à l'appui :
- Helm : il parle de seuils d'éviction ;
- Istio : de quotas ;
- GitLab CI : `kubectl apply` ;
- etcd : de sécurité.

C'est exactement ce que le projet doit empêcher (EF17, EF18). qwen s'abstient partout, au prix d'environ 2 s de plus.

Le rapport compte 1 abstention implicite pour gemma. La seconde (cal-26, « the passages do not specify ») échappait au motif de détection, qui a été élargi depuis à « specify » et « state ».

**Décision 1 : modèle retenu = qwen3.5:4b**, réflexion désactivée, prompt p2, k = 5.
- **Empreinte des poids figée** dans la configuration (`generation.empreinte_attendue`, `sha256:d8b0f5e9…`).
- **Un modèle retéléchargé dont les poids diffèrent est refusé** avec une erreur claire. Le choix ne vaut que pour les poids mesurés.

**Décision 2 : ENF01 révisé, de « p95 ≤ 10 s » à « p95 ≤ 20 s sur processeur seul »** (poste de référence : Ryzen AI 7 350, 31 Go, sans GPU utilisé). Justification :
1. Aucune configuration mesurée ne tient 10 s, même k = 3 (maximum de 15 à 17 s), qui fait en outre passer le Recall sous sa cible (D21).
2. Le GPU intégré n'est pas utilisé par Ollama, et ENF04 impose de toute façon la vérification sur processeur seul.
3. Les 2 s qui séparent qwen de gemma achètent l'abstention : la qualité prime.
4. Avec la réception en continu, le premier mot s'affiche en 11 s environ (médiane).

**Limite assumée** : la marge est faible (19,3 s mesurés). La valeur est fixée **maintenant**, avant le jeu de test. Si le jeu de test la dépasse, le rapport final le dira tel quel : on ne relève pas la cible une seconde fois après avoir vu le résultat.

**Leviers restants**, sans toucher au modèle :
- limiter le nombre de passages d'une même section (D21), ce qui réduit le prompt et peut améliorer le Recall ;
- borner `num_predict` près de la longueur utile (69 tokens en moyenne, 141 au plus en 2b).

**Constats pour le module 4b.**
- **Abstentions implicites.** qwen s'est abstenu deux fois par une phrase sans le marqueur : fr-hors et cal-30. Le module 4b les reconnaîtra. Une réponse sans aucune citation valide, qui dit que les passages ne contiennent pas l'information, sera traitée comme une abstention, puis remplacée par le message fixe.
- **Stabilité d'Ollama.** Lors des deux premiers lancements de la série, qwen n'a pas pu se charger : manque de mémoire avec de nombreuses applications ouvertes, puis plantage du serveur d'Ollama (`0xc0000409`). Le troisième lancement a réussi. `rag ask` devra afficher une erreur claire dans ce cas (statut `erreur`, ENF14), sans réponse inventée.
- **Réponse fausse par manque de passage** (cal-16) : la section « Jobs history limits » n'était pas parmi les passages retrouvés, et qwen en a déduit « aucun Job conservé ». La vérification des citations ne détecte pas ce cas ; l'évaluation du module 5 le mesurera.

## D23 — Chaîne de `rag ask`

*29 novembre 2026 · EF15–EF18, EF20, EF21, EF27, EF28, ENF10, ENF14 · statut : **appliquée** (module 4b) ; elle met en œuvre D14, D15, D16 et D18*

**Décisions.**

1. **Seuil de la règle du score : 0,85**, choisi sur le jeu de calibration (D15).
   - Aucune des 24 questions avec réponse n'a un meilleur score inférieur (minimum 0,858).
   - Les questions sans réponse vont de 0,853 à 0,875 : elles chevauchent les autres, et aucun seuil ne les sépare (D21).
   - La règle n'écarte donc que le hors-sujet ; l'abstention repose surtout sur le modèle.
   - Le seuil est désactivé (0) dans l'expérience bge-m3, dont les scores n'ont pas la même échelle.
2. **Abstention implicite.** Une réponse sans aucune citation valide, qui dit que les passages ne contiennent pas l'information, est une abstention. Ce cas a été observé 2 fois sur 8 chez qwen en série 2b. Avec au moins une citation valide, la réponse est gardée.
3. **Statut `erreur`** pour toute panne du LLM : message clair, réponse vide, code de sortie 3 (ENF14). Les passages retrouvés restent journalisés.
4. **Contrôle d'EF16 mesuré, pas bloquant.** Les phrases sans citation sont comptées et journalisées. Bloquer obligerait à choisir quoi montrer à la place, et la fidélité se mesure au module 5.
5. **Affichage en une fois**, pas mot à mot. Le choix entre réponse et abstention demande le texte entier.
6. **Noms dans les citations** : nom du fichier, préfixé du dossier quand il n'est pas unique (`pods/_index.md`).
7. **Journal** dans `store/journal/requetes.jsonl` : une ligne par question, refus et pannes compris.
   - Il ne contient que des champs choisis.
   - Tout son texte passe par un masquage des secrets et des adresses électroniques (EF28, vérifié par un test).
8. **Valeurs par défaut du code alignées sur la configuration retenue** : qwen3.5:4b, réflexion coupée, prompt p2. Une configuration minimale donne donc le même comportement que `default.yaml`.

## D24 — Seuil du score abaissé à 0,80 après le premier essai réel

*29 novembre 2026 · EF18 · statut : **appliquée** · remplace le point 1 de D23*

**Constat.** Au premier essai de `rag ask` sur le poste de référence, la question « Que fait la politique de concurrence Forbid d'un CronJob ? » obtient un meilleur score de **0,8385**. Elle a été refusée par la règle du score (seuil 0,85), alors que la réponse est dans le corpus et que le jeu de calibration contient la même question en anglais (cal-01).

**Analyse.**
- **Le seuil reposait sur 24 questions.** Leur minimum (0,858) ne disait pas où s'arrête la plage des vraies questions, surtout en français, où les scores d'e5 sont plus bas.
- **Il n'apportait rien sur la calibration** : aucune des 6 questions sans réponse n'était sous 0,85.
- **Le coût était réel, le gain nul.**

**Décision.**
- **Seuil à 0,80**, comme filet contre le hors-sujet complet, avec de la marge sous les vraies questions. L'abstention repose sur le modèle (8/8 en série 2b).
- **Le cas réel devient un test** (`test_question_francaise_reelle_au_dessus_du_seuil`).
- **La courbe sur 5 seuils**, mesurée sur le jeu de test au module 5, dira si ce filet écarte quoi que ce soit.

**Leçon.** C'est un seuil fixé sur trop peu de données, puis corrigé par un essai réel, et non à partir du jeu de test, qui reste intact. Le module 5 relèvera le score du premier passage pour chaque question du jeu de test, pour que ce choix soit documenté par une vraie distribution.

## D25 — Jeu de test v1

*29 novembre 2026 · section 7 (jeu de test), EF22, D2 · statut : **gelé** le 29 novembre 2026, après relecture*

**Contenu.** `data/jeux/test-v1.jsonl` : 50 questions, au format de la section 4.2 (plus `langue`).

- **Répartition de la section 7** : 25 `un_passage`, 10 `multi_passages`, 10 `sans_reponse` et 5 `ambigue`.
- **10 questions en français** (20 %, D2) : 5 `un_passage`, 2 `multi_passages`, 2 `sans_reponse` et 1 `ambigue`.

**Écriture.**

- **Après la calibration, sans s'en servir pour choisir.** Aucune source principale n'est partagée avec le jeu de calibration, ni avec les 8 questions de mesure des LLM. Un test le vérifie. Une seule source de rechange est commune : « Pod lifetime > Pods and fault recovery », qui répond aussi à test-50 et que cal-30 utilise.
- **Thèmes neufs.** Le jeu couvre des pages que la calibration ne touche pas : sélecteurs de champs, ramasse-miettes et finalizers, quotas et LimitRange, journaux, EndpointSlices, hooks, snapshots, sécurité des Pods, priorités, éviction, comptes de service, RuntimeClass, Leases, Windows, ressources personnalisées et opérateurs, DNS, perturbations, conteneurs éphémères, volumes projetés.
- **Chaque réponse vérifiée dans le texte nettoyé (v4).** La fiche de relecture montre le texte complet de chaque section de référence, jusqu'à 3 000 caractères.
- **Sources de rechange ajoutées** quand le corpus dit la même chose ailleurs : EndpointSlices, Pod overhead, Leases, ReplicationController, annotations, niveaux de sécurité.
- **Absences vérifiées** par recherche dans tout le corpus pour les questions `sans_reponse`. Cinq sont des quasi-pièges : un mot de la question figure dans le corpus, mais pas la réponse.
  - k3s n'est cité que comme utilisateur d'un plugin réseau ;
  - le Dashboard est décrit, mais rien n'explique comment s'y connecter ;
  - EBS et « SLA » apparaissent dans d'autres contextes ;
  - StatefulSet est documenté, mais pas PostgreSQL ;
  - les secrets externes sont cités, mais pas Vault.
- **Questions `ambigue`** : elles reposent sur une prémisse fausse à corriger, comme en calibration. Le cahier des charges parle de questions « ambiguës ou piégeuses ». Exemples :
  - `restartPolicy: Always` dans un Job ;
  - des Secrets « chiffrés par défaut » ;
  - un label « unique » ;
  - une ConfigMap « qui chiffre » ;
  - un Pod nu « recréé ».

**Relecture (29 novembre 2026).** Sur les 50 questions, la relecture a validé les 47 autres et demandé les changements suivants, tous appliqués :

- **test-35** : la référence présentait le schéma de l'ancien kube-dns (`172-17-0-3.default.pod.cluster.local`) comme le nom actuel d'un Pod. Elle est corrigée : ancien schéma, enregistrements ajoutés par CoreDNS, puis hostname et subdomain. La question est reformulée (« Which DNS records can a Pod get… »). La relectrice recommandait plutôt de réduire la question à hostname et subdomain, donc à une seule source. Cette solution aurait fait passer la répartition à 26/9. La correction de la référence garde les proportions de la section 7.
- **test-24** : la source de rechange `labels.md` (introduction) est ajoutée, car elle renvoie les informations non identifiantes aux annotations.
- **test-50** : la source de rechange `pod-lifecycle.md` (« Pod lifetime > Pods and fault recovery ») est ajoutée : un Pod n'est jamais replanifié, il est remplacé.
- **test-46** : la référence précise « au niveau du Pod ». Seul un conteneur d'initialisation peut avoir `restartPolicy: Always`, pour servir de sidecar.
- **test-47** : la source de rechange `secrets-good-practices.md` (« Configure encryption at rest ») est ajoutée.
- **Questions sans réponse** : tous les mots-clés ont été recherchés dans les 1 833 sections du corpus.
  - Argo, Terraform, EKS, Swarm, Raspberry, Jenkins, Velero, Vault, PostgreSQL, `shared_buffers` : aucune mention.
  - SLA : une mention, sans rapport (des paliers de fiabilité dans les taints).
  - k3s : une mention, comme utilisateur d'un plugin réseau.
  - Dashboard : 10 mentions, qui présentent l'outil sans expliquer la connexion.
  - bearer : 5 mentions, sur les jetons de comptes de service, pas sur le Dashboard.

**Gel.**

- **Version gelée** : `data/jeux/test-v1.jsonl`, SHA-256 `a77b2239b63194307c9b52957461328f0a3013e73958b1791c3ce79947a28d46`. Un test vérifie cette empreinte : toute modification du fichier le fait échouer. Les fins de ligne sont forcées en LF par `.gitattributes`, donc l'empreinte est la même sous Windows et sous Linux.
- **Après le gel**, on ne modifie plus le jeu. Une correction crée `test-v2`, et le rapport dit quelle version a servi.
- **`scripts/mesurer_rappel.py` refuse ce fichier** sans `--jeu-de-test`, et un plan de mesure des LLM qui le cite est refusé.
- **Ce jeu ne sert jamais à régler** k, le seuil, le prompt ou le modèle. Ces réglages sont faits sur la calibration (D20, D22, D24).

**Démarrage à froid (ajout au journal).** Le journal relève les durées internes d'Ollama (`llm.durees_ollama_s`). `rag ask` affiche le temps de chargement du modèle quand il dépasse 1 s : la première réponse (33 s au premier essai réel) s'explique alors d'elle-même. Le module 5 mesurera ENF01 modèle chargé, et rapportera le chargement à part, comme en série 2 (D19).

## D26 — `rag eval` : métriques mécaniques, notation manuelle, seuil après coup

*29 novembre 2026 · EF22, EF23, EF26, section 7 · statut : **appliquée***

**Décisions** (validées le 29 novembre 2026).

1. **Exactitude, fidélité et précision des citations : notées à la main en V1.** `rag eval` produit `notation.csv` et une fiche lisible. Un juge par API demanderait une clé payante, et la section 7.3 interdit de s'y fier sans notation manuelle. Les notes de la V1 serviront à le valider en V2 (kappa de Cohen).
2. **Règle du score appliquée après coup**, pour obtenir la courbe des seuils sans relancer le LLM. Le résultat au seuil configuré est identique à celui de `rag ask`.
3. **Intervalles à 95 % par bootstrap dès la V1** : avec 50 questions, une valeur seule tromperait.
4. **Latence mesurée modèle chargé**, avec une chauffe non comptée et le chargement rapporté à part. Cible : ENF01 révisé à 20 s (D22). **Les erreurs comptent dans la latence** (correctif du 29 novembre, après la première exécution) : une requête en erreur a bien fait attendre, et l'exclure flatterait le p95.
5. **Une question à moitié notée ne compte pas**, et une affirmation sans citation vaut « non » d'office.
6. **Exactitude rapportée deux fois** : sur les réponses données (la cible), et sur l'ensemble, où une abstention compte comme fausse. Le chiffre sur l'ensemble n'est donné qu'une fois **toutes** les réponses notées. Sinon, les abstentions (0) seraient comptées avant les réponses, et le chiffre serait faussement bas : la première exécution affichait 0,00 avant toute notation.

Détails et justifications : [05-evaluation.md](05-evaluation.md#rag-eval--lévaluation-complète-d26).

## D27 — Notation par un juge IA, vérifiée par un humain sur un échantillon

*29 novembre 2026 · EF26, section 7.3 · statut : **appliquée***

**Contexte.** La notation manuelle des 248 éléments (D26) s'est révélée trop lourde à faire seule, ligne à ligne, dans Excel. Laisser le juge noter seul, sans contrôle, contredirait la section 7.3.

**Décisions** (validées le 29 novembre 2026, option A).

1. **Un juge IA propose toutes les notes**, chacune avec une justification courte en français, dans la colonne « commentaire » de `notation.csv`. Le juge est Claude (Anthropic, `claude-opus-5-5`), dans la conversation du projet. Il a lu chaque réponse avec le texte complet des passages cités. Aucune clé d'API n'est utilisée. Les phrases sans citation restent « non » d'office (D26).
2. **Un humain vérifie un échantillon** : 8 questions tirées au hasard (graine 42) parmi les 38 réponses notées, soit 48 éléments. Il ne renote pas : il dit seulement s'il est d'accord avec chaque note (colonne « accord » de `verification.csv`, fiche `verification.md`). Le script `scripts/preparer_verification.py` produit ces fichiers et `juge.json`.
3. **Le rapport le dit honnêtement** : qui a noté, la méthode, l'accord observé et le kappa de Cohen sur l'échantillon. Il précise que c'est une **indication, pas une validation** : la section 7.3 demande 50 réponses notées à la main et un kappa d'au moins 0,6.
4. **Limite assumée** : l'humain voit la note du juge avant de se prononcer. L'accord peut être surestimé. Une V2 ferait noter l'échantillon à l'aveugle, puis comparerait.

**Résultat** (1er décembre 2026). Accord sur 49 éléments sur 49 (100 %), kappa de Cohen 1,00. Ce kappa est fragile : une seule note « non » dans l'échantillon, un seul désaccord l'aurait fait chuter. L'accord reste une indication.

**Écart notable.** Pour test-01, la notation partielle de la porteuse du projet donnait l'exactitude « oui ». Le juge propose « non » : la réponse ajoute une affirmation fausse sur les opérateurs `Gt`/`Lt`. La note du juge est retenue ; la question n'est pas dans l'échantillon tiré, le désaccord est donc signalé ici.

## D28 — Phrase coupée au deux-points : la citation n'était pas vue

*29 novembre 2026 · EF16, section 7 · statut : **appliquée***

**Constat** (pendant la préparation de la vérification humaine, D27). Dans test-08, la réponse commence par « Two lifecycle hooks are exposed to Containers: `PostStart` and `PreStop`. [4] ». Le découpage en phrases coupe au deux-points. La fin, « `PostStart` and `PreStop`. [4] », fait moins de 4 mots : elle était écartée, et sa citation avec. La phrase restante était donc comptée « sans citation », notée « non » d'office, alors qu'elle est citée et juste.

**Décisions.**

1. **Une fin de phrase courte qui porte une citation est rattachée à la phrase coupée au deux-points** (`phrases_factuelles`). Les éléments de liste (« - … ») ne sont pas concernés : ils restent à part.
2. **`rag eval --rapport` redécoupe les affirmations depuis le texte brut du LLM**, avec l'analyse actuelle. La correction s'applique sans relancer le LLM, et `resultats.json` reste tel qu'il a été enregistré.
3. **Effet sur test-v1** : seule test-08 change (vérifié sur les 50 questions). La phrase est notée « oui » ; elle entre dans l'échantillon de vérification, qui passe à 49 éléments. Fidélité : 0,85 → **0,86** [0,78 ; 0,93] (111/129), toujours sous l'objectif de 0,90.

## D29 — Démo en ligne : `rag serve` et image Docker

*1er décembre 2026 · ENF04, ENF10, ENF11, EF27 · statut : **appliquée** (déploiement à faire)*

**Contexte.** Un informaticien de l'entourage propose d'héberger la démo sur son serveur Coolify. Hugging Face Spaces a été écarté : l'exécution de code y demande désormais une offre payante, et la machine gratuite (2 cœurs) serait trop lente.

**Décisions.**

1. **`rag serve`** : une page web et une API JSON (`POST /api/ask`, format 6.2), avec la bibliothèque standard (`http.server`), sans nouvelle dépendance. La chaîne de réponse est celle de `rag ask`, journal compris ; la page prévient que les questions sont journalisées.
2. **Protections d'un service public** : une génération à la fois (trois questions en attente au plus, puis 503) ; 4 questions par minute et 30 par heure par adresse (429) ; corps de 8 Ko et question de 1 000 caractères au plus. L'adresse retenue est la dernière de `X-Forwarded-For`, celle qu'ajoute le proxy : les premières viennent du client et se falsifient.
3. **Une seule image Docker** : Ollama tourne dans le même conteneur, sur `localhost`, donc le mode local (ENF11) reste vérifié tel quel. Corpus, index et modèles d'embeddings sont préparés à la construction ; à l'exécution, plus aucun accès à Hugging Face. Le LLM (3,4 Go) n'est pas dans l'image : il est téléchargé au premier démarrage dans un volume, puis réutilisé, ce qui garde l'image assez petite pour GitHub Actions (D30). Son empreinte reste vérifiée à chaque réponse : si le registre Ollama sert d'autres poids sous le même nom, la démo refuse de répondre au lieu d'utiliser un autre modèle.
6. **Hébergement** : serveur Coolify mis à disposition par un tiers (16 Go de mémoire, 4 cœurs, pas de GPU), qui déploie `docker-compose.yml` à partir de l'image publiée sur `ghcr.io`. Le sous-domaine doit éviter le tiret bas (`_`), interdit dans les noms d'hôte et refusé par les certificats HTTPS.
4. **`configs/serveur.yaml`** : identique à `default.yaml`, sauf `keep_alive: 24h` (le modèle reste en mémoire).
5. **Refus implicites** : deux formes vues en démo (« Il n'est pas possible de répondre… », « ne contiennent aucune information sur… ») et leurs équivalents anglais sont reconnues comme des abstentions, toujours seulement quand la réponse ne cite aucun passage. La question Jenkins affiche donc le message fixe. Les résultats de test-v1 ne changent pas : ils ont été produits avant, et restent ceux du rapport.

**Non testé ici** : la construction de l'image (le poste de développement n'accède ni à ollama.com ni à Hugging Face). Le serveur web, lui, est testé de bout en bout avec un LLM factice (`tests/test_web.py`).

## D30 — Intégration continue : tests et image à chaque push

*2 décembre 2026 · ENF07 · statut : **appliquée***

**Décision.** Un workflow GitHub Actions (`.github/workflows/image.yml`) lance à chaque push et à chaque pull request `ruff` et `pytest -m "not slow"` (torch en version processeur). Sur `main`, si les tests passent, il construit l'image de la démo (D29) et la publie sur `ghcr.io/oliviawhassom/rag-doc-assistant` (étiquettes `latest` et le SHA du commit). L'hébergeur tire `latest` ; le SHA permet de revenir à une version précise.

**Conséquence.** Une modification qui casse les tests n'est jamais publiée. Les tests lents (vrais modèles) restent à lancer à la main.

## D31 — Garder la description du front matter (version 1.1, retour utilisateur)

*5 décembre 2026 · EF05 · statut : **appliquée**, mesurée*

**Constat** (retour d'utilisation de la démo web). À « What is Kubernetes and what problem does it solve? », l'assistant a répondu « Kubernetes is an add-on to run virtual machines », en citant `addons.md`. C'est KubeVirt qui est un module pour Kubernetes. Deux causes :

1. **Recherche** : la phrase qui définit Kubernetes (« Kubernetes is a portable, extensible, open source platform… ») est dans le champ `description` du front matter de `overview/_index.md`. Le nettoyage gardait le titre mais jetait la description : la phrase n'était dans aucun passage. 55 des 166 pages du corpus ont une description, souvent leur meilleur résumé.
2. **Fidélité** : avec des passages mal choisis, le petit modèle a mêlé deux phrases. C'est le point faible déjà mesuré (0,86).

**Décisions.**

1. Le nettoyage (version 5) place la description sous le titre, comme premier paragraphe de la page.
2. Nouveau jeu **`retours-v1`** : les questions issues des retours d'utilisation (la question ci-dessus, et sa variante en français). Il complète la calibration ; le jeu de test reste gelé.
3. **Mesure avant / après**, sans rien régler sur le test : Recall@5 sur `calibration-v1` et `retours-v1` avant et après le nouvel import, puis une évaluation complète de `test-v1` (même configuration, même graine), comparée à la v1.

**Résultat** (5 décembre 2026, mesuré sur le poste de la porteuse du projet).

| | v1 | v1.1 (D31) |
|---|---|---|
| Recall@5 calibration-v1 | 0,83 | 0,83 |
| Recall@5 test-v1 | 0,88 | 0,88 |
| MRR test-v1 | 0,72 | 0,71 |
| Exactitude test-v1 | 0,87 | 0,87 |
| Fidélité test-v1 (après D32) | 0,88 | 0,88 |
| Latence p95 | 17,7 s | 19,6 s |
| Recall@5 retours-v1 | 0,50 | **1,00** |
| MRR retours-v1 | 0,10 | **0,62** |

Sur les jeux existants, rien ne bouge au-delà du bruit : leurs questions portent sur des détails à l'intérieur des pages, pas sur leurs définitions. 46 réponses sur 50 sont identiques mot pour mot ; sur les 4 qui changent, une est meilleure (test-20 : la phrase « You should also use a ReplicationController… » disparaît au profit de la raison de préférer un Deployment). Sur `retours-v1`, le jeu fait pour ce cas, le gain est net : Recall@5 0,50 → **1,00**, MRR 0,10 → **0,62**. La question en français, introuvable avant, trouve la bonne page au rang 1. La question en anglais passe seulement du rang 5 au rang 4 : le premier passage reste `addons.md` (KubeVirt), la réponse peut donc rester fausse. La fidélité (prochaine étape) et la recherche restent à travailler pour ce cas.

## D32 — Phrases coupées au deux-points : la mesure de fidélité corrigée

*5 décembre 2026 · section 7 · statut : **appliquée***

**Constat** (en comparant les réponses de la v1 et de la v1.1). Le découpage en phrases coupe au deux-points, y compris dans du code (`restartPolicy: Always`) ou avant une énumération (« supports three modes: `enforce`, `audit`, and `warn` [1][2] »). D28 ne recollait la suite que si elle faisait moins de 4 mots. Trois réponses de test-v1 (test-12, test-27, test-46) gardaient donc une demi-phrase « sans citation », notée « non » d'office, ou des fragments sans sens.

**Décision.** Une phrase terminée par un deux-points et sans citation est recollée à la suivante si celle-ci porte une citation, quelle que soit sa longueur (les éléments de liste restent à part). `rag eval --rapport` redécoupe les affirmations (D28) : les deux exécutions sont recalculées, les notes des phrases inchangées reprises telles quelles, les phrases recollées notées de nouveau.

**Effet.** C'est une correction de la **mesure**, pas du système : fidélité de la v1 0,86 → **0,88** [0,81 ; 0,94] (111 / 126), toujours sous l'objectif de 0,90. Exactitude et précision des citations inchangées.

## D33 — Prompt p3 pour la fidélité (version 1.1)

*5 décembre 2026 · EF21, section 7 · statut : **rejetée** (p2 reste)*

**Constat.** Fidélité de 0,88 sur test-v1 (D32), sous l'objectif de 0,90. Les phrases notées « non » ajoutent une raison ou une condition absente du passage, ou attribuent à un objet ce que le passage dit d'un autre (retour d'utilisation : « Kubernetes is an add-on to run virtual machines », dit de KubeVirt dans `addons.md`).

**Expérience.** `prompts/p3` reprend p2 mot pour mot et ajoute à la règle 1 quatre consignes : ne dire que ce que les passages cités disent explicitement, près de leur formulation ; ne jamais attribuer à Y ce que le passage dit de X ; pas de raisons, conditions, exemples ou conséquences absents ; réponse partielle si les passages ne couvrent qu'une partie. Configuration `configs/experiences/prompt-p3.yaml` (seul le prompt change).

**Mesure**, sur `calibration-v1` et `retours-v1` uniquement (le jeu de test reste réservé à la mesure finale) : `rag eval` avec p2 puis p3, même graine, notation de toutes les réponses selon la méthode de D27.

**Règle de décision, fixée avant la mesure.** p3 remplace p2 si, sur calibration-v1 : la fidélité augmente ; l'exactitude ne baisse pas de plus de 0,05 ; les abstentions à tort restent ≤ 0,10 ; la latence p95 reste ≤ 20 s. Sinon p2 reste, et le résultat est documenté ici.

**Résultat** (6 décembre 2026, calibration-v1, même index, même graine ; toutes les réponses notées selon D27).

| calibration-v1 | p2 | p3 |
|---|---|---|
| Exactitude (réponses données) | 0,91 (21/23) | 0,91 (20/22) |
| Fidélité | 0,80 [0,71 ; 0,89] (61/76) | 0,82 [0,71 ; 0,92] (51/62) |
| dont phrases notées « non » à la lecture | 9 | **2** |
| dont phrases sans citation (« non » d'office) | 6 | 9 |
| Précision des citations | 0,98 | 0,97 |
| Abstentions à tort | 0,04 (1/24) | 0,08 (2/24) |
| Latence p95 | 20,6 s | 21,5 s |

**Verdict selon la règle fixée avant la mesure : p3 est rejetée.** La fidélité monte (0,80 → 0,82, dans le bruit), l'exactitude tient et les abstentions à tort restent sous 0,10, mais la latence p95 dépasse 20 s (21,5 s). p2 la dépasse aussi ce soir-là (20,6 s) : la machine était plus lente qu'au 29 novembre, ce qui ne change pas la règle.

**Ce que la mesure apprend.** p3 fait exactement ce qu'on lui demande sur le fond : les déformations (cause inventée, condition ajoutée, sujet changé) passent de 9 à 2. Mais elle oublie plus souvent la citation en fin de phrase (6 → 9 phrases sans citation), surtout pour des phrases justes (« No, the data in an `emptyDir` volume is not lost… »), et elle a refusé une question à prémisse fausse (cal-30) que p2 traitait correctement. Prochaine piste : garder les consignes de p3 en renforçant la règle 3 (une citation à la fin de chaque phrase, même une phrase de conclusion), puis mesurer de la même façon.

Sur `retours-v1`, ni p2 ni p3 ne répondent plus « Kubernetes is an add-on » : avec D31, la définition est dans les passages retrouvés. p3 cite encore une phrase de `addons.md` (le node problem detector), juste mais hors sujet.

## D34 — Prompt p4 : les consignes de p3 et une citation à chaque phrase

*6 décembre 2026 · EF21, section 7 · statut : **rejetée** (p2 reste)*

**Expérience.** `prompts/p4` reprend p3 et renforce la règle 3 : une citation à la fin de chaque phrase, y compris la première, un oui ou non et une phrase de conclusion ; une phrase qu'on ne peut pas citer ne s'écrit pas ; si la question repose sur une prémisse que les passages contredisent, le dire en une phrase citée, puis répondre. Configuration `configs/experiences/prompt-p4.yaml`. Mesure sur `calibration-v1` et `retours-v1`, comparée à la mesure p2 du 5 décembre (même soirée, même machine).

**Règle de décision, fixée avant la mesure.** Elle reprend D33, avec un changement pour la latence. En D33, p2 elle-même dépassait 20 s ce soir-là : le seuil absolu mesurait la machine autant que le prompt. La latence est donc jugée **par rapport à p2 mesurée la même soirée** (p95 au plus 1 s de plus que les 20,6 s de p2), et le seuil absolu de 20 s (ENF01) sera vérifié sur le jeu de test au moment de l'adoption. p4 remplace p2 si, sur calibration-v1 : la fidélité augmente ; l'exactitude ne baisse pas de plus de 0,05 ; les abstentions à tort restent ≤ 0,10 ; la latence p95 ne dépasse pas 21,6 s.

**Résultat** (6 décembre 2026, 00 h 14, `rapports/eval/20261206-001437-calibration-v1`). Abstentions à tort : **0,12** (3 / 24 : cal-28, cal-29, cal-30), au-dessus de la limite de 0,10. Avec p2, la même soirée : 0,04 (1 / 24, cal-28). Latence p95 : 19,5 s. **p4 est rejetée** sur ce seul critère, sans qu'il soit besoin de noter les réponses.

Les trois refus portent sur les questions « ambiguës » à prémisse fausse : la consigne ajoutée pour elles (« dire que la prémisse est contredite, puis répondre ») produit l'effet inverse, et le petit modèle refuse. cal-29, que p2 corrigeait bien (« ce n'est pas le kubelet mais le kube-scheduler »), est désormais refusée.

**Bilan des prompts (D33, D34).** Deux tentatives, deux effets de bord : plus de règles améliorent le fond mais dégradent la discipline des citations (p3) ou la prise en charge des prémisses fausses (p4). Avec qwen3.5:4b, le prompt n'est plus le bon levier. p2 reste. Pistes suivantes, hors prompt : un modèle plus grand (sur une machine qui le permet), ou un contrôle après génération qui retire les phrases sans citation.

## D35 — Retirer les phrases sans citation après la génération

*6 décembre 2026 · EF16, section 7 · statut : **appliquée** (p2 + filtre, configuration v1.1)*

**Idée** (tirée de D33 et D34). Le modèle oublie parfois la citation d'une phrase juste ; les prompts qui le lui rappellent ont des effets de bord. Le contrôle passe donc dans le code : avec `generation.phrases_sans_citation: retirer`, les phrases factuelles sans citation sont retirées de la réponse, à condition qu'au moins une phrase citée reste (sinon la réponse est gardée telle quelle, phrases signalées). Les phrases retirées sont listées dans les contrôles et le journal ; `texte_brut` reste celui du modèle, `texte_retenu` est le texte affiché. Valeur par défaut : `garder` (comportement de la v1).

**Mesure de la coupure au point-virgule.** En préparant le filtre, la règle de D32 est étendue au point-virgule : « Labels are not unique across objects; multiple objects can carry the same label [1][2]. » est une seule phrase citée. Correction de mesure : fidélité de test-v1 0,88 → **0,89** (111 / 125), notes des phrases recollées revues (test-48, cal-17, cal-29).

**Rejeu sans relancer le LLM.** Le filtre ne dépend que du texte du modèle, enregistré dans `resultats.json` : `scripts/rejouer_filtre.py` l'applique à une évaluation existante (dossier `<nom>-filtre`), reprend les notes des éléments inchangés et laisse à noter les autres (exactitude des réponses retouchées comprise).

**Exploration sur calibration-v1** (5 décembre au soir, même machine) :

| calibration-v1 | p2 | p2 + filtre | p3 | p3 + filtre |
|---|---|---|---|---|
| Exactitude | 0,91 | 0,87 | 0,91 | 0,91 |
| Fidélité | 0,82 | 0,87 | 0,84 | **0,93** |
| Abstentions à tort | 0,04 | 0,04 | 0,08 | 0,08 |
| Latence p95 | 20,6 s | 20,6 s | 21,5 s | 21,5 s |

Le filtre coûte parfois en lisibilité : une réponse peut commencer par « This allows… » sans antécédent, ou par des citations orphelines (test-50), et p2 + filtre perd cal-30, dont la seule phrase qui corrigeait la prémisse n'était pas citée.

**Mesure déjà faite sur le test, dite ici.** Le rejeu de p2 + filtre sur l'évaluation test-v1 du 5 décembre donne : exactitude 0,87 (inchangée), fidélité **0,93** [0,86 ; 0,98] (111 / 120), citations 0,94, abstentions et latence inchangées (0,05 ; 19,6 s).

**Confirmation, règle fixée avant de lancer le test.** Candidat choisi sur la calibration : **p3 + filtre** (`configs/experiences/prompt-p3-filtre.yaml`), évalué une fois sur test-v1. Il est adopté si, par rapport à la v1.1 (p2, 5 décembre) : la fidélité augmente ; l'exactitude ne baisse pas de plus de 0,05 ; les abstentions à tort restent ≤ 0,10 ; la latence p95 respecte ENF01 (≤ 20 s). Sinon, **p2 + filtre** est adopté, puisqu'il remplit déjà ces conditions sur le test. Dans les deux cas, ce sont les derniers réglages de la v1.1 : le jeu de test ne sert plus à choisir.

**Confirmation** (6 décembre 2026, 00 h 34, `rapports/eval/20261206-003422-test-v1`). p3 + filtre dépasse ENF01 : latence p95 **25,8 s** (> 20 s), abstentions à tort 0,07. **p3 + filtre n'est pas adopté**, sans qu'il soit besoin de noter ses réponses. Conformément à la règle, **p2 + filtre est adopté** : `configs/default.yaml` et `configs/serveur.yaml` passent à `phrases_sans_citation: retirer`, version de configuration v1.1.

**Résultats de la v1.1 sur test-v1** (p2 + filtre, rejeu de l'évaluation du 5 décembre) : Recall@5 0,88 · MRR 0,71 · exactitude 0,87 [0,76 ; 0,97] · **fidélité 0,93 [0,86 ; 0,98]**, objectif de 0,90 atteint · précision des citations 0,94 · abstentions à tort 0,05 · rappel d'abstention 1,00 · latence p95 19,6 s. Le jeu de test ne sert plus à régler la v1.1.

**Correction d'affichage.** Avant toute notation, `rag eval` affichait « fidélité 0.00 » pour cette exécution : les réponses dont toutes les phrases sont sans citation étaient comptées d'office. Une réponse à une question avec référence n'est maintenant comptée qu'une fois son exactitude notée.

## D36 — Lisibilité des réponses filtrées

*6 décembre 2026 · EF16 · statut : **appliquée***

**Constat** (D35). Le filtre laissait parfois une réponse bancale : « This allows worker containers to crash… » sans la phrase à laquelle « This » renvoie (test-21), ou une réponse qui commence par des citations orphelines « [1][3] They explain… » (test-50).

**Décisions.**

1. **Citations en tête de phrase.** « … directly. [1][3] They explain … » : les citations placées juste après le point appartiennent à la phrase précédente. Le découpage en phrases les y rattache. C'est aussi une correction de mesure : la première phrase de test-50 est citée, sa note passe à « oui » (fidélité de test-v1 sans filtre : 0,89 → **0,90**).
2. **Phrases de contexte gardées.** Une phrase sans citation n'est pas retirée si la phrase gardée qui la suit commence par un mot qui y renvoie (This, That, These, It, They, Such, Ce, Cela, Il, Elle…). Elle reste alors signalée « sans citation » et notée « non ».

**Effet sur test-v1** (v1.1, rejeu) : la fidélité avec filtre passe de 0,93 à **0,91** [0,84 ; 0,97] (112 / 123), toujours au-dessus de l'objectif ; exactitude inchangée (0,87). Deux réponses sont encore filtrées (test-13, test-49) au lieu de quatre, et aucune ne commence plus par un renvoi dans le vide. Sur la calibration : p2 + filtre 0,87 (inchangée), p3 + filtre 0,93 (inchangée).

## D37 — Un passage « résumé » par page (version 1.2, recherche)

*6 décembre 2026 · EF09, section 7 · statut : **rejetée** (option laissée désactivée)*

**Constat** (D31). À « What is Kubernetes and what problem does it solve? », la page qui définit Kubernetes n'arrive qu'au rang 4 : sa définition est noyée dans un passage de 256 tokens qui parle aussi de l'étymologie et de l'histoire du projet, et `addons.md` (KubeVirt) passe devant.

**Expérience.** Avec `decoupage.passage_resume: true`, chaque page Markdown reçoit en plus un passage court : son titre et son premier paragraphe (la description du front matter quand elle existe, D31), s'il s'agit bien de prose (pas une liste, un tableau, du code) d'au moins 8 mots. Section « (introduction) », identifiant `…_c0000` ; les autres passages sont inchangés. L'option n'entre dans l'empreinte du découpage que si elle est activée : les passages et l'index de la v1.1 gardent leur identifiant (`taille_fixe-256-32-2c3c46d0`). Configuration `configs/experiences/passage-resume.yaml` (découpage `taille_fixe-256-32-79945be1`).

**Règle de décision, fixée avant la mesure** (Recall@k seulement, sans LLM). Le passage résumé est adopté si, par rapport à la v1.1 : sur `calibration-v1`, Recall@5 ne baisse pas (≥ 0,83) et MRR ne baisse pas de plus de 0,02 (≥ 0,65) ; sur `retours-v1`, MRR augmente (> 0,62). Il sera ensuite mesuré une fois, de bout en bout, sur test-v1 (version 1.2).

**Résultat** (6 décembre 2026, rapports `rapports/rappel/`, découpage `taille_fixe-256-32-79945be1`).

| | v1.1 | passage résumé | condition | |
|---|---|---|---|---|
| calibration-v1 Recall@5 | 0,83 | 0,88 | ≥ 0,83 | oui |
| calibration-v1 MRR | 0,67 | 0,69 | ≥ 0,65 | oui |
| retours-v1 MRR | 0,62 | 0,62 | > 0,62 | **non** |

**Décision : rejetée.** La condition sur `retours-v1`, qui est le but même de l'expérience, n'est pas remplie : retour-01 reste au rang 4 (premier passage : « Infrastructure » de `addons.md`), et le passage résumé de la page Overview ne passe pas devant. Le gain sur la calibration (+0,05 en Recall@5, +0,02 en MRR) n'était pas l'objectif de la règle ; l'adopter après coup reviendrait à changer la règle une fois le résultat connu. Il n'y a donc pas de mesure de bout en bout sur test-v1 pour D37 : la version 1.2 se limite à D36. Le code reste (désactivé par défaut, testé) ; une prochaine piste devra viser directement le classement de retour-01 (par exemple un réordonnancement des passages) avec sa propre règle fixée avant la mesure.

## D38 — Relecture exigeante : intervalles, usage du jeu de test, notation à l'aveugle

*6 décembre 2026 · section 7.2, 7.3, ENF01 · statut : **appliquée** (rapport, README, notation à l'aveugle faite)*

**Points relevés** avant la publication finale, par une relecture « ingénieur ou chercheur exigeant ».

1. **Objectif atteint ou non : l'intervalle compte.** Le rapport disait « atteinte : oui » dès que l'estimation respectait la cible. Il distingue maintenant « oui » (tout l'intervalle respecte la cible) et « estimation seulement » (l'intervalle est à cheval). Sur test-v1 (v1.2), seule l'exactitude est « oui ». Relu ainsi, la v1 n'atteignait pas l'objectif de fidélité : 0,896, arrondi à 0,90.
2. **Latence : un intervalle aussi.** Bootstrap du p95 sur les questions (même graine) : 19,6 s [16,5 ; 21,3]. Dans 31 % des tirages, le p95 dépasse 20 s.
3. **10 / 10 n'a pas d'intervalle par bootstrap** : tous les tirages donnent 1,00. Pour une proportion à 0 ou n succès, l'intervalle est celui de Clopper-Pearson (rappel d'abstention : [0,69 ; 1,00]).
4. **Usage du jeu de test, dit dans le README.** Les corrections de mesure (D28, D32, D35, D36 point 1) ont été trouvées en relisant des réponses du test. D35 (résultat connu avant la règle de confirmation) et D36 point 2 (parti de test-21 et test-50) ont été influencés par le test. Les chiffres de la v1.2 sur test-v1 peuvent donc être un peu optimistes. **La prochaine version sera notée sur un nouveau jeu, test-v2**, écrit et gelé avant toute mesure.
5. **La hausse de fidélité de D35 est mécanique**, et le README le dit : 112 / 125 → 112 / 123, les mêmes phrases fidèles, 2 phrases « non » retirées. L'exactitude du test est inchangée (33 / 38) ; celle de la calibration a baissé (0,91 → 0,87, cal-30).
6. **Français en chiffres** : tableau par langue avec effectifs et intervalles (Recall@5 0,75 [0,38 ; 1,00] sur 8 questions, contre 0,91 [0,81 ; 1,00] sur 32).
7. **Notation à l'aveugle.** `scripts/preparer_verification.py --aveugle` tire des questions hors de l'échantillon déjà vu, et écrit `verification-aveugle.csv` sans la note du juge. L'humain note lui-même ; `rag eval --rapport` compare alors ses notes à celles du juge (accord, kappa, nombre de « non » de chacun). Sur la v1.2 : les 30 réponses qui n'ont pas été vérifiées (191 éléments). Avec les 8 déjà vues, toutes les 38 réponses données auront été relues par un humain.

**Règle, fixée avant la notation à l'aveugle.** Le juge est jugé fiable sur ce jeu si le kappa est d'au moins 0,6 (section 7.3). Sinon, les chiffres publiés deviennent ceux de l'humain sur les éléments qu'il a notés, et le README le dit. Dans les deux cas, les désaccords sont listés.

8. **Latence sur le serveur** : à mesurer une fois la démo en ligne, avec le matériel indiqué à côté du chiffre.

**Résultat de la notation à l'aveugle** (6 décembre 2026, `verification-aveugle.csv`, 30 questions, 191 éléments, une annotatrice).

| | |
|---|---|
| Accord | 185 / 191 (97 %) |
| Kappa de Cohen | **0,83** (règle : ≥ 0,6) |
| « non » donnés | juge 18, humain 22 |

**Décision, selon la règle : le juge est jugé fiable**, les chiffres publiés restent les siens.

**Les 6 désaccords.**

| Élément | Juge | Humain | Raison donnée par l'humain |
|---|---|---|---|
| test-14 phrase 1 | non | oui | l'usage du compte `default` est dit, implicitement, dans le passage |
| test-22 phrase 3 | oui | non | « global minimum » absent du passage cité |
| test-22 phrase 4 | oui | non | définition transformée en « différence entre zones », condition DoNotSchedule oubliée |
| test-24 phrase 4 | oui | non | « clés et valeurs en chaînes » n'est dit que pour les annotations, pas les labels |
| test-48 phrase 2 | oui | non | non soutenue par le passage cité |
| test-49 citation [5] | oui | non | le passage dit que les Secrets *devraient* être chiffrés, la phrase dit qu'ils le sont |

**Lecture.** 5 désaccords sur 6 vont dans le même sens : le juge accepte un détail ajouté ou mal attribué. Il est un peu indulgent sur la fidélité. Notes humaines sur toutes les réponses (30 à l'aveugle, 8 vérifiées, où l'accord était total) : fidélité **0,89** [0,82 ; 0,95] (109 / 123), sous l'objectif ; précision des citations 0,93 [0,86 ; 0,99] (75 / 81) ; exactitude inchangée, 0,87. Le README donne les deux chiffres côte à côte.

**Cas limites où l'humain a hésité et mis « oui »** : test-11 phrase 2 (« running » ajouté), test-14 phrase 1, test-03 citation [1] (le passage soutient le cœur de la phrase, pas l'ajout), test-49 exactitude (essentiel juste malgré la phrase 3), test-50 phrases 1 et 2 (affirmations sur ce que les passages ne contiennent pas).

**Matériel de la mesure de latence** : AMD Ryzen AI 7 350 (8 cœurs), 32 Go de mémoire, Windows, processeur seul.


## D39 — Jeux de test v2 : test-v2 et test-v2-fr

*9 décembre 2026, gelés le 12 décembre 2026 · section 7 (jeu de test), D2, D25, D38 · statut : **gelés***

**Pourquoi.** test-v1 a servi plusieurs fois et a influencé D35 et D36 (D38) : ses chiffres ne sont plus une note indépendante. La prochaine version sera notée sur des questions jamais vues.

**Contenu.**

- `data/jeux/test-v2.jsonl` : 50 questions, **même répartition que test-v1** (25 `un_passage`, 10 `multi_passages`, 10 `sans_reponse`, 5 `ambigue` ; 10 en français), pour que les deux notes se comparent.
- `data/jeux/test-v2-fr.jsonl` : **20 questions en français**, mêmes proportions (10 / 4 / 4 / 2). Le français est la limite connue (Recall@5 de 0,75 sur seulement 8 questions, intervalle [0,38 ; 1,00]). Avec les 10 de test-v2, il y aura 30 questions françaises, dont 24 avec réponse : l'intervalle se resserre. Le jeu est séparé pour que test-v2 reste comparable à test-v1.

**Écriture.**

- **Par Claude, à partir du corpus seul.** Aucune question n'a été posée à l'assistant, et aucune ne le sera avant le gel. Limite à dire : l'auteur des questions connaît les faiblesses du système (français, questions à plusieurs passages). La répartition fixée à l'avance et la relecture humaine limitent le risque de choisir des questions trop faciles ou trop dures.
- **Thèmes neufs.** Les sources viennent surtout de pages qu'aucun jeu ne touchait : cgroups, Konnectivity, arrêt des nœuds, swap, journaux et métriques système, kubeconfig, noms, PID, Eviction API, scheduling gates, performance du scheduler, StatefulSet, VPA et HPA, volumes éphémères, snapshots, clonage, double pile, Gateway API, politiques de trafic, routage topologique, ClusterIP, RBAC, agrégation d'API, autoscaling des nœuds, gang scheduling, CPU manager, Windows.
- **Aucune source partagée** avec test-v1, retours-v1, ni entre test-v2 et test-v2-fr ; aucune section ne sert deux fois. Avec la calibration, une seule source de rechange est commune : « Taint based Evictions » (t2fr-02, pourquoi les Pods d'un DaemonSet restent sur un nœud NotReady), principale de cal-20. Un test le vérifie.
- **Sources de rechange** ajoutées quand une autre section dit la même chose : propriétaires entre namespaces (`garbage-collection.md`), IngressClass par défaut (`ingress.md`), canary (`replicationcontroller.md`), Pods statiques et Secrets (`secret.md`, `pods/_index.md`), unité « m » (`manage-resources-containers.md`), ReplicaSet et Deployment.
- **Absences vérifiées** dans les 1 836 sections du corpus pour les 14 questions `sans_reponse` : Alertmanager, Kompose, Kafka, Strimzi, Linkerd, JVM, etcdctl, Let's Encrypt, Fargate, GitLab, Airflow, Rancher, UFW, Hubble, MongoDB : aucune mention. Quasi-pièges : Slack (canal d'aide seulement), Java (versions compatibles cgroup v2, rien sur la mémoire), cert-manager (exemple de webhook), mTLS (pour etcd, pas entre services), Cilium (plugin réseau, pas Hubble), docker-compose (absent ; « compose » seulement au sens de « composer »).
- **Questions `ambigue`** : une prémisse fausse à corriger, comme dans test-v1 — ajouter une scheduling gate après création, l'API server qui « vérifie toujours » le certificat du kubelet, cgroup v1 « recommandé », un Secret dans un Pod statique, 400m d'ephemeral-storage « = 400 Mo », kubectl « compatible avec toutes les versions », la mise à jour progressive d'un ReplicaSet.

**Fiches de relecture** : `data/jeux/test-v2-relecture.md` et `data/jeux/test-v2-fr-relecture.md`, écrites par `scripts/fiche_relecture.py` (texte complet de chaque section, sans lancer l'assistant).

**Relecture et gel (12 décembre 2026).**

- **Réponses de référence** : revérifiées par Claude, phrase par phrase, contre le texte complet de leurs sources ; aucune correction.
- **Questions** : relecture courte par Olivia des 34 questions en français ou ambiguës (clarté, formulation naturelle), validées sans modification. Les 36 autres questions anglaises n'ont pas eu de relecture humaine séparée : c'est une limite, plus faible que pour test-v1.
- **Empreintes SHA-256**, vérifiées par `test_jeux_de_test_v2_geles` :
  - `test-v2.jsonl` : `a22f957f8188ba12d6b4a4dceef87e2086a12283c25897f14bb0161104b1119c`
  - `test-v2-fr.jsonl` : `1f07cf89efc2ce39d0e61f63eb184d87d7e622db1e9be3bf0d51e33e2520429b`

**Règles d'usage, fixées avant le gel.**

1. **Gel** après relecture : les empreintes SHA-256 des deux fichiers entrent dans les tests ; toute correction ensuite crée test-v3.
2. **Une seule exécution de bout en bout par version notée**, avec la configuration déjà choisie sur la calibration. Aucune décision ne se prend en lisant ses réponses ; une erreur de l'outil de mesure trouvée en les lisant est corrigée pour toutes les versions et signalée.
3. **Première note** : la v1.2 actuelle (`configs/default.yaml`), pour avoir un chiffre non biaisé de la version publiée. Notation par le juge, puis notation humaine à l'aveugle d'un échantillon, comme D38.

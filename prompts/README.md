# Prompts versionnés (EF21, décision D16)

Chaque version est un dossier qui contient deux fichiers :

- `systeme.txt` : les instructions données au LLM ;
- `gabarit.txt` : le message qui contient les passages et la question, avec les champs `{passages}`, `{question}` et `{langue_reponse}`.

**Une version publiée ne se modifie jamais.** Pour changer un prompt, on crée une nouvelle version (`p2`, `p3`…) et on la sélectionne avec `generation.version_prompt` dans la configuration. Chaque réponse journalisée enregistre la version et l'empreinte SHA-256 des deux fichiers : une modification accidentelle d'une version existante se voit immédiatement.

Les instructions sont rédigées en anglais : les petits modèles les suivent plus fidèlement. La langue de la réponse n'est pas laissée au modèle : le code détecte la langue de la question et le gabarit l'indique explicitement (`{langue_reponse}`).

| Version | Changement |
|---|---|
| p1 | Version initiale |
| p2 | Réponse brève (4 phrases au plus, sans introduction ni commentaire), commande toujours écrite en bloc de code, réponse entièrement dans la langue demandée (traduire au lieu de recopier), interdiction de répéter les règles, les passages ou les balises. Gabarit identique à p1. Défauts corrigés, observés en série 1 (13 novembre 2026) : réponses longues (génération ≈ la moitié de la latence), commande annoncée mais absente (gemma3:4b), phrases anglaises dans une réponse française (gemma3:4b), prompt recopié dans la réponse (granite4.2:3b) |
| p3 | Fidélité (D33) : chaque phrase ne dit que ce qu'un passage cité dit explicitement, près de sa formulation ; ne jamais attribuer à Y ce que le passage dit de X (un élément d'une liste est décrit séparément) ; pas de raisons, conditions, exemples ou conséquences absents du passage ; réponse partielle si les passages ne couvrent qu'une partie. Gabarit identique à p2. Défauts visés : fidélité 0,88 (test-v1), « Kubernetes is an add-on to run virtual machines » (retour d'utilisation, KubeVirt) |
| p4 | p3, avec la règle 3 renforcée (D34) : une citation à la fin de CHAQUE phrase, y compris la première, un oui/non ou une phrase de conclusion ; une phrase qu'on ne peut pas citer ne s'écrit pas ; prémisse contredite par les passages : le dire en une phrase citée, puis répondre. Défauts visés (D33) : 9 phrases justes sans citation avec p3, refus d'une question à prémisse fausse (cal-30) |

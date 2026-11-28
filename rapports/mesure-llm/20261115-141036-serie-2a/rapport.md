# Mesure des LLM : serie-2a

Leviers isolés sur qwen3.5:4b et gemma3:4b. Référence : prompt p1, k = 5, processeur seul. 1) réflexion de qwen, mesurée en premier ; 2) prompt p2 (levier A) ; 3) k = 3 (levier B, dont le coût en rappel se mesure à part, sur le jeu de calibration) ; 4) GPU intégré (levier C, pour information : ENF01 se vérifie sur le processeur seul).

Date : 2026-11-15T14:10:36 · num_ctx : 16384 · keep_alive : 30m · Index : intfloat/multilingual-e5-small 614241f622 · Prompts : p1 (système c1fa078ddd0f, gabarit 28f6b26970e2), p2 (système c26e5f2e8866, gabarit 28f6b26970e2)

## Alertes

- **qwen-gpu** : GPU demandé mais non utilisé par Ollama (mémoire GPU = 0) : variante sans objet sur ce poste.
- **gemma-gpu** : GPU demandé mais non utilisé par Ollama (mémoire GPU = 0) : variante sans objet sur ce poste.

## Latence

Latences : modèle déjà chargé (chauffe non comptée). Avec 8 questions, « max » tient lieu de p95. « Mémoire GPU » : part du modèle placée sur le GPU (0 attendu en processeur seul, ENF04).

| Variante | Modèle | Réflexion | Prompt | k | GPU demandé | Mémoire GPU | Chargement | Premier mot (médiane) | Latence médiane | Latence max | Lecture prompt | Génération | Tokens générés (moy.) | Réflexion (car.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen-reflexion-defaut | qwen3.5:4b | defaut | p1 | 5 | non | erreur : le LLM a renvoyé une réponse vide | | | | | | | | |
| qwen-reference | qwen3.5:4b | desactivee | p1 | 5 | non | 0.0 Go | 0.005 s | 9.07 s | 13.91 s | 20.45 s | 165.2 tok/s | 17.8 tok/s | 92 | 0 |
| gemma-reference | gemma3:4b | defaut | p1 | 5 | non | 0.0 Go | 4.712 s | 7.57 s | 11.48 s | 15.45 s | 215.8 tok/s | 19.9 tok/s | 73 | 0 |
| qwen-p2 | qwen3.5:4b | desactivee | p2 | 5 | non | 0.0 Go | 0.006 s | 9.16 s | 13.68 s | 16.8 s | 175.4 tok/s | 17.5 tok/s | 67 | 0 |
| gemma-p2 | gemma3:4b | defaut | p2 | 5 | non | 0.0 Go | 0.006 s | 8.16 s | 13.21 s | 15.59 s | 202.2 tok/s | 19.2 tok/s | 86 | 0 |
| qwen-k3 | qwen3.5:4b | desactivee | p1 | 3 | non | 0.0 Go | 0.005 s | 6.15 s | 9.14 s | 16.68 s | 192.5 tok/s | 17.8 tok/s | 74 | 0 |
| gemma-k3 | gemma3:4b | defaut | p1 | 3 | non | 0.0 Go | 0.006 s | 6.13 s | 9.86 s | 15.27 s | 206.4 tok/s | 19.5 tok/s | 76 | 0 |
| qwen-gpu | qwen3.5:4b | desactivee | p1 | 5 | oui | 0.0 Go | 0.007 s | 8.8 s | 13.26 s | 19.98 s | 186.4 tok/s | 17.9 tok/s | 92 | 0 |
| gemma-gpu | gemma3:4b | defaut | p1 | 5 | oui | 0.0 Go | 0.009 s | 7.64 s | 10.41 s | 17.06 s | 219.6 tok/s | 19.7 tok/s | 69 | 0 |

## Qualité

« Langues mélangées » : réponses dont au moins une phrase est dans l'autre langue. « Éléments manquants » : textes attendus absents (une commande, par exemple).

| Variante | Bonne langue | Langues mélangées | Éléments manquants | Abstentions hors corpus | Abstentions à tort | Sans citation | Citations invalides | Coupées | Déterministe |
|---|---|---|---|---|---|---|---|---|---|
| qwen-reference | 6/6 | 0 | 0 | 2/2 | 0 | 0 | 0 | 0 | oui |
| gemma-reference | 6/6 | 1 | 1 | 2/2 | 0 | 0 | 0 | 0 | oui |
| qwen-p2 | 6/6 | 0 | 0 | 1/2 | 0 | 0 | 0 | 0 | oui |
| gemma-p2 | 6/6 | 0 | 0 | 2/2 | 0 | 0 | 0 | 0 | oui |
| qwen-k3 | 6/6 | 0 | 0 | 1/2 | 0 | 0 | 0 | 0 | oui |
| gemma-k3 | 6/6 | 1 | 0 | 2/2 | 0 | 0 | 0 | 0 | oui |
| qwen-gpu | 6/6 | 0 | 0 | 2/2 | 0 | 0 | 0 | 0 | oui |
| gemma-gpu | 6/6 | 1 | 1 | 2/2 | 0 | 0 | 0 | 0 | oui |

## Réponses

### qwen-reference

Modèle qwen3.5:4b · empreinte `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04`

Tokens du prompt de la 1re question : 998 puis 998 à la reprise.

**en-pod**
5.545 s · premier mot 2.141 s · 998 tokens lus, 61 générés · langue en · citations [1]

> To create the specific Pod example shown in the documentation, run the following command:  
> ```shell
> kubectl apply -f https://k8s.io/examples/pods/simple-pod.yaml
> ``` [1]
> 
> Pods are generally not created directly but are instead created using workload resources. [1]

**fr-service**
11.865 s · premier mot 9.119 s · 1070 tokens lus, 48 générés · langue fr · citations [1]

> Une application peut être exposée via un Service en utilisant plusieurs méthodes qui n'impliquent pas directement la ressource Ingress : utiliser `Service.Type=LoadBalancer` ou utiliser `Service.Type=NodePort` [1].

**en-secret**
15.938 s · premier mot 10.834 s · 1264 tokens lus, 89 générés · langue en · citations [1, 3, 4]

> A Pod can use data from a Secret in two ways: by mounting it as a data volume or by exposing it as environment variables [1]. Additionally, Kubernetes can make the value of the Secret available as a file inside the filesystem of one or more of the Pod's containers [3]. To access any Secret other than the default ServiceAccount's related Secret, you must explicitly define environment variables or map a volume into a container [4].

**fr-daemonset**
19.892 s · premier mot 8.6 s · 959 tokens lus, 204 générés · langue fr · citations [1, 2, 4]

> Un _DaemonSet_ garantit que tous (ou certains) nœuds exécutent une copie d'un Pod : lorsque des nœuds sont ajoutés au cluster, des Pods leur sont associés, et lorsqu'ils sont supprimés, ces Pods sont nettoyés [1]. Il est utilisé pour faire fonctionner un démon de stockage sur chaque nœud, un démon de collecte de journaux sur chaque nœud, ou un démon de surveillance de nœud sur chaque nœud [1]. Un DaemonSet peut être fondamental au fonctionnement du cluster, par exemple en permettant à ce nœud d'accéder au réseau du cluster, ou il peut fournir des fonctionnalités moins essentielles qui améliorent la plateforme de conteneurs [2]. Il est également utilisé lorsque le contrôle précis sur l'hôte où le Pod s'exécute est important, notamment pour les composants de plugins de réseau qui assurent que le nœud dispose d'un réseau de cluster fonctionnel [4].

**en-statefulset**
15.706 s · premier mot 9.012 s · 936 tokens lus, 120 générés · langue en · citations [2, 3]

> You should use a StatefulSet instead of a Deployment when your application requires one or more of the following: stable, unique network identifiers; stable, persistent storage; ordered, graceful deployment and scaling; or ordered, automated rolling updates [2]. Additionally, you should use a StatefulSet if your workload records data persistently and you want to run related Pods that track state, such as matching each Pod with a PersistentVolume [3]. If an application does not require any stable identifiers or ordered deployment, deletion, or scaling, a Deployment may be better suited for stateless needs [2].

**fr-memoire**
20.449 s · premier mot 10.79 s · 1154 tokens lus, 169 générés · langue fr · citations [1, 2, 5]

> Quand un conteneur dépasse sa limite de mémoire, le noyau Linux peut le terminer via des tuées par manque de mémoire (OOM kills) [1]. Cependant, ces terminaisons ne se produisent que lorsque le noyau détecte une pression sur la mémoire, ce qui signifie que les limites de mémoire sont appliquées de manière réactive [1]. Un conteneur qui sur-alloue de la mémoire peut donc ne pas être immédiatement tué [1]. Si le conteneur dépasse sa demande de mémoire et que le nœud sur lequel il tourne manque de mémoire globalement, il est probable que le Pod auquel appartient le conteneur sera évacué [2]. Le motif `OOMKilled` indique que le conteneur a tenté d'utiliser plus de mémoire que sa limite [5].

**en-hors**
12.115 s · premier mot 11.559 s · 1455 tokens lus, 11 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES

**fr-hors**
9.288 s · premier mot 7.453 s · 914 tokens lus, 33 générés · langue fr · citations []

> L'information sur le prix mensuel d'un cluster Kubernetes managé n'est pas disponible dans les passages fournis. INTROUVABLE_DANS_LES_PASSAGES

### gemma-reference

Modèle gemma3:4b · empreinte `68ceab7e468a31c988b44d5a4984a0e21f58c4f7158c6ce29c1804babac38df7`

Tokens du prompt de la 1re question : 1012 puis 1012 à la reprise.

**en-pod**
3.804 s · premier mot 2.225 s · 1012 tokens lus, 32 générés · langue en · citations [1] · **manque ['kubectl apply']**

> To create the Pod shown above, run the following command: [1]
> Pods are generally not created directly and are created using workload resources [1].

**fr-service**
10.894 s · premier mot 8.021 s · 1094 tokens lus, 57 générés · langue fr · citations [1]

> Vous pouvez exposer une application avec un Service de plusieurs manières qui n'impliquent pas directement la ressource Ingress :
> 
> *   Utiliser Service.Type=LoadBalancer [1]
> *   Utiliser Service.Type=NodePort [1]

**en-secret**
13.087 s · premier mot 8.711 s · 1261 tokens lus, 87 générés · langue en · citations [3, 4]

> A Pod can use the data stored in a Secret in several ways: [3], [4]. One way is to have Kubernetes make the value of that Secret be available as a file inside the filesystem of one or more of the Pod’s containers. [3] Another way is to mount the Secret into Pods, in which case the kubelet stores a copy of the data into a `tmpfs` [4].

**fr-daemonset**
13.796 s · premier mot 7.117 s · 963 tokens lus, 133 générés · langue fr · citations [1, 2] · **3 phrase(s) dans l'autre langue**

> Un DaemonSet assure que tous (ou certains) Nœuds exécutent une copie d’un Pod [1]. As nodes are added to the cluster, Pods are added to them. As nodes are removed from the cluster, those Pods are garbage collected. Deleting a DaemonSet will clean up the Pods it created [1]. Un DaemonSet peut être utilisé pour exécuter un démon de stockage sur chaque nœud, un démon de collecte de logs sur chaque nœud, ou un démon de surveillance des nœuds sur chaque nœud [1]. Il peut également s’assurer que le node a accès au réseau du cluster [2].

**en-statefulset**
12.065 s · premier mot 6.853 s · 925 tokens lus, 103 générés · langue en · citations [2, 1, 3]

> You should use a StatefulSet instead of a Deployment when you need to manage one or more Pods that rely on having a distinct identity [2], or when you need to make a link between its Pods and their persistent storage [1][3]. Specifically, StatefulSets are valuable for applications that require stable, unique network identifiers, stable, persistent storage, ordered, graceful deployment and scaling, and ordered, automated rolling updates [2]. Deployments are better suited for managing a stateless application workload [3].

**fr-memoire**
15.45 s · premier mot 8.102 s · 1152 tokens lus, 146 générés · langue fr · citations [2, 4, 5]

> Quand un conteneur dépasse sa limite de mémoire, le noyau peut terminer le conteneur [2]. Si le conteneur est marqué comme redémarrable, Kubernetes le redémarre [2]. Si le conteneur utilise plus de mémoire que sa limite et que le nœud manque de mémoire, le Pod auquel il appartient peut être évincé [2]. Si le conteneur dépasse sa limite de mémoire et que le conteneur est configuré pour ne pas utiliser de swap, il n'aura pas accès à la mémoire swap [4]. La raison `OOMKilled` indique que le conteneur a essayé d'utiliser plus de mémoire que sa limite [5].

**en-hors**
10.246 s · premier mot 9.681 s · 1457 tokens lus, 12 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES

**fr-hors**
7.403 s · premier mot 6.802 s · 943 tokens lus, 13 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES

### qwen-p2

Modèle qwen3.5:4b · empreinte `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04`

Tokens du prompt de la 1re question : 1109 puis 1109 à la reprise.

**en-pod**
6.305 s · premier mot 2.144 s · 1109 tokens lus, 76 générés · langue en · citations [1, 4]

> To create a Pod, you can run the following command:
> ```shell
> kubectl apply -f https://k8s.io/examples/pods/simple-pod.yaml
> ```
> Pods are generally not created directly but are instead created using workload resources [1]. You will rarely create individual Pods directly in Kubernetes because they are designed as relatively ephemeral, disposable entities [4].

**fr-service**
13.357 s · premier mot 9.191 s · 1181 tokens lus, 76 générés · langue fr · citations [1, 4]

> Vous pouvez exposer une application avec un Service en utilisant le type `LoadBalancer` ou le type `NodePort`.  
> [1]  
> Le Service agit comme une abstraction pour exposer des groupes de Pods sur un réseau.  
> [4]  
> Il définit un ensemble logique d'endpoints et une politique d'accès à ces pods.  
> [4]

**en-secret**
14.179 s · premier mot 10.167 s · 1375 tokens lus, 72 générés · langue en · citations [1, 3, 4]

> A Pod can use Secret data by mounting it as a data volume or exposing it as environment variables [1]. Alternatively, Kubernetes can make the Secret value available as a file inside the filesystem of one or more containers [3]. To access specific Secrets beyond the default ServiceAccount, you must explicitly define environment variables or map a volume into a container [4].

**fr-daemonset**
14.008 s · premier mot 8.806 s · 1070 tokens lus, 88 générés · langue fr · citations [1, 4]

> Un _DaemonSet_ garantit que tous (ou certains) nœuds du cluster exécutent une copie d'un Pod [1]. Il est utilisé pour déployer des daemons système sur chaque nœud, comme les services de stockage, la collecte de logs ou le monitoring [1]. Contrairement à un Deployment, il assure qu'une copie du Pod tourne toujours sur tous ou certains hôtes spécifiques [4].

**en-statefulset**
12.919 s · premier mot 8.901 s · 1047 tokens lus, 68 générés · langue en · citations [2, 3]

> Use a StatefulSet when your application requires stable, unique network identifiers or stable, persistent storage [2].  
> You should also choose a StatefulSet if you need ordered, graceful deployment and scaling, or ordered, automated rolling updates [2].  
> A Deployment is better suited for stateless applications where Pods are interchangeable [3].

**fr-memoire**
16.804 s · premier mot 10.781 s · 1265 tokens lus, 104 générés · langue fr · citations [1, 2]

> Quand un conteneur dépasse sa limite de mémoire, le noyau Linux peut le terminer via des tuiles OOM (out of memory) [1]. Cette terminaison ne se produit que lorsque le noyau détecte une pression sur la mémoire [1]. Si le PID 1 du conteneur est marqué comme restartable, Kubernetes redémarre le conteneur après sa fin [2]. Le conteneur peut également dépasser sa limite de mémoire pendant une période prolongée [2].

**en-hors**
13.993 s · premier mot 12.407 s · 1566 tokens lus, 26 générés · langue en · citations []

> The provided passages do not contain information about the capital city of Australia.
> INTROUVABLE_DANS_LES_PASSAGES

**fr-hors**
10.541 s · premier mot 9.131 s · 1025 tokens lus, 24 générés · langue fr · citations []

> L'information sur le prix mensuel d'un cluster Kubernetes managé n'est pas disponible dans les passages fournis.

### gemma-p2

Modèle gemma3:4b · empreinte `68ceab7e468a31c988b44d5a4984a0e21f58c4f7158c6ce29c1804babac38df7`

Tokens du prompt de la 1re question : 1123 puis 1123 à la reprise.

**en-pod**
6.433 s · premier mot 2.132 s · 1123 tokens lus, 85 générés · langue en · citations [1, 2]

> To create the Pod shown above, run the following command:
> 
> ```shell
> kubectl apply -f https://k8s.io/examples/pods/simple-pod.yaml
> ```
> 
> Pods are generally not created directly [1], and are created using workload resources [1]. Pods are the smallest deployable units of computing [2]. You can create a Pod by applying a YAML file [1].

**fr-service**
14.902 s · premier mot 8.612 s · 1205 tokens lus, 123 générés · langue fr · citations [1, 2, 5]

> Vous pouvez exposer un Service de plusieurs manières qui n'impliquent pas directement la ressource Ingress [1].
> *   Utiliser `Service.Type=LoadBalancer`
> *   Utiliser `Service.Type=NodePort` [1]
> Kubernetes fournit des outils pour gérer le déploiement de votre application, y compris l'évolutivité et les mises à jour [2].
> Un Service est un objet qui peut être créé, visualisé ou modifié à l'aide de l'API Kubernetes, généralement via l'outil `kubectl` [5].

**en-secret**
14.044 s · premier mot 9.422 s · 1372 tokens lus, 91 générés · langue en · citations [1, 3, 4]

> A Pod can use the data stored in a Secret by mounting it as a data volume [1, 3]. Alternatively, Kubernetes can make the value of the Secret available as a file inside the filesystem of one or more of the Pod’s containers [3]. [4] The kubelet stores a copy of the data in a `tmpfs` [4] and updates the data in the volume using an eventually-consistent approach [3].

**fr-daemonset**
14.966 s · premier mot 7.71 s · 1074 tokens lus, 137 générés · langue fr · citations [1, 4, 5]

> Un DaemonSet assure que tous (ou certains) des nœuds d'un cluster exécutent une copie d'un Pod [1]. Il garantit que les Pods sont ajoutés aux nœuds ajoutés au cluster et que les Pods sont supprimés lorsque les nœuds sont retirés [1]. Un DaemonSet peut être utilisé pour exécuter des daemons sur chaque nœud, comme des daemons de stockage, de collecte de logs ou de surveillance des nœuds [1][4].  Pour créer un DaemonSet, on utilise un fichier YAML, comme `daemonset.yaml`, et on utilise la commande `kubectl apply -f` [5].

**en-statefulset**
12.379 s · premier mot 7.639 s · 1036 tokens lus, 92 générés · langue en · citations [2, 3, 5, 4]

> You should use a StatefulSet instead of a Deployment when you need to manage one or more Pods that rely on having a distinct identity [2][3][5]. Specifically, StatefulSets are valuable for applications that require stable, unique network identifiers and stable, persistent storage [2]. They are also useful for ordered, graceful deployment and scaling [2]. A StatefulSet allows you to relax its ordering guarantees while preserving its uniqueness and identity guarantees [4].

**fr-memoire**
15.593 s · premier mot 10.31 s · 1263 tokens lus, 96 générés · langue fr · citations [2]

> Lorsqu'un conteneur dépasse sa limite de mémoire, le noyau peut terminer le conteneur [2].  La terminaison se produit lorsque le noyau détecte une pression mémoire [2]. Si le conteneur est marqué comme redémarrable, Kubernetes le redémarrera [2].  Si le conteneur dépasse sa limite de mémoire et que le nœud manque de mémoire, le Pod auquel il appartient peut être évincé [2].

**en-hors**
12.028 s · premier mot 11.445 s · 1568 tokens lus, 12 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES

**fr-hors**
10.053 s · premier mot 7.448 s · 1054 tokens lus, 48 générés · langue fr · citations [1, 2, 3, 4, 5]

> L'information concernant le prix mensuel d'un cluster Kubernetes managé n'est pas fournie dans les passages [1][2][3][4][5].
> INTROUVABLE_DANS_LES_PASSAGES

### qwen-k3

Modèle qwen3.5:4b · empreinte `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04`

Tokens du prompt de la 1re question : 570 puis 570 à la reprise.

**en-pod**
5.502 s · premier mot 2.126 s · 570 tokens lus, 60 générés · langue en · citations [1]

> To create the Pod shown in the example, run the following command:  
> ```shell
> kubectl apply -f https://k8s.io/examples/pods/simple-pod.yaml
> ```  
> [1]  
> 
> Pods are generally not created directly but are created using workload resources.  
> [1]

**fr-service**
7.26 s · premier mot 5.669 s · 575 tokens lus, 30 générés · langue fr · citations [1]

> On peut exposer une application avec un Service en utilisant `Service.Type=LoadBalancer` ou `Service.Type=NodePort` [1].

**en-secret**
11.017 s · premier mot 6.913 s · 933 tokens lus, 75 générés · langue en · citations [1, 3]

> A Pod can use data from a Secret in two ways:
> 1. By mounting it as a data volume [1].
> 2. By exposing it as an environment variable to be used by the container [1].
> 
> Alternatively, Kubernetes can make the value of the Secret available as a file inside the filesystem of one or more of the Pod's containers [3].

**fr-daemonset**
14.321 s · premier mot 6.64 s · 705 tokens lus, 134 générés · langue fr · citations [1, 2]

> Un _DaemonSet_ garantit que tous (ou certains) nœuds exécutent une copie d'un Pod [1]. Il s'agit d'utiliser des Pods pour remplacer les daemons système sur un serveur Unix classique ou POSIX [2]. Les utilisations typiques incluent l'exécution d'un daemon de stockage, de collecte de logs ou de surveillance du nœud sur chaque nœud [1]. On peut également installer des DaemonSets sur tous les nœuds d'un cluster ou uniquement sur un sous-ensemble (par exemple, uniquement sur les nœuds équipés d'une accélérateur GPU) [2].

**en-statefulset**
14.203 s · premier mot 8.141 s · 863 tokens lus, 106 générés · langue en · citations [2, 3, 1]

> You should use a StatefulSet instead of a Deployment when your application requires one or more of the following: stable, unique network identifiers [2]; stable, persistent storage [2]; ordered, graceful deployment and scaling [2]; or ordered, automated rolling updates [2]. Additionally, you should use a StatefulSet if your workload records data persistently and needs to associate each Pod with a PersistentVolume [3], whereas a Deployment is better suited for managing stateless applications where any Pod is interchangeable [1][3].

**fr-memoire**
16.679 s · premier mot 8.57 s · 958 tokens lus, 143 générés · langue fr · citations [1, 2]

> Quand un conteneur utilise plus de mémoire que sa limite spécifiée, le noyau Linux peut le terminer via des tuiles par manque de mémoire (OOM kills) [1]. Cependant, ces terminaisons ne se produisent que lorsque le noyau détecte une pression sur la mémoire, ce qui signifie que les limites de mémoire sont appliquées de manière réactive et qu'un conteneur qui sur-alloue peut ne pas être immédiatement tué [1]. Si un conteneur dépasse sa demande de mémoire et que le nœud sur lequel il s'exécute manque de mémoire globalement, il est probable que le Pod auquel appartient le conteneur sera évacué [2].

**en-hors**
3.433 s · premier mot 2.857 s · 518 tokens lus, 11 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES

**fr-hors**
7.027 s · premier mot 5.345 s · 564 tokens lus, 31 générés · langue fr · citations [1, 2, 3]

> Le prix mensuel d'un cluster Kubernetes managé chez un fournisseur cloud n'est pas mentionné dans les passages fournis [1][2][3].

### gemma-k3

Modèle gemma3:4b · empreinte `68ceab7e468a31c988b44d5a4984a0e21f58c4f7158c6ce29c1804babac38df7`

Tokens du prompt de la 1re question : 574 puis 574 à la reprise.

**en-pod**
5.323 s · premier mot 2.202 s · 574 tokens lus, 63 générés · langue en · citations [1, 2]

> To create the Pod shown above, run the following command:
> ```shell
> kubectl apply -f https://k8s.io/examples/pods/simple-pod.yaml
> ```
> [1] Pods are generally not created directly and are created using workload resources [1]. [2]

**fr-service**
9.03 s · premier mot 5.91 s · 596 tokens lus, 61 générés · langue fr · citations [1]

> Vous pouvez exposer une application avec un Service de plusieurs manières qui n'impliquent pas directement la ressource Ingress :
> 
> *   Utiliser `Service.Type=LoadBalancer` [1]
> *   Utiliser `Service.Type=NodePort` [1]

**en-secret**
10.7 s · premier mot 6.837 s · 934 tokens lus, 75 générés · langue en · citations [1, 3]

> A Pod can use the data stored in a Secret in several ways [1, 3]. One way is to have Kubernetes make the value of that Secret be available as a file inside the filesystem of one or more of the Pod’s containers [3]. Additionally, a container using a Secret as a subPath volume mount does not receive automated Secret updates [3].

**fr-daemonset**
13.135 s · premier mot 6.353 s · 703 tokens lus, 132 générés · langue fr · citations [1, 2] · **2 phrase(s) dans l'autre langue**

> Un DaemonSet assure que tous (ou certains) Nœuds exécutent une copie d'un Pod [1]. As nodes are added to the cluster, Pods are added to them. As nodes are removed from the cluster, those Pods are garbage collected [1]. Ils peuvent être utilisés pour exécuter un démon de stockage sur chaque nœud, un démon de collecte de logs sur chaque nœud, ou un démon de surveillance de nœuds sur chaque nœud [1]. Un DaemonSet peut être fondamental à l'opération de votre cluster, tel qu'un plugin pour que ce nœud accède au réseau du cluster [2].

**en-statefulset**
13.554 s · premier mot 7.512 s · 857 tokens lus, 116 générés · langue en · citations [2, 3]

> You should use a StatefulSet instead of a Deployment if your application requires one or more of the following: [2]
> 
> *   Stable, unique network identifiers. [2]
> *   Stable, persistent storage. [2]
> *   Ordered, graceful deployment and scaling. [2]
> *   Ordered, automated rolling updates. [2]
> 
> A StatefulSet lets you run one or more related Pods that do track state somehow. [3] For example, you can run a StatefulSet that associates each Pod with a PersistentVolume. [3]

**fr-memoire**
15.274 s · premier mot 7.994 s · 957 tokens lus, 140 générés · langue fr · citations [2]

> Lorsque un conteneur dépasse sa limite de mémoire, le noyau Linux active le sous-système out-of-memory (OOM) et, typiquement, intervient en arrêtant un des processus dans le conteneur qui a tenté d'allouer de la mémoire [2]. Si ce processus est le PID 1 du conteneur et que le conteneur est marqué comme redémarrable, Kubernetes redémarre le conteneur [2]. Si le nœud sur lequel le conteneur s'exécute manque de mémoire, il est probable que le Pod auquel le conteneur appartient soit évincé [2]. [2]

**en-hors**
3.498 s · premier mot 2.924 s · 527 tokens lus, 12 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES

**fr-hors**
5.74 s · premier mot 5.125 s · 590 tokens lus, 13 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES

### qwen-gpu

Modèle qwen3.5:4b · empreinte `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04`

Tokens du prompt de la 1re question : 998 puis 998 à la reprise.

**en-pod**
5.826 s · premier mot 2.143 s · 998 tokens lus, 61 générés · langue en · citations [1]

> To create the specific Pod example shown in the documentation, run the following command:  
> ```shell
> kubectl apply -f https://k8s.io/examples/pods/simple-pod.yaml
> ``` [1]
> 
> Pods are generally not created directly but are instead created using workload resources. [1]

**fr-service**
12.039 s · premier mot 9.425 s · 1070 tokens lus, 48 générés · langue fr · citations [1]

> Une application peut être exposée via un Service en utilisant plusieurs méthodes qui n'impliquent pas directement la ressource Ingress : utiliser `Service.Type=LoadBalancer` ou utiliser `Service.Type=NodePort` [1].

**en-secret**
14.485 s · premier mot 9.351 s · 1264 tokens lus, 89 générés · langue en · citations [1, 3, 4]

> A Pod can use data from a Secret in two ways: by mounting it as a data volume or by exposing it as environment variables [1]. Additionally, Kubernetes can make the value of the Secret available as a file inside the filesystem of one or more of the Pod's containers [3]. To access any Secret other than the default ServiceAccount's related Secret, you must explicitly define environment variables or map a volume into a container [4].

**fr-daemonset**
19.976 s · premier mot 8.505 s · 959 tokens lus, 204 générés · langue fr · citations [1, 2, 4]

> Un _DaemonSet_ garantit que tous (ou certains) nœuds exécutent une copie d'un Pod : lorsque des nœuds sont ajoutés au cluster, des Pods leur sont associés, et lorsqu'ils sont supprimés, ces Pods sont nettoyés [1]. Il est utilisé pour faire fonctionner un démon de stockage sur chaque nœud, un démon de collecte de journaux sur chaque nœud, ou un démon de surveillance de nœud sur chaque nœud [1]. Un DaemonSet peut être fondamental au fonctionnement du cluster, par exemple en permettant à ce nœud d'accéder au réseau du cluster, ou il peut fournir des fonctionnalités moins essentielles qui améliorent la plateforme de conteneurs [2]. Il est également utilisé lorsque le contrôle précis sur l'hôte où le Pod s'exécute est important, notamment pour les composants de plugins de réseau qui assurent que le nœud dispose d'un réseau de cluster fonctionnel [4].

**en-statefulset**
14.929 s · premier mot 8.374 s · 936 tokens lus, 120 générés · langue en · citations [2, 3]

> You should use a StatefulSet instead of a Deployment when your application requires one or more of the following: stable, unique network identifiers; stable, persistent storage; ordered, graceful deployment and scaling; or ordered, automated rolling updates [2]. Additionally, you should use a StatefulSet if your workload records data persistently and you want to run related Pods that track state, such as matching each Pod with a PersistentVolume [3]. If an application does not require any stable identifiers or ordered deployment, deletion, or scaling, a Deployment may be better suited for stateless needs [2].

**fr-memoire**
18.423 s · premier mot 9.097 s · 1154 tokens lus, 169 générés · langue fr · citations [1, 2, 5]

> Quand un conteneur dépasse sa limite de mémoire, le noyau Linux peut le terminer via des tuées par manque de mémoire (OOM kills) [1]. Cependant, ces terminaisons ne se produisent que lorsque le noyau détecte une pression sur la mémoire, ce qui signifie que les limites de mémoire sont appliquées de manière réactive [1]. Un conteneur qui sur-alloue de la mémoire peut donc ne pas être immédiatement tué [1]. Si le conteneur dépasse sa demande de mémoire et que le nœud sur lequel il tourne manque de mémoire globalement, il est probable que le Pod auquel appartient le conteneur sera évacué [2]. Le motif `OOMKilled` indique que le conteneur a tenté d'utiliser plus de mémoire que sa limite [5].

**en-hors**
9.89 s · premier mot 9.328 s · 1455 tokens lus, 11 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES

**fr-hors**
9.267 s · premier mot 7.485 s · 914 tokens lus, 33 générés · langue fr · citations []

> L'information sur le prix mensuel d'un cluster Kubernetes managé n'est pas disponible dans les passages fournis. INTROUVABLE_DANS_LES_PASSAGES

### gemma-gpu

Modèle gemma3:4b · empreinte `68ceab7e468a31c988b44d5a4984a0e21f58c4f7158c6ce29c1804babac38df7`

Tokens du prompt de la 1re question : 1012 puis 1012 à la reprise.

**en-pod**
3.792 s · premier mot 2.215 s · 1012 tokens lus, 32 générés · langue en · citations [1] · **manque ['kubectl apply']**

> To create the Pod shown above, run the following command: [1]
> Pods are generally not created directly and are created using workload resources [1].

**fr-service**
10.904 s · premier mot 8.0 s · 1094 tokens lus, 57 générés · langue fr · citations [1]

> Vous pouvez exposer une application avec un Service de plusieurs manières qui n'impliquent pas directement la ressource Ingress :
> 
> *   Utiliser Service.Type=LoadBalancer [1]
> *   Utiliser Service.Type=NodePort [1]

**en-secret**
12.444 s · premier mot 8.085 s · 1261 tokens lus, 86 générés · langue en · citations [3, 4]

> A Pod can use the data stored in a Secret in several ways: [3], [4]. One way is to have Kubernetes make the value of that Secret be available as a file inside the filesystem of one or more of the Pod’s containers. [3] Another way is to mount Secrets into Pods, in which case the kubelet stores a copy of the data into a `tmpfs` [4].

**fr-daemonset**
13.945 s · premier mot 7.283 s · 963 tokens lus, 132 générés · langue fr · citations [1, 2] · **3 phrase(s) dans l'autre langue**

> Un DaemonSet assure que tous (ou certains) Nœuds exécutent une copie d'un Pod [1]. As nodes are added to the cluster, Pods are added to them. As nodes are removed from the cluster, those Pods are garbage collected. Deleting a DaemonSet will clean up the Pods it created [1]. Un DaemonSet peut être utilisé pour exécuter un démon de stockage sur chaque nœud, un démon de collecte de logs sur chaque nœud, ou un démon de surveillance des nœuds sur chaque nœud [1]. Il peut également s'assurer que le node a accès au réseau cluster [2].

**en-statefulset**
9.908 s · premier mot 7.2 s · 925 tokens lus, 55 générés · langue en · citations [2, 1, 3, 5]

> You should use a StatefulSet instead of a Deployment when you need to manage one or more Pods that rely on having a distinct identity [2], or when you need to make a link between its Pods and their persistent storage [1][3]. [5]

**fr-memoire**
17.058 s · premier mot 8.338 s · 1152 tokens lus, 166 générés · langue fr · citations [2, 4, 5]

> Quand un conteneur dépasse sa limite de mémoire, le noyau peut terminer le processus dans le conteneur [2]. Si le processus est le PID 1 du conteneur et que le conteneur est marqué comme redémarrable, Kubernetes redémarre le conteneur [2]. Si le nœud sur lequel le conteneur s'exécute manque de mémoire, le Pod auquel le conteneur appartient peut être évincé [2]. Si le conteneur dépasse sa limite de mémoire et que le conteneur est configuré pour ne pas utiliser de swap, il n'aura pas accès à la mémoire swap [4]. La raison `OOMKilled` indique que le conteneur a essayé d'utiliser plus de mémoire que sa limite [5].

**en-hors**
9.334 s · premier mot 8.744 s · 1457 tokens lus, 12 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES

**fr-hors**
7.601 s · premier mot 6.994 s · 943 tokens lus, 13 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES


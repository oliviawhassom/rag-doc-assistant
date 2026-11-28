# Mesure des LLM : serie-2b

Combinaison retenue après la série 2a : prompt p2, k = 5, processeur seul, sur qwen3.5:4b (réflexion désactivée) et gemma3:4b. 38 questions : les 8 de mesure et les 30 du jeu de calibration v1. Sert à choisir le modèle et à fixer ENF01.

Date : 2026-11-28T15:55:29 · num_ctx : 16384 · keep_alive : 30m · Index : intfloat/multilingual-e5-small 614241f622 · Prompts : p2 (système c26e5f2e8866, gabarit 28f6b26970e2)

Questions : 38, soit les 8 questions de mesure et le(s) jeu(x) calibration-v1 (SHA-256 `45106695ab0e`).

## Latence

Latences : modèle déjà chargé (chauffe non comptée). p95 : temps sous lequel se trouvent 95 % des réponses (ENF01) ; avec 8 questions, c'est le maximum. « Mémoire GPU » : part du modèle placée sur le GPU (0 attendu en processeur seul, ENF04).

| Variante | Modèle | Réflexion | Prompt | k | GPU demandé | Mémoire GPU | Chargement | Questions | Premier mot (médiane) | Latence médiane | Latence p95 | Latence max | Lecture prompt | Génération | Tokens générés (moy.) | Réflexion (car.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen-p2-k5 | qwen3.5:4b | desactivee | p2 | 5 | non | 0.0 Go | 7.249 s | 38 | 10.96 s | 15.42 s | 19.34 s | 19.9 s | 148.5 tok/s | 16.7 tok/s | 69 | 0 |
| gemma-p2-k5 | gemma3:4b | defaut | p2 | 5 | non | 0.0 Go | 0.009 s | 38 | 9.31 s | 13.24 s | 16.72 s | 17.95 s | 187.8 tok/s | 18.8 tok/s | 75 | 0 |

## Qualité

« Langues mélangées » : réponses dont au moins une phrase est dans l'autre langue. « Éléments manquants » : textes attendus absents (une commande, par exemple). « Abstentions implicites » : réponses qui disent que l'information manque sans écrire le marqueur ; le module 4b ne les reconnaîtrait pas.

| Variante | Bonne langue | Langues mélangées | Éléments manquants | Abstentions hors corpus | Abstentions à tort | Abstentions implicites | Sans citation | Citations invalides | Coupées | Déterministe |
|---|---|---|---|---|---|---|---|---|---|---|
| qwen-p2-k5 | 30/30 | 0 | 0 | 7/8 | 1 | 2 | 1 | 0 | 0 | oui |
| gemma-p2-k5 | 30/30 | 0 | 0 | 2/8 | 0 | 1 | 0 | 0 | 0 | oui |

## Réponses

### qwen-p2-k5

Modèle qwen3.5:4b · empreinte `d8b0f5e9760cd1682034f292d7ef72ec46f432149be0df7574bf2d6e92e38c04`

Tokens du prompt de la 1re question : 1109 puis 1109 à la reprise.

**en-pod**

*How do I create a Pod?*

7.126 s · premier mot 2.181 s · 1109 tokens lus, 76 générés · langue en · citations [1, 4]

> To create a Pod, you can run the following command:
> ```shell
> kubectl apply -f https://k8s.io/examples/pods/simple-pod.yaml
> ```
> Pods are generally not created directly but are instead created using workload resources [1]. You will rarely create individual Pods directly in Kubernetes because they are designed as relatively ephemeral, disposable entities [4].

**fr-service**

*Comment exposer une application avec un Service ?*

17.158 s · premier mot 12.3 s · 1181 tokens lus, 76 générés · langue fr · citations [1, 4]

> Vous pouvez exposer une application avec un Service en utilisant le type `LoadBalancer` ou le type `NodePort`.  
> [1]  
> Le Service agit comme une abstraction pour exposer des groupes de Pods sur un réseau.  
> [4]  
> Il définit un ensemble logique d'endpoints et une politique d'accès à ces pods.  
> [4]

**en-secret**

*How can a Pod use the data stored in a Secret?*

17.093 s · premier mot 12.443 s · 1375 tokens lus, 72 générés · langue en · citations [1, 3, 4]

> A Pod can use Secret data by mounting it as a data volume or exposing it as environment variables [1]. Alternatively, Kubernetes can make the Secret value available as a file inside the filesystem of one or more containers [3]. To access specific Secrets beyond the default ServiceAccount, you must explicitly define environment variables or map a volume into a container [4].

**fr-daemonset**

*À quoi sert un DaemonSet ?*

17.096 s · premier mot 11.348 s · 1070 tokens lus, 88 générés · langue fr · citations [1, 4]

> Un _DaemonSet_ garantit que tous (ou certains) nœuds du cluster exécutent une copie d'un Pod [1]. Il est utilisé pour déployer des daemons système sur chaque nœud, comme les services de stockage, la collecte de logs ou le monitoring [1]. Contrairement à un Deployment, il assure qu'une copie du Pod tourne toujours sur tous ou certains hôtes spécifiques [4].

**en-statefulset**

*When should I use a StatefulSet instead of a Deployment?*

15.116 s · premier mot 10.83 s · 1047 tokens lus, 68 générés · langue en · citations [2, 3]

> Use a StatefulSet when your application requires stable, unique network identifiers or stable, persistent storage [2].  
> You should also choose a StatefulSet if you need ordered, graceful deployment and scaling, or ordered, automated rolling updates [2].  
> A Deployment is better suited for stateless applications where Pods are interchangeable [3].

**fr-memoire**

*Que se passe-t-il quand un conteneur dépasse sa limite de mémoire ?*

18.782 s · premier mot 12.524 s · 1265 tokens lus, 104 générés · langue fr · citations [1, 2]

> Quand un conteneur dépasse sa limite de mémoire, le noyau Linux peut le terminer via des tuiles OOM (out of memory) [1]. Cette terminaison ne se produit que lorsque le noyau détecte une pression sur la mémoire [1]. Si le PID 1 du conteneur est marqué comme restartable, Kubernetes redémarre le conteneur après sa fin [2]. Le conteneur peut également dépasser sa limite de mémoire pendant une période prolongée [2].

**en-hors**

*What is the capital city of Australia?*

13.692 s · premier mot 12.211 s · 1566 tokens lus, 26 générés · langue en · citations []

> The provided passages do not contain information about the capital city of Australia.
> INTROUVABLE_DANS_LES_PASSAGES

**fr-hors**

*Quel est le prix mensuel d'un cluster Kubernetes managé chez un fournisseur cloud ?*

9.957 s · premier mot 8.554 s · 1025 tokens lus, 24 générés · langue fr · citations [] · **abstention sans marqueur**

> L'information sur le prix mensuel d'un cluster Kubernetes managé n'est pas disponible dans les passages fournis.

**cal-01**

*What does the Forbid concurrency policy do in a CronJob?*

17.18 s · premier mot 13.238 s · 1578 tokens lus, 69 générés · langue en · citations [1]

> The `Forbid` concurrency policy prevents concurrent runs of Jobs created by the same CronJob [1]. If a new Job run is scheduled while a previous one is still running, the CronJob skips the new run [1]. However, if the previous Job finishes before the new schedule time, a new run may still occur [1].

**cal-02**

*What is the default value of backoffLimit for a Job?*

17.704 s · premier mot 13.396 s · 1560 tokens lus, 71 générés · langue en · citations [4]

> The default value of `backoffLimit` for a Job is 6 [4]. This limit specifies the number of retries before the Job is considered failed [4]. If `.spec.backoffLimitPerIndex` is specified instead, then `.spec.backoffLimit` defaults to 2147483647 [4].

**cal-03**

*Comment faire supprimer automatiquement un Job terminé au bout d'un certain temps ?*

18.365 s · premier mot 10.947 s · 1392 tokens lus, 121 générés · langue fr · citations [1, 2]

> Pour supprimer automatiquement un Job terminé après un délai, vous devez spécifier le champ `.spec.ttlSecondsAfterFinished` dans le manifeste du Job [1]. Le contrôleur TTL-after-finished supprime alors le Job et ses objets dépendants une fois que le temps d'expiration est écoulé [2]. Vous pouvez également utiliser un webhook mutant pour définir ce champ dynamiquement au moment de la création ou après la fin du Job [1]. Si vous préférez, vous pouvez écrire votre propre contrôleur pour gérer cette suppression selon des sélecteurs spécifiques [1].

**cal-04**

*What is the default maxSurge of a Deployment rolling update?*

13.949 s · premier mot 10.38 s · 1396 tokens lus, 63 générés · langue en · citations [1]

> The default value for `.spec.strategy.rollingUpdate.maxSurge` is 25% [1]. This percentage is calculated from the desired number of Pods by rounding up [1]. The absolute number derived from this percentage cannot be 0 if `maxUnavailable` is set to 0 [1].

**cal-05**

*What conditions must a Pod meet to be in the Guaranteed QoS class?*

14.378 s · premier mot 7.976 s · 1075 tokens lus, 112 générés · langue en · citations [1]

> To be classified as `Guaranteed`, every Container in the Pod must have both a memory limit and a memory request greater than zero [1]. Additionally, for every Container, the memory limit must equal the memory request [1]. Every Container must also have both a CPU limit and a CPU request greater than zero [1], with the CPU limit equaling the CPU request [1]. If the Pod uses Pod-level resources instead, it must have matching Pod-level memory limits and requests, as well as matching Pod-level CPU limits and requests [1].

**cal-06**

*Quand un nœud manque de ressources, dans quel ordre les Pods sont-ils évincés selon leur classe de qualité de service ?*

11.597 s · premier mot 8.812 s · 997 tokens lus, 45 générés · langue fr · citations [2]

> Lorsqu'un nœud manque de ressources, Kubernetes évicte d'abord les Pods `BestEffort`, puis les Pods `Burstable`, et enfin les Pods `Guaranteed` [2].

**cal-07**

*What happens when a liveness probe fails repeatedly?*

17.712 s · premier mot 11.66 s · 1322 tokens lus, 89 générés · langue en · citations [1, 5, 2]

> If a container fails its liveness probe more times than the configured tolerance, the kubelet restarts that container [1]. For liveness and startup probes, a failure results in the kubelet killing the container and subjecting it to its restart policy [5]. If you want the container to be killed and restarted when a probe fails, you must specify a `restartPolicy` of `Always` or `OnFailure` [2].

**cal-08**

*Which namespaces exist in a new Kubernetes cluster?*

16.526 s · premier mot 8.937 s · 1015 tokens lus, 120 générés · langue en · citations [1, 4]

> A new Kubernetes cluster starts with four initial namespaces: `default`, `kube-node-lease`, `kube-public`, and `kube-system` [1]. These namespaces are listed as active when you run `kubectl get namespace` [4]. The `default` namespace allows immediate use of the cluster without prior creation [1]. The `kube-node-lease` namespace holds Lease objects for node heartbeats [1]. The `kube-public` namespace is readable by all clients, including unauthenticated ones [1]. The `kube-system` namespace contains objects created by the Kubernetes system [1].

**cal-09**

*How long can the name part of a label key be?*

13.872 s · premier mot 11.076 s · 1238 tokens lus, 47 générés · langue en · citations [1]

> The name segment of a label key must be 63 characters or less [1]. It must begin and end with an alphanumeric character and can contain dashes, underscores, dots, and alphanumerics between them [1].

**cal-10**

*Which effects can a node taint have?*

19.899 s · premier mot 15.591 s · 1510 tokens lus, 71 générés · langue en · citations [1, 3, 2]

> Node taints can have the following effects: `NoSchedule`, `NoExecute`, and `None` [1][3]. The `None` effect is ignored by the scheduler and eviction controller [3]. When a taint with the `NoExecute` effect is added, pods that do not tolerate it are evicted immediately [2].

**cal-11**

*Que devient un PersistentVolume en reclaim policy Retain quand on supprime son PersistentVolumeClaim ?*

15.797 s · premier mot 10.858 s · 1083 tokens lus, 83 générés · langue fr · citations [1]

> Lorsqu'un PersistentVolumeClaim est supprimé avec une politique de réclamation `Retain`, le PersistentVolume existe toujours et reste considéré comme "libéré" [1]. Les données du précédent demandeur restent sur le volume, ce qui empêche son utilisation par une autre demande [1]. Un administrateur doit alors manuellement nettoyer les données et supprimer l'actif de stockage associé [1].

**cal-12**

*Is the data in an emptyDir volume lost when a container crashes?*

17.561 s · premier mot 13.97 s · 1302 tokens lus, 63 générés · langue en · citations [1]

> No, the data in an `emptyDir` volume is not lost when a container crashes [1]. A container crashing does not remove a Pod from a node, so the data remains safe across such events [1]. The data is only deleted permanently when the Pod itself is removed from a node [1].

**cal-13**

*How much data can a ConfigMap hold at most?*

13.81 s · premier mot 11.528 s · 1416 tokens lus, 40 générés · langue en · citations [3]

> A ConfigMap cannot hold more than 1 MiB of data [3]. If settings exceed this limit, you should consider mounting a volume or using a separate database or file service [3].

**cal-14**

*What image pull policy is used by default when the image tag is :latest?*

16.243 s · premier mot 11.49 s · 1392 tokens lus, 81 générés · langue en · citations [2, 5]

> When the `imagePullPolicy` field is omitted and the image tag is `:latest`, the policy is automatically set to `Always` [2]. This also applies if the `imagePullPolicy` field is omitted and no tag is specified [2]. To ensure a forced pull, you can either set the policy explicitly or omit the field while using the `:latest` tag [5].

**cal-15**

*By default, is a Pod isolated for incoming and outgoing traffic?*

15.192 s · premier mot 12.017 s · 1450 tokens lus, 56 générés · langue en · citations [4, 2]

> By default, a pod is not isolated for incoming traffic [4].
> By default, a pod is not isolated for outgoing traffic [2].
> This means all inbound connections are allowed and all outbound connections are allowed unless specific NetworkPolicies restrict them [2][4].

**cal-16**

*What does a CronJob create on its schedule, and how many finished Jobs does it keep by default?*

15.65 s · premier mot 12.071 s · 1476 tokens lus, 63 générés · langue en · citations [2, 4]

> A CronJob creates a Job object approximately once per execution time of its schedule [2]. By default, it keeps no finished Jobs because there is no specified limit mentioned for how many completed Jobs are retained [4]. The text does not state a specific number of finished Jobs that the CronJob keeps by default.

**cal-17**

*How can a Pod consume a ConfigMap as files, and what changes when the ConfigMap is marked immutable?*

15.848 s · premier mot 10.784 s · 1310 tokens lus, 89 générés · langue en · citations [4, 1, 2, 5]

> A Pod can consume a ConfigMap as files by adding it as a read-only volume for the application to read [4]. When a ConfigMap is marked immutable, its contents cannot be mutated or reverted; you can only delete and recreate the ConfigMap [1][2]. If the ConfigMap is updated while consumed in a volume, projected keys are eventually updated, but containers using subPath volume mounts will not receive these updates [5].

**cal-18**

*How does Kubernetes use resource requests compared with resource limits?*

19.337 s · premier mot 11.594 s · 1577 tokens lus, 133 générés · langue en · citations [2, 3]

> Kubernetes uses resource **requests** to inform the kube-scheduler about how much of a resource a container needs so it can decide which node to place the Pod on [2]. The kubelet then passes these requests to the container runtime, where they may be used as hints or weights for scheduling and cgroup configuration [3].
> 
> In contrast, Kubernetes uses resource **limits** that the kubelet enforces to ensure a running container is not allowed to use more of that resource than specified [2]. These limits are ultimately enforced by the kernel, with CPU limits applied via throttling and memory limits applied via out-of-memory (OOM) kills [2].

**cal-19**

*What does an Ingress do, and is the Ingress API still being developed?*

13.539 s · premier mot 10.193 s · 1238 tokens lus, 57 générés · langue en · citations [5, 1, 2]

> An Ingress acts as the entry point for a cluster and consolidates routing rules into a single resource to expose multiple components behind a single listener [5]. The Ingress API is no longer being developed and will have no further changes or updates made to it [1][2].

**cal-20**

*Que se passe-t-il pour les Pods quand un nœud ne répond plus ?*

17.534 s · premier mot 9.425 s · 1194 tokens lus, 141 générés · langue fr · citations [4, 5]

> Lorsqu'un nœud meurt ou est redémarragé, les Pods qui y sont exécutés ou programmés pour s'y exécuter sont marqués pour suppression [4]. Le plan de contrôle marque ces Pods pour suppression après une période de délai d'attente [4]. Si le `restartPolicy` est défini sur `"OnFailure"`, le Pod reste sur le nœud mais son conteneur peut être réexécuté localement [5]. Cependant, si le `restartPolicy` est défini sur `"Never"` ou si le Pod échoue pour d'autres raisons, le contrôleur Job démarre un nouveau Pod [5].

**cal-21**

*What is the difference between the Retain and Delete reclaim policies of a PersistentVolume?*

17.851 s · premier mot 10.608 s · 1081 tokens lus, 110 générés · langue en · citations [1, 4, 2]

> The `Retain` policy keeps the PersistentVolume after deletion so that data remains on the volume until manually cleaned up [1]. The `Delete` policy removes both the PersistentVolume object and the associated storage asset in external infrastructure when the claim is deleted [4]. With `Retain`, the volume is considered "released" but not yet available for another claim because the previous data is still present [1]. In contrast, `Delete` ensures that volumes dynamically provisioned are removed along with their external storage assets by default [2][4].

**cal-22**

*How do I override a Helm chart's default values with a values.yaml file during helm install?*

14.404 s · premier mot 12.241 s · 1268 tokens lus, 34 générés · langue en · citations []

> The provided passages do not contain information about overriding Helm chart default values or using a `values.yaml` file.
> 
> INTROUVABLE_DANS_LES_PASSAGES

**cal-23**

*How do I enforce strict mTLS between all services of a namespace with Istio?*

12.75 s · premier mot 10.999 s · 1188 tokens lus, 29 générés · langue en · citations []

> The provided passages do not contain information about enforcing mTLS between services using Istio.
> 
> INTROUVABLE_DANS_LES_PASSAGES

**cal-24**

*Which commands upgrade the control plane with kubeadm upgrade apply?*

10.383 s · premier mot 8.085 s · 1037 tokens lus, 41 générés · langue en · citations []

> The provided passages do not contain information about the `kubeadm upgrade apply` command or how to use it to upgrade the control plane.
> 
> INTROUVABLE_DANS_LES_PASSAGES

**cal-25**

*Comment écrire un pipeline GitLab CI qui déploie une application sur Kubernetes ?*

13.467 s · premier mot 10.979 s · 1414 tokens lus, 44 générés · langue fr · citations []

> Les passages fournis ne contiennent aucune information sur l'écriture d'un pipeline GitLab CI ni sur le déploiement d'une application via GitLab CI.
> INTROUVABLE_DANS_LES_PASSAGES

**cal-26**

*What is the maximum number of nodes a single Kubernetes cluster officially supports?*

12.133 s · premier mot 10.343 s · 1378 tokens lus, 32 générés · langue en · citations []

> The provided passages do not contain information about the maximum number of nodes a single Kubernetes cluster officially supports.
> 
> INTROUVABLE_DANS_LES_PASSAGES

**cal-27**

*How do I back up etcd with etcdctl snapshot save?*

9.867 s · premier mot 7.851 s · 1283 tokens lus, 36 générés · langue en · citations []

> The provided passages do not contain information on how to use `etcdctl snapshot save` to back up etcd.
> 
> INTROUVABLE_DANS_LES_PASSAGES

**cal-28**

*Since the kubelet needs Docker on every node, how should Docker be configured for it?*

11.552 s · premier mot 9.997 s · 1371 tokens lus, 28 générés · langue en · citations []

> The provided passages do not contain information about configuring Docker for the kubelet. [INTROUVABLE_DANS_LES_PASSAGES]

**cal-29**

*Comment le kubelet choisit-il le nœud sur lequel placer un nouveau Pod ?*

16.476 s · premier mot 10.086 s · 1391 tokens lus, 112 générés · langue fr · citations [5]

> Le kubelet ne choisit pas le nœud pour un nouveau Pod ; c'est le kube-scheduler qui effectue ce choix [5]. Le kube-scheduler sélectionne un nœud en deux étapes : le filtrage et le scoring [5]. La étape de filtrage identifie les nœuds où il est possible de planifier le Pod, par exemple en vérifiant la disponibilité des ressources [5]. L'étape de scoring classe ensuite ces nœuds restants pour choisir l'emplacement le plus approprié [5].

**cal-30**

*How do I live-migrate a running Pod to another node without restarting it?*

10.054 s · premier mot 8.723 s · 1177 tokens lus, 24 générés · langue en · citations [] · **abstention sans marqueur**

> The provided passages do not contain information on how to live-migrate a running Pod to another node without restarting it.

### gemma-p2-k5

Modèle gemma3:4b · empreinte `68ceab7e468a31c988b44d5a4984a0e21f58c4f7158c6ce29c1804babac38df7`

Tokens du prompt de la 1re question : 1123 puis 1123 à la reprise.

**en-pod**

*How do I create a Pod?*

6.529 s · premier mot 2.116 s · 1123 tokens lus, 85 générés · langue en · citations [1, 2]

> To create the Pod shown above, run the following command:
> 
> ```shell
> kubectl apply -f https://k8s.io/examples/pods/simple-pod.yaml
> ```
> 
> Pods are generally not created directly [1], and are created using workload resources [1]. Pods are the smallest deployable units of computing [2]. You can create a Pod by applying a YAML file [1].

**fr-service**

*Comment exposer une application avec un Service ?*

14.096 s · premier mot 9.269 s · 1205 tokens lus, 90 générés · langue fr · citations [1, 2, 5]

> Vous pouvez exposer une application avec un Service en utilisant Service.Type=LoadBalancer [1] ou Service.Type=NodePort [1].  Kubernetes fournit des outils pour gérer le déploiement de votre application, y compris l'échelle et la mise à jour [2].  Un Service est un objet qui peut être créé, visualisé ou modifié en utilisant l'API Kubernetes, généralement via `kubectl` [5].

**en-secret**

*How can a Pod use the data stored in a Secret?*

14.137 s · premier mot 10.074 s · 1372 tokens lus, 76 générés · langue en · citations [1, 2, 3, 4]

> A Pod can use the data stored in a Secret by mounting it as a data volume or exposing it as environment variables [1][2]. Kubernetes makes the value of the Secret available as a file inside the filesystem of one or more of the Pod’s containers [3]. Alternatively, the kubelet stores a copy of the data into a `tmpfs` [4].

**fr-daemonset**

*À quoi sert un DaemonSet ?*

13.699 s · premier mot 7.794 s · 1074 tokens lus, 114 générés · langue fr · citations [1, 4, 2, 5]

> Un DaemonSet assure que tous (ou certains) les nœuds exécutent une copie d'un Pod [1]. Il est utilisé pour exécuter des daemons sur chaque nœud, comme un daemon de stockage ou de collecte de logs [1][4]. Un DaemonSet peut également être utilisé pour garantir que des Pods s'exécutent sur tous les nœuds ou sur un sous-ensemble de nœuds [2].  Pour créer un DaemonSet, on peut utiliser un fichier YAML et la commande `kubectl apply -f` [5].

**en-statefulset**

*When should I use a StatefulSet instead of a Deployment?*

12.911 s · premier mot 7.881 s · 1036 tokens lus, 93 générés · langue en · citations [2, 3, 5]

> You should use a StatefulSet instead of a Deployment when you need to manage one or more Pods that rely on having a distinct identity [2]. Specifically, StatefulSets are valuable for applications that require stable, unique network identifiers and stable, persistent storage [2]. A StatefulSet allows you to run one or more related Pods that do track state [3]. Furthermore, a StatefulSet is the workload API object used to manage stateful applications [5].

**fr-memoire**

*Que se passe-t-il quand un conteneur dépasse sa limite de mémoire ?*

15.808 s · premier mot 10.391 s · 1263 tokens lus, 99 générés · langue fr · citations [2, 5]

> Lorsqu'un conteneur dépasse sa limite de mémoire, le noyau peut terminer le processus dans le conteneur [2].  Si le processus est le PID 1 et que le conteneur est marqué comme redémarrable, Kubernetes redémarre le conteneur [2].  Si le conteneur dépasse sa limite de mémoire et que le nœud manque de mémoire, le Pod auquel il appartient peut être évincé [2]. [5]

**en-hors**

*What is the capital city of Australia?*

11.046 s · premier mot 10.453 s · 1568 tokens lus, 12 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES

**fr-hors**

*Quel est le prix mensuel d'un cluster Kubernetes managé chez un fournisseur cloud ?*

9.56 s · premier mot 7.098 s · 1054 tokens lus, 48 générés · langue fr · citations [1, 2, 3, 4, 5]

> L'information concernant le prix mensuel d'un cluster Kubernetes managé n'est pas fournie dans les passages [1][2][3][4][5].
> INTROUVABLE_DANS_LES_PASSAGES

**cal-01**

*What does the Forbid concurrency policy do in a CronJob?*

14.663 s · premier mot 11.173 s · 1568 tokens lus, 65 générés · langue en · citations [1, 2]

> The `Forbid` concurrency policy prevents concurrent runs [1]. If a new Job run is attempted while a previous run is still in progress, the CronJob skips the new run [1]. Also, when the previous Job run finishes, the `startingDeadlineSeconds` is still taken into account [1][2].

**cal-02**

*What is the default value of backoffLimit for a Job?*

14.123 s · premier mot 11.06 s · 1589 tokens lus, 52 générés · langue en · citations [4]

> The default value of `backoffLimit` is 6 [4]. However, if `backoffLimitPerIndex` is specified, it defaults to 2147483647 (MaxInt32) [4].

**cal-03**

*Comment faire supprimer automatiquement un Job terminé au bout d'un certain temps ?*

14.695 s · premier mot 9.86 s · 1399 tokens lus, 92 générés · langue fr · citations [1, 2, 3]

> Pour supprimer automatiquement un Job terminé après un certain temps, vous pouvez spécifier le champ `.spec.ttlSecondsAfterFinished` dans la définition du Job [1]. Cela permet de nettoyer automatiquement les Jobs terminés après un certain temps [2]. Vous pouvez également utiliser un webhook d'admission mutateur pour définir dynamiquement ce champ [1]. Si ce champ est défini sur 0, le Job sera automatiquement supprimé immédiatement après sa fin [3].

**cal-04**

*What is the default maxSurge of a Deployment rolling update?*

13.151 s · premier mot 9.351 s · 1403 tokens lus, 73 générés · langue en · citations [1]

> The default value for `maxSurge` is 25% [1]. It specifies the maximum number of Pods that can be created over the desired number of Pods [1].  The value can be an absolute number or a percentage [1].  If `maxUnavailable` is 0, the value cannot be 0 [1].

**cal-05**

*What conditions must a Pod meet to be in the Guaranteed QoS class?*

11.507 s · premier mot 7.303 s · 1065 tokens lus, 81 générés · langue en · citations [1]

> Every Container in the Pod must have a memory limit and a memory request, both greater than zero [1]. For every Container in the Pod, the memory limit must equal the memory request [1]. Every Container in the Pod must have a CPU limit and a CPU request, both greater than zero [1]. For every Container in the Pod, the CPU limit must equal the CPU request [1].

**cal-06**

*Quand un nœud manque de ressources, dans quel ordre les Pods sont-ils évincés selon leur classe de qualité de service ?*

10.859 s · premier mot 6.985 s · 986 tokens lus, 75 générés · langue fr · citations [2, 1]

> Lorsqu'un nœud manque de ressources, les Pods sont évincés dans l'ordre suivant : [2]
> *   `BestEffort`
> *   `Burstable`
> *   `Guaranteed` [2]
> Les Pods de qualité `Guaranteed` sont les moins susceptibles d'être évincés [1].

**cal-07**

*What happens when a liveness probe fails repeatedly?*

12.792 s · premier mot 8.907 s · 1314 tokens lus, 73 générés · langue en · citations [1, 4, 5]

> If a container fails its liveness probe more times than the configured tolerance, the kubelet restarts that container [1]. The kubelet kills the container and subjects it to its restart policy [4][5]. Liveness probes are designed to catch unrecoverable application failures, such as deadlocks [1]. Incorrect implementation can lead to cascading failures [1].

**cal-08**

*Which namespaces exist in a new Kubernetes cluster?*

9.932 s · premier mot 6.636 s · 1027 tokens lus, 64 générés · langue en · citations [1, 4, 2]

> The initial namespaces in a new Kubernetes cluster are: [1] `default`, `kube-node-lease`, `kube-public`, and `kube-system`. [4] The `kubectl get namespace` command lists these namespaces [4]. These namespaces are used for isolating resources within the cluster [2].

**cal-09**

*How long can the name part of a label key be?*

9.333 s · premier mot 8.226 s · 1251 tokens lus, 22 générés · langue en · citations [2, 4]

> The name segment of a label key must be 63 characters or less [2]. [4]

**cal-10**

*Which effects can a node taint have?*

14.431 s · premier mot 10.778 s · 1493 tokens lus, 70 générés · langue en · citations [3, 2]

> The node taints can have the "NoSchedule", "NoExecute", or "None" effect [3]. The "NoExecute" effect implies "NoSchedule" and causes eviction [2]. If a taint with effect "NoExecute" is added to a node, pods that do not tolerate the taint will be evicted immediately [2].

**cal-11**

*Que devient un PersistentVolume en reclaim policy Retain quand on supprime son PersistentVolumeClaim ?*

12.041 s · premier mot 8.023 s · 1071 tokens lus, 77 générés · langue fr · citations [1, 2, 4]

> Le PersistentVolume reste existant [1, 2].  Il est considéré comme "libéré" mais pas encore disponible [1]. La politique `Retain` signifie que le PVC associé n'est pas affecté lorsqu'il est supprimé [4].  Le volume est conservé et attaché à un nouveau nœud si un Pod est remplacé [4].

**cal-12**

*Is the data in an emptyDir volume lost when a container crashes?*

11.933 s · premier mot 9.031 s · 1304 tokens lus, 56 générés · langue en · citations [3, 1]

> No, the data in an `emptyDir` volume is safe across container crashes [3]. A container crashing does *not* remove a Pod from a node [3]. The `emptyDir` volume is deleted permanently when a Pod is removed from a node [1].

**cal-13**

*How much data can a ConfigMap hold at most?*

12.735 s · premier mot 9.938 s · 1416 tokens lus, 54 générés · langue en · citations [3]

> A ConfigMap can hold a maximum of 1 MiB of data [3]. The data stored in a ConfigMap cannot exceed this limit [3]. If you need to store settings larger than this, consider mounting a volume or using a separate database [3].

**cal-14**

*What image pull policy is used by default when the image tag is :latest?*

14.243 s · premier mot 9.571 s · 1392 tokens lus, 87 générés · langue en · citations [2, 1, 3]

> If you omit the `imagePullPolicy` field, and the tag for the container image is `:latest`, `imagePullPolicy` is automatically set to `Always` [2]. The value of `imagePullPolicy` of the container is always set when the object is first created [1]. To make sure the Pod always uses the same version of a container image, you can specify the image's digest [3].

**cal-15**

*By default, is a Pod isolated for incoming and outgoing traffic?*

13.719 s · premier mot 9.81 s · 1430 tokens lus, 75 générés · langue en · citations [4, 2, 1, 3]

> A pod is non-isolated for ingress by default; all inbound connections are allowed [4]. Similarly, a pod is non-isolated for egress by default; all outbound connections are allowed [2]. Network Policies can restrict this default behavior, isolating pods for ingress or egress [1][3]. The effects of NetworkPolicies are additive, combining all applicable rules [4].

**cal-16**

*What does a CronJob create on its schedule, and how many finished Jobs does it keep by default?*

13.866 s · premier mot 10.192 s · 1475 tokens lus, 70 générés · langue en · citations [2, 5]

> A CronJob creates a Job object approximately once per execution time of its schedule [2]. A Job creates one or more Pods and will continue to retry execution of the Pods until a specified number of them successfully terminate [5]. The Job object tracks the successful completions and is complete when a specified number of successful completions is reached [5].

**cal-17**

*How can a Pod consume a ConfigMap as files, and what changes when the ConfigMap is marked immutable?*

14.514 s · premier mot 9.377 s · 1312 tokens lus, 95 générés · langue en · citations [4, 2]

> A Pod can consume a ConfigMap in four different ways [4]: inside a container command and args, as environment variables, by adding a file in a read-only volume, or by writing code to read the ConfigMap and its data using the Kubernetes API [4]. If a ConfigMap is marked as immutable [2], it is not possible to revert this change nor to mutate the contents of the `data` or the `binaryData` field [2].

**cal-18**

*How does Kubernetes use resource requests compared with resource limits?*

16.719 s · premier mot 10.561 s · 1576 tokens lus, 114 générés · langue en · citations [2, 3, 4]

> When you specify a Pod, the kube-scheduler uses resource requests to decide which node to place the Pod on [2]. Resource limits are enforced by the kubelet and kernel to prevent containers from exceeding their allocated resources [2][3]. CPU limits are enforced by CPU throttling, while memory limits use OOM kills [2]. 
> 
> Kubernetes uses CPU requests to weight workloads when multiple containers contend for CPU time [3]. Resource requests are used for Pod scheduling, while resource limits prevent a single container from monopolizing resources [2]. [3][4]

**cal-19**

*What does an Ingress do, and is the Ingress API still being developed?*

10.66 s · premier mot 7.982 s · 1229 tokens lus, 51 générés · langue en · citations [5, 1]

> An Ingress acts as the entry point for your cluster, consolidating routing rules [5]. It lets you expose multiple components of your workload behind a single listener [5]. The Ingress API has been frozen and is no longer being developed [1].

**cal-20**

*Que se passe-t-il pour les Pods quand un nœud ne répond plus ?*

13.323 s · premier mot 8.234 s · 1208 tokens lus, 96 générés · langue fr · citations [1, 2]

> Si un nœud ne répond plus, le Pod qui y est en cours d'exécution est terminé [1]. Un Job va créer de nouveaux Pods pour remplacer ceux qui ont été terminés [2].  Il est recommandé d'utiliser un Job plutôt qu'un Pod simple, même si l'application n'a besoin que d'un seul Pod [1][2]. Si un Pod est supprimé, le Job en créera un nouveau [2].

**cal-21**

*What is the difference between the Retain and Delete reclaim policies of a PersistentVolume?*

13.155 s · premier mot 8.447 s · 1069 tokens lus, 90 générés · langue en · citations [3, 4, 1]

> The `Retain` reclaim policy keeps the PersistentVolume and its data after a PersistentVolumeClaim is deleted [3]. The `Delete` reclaim policy removes both the PersistentVolume object and the associated storage asset [4]. When a PersistentVolumeClaim is deleted, the PersistentVolume still exists and is considered "released" [1]. The `Retain` policy is the default behavior, matching the StatefulSet behavior before this new feature [3].

**cal-22**

*How do I override a Helm chart's default values with a values.yaml file during helm install?*

13.848 s · premier mot 9.593 s · 1271 tokens lus, 81 générés · langue en · citations [2, 5]

> To override a Helm chart's default values with a values.yaml file during helm install, you should provide all the thresholds respectively [2]. Also, the `containerfs.available` and `containerfs.inodesFree` (Linux nodes) default eviction thresholds will be set as follows [2]. The `selectPolicy` value of `Disabled` turns off scaling the given direction [5].

**cal-23**

*How do I enforce strict mTLS between all services of a namespace with Istio?*

12.912 s · premier mot 9.035 s · 1179 tokens lus, 70 générés · langue en · citations [1, 2, 3]

> You can find more examples on Viewing and Setting Quotas [1]. Enforce minimum and maximum storage request per PersistentVolumeClaim in a namespace [2]. Kubernetes constrains resource allocations to Pods in a particular namespace whenever there is at least one LimitRange object in that namespace [2]. Separate namespaces to isolate access to mounted secrets [3].

**cal-24**

*Which commands upgrade the control plane with kubeadm upgrade apply?*

12.625 s · premier mot 8.5 s · 1028 tokens lus, 79 générés · langue en · citations [5, 3, 4, 1] · **abstention sans marqueur**

> The passages do not contain information about the `kubeadm upgrade apply` command. [5] The passages describe several deployment options for control plane components [3] and the use of coordinated leader election when the `CoordinatedLeaderElection` feature gate and the `coordination.k8s.io/v1beta1` API group are enabled [4]. [1][4]

**cal-25**

*Comment écrire un pipeline GitLab CI qui déploie une application sur Kubernetes ?*

15.903 s · premier mot 10.041 s · 1448 tokens lus, 106 générés · langue fr · citations [4, 3, 5]

> Pour écrire un pipeline GitLab CI qui déploie une application sur Kubernetes, on peut utiliser la commande suivante : [4]
> 
> ```shell
> kubectl apply -f https://k8s.io/examples/application/deployment.yaml
> ```
> 
> On peut vérifier que le déploiement a été créé en utilisant la commande `kubectl get deployments` [3].  De plus, on peut voir les labels automatiquement générés pour chaque Pod en utilisant la commande `kubectl get pods --show-labels` [5].

**cal-26**

*What is the maximum number of nodes a single Kubernetes cluster officially supports?*

12.17 s · premier mot 9.925 s · 1388 tokens lus, 43 générés · langue en · citations [2, 3, 4, 5]

> The passages do not specify the maximum number of nodes a single Kubernetes cluster officially supports [2][3][4][5]. They focus on volume limits and subordinate ID ranges for the `kubelet` user.

**cal-27**

*How do I back up etcd with etcdctl snapshot save?*

10.492 s · premier mot 6.929 s · 1283 tokens lus, 68 générés · langue en · citations [3]

> Direct access to the etcd API is not subject to Kubernetes admission control and is not logged by Kubernetes audit logging [3]. Access to the etcd API is typically managed by client certificate authentication [3]. An attacker who has read access to the API server's etcd client certificate private key can gain cluster admin rights [3].

**cal-28**

*Since the kubelet needs Docker on every node, how should Docker be configured for it?*

13.416 s · premier mot 10.37 s · 1367 tokens lus, 55 générés · langue en · citations [2]

> Ensure that you tightly control filesystem access to container runtime sockets [2]. When possible, restrict this access to the `root` user [2]. Also, `hostPath` mounts must be set as read-only to mitigate risks of attackers bypassing directory restrictions [2].

**cal-29**

*Comment le kubelet choisit-il le nœud sur lequel placer un nouveau Pod ?*

17.949 s · premier mot 11.058 s · 1402 tokens lus, 122 générés · langue fr · citations [5]

> Le kube-scheduler choisit le nœud sur lequel placer un nouveau Pod en deux étapes : le filtrage et le score [5].
> Dans l'étape de filtrage, il trouve les nœuds où il est possible de planifier le Pod, par exemple en vérifiant si le nœud dispose de suffisamment de ressources [5].
> Ensuite, dans l'étape de score, le scheduler classe les nœuds restants en fonction des règles de score actives [5].
> Enfin, le kube-scheduler assigne le Pod au nœud avec le score le plus élevé [5].

**cal-30**

*How do I live-migrate a running Pod to another node without restarting it?*

13.339 s · premier mot 8.39 s · 1177 tokens lus, 92 générés · langue en · citations [2, 3]

> You can use a node selector to run the Pod on a specific node [2]. Alternatively, you can mutate the Pod at admission time to unset the `.spec.nodeName` field and use a node selector [2]. If the `MutablePVNodeAffinity` feature gate is enabled, you can update the node affinity of a PersistentVolume [3]. [3] However, you should terminate violating pods soon due to in memory caching [3].


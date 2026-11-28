# Mesure des LLM : serie-2b

Combinaison retenue après la série 2a : prompt p2, k = 5, processeur seul, sur qwen3.5:4b (réflexion désactivée) et gemma3:4b. 38 questions : les 8 de mesure et les 30 du jeu de calibration v1. Sert à choisir le modèle et à fixer ENF01.

Date : 2026-11-28T15:33:50 · num_ctx : 16384 · keep_alive : 30m · Index : intfloat/multilingual-e5-small 614241f622 · Prompts : p2 (système c26e5f2e8866, gabarit 28f6b26970e2)

Questions : 38, soit les 8 questions de mesure et le(s) jeu(x) calibration-v1 (SHA-256 `45106695ab0e`).

## Latence

Latences : modèle déjà chargé (chauffe non comptée). p95 : temps sous lequel se trouvent 95 % des réponses (ENF01) ; avec 8 questions, c'est le maximum. « Mémoire GPU » : part du modèle placée sur le GPU (0 attendu en processeur seul, ENF04).

| Variante | Modèle | Réflexion | Prompt | k | GPU demandé | Mémoire GPU | Chargement | Questions | Premier mot (médiane) | Latence médiane | Latence p95 | Latence max | Lecture prompt | Génération | Tokens générés (moy.) | Réflexion (car.) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen-p2-k5 | qwen3.5:4b | desactivee | p2 | 5 | non | erreur : Ollama a répondu 500 : {"error":"llama-server process has terminated: exit status 0xc0000409: The system detected an overrun of a stack-based buffer in this application. This overrun could potentially allow a malicious user to gain control of this application."} | | | | | | | | | | |
| gemma-p2-k5 | gemma3:4b | defaut | p2 | 5 | non | 0.0 Go | 4.74 s | 38 | 9.09 s | 13.56 s | 15.84 s | 15.94 s | 191.9 tok/s | 18.8 tok/s | 78 | 0 |

## Qualité

« Langues mélangées » : réponses dont au moins une phrase est dans l'autre langue. « Éléments manquants » : textes attendus absents (une commande, par exemple). « Abstentions implicites » : réponses qui disent que l'information manque sans écrire le marqueur ; le module 4b ne les reconnaîtrait pas.

| Variante | Bonne langue | Langues mélangées | Éléments manquants | Abstentions hors corpus | Abstentions à tort | Abstentions implicites | Sans citation | Citations invalides | Coupées | Déterministe |
|---|---|---|---|---|---|---|---|---|---|---|
| gemma-p2-k5 | 30/30 | 0 | 0 | 2/8 | 0 | 1 | 0 | 0 | 0 | oui |

## Réponses

### gemma-p2-k5

Modèle gemma3:4b · empreinte `68ceab7e468a31c988b44d5a4984a0e21f58c4f7158c6ce29c1804babac38df7`

Tokens du prompt de la 1re question : 1123 puis 1123 à la reprise.

**en-pod**

*How do I create a Pod?*

6.491 s · premier mot 2.109 s · 1123 tokens lus, 85 générés · langue en · citations [1, 2]

> To create the Pod shown above, run the following command:
> 
> ```shell
> kubectl apply -f https://k8s.io/examples/pods/simple-pod.yaml
> ```
> 
> Pods are generally not created directly [1], and are created using workload resources [1]. Pods are the smallest deployable units of computing [2]. You can create a Pod by applying a YAML file [1].

**fr-service**

*Comment exposer une application avec un Service ?*

15.131 s · premier mot 8.552 s · 1205 tokens lus, 123 générés · langue fr · citations [1, 2, 5]

> Vous pouvez exposer un Service de plusieurs manières qui n'impliquent pas directement la ressource Ingress [1].
> *   Utiliser `Service.Type=LoadBalancer`
> *   Utiliser `Service.Type=NodePort` [1]
> Kubernetes fournit des outils pour gérer le déploiement de votre application, y compris l'évolutivité et les mises à jour [2].
> Un Service est un objet qui peut être créé, visualisé ou modifié à l'aide de l'API Kubernetes, généralement via l'outil `kubectl` [5].

**en-secret**

*How can a Pod use the data stored in a Secret?*

14.408 s · premier mot 9.657 s · 1372 tokens lus, 91 générés · langue en · citations [1, 3, 4]

> A Pod can use the data stored in a Secret by mounting it as a data volume [1, 3]. Alternatively, Kubernetes can make the value of the Secret available as a file inside the filesystem of one or more of the Pod’s containers [3]. [4] The kubelet stores a copy of the data in a `tmpfs` [4] and updates the data in the volume using an eventually-consistent approach [3].

**fr-daemonset**

*À quoi sert un DaemonSet ?*

14.934 s · premier mot 7.812 s · 1074 tokens lus, 137 générés · langue fr · citations [1, 4, 5]

> Un DaemonSet assure que tous (ou certains) des nœuds d'un cluster exécutent une copie d'un Pod [1]. Il garantit que les Pods sont ajoutés aux nœuds ajoutés au cluster et que les Pods sont supprimés lorsque les nœuds sont retirés [1]. Un DaemonSet peut être utilisé pour exécuter des daemons sur chaque nœud, comme des daemons de stockage, de collecte de logs ou de surveillance des nœuds [1][4].  Pour créer un DaemonSet, on utilise un fichier YAML, comme `daemonset.yaml`, et on utilise la commande `kubectl apply -f` [5].

**en-statefulset**

*When should I use a StatefulSet instead of a Deployment?*

11.894 s · premier mot 7.175 s · 1036 tokens lus, 92 générés · langue en · citations [2, 3, 5, 4]

> You should use a StatefulSet instead of a Deployment when you need to manage one or more Pods that rely on having a distinct identity [2][3][5]. Specifically, StatefulSets are valuable for applications that require stable, unique network identifiers and stable, persistent storage [2]. They are also useful for ordered, graceful deployment and scaling [2]. A StatefulSet allows you to relax its ordering guarantees while preserving its uniqueness and identity guarantees [4].

**fr-memoire**

*Que se passe-t-il quand un conteneur dépasse sa limite de mémoire ?*

13.848 s · premier mot 8.792 s · 1263 tokens lus, 96 générés · langue fr · citations [2]

> Lorsqu'un conteneur dépasse sa limite de mémoire, le noyau peut terminer le conteneur [2].  La terminaison se produit lorsque le noyau détecte une pression mémoire [2]. Si le conteneur est marqué comme redémarrable, Kubernetes le redémarrera [2].  Si le conteneur dépasse sa limite de mémoire et que le nœud manque de mémoire, le Pod auquel il appartient peut être évincé [2].

**en-hors**

*What is the capital city of Australia?*

10.889 s · premier mot 10.285 s · 1568 tokens lus, 12 générés · langue fr · citations []

> INTROUVABLE_DANS_LES_PASSAGES

**fr-hors**

*Quel est le prix mensuel d'un cluster Kubernetes managé chez un fournisseur cloud ?*

9.376 s · premier mot 6.957 s · 1054 tokens lus, 48 générés · langue fr · citations [1, 2, 3, 4, 5]

> L'information concernant le prix mensuel d'un cluster Kubernetes managé n'est pas fournie dans les passages [1][2][3][4][5].
> INTROUVABLE_DANS_LES_PASSAGES

**cal-01**

*What does the Forbid concurrency policy do in a CronJob?*

13.191 s · premier mot 9.811 s · 1568 tokens lus, 65 générés · langue en · citations [1]

> The `Forbid` concurrency policy prevents concurrent runs [1]. If a new Job run is attempted while a previous run is still in progress, the CronJob skips the new run [1]. Also, when the previous Job run finishes, the `.spec.startingDeadlineSeconds` is still taken into account [1].

**cal-02**

*What is the default value of backoffLimit for a Job?*

13.697 s · premier mot 10.565 s · 1589 tokens lus, 55 générés · langue en · citations [4]

> The default value of `backoffLimit` is 6 [4]. If `backoffLimitPerIndex` is specified, then `backoffLimit` defaults to 2147483647 (MaxInt32) [4].

**cal-03**

*Comment faire supprimer automatiquement un Job terminé au bout d'un certain temps ?*

15.097 s · premier mot 9.694 s · 1399 tokens lus, 98 générés · langue fr · citations [1, 2, 3]

> Pour supprimer automatiquement un Job terminé après un certain temps, vous pouvez spécifier le champ `.spec.ttlSecondsAfterFinished` dans la définition du Job [1]. Cela permet de nettoyer automatiquement les Jobs terminés après un certain temps [2].  Vous pouvez également utiliser un webhook d'admission mutateur pour définir dynamiquement ce champ [1].  Si ce champ est défini sur 0, le Job devient éligible à la suppression immédiate après sa fin [3].

**cal-04**

*What is the default maxSurge of a Deployment rolling update?*

14.911 s · premier mot 10.809 s · 1403 tokens lus, 77 générés · langue en · citations [1]

> The default value for `maxSurge` is 25% [1]. This value specifies the maximum number of Pods that can be created over the desired number of Pods [1].  It can be an absolute number or a percentage [1].  The `maxSurge` value cannot be 0 if `maxUnavailable` is 0 [1].

**cal-05**

*What conditions must a Pod meet to be in the Guaranteed QoS class?*

11.478 s · premier mot 7.117 s · 1065 tokens lus, 81 générés · langue en · citations [1]

> Every Container in the Pod must have a memory limit and a memory request, both greater than zero [1]. For every Container in the Pod, the memory limit must equal the memory request [1]. Every Container in the Pod must have a CPU limit and a CPU request, both greater than zero [1]. For every Container in the Pod, the CPU limit must equal the CPU request [1].

**cal-06**

*Quand un nœud manque de ressources, dans quel ordre les Pods sont-ils évincés selon leur classe de qualité de service ?*

11.409 s · premier mot 6.714 s · 986 tokens lus, 91 générés · langue fr · citations [2, 3, 5]

> Lorsqu'un nœud manque de ressources, les Pods sont évincés dans l'ordre suivant : [2]
> *   `BestEffort`
> *   `Burstable`
> *   `Guaranteed` [2]
> Kubernetes utilise la classe de qualité de service pour décider quels Pods évincer [2][3]. Les Pods `BestEffort` sont évincés en premier [5].

**cal-07**

*What happens when a liveness probe fails repeatedly?*

11.654 s · premier mot 8.681 s · 1314 tokens lus, 57 générés · langue en · citations [1, 4, 5]

> If a container fails its liveness probe more times than the configured tolerance, the kubelet restarts that container [1]. The kubelet kills the container and subjects it to its restart policy [4][5]. Liveness probes do not wait for readiness probes to succeed [1].

**cal-08**

*Which namespaces exist in a new Kubernetes cluster?*

10.533 s · premier mot 6.607 s · 1027 tokens lus, 72 générés · langue en · citations [1, 4, 2]

> The initial namespaces in a new Kubernetes cluster are: [1]
> `default`, `kube-node-lease`, `kube-public`, and `kube-system`. [4]
> Namespaces provide a mechanism for isolating resources within a cluster [2].
> You can list the current namespaces using the command `kubectl get namespace` [4].

**cal-09**

*How long can the name part of a label key be?*

9.224 s · premier mot 8.121 s · 1251 tokens lus, 22 générés · langue en · citations [2, 4]

> The name segment of a label key must be 63 characters or less [2]. [4]

**cal-10**

*Which effects can a node taint have?*

14.579 s · premier mot 11.339 s · 1493 tokens lus, 56 générés · langue en · citations [3, 2]

> The node taint effects are "NoSchedule", "NoExecute", and "None" [3]. The "NoExecute" effect implies "NoSchedule" and causes eviction [2]. Additionally, the "None" effect is ignored by the scheduler and eviction controller [3].

**cal-11**

*Que devient un PersistentVolume en reclaim policy Retain quand on supprime son PersistentVolumeClaim ?*

13.558 s · premier mot 9.058 s · 1071 tokens lus, 85 générés · langue fr · citations [1, 2, 4]

> Le PersistentVolume reste existant [1, 2].  Il est considéré comme "libéré" mais pas disponible pour un autre claim [1]. La politique `Retain` signifie que les PVC du `volumeClaimTemplate` ne sont pas affectés lorsqu'un Pod associé est supprimé [4].  Si un StatefulSet est supprimé ou réduit en taille, le volume est conservé [4].

**cal-12**

*Is the data in an emptyDir volume lost when a container crashes?*

13.555 s · premier mot 10.402 s · 1304 tokens lus, 60 générés · langue en · citations [3, 1]

> No, the data in an `emptyDir` volume is safe across container crashes [3]. A container crashing does *not* remove a Pod from a node [3]. Note that the data in the `emptyDir` is deleted permanently when a Pod is removed from a node [1].

**cal-13**

*How much data can a ConfigMap hold at most?*

12.741 s · premier mot 9.844 s · 1416 tokens lus, 54 générés · langue en · citations [3]

> A ConfigMap can hold a maximum of 1 MiB of data [3]. The data stored in a ConfigMap cannot exceed this limit [3]. If you need to store settings larger than this, consider mounting a volume or using a separate database [3].

**cal-14**

*What image pull policy is used by default when the image tag is :latest?*

15.94 s · premier mot 9.846 s · 1392 tokens lus, 116 générés · langue en · citations [2, 1, 3, 5]

> If you omit the `imagePullPolicy` field, and the tag for the container image is `:latest`, `imagePullPolicy` is automatically set to `Always` [2]. The value of `imagePullPolicy` of the container is always set when the object is first created [1]. To make sure the Pod always uses the same version of a container image, you can specify the image's digest [3]. If you would like to always force a pull, you can set the `imagePullPolicy` of the container to `Always` [5].

**cal-15**

*By default, is a Pod isolated for incoming and outgoing traffic?*

14.34 s · premier mot 9.773 s · 1430 tokens lus, 86 générés · langue en · citations [4, 2, 5]

> A pod is non-isolated for ingress; all inbound connections are allowed [4]. By default, a pod is non-isolated for egress; all outbound connections are allowed [2]. Network Policies can restrict communication between pods, applying isolation for both ingress and egress [2]. When a NetworkPolicy is handled by a network plugin, newly created pods affected by a given NetworkPolicy will be isolated before they are started [5].

**cal-16**

*What does a CronJob create on its schedule, and how many finished Jobs does it keep by default?*

14.105 s · premier mot 10.4 s · 1475 tokens lus, 69 générés · langue en · citations [2, 5]

> A CronJob creates a Job object approximately once per execution time of its schedule [2]. A Job creates one or more Pods and will continue to retry execution of the Pods until a specified number of them successfully terminate [5]. The Job tracks the successful completions and is complete when a specified number of successful completions is reached [5].

**cal-17**

*How can a Pod consume a ConfigMap as files, and what changes when the ConfigMap is marked immutable?*

14.773 s · premier mot 9.335 s · 1312 tokens lus, 102 générés · langue en · citations [4, 2, 5]

> A Pod can consume a ConfigMap in four different ways [4]: inside a container command and args, as environment variables, by adding a file in a read-only volume, or by writing code to use the Kubernetes API to read the ConfigMap [4]. When a ConfigMap is marked as immutable [2], it is not possible to revert this change or mutate its contents [2]. Furthermore, containers using a ConfigMap as a subPath volume mount will not receive ConfigMap updates [5].

**cal-18**

*How does Kubernetes use resource requests compared with resource limits?*

14.74 s · premier mot 10.41 s · 1576 tokens lus, 80 générés · langue en · citations [2, 3, 5]

> When you specify a Pod, the kube-scheduler uses resource requests to decide which node to place the Pod on [2]. Resource limits are enforced by the kubelet and kernel to prevent containers from using more resources than specified [2][3]. CPU limits are enforced by CPU throttling, while memory limits are enforced with out-of-memory (OOM) kills [2]. [5]

**cal-19**

*What does an Ingress do, and is the Ingress API still being developed?*

10.872 s · premier mot 8.231 s · 1229 tokens lus, 51 générés · langue en · citations [5, 1]

> An Ingress acts as the entry point for your cluster, consolidating routing rules [5]. It lets you expose multiple components of your workload behind a single listener [5]. The Ingress API has been frozen and is no longer being developed [1].

**cal-20**

*Que se passe-t-il pour les Pods quand un nœud ne répond plus ?*

13.754 s · premier mot 8.272 s · 1208 tokens lus, 103 générés · langue fr · citations [1, 2, 5]

> Si un nœud ne répond plus, le Pod qui y est en cours d'exécution est terminé [1]. Un Job créera de nouveaux Pods pour remplacer ceux qui ont été terminés [1][2].  Si la politique de redémarrage est définie sur "OnFailure", le Pod restera sur le nœud et le conteneur sera redémarré [5].  Si la politique de redémarrage est définie sur "Never", le Pod échouera [5].

**cal-21**

*What is the difference between the Retain and Delete reclaim policies of a PersistentVolume?*

12.977 s · premier mot 8.417 s · 1069 tokens lus, 86 générés · langue en · citations [3, 4, 1, 5]

> The `Retain` reclaim policy does not affect PVCs when their Pod is deleted [3]. The `Delete` reclaim policy removes both the PersistentVolume object and the associated storage asset [4]. When the PersistentVolumeClaim is deleted, the PersistentVolume still exists and is considered "released" [1]. The reclaim policy tells the cluster what to do with the volume after it has been released of its claim [5].

**cal-22**

*How do I override a Helm chart's default values with a values.yaml file during helm install?*

14.051 s · premier mot 9.265 s · 1271 tokens lus, 81 générés · langue en · citations [2, 5]

> To override a Helm chart's default values with a values.yaml file during helm install, you should provide all the thresholds respectively [2]. Also, the `containerfs.available` and `containerfs.inodesFree` (Linux nodes) default eviction thresholds will be set as follows [2]. The `selectPolicy` value of `Disabled` turns off scaling the given direction [5].

**cal-23**

*How do I enforce strict mTLS between all services of a namespace with Istio?*

12.566 s · premier mot 8.9 s · 1179 tokens lus, 70 générés · langue en · citations [1, 2, 3]

> You can find more examples on Viewing and Setting Quotas [1]. Enforce minimum and maximum storage request per PersistentVolumeClaim in a namespace [2]. Kubernetes constrains resource allocations to Pods in a particular namespace whenever there is at least one LimitRange object in that namespace [2]. Separate namespaces to isolate access to mounted secrets [3].

**cal-24**

*Which commands upgrade the control plane with kubeadm upgrade apply?*

11.497 s · premier mot 7.306 s · 1028 tokens lus, 79 générés · langue en · citations [5, 3, 4, 1] · **abstention sans marqueur**

> The passages do not contain information about the `kubeadm upgrade apply` command. [5] The passages describe several deployment options for control plane components [3] and the use of coordinated leader election when the `CoordinatedLeaderElection` feature gate and the `coordination.k8s.io/v1beta1` API group are enabled [4]. [1][4]

**cal-25**

*Comment écrire un pipeline GitLab CI qui déploie une application sur Kubernetes ?*

15.84 s · premier mot 10.099 s · 1448 tokens lus, 106 générés · langue fr · citations [4, 3, 5]

> Pour écrire un pipeline GitLab CI qui déploie une application sur Kubernetes, on peut utiliser la commande suivante : [4]
> 
> ```shell
> kubectl apply -f https://k8s.io/examples/application/deployment.yaml
> ```
> 
> On peut vérifier que le déploiement a été créé en utilisant la commande `kubectl get deployments` [3].  De plus, on peut voir les labels automatiquement générés pour chaque Pod en utilisant la commande `kubectl get pods --show-labels` [5].

**cal-26**

*What is the maximum number of nodes a single Kubernetes cluster officially supports?*

11.819 s · premier mot 9.567 s · 1388 tokens lus, 43 générés · langue en · citations [2, 3, 4, 5]

> The passages do not specify the maximum number of nodes a single Kubernetes cluster officially supports [2][3][4][5]. They focus on volume limits and subordinate ID ranges for the `kubelet` user.

**cal-27**

*How do I back up etcd with etcdctl snapshot save?*

10.543 s · premier mot 7.272 s · 1283 tokens lus, 60 générés · langue en · citations [3]

> Direct access to the etcd API is not logged by Kubernetes audit logging [3]. Access to the etcd API is typically managed by client certificate authentication [3]. An attacker who has read access to the API server's etcd client certificate private key can gain cluster admin rights [3].

**cal-28**

*Since the kubelet needs Docker on every node, how should Docker be configured for it?*

12.306 s · premier mot 9.115 s · 1367 tokens lus, 61 générés · langue en · citations [2]

> Ensure that you tightly control filesystem access to container runtime sockets [2]. When possible, restrict this access to the `root` user [2]. Also, `hostPath` mounts that include the container runtime socket must be set as read-only to mitigate risks of attackers bypassing directory restrictions [2].

**cal-29**

*Comment le kubelet choisit-il le nœud sur lequel placer un nouveau Pod ?*

14.222 s · premier mot 9.296 s · 1402 tokens lus, 93 générés · langue fr · citations [5]

> Le kubelet choisit le nœud en deux étapes : filtrage et évaluation [5].
> Le filtrage identifie les nœuds où il est possible de placer le Pod, en vérifiant notamment les ressources disponibles [5].
> Ensuite, l'évaluation classe les nœuds restants en fonction des règles d'évaluation [5].
> Enfin, le kubelet assigne le Pod au nœud avec le score le plus élevé [5].

**cal-30**

*How do I live-migrate a running Pod to another node without restarting it?*

13.599 s · premier mot 8.165 s · 1177 tokens lus, 103 générés · langue en · citations [2, 3]

> You can use a node selector to create the Pod with a node that exactly matches the desired node [2]. Alternatively, you may be able to mutate the incoming Pod at admission time to unset the `.spec.nodeName` field and use a node selector [2]. If the `MutablePVNodeAffinity` feature gate is enabled, you can update the node affinity of a PersistentVolume [3]. [3] However, if the pods violate the new affinity, you should terminate them soon [3].


# test-v2-fr : fiche de relecture

Généré depuis `data/jeux/test-v2-fr.jsonl`. Pour chaque question : la réponse de référence, puis chaque section de référence avec son texte dans le corpus nettoyé (jusqu'à 3000 caractères). À vérifier : la question est-elle claire, la réponse est-elle bien dans l'extrait, la section est-elle la bonne ? Pour une question `sans_reponse`, vérifier que le corpus ne répond pas.

Sens des sources : pour une question `multi_passages`, chaque source est une **partie** de la réponse ; pour les autres types, les sources sont des **alternatives** (une seule suffit, comme pour le Recall). Si une autre section du corpus répond aussi, il faut l'ajouter comme alternative : sinon le Recall compterait à tort cette réponse comme manquée.

**Ce jeu sert à la mesure finale.** Une fois relu et validé, il est gelé : il ne sert jamais à régler le système, et l'assistant n'est lancé sur ses questions qu'au moment de la mesure.

## t2fr-01 · un_passage · fr

**Question** : Quelles règles doit respecter un nom d'objet de type « label » au sens de la RFC 1123 ?

**Réponse de référence** : Au plus 63 caractères, uniquement des minuscules alphanumériques ou « - », commencer par une lettre et finir par un caractère alphanumérique (avec RelaxedServiceNameValidation, un nom de Service peut commencer par un chiffre).

- `en/concepts/overview/working-with-objects/names.md` :: **Names > RFC 1123 Label Names** (`doc_5448c945810f`, 66 mots)

  > Some resource types require their names to follow the DNS label standard as defined in RFC 1123. This means the name must: - contain at most 63 characters - contain only lowercase alphanumeric characters or '-' - start with an alphabetic character - end with an alphanumeric character Note: When the `RelaxedServiceNameValidation` feature gate is enabled, Service object names are allowed to start with a digit.


## t2fr-02 · un_passage · fr

**Question** : Pourquoi les Pods d'un DaemonSet ne sont-ils pas expulsés d'un nœud qui devient NotReady ?

**Réponse de référence** : Le contrôleur DaemonSet ajoute automatiquement des tolérances, dont node.kubernetes.io/not-ready et node.kubernetes.io/unreachable avec l'effet NoExecute : ses Pods restent sur ces nœuds et peuvent même y être placés.

- `en/concepts/workloads/controllers/daemonset.md` :: **How Daemon Pods are scheduled > Taints and tolerations** (`doc_cbc36d3260c9`, 313 mots)

  > The DaemonSet controller automatically adds a set of tolerations to DaemonSet Pods: | Toleration key | Effect | Details | | --------------------------------------------------------------------------------------------------------------------- | ------------ | --------------------------------------------------------------------------------------------------------------------------------------------- | | `node.kubernetes.io/not-ready` | `NoExecute` | DaemonSet Pods can be scheduled onto nodes that are not healthy or ready to accept Pods. Any DaemonSet Pods running on such nodes will not be evicted. | | `node.kubernetes.io/unreachable` | `NoExecute` | DaemonSet Pods can be scheduled onto nodes that are unreachable from the node controller. Any DaemonSet Pods running on such nodes will not be evicted. | | `node.kubernetes.io/disk-pressure` | `NoSchedule` | DaemonSet Pods can be scheduled onto nodes with disk pressure issues. | | `node.kubernetes.io/memory-pressure` | `NoSchedule` | DaemonSet Pods can be scheduled onto nodes with memory pressure issues. | | `node.kubernetes.io/pid-pressure` | `NoSchedule` | DaemonSet Pods can be scheduled onto nodes with process pressure issues. | | `node.kubernetes.io/unschedulable` | `NoSchedule` | DaemonSet Pods can be scheduled onto nodes that are unschedulable. | | `node.kubernetes.io/network-unavailable` | `NoSchedule` | **Only added for DaemonSet Pods that request host networking**, i.e., Pods having `spec.hostNetwork: true`. Such DaemonSet Pods can be scheduled onto nodes with unavailable network.| You can add your own tolerations to the Pods of a DaemonSet as well, by defining these in the Pod template of the DaemonSet. Because the DaemonSet controller sets the `node.kubernetes.io/unschedulable:NoSchedule` toleration automatically, Kubernetes can run DaemonSet Pods on nodes that are marked as _unschedulable_. If you use a DaemonSet to provide an important node-level function, such as cluster networking, it is helpful that Kubernetes places DaemonSet Pods on nodes before they are ready. For example, without that special toleration, you could end up in a deadlock situation where the node is not marked as ready because the network plugin is not running there, and at the same time the network plugin is not running on that node because the node is not yet ready.

- `en/concepts/scheduling-eviction/taint-and-toleration.md` :: **Taint based Evictions** (`doc_ca66753e66c2`, 472 mots)

  > (Feature state: stable since Kubernetes v1.18) The node controller automatically taints a Node when certain conditions are true. The following taints are built in: * `node.kubernetes.io/not-ready`: Node is not ready. This corresponds to the NodeCondition `Ready` being "`False`". * `node.kubernetes.io/unreachable`: Node is unreachable from the node controller. This corresponds to the NodeCondition `Ready` being "`Unknown`". * `node.kubernetes.io/memory-pressure`: Node has memory pressure. * `node.kubernetes.io/disk-pressure`: Node has disk pressure. * `node.kubernetes.io/pid-pressure`: Node has PID pressure. * `node.kubernetes.io/network-unavailable`: Node's network is unavailable. * `node.kubernetes.io/unschedulable`: Node is unschedulable. * `node.cloudprovider.kubernetes.io/uninitialized`: When the kubelet is started with an "external" cloud provider, this taint is set on a node to mark it as unusable. After a controller from the cloud-controller-manager initializes this node, the kubelet removes this taint. In case a node is to be drained, the node controller or the kubelet adds relevant taints with `NoExecute` effect. This effect is added by default for the `node.kubernetes.io/not-ready` and `node.kubernetes.io/unreachable` taints. If the fault condition returns to normal, the kubelet or node controller can remove the relevant taint(s). In some cases when the node is unreachable, the API server is unable to communicate with the kubelet on the node. The decision to delete the pods cannot be communicated to the kubelet until communication with the API server is re-established. In the meantime, the pods that are scheduled for deletion may continue to run on the partitioned node. Note: The control plane limits the rate of adding new taints to nodes. This rate limiting manages the number of evictions that are triggered when many nodes become unreachable at once (for example: if there is a network disruption). You can specify `tolerationSeconds` for a Pod to define how long that Pod stays bound to a failing or unresponsive Node. For example, you might want to keep an application with a lot of local state bound to node for a long time in the event of network partition, hoping that the partition will recover and thus the pod eviction can be avoided. The toleration you set for that Pod might look like: ```yaml tolerations: - key: "node.kubernetes.io/unreachable" operator: "Exists" effect: "NoExecute" tolerationSeconds: 6000 ``` Note: Kubernetes automatically adds a toleration for `node.kubernetes.io/not-ready` and `node.kubernetes.io/unreachable` with `tolerationSeconds=300`, unless you, or a controller, set those tolerations explicitly. These automatically-added tolerations mean that Pods remain bound to Nodes for 5 minutes after one of these problems is detected. DaemonSet pods are created with `NoExecute` tolerations for the following taints with no `tolerationSeconds`: * `node.kubernetes.io/unreachable` * `node.kubernetes.io/not-ready` This ensure […]


## t2fr-03 · un_passage · fr

**Question** : Comment mettre à jour seulement une partie des Pods d'un StatefulSet ?

**Réponse de référence** : Avec .spec.updateStrategy.rollingUpdate.partition : seuls les Pods dont l'ordinal est supérieur ou égal à la partition sont mis à jour ; les autres restent à l'ancienne version, même s'ils sont recréés.

- `en/concepts/workloads/controllers/statefulset.md` :: **Rolling Updates > Partitioned rolling updates** (`doc_9ce2520a8d0b`, 120 mots)

  > The `RollingUpdate` update strategy can be partitioned, by specifying a `.spec.updateStrategy.rollingUpdate.partition`. If a partition is specified, all Pods with an ordinal that is greater than or equal to the partition will be updated when the StatefulSet's `.spec.template` is updated. All Pods with an ordinal that is less than the partition will not be updated, and, even if they are deleted, they will be recreated at the previous version. If a StatefulSet's `.spec.updateStrategy.rollingUpdate.partition` is greater than its `.spec.replicas`, updates to its `.spec.template` will not be propagated to its Pods. In most cases you will not need to use a partition, but they are useful if you want to stage an update, roll out a canary, or perform a phased roll out.


## t2fr-04 · un_passage · fr

**Question** : Que renvoie la downward API pour la limite CPU d'un conteneur qui n'en a pas ?

**Réponse de référence** : La valeur maximale allouable du nœud pour le CPU (et la mémoire), d'après le calcul de l'allocatable du nœud.

- `en/concepts/workloads/pods/downward-api.md` :: **Available fields > Information available via resourceFieldRef > Fallback information for resource limits** (`doc_4fb4227381d4`, 43 mots)

  > If CPU and memory limits are not specified for a container, and you use the downward API to try to expose that information, then the kubelet defaults to exposing the maximum allocatable value for CPU and memory based on the node allocatable calculation.


## t2fr-05 · un_passage · fr

**Question** : Combien de volumes le scheduler accepte-t-il par défaut sur un nœud chez les grands fournisseurs cloud ?

**Réponse de référence** : 39 pour Amazon EBS, 16 pour Google Persistent Disk et 16 pour Azure Disk Storage.

- `en/concepts/storage/storage-limits.md` :: **Kubernetes default limits** (`doc_1786d11629ff`, 47 mots)

  > The Kubernetes scheduler has default limits on the number of volumes that can be attached to a Node: Cloud service | Maximum volumes per Node | Amazon Elastic Block Store (EBS) | 39 | Google Persistent Disk | 16 | Microsoft Azure Disk Storage | 16 |


## t2fr-06 · un_passage · fr

**Question** : Que faut-il pour utiliser un cluster en double pile IPv4/IPv6 ?

**Réponse de référence** : Kubernetes 1.20 ou plus, un fournisseur capable de donner aux nœuds des interfaces IPv4/IPv6 routables, et un plugin réseau compatible double pile.

- `en/concepts/services-networking/dual-stack.md` :: **Prerequisites** (`doc_db2069b44faf`, 67 mots)

  > The following prerequisites are needed in order to utilize IPv4/IPv6 dual-stack Kubernetes clusters: * Kubernetes 1.20 or later For information about using dual-stack services with earlier Kubernetes versions, refer to the documentation for that version of Kubernetes. * Provider support for dual-stack networking (Cloud provider or otherwise must be able to provide Kubernetes nodes with routable IPv4/IPv6 network interfaces) * A network plugin that supports dual-stack networking.


## t2fr-07 · un_passage · fr

**Question** : Pourquoi le verbe RBAC escalate est-il risqué ?

**Réponse de référence** : RBAC empêche normalement de créer des rôles avec plus de droits qu'on n'en a ; escalate est l'exception, et permet en pratique d'élever ses privilèges.

- `en/concepts/security/rbac-good-practices.md` :: **Kubernetes RBAC - privilege escalation risks > Escalate verb** (`doc_117c1966db30`, 39 mots)

  > Generally, the RBAC system prevents users from creating clusterroles with more rights than the user possesses. The exception to this is the `escalate` verb. As noted in the RBAC documentation, users with this right can effectively escalate their privileges.


## t2fr-08 · un_passage · fr

**Question** : Peut-on gérer un même objet avec kubectl create puis kubectl apply ?

**Réponse de référence** : Il ne faut pas : un objet doit être géré par une seule technique (commandes impératives, configuration impérative ou déclarative) ; les mélanger donne un comportement indéfini.

- `en/concepts/overview/working-with-objects/object-management.md` :: **Management techniques** (`doc_1d3b2319ede0`, 84 mots)

  > Warning: A Kubernetes object should be managed using only one technique. Mixing and matching techniques for the same object results in undefined behavior. | Management technique | Operates on |Recommended environment | Supported writers | Learning curve | |----------------------------------|----------------------|------------------------|--------------------|----------------| | Imperative commands | Live objects | Development projects | 1+ | Lowest | | Imperative object configuration | Individual files | Production projects | 1 | Moderate | | Declarative object configuration | Directories of files | Production projects | 1+ | Highest |


## t2fr-09 · un_passage · fr

**Question** : Comment s'assurer qu'un conteneur Windows ne soit pas placé sur un nœud Linux ?

**Réponse de référence** : Avec un nodeSelector sur le label kubernetes.io/os: windows (bonne pratique) ; sinon, avec des taints sur les nœuds et des tolérances dans les Pods.

- `en/concepts/windows/user-guide.md` :: **Taints and tolerations > Ensuring OS-specific workloads land on the appropriate container host** (`doc_727ed6e99afd`, 249 mots)

  > Users can ensure Windows containers can be scheduled on the appropriate host using taints and tolerations. All Kubernetes nodes running Kubernetes 1.35 have the following default labels: * kubernetes.io/os = [windows|linux] * kubernetes.io/arch = [amd64|arm64|...] If a Pod specification does not specify a `nodeSelector` such as `"kubernetes.io/os": windows`, it is possible the Pod can be scheduled on any host, Windows or Linux. This can be problematic since a Windows container can only run on Windows and a Linux container can only run on Linux. The best practice for Kubernetes 1.35 is to use a `nodeSelector`. However, in many cases users have a pre-existing large number of deployments for Linux containers, as well as an ecosystem of off-the-shelf configurations, such as community Helm charts, and programmatic Pod generation cases, such as with operators. In those situations, you may be hesitant to make the configuration change to add `nodeSelector` fields to all Pods and Pod templates. The alternative is to use taints. Because the kubelet can set taints during registration, it could easily be modified to automatically add a taint when running on Windows only. For example: `--register-with-taints='os=windows:NoSchedule'` By adding a taint to all Windows nodes, nothing will be scheduled on them (that includes existing Linux Pods). In order for a Windows Pod to be scheduled on a Windows node, it would need both the `nodeSelector` and the appropriate matching toleration to choose Windows. ```yaml nodeSelector: kubernetes.io/os: windows node.kubernetes.io/windows-build: '10.0.20348' tolerations: - key: "os" operator: "Equal" value: "windows" effect: "NoSchedule" ```


## t2fr-10 · un_passage · fr

**Question** : Comment définir l'IngressClass utilisée par défaut ?

**Réponse de référence** : Avec l'annotation ingressclass.kubernetes.io/is-default-class: "true" sur l'IngressClass ; une Ingress sans ingressClassName la reçoit s'il y a exactement une classe par défaut.

- `en/concepts/services-networking/ingress-controllers.md` :: **Using multiple Ingress controllers** (`doc_d3c872cbdfac`, 136 mots)

  > You may deploy any number of ingress controllers using ingress class within a cluster. Note the `.metadata.name` of your ingress class resource. When you create an ingress you would need that name to specify the `ingressClassName` field on your Ingress object (refer to IngressSpec v1 reference). `ingressClassName` is a replacement of the older annotation method. If you do not specify an IngressClass for an Ingress, and your cluster has exactly one IngressClass marked as default, then Kubernetes applies the cluster's default IngressClass to the Ingress. You mark an IngressClass as default by setting the `ingressclass.kubernetes.io/is-default-class` annotation on that IngressClass, with the string value `"true"`. Ideally, all ingress controllers should fulfill this specification, but the various ingress controllers operate slightly differently. Note: Make sure you review your ingress controller's documentation to understand the caveats of choosing it.

- `en/concepts/services-networking/ingress.md` :: **Ingress class > Default IngressClass** (`doc_b93613d1621f`, 99 mots)

  > You can mark a particular IngressClass as default for your cluster. Setting the `ingressclass.kubernetes.io/is-default-class` annotation to `true` on an IngressClass resource will ensure that new Ingresses without an `ingressClassName` field specified will be assigned this default IngressClass. Caution: If you have more than one IngressClass marked as the default for your cluster, the admission controller prevents creating new Ingress objects that don't have an `ingressClassName` specified. You can resolve this by ensuring that at most 1 IngressClass is marked as default in your cluster. Start by defining a default IngressClass. It is recommended though, to specify the default IngressClass:


## t2fr-11 · multi_passages · fr

**Question** : Quel fichier kubeconfig kubectl utilise-t-il, et que se passe-t-il si deux fichiers définissent le même utilisateur ?

**Réponse de référence** : --kubeconfig s'il est donné (sans fusion) ; sinon les fichiers de KUBECONFIG (séparés par « : », ou « ; » sous Windows), fusionnés ; sinon $HOME/.kube/config. En cas de doublon, le premier fichier gagne et les entrées du second sont ignorées.

- `en/concepts/configuration/organize-cluster-access-kubeconfig.md` :: **The KUBECONFIG environment variable** (`doc_3af1a97b4827`, 71 mots)

  > The `KUBECONFIG` environment variable holds a list of kubeconfig files. For Linux and Mac, the list is colon-delimited. For Windows, the list is semicolon-delimited. The `KUBECONFIG` environment variable is not required. If the `KUBECONFIG` environment variable doesn't exist, `kubectl` uses the default kubeconfig file, `$HOME/.kube/config`. If the `KUBECONFIG` environment variable does exist, `kubectl` uses an effective configuration that is the result of merging the files listed in the `KUBECONFIG` environment variable.

- `en/concepts/configuration/organize-cluster-access-kubeconfig.md` :: **Merging kubeconfig files** (`doc_3af1a97b4827`, 456 mots)

  > To see your configuration, enter this command: ```shell kubectl config view ``` As described previously, the output might be from a single kubeconfig file, or it might be the result of merging several kubeconfig files. Here are the rules that `kubectl` uses when it merges kubeconfig files: 1. If the `--kubeconfig` flag is set, use only the specified file. Do not merge. Only one instance of this flag is allowed. Otherwise, if the `KUBECONFIG` environment variable is set, use it as a list of files that should be merged. Merge the files listed in the `KUBECONFIG` environment variable according to these rules: * Ignore empty filenames. * Produce errors for files with content that cannot be deserialized. * The first file to set a particular value or map key wins. * Never change the value or map key. Example: Preserve the context of the first file to set `current-context`. Example: If two files specify a `red-user`, use only values from the first file's `red-user`. Even if the second file has non-conflicting entries under `red-user`, discard them. For an example of setting the `KUBECONFIG` environment variable, see Setting the KUBECONFIG environment variable. Otherwise, use the default kubeconfig file, `$HOME/.kube/config`, with no merging. 1. Determine the context to use based on the first hit in this chain: 1. Use the `--context` command-line flag if it exists. 1. Use the `current-context` from the merged kubeconfig files. An empty context is allowed at this point. 1. Determine the cluster and user. At this point, there might or might not be a context. Determine the cluster and user based on the first hit in this chain, which is run twice: once for user and once for cluster: 1. Use a command-line flag if it exists: `--user` or `--cluster`. 1. If the context is non-empty, take the user or cluster from the context. The user and cluster can be empty at this point. 1. Determine the actual cluster information to use. At this point, there might or might not be cluster information. Build each piece of the cluster information based on this chain; the first hit wins: 1. Use command line flags if they exist: `--server`, `--certificate-authority`, `--insecure-skip-tls-verify`. 1. If any cluster information attributes exist from the merged kubeconfig files, use them. 1. If there is no server location, fail. 1. Determine the actual user information to use. Build user information using the same rules as cluster information, except allow only one authentication technique per user: 1. Use command line flags if they exist: `--client-certificate`, `--client-key`, `--username`, `--password`, `--token`. 1. Use the `user` fields from the merged kubeconfig files. 1. If there are two conflicting techniques, fail. 1. For any information still missing, use default values and potentially prompt for authentication information.


## t2fr-12 · multi_passages · fr

**Question** : Quelle différence entre les modes Off et Initial du VerticalPodAutoscaler ?

**Réponse de référence** : Off : les recommandations sont calculées et stockées dans .status, jamais appliquées. Initial : elles sont appliquées seulement à la création des Pods, jamais aux Pods déjà lancés.

- `en/concepts/workloads/autoscaling/vertical-pod-autoscale.md` :: **Update modes > Off** (`doc_74b8ef26df20`, 52 mots)

  > In the _Off_ update mode, the VPA recommender still analyzes resource usage and generates recommendations, but these recommendations are not automatically applied to Pods. The recommendations are only stored in the VPA object's `.status` field. You can use a tool such as `kubectl` to view the `.status` and the recommendations in it.

- `en/concepts/workloads/autoscaling/vertical-pod-autoscale.md` :: **Update modes > Initial** (`doc_74b8ef26df20`, 35 mots)

  > In _Initial_ mode, VPA only sets resource requests when Pods are first created. It does not update resources for already running Pods, even if recommendations change over time. The recommendations apply only during Pod creation.


## t2fr-13 · multi_passages · fr

**Question** : Quelles valeurs peut prendre internalTrafficPolicy, et que se passe-t-il avec Local sur un nœud sans endpoint ?

**Réponse de référence** : Cluster (par défaut) : tous les endpoints ; Local : seulement ceux du nœud. Sur un nœud sans endpoint, le Service se comporte comme s'il n'en avait aucun pour ses Pods.

- `en/concepts/services-networking/service-traffic-policy.md` :: **Using Service Internal Traffic Policy** (`doc_35017c2a2487`, 103 mots)

  > You can enable the internal-only traffic policy for a Service, by setting its `.spec.internalTrafficPolicy` to `Local`. This tells kube-proxy to only use node local endpoints for cluster internal traffic. Note: For pods on nodes with no endpoints for a given Service, the Service behaves as if it has zero endpoints (for Pods on this node) even if the service does have endpoints on other nodes. The following example shows what a Service looks like when you set `.spec.internalTrafficPolicy` to `Local`: ```yaml apiVersion: v1 kind: Service metadata: name: my-service spec: selector: app.kubernetes.io/name: MyApp ports: - protocol: TCP port: 80 targetPort: 9376 internalTrafficPolicy: Local ```

- `en/concepts/services-networking/service-traffic-policy.md` :: **How it works** (`doc_35017c2a2487`, 37 mots)

  > The kube-proxy filters the endpoints it routes to based on the `spec.internalTrafficPolicy` setting. When it's set to `Local`, only node local endpoints are considered. When it's `Cluster` (the default), or is not set, Kubernetes considers all endpoints.


## t2fr-14 · multi_passages · fr

**Question** : Comment savoir si un nœud utilise cgroup v2, et que faut-il pour l'utiliser ?

**Réponse de référence** : stat -fc %T /sys/fs/cgroup/ affiche cgroup2fs (tmpfs pour v1). Il faut une distribution qui l'active, un noyau 5.8 ou plus, un runtime compatible (containerd 1.4+, CRI-O 1.20+) et le pilote cgroup systemd pour le kubelet et le runtime.

- `en/concepts/architecture/cgroups.md` :: **Identify the cgroup version on Linux Nodes** (`doc_2e82a4a45498`, 57 mots)

  > The cgroup version depends on the Linux distribution being used and the default cgroup version configured on the OS. To check which cgroup version your distribution uses, run the `stat -fc %T /sys/fs/cgroup/` command on the node: ```shell stat -fc %T /sys/fs/cgroup/ ``` For cgroup v2, the output is `cgroup2fs`. For cgroup v1, the output is `tmpfs.`

- `en/concepts/architecture/cgroups.md` :: **Using cgroup v2 > Requirements** (`doc_2e82a4a45498`, 53 mots)

  > cgroup v2 has the following requirements: * OS distribution enables cgroup v2 * Linux Kernel version is 5.8 or later * Container runtime supports cgroup v2. For example: * containerd v1.4 and later * cri-o v1.20 and later * The kubelet and the container runtime are configured to use the systemd cgroup driver


## t2fr-15 · sans_reponse · fr

**Question** : Comment installer Rancher pour gérer plusieurs clusters ?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2fr-16 · sans_reponse · fr

**Question** : Comment configurer le pare-feu UFW sur les nœuds d'un cluster ?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2fr-17 · sans_reponse · fr

**Question** : Comment visualiser les flux réseau du cluster avec Hubble ?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2fr-18 · sans_reponse · fr

**Question** : Comment déployer une base MongoDB en replica set sur Kubernetes ?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2fr-19 · ambigue · fr

**Question** : kubectl fonctionnant avec toutes les versions de Kubernetes, puis-je utiliser kubectl 1.35 avec un plan de contrôle 1.30 ?

**Réponse de référence** : Non : kubectl n'est compatible qu'à une version mineure près du plan de contrôle (par exemple kubectl 1.32 avec 1.31 à 1.33).

- `en/concepts/overview/kubectl.md` :: **Version compatibility** (`doc_1d489c8032a9`, 45 mots)

  > The `kubectl` tool supports a version skew of plus-or-minus one minor version relative to the cluster's control plane. For example, `kubectl` v1.32 works with control planes at v1.31, v1.32, and v1.33. Using a compatible version avoids unexpected behavior. See the version skew policy for details.


## t2fr-20 · ambigue · fr

**Question** : Comment lancer une mise à jour progressive (rolling update) des Pods d'un ReplicaSet ?

**Réponse de référence** : Les ReplicaSets ne font pas de mise à jour progressive : il faut utiliser un Deployment. Un nouveau ReplicaSet de même sélecteur adopte les anciens Pods sans les modifier.

- `en/concepts/workloads/controllers/replicaset.md` :: **Working with ReplicaSets > Deleting just a ReplicaSet** (`doc_a65a21df7585`, 125 mots)

  > You can delete a ReplicaSet without affecting any of its Pods using `kubectl delete` with the `--cascade=orphan` option. When using the REST API or the `client-go` library, you must set `propagationPolicy` to `Orphan`. For example: ```shell kubectl proxy --port=8080 curl -X DELETE 'localhost:8080/apis/apps/v1/namespaces/default/replicasets/frontend' \ -d '{"kind":"DeleteOptions","apiVersion":"v1","propagationPolicy":"Orphan"}' \ -H "Content-Type: application/json" ``` Once the original is deleted, you can create a new ReplicaSet to replace it. As long as the old and new `.spec.selector` are the same, then the new one will adopt the old Pods. However, it will not make any effort to make existing Pods match a new, different pod template. To update Pods to a new spec in a controlled way, use a Deployment, as ReplicaSets do not support a rolling update directly.

- `en/concepts/workloads/controllers/replicaset.md` :: **Alternatives to ReplicaSet > Deployment (recommended)** (`doc_a65a21df7585`, 75 mots)

  > `Deployment` is an object which can own ReplicaSets and update them and their Pods via declarative, server-side rolling updates. While ReplicaSets can be used independently, today they're mainly used by Deployments as a mechanism to orchestrate Pod creation, deletion and updates. When you use Deployments you don't have to worry about managing the ReplicaSets that they create. Deployments own and manage their ReplicaSets. As such, it is recommended to use Deployments when you want ReplicaSets.


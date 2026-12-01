# Fiche de notation

À lire à côté de `notation.csv` (s'ouvre dans Excel). Pour chaque ligne du CSV, écrire **oui** ou **non** dans la colonne « note » :

- **exactitude** : la réponse de l'assistant est-elle équivalente à la référence ? Une réponse incomplète sur un point essentiel, ou qui ajoute une erreur, vaut non. Pour une question piège, la réponse doit corriger la prémisse fausse.
- **affirmation n** : la phrase est-elle soutenue par au moins un des passages qu'elle cite (texte complet ci-dessous) ? Juger sur le passage, pas sur ses connaissances. Les phrases sans citation sont déjà notées non.
- **citation [n]** : le passage [n] contient-il bien l'information pour laquelle il est cité ?

Les cases vides ne comptent pas : on peut noter en plusieurs fois.


## test-01 · un_passage · en

**Question** : Which operators can I use with field selectors?

**Référence** : =, == and != (= and == mean the same thing). Set-based operators (in, notin, exists) are not supported for field selectors.

**Réponse de l'assistant** :

> You can use the `=`, `==`, and `!=` operators with field selectors [field-selectors.md, Supported operators].
> Set-based operators such as `in`, `notin`, and `exists` are not supported for field selectors [field-selectors.md, Supported operators].
> The `Gt` and `Lt` operators can also be used, but they require integer values [assign-pod-node.md, Operators].

**Affirmations** :

1. You can use the `=`, `==`, and `!=` operators with field selectors [1]. — cite : [1]
2. Set-based operators such as `in`, `notin`, and `exists` are not supported for field selectors [1]. — cite : [1]
3. The `Gt` and `Lt` operators can also be used, but they require integer values [5]. — cite : [5]

**Passages cités** :

- **[1] field-selectors.md › Supported operators**

  > You can use the `=`, `==`, and `!=` operators with field selectors (`=` and `==` mean the same thing). This `kubectl` command, for example, selects all Kubernetes Services that aren't in the `default` namespace: ```shell kubectl get services --all-namespaces --field-selector metadata.namespace!=default ``` Note: Set-based operators (`in`, `notin`, `exists`) are not supported for field selectors.

- **[5] assign-pod-node.md › Operators**

  > a label named by this selector is greater than this integer | | `Lt` | The field value will be parsed as an integer, and the integer that results from parsing the value of a label named by this selector is less than this integer | Note: `Gt` and `Lt` operators will not work with non-integer values. If the given value doesn't parse as an integer, the Pod will fail to get scheduled. Also, `Gt` and `Lt` are not available for `podAffinity`.


## test-02 · un_passage · en

**Question** : Which fields can be used in a field selector for every resource type?

**Référence** : metadata.name and metadata.namespace; other supported fields vary by resource type, and an unsupported field selector produces an error.

**Réponse de l'assistant** :

> For every custom resource type, the `metadata.name` and `metadata.namespace` fields can be used in field selectors [custom-resources.md, Custom resource field selectors][field-selectors.md, Supported fields > Custom resources fields]. Additionally, any other fields declared in a CustomResourceDefinition's `spec.versions[*].selectableFields` may also be used if included there [custom-resources.md, Custom resource field selectors][field-selectors.md, Supported fields > Custom resources fields].

**Affirmations** :

1. For every custom resource type, the `metadata.name` and `metadata.namespace` fields can be used in field selectors [1][2]. — cite : [1], [2]
2. Additionally, any other fields declared in a CustomResourceDefinition's `spec.versions[*].selectableFields` may also be used if included there [1][2]. — cite : [1], [2]

**Passages cités** :

- **[1] custom-resources.md › Custom resource field selectors**

  > Field Selectors let clients select custom resources based on the value of one or more resource fields. All custom resources support the `metadata.name` and `metadata.namespace` field selectors. Fields declared in a CustomResourceDefinition may also be used with field selectors when included in the `spec.versions[*].selectableFields` field of the CustomResourceDefinition.

- **[2] field-selectors.md › Supported fields > Custom resources fields**

  > All custom resource types support the `metadata.name` and `metadata.namespace` fields. Additionally, the `spec.versions[*].selectableFields` field of a CustomResourceDefinition declares which other fields in a custom resource may be used in field selectors. See selectable fields for custom resources for more information about how to use field selectors with CustomResourceDefinitions.


## test-03 · un_passage · fr

**Question** : Quand le kubelet supprime-t-il les images de conteneur inutilisées ?

**Référence** : Quand l'usage du disque dépasse HighThresholdPercent : il supprime les images en commençant par celles utilisées le moins récemment, jusqu'à redescendre à LowThresholdPercent.

**Réponse de l'assistant** :

> Le kubelet supprime les images inutilisées lorsque le système de fichiers dédié `imagefs` atteint les seuils d'éviction configurés [node-pressure-eviction.md, … > Reclaiming node level resources > With imagefs][node-pressure-eviction.md, … > Reclaiming node level resources > With imagefs and containerfs].
> Cette suppression se produit également si le système de fichiers `nodefs` ou `containerfs` atteint ces seuils, mais uniquement dans des configurations spécifiques où un `imagefs` dédié est présent [node-pressure-eviction.md, … > Reclaiming node level resources > With imagefs][node-pressure-eviction.md, … > Reclaiming node level resources > With imagefs and containerfs].
> Le kubelet effectue aussi une collecte automatique de déchets toutes les cinq minutes pour les images inutilisées, indépendamment des limites de disque [garbage-collection.md, Garbage collection of unused containers and images].

**Affirmations** :

1. Le kubelet supprime les images inutilisées lorsque le système de fichiers dédié `imagefs` atteint les seuils d'éviction configurés [4][5]. — cite : [4], [5]
2. Cette suppression se produit également si le système de fichiers `nodefs` ou `containerfs` atteint ces seuils, mais uniquement dans des configurations spécifiques où un `imagefs` dédié est présent [4][5]. — cite : [4], [5]
3. Le kubelet effectue aussi une collecte automatique de déchets toutes les cinq minutes pour les images inutilisées, indépendamment des limites de disque [1]. — cite : [1]

**Passages cités** :

- **[4] node-pressure-eviction.md › Node conditions > Reclaiming node level resources > With imagefs**

  > If the node has a dedicated `imagefs` filesystem for container runtimes to use, the kubelet does the following: - If the `nodefs` filesystem meets the eviction thresholds, the kubelet garbage collects dead pods and containers. - If the `imagefs` filesystem meets the eviction thresholds, the kubelet deletes all unused images.

- **[5] node-pressure-eviction.md › Node conditions > Reclaiming node level resources > With imagefs and containerfs**

  > If the node has a dedicated `containerfs` alongside the `imagefs` filesystem configured for the container runtimes to use, then kubelet will attempt to reclaim resources as follows: - If the `containerfs` filesystem meets the eviction thresholds, the kubelet garbage collects dead pods and containers. - If the `imagefs` filesystem meets the eviction thresholds, the kubelet deletes all unused images.

- **[1] garbage-collection.md › Garbage collection of unused containers and images**

  > The kubelet performs garbage collection on unused images every five minutes and on unused containers every minute. You should avoid using external garbage collection tools, as these can break the kubelet behavior and remove containers that should exist. To configure options for unused container and image garbage collection, tune the kubelet using a configuration file and change the parameters related to garbage collection using the `KubeletConfiguration` resource type.


## test-05 · un_passage · en

**Question** : What are the default values of containerLogMaxSize and containerLogMaxFiles?

**Référence** : containerLogMaxSize defaults to 10Mi and containerLogMaxFiles to 5; the kubelet rotates container logs with these settings.

**Réponse de l'assistant** :

> The default value for `containerLogMaxSize` is 10Mi [logging.md, Pod and container logs > Log rotation].
> The default value for `containerLogMaxFiles` is 5 [logging.md, Pod and container logs > Log rotation].

**Affirmations** :

1. The default value for `containerLogMaxSize` is 10Mi [1]. — cite : [1]
2. The default value for `containerLogMaxFiles` is 5 [1]. — cite : [1]

**Passages cités** :

- **[1] logging.md › Pod and container logs > Log rotation**

  > (Feature state: stable since Kubernetes v1.21) The kubelet is responsible for rotating container logs and managing the logging directory structure. The kubelet sends this information to the container runtime (using CRI), and the runtime writes the container logs to the given location. You can configure two kubelet configuration settings, `containerLogMaxSize` (default 10Mi) and `containerLogMaxFiles` (default 5), using the kubelet configuration file. These settings let you configure the maximum size for each log file and the maximum number of files allowed for each container respectively. In order to perform an efficient log rotation in clusters where the volume of the logs generated by the workload is large, kubelet also provides a mechanism to tune how the logs are rotated in terms of how many concurrent log rotations can be performed and the interval at which the logs are monitored and rotated as required. You can configure two kubelet configuration settings, `containerLogMaxWorkers` and `containerLogMonitorInterval` using the kubelet configuration file. When you run `kubectl logs` as


## test-06 · un_passage · en

**Question** : How many endpoints does an EndpointSlice hold at most by default?

**Référence** : 100. The limit can be changed with the --max-endpoints-per-slice flag of the kube-controller-manager.

**Réponse de l'assistant** :

> By default, an EndpointSlice holds at most 100 endpoints [endpoint-slices.md, EndpointSlice API]. This limit can be configured up to a maximum of 1000 using the `--max-endpoints-per-slice` flag for kube-controller-manager [endpoint-slices.md, EndpointSlice API].

**Affirmations** :

1. By default, an EndpointSlice holds at most 100 endpoints [3]. — cite : [3]
2. This limit can be configured up to a maximum of 1000 using the `--max-endpoints-per-slice` flag for kube-controller-manager [3]. — cite : [3]

**Passages cités** :

- **[3] endpoint-slices.md › EndpointSlice API**

  > "10.1.2.3" conditions: ready: true hostname: pod-1 nodeName: node-1 zone: us-west2-a ``` By default, the control plane creates and manages EndpointSlices to have no more than 100 endpoints each. You can configure this with the `--max-endpoints-per-slice` kube-controller-manager flag, up to a maximum of 1000. EndpointSlices act as the source of truth for kube-proxy when it comes to how to route internal traffic.


## test-07 · un_passage · en

**Question** : What is a LimitRange used for?

**Référence** : A LimitRange is a policy that constrains the resource allocations (limits and requests) of individual objects such as Pods or containers in a namespace, so that a single object cannot monopolize the namespace's resources.

**Réponse de l'assistant** :

> A LimitRange is a policy used to constrain resource allocations (limits and requests) for objects like Pods or PersistentVolumeClaims within a namespace [limit-range.md, (introduction)]. It enforces minimum and maximum compute resources usage per Pod or Container in a namespace [limit-range.md, (introduction)]. Additionally, it can enforce minimum and maximum storage request per PersistentVolumeClaim in a namespace [limit-range.md, (introduction)].

**Affirmations** :

1. A LimitRange is a policy used to constrain resource allocations (limits and requests) for objects like Pods or PersistentVolumeClaims within a namespace [2]. — cite : [2]
2. It enforces minimum and maximum compute resources usage per Pod or Container in a namespace [2]. — cite : [2]
3. Additionally, it can enforce minimum and maximum storage request per PersistentVolumeClaim in a namespace [2]. — cite : [2]

**Passages cités** :

- **[2] limit-range.md › (introduction)**

  > By default, containers run with unbounded compute resources on a Kubernetes cluster. Using Kubernetes resource quotas, administrators (also termed _cluster operators_) can restrict consumption and creation of cluster resources (such as CPU time, memory, and persistent storage) within a specified namespace. Within a namespace, a Pod can consume as much CPU and memory as is allowed by the ResourceQuotas that apply to that namespace. As a cluster operator, or as a namespace-level administrator, you might also be concerned about making sure that a single object cannot monopolize all available resources within a namespace. A LimitRange is a policy to constrain the resource allocations (limits and requests) that you can specify for each applicable object kind (such as Pod or PersistentVolumeClaim) in a namespace. A _LimitRange_ provides constraints that can: - Enforce minimum and maximum compute resources usage per Pod or Container in a namespace. - Enforce minimum and maximum storage request per PersistentVolumeClaim in a namespace. - Enforce a ratio between


## test-08 · un_passage · en

**Question** : Which lifecycle hooks are exposed to containers?

**Référence** : PostStart, run right after the container is created (concurrently with its entrypoint), and PreStop, called right before the container is terminated.

**Réponse de l'assistant** :

> Two lifecycle hooks are exposed to Containers: `PostStart` and `PreStop`. [container-lifecycle-hooks.md, Container hooks]
> 
> The `PostStart` hook runs immediately after a container is created concurrently with its entrypoint. [container-lifecycle-hooks.md, Container hooks][container-lifecycle-hooks.md, Container hooks > Hook handler execution]
> 
> The `PreStop` hook is called immediately before a container is terminated due to an API request or management event. [container-lifecycle-hooks.md, Container hooks]

**Affirmations** :

1. Two lifecycle hooks are exposed to Containers: `PostStart` and `PreStop`. [4] — cite : [4]
2. The `PostStart` hook runs immediately after a container is created concurrently with its entrypoint. [4][5] — cite : [4], [5]
3. The `PreStop` hook is called immediately before a container is terminated due to an API request or management event. [4] — cite : [4]

**Passages cités** :

- **[4] container-lifecycle-hooks.md › Container hooks**

  > There are two hooks that are exposed to Containers: `PostStart` This hook is executed immediately after a container is created. It runs **concurrently** with the container's `ENTRYPOINT` (main process), meaning the hook may run before, during, or after the main process starts. No parameters are passed to the handler. Note: While the hook runs concurrently with the container process, it can delay container status updates; the container may not transition to `Running` until the hook completes. `PreStop` This hook is called immediately before a container is terminated due to an API request or management event such as a liveness/startup probe failure, preemption, resource contention and others. A call to the `PreStop` hook fails if the container is already in a terminated or completed state and the hook must complete before the TERM signal to stop the container can be sent. The Pod's termination grace period countdown begins before the `PreStop` hook is executed, so regardless of the outcome of the handler, the container will eventually terminate within the Pod's termination grace period. No parameters are passed to

- **[5] container-lifecycle-hooks.md › Container hooks > Hook handler execution**

  > When a Container lifecycle management hook is called, the Kubernetes management system executes the handler according to the hook action, `httpGet`, `tcpSocket` (deprecated) and `sleep` are executed by the kubelet process, and `exec` is executed in the container. The `PostStart` hook handler call is initiated when a container is created, meaning the container ENTRYPOINT and the `PostStart` hook are triggered simultaneously. (This means it generally doesn't make sense to use an HTTP hook for `PostStart`, since there is no guarantee that the container's process will have fully started up when the hook runs.) If the `PostStart` hook takes too long to execute or if it hangs, it can prevent the container from transitioning to a `running` state. `PreStop` hooks are not executed asynchronously from the signal to stop the Container; the hook must complete its execution before the TERM signal can be sent. If a `PreStop` hook hangs during execution, the Pod's phase will be `Terminating` and remain there until the Pod is


## test-09 · un_passage · en

**Question** : What is a VolumeSnapshot?

**Référence** : A request by a user for a snapshot of a volume, similar to a PersistentVolumeClaim; the snapshot itself is a VolumeSnapshotContent, similar to a PersistentVolume.

**Réponse de l'assistant** :

> A `VolumeSnapshot` represents a snapshot of a volume on a storage system [volume-snapshots.md, (introduction)]. It is a request for a snapshot of a volume by a user, similar to a PersistentVolumeClaim [volume-snapshots.md, Introduction]. These objects are CRDs, not part of the core API [volume-snapshots.md, Introduction].

**Affirmations** :

1. A `VolumeSnapshot` represents a snapshot of a volume on a storage system [1]. — cite : [1]
2. It is a request for a snapshot of a volume by a user, similar to a PersistentVolumeClaim [2]. — cite : [2]
3. These objects are CRDs, not part of the core API [3]. — cite : [3]

**Passages cités** :

- **[1] volume-snapshots.md › (introduction)**

  > In Kubernetes, a _VolumeSnapshot_ represents a snapshot of a volume on a storage system. This document assumes that you are already familiar with Kubernetes persistent volumes.

- **[2] volume-snapshots.md › Introduction**

  > Similar to how API resources `PersistentVolume` and `PersistentVolumeClaim` are used to provision volumes for users and administrators, `VolumeSnapshotContent` and `VolumeSnapshot` API resources are provided to create volume snapshots for users and administrators. A `VolumeSnapshotContent` is a snapshot taken from a volume in the cluster that has been provisioned by an administrator. It is a resource in the cluster just like a PersistentVolume is a cluster resource. A `VolumeSnapshot` is a request for snapshot of a volume by a user. It is similar to a PersistentVolumeClaim. `VolumeSnapshotClass` allows you to specify different attributes belonging to a `VolumeSnapshot`. These attributes may differ among snapshots taken from the same volume on the storage system and therefore cannot be expressed by using the same `StorageClass` of a `PersistentVolumeClaim`. Volume snapshots provide Kubernetes users with a standardized way to copy a volume's contents at a particular point in time

- **[3] volume-snapshots.md › Introduction**

  > Claim`. Volume snapshots provide Kubernetes users with a standardized way to copy a volume's contents at a particular point in time without creating an entirely new volume. This functionality enables, for example, database administrators to backup databases before performing edit or delete modifications. Users need to be aware of the following when using this feature: - API Objects `VolumeSnapshot`, `VolumeSnapshotContent`, and `VolumeSnapshotClass` are CRDs, not part of the core API. - `VolumeSnapshot` support is only available for CSI drivers. - As part of the deployment process of `VolumeSnapshot`, the Kubernetes team provides a snapshot controller to be deployed into the control plane, and a sidecar helper container called csi-snapshotter to be deployed together with the CSI driver. The snapshot controller watches `VolumeSnapshot` and `VolumeSnapshotContent` objects and is responsible for the creation and deletion of `VolumeSnapshotContent` object. The sidecar


## test-10 · un_passage · en

**Question** : What are the three Pod Security Standards profiles?

**Référence** : Privileged (unrestricted), Baseline (minimally restrictive, prevents known privilege escalations) and Restricted (heavily restricted, follows Pod hardening best practices).

**Réponse de l'assistant** :

> The three Pod Security Standards profiles are Privileged, Baseline, and Restricted [pod-security-standards.md, (introduction)]. The Privileged profile provides unrestricted permissions, while the Baseline profile minimally restricts known privilege escalations [pod-security-standards.md, (introduction)]. The Restricted profile heavily restricts settings following current hardening best practices [pod-security-standards.md, (introduction)].

**Affirmations** :

1. The three Pod Security Standards profiles are Privileged, Baseline, and Restricted [1]. — cite : [1]
2. The Privileged profile provides unrestricted permissions, while the Baseline profile minimally restricts known privilege escalations [1]. — cite : [1]
3. The Restricted profile heavily restricts settings following current hardening best practices [1]. — cite : [1]

**Passages cités** :

- **[1] pod-security-standards.md › (introduction)**

  > The Pod Security Standards define three different _policies_ to broadly cover the security spectrum. These policies are _cumulative_ and range from highly-permissive to highly-restrictive. This guide outlines the requirements of each policy. | Profile | Description | | ------ | ----------- | | Privileged | Unrestricted policy, providing the widest possible level of permissions. This policy allows for known privilege escalations. | | Baseline | Minimally restrictive policy which prevents known privilege escalations. Allows the default (minimally specified) Pod configuration. | | Restricted | Heavily restricted policy, following current Pod hardening best practices. |


## test-11 · un_passage · en

**Question** : What does preemptionPolicy: Never do in a PriorityClass?

**Référence** : Pods of that class are placed in the scheduling queue ahead of lower-priority Pods but cannot preempt other Pods; they wait until enough resources are free. The default is PreemptLowerPriority.

**Réponse de l'assistant** :

> Setting `preemptionPolicy` to `Never` makes pods in that PriorityClass non-preempting [pod-priority-preemption.md, Non-preempting PriorityClass]. These pods are placed ahead of lower-priority pods in the scheduling queue but cannot preempt other running pods [pod-priority-preemption.md, Non-preempting PriorityClass]. They will remain in the queue until sufficient cluster resources naturally become free [pod-priority-preemption.md, Non-preempting PriorityClass]. Non-preempting pods can still be preempted by other high-priority pods [pod-priority-preemption.md, Non-preempting PriorityClass].

**Affirmations** :

1. Setting `preemptionPolicy` to `Never` makes pods in that PriorityClass non-preempting [1]. — cite : [1]
2. These pods are placed ahead of lower-priority pods in the scheduling queue but cannot preempt other running pods [3]. — cite : [3]
3. They will remain in the queue until sufficient cluster resources naturally become free [1]. — cite : [1]
4. Non-preempting pods can still be preempted by other high-priority pods [3]. — cite : [3]

**Passages cités** :

- **[1] pod-priority-preemption.md › Non-preempting PriorityClass**

  > as is existing default behavior). If `preemptionPolicy` is set to `Never`, pods in that PriorityClass will be non-preempting. An example use case is for data science workloads. A user may submit a job that they want to be prioritized above other workloads, but do not wish to discard existing work by preempting running pods. The high priority job with `preemptionPolicy: Never` will be scheduled ahead of other queued pods, as soon as sufficient cluster resources "naturally" become free.

- **[3] pod-priority-preemption.md › Non-preempting PriorityClass**

  > (Feature state: stable since Kubernetes v1.24) Pods with `preemptionPolicy: Never` will be placed in the scheduling queue ahead of lower-priority pods, but they cannot preempt other pods. A non-preempting pod waiting to be scheduled will stay in the scheduling queue, until sufficient resources are free, and it can be scheduled. Non-preempting pods, like other pods, are subject to scheduler back-off. This means that if the scheduler tries these pods and they cannot be scheduled, they will be retried with lower frequency, allowing other pods with lower priority to be scheduled before them. Non-preempting pods may still be preempted by other, high-priority pods. `preemptionPolicy` defaults to `PreemptLowerPriority`, which will allow pods of that PriorityClass to preempt lower-priority pods (as is existing default behavior). If `preemptionPolicy` is set to `Never`, pods in that PriorityClass will be non


## test-12 · un_passage · en

**Question** : Which modes does Pod Security Admission support for a namespace?

**Référence** : enforce (violations reject the Pod), audit (violations add an annotation to the audit event) and warn (violations trigger a warning to the user).

**Réponse de l'assistant** :

> Pod Security Admission supports three modes for namespaces: `enforce`, `audit`, and `warn` [pod-security-admission.md, Pod Security Admission labels for namespaces]. These modes determine how the control plane reacts when a potential policy violation is detected [pod-security-admission.md, Pod Security Admission labels for namespaces]. The `enforce` mode rejects pods with violations, while `audit` and `warn` allow them but record warnings or audit annotations [pod-security-admission.md, Pod Security Admission labels for namespaces]. A namespace can configure any combination of these modes [pod-security-admission.md, Pod Security Admission labels for namespaces].

**Affirmations** :

1. Pod Security Admission supports three modes for namespaces: — cite : rien (notée non d'office)
2. `enforce`, `audit`, and `warn` [1][2]. — cite : [1], [2]
3. These modes determine how the control plane reacts when a potential policy violation is detected [1]. — cite : [1]
4. The `enforce` mode rejects pods with violations, while `audit` and `warn` allow them but record warnings or audit annotations [1]. — cite : [1]
5. A namespace can configure any combination of these modes [1]. — cite : [1]

**Passages cités** :

- **[1] pod-security-admission.md › Pod Security Admission labels for namespaces**

  > Once the feature is enabled or the webhook is installed, you can configure namespaces to define the admission control mode you want to use for pod security in each namespace. Kubernetes defines a set of labels that you can set to define which of the predefined Pod Security Standard levels you want to use for a namespace. The label you select defines what action the control plane takes if a potential violation is detected: Mode | Description :---------|:------------ **enforce** | Policy violations will cause the pod to be rejected. **audit** | Policy violations will trigger the addition of an audit annotation to the event recorded in the audit log, but are otherwise allowed. **warn** | Policy violations will trigger a user-facing warning, but are otherwise allowed. A namespace can configure any or all modes, or even set a different level for different modes. For each mode, there are two labels that determine the policy used: ```yaml # The per-mode level label indicates which policy level to apply for the mode. # # MODE must be one of `enforce`, `

- **[2] pod-security-admission.md › Pod Security Admission labels for namespaces**

  > # The per-mode level label indicates which policy level to apply for the mode. # # MODE must be one of `enforce`, `audit`, or `warn`. # LEVEL must be one of `privileged`, `baseline`, or `restricted`. pod-security.kubernetes.io/<MODE>: <LEVEL> # Optional: per-mode version label that can be used to pin the policy to the # version that shipped with a given Kubernetes minor version (for example v1.35). # # MODE must be one of `enforce`, `audit`, or `warn`. # VERSION must be a valid Kubernetes minor version, or `latest`. pod-security.kubernetes.io/<MODE>-version: <VERSION> ``` Check out Enforce Pod Security Standards with Namespace Labels to see example usage.


## test-13 · un_passage · fr

**Question** : Quels seuils d'éviction « hard » le kubelet applique-t-il par défaut ?

**Référence** : memory.available<100Mi (Linux) ou <500Mi (Windows), nodefs.available<10%, imagefs.available<15%, nodefs.inodesFree<5% et imagefs.inodesFree<5% (Linux).

**Réponse de l'assistant** :

> Le kubelet applique les seuils d'éviction « hard » suivants par défaut :
> - `memory.available<100Mi` pour les nœuds Linux [node-pressure-eviction.md, … > Eviction thresholds > Hard eviction thresholds].
> - `memory.available<500Mi` pour les nœuds Windows [node-pressure-eviction.md, … > Eviction thresholds > Hard eviction thresholds].
> - `nodefs.available<10%` [node-pressure-eviction.md, … > Eviction thresholds > Hard eviction thresholds].
> - `imagefs.available<15%` [node-pressure-eviction.md, … > Eviction thresholds > Hard eviction thresholds].
> - `nodefs.inodesFree<5%` pour les nœuds Linux [node-pressure-eviction.md, … > Eviction thresholds > Hard eviction thresholds].
> - `imagefs.inodesFree<5%` pour les nœuds Linux [node-pressure-eviction.md, … > Eviction thresholds > Hard eviction thresholds].

**Affirmations** :

1. Le kubelet applique les seuils d'éviction « hard » suivants par défaut : — cite : rien (notée non d'office)
2. - `memory.available<100Mi` pour les nœuds Linux [1]. — cite : [1]
3. - `memory.available<500Mi` pour les nœuds Windows [1]. — cite : [1]
4. - `nodefs.inodesFree<5%` pour les nœuds Linux [1]. — cite : [1]
5. - `imagefs.inodesFree<5%` pour les nœuds Linux [1]. — cite : [1]

**Passages cités** :

- **[1] node-pressure-eviction.md › Eviction signals and thresholds > Eviction thresholds > Hard eviction thresholds**

  > A hard eviction threshold has no grace period. When a hard eviction threshold is met, the kubelet kills pods immediately without graceful termination to reclaim the starved resource. You can use the `eviction-hard` flag to configure a set of hard eviction thresholds like `memory.available<1Gi`. The kubelet has the following default hard eviction thresholds: - `memory.available<100Mi` (Linux nodes) - `memory.available<500Mi` (Windows nodes) - `nodefs.available<10%` - `imagefs.available<15%` - `nodefs.inodesFree<5%` (Linux nodes) - `imagefs.inodesFree<5%` (Linux nodes) These default values of hard eviction thresholds will only be set if none of the parameters is changed. If you change the value of any parameter, then the values of other parameters will not be inherited as the default values and will be set to zero. In order to provide custom values


## test-14 · un_passage · en

**Question** : Which ServiceAccount does a Pod use when none is specified?

**Référence** : The ServiceAccount named default of the Pod's namespace, which Kubernetes creates automatically in every namespace.

**Réponse de l'assistant** :

> When no ServiceAccount is specified for a Pod, Kubernetes uses the `default` ServiceAccount [service-accounts.md, How to use service accounts > Assign a ServiceAccount to a Pod]. By default, credentials for this assigned ServiceAccount are automatically provided to the Pod [service-accounts.md, How to use service accounts > Assign a ServiceAccount to a Pod].

**Affirmations** :

1. When no ServiceAccount is specified for a Pod, Kubernetes uses the `default` ServiceAccount [1]. — cite : [1]
2. By default, credentials for this assigned ServiceAccount are automatically provided to the Pod [1]. — cite : [1]

**Passages cités** :

- **[1] service-accounts.md › How to use service accounts > Assign a ServiceAccount to a Pod**

  > To assign a ServiceAccount to a Pod, you set the `spec.serviceAccountName` field in the Pod specification. Kubernetes then automatically provides the credentials for that ServiceAccount to the Pod. In v1.22 and later, Kubernetes gets a short-lived, **automatically rotating** token using the `TokenRequest` API and mounts the token as a projected volume. By default, Kubernetes provides the Pod with the credentials for an assigned ServiceAccount, whether that is the `default` ServiceAccount or a custom ServiceAccount that you specify. To prevent Kubernetes from automatically injecting credentials for a specified ServiceAccount or the `default` ServiceAccount, set the `automountServiceAccountToken` field in your Pod specification to `false`. In versions earlier than 1.22, Kubernetes provides a long-lived, static token to the Pod as a Secret.


## test-15 · un_passage · en

**Question** : Why would I use a RuntimeClass?

**Référence** : To give different Pods different container runtimes or runtime settings, balancing performance and security; for example, running sensitive workloads in a runtime that uses hardware virtualization.

**Réponse de l'assistant** :

> You can use a RuntimeClass to specify different container runtimes for different Pods based on isolation levels or runtime features [advanced-pod-config.md, RuntimeClasses]. It allows you to balance performance versus security by scheduling Pods with high security needs into runtimes that use hardware virtualization [runtime-class.md, Motivation]. You may also use it to run different Pods with the same container runtime but with different settings [runtime-class.md, Motivation].

**Affirmations** :

1. You can use a RuntimeClass to specify different container runtimes for different Pods based on isolation levels or runtime features [1]. — cite : [1]
2. It allows you to balance performance versus security by scheduling Pods with high security needs into runtimes that use hardware virtualization [3]. — cite : [3]
3. You may also use it to run different Pods with the same container runtime but with different settings [3]. — cite : [3]

**Passages cités** :

- **[1] advanced-pod-config.md › RuntimeClasses**

  > A _RuntimeClass_ allows you to specify the low-level container runtime for a Pod. It is useful when you want to specify different container runtimes for different kinds of Pod, such as when you need different isolation levels or runtime features.

- **[3] runtime-class.md › Motivation**

  > You can set a different RuntimeClass between different Pods to provide a balance of performance versus security. For example, if part of your workload deserves a high level of information security assurance, you might choose to schedule those Pods so that they run in a container runtime that uses hardware virtualization. You'd then benefit from the extra isolation of the alternative runtime, at the expense of some additional overhead. You can also use RuntimeClass to run different Pods with the same container runtime but with different settings.


## test-16 · un_passage · en

**Question** : What do control plane components use Leases for in a highly available cluster?

**Référence** : For leader election: kube-controller-manager and kube-scheduler use Leases so that only one instance is active while the others stand by.

**Réponse de l'assistant** :

> Control plane components use Leases to ensure only one instance of a component is running at any given time [leases.md, Leader election]. They perform leader election among multiple instances in a high-availability cluster [coordinated-leader-election.md, Leader selection for Kubernetes components]. This allows only one instance to act as the leader while others remain on standby [leases.md, Leader election]. Compatible control plane components automatically use the Lease API for this purpose when specific feature gates and API groups are enabled [coordinated-leader-election.md, Component configuration].

**Affirmations** :

1. Control plane components use Leases to ensure only one instance of a component is running at any given time [1]. — cite : [1]
2. They perform leader election among multiple instances in a high-availability cluster [5]. — cite : [5]
3. This allows only one instance to act as the leader while others remain on standby [1]. — cite : [1]
4. Compatible control plane components automatically use the Lease API for this purpose when specific feature gates and API groups are enabled [4]. — cite : [4]

**Passages cités** :

- **[1] leases.md › Leader election**

  > Kubernetes also uses Leases to ensure only one instance of a component is running at any given time. This is used by control plane components like `kube-controller-manager` and `kube-scheduler` in HA configurations, where only one instance of the component should be actively running while the other instances are on stand-by. Read coordinated leader election to learn about how Kubernetes builds on the Lease API to select which component instance acts as leader.

- **[5] coordinated-leader-election.md › Leader selection for Kubernetes components**

  > Kubernetes uses the Lease API to perform leader election among multiple instances of the same control-plane component in a high-availability cluster, such as `kube-controller-manager` or `kube-scheduler`. A Lease acts as a lightweight distributed lock. stored by the Kubernetes API server. All running instances of a component watch or periodically read the relevant Lease object to determine which instance is currently acting as the leader. The Lease API defines fields such as: `holderIdentity` : the identity (for example: pod name or hostname-based string) of the current leader. `acquireTime` : timestamp when leadership was acquired. `renewTime` : timestamp of the most recent renewal by the leader. `leaseDurationSeconds` : the validity period of the lease (candidates should wait this long plus a small grace period before attempting to acquire an expired lease). `leaseTransitions` : counter of how many times leadership has changed hands. These fields indicate which instance holds leadership and how long that leadership

- **[4] coordinated-leader-election.md › Component configuration**

  > Provided that you have enabled the `CoordinatedLeaderElection` feature gate _and_ have the `coordination.k8s.io/v1beta1` API group enabled, compatible control plane components automatically use the LeaseCandidate and Lease APIs to elect a leader as needed. For Kubernetes 1.35, two control plane components (kube-controller-manager and kube-scheduler) automatically use coordinated leader election when the feature gate and API group are enabled.


## test-17 · un_passage · fr

**Question** : Peut-on faire tourner le plan de contrôle Kubernetes sur Windows ?

**Référence** : Non : le plan de contrôle ne tourne que sous Linux ; seuls les nœuds de travail peuvent être sous Windows (Windows Server 2022 ou 2025).

**Réponse de l'assistant** :

> Non, le plan de contrôle Kubernetes ne peut être exécuté que sur Linux [intro.md, Windows nodes in Kubernetes]. Les nœuds travailleurs peuvent fonctionner sous Windows ou Linux, mais l'orchestration doit se faire exclusivement sur un système d'exploitation Linux [intro.md, Windows nodes in Kubernetes].

**Affirmations** :

1. Non, le plan de contrôle Kubernetes ne peut être exécuté que sur Linux [1]. — cite : [1]
2. Les nœuds travailleurs peuvent fonctionner sous Windows ou Linux, mais l'orchestration doit se faire exclusivement sur un système d'exploitation Linux [1]. — cite : [1]

**Passages cités** :

- **[1] intro.md › Windows nodes in Kubernetes**

  > To enable the orchestration of Windows containers in Kubernetes, include Windows nodes in your existing Linux cluster. Scheduling Windows containers in Pods on Kubernetes is similar to scheduling Linux-based containers. In order to run Windows containers, your Kubernetes cluster must include multiple operating systems. While you can only run the control plane on Linux, you can deploy worker nodes running either Windows or Linux. Windows nodes are supported provided that the operating system is Windows Server 2022 or Windows Server 2025. This document uses the term *Windows containers* to mean Windows containers with process isolation. Kubernetes does not support running Windows containers with Hyper-V isolation.


## test-18 · un_passage · en

**Question** : When should I use a ConfigMap rather than a custom resource?

**Référence** : When there is an existing configuration file format, the whole configuration fits in one key, it is consumed by a program in a Pod via a file or environment variable rather than the API, or you want rolling updates of a Deployment when it changes.

**Réponse de l'assistant** :

> Use a ConfigMap if you have an existing configuration file format like `mysql.cnf` or `pom.xml` [custom-resources.md, Should I use a ConfigMap or a custom resource?].  
> Choose a ConfigMap when you want to store the entire configuration in one key [custom-resources.md, Should I use a ConfigMap or a custom resource?].  
> Use it if the main purpose is for a program running in a Pod to consume the file [custom-resources.md, Should I use a ConfigMap or a custom resource?].  
> Select a ConfigMap if consumers prefer consuming via file in a Pod or environment variable rather than the Kubernetes API [custom-resources.md, Should I use a ConfigMap or a custom resource?].  
> Also use a ConfigMap when you want to perform rolling updates via Deployment when the file is updated [custom-resources.md, Should I use a ConfigMap or a custom resource?].

**Affirmations** :

1. Use a ConfigMap if you have an existing configuration file format like `mysql.cnf` or `pom.xml` [1]. — cite : [1]
2. Choose a ConfigMap when you want to store the entire configuration in one key [1]. — cite : [1]
3. Use it if the main purpose is for a program running in a Pod to consume the file [1]. — cite : [1]
4. Select a ConfigMap if consumers prefer consuming via file in a Pod or environment variable rather than the Kubernetes API [1]. — cite : [1]
5. Also use a ConfigMap when you want to perform rolling updates via Deployment when the file is updated [1]. — cite : [1]

**Passages cités** :

- **[1] custom-resources.md › Should I use a ConfigMap or a custom resource?**

  > Use a ConfigMap if any of the following apply: * There is an existing, well-documented configuration file format, such as a `mysql.cnf` or `pom.xml`. * You want to put the entire configuration into one key of a ConfigMap. * The main use of the configuration file is for a program running in a Pod on your cluster to consume the file to configure itself. * Consumers of the file prefer to consume via file in a Pod or environment variable in a pod, rather than the Kubernetes API. * You want to perform rolling updates via Deployment, etc., when the file is updated. Note: Use a Secret for sensitive data, which is similar to a ConfigMap but more secure. Use a custom resource (CRD or Aggregated API) if most of the following apply: * You want to use Kubernetes client libraries and CLIs to create and update the new resource. * You want top-level support from `kubectl`; for example, `kubectl get my-object object-name`. * You want to build new automation that watches for updates on the new object, and then CR


## test-19 · un_passage · en

**Question** : What is Pod overhead?

**Référence** : The resources consumed by the Pod infrastructure on top of the containers' requests and limits; it is set at admission time from the Pod's RuntimeClass and counted for scheduling.

**Réponse de l'assistant** :

> Pod overhead refers to the system resources consumed by the Pod infrastructure in addition to those needed for containers inside the Pod [pod-overhead.md, (introduction)]. It allows accounting for these extra resources when scheduling Pods, sizing cgroups, or performing eviction ranking [pod-overhead.md, (introduction)]. This overhead is defined within a `RuntimeClass` using the `overhead` field [runtime-class.md, Scheduling > Pod Overhead]. The specific values are set at admission time based on the associated `RuntimeClass` [pod-overhead.md, (introduction)].

**Affirmations** :

1. Pod overhead refers to the system resources consumed by the Pod infrastructure in addition to those needed for containers inside the Pod [1]. — cite : [1]
2. It allows accounting for these extra resources when scheduling Pods, sizing cgroups, or performing eviction ranking [1]. — cite : [1]
3. This overhead is defined within a `RuntimeClass` using the `overhead` field [3]. — cite : [3]
4. The specific values are set at admission time based on the associated `RuntimeClass` [1]. — cite : [1]

**Passages cités** :

- **[1] pod-overhead.md › (introduction)**

  > (Feature state: stable since Kubernetes v1.24) When you run a Pod on a Node, the Pod itself takes an amount of system resources. These resources are additional to the resources needed to run the container(s) inside the Pod. In Kubernetes, _Pod Overhead_ is a way to account for the resources consumed by the Pod infrastructure on top of the container requests & limits. In Kubernetes, the Pod's overhead is set at admission time according to the overhead associated with the Pod's RuntimeClass. A pod's overhead is considered in addition to the sum of container resource requests when scheduling a Pod. Similarly, the kubelet will include the Pod overhead when sizing the Pod cgroup, and when carrying out Pod eviction ranking.

- **[3] runtime-class.md › Scheduling > Pod Overhead**

  > (Feature state: stable since Kubernetes v1.24) You can specify _overhead_ resources that are associated with running a Pod. Declaring overhead allows the cluster (including the scheduler) to account for it when making decisions about Pods and resources. Pod overhead is defined in RuntimeClass through the `overhead` field. Through the use of this field, you can specify the overhead of running pods utilizing this RuntimeClass and ensure these overheads are accounted for in Kubernetes.


## test-20 · un_passage · en

**Question** : What is recommended instead of a ReplicationController?

**Référence** : A Deployment, which configures a ReplicaSet: it is declarative, server-side and supports rolling updates.

**Réponse de l'assistant** :

> A `Deployment` that configures a `ReplicaSet` is now the recommended way to set up replication [replicationcontroller.md, (introduction)].  
> You should also use a ReplicationController even if your application requires only a single pod [replicationcontroller.md, Alternatives to ReplicationController > Bare Pods].  
> For pods that provide a machine-level function, such as machine monitoring or logging, use a `DaemonSet` instead of a ReplicationController [replicationcontroller.md, Alternatives to ReplicationController > DaemonSet].

**Affirmations** :

1. A `Deployment` that configures a `ReplicaSet` is now the recommended way to set up replication [1]. — cite : [1]
2. You should also use a ReplicationController even if your application requires only a single pod [2]. — cite : [2]
3. For pods that provide a machine-level function, such as machine monitoring or logging, use a `DaemonSet` instead of a ReplicationController [3]. — cite : [3]

**Passages cités** :

- **[1] replicationcontroller.md › (introduction)**

  > Note: A `Deployment` that configures a `ReplicaSet` is now the recommended way to set up replication. A _ReplicationController_ ensures that a specified number of pod replicas are running at any one time. In other words, a ReplicationController makes sure that a pod or a homogeneous set of pods is always up and available.

- **[2] replicationcontroller.md › Alternatives to ReplicationController > Bare Pods**

  > Unlike in the case where a user directly created pods, a ReplicationController replaces pods that are deleted or terminated for any reason, such as in the case of node failure or disruptive node maintenance, such as a kernel upgrade. For this reason, we recommend that you use a ReplicationController even if your application requires only a single pod. Think of it similarly to a process supervisor, only it supervises multiple pods across multiple nodes instead of individual processes on a single node. A ReplicationController delegates local container restarts to some agent on the node, such as the kubelet.

- **[3] replicationcontroller.md › Alternatives to ReplicationController > DaemonSet**

  > Use a `DaemonSet` instead of a ReplicationController for pods that provide a machine-level function, such as machine monitoring or machine logging. These pods have a lifetime that is tied to a machine lifetime: the pod needs to be running on the machine before other pods start, and are safe to terminate when the machine is otherwise ready to be rebooted/shutdown.


## test-21 · un_passage · en

**Question** : What is the pause container in a Pod for?

**Référence** : It is the infrastructure container created first to hold the Pod's namespaces and network endpoint, so that worker containers can crash or restart without losing the network configuration.

**Réponse de l'assistant** :

> The pause container hosts other containers within a Kubernetes Pod. It provides necessary processes to maintain cgroups and namespaces so they continue existing. This allows worker containers to crash or restart without losing networking configuration [intro.md, Pause container].

**Affirmations** :

1. The pause container hosts other containers within a Kubernetes Pod. — cite : rien (notée non d'office)
2. It provides necessary processes to maintain cgroups and namespaces so they continue existing. — cite : rien (notée non d'office)
3. This allows worker containers to crash or restart without losing networking configuration [1]. — cite : [1]

**Passages cités** :

- **[1] intro.md › Pause container**

  > In a Kubernetes Pod, an infrastructure or “pause” container is first created to host the container. In Linux, the cgroups and namespaces that make up a pod need a process to maintain their continued existence; the pause process provides this. Containers that belong to the same pod, including infrastructure and worker containers, share a common network endpoint (same IPv4 and / or IPv6 address, same network port spaces). Kubernetes uses pause containers to allow for worker containers crashing or restarting without losing any of the networking configuration. Kubernetes maintains a multi-architecture image that includes support for Windows. For Kubernetes v1.35.0 the recommended pause image is `registry.k8s.io/pause:3.6`. The source code is available on GitHub. Microsoft maintains a different multi-architecture image, with Linux and Windows amd64 support, that you can find as `mcr.microsoft.com/oss/kubernetes/pause:3.6`. This image is built from the same source as the Kubernetes maintained image but all of the Windows binaries are authenticode signed by Microsoft.


## test-22 · un_passage · en

**Question** : What does maxSkew mean in a topology spread constraint?

**Référence** : The degree to which Pods may be unevenly distributed; it must be greater than zero. With DoNotSchedule it is the maximum allowed difference between the number of matching Pods in a topology domain and the global minimum.

**Réponse de l'assistant** :

> In a `topologySpreadConstraints` entry, `maxSkew` describes the degree to which Pods may be unevenly distributed across the cluster [topology-spread-constraints.md, topologySpreadConstraints field > Spread constraint definition]. You must specify this field with a value greater than zero [topology-spread-constraints.md, topologySpreadConstraints field > Spread constraint definition]. The actual skew is calculated as the difference between the number of matching Pods in the target topology and the global minimum [topology-spread-constraints.md, Topology spread constraint examples > Example: one topology spread constraint]. For example, if `maxSkew` is set to 1, the maximum permitted difference between zones is 1 [topology-spread-constraints.md, topologySpreadConstraints field > Spread constraint definition].
> 
> [topology-spread-constraints.md, topologySpreadConstraints field > Spread constraint definition]

**Affirmations** :

1. In a `topologySpreadConstraints` entry, `maxSkew` describes the degree to which Pods may be unevenly distributed across the cluster [1]. — cite : [1]
2. You must specify this field with a value greater than zero [1]. — cite : [1]
3. The actual skew is calculated as the difference between the number of matching Pods in the target topology and the global minimum [2]. — cite : [2]
4. For example, if `maxSkew` is set to 1, the maximum permitted difference between zones is 1 [1]. [1] — cite : [1]

**Passages cités** :

- **[1] topology-spread-constraints.md › topologySpreadConstraints field > Spread constraint definition**

  > You can define one or multiple `topologySpreadConstraints` entries to instruct the kube-scheduler how to place each incoming Pod in relation to the existing Pods across your cluster. Those fields are: - **maxSkew** describes the degree to which Pods may be unevenly distributed. You must specify this field and the number must be greater than zero. Its semantics differ according to the value of `whenUnsatisfiable`: - if you select `whenUnsatisfiable: DoNotSchedule`, then `maxSkew` defines the maximum permitted difference between the number of matching pods in the target topology and the _global minimum_ (the minimum number of matching pods in an eligible domain or zero if the number of eligible domains is less than MinDomains). For example, if you have 3 zones with 2, 2 and 1 matching pods respectively, `MaxSkew` is set to 1 then the global minimum is 1. - if you select `whenUnsatisfiable: ScheduleAnyway`, the scheduler gives higher precedence

- **[2] topology-spread-constraints.md › Topology spread constraint examples > Example: one topology spread constraint**

  > Suppose you have a 4-node cluster where 3 Pods labeled `foo: bar` are located in node1, node2 and node3 respectively: If you want an incoming Pod to be evenly spread with existing Pods across zones, you can use a manifest similar to: From that manifest, `topologyKey: zone` implies the even distribution will only be applied to nodes that are labeled `zone: <any value>` (nodes that don't have a `zone` label are skipped). The field `whenUnsatisfiable: DoNotSchedule` tells the scheduler to let the incoming Pod stay pending if the scheduler can't find a way to satisfy the constraint. If the scheduler placed this incoming Pod into zone `A`, the distribution of Pods would become `[3, 1]`. That means the actual skew is then 2 (calculated as `3 - 1`), which violates `maxSkew: 1`. To satisfy the constraints and context for this example, the incoming Pod can only be placed onto


## test-23 · un_passage · fr

**Question** : À quoi sert un finalizer ?

**Référence** : À contrôler la suppression d'un objet : il signale aux contrôleurs des tâches de nettoyage à faire avant de supprimer la ressource. C'est en général une liste de clés sur l'objet, comme des annotations.

**Réponse de l'assistant** :

> Un finalizer permet de contrôler la collecte des déchets d'objets en alertant les contrôleurs pour qu'ils exécutent des tâches de nettoyage spécifiques avant la suppression de la ressource [finalizers.md, (introduction)]. Il s'agit généralement d'une liste de clés sur une ressource spécifique, similaire aux annotations [finalizers.md, (introduction)]. Le serveur API modifie l'objet en ajoutant un champ `metadata.deletionTimestamp` et empêche sa suppression tant que tous les finalizers ne sont pas supprimés [finalizers.md, How finalizers work]. Une fois le champ `finalizers` vidé, un objet avec un `deletionTimestamp` défini est automatiquement supprimé [finalizers.md, How finalizers work].

**Affirmations** :

1. Un finalizer permet de contrôler la collecte des déchets d'objets en alertant les contrôleurs pour qu'ils exécutent des tâches de nettoyage spécifiques avant la suppression de la ressource [1]. — cite : [1]
2. Il s'agit généralement d'une liste de clés sur une ressource spécifique, similaire aux annotations [1]. — cite : [1]
3. Le serveur API modifie l'objet en ajoutant un champ `metadata.deletionTimestamp` et empêche sa suppression tant que tous les finalizers ne sont pas supprimés [3]. — cite : [3]
4. Une fois le champ `finalizers` vidé, un objet avec un `deletionTimestamp` défini est automatiquement supprimé [3]. — cite : [3]

**Passages cités** :

- **[1] finalizers.md › (introduction)**

  > You can use finalizers to control garbage collection of objects by alerting controllers to perform specific cleanup tasks before deleting the target resource. Finalizers don't usually specify the code to execute. Instead, they are typically lists of keys on a specific resource similar to annotations. Kubernetes specifies some finalizers automatically, but you can also specify your own.

- **[3] finalizers.md › How finalizers work**

  > When you create a resource using a manifest file, you can specify finalizers in the `metadata.finalizers` field. When you attempt to delete the resource, the API server handling the delete request notices the values in the `finalizers` field and does the following: * Modifies the object to add a `metadata.deletionTimestamp` field with the time you started the deletion. * Prevents the object from being removed until all items are removed from its `metadata.finalizers` field * Returns a `202` status code (HTTP "Accepted") The controller managing that finalizer notices the update to the object setting the `metadata.deletionTimestamp`, indicating deletion of the object has been requested. The controller then attempts to satisfy the requirements of the finalizers specified for that resource. Each time a finalizer condition is satisfied, the controller removes that key from the resource's `finalizers` field. When the `finalizers` field is emptied, an object with a `deletionTimestamp` field set is automatically deleted. You can also use finalizers to


## test-24 · un_passage · en

**Question** : How do annotations differ from labels?

**Référence** : Labels identify and select objects; annotations hold non-identifying metadata, small or large, structured or not, and are not used to select objects.

**Réponse de l'assistant** :

> Annotations are not used to identify or select objects, unlike labels which can be used for both purposes [annotations.md, Attaching metadata to objects]. Annotations can contain larger amounts of structured or unstructured data, including characters not permitted by labels [annotations.md, Attaching metadata to objects]. While labels are intended for identifying attributes and organizing object subsets, non-identifying information should be recorded using annotations [labels.md, (introduction)]. Both annotations and labels function as key/value maps where keys and values must be strings [annotations.md, Attaching metadata to objects][labels.md, (introduction)].

**Affirmations** :

1. Annotations are not used to identify or select objects, unlike labels which can be used for both purposes [1]. — cite : [1]
2. Annotations can contain larger amounts of structured or unstructured data, including characters not permitted by labels [1]. — cite : [1]
3. While labels are intended for identifying attributes and organizing object subsets, non-identifying information should be recorded using annotations [3]. — cite : [3]
4. Both annotations and labels function as key/value maps where keys and values must be strings [1][3]. — cite : [1], [3]

**Passages cités** :

- **[1] annotations.md › Attaching metadata to objects**

  > You can use either labels or annotations to attach metadata to Kubernetes objects. Labels can be used to select objects and to find collections of objects that satisfy certain conditions. In contrast, annotations are not used to identify and select objects. The metadata in an annotation can be small or large, structured or unstructured, and can include characters not permitted by labels. It is possible to use labels as well as annotations in the metadata of the same object. Annotations, like labels, are key/value maps: ```json "metadata": { "annotations": { "key1" : "value1", "key2" : "value2" } } ``` Note: The keys and the values in the map must be strings. In other words, you cannot use numeric, boolean, list or other types for either the keys or the values. Here are some examples of information that could be recorded in annotations: * Fields managed by a declarative configuration layer. Attaching these fields as annotations distinguishes them from default

- **[3] labels.md › (introduction)**

  > _Labels_ are key/value pairs that are attached to objects such as Pods. Labels are intended to be used to specify identifying attributes of objects that are meaningful and relevant to users, but do not directly imply semantics to the core system. Labels can be used to organize and to select subsets of objects. Labels can be attached to objects at creation time and subsequently added and modified at any time. Each object can have a set of key/value labels defined. Each Key must be unique for a given object. ```json "metadata": { "labels": { "key1" : "value1", "key2" : "value2" } } ``` Labels allow for efficient queries and watches and are ideal for use in UIs and CLIs. Non-identifying information should be recorded using annotations.


## test-25 · un_passage · en

**Question** : What DNS policy does a Pod get if dnsPolicy is not set?

**Référence** : ClusterFirst. The policy named "Default" is not the default: it inherits the node's DNS configuration.

**Réponse de l'assistant** :

> If `dnsPolicy` is not explicitly specified, the Pod uses the `"ClusterFirst"` policy [dns-pod-service.md, Pods > Pod's DNS Policy]. This applies to all pods in a Kubernetes cluster unless otherwise configured [multi-tenancy.md, Data Plane Isolation > Network isolation]. The default DNS policy is not `"Default"`, but rather `"ClusterFirst"` [dns-pod-service.md, Pods > Pod's DNS Policy].

**Affirmations** :

1. If `dnsPolicy` is not explicitly specified, the Pod uses the `"ClusterFirst"` policy [3]. — cite : [3]
2. This applies to all pods in a Kubernetes cluster unless otherwise configured [4]. — cite : [4]
3. The default DNS policy is not `"Default"`, but rather `"ClusterFirst"` [3]. — cite : [3]

**Passages cités** :

- **[3] dns-pod-service.md › Pods > Pod's DNS Policy**

  > hostNetwork and `"ClusterFirst"` will fallback to the behavior of the `"Default"` policy. Note: This is not supported on Windows. See below for details. - "`None`": It allows a Pod to ignore DNS settings from the Kubernetes environment. All DNS settings are supposed to be provided using the `dnsConfig` field in the Pod Spec. See Pod's DNS config subsection below. Note: "Default" is not the default DNS policy. If `dnsPolicy` is not explicitly specified, then "ClusterFirst" is used. The example below shows a Pod with its DNS policy set to "`ClusterFirstWithHostNet`" because it has `hostNetwork` set to `true`. ```yaml apiVersion: v1 kind: Pod metadata: name: busybox namespace: default spec: containers: - image: busybox:1.28 command: - sleep - "3600" imagePullPolicy: IfNotPresent name: busybox restartPolicy: Always hostNetwork: true dnsPolicy: ClusterFirstWithHostNet ```

- **[4] multi-tenancy.md › Data Plane Isolation > Network isolation**

  > By default, all pods in a Kubernetes cluster are allowed to communicate with each other, and all network traffic is unencrypted. This can lead to security vulnerabilities where traffic is accidentally or maliciously sent to an unintended destination, or is intercepted by a workload on a compromised node. Pod-to-pod communication can be controlled using Network Policies, which restrict communication between pods using namespace labels or IP address ranges. In a multi-tenant environment where strict network isolation between tenants is required, starting with a default policy that denies communication between pods is recommended with another rule that allows all pods to query the DNS server for name resolution. With such a default policy in place, you can begin adding more permissive rules that allow for communication within a namespace. It is also recommended not to use empty label selector '{}' for namespaceSelector field in network policy definition, in case traffic need to be allowed between namespaces. This scheme can be further refined as required. Note that this only applies to pods within a single control plane; pods that belong to different virtual control planes cannot talk to each


## test-26 · multi_passages · en

**Question** : What is the difference between voluntary and involuntary disruptions, and which ones does a PodDisruptionBudget limit?

**Référence** : Involuntary disruptions are unavoidable failures (hardware, VM deleted, kernel panic, network partition, eviction for lack of resources); voluntary ones are actions by the application owner or cluster administrator (deleting a Pod or Deployment, draining a node). A PDB limits how many replicas are down at the same time from voluntary disruptions, though not all of them: deleting a Deployment or a Pod directly bypasses it.

**Réponse de l'assistant** :

> Involuntary disruptions are unavoidable cases like hardware failures or kernel panics [disruptions.md, Voluntary and involuntary disruptions]. Voluntary disruptions include actions initiated by application owners, such as deleting a deployment, or cluster administrators, such as draining a node [disruptions.md, Voluntary and involuntary disruptions]. A PodDisruptionBudget limits the number of pods down simultaneously due to voluntary disruptions [disruptions.md, Pod disruption budgets]. Involuntary disruptions cannot be prevented by PDBs but do count against the budget [disruptions.md, Pod disruption budgets].

**Affirmations** :

1. Involuntary disruptions are unavoidable cases like hardware failures or kernel panics [1]. — cite : [1]
2. Voluntary disruptions include actions initiated by application owners, such as deleting a deployment, or cluster administrators, such as draining a node [1][2]. — cite : [1], [2]
3. A PodDisruptionBudget limits the number of pods down simultaneously due to voluntary disruptions [5]. — cite : [5]
4. Involuntary disruptions cannot be prevented by PDBs but do count against the budget [4]. — cite : [4]

**Passages cités** :

- **[1] disruptions.md › Voluntary and involuntary disruptions**

  > Pods do not disappear until someone (a person or a controller) destroys them, or there is an unavoidable hardware or system software error. We call these unavoidable cases *involuntary disruptions* to an application. Examples are: - a hardware failure of the physical machine backing the node - cluster administrator deletes VM (instance) by mistake - cloud provider or hypervisor failure makes VM disappear - a kernel panic - the node disappears from the cluster due to cluster network partition - eviction of a pod due to the node being out-of-resources. Except for the out-of-resources condition, all these conditions should be familiar to most users; they are not specific to Kubernetes. We call other cases *voluntary disruptions*. These include both actions initiated by the application owner and those initiated by a Cluster Administrator. Typical application owner actions include: - deleting the deployment or other controller that manages the pod - updating a deployment's pod template causing a restart - directly deleting a pod (e.g. by accident) Cluster administrator actions include: -

- **[2] disruptions.md › Voluntary and involuntary disruptions**

  > ployment's pod template causing a restart - directly deleting a pod (e.g. by accident) Cluster administrator actions include: - Draining a node for repair or upgrade. - Draining a node from a cluster to scale the cluster down (learn about Node Autoscaling). - Removing a pod from a node to permit something else to fit on that node. These actions might be taken directly by the cluster administrator, or by automation run by the cluster administrator, or by your cluster hosting provider. Ask your cluster administrator or consult your cloud provider or distribution documentation to determine if any sources of voluntary disruptions are enabled for your cluster. If none are enabled, you can skip creating Pod Disruption Budgets. Caution: Not all voluntary disruptions are constrained by Pod Disruption Budgets. For example, deleting deployments or pods bypasses Pod Disruption Budgets.

- **[5] disruptions.md › Pod disruption budgets**

  > (Feature state: stable since Kubernetes v1.21) Kubernetes offers features to help you run highly available applications even when you introduce frequent voluntary disruptions. As an application owner, you can create a PodDisruptionBudget (PDB) for each application. A PDB limits the number of Pods of a replicated application that are down simultaneously from voluntary disruptions. For example, a quorum-based application would like to ensure that the number of replicas running is never brought below the number needed for a quorum. A web front end might want to ensure that the number of replicas serving load never falls below a certain percentage of the total. Cluster managers and hosting providers should use tools which respect PodDisruptionBudgets by calling the Eviction API instead of directly deleting pods or deployments. For example, the `kubectl drain` subcommand lets you mark a node as going out of service. When you run `kubectl drain`, the tool tries to evict all of the Pods on the Node you're taking out of service. The eviction request that `kubectl`

- **[4] disruptions.md › Pod disruption budgets**

  > "intended" number of pods is computed from the `.spec.replicas` of the workload resource that is managing those pods. The control plane discovers the owning workload resource by examining the `.metadata.ownerReferences` of the Pod. Involuntary disruptions cannot be prevented by PDBs; however they do count against the budget. Pods which are deleted or unavailable due to a rolling upgrade to an application do count against the disruption budget, but workload resources (such as Deployment and StatefulSet) are not limited by PDBs when doing rolling upgrades. Instead, the handling of failures during application updates is configured in the spec for the specific workload resource. It is recommended to set `AlwaysAllow` Unhealthy Pod Eviction Policy to your PodDisruptionBudgets to support eviction of misbehaving applications during a node drain. The default behavior is to wait for the application pods to become healthy before the drain can proceed. When a pod is evicted using the eviction API, it is gracefully


## test-27 · multi_passages · en

**Question** : What is a PriorityClass, and what happens when a high-priority Pod cannot be scheduled?

**Référence** : A non-namespaced object mapping a class name to an integer priority (up to 1 billion for user classes; higher is more important). If no node fits a pending Pod, preemption looks for a node where evicting lower-priority Pods lets it be scheduled.

**Réponse de l'assistant** :

> A _PriorityClass_ is a cluster-scoped API object that maps a priority class name to an integer priority value [advanced-pod-config.md, PriorityClasses]. When a high-priority Pod cannot be scheduled due to a lack of resources, the kube-scheduler tries to preempt lower priority Pods to make scheduling possible [advanced-pod-config.md, PriorityClasses][pod-priority-preemption.md, (introduction)]. If the Pod has `preemptionPolicy: Never`, it will not discard existing work but will wait in the scheduling queue until sufficient resources naturally become free [pod-priority-preemption.md, Non-preempting PriorityClass].

**Affirmations** :

1. A _PriorityClass_ is a cluster-scoped API object that maps a priority class name to an integer priority value [1]. — cite : [1]
2. When a high-priority Pod cannot be scheduled due to a lack of resources, the kube-scheduler tries to preempt lower priority Pods to make scheduling possible [1][2]. — cite : [1], [2]
3. If the Pod has `preemptionPolicy: — cite : rien (notée non d'office)
4. Never`, it will not discard existing work but will wait in the scheduling queue until sufficient resources naturally become free [3][4]. — cite : [3], [4]

**Passages cités** :

- **[1] advanced-pod-config.md › PriorityClasses**

  > _PriorityClasses_ allow you to set the importance of Pods relative to other Pods. If you assign a priority class to a Pod, Kubernetes sets the `.spec.priority` field for that Pod based on the PriorityClass you specified (you cannot set `.spec.priority` directly). If or when a Pod cannot be scheduled, and the problem is due to a lack of resources, the kube-scheduler tries to preempt lower priority Pods, in order to make scheduling of the higher priority Pod possible. A PriorityClass is a cluster-scoped API object that maps a priority class name to an integer priority value. Higher numbers indicate higher priority.

- **[2] pod-priority-preemption.md › (introduction)**

  > (Feature state: stable since Kubernetes v1.14) Pods can have _priority_. Priority indicates the importance of a Pod relative to other Pods. If a Pod cannot be scheduled, the scheduler tries to preempt (evict) lower priority Pods to make scheduling of the pending Pod possible. Warning: In a cluster where not all users are trusted, a malicious user could create Pods at the highest possible priorities, causing other Pods to be evicted/not get scheduled. An administrator can use ResourceQuota to prevent users from creating pods at high priorities. See limit Priority Class consumption by default for details.

- **[3] pod-priority-preemption.md › Non-preempting PriorityClass**

  > as is existing default behavior). If `preemptionPolicy` is set to `Never`, pods in that PriorityClass will be non-preempting. An example use case is for data science workloads. A user may submit a job that they want to be prioritized above other workloads, but do not wish to discard existing work by preempting running pods. The high priority job with `preemptionPolicy: Never` will be scheduled ahead of other queued pods, as soon as sufficient cluster resources "naturally" become free.

- **[4] pod-priority-preemption.md › Non-preempting PriorityClass**

  > (Feature state: stable since Kubernetes v1.24) Pods with `preemptionPolicy: Never` will be placed in the scheduling queue ahead of lower-priority pods, but they cannot preempt other pods. A non-preempting pod waiting to be scheduled will stay in the scheduling queue, until sufficient resources are free, and it can be scheduled. Non-preempting pods, like other pods, are subject to scheduler back-off. This means that if the scheduler tries these pods and they cannot be scheduled, they will be retried with lower frequency, allowing other pods with lower priority to be scheduled before them. Non-preempting pods may still be preempted by other, high-priority pods. `preemptionPolicy` defaults to `PreemptLowerPriority`, which will allow pods of that PriorityClass to preempt lower-priority pods (as is existing default behavior). If `preemptionPolicy` is set to `Never`, pods in that PriorityClass will be non


## test-28 · multi_passages · en

**Question** : How do I make a StorageClass the default, and which reclaim policy do its dynamically provisioned volumes get if none is set?

**Référence** : Set the annotation storageclass.kubernetes.io/is-default-class to true; a PVC without storageClassName then uses it. Without reclaimPolicy, the class defaults to Delete.

**Réponse de l'assistant** :

> To make a StorageClass the default, add the `storageclass.kubernetes.io/is-default-class` annotation to it [dynamic-provisioning.md, Defaulting Behavior]. If no reclaim policy is specified when creating a StorageClass, its dynamically provisioned volumes default to `Delete` [storage-classes.md, Reclaim policy].

**Affirmations** :

1. To make a StorageClass the default, add the `storageclass.kubernetes.io/is-default-class` annotation to it [2]. — cite : [2]
2. If no reclaim policy is specified when creating a StorageClass, its dynamically provisioned volumes default to `Delete` [1]. — cite : [1]

**Passages cités** :

- **[2] dynamic-provisioning.md › Defaulting Behavior**

  > Dynamic provisioning can be enabled on a cluster such that all claims are dynamically provisioned if no storage class is specified. A cluster administrator can enable this behavior by: - Marking one `StorageClass` object as *default*. - Making sure that the `DefaultStorageClass` admission controller is enabled on the API server. An administrator can mark a specific `StorageClass` as default by adding the `storageclass.kubernetes.io/is-default-class` annotation to it. When a default `StorageClass` exists in a cluster and a user creates a `PersistentVolumeClaim` with `storageClassName` unspecified, the `DefaultStorageClass` admission controller automatically adds the `storageClassName` field pointing to the default storage class. Note that if you set the `storageclass.kubernetes.io/is-default-class` annotation to true on more than one StorageClass in your cluster, and you then create a `PersistentVolumeClaim` with no `storageClassName` set, Kubernetes uses the most recently created default StorageClass.

- **[1] storage-classes.md › Reclaim policy**

  > PersistentVolumes that are dynamically created by a StorageClass will have the reclaim policy specified in the `reclaimPolicy` field of the class, which can be either `Delete` or `Retain`. If no `reclaimPolicy` is specified when a StorageClass object is created, it will default to `Delete`. PersistentVolumes that are created manually and managed via a StorageClass will have whatever reclaim policy they were assigned at creation.


## test-29 · multi_passages · fr

**Question** : Qu'est-ce qu'un opérateur Kubernetes, et qu'est-ce qu'une ressource personnalisée sur laquelle il s'appuie ?

**Référence** : Un opérateur est un client de l'API qui agit comme contrôleur d'une ressource personnalisée, pour étendre le comportement du cluster sans modifier Kubernetes. Une ressource personnalisée est une extension de l'API Kubernetes, absente d'une installation par défaut, enregistrée dynamiquement.

**Réponse de l'assistant** :

> Un opérateur Kubernetes est une extension logicielle qui utilise des ressources personnalisées pour gérer les applications et leurs composants [operator.md, (introduction)].  
> Une ressource personnalisée est une extension de l'API Kubernetes qui n'est pas nécessairement disponible dans une installation par défaut [custom-resources.md, Custom resources].  
> Les opérateurs agissent comme contrôleurs pour ces ressources personnalisées en utilisant l'API Kubernetes [operator.md, Operators in Kubernetes][operator.md, (introduction)].

**Affirmations** :

1. Un opérateur Kubernetes est une extension logicielle qui utilise des ressources personnalisées pour gérer les applications et leurs composants [4]. — cite : [4]
2. Une ressource personnalisée est une extension de l'API Kubernetes qui n'est pas nécessairement disponible dans une installation par défaut [3]. — cite : [3]
3. Les opérateurs agissent comme contrôleurs pour ces ressources personnalisées en utilisant l'API Kubernetes [2][4]. — cite : [2], [4]

**Passages cités** :

- **[4] operator.md › (introduction)**

  > Operators are software extensions to Kubernetes that make use of custom resources to manage applications and their components. Operators follow Kubernetes principles, notably the control loop.

- **[3] custom-resources.md › Custom resources**

  > A *resource* is an endpoint in the Kubernetes API that stores a collection of API objects of a certain kind; for example, the built-in *pods* resource contains a collection of Pod objects. A *custom resource* is an extension of the Kubernetes API that is not necessarily available in a default Kubernetes installation. It represents a customization of a particular Kubernetes installation. However, many core Kubernetes functions are now built using custom resources, making Kubernetes more modular. Custom resources can appear and disappear in a running cluster through dynamic registration, and cluster admins can update custom resources independently of the cluster itself. Once a custom resource is installed, users can create and access its objects using kubectl, just as they do for built-in resources like *Pods*.

- **[2] operator.md › Operators in Kubernetes**

  > Kubernetes is designed for automation. Out of the box, you get lots of built-in automation from the core of Kubernetes. You can use Kubernetes to automate deploying and running workloads, *and* you can automate how Kubernetes does that. Kubernetes' operator pattern concept lets you extend the cluster's behaviour without modifying the code of Kubernetes itself by linking controllers to one or more custom resources. Operators are clients of the Kubernetes API that act as controllers for a Custom Resource.


## test-30 · multi_passages · en

**Question** : How do I roll back a Deployment, and how many old revisions are kept by default?

**Référence** : With kubectl rollout undo, or --to-revision for a specific revision. By default 10 old ReplicaSets are kept (.spec.revisionHistoryLimit).

**Réponse de l'assistant** :

> To roll back a Deployment to the previous version, run the command `kubectl rollout undo deployment/nginx-deployment` [deployment.md, Rolling Back a Deployment > Rolling Back to a Previous Revision]. You can also specify a specific revision using `--to-revision=2` [deployment.md, Rolling Back a Deployment > Rolling Back to a Previous Revision]. By default, 10 old ReplicaSets are kept in the system [deployment.md, Writing a Deployment Spec > Revision History Limit][deployment.md, Clean up Policy].

**Affirmations** :

1. To roll back a Deployment to the previous version, run the command `kubectl rollout undo deployment/nginx-deployment` [3]. — cite : [3]
2. You can also specify a specific revision using `--to-revision=2` [3]. — cite : [3]
3. By default, 10 old ReplicaSets are kept in the system [1][4]. — cite : [1], [4]

**Passages cités** :

- **[3] deployment.md › Rolling Back a Deployment > Rolling Back to a Previous Revision**

  > Follow the steps given below to rollback the Deployment from the current version to the previous version, which is version 2. 1. Now you've decided to undo the current rollout and rollback to the previous revision: ```shell kubectl rollout undo deployment/nginx-deployment ``` The output is similar to this: ``` deployment.apps/nginx-deployment rolled back ``` Alternatively, you can rollback to a specific revision by specifying it with `--to-revision`: ```shell kubectl rollout undo deployment/nginx-deployment --to-revision=2 ``` The output is similar to this: ``` deployment.apps/nginx-deployment rolled back ``` For more details about rollout related commands, read `kubectl rollout`. The Deployment is now rolled back to a previous stable revision. As you can see, a `DeploymentRollback` event for rolling back to revision 2 is generated from Deployment controller. 2.

- **[1] deployment.md › Writing a Deployment Spec > Revision History Limit**

  > A Deployment's revision history is stored in the ReplicaSets it controls. `.spec.revisionHistoryLimit` is an optional field that specifies the number of old ReplicaSets to retain to allow rollback. These old ReplicaSets consume resources in `etcd` and crowd the output of `kubectl get rs`. The configuration of each Deployment revision is stored in its ReplicaSets; therefore, once an old ReplicaSet is deleted, you lose the ability to rollback to that revision of Deployment. By default, 10 old ReplicaSets will be kept, however its ideal value depends on the frequency and stability of new Deployments. More specifically, setting this field to zero means that all old ReplicaSets with 0 replicas will be cleaned up. In this case, a new Deployment rollout cannot be undone, since its revision history is cleaned up.

- **[4] deployment.md › Clean up Policy**

  > You can set `.spec.revisionHistoryLimit` field in a Deployment to specify how many old ReplicaSets for this Deployment you want to retain. The rest will be garbage-collected in the background. By default, it is 10. Note: Explicitly setting this field to 0, will result in cleaning up all the history of your Deployment thus that Deployment will not be able to roll back. The cleanup only starts **after** a Deployment reaches a complete state. If you set `.spec.revisionHistoryLimit` to 0, any rollout nonetheless triggers creation of a new ReplicaSet before Kubernetes removes the old one. Even with a non-zero revision history limit, you can have more ReplicaSets than the limit you configure. For example, if pods are crash looping, and there are multiple rolling updates events triggered over time, you might end up with more ReplicaSets than the `.spec.revisionHistoryLimit` because the Deployment never reaches a complete state.


## test-31 · multi_passages · en

**Question** : How can a container find the address of a Service: through environment variables or through DNS?

**Référence** : Both. Services existing when the container starts are exposed as environment variables such as FOO_SERVICE_HOST and FOO_SERVICE_PORT; with the DNS addon, a Service is reachable at my-svc.my-namespace.svc.cluster-domain.example.

**Réponse de l'assistant** :

> A container can find the address of a Service through environment variables or through DNS [service.md, Discovering services]. When using environment variables, the Service must be created before the client Pods exist [service.md, Discovering services > Environment variables]. Alternatively, if the DNS addon is enabled, Services are available via DNS [container-environment.md, Container environment > Cluster information]. For cross-namespace access, the service name must include the namespace qualifier (e.g., `my-service.my-ns`) [service.md, Discovering services > DNS].

**Affirmations** :

1. A container can find the address of a Service through environment variables or through DNS [5]. — cite : [5]
2. When using environment variables, the Service must be created before the client Pods exist [1]. — cite : [1]
3. Alternatively, if the DNS addon is enabled, Services are available via DNS [2]. — cite : [2]
4. For cross-namespace access, the service name must include the namespace qualifier (e.g., `my-service.my-ns`) [4]. — cite : [4]

**Passages cités** :

- **[5] service.md › Discovering services**

  > For clients running inside your cluster, Kubernetes supports two primary modes of finding a Service: environment variables and DNS.

- **[1] service.md › Discovering services > Environment variables**

  > _PRIMARY_PORT_6379_TCP_PORT=6379 REDIS_PRIMARY_PORT_6379_TCP_ADDR=10.0.0.11 ``` Note: When you have a Pod that needs to access a Service, and you are using the environment variable method to publish the port and cluster IP to the client Pods, you must create the Service *before* the client Pods come into existence. Otherwise, those client Pods won't have their environment variables populated. If you only use DNS to discover the cluster IP for a Service, you don't need to worry about this ordering issue. Kubernetes also supports and provides variables that are compatible with Docker Engine's "_legacy container links_" feature. You can read `makeLinkVariables` to see how this is implemented in Kubernetes.

- **[2] container-environment.md › Container environment > Cluster information**

  > A list of all services that were running when a Container was created is available to that Container as environment variables. This list is limited to services within the same namespace as the new Container's Pod and Kubernetes control plane services. For a service named *foo* that exposes a set of Pods, each running a container named *bar*, the following variables are defined: ```shell FOO_SERVICE_HOST=<the host the service is running on> FOO_SERVICE_PORT=<the port the service is running on> ``` Services have dedicated IP addresses and are available to the Container via DNS, if DNS addon is enabled.

- **[4] service.md › Discovering services > DNS**

  > You can (and almost always should) set up a DNS service for your Kubernetes cluster using an add-on. A cluster-aware DNS server, such as CoreDNS, watches the Kubernetes API for new Services and creates a set of DNS records for each one. If DNS has been enabled throughout your cluster then all Pods should automatically be able to resolve Services by their DNS name. For example, if you have a Service called `my-service` in a Kubernetes namespace `my-ns`, the control plane and the DNS Service acting together create a DNS record for `my-service.my-ns`. Pods in the `my-ns` namespace should be able to find the service by doing a name lookup for `my-service` (`my-service.my-ns` would also work). Pods in other namespaces must qualify the name as `my-service.my-ns`. These names will resolve to the cluster IP assigned for the Service. Kubernetes also supports DNS SRV (Service) records for named ports. If the `my-service.my-ns` Service has a port named `http


## test-33 · multi_passages · en

**Question** : How do ephemeral containers differ from regular containers, and when are they useful?

**Référence** : They have no resource or execution guarantees, are never restarted, cannot have ports or probes, and are added through the ephemeralcontainers API, not kubectl edit. They are useful for interactive troubleshooting when kubectl exec is not enough, for example with distroless images.

**Réponse de l'assistant** :

> Ephemeral containers lack guarantees for resources or execution and will never be automatically restarted [ephemeral-containers.md, Understanding ephemeral containers > What is an ephemeral container?]. They differ from regular containers because fields like `ports`, `livenessProbe`, `readinessProbe`, and `resources` are disallowed [ephemeral-containers.md, Understanding ephemeral containers > What is an ephemeral container?]. Ephemeral containers are created using a special `ephemeralcontainers` handler in the API rather than by adding them directly to `pod.spec` [ephemeral-containers.md, Understanding ephemeral containers > What is an ephemeral container?].
> 
> They are useful for interactive troubleshooting when `kubectl exec` is insufficient, such as when a container has crashed or lacks debugging utilities [ephemeral-containers.md, Uses for ephemeral containers]. This is particularly helpful for distroless images that do not include a shell or debugging tools [ephemeral-containers.md, Uses for ephemeral containers].

**Affirmations** :

1. Ephemeral containers lack guarantees for resources or execution and will never be automatically restarted [1]. — cite : [1]
2. They differ from regular containers because fields like `ports`, `livenessProbe`, `readinessProbe`, and `resources` are disallowed [1]. — cite : [1]
3. Ephemeral containers are created using a special `ephemeralcontainers` handler in the API rather than by adding them directly to `pod.spec` [1]. — cite : [1]
4. They are useful for interactive troubleshooting when `kubectl exec` is insufficient, such as when a container has crashed or lacks debugging utilities [2]. — cite : [2]
5. This is particularly helpful for distroless images that do not include a shell or debugging tools [2]. — cite : [2]

**Passages cités** :

- **[1] ephemeral-containers.md › Understanding ephemeral containers > What is an ephemeral container?**

  > Ephemeral containers differ from other containers in that they lack guarantees for resources or execution, and they will never be automatically restarted, so they are not appropriate for building applications. Ephemeral containers are described using the same `ContainerSpec` as regular containers, but many fields are incompatible and disallowed for ephemeral containers. - Ephemeral containers may not have ports, so fields such as `ports`, `livenessProbe`, `readinessProbe` are disallowed. - Pod resource allocations are immutable, so setting `resources` is disallowed. - For a complete list of allowed fields, see the EphemeralContainer reference documentation. Ephemeral containers are created using a special `ephemeralcontainers` handler in the API rather than by adding them directly to `pod.spec`, so it's not possible to add an ephemeral container using `kubectl edit`. Like regular containers, you may not change or remove an ephemeral container after you have added it to a Pod. Note: Ephemeral containers are not supported by static pods.

- **[2] ephemeral-containers.md › Uses for ephemeral containers**

  > Ephemeral containers are useful for interactive troubleshooting when `kubectl exec` is insufficient because a container has crashed or a container image doesn't include debugging utilities. In particular, distroless images enable you to deploy minimal container images that reduce attack surface and exposure to bugs and vulnerabilities. Since distroless images do not include a shell or any debugging utilities, it's difficult to troubleshoot distroless images using `kubectl exec` alone. When using ephemeral containers, it's helpful to enable process namespace sharing so you can view processes in other containers.


## test-34 · multi_passages · en

**Question** : What is a projected volume, and how can it give a Pod a service account token?

**Référence** : A projected volume maps several volume sources (secret, downwardAPI, configMap, serviceAccountToken, clusterTrustBundle, podCertificate) into one directory. A serviceAccountToken source injects a token for the Pod's ServiceAccount at a given path, with an intended audience and a validity (expirationSeconds, 1 hour by default).

**Réponse de l'assistant** :

> A `projected` volume maps several existing volume sources into the same directory [projected-volumes.md, Introduction]. It can provide a service account token by including a `serviceAccountToken` source within the Pod specification [projected-volumes.md, Introduction][service-accounts.md, … > Assign a ServiceAccount to a Pod > Manually retrieve ServiceAccount credentials]. The kubelet then adds this token to the Pod as a projected volume, which expires automatically and rotates before expiration [service-accounts.md, … > Assign a ServiceAccount to a Pod > Manually retrieve ServiceAccount credentials][secret.md, Types of Secret > ServiceAccount token Secrets].

**Affirmations** :

1. A `projected` volume maps several existing volume sources into the same directory [2]. — cite : [2]
2. It can provide a service account token by including a `serviceAccountToken` source within the Pod specification [2][3]. — cite : [2], [3]
3. The kubelet then adds this token to the Pod as a projected volume, which expires automatically and rotates before expiration [3][5]. — cite : [3], [5]

**Passages cités** :

- **[2] projected-volumes.md › Introduction**

  > A `projected` volume maps several existing volume sources into the same directory. Currently, the following types of volume sources can be projected: * `secret` * `downwardAPI` * `configMap` * `serviceAccountToken` * `clusterTrustBundle` * `podCertificate` All sources are required to be in the same namespace as the Pod. For more details, see the all-in-one volume design document.

- **[3] service-accounts.md › How to use service accounts > Assign a ServiceAccount to a Pod > Manually retrieve ServiceAccount credentials**

  > If you need the credentials for a ServiceAccount to mount in a non-standard location, or for an audience that isn't the API server, use one of the following methods: * TokenRequest API (recommended): Request a short-lived service account token from within your own *application code*. The token expires automatically and can rotate upon expiration. If you have a legacy application that is not aware of Kubernetes, you could use a sidecar container within the same pod to fetch these tokens and make them available to the application workload. * Token Volume Projection (also recommended): In Kubernetes v1.20 and later, use the Pod specification to tell the kubelet to add the service account token to the Pod as a *projected volume*. Projected tokens expire automatically, and the kubelet rotates the token before it expires. * Service Account Token Secrets (not recommended): You can mount service account tokens as Kubernetes Secrets in Pods. These tokens don't expire and don't rotate. In versions prior to v1.24,

- **[5] secret.md › Types of Secret > ServiceAccount token Secrets**

  > A `kubernetes.io/service-account-token` type of Secret is used to store a token credential that identifies a ServiceAccount. This is a legacy mechanism that provides long-lived ServiceAccount credentials to Pods. In Kubernetes v1.22 and later, the recommended approach is to obtain a short-lived, automatically rotating ServiceAccount token by using the `TokenRequest` API instead. You can get these short-lived tokens using the following methods: * Call the `TokenRequest` API either directly or by using an API client like `kubectl`. For example, you can use the `kubectl create token` command. * Request a mounted token in a projected volume in your Pod manifest. Kubernetes creates the token and mounts it in the Pod. The token is automatically invalidated when the Pod that it's mounted in is deleted. For details, see Launch a Pod using service account token projection. Note: You should only create a ServiceAccount token Secret if you can't use the `TokenRequest


## test-35 · multi_passages · en

**Question** : Which DNS records can a Pod get, and how do the hostname and subdomain fields change its name?

**Référence** : Under the older kube-dns scheme (before the DNS specification), a Pod had a record like 172-17-0-3.default.pod.cluster.local; some cluster DNS servers, such as CoreDNS, also provide A records like <pod-ip>.<service>.<namespace>.svc.<cluster-domain> for Pods behind a Service. The hostname is metadata.name unless spec.hostname is set; with spec.subdomain, the FQDN becomes hostname.subdomain.namespace.svc.cluster-domain, and the DNS server returns records for it if a headless Service named like the subdomain exists in the namespace.

**Réponse de l'assistant** :

> A Pod can obtain A and/or AAAA records if it has both `hostname` and `subdomain` fields set [pod-hostname.md, Hostname with pod's hostname and subdomain fields]. The `hostname` field overrides the Pod's name as observed from within the container [pod-hostname.md, Hostname with pod's hostname and subdomain fields], while the `subdomain` field indicates the Pod belongs to a subdomain within its namespace [pod-hostname.md, Hostname with pod's hostname and subdomain fields]. When both are configured, the fully qualified domain name (FQDN) is constructed by combining them with the namespace and cluster domain suffixes [pod-hostname.md, Hostname with pod's hostname and subdomain fields]. If only the `subdomain` is set without a `hostname`, DNS records are created for the headless Service instead of the Pod's specific FQDN [dns-pod-service.md, Pods > Pod's hostname and subdomain fields].

**Affirmations** :

1. A Pod can obtain A and/or AAAA records if it has both `hostname` and `subdomain` fields set [4]. — cite : [4]
2. The `hostname` field overrides the Pod's name as observed from within the container [4], while the `subdomain` field indicates the Pod belongs to a subdomain within its namespace [4]. — cite : [4]
3. When both are configured, the fully qualified domain name (FQDN) is constructed by combining them with the namespace and cluster domain suffixes [4]. — cite : [4]
4. If only the `subdomain` is set without a `hostname`, DNS records are created for the headless Service instead of the Pod's specific FQDN [5]. — cite : [5]

**Passages cités** :

- **[4] pod-hostname.md › Hostname with pod's hostname and subdomain fields**

  > The Pod spec includes an optional `hostname` field. When set, this value takes precedence over the Pod's `metadata.name` as the hostname (observed from within the Pod). For example, a Pod with spec.hostname set to `my-host` will have its hostname set to `my-host`. The Pod spec also includes an optional `subdomain` field, indicating the Pod belongs to a subdomain within its namespace. If a Pod has `spec.hostname` set to "foo" and spec.subdomain set to "bar" in the namespace `my-namespace`, its hostname becomes `foo` and its fully qualified domain name (FQDN) becomes `foo.bar.my-namespace.svc.cluster-domain.example` (observed from within the Pod). When both hostname and subdomain are set, the cluster's DNS server will create A and/or AAAA records based on these fields. Refer to: Pod's hostname and subdomain fields.

- **[5] dns-pod-service.md › Pods > Pod's hostname and subdomain fields**

  > any endpoint addresses, along with its IP. Note: A and AAAA records are not created for Pod names since `hostname` is missing for the Pod. A Pod with no `hostname` but with `subdomain` will only create the A or AAAA record for the headless Service (`busybox-subdomain.my-namespace.svc.cluster-domain.example`), pointing to the Pods' IP addresses. Also, the Pod needs to be ready in order to have a record unless `publishNotReadyAddresses=True` is set on the Service.


## test-46 · ambigue · en

**Question** : How do I set restartPolicy: Always on a Job's Pods so they keep running?

**Référence** : False premise: at the Pod level, a Job's Pod template only allows restartPolicy Never or OnFailure; Always is not allowed. (Only an init container may set restartPolicy: Always, to run as a sidecar; that does not keep the Job's Pods running.)

**Réponse de l'assistant** :

> To set `restartPolicy: Always` on a Job's Pods, you must enable the `SidecarContainers` feature gate [pods/_index.md, Pods with multiple containers]. This allows you to specify `restartPolicy: Always` for init containers, treating them as sidecars that run during the entire Pod lifetime [pods/_index.md, Pods with multiple containers]. You can also define this policy for app containers within the Pod specification [pod-lifecycle.md, … > Container restarts > Individual container restart policy and rules].

**Affirmations** :

1. Always` on a Job's Pods, you must enable the `SidecarContainers` feature gate [3]. — cite : [3]
2. This allows you to specify `restartPolicy: — cite : rien (notée non d'office)
3. Always` for init containers, treating them as sidecars that run during the entire Pod lifetime [3]. — cite : [3]
4. You can also define this policy for app containers within the Pod specification [5]. — cite : [5]

**Passages cités** :

- **[3] pods/_index.md › Pods with multiple containers**

  > hesive unit of service—for example, one container serving data stored in a shared volume to the public, while a separate sidecar container refreshes or updates those files. The Pod wraps these containers, storage resources, and an ephemeral network identity together as a single unit. For example, you might have a container that acts as a web server for files in a shared volume, and a separate sidecar container that updates those files from a remote source, as in the following diagram: Some Pods have init containers as well as app containers. By default, init containers run and complete before the app containers are started. You can also have sidecar containers that provide auxiliary services to the main application Pod (for example: a service mesh). (Feature gate: SidecarContainers) Enabled by default, the `SidecarContainers` feature gate allows you to specify `restartPolicy: Always` for init containers. Setting the `Always` restart policy ensures that the containers where you set it are treated as _sidecars_ that are kept running during the entire lifetime of the Pod. Contain

- **[5] pod-lifecycle.md › How Pods handle problems with containers > Container restarts > Individual container restart policy and rules**

  > : restartPolicy: OnFailure containers: - name: try-once-container # This container will run only once because the restartPolicy is Never. image: registry.k8s.io/busybox:1.27.2 command: ['sh', '-c', 'echo "Only running once" && sleep 10 && exit 1'] restartPolicy: Never - name: on-failure-container # This container will be restarted on failure. image: registry.k8s.io/busybox:1.27.2 command: ['sh', '-c', 'echo "Keep restarting" && sleep 1800 && exit 1'] ``` A Pod with `Always` restart policy with an init container that only execute once. If the init container fails, the Pod fails. This allows the Pod to fail if the initialization failed, but also keep running once the initialization succeeds: ```yaml apiVersion: v1 kind: Pod metadata: name: fail-pod-if-init-fails spec: restartPolicy


## test-47 · ambigue · fr

**Question** : Puisque les Secrets sont chiffrés par défaut dans etcd, faut-il faire autre chose pour les protéger ?

**Référence** : Prémisse fausse : par défaut, les Secrets sont stockés non chiffrés dans etcd. Il faut activer le chiffrement au repos, limiter l'accès par RBAC, restreindre l'accès aux conteneurs qui en ont besoin, et envisager un gestionnaire de secrets externe.

**Réponse de l'assistant** :

> Non, les Secrets ne sont pas chiffrés par défaut dans `etcd` [secrets-good-practices.md, Cluster administrators > Configure encryption at rest].  
> Vous devez configurer le chiffrement des données de vos Secrets dans `etcd` [secrets-good-practices.md, Cluster administrators > Configure encryption at rest].  
> Pour des instructions supplémentaires, consultez la documentation sur le chiffrement des données de Secrets au repos [secrets-good-practices.md, Cluster administrators > Configure encryption at rest].

**Affirmations** :

1. Non, les Secrets ne sont pas chiffrés par défaut dans `etcd` [2]. — cite : [2]
2. Vous devez configurer le chiffrement des données de vos Secrets dans `etcd` [2]. — cite : [2]
3. Pour des instructions supplémentaires, consultez la documentation sur le chiffrement des données de Secrets au repos [2]. — cite : [2]

**Passages cités** :

- **[2] secrets-good-practices.md › Cluster administrators > Configure encryption at rest**

  > By default, Secret objects are stored unencrypted in etcd. You should configure encryption of your Secret data in `etcd`. For instructions, refer to Encrypt Secret Data at Rest.


## test-48 · ambigue · en

**Question** : Since a label is unique to one object, how do I find the object that carries it?

**Référence** : False premise: unlike names and UIDs, labels do not provide uniqueness; many objects can carry the same label. A label selector returns the set of matching objects.

**Réponse de l'assistant** :

> Labels are not unique across objects; multiple objects can carry the same label key and value [labels.md, Motivation][labels.md, (introduction)]. You cannot find an object solely based on a specific label because labels do not provide uniqueness [labels.md, Label selectors]. To identify a set of objects, you must use a label selector which matches all specified requirements [labels.md, Label selectors]. The API supports equality-based or set-based selectors to filter objects by these labels [labels.md, Label selectors > Equality-based requirement][labels.md, Label selectors].

**Affirmations** :

1. Labels are not unique across objects; — cite : rien (notée non d'office)
2. multiple objects can carry the same label key and value [1][2]. — cite : [1], [2]
3. You cannot find an object solely based on a specific label because labels do not provide uniqueness [5]. — cite : [5]
4. To identify a set of objects, you must use a label selector which matches all specified requirements [5]. — cite : [5]
5. The API supports equality-based or set-based selectors to filter objects by these labels [4][5]. — cite : [4], [5]

**Passages cités** :

- **[1] labels.md › Motivation**

  > `"partition" : "customerA"`, `"partition" : "customerB"` * `"track" : "daily"`, `"track" : "weekly"` These are examples of commonly used labels; you are free to develop your own conventions. Keep in mind that label Key must be unique for a given object.

- **[2] labels.md › (introduction)**

  > _Labels_ are key/value pairs that are attached to objects such as Pods. Labels are intended to be used to specify identifying attributes of objects that are meaningful and relevant to users, but do not directly imply semantics to the core system. Labels can be used to organize and to select subsets of objects. Labels can be attached to objects at creation time and subsequently added and modified at any time. Each object can have a set of key/value labels defined. Each Key must be unique for a given object. ```json "metadata": { "labels": { "key1" : "value1", "key2" : "value2" } } ``` Labels allow for efficient queries and watches and are ideal for use in UIs and CLIs. Non-identifying information should be recorded using annotations.

- **[5] labels.md › Label selectors**

  > Unlike names and UIDs, labels do not provide uniqueness. In general, we expect many objects to carry the same label(s). Via a _label selector_, the client/user can identify a set of objects. The label selector is the core grouping primitive in Kubernetes. The API currently supports two types of selectors: _equality-based_ and _set-based_. A label selector can be made of multiple _requirements_ which are comma-separated. In the case of multiple requirements, all must be satisfied so the comma separator acts as a logical _AND_ (`&&`) operator. The semantics of empty or non-specified selectors are dependent on the context, and API types that use selectors should document the validity and meaning of them. Note: For some API types, such as ReplicaSets, the label selectors of two instances must not overlap within a namespace, or the controller can see that as conflicting instructions and fail to determine how many replicas should be present. Caution: For both equality-based and set-based conditions there is no logical _OR_ (`||`) operator. Ensure your filter statements are structured accordingly.

- **[4] labels.md › Label selectors > Equality-based requirement**

  > _Equality-_ or _inequality-based_ requirements allow filtering by label keys and values. Matching objects must satisfy all of the specified label constraints, though they may have additional labels as well. Three kinds of operators are admitted `=`,`==`,`!=`. The first two represent _equality_ (and are synonyms), while the latter represents _inequality_. For example: ``` environment = production tier != frontend ``` The former selects all resources with key equal to `environment` and value equal to `production`. The latter selects all resources with key equal to `tier` and value distinct from `frontend`, and all resources with no labels with the `tier` key. One could filter for resources in `production` excluding `frontend` using the comma operator: `environment=production,tier!=frontend` One usage scenario for equality-based label requirement is for Pods to specify node selection criteria. For example, the sample Pod below selects nodes where the `accelerator` label exists and is set to


## test-49 · ambigue · en

**Question** : Which ConfigMap option encrypts the passwords I store in it?

**Référence** : False premise: a ConfigMap provides no secrecy or encryption; confidential data belongs in a Secret, or needs a third-party tool.

**Réponse de l'assistant** :

> No passage states that a ConfigMap option can encrypt passwords stored within it.  
> ConfigMaps do not provide secrecy or encryption [configmap.md, (introduction)].  
> Confidential data should be stored in a Secret instead of a ConfigMap [configmap.md, (introduction)].  
> Secrets stored within etcd are encrypted at rest, but this applies to the Secret API, not ConfigMaps [security-checklist.md, Secrets].

**Affirmations** :

1. No passage states that a ConfigMap option can encrypt passwords stored within it. — cite : rien (notée non d'office)
2. ConfigMaps do not provide secrecy or encryption [1]. — cite : [1]
3. Confidential data should be stored in a Secret instead of a ConfigMap [1]. — cite : [1]
4. Secrets stored within etcd are encrypted at rest, but this applies to the Secret API, not ConfigMaps [5]. — cite : [5]

**Passages cités** :

- **[1] configmap.md › (introduction)**

  > Caution: ConfigMap does not provide secrecy or encryption. If the data you want to store are confidential, use a Secret rather than a ConfigMap, or use additional (third party) tools to keep your data private.

- **[5] security-checklist.md › Secrets**

  > - [ ] ConfigMaps are not used to hold confidential data. - [ ] Encryption at rest is configured for the Secret API. - [ ] If appropriate, a mechanism to inject secrets stored in third-party storage is deployed and available. - [ ] Service account tokens are not mounted in pods that don't require them. - [ ] Bound service account token volume is in-use instead of non-expiring tokens. Secrets required for pods should be stored within Kubernetes Secrets as opposed to alternatives such as ConfigMap. Secret resources stored within etcd should be encrypted at rest. Pods needing secrets should have these automatically mounted through volumes, preferably stored in memory like with the `emptyDir.medium` option. Mechanism can be used to also inject secrets from third-party storages as volume, like the Secrets Store CSI Driver. This should be done preferentially as compared to providing the pods service account RBAC access to secrets. This would allow adding secrets into the pod as environment variables or files. Please note that


## test-50 · ambigue · en

**Question** : After I delete a Pod that I created directly, how long does Kubernetes take to recreate it on another node?

**Référence** : False premise: a Pod created directly (bare Pod) is not replaced; only a controller such as a ReplicationController, ReplicaSet or Deployment replaces deleted Pods.

**Réponse de l'assistant** :

> The provided passages do not contain information about the time it takes for Kubernetes to recreate a Pod after you delete one directly. [pod-lifecycle.md, Pod lifetime > Pods and fault recovery][pods/_index.md, Working with Pods] They explain that Pods are ephemeral and can be replaced by new ones, but they do not specify the duration of this process. [pod-lifecycle.md, Pod lifetime > Pods and fault recovery]

**Affirmations** :

1. The provided passages do not contain information about the time it takes for Kubernetes to recreate a Pod after you delete one directly. — cite : rien (notée non d'office)
2. [1][3] They explain that Pods are ephemeral and can be replaced by new ones, but they do not specify the duration of this process. [1] — cite : [1], [3]

**Passages cités** :

- **[1] pod-lifecycle.md › Pod lifetime > Pods and fault recovery**

  > If one of the containers in the Pod fails, then Kubernetes may try to restart that specific container. Read How Pods handle problems with containers to learn more. Pods can however fail in a way that the cluster cannot recover from, and in that case Kubernetes does not attempt to heal the Pod further; instead, Kubernetes deletes the Pod and relies on other components to provide automatic healing. If a Pod is scheduled to a node and that node then fails, the Pod is treated as unhealthy and Kubernetes eventually deletes the Pod. A Pod won't survive an eviction due to a lack of resources or Node maintenance. Kubernetes uses a higher-level abstraction, called a controller, that handles the work of managing the relatively disposable Pod instances. A given Pod (as defined by a UID) is never "rescheduled" to a different node; instead, that Pod can be replaced by a new, near-identical Pod. If you make a replacement Pod, it can even have same name (as in `.metadata.name`) that the old Pod had

- **[3] pods/_index.md › Working with Pods**

  > You'll rarely create individual Pods directly in Kubernetes—even singleton Pods. This is because Pods are designed as relatively ephemeral, disposable entities. When a Pod gets created (directly by you, or indirectly by a controller), the new Pod is scheduled to run on a node in your cluster. The Pod remains on that node until the Pod finishes execution, the Pod object is deleted, the Pod is *evicted* for lack of resources, or the node fails. Note: Restarting a container in a Pod should not be confused with restarting a Pod. A Pod is not a process, but an environment for running container(s). A Pod persists until it is deleted. The name of a Pod must be a valid DNS subdomain value, but this can produce unexpected results for the Pod hostname. For best compatibility, the name should follow the more restrictive rules for a DNS label.


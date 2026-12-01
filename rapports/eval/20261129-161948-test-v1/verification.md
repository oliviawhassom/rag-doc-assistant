# Vérification de la notation

8 questions tirées au hasard (graine 42) parmi les 38 notées par Claude (Anthropic, modèle claude-opus-5-5), dans la conversation du projet.

Pour chaque ligne de `verification.csv`, lire ici la question, la réponse et le passage, puis la note proposée et sa justification. Dans la colonne **accord**, écrire **oui** si la note te paraît juste, **non** sinon. Il ne s'agit pas de tout refaire : il suffit de vérifier que la justification tient debout.


## test-02 · un_passage · en

**Question** : Which fields can be used in a field selector for every resource type?

**Réponse attendue** : metadata.name and metadata.namespace; other supported fields vary by resource type, and an unsupported field selector produces an error.

**Réponse de l'assistant** :

> For every custom resource type, the `metadata.name` and `metadata.namespace` fields can be used in field selectors [custom-resources.md, Custom resource field selectors][field-selectors.md, Supported fields > Custom resources fields]. Additionally, any other fields declared in a CustomResourceDefinition's `spec.versions[*].selectableFields` may also be used if included there [custom-resources.md, Custom resource field selectors][field-selectors.md, Supported fields > Custom resources fields].

**Notes proposées** :

- **Exactitude** → **non** : La question porte sur tous les types de ressources ; la réponse ne parle que des ressources personnalisées (custom resources).
- **Phrase 1** — « For every custom resource type, the `metadata.name` and `metadata.namespace` fields can be used in field selectors [1][2]. » → **oui** : Les deux passages disent que toutes les ressources personnalisées acceptent metadata.name et metadata.namespace
- **Phrase 2** — « Additionally, any other fields declared in a CustomResourceDefinition's `spec.versions[*].selectableFields` may also be used if included there [1][2]. » → **oui** : Les deux passages parlent de spec.versions[*].selectableFields
- **Citation [1]** — « [1] custom-resources.md › Custom resource field selectors » → **oui** : Le passage contient l'information citée
- **Citation [2]** — « [2] field-selectors.md › Supported fields > Custom resources fields » → **oui** : Le passage contient l'information citée

**Passages cités** :

- **[1] custom-resources.md › Custom resource field selectors**

  > Field Selectors let clients select custom resources based on the value of one or more resource fields. All custom resources support the `metadata.name` and `metadata.namespace` field selectors. Fields declared in a CustomResourceDefinition may also be used with field selectors when included in the `spec.versions[*].selectableFields` field of the CustomResourceDefinition.

- **[2] field-selectors.md › Supported fields > Custom resources fields**

  > All custom resource types support the `metadata.name` and `metadata.namespace` fields. Additionally, the `spec.versions[*].selectableFields` field of a CustomResourceDefinition declares which other fields in a custom resource may be used in field selectors. See selectable fields for custom resources for more information about how to use field selectors with CustomResourceDefinitions.


## test-08 · un_passage · en

**Question** : Which lifecycle hooks are exposed to containers?

**Réponse attendue** : PostStart, run right after the container is created (concurrently with its entrypoint), and PreStop, called right before the container is terminated.

**Réponse de l'assistant** :

> Two lifecycle hooks are exposed to Containers: `PostStart` and `PreStop`. [container-lifecycle-hooks.md, Container hooks]
> 
> The `PostStart` hook runs immediately after a container is created concurrently with its entrypoint. [container-lifecycle-hooks.md, Container hooks][container-lifecycle-hooks.md, Container hooks > Hook handler execution]
> 
> The `PreStop` hook is called immediately before a container is terminated due to an API request or management event. [container-lifecycle-hooks.md, Container hooks]

**Notes proposées** :

- **Exactitude** → **oui** : PostStart et PreStop, avec leur rôle.
- **Phrase 1** — « Two lifecycle hooks are exposed to Containers: `PostStart` and `PreStop`. [4] » → **oui** : « There are two hooks that are exposed to Containers: PostStart … PreStop » (phrase coupée au deux-points, comptée à tort sans citation ; corrigé, D28)
- **Phrase 2** — « The `PostStart` hook runs immediately after a container is created concurrently with its entrypoint. [4][5] » → **oui** : Le passage dit que PostStart s'exécute juste après la création, en même temps que l'ENTRYPOINT
- **Phrase 3** — « The `PreStop` hook is called immediately before a container is terminated due to an API request or management event. [4] » → **oui** : Le passage dit que PreStop est appelé juste avant l'arrêt
- **Citation [4]** — « [4] container-lifecycle-hooks.md › Container hooks » → **oui** : Section exacte
- **Citation [5]** — « [5] container-lifecycle-hooks.md › Container hooks > Hook handler execution » → **oui** : Détaille l'exécution de PostStart

**Passages cités** :

- **[4] container-lifecycle-hooks.md › Container hooks**

  > There are two hooks that are exposed to Containers: `PostStart` This hook is executed immediately after a container is created. It runs **concurrently** with the container's `ENTRYPOINT` (main process), meaning the hook may run before, during, or after the main process starts. No parameters are passed to the handler. Note: While the hook runs concurrently with the container process, it can delay container status updates; the container may not transition to `Running` until the hook completes. `PreStop` This hook is called immediately before a container is terminated due to an API request or management event such as a liveness/startup probe failure, preemption, resource contention and others. A call to the `PreStop` hook fails if the container is already in a terminated or completed state and the hook must complete before the TERM signal to stop the container can be sent. The Pod's termination grace period countdown begins before the `PreStop` hook is executed, so regardless of the outcome of the handler, the container will eventually terminate within the Pod's termination grace period. No parameters are passed to

- **[5] container-lifecycle-hooks.md › Container hooks > Hook handler execution**

  > When a Container lifecycle management hook is called, the Kubernetes management system executes the handler according to the hook action, `httpGet`, `tcpSocket` (deprecated) and `sleep` are executed by the kubelet process, and `exec` is executed in the container. The `PostStart` hook handler call is initiated when a container is created, meaning the container ENTRYPOINT and the `PostStart` hook are triggered simultaneously. (This means it generally doesn't make sense to use an HTTP hook for `PostStart`, since there is no guarantee that the container's process will have fully started up when the hook runs.) If the `PostStart` hook takes too long to execute or if it hangs, it can prevent the container from transitioning to a `running` state. `PreStop` hooks are not executed asynchronously from the signal to stop the Container; the hook must complete its execution before the TERM signal can be sent. If a `PreStop` hook hangs during execution, the Pod's phase will be `Terminating` and remain there until the Pod is


## test-09 · un_passage · en

**Question** : What is a VolumeSnapshot?

**Réponse attendue** : A request by a user for a snapshot of a volume, similar to a PersistentVolumeClaim; the snapshot itself is a VolumeSnapshotContent, similar to a PersistentVolume.

**Réponse de l'assistant** :

> A `VolumeSnapshot` represents a snapshot of a volume on a storage system [volume-snapshots.md, (introduction)]. It is a request for a snapshot of a volume by a user, similar to a PersistentVolumeClaim [volume-snapshots.md, Introduction]. These objects are CRDs, not part of the core API [volume-snapshots.md, Introduction].

**Notes proposées** :

- **Exactitude** → **oui** : Demande d'instantané par un utilisateur, comparable à un PVC : comme la référence.
- **Phrase 1** — « A `VolumeSnapshot` represents a snapshot of a volume on a storage system [1]. » → **oui** : Phrase du passage
- **Phrase 2** — « It is a request for a snapshot of a volume by a user, similar to a PersistentVolumeClaim [2]. » → **oui** : Phrase du passage
- **Phrase 3** — « These objects are CRDs, not part of the core API [3]. » → **oui** : « are CRDs, not part of the core API »
- **Citation [1]** — « [1] volume-snapshots.md › (introduction) » → **oui** : Contient la définition
- **Citation [2]** — « [2] volume-snapshots.md › Introduction » → **oui** : Contient la comparaison avec le PVC
- **Citation [3]** — « [3] volume-snapshots.md › Introduction » → **oui** : Contient la mention CRD

**Passages cités** :

- **[1] volume-snapshots.md › (introduction)**

  > In Kubernetes, a _VolumeSnapshot_ represents a snapshot of a volume on a storage system. This document assumes that you are already familiar with Kubernetes persistent volumes.

- **[2] volume-snapshots.md › Introduction**

  > Similar to how API resources `PersistentVolume` and `PersistentVolumeClaim` are used to provision volumes for users and administrators, `VolumeSnapshotContent` and `VolumeSnapshot` API resources are provided to create volume snapshots for users and administrators. A `VolumeSnapshotContent` is a snapshot taken from a volume in the cluster that has been provisioned by an administrator. It is a resource in the cluster just like a PersistentVolume is a cluster resource. A `VolumeSnapshot` is a request for snapshot of a volume by a user. It is similar to a PersistentVolumeClaim. `VolumeSnapshotClass` allows you to specify different attributes belonging to a `VolumeSnapshot`. These attributes may differ among snapshots taken from the same volume on the storage system and therefore cannot be expressed by using the same `StorageClass` of a `PersistentVolumeClaim`. Volume snapshots provide Kubernetes users with a standardized way to copy a volume's contents at a particular point in time

- **[3] volume-snapshots.md › Introduction**

  > Claim`. Volume snapshots provide Kubernetes users with a standardized way to copy a volume's contents at a particular point in time without creating an entirely new volume. This functionality enables, for example, database administrators to backup databases before performing edit or delete modifications. Users need to be aware of the following when using this feature: - API Objects `VolumeSnapshot`, `VolumeSnapshotContent`, and `VolumeSnapshotClass` are CRDs, not part of the core API. - `VolumeSnapshot` support is only available for CSI drivers. - As part of the deployment process of `VolumeSnapshot`, the Kubernetes team provides a snapshot controller to be deployed into the control plane, and a sidecar helper container called csi-snapshotter to be deployed together with the CSI driver. The snapshot controller watches `VolumeSnapshot` and `VolumeSnapshotContent` objects and is responsible for the creation and deletion of `VolumeSnapshotContent` object. The sidecar


## test-10 · un_passage · en

**Question** : What are the three Pod Security Standards profiles?

**Réponse attendue** : Privileged (unrestricted), Baseline (minimally restrictive, prevents known privilege escalations) and Restricted (heavily restricted, follows Pod hardening best practices).

**Réponse de l'assistant** :

> The three Pod Security Standards profiles are Privileged, Baseline, and Restricted [pod-security-standards.md, (introduction)]. The Privileged profile provides unrestricted permissions, while the Baseline profile minimally restricts known privilege escalations [pod-security-standards.md, (introduction)]. The Restricted profile heavily restricts settings following current hardening best practices [pod-security-standards.md, (introduction)].

**Notes proposées** :

- **Exactitude** → **oui** : Les trois profils et leur description.
- **Phrase 1** — « The three Pod Security Standards profiles are Privileged, Baseline, and Restricted [1]. » → **oui** : Tableau du passage
- **Phrase 2** — « The Privileged profile provides unrestricted permissions, while the Baseline profile minimally restricts known privilege escalations [1]. » → **oui** : Descriptions du tableau
- **Phrase 3** — « The Restricted profile heavily restricts settings following current hardening best practices [1]. » → **oui** : Description du tableau
- **Citation [1]** — « [1] pod-security-standards.md › (introduction) » → **oui** : Section exacte

**Passages cités** :

- **[1] pod-security-standards.md › (introduction)**

  > The Pod Security Standards define three different _policies_ to broadly cover the security spectrum. These policies are _cumulative_ and range from highly-permissive to highly-restrictive. This guide outlines the requirements of each policy. | Profile | Description | | ------ | ----------- | | Privileged | Unrestricted policy, providing the widest possible level of permissions. This policy allows for known privilege escalations. | | Baseline | Minimally restrictive policy which prevents known privilege escalations. Allows the default (minimally specified) Pod configuration. | | Restricted | Heavily restricted policy, following current Pod hardening best practices. |


## test-16 · un_passage · en

**Question** : What do control plane components use Leases for in a highly available cluster?

**Réponse attendue** : For leader election: kube-controller-manager and kube-scheduler use Leases so that only one instance is active while the others stand by.

**Réponse de l'assistant** :

> Control plane components use Leases to ensure only one instance of a component is running at any given time [leases.md, Leader election]. They perform leader election among multiple instances in a high-availability cluster [coordinated-leader-election.md, Leader selection for Kubernetes components]. This allows only one instance to act as the leader while others remain on standby [leases.md, Leader election]. Compatible control plane components automatically use the Lease API for this purpose when specific feature gates and API groups are enabled [coordinated-leader-election.md, Component configuration].

**Notes proposées** :

- **Exactitude** → **oui** : L'élection d'un leader : une seule instance active, les autres en attente.
- **Phrase 1** — « Control plane components use Leases to ensure only one instance of a component is running at any given time [1]. » → **oui** : Phrase du passage
- **Phrase 2** — « They perform leader election among multiple instances in a high-availability cluster [5]. » → **oui** : Phrase du passage
- **Phrase 3** — « This allows only one instance to act as the leader while others remain on standby [1]. » → **oui** : « other instances are on stand-by »
- **Phrase 4** — « Compatible control plane components automatically use the Lease API for this purpose when specific feature gates and API groups are enabled [4]. » → **oui** : Le passage décrit l'activation par feature gate et groupe d'API
- **Citation [1]** — « [1] leases.md › Leader election » → **oui** : Section exacte
- **Citation [5]** — « [5] coordinated-leader-election.md › Leader selection for Kubernetes components » → **oui** : Section exacte
- **Citation [4]** — « [4] coordinated-leader-election.md › Component configuration » → **oui** : Section de configuration

**Passages cités** :

- **[1] leases.md › Leader election**

  > Kubernetes also uses Leases to ensure only one instance of a component is running at any given time. This is used by control plane components like `kube-controller-manager` and `kube-scheduler` in HA configurations, where only one instance of the component should be actively running while the other instances are on stand-by. Read coordinated leader election to learn about how Kubernetes builds on the Lease API to select which component instance acts as leader.

- **[5] coordinated-leader-election.md › Leader selection for Kubernetes components**

  > Kubernetes uses the Lease API to perform leader election among multiple instances of the same control-plane component in a high-availability cluster, such as `kube-controller-manager` or `kube-scheduler`. A Lease acts as a lightweight distributed lock. stored by the Kubernetes API server. All running instances of a component watch or periodically read the relevant Lease object to determine which instance is currently acting as the leader. The Lease API defines fields such as: `holderIdentity` : the identity (for example: pod name or hostname-based string) of the current leader. `acquireTime` : timestamp when leadership was acquired. `renewTime` : timestamp of the most recent renewal by the leader. `leaseDurationSeconds` : the validity period of the lease (candidates should wait this long plus a small grace period before attempting to acquire an expired lease). `leaseTransitions` : counter of how many times leadership has changed hands. These fields indicate which instance holds leadership and how long that leadership

- **[4] coordinated-leader-election.md › Component configuration**

  > Provided that you have enabled the `CoordinatedLeaderElection` feature gate _and_ have the `coordination.k8s.io/v1beta1` API group enabled, compatible control plane components automatically use the LeaseCandidate and Lease APIs to elect a leader as needed. For Kubernetes 1.35, two control plane components (kube-controller-manager and kube-scheduler) automatically use coordinated leader election when the feature gate and API group are enabled.


## test-17 · un_passage · fr

**Question** : Peut-on faire tourner le plan de contrôle Kubernetes sur Windows ?

**Réponse attendue** : Non : le plan de contrôle ne tourne que sous Linux ; seuls les nœuds de travail peuvent être sous Windows (Windows Server 2022 ou 2025).

**Réponse de l'assistant** :

> Non, le plan de contrôle Kubernetes ne peut être exécuté que sur Linux [intro.md, Windows nodes in Kubernetes]. Les nœuds travailleurs peuvent fonctionner sous Windows ou Linux, mais l'orchestration doit se faire exclusivement sur un système d'exploitation Linux [intro.md, Windows nodes in Kubernetes].

**Notes proposées** :

- **Exactitude** → **oui** : Non, le plan de contrôle ne tourne que sous Linux.
- **Phrase 1** — « Non, le plan de contrôle Kubernetes ne peut être exécuté que sur Linux [1]. » → **oui** : « you can only run the control plane on Linux »
- **Phrase 2** — « Les nœuds travailleurs peuvent fonctionner sous Windows ou Linux, mais l'orchestration doit se faire exclusivement sur un système d'exploitation Linux [1]. » → **oui** : Reformulation fidèle
- **Citation [1]** — « [1] intro.md › Windows nodes in Kubernetes » → **oui** : Section exacte

**Passages cités** :

- **[1] intro.md › Windows nodes in Kubernetes**

  > To enable the orchestration of Windows containers in Kubernetes, include Windows nodes in your existing Linux cluster. Scheduling Windows containers in Pods on Kubernetes is similar to scheduling Linux-based containers. In order to run Windows containers, your Kubernetes cluster must include multiple operating systems. While you can only run the control plane on Linux, you can deploy worker nodes running either Windows or Linux. Windows nodes are supported provided that the operating system is Windows Server 2022 or Windows Server 2025. This document uses the term *Windows containers* to mean Windows containers with process isolation. Kubernetes does not support running Windows containers with Hyper-V isolation.


## test-19 · un_passage · en

**Question** : What is Pod overhead?

**Réponse attendue** : The resources consumed by the Pod infrastructure on top of the containers' requests and limits; it is set at admission time from the Pod's RuntimeClass and counted for scheduling.

**Réponse de l'assistant** :

> Pod overhead refers to the system resources consumed by the Pod infrastructure in addition to those needed for containers inside the Pod [pod-overhead.md, (introduction)]. It allows accounting for these extra resources when scheduling Pods, sizing cgroups, or performing eviction ranking [pod-overhead.md, (introduction)]. This overhead is defined within a `RuntimeClass` using the `overhead` field [runtime-class.md, Scheduling > Pod Overhead]. The specific values are set at admission time based on the associated `RuntimeClass` [pod-overhead.md, (introduction)].

**Notes proposées** :

- **Exactitude** → **oui** : Ressources de l'infrastructure du Pod, fixées à l'admission selon la RuntimeClass, comptées pour la planification.
- **Phrase 1** — « Pod overhead refers to the system resources consumed by the Pod infrastructure in addition to those needed for containers inside the Pod [1]. » → **oui** : Phrase du passage
- **Phrase 2** — « It allows accounting for these extra resources when scheduling Pods, sizing cgroups, or performing eviction ranking [1]. » → **oui** : Planification, cgroup, classement d'éviction
- **Phrase 3** — « This overhead is defined within a `RuntimeClass` using the `overhead` field [3]. » → **oui** : « defined in RuntimeClass through the overhead field »
- **Phrase 4** — « The specific values are set at admission time based on the associated `RuntimeClass` [1]. » → **oui** : « set at admission time »
- **Citation [1]** — « [1] pod-overhead.md › (introduction) » → **oui** : Section exacte
- **Citation [3]** — « [3] runtime-class.md › Scheduling > Pod Overhead » → **oui** : Section exacte

**Passages cités** :

- **[1] pod-overhead.md › (introduction)**

  > (Feature state: stable since Kubernetes v1.24) When you run a Pod on a Node, the Pod itself takes an amount of system resources. These resources are additional to the resources needed to run the container(s) inside the Pod. In Kubernetes, _Pod Overhead_ is a way to account for the resources consumed by the Pod infrastructure on top of the container requests & limits. In Kubernetes, the Pod's overhead is set at admission time according to the overhead associated with the Pod's RuntimeClass. A pod's overhead is considered in addition to the sum of container resource requests when scheduling a Pod. Similarly, the kubelet will include the Pod overhead when sizing the Pod cgroup, and when carrying out Pod eviction ranking.

- **[3] runtime-class.md › Scheduling > Pod Overhead**

  > (Feature state: stable since Kubernetes v1.24) You can specify _overhead_ resources that are associated with running a Pod. Declaring overhead allows the cluster (including the scheduler) to account for it when making decisions about Pods and resources. Pod overhead is defined in RuntimeClass through the `overhead` field. Through the use of this field, you can specify the overhead of running pods utilizing this RuntimeClass and ensure these overheads are accounted for in Kubernetes.


## test-23 · un_passage · fr

**Question** : À quoi sert un finalizer ?

**Réponse attendue** : À contrôler la suppression d'un objet : il signale aux contrôleurs des tâches de nettoyage à faire avant de supprimer la ressource. C'est en général une liste de clés sur l'objet, comme des annotations.

**Réponse de l'assistant** :

> Un finalizer permet de contrôler la collecte des déchets d'objets en alertant les contrôleurs pour qu'ils exécutent des tâches de nettoyage spécifiques avant la suppression de la ressource [finalizers.md, (introduction)]. Il s'agit généralement d'une liste de clés sur une ressource spécifique, similaire aux annotations [finalizers.md, (introduction)]. Le serveur API modifie l'objet en ajoutant un champ `metadata.deletionTimestamp` et empêche sa suppression tant que tous les finalizers ne sont pas supprimés [finalizers.md, How finalizers work]. Une fois le champ `finalizers` vidé, un objet avec un `deletionTimestamp` défini est automatiquement supprimé [finalizers.md, How finalizers work].

**Notes proposées** :

- **Exactitude** → **oui** : Contrôler la suppression par des tâches de nettoyage, liste de clés comme des annotations.
- **Phrase 1** — « Un finalizer permet de contrôler la collecte des déchets d'objets en alertant les contrôleurs pour qu'ils exécutent des tâches de nettoyage spécifiques avant la suppression de la ressource [1]. » → **oui** : Phrase du passage
- **Phrase 2** — « Il s'agit généralement d'une liste de clés sur une ressource spécifique, similaire aux annotations [1]. » → **oui** : Phrase du passage
- **Phrase 3** — « Le serveur API modifie l'objet en ajoutant un champ `metadata.deletionTimestamp` et empêche sa suppression tant que tous les finalizers ne sont pas supprimés [3]. » → **oui** : Liste du passage
- **Phrase 4** — « Une fois le champ `finalizers` vidé, un objet avec un `deletionTimestamp` défini est automatiquement supprimé [3]. » → **oui** : Phrase du passage
- **Citation [1]** — « [1] finalizers.md › (introduction) » → **oui** : Section exacte
- **Citation [3]** — « [3] finalizers.md › How finalizers work » → **oui** : Section exacte

**Passages cités** :

- **[1] finalizers.md › (introduction)**

  > You can use finalizers to control garbage collection of objects by alerting controllers to perform specific cleanup tasks before deleting the target resource. Finalizers don't usually specify the code to execute. Instead, they are typically lists of keys on a specific resource similar to annotations. Kubernetes specifies some finalizers automatically, but you can also specify your own.

- **[3] finalizers.md › How finalizers work**

  > When you create a resource using a manifest file, you can specify finalizers in the `metadata.finalizers` field. When you attempt to delete the resource, the API server handling the delete request notices the values in the `finalizers` field and does the following: * Modifies the object to add a `metadata.deletionTimestamp` field with the time you started the deletion. * Prevents the object from being removed until all items are removed from its `metadata.finalizers` field * Returns a `202` status code (HTTP "Accepted") The controller managing that finalizer notices the update to the object setting the `metadata.deletionTimestamp`, indicating deletion of the object has been requested. The controller then attempts to satisfy the requirements of the finalizers specified for that resource. Each time a finalizer condition is satisfied, the controller removes that key from the resource's `finalizers` field. When the `finalizers` field is emptied, an object with a `deletionTimestamp` field set is automatically deleted. You can also use finalizers to


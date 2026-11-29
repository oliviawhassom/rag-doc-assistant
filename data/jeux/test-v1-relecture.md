# Jeu de test v1 : fiche de relecture

Généré depuis `data/jeux/test-v1.jsonl`. Pour chaque question : la réponse de référence, puis chaque section de référence avec le début de son texte dans le corpus (nettoyage v4). À vérifier : la question est-elle claire, la réponse est-elle bien dans l'extrait, la section est-elle la bonne ? Pour une question `sans_reponse`, vérifier que le corpus ne répond pas.

Sens des sources : pour une question `multi_passages`, chaque source est une **partie** de la réponse (la couverture complète demande de les retrouver toutes) ; pour les autres types, les sources sont des **alternatives** (une seule suffit, comme pour le Recall). Si vous voyez une autre section du corpus qui répond aussi, il faut l'ajouter comme alternative : sinon le Recall compterait à tort cette réponse comme manquée.

**Ce jeu sert à la mesure finale.** Une fois relu et validé, il est gelé : il ne sert jamais à régler le système (k, seuil, prompt, modèle). Aucune de ses sections de référence n'est partagée avec le jeu de calibration.

## test-01 · un_passage · en

**Question** : Which operators can I use with field selectors?

**Réponse de référence** : =, == and != (= and == mean the same thing). Set-based operators (in, notin, exists) are not supported for field selectors.

- `en/concepts/overview/working-with-objects/field-selectors.md` :: **Supported operators** (`doc_e4e89b3c7a66`, 54 mots)

  > You can use the `=`, `==`, and `!=` operators with field selectors (`=` and `==` mean the same thing). This `kubectl` command, for example, selects all Kubernetes Services that aren't in the `default` namespace: ```shell kubectl get services --all-namespaces --field-selector metadata.namespace!=default ``` Note: Set-based operators (`in`, `notin`, `exists`) are not supported for field selectors.

## test-02 · un_passage · en

**Question** : Which fields can be used in a field selector for every resource type?

**Réponse de référence** : metadata.name and metadata.namespace; other supported fields vary by resource type, and an unsupported field selector produces an error.

- `en/concepts/overview/working-with-objects/field-selectors.md` :: **Supported fields** (`doc_e4e89b3c7a66`, 61 mots)

  > Supported field selectors vary by Kubernetes resource type. All resource types support the `metadata.name` and `metadata.namespace` fields. Using unsupported field selectors produces an error. For example: ```shell kubectl get ingress --field-selector foo.bar=baz ``` ``` Error from server (BadRequest): Unable to find "ingresses" that match label selector "", field selector "foo.bar=baz": "foo.bar" is not a known field selector: only "metadata.name", "metadata.namespace" ```

## test-03 · un_passage · fr

**Question** : Quand le kubelet supprime-t-il les images de conteneur inutilisées ?

**Réponse de référence** : Quand l'usage du disque dépasse HighThresholdPercent : il supprime les images en commençant par celles utilisées le moins récemment, jusqu'à redescendre à LowThresholdPercent.

- `en/concepts/architecture/garbage-collection.md` :: **Garbage collection of unused containers and images > Container image lifecycle** (`doc_7a1a91dd737f`, 78 mots)

  > Kubernetes manages the lifecycle of all images through its *image manager*, which is part of the kubelet, with the cooperation of cadvisor. The kubelet considers the following disk usage limits when making garbage collection decisions: * `HighThresholdPercent` * `LowThresholdPercent` Disk usage above the configured `HighThresholdPercent` value triggers garbage collection, which deletes images in order based on the last time they were used, starting with the oldest first. The kubelet deletes images until disk usage reaches the `LowThresholdPercent` value.

## test-04 · un_passage · fr

**Question** : Que répond l'API quand la création d'une ressource dépasserait un ResourceQuota ?

**Réponse de référence** : Elle rejette la requête avec le code HTTP 403 Forbidden, et un message qui explique la contrainte qui aurait été violée.

- `en/concepts/policy/resource-quotas.md` :: **How Kubernetes ResourceQuotas work** (`doc_ff097eaebc0b`, 548 mots)

  > ResourceQuotas work like this: - Different teams work in different namespaces. This separation can be enforced with RBAC or any other authorization mechanism. - A cluster administrator creates at least one ResourceQuota for each namespace. - To make sure the enforcement stays enforced, the cluster administrator should also restrict access to delete or update that ResourceQuota; for example, by defining a ValidatingAdmissionPolicy. - Users create resources (pods, services, etc.) in the namespace, and the quota system tracks usage to ensure it does not exceed hard resource limits defined in a ResourceQuota. You can apply a scope to a ResourceQuota to limit where it applies, - If creating or updating a resource violates a quota constraint, the control plane rejects that request with HTTP status code `403 Forbidden`. The error includes a message explaining the constraint that would have been violated. - If quotas are enabled in a namespace for resource such as `cpu` and `memory`, users must specify requests or limits for those values when they define a Pod; otherwise, the quota system may reject pod creation. The resource quota walkthrough shows an example of how to avoid this problem. Note: * You can define a LimitRange to force defaults on pods that make no compute resource requirements (so that users don't have to remember to do that). You often do not create Pods directly; for example, you more usually create a workload management object such as a deployment. If you create a Deployment that tries to use more resources than are available, the creation of the Deployment (or other workload management object) **succeeds**, but the Deployment may not be able to get all of the Pods it manages to exist. In that case you can check the status of the Deployment, for example with `kubectl describe`, to see what has happened. - For `cpu` and `memory` resources, ResourceQuotas enforce that **every** (new) pod in that namespace sets a limit for that resource. If you enforce a resource quota in a namespace for either `cpu` or `memory`, you and other clients, **must** specify either `requests` or `limits` for that resource, for every new Pod you submit. If you don't, the control plane may reject admission for that Pod. - For other resources: ResourceQuota works and will ignore pods in the namespace without setting a limit or request for that resource. It means that you can create a new pod without limit/request for ephemeral storage if the resource quota limits the ephemeral storage of this namespace. You can use a LimitRange to automatically set a default request for these resources. The name of a ResourceQuota object must be a valid DNS subdomain name. Examples of policies that could be created using namespaces and quotas are: - In a cluster with a capacity of 32 GiB RAM, and 16 cores, let team A use 20 GiB and 10 cores, let B use 10GiB and 4 cores, and hold 2GiB and 2 cores in reserve for future allocation. - Limit the "testing" namespace to using 1 core and  […]

## test-05 · un_passage · en

**Question** : What are the default values of containerLogMaxSize and containerLogMaxFiles?

**Réponse de référence** : containerLogMaxSize defaults to 10Mi and containerLogMaxFiles to 5; the kubelet rotates container logs with these settings.

- `en/concepts/cluster-administration/logging.md` :: **Pod and container logs > Log rotation** (`doc_4bdb32d8092f`, 233 mots)

  > (Feature state: stable since Kubernetes v1.21) The kubelet is responsible for rotating container logs and managing the logging directory structure. The kubelet sends this information to the container runtime (using CRI), and the runtime writes the container logs to the given location. You can configure two kubelet configuration settings, `containerLogMaxSize` (default 10Mi) and `containerLogMaxFiles` (default 5), using the kubelet configuration file. These settings let you configure the maximum size for each log file and the maximum number of files allowed for each container respectively. In order to perform an efficient log rotation in clusters where the volume of the logs generated by the workload is large, kubelet also provides a mechanism to tune how the logs are rotated in terms of how many concurrent log rotations can be performed and the interval at which the logs are monitored and rotated as required. You can configure two kubelet configuration settings, `containerLogMaxWorkers` and `containerLogMonitorInterval` using the kubelet configuration file. When you run `kubectl logs` as in the basic logging example, the kubelet on the node handles the request and reads directly from the log file. The kubelet returns the content of the log file. Note: Only the contents of the latest log file are available through `kubectl logs`. For example, if a Pod writes 40 MiB of logs and the kubelet rotates logs after 10 MiB, running `kubectl logs` returns at most 10MiB of data.

## test-06 · un_passage · en

**Question** : How many endpoints does an EndpointSlice hold at most by default?

**Réponse de référence** : 100. The limit can be changed with the --max-endpoints-per-slice flag of the kube-controller-manager.

- `en/concepts/services-networking/endpoint-slices.md` :: **EndpointSlice API** (`doc_3728dde02115`, 171 mots)

  > In Kubernetes, an EndpointSlice contains references to a set of network endpoints. The control plane automatically creates EndpointSlices for any Kubernetes Service that has a selector specified. These EndpointSlices include references to all the Pods that match the Service selector. EndpointSlices group network endpoints together by unique combinations of IP family, protocol, port number, and Service name. The name of a EndpointSlice object must be a valid DNS subdomain name. As an example, here's a sample EndpointSlice object, that's owned by the `example` Kubernetes Service. ```yaml apiVersion: discovery.k8s.io/v1 kind: EndpointSlice metadata: name: example-abc labels: kubernetes.io/service-name: example addressType: IPv4 ports: - name: http protocol: TCP port: 80 endpoints: - addresses: - "10.1.2.3" conditions: ready: true hostname: pod-1 nodeName: node-1 zone: us-west2-a ``` By default, the control plane creates and manages EndpointSlices to have no more than 100 endpoints each. You can configure this with the `--max-endpoints-per-slice` kube-controller-manager flag, up to a maximum of 1000. EndpointSlices act as the source of truth for kube-proxy when it comes to how to route internal traffic.
- `en/concepts/services-networking/service.md` :: **Defining a Service > EndpointSlices** (`doc_23a8849983df`, 99 mots)

  > (Feature state: stable since Kubernetes v1.21) EndpointSlices are objects that represent a subset (a _slice_) of the backing network endpoints for a Service. Your Kubernetes cluster tracks how many endpoints each EndpointSlice represents. If there are so many endpoints for a Service that a threshold is reached, then Kubernetes adds another empty EndpointSlice and stores new endpoint information there. By default, Kubernetes makes a new EndpointSlice once the existing EndpointSlices all contain at least 100 endpoints. Kubernetes does not make the new EndpointSlice until an extra endpoint needs to be added. See EndpointSlices for more information about this API.

## test-07 · un_passage · en

**Question** : What is a LimitRange used for?

**Réponse de référence** : A LimitRange is a policy that constrains the resource allocations (limits and requests) of individual objects such as Pods or containers in a namespace, so that a single object cannot monopolize the namespace's resources.

- `en/concepts/policy/limit-range.md` :: **(introduction)** (`doc_ee46e4ae69ab`, 222 mots)

  > By default, containers run with unbounded compute resources on a Kubernetes cluster. Using Kubernetes resource quotas, administrators (also termed _cluster operators_) can restrict consumption and creation of cluster resources (such as CPU time, memory, and persistent storage) within a specified namespace. Within a namespace, a Pod can consume as much CPU and memory as is allowed by the ResourceQuotas that apply to that namespace. As a cluster operator, or as a namespace-level administrator, you might also be concerned about making sure that a single object cannot monopolize all available resources within a namespace. A LimitRange is a policy to constrain the resource allocations (limits and requests) that you can specify for each applicable object kind (such as Pod or PersistentVolumeClaim) in a namespace. A _LimitRange_ provides constraints that can: - Enforce minimum and maximum compute resources usage per Pod or Container in a namespace. - Enforce minimum and maximum storage request per PersistentVolumeClaim in a namespace. - Enforce a ratio between request and limit for a resource in a namespace. - Set default request/limit for compute resources in a namespace and automatically inject them to Containers at runtime. Kubernetes constrains resource allocations to Pods in a particular namespace whenever there is at least one LimitRange object in that namespace. The name of a LimitRange object must be a valid DNS subdomain name.

## test-08 · un_passage · en

**Question** : Which lifecycle hooks are exposed to containers?

**Réponse de référence** : PostStart, run right after the container is created (concurrently with its entrypoint), and PreStop, called right before the container is terminated.

- `en/concepts/containers/container-lifecycle-hooks.md` :: **Container hooks** (`doc_c1c64cffc308`, 248 mots)

  > There are two hooks that are exposed to Containers: `PostStart` This hook is executed immediately after a container is created. It runs **concurrently** with the container's `ENTRYPOINT` (main process), meaning the hook may run before, during, or after the main process starts. No parameters are passed to the handler. Note: While the hook runs concurrently with the container process, it can delay container status updates; the container may not transition to `Running` until the hook completes. `PreStop` This hook is called immediately before a container is terminated due to an API request or management event such as a liveness/startup probe failure, preemption, resource contention and others. A call to the `PreStop` hook fails if the container is already in a terminated or completed state and the hook must complete before the TERM signal to stop the container can be sent. The Pod's termination grace period countdown begins before the `PreStop` hook is executed, so regardless of the outcome of the handler, the container will eventually terminate within the Pod's termination grace period. No parameters are passed to the handler. A more detailed description of the termination behavior can be found in Termination of Pods. `StopSignal` The StopSignal lifecycle can be used to define a stop signal which would be sent to the container when it is stopped. If you set this, it overrides any `STOPSIGNAL` instruction defined within the container image. A more detailed description of termination behaviour with custom stop signals can be found in Stop Signals.

## test-09 · un_passage · en

**Question** : What is a VolumeSnapshot?

**Réponse de référence** : A request by a user for a snapshot of a volume, similar to a PersistentVolumeClaim; the snapshot itself is a VolumeSnapshotContent, similar to a PersistentVolume.

- `en/concepts/storage/volume-snapshots.md` :: **Introduction** (`doc_5b834391ef0a`, 390 mots)

  > Similar to how API resources `PersistentVolume` and `PersistentVolumeClaim` are used to provision volumes for users and administrators, `VolumeSnapshotContent` and `VolumeSnapshot` API resources are provided to create volume snapshots for users and administrators. A `VolumeSnapshotContent` is a snapshot taken from a volume in the cluster that has been provisioned by an administrator. It is a resource in the cluster just like a PersistentVolume is a cluster resource. A `VolumeSnapshot` is a request for snapshot of a volume by a user. It is similar to a PersistentVolumeClaim. `VolumeSnapshotClass` allows you to specify different attributes belonging to a `VolumeSnapshot`. These attributes may differ among snapshots taken from the same volume on the storage system and therefore cannot be expressed by using the same `StorageClass` of a `PersistentVolumeClaim`. Volume snapshots provide Kubernetes users with a standardized way to copy a volume's contents at a particular point in time without creating an entirely new volume. This functionality enables, for example, database administrators to backup databases before performing edit or delete modifications. Users need to be aware of the following when using this feature: - API Objects `VolumeSnapshot`, `VolumeSnapshotContent`, and `VolumeSnapshotClass` are CRDs, not part of the core API. - `VolumeSnapshot` support is only available for CSI drivers. - As part of the deployment process of `VolumeSnapshot`, the Kubernetes team provides a snapshot controller to be deployed into the control plane, and a sidecar helper container called csi-snapshotter to be deployed together with the CSI driver. The snapshot controller watches `VolumeSnapshot` and `VolumeSnapshotContent` objects and is responsible for the creation and deletion of `VolumeSnapshotContent` object. The sidecar csi-snapshotter watches `VolumeSnapshotContent` objects and triggers `CreateSnapshot` and `DeleteSnapshot` operations against a CSI endpoint. - There is also a validating webhook server which provides tightened validation on snapshot objects. This should be installed by the Kubernetes distros along with the snapshot controller and CRDs, not CSI drivers. It should be installed in all Kubernetes clusters that has the snapshot feature enabled. - CSI drivers may or may not have implemented the volume snapshot functionality. The CSI drivers that have provided support for volume snapshot will likely use the csi-snapshotter. See CSI Driver documentation for details. - The CRDs and snapshot controller installations are the responsibility of the Kubernetes distribution. For advanced use cases, such as creating group snapshots of multiple volumes, see the external CSI Volume Group Snapshot documentation.

## test-10 · un_passage · en

**Question** : What are the three Pod Security Standards profiles?

**Réponse de référence** : Privileged (unrestricted), Baseline (minimally restrictive, prevents known privilege escalations) and Restricted (heavily restricted, follows Pod hardening best practices).

- `en/concepts/security/pod-security-standards.md` :: **(introduction)** (`doc_7b45386d6f08`, 94 mots)

  > The Pod Security Standards define three different _policies_ to broadly cover the security spectrum. These policies are _cumulative_ and range from highly-permissive to highly-restrictive. This guide outlines the requirements of each policy. | Profile | Description | | ------ | ----------- | | Privileged | Unrestricted policy, providing the widest possible level of permissions. This policy allows for known privilege escalations. | | Baseline | Minimally restrictive policy which prevents known privilege escalations. Allows the default (minimally specified) Pod configuration. | | Restricted | Heavily restricted policy, following current Pod hardening best practices. |
- `en/concepts/security/pod-security-admission.md` :: **Pod Security levels** (`doc_879779431608`, 43 mots)

  > Pod Security admission places requirements on a Pod's Security Context and other related fields according to the three levels defined by the Pod Security Standards: `privileged`, `baseline`, and `restricted`. Refer to the Pod Security Standards page for an in-depth look at those requirements.

## test-11 · un_passage · en

**Question** : What does preemptionPolicy: Never do in a PriorityClass?

**Réponse de référence** : Pods of that class are placed in the scheduling queue ahead of lower-priority Pods but cannot preempt other Pods; they wait until enough resources are free. The default is PreemptLowerPriority.

- `en/concepts/scheduling-eviction/pod-priority-preemption.md` :: **Non-preempting PriorityClass** (`doc_9814e53fcc34`, 195 mots)

  > (Feature state: stable since Kubernetes v1.24) Pods with `preemptionPolicy: Never` will be placed in the scheduling queue ahead of lower-priority pods, but they cannot preempt other pods. A non-preempting pod waiting to be scheduled will stay in the scheduling queue, until sufficient resources are free, and it can be scheduled. Non-preempting pods, like other pods, are subject to scheduler back-off. This means that if the scheduler tries these pods and they cannot be scheduled, they will be retried with lower frequency, allowing other pods with lower priority to be scheduled before them. Non-preempting pods may still be preempted by other, high-priority pods. `preemptionPolicy` defaults to `PreemptLowerPriority`, which will allow pods of that PriorityClass to preempt lower-priority pods (as is existing default behavior). If `preemptionPolicy` is set to `Never`, pods in that PriorityClass will be non-preempting. An example use case is for data science workloads. A user may submit a job that they want to be prioritized above other workloads, but do not wish to discard existing work by preempting running pods. The high priority job with `preemptionPolicy: Never` will be scheduled ahead of other queued pods, as soon as sufficient cluster resources "naturally" become free.

## test-12 · un_passage · en

**Question** : Which modes does Pod Security Admission support for a namespace?

**Réponse de référence** : enforce (violations reject the Pod), audit (violations add an annotation to the audit event) and warn (violations trigger a warning to the user).

- `en/concepts/security/pod-security-admission.md` :: **Pod Security Admission labels for namespaces** (`doc_879779431608`, 259 mots)

  > Once the feature is enabled or the webhook is installed, you can configure namespaces to define the admission control mode you want to use for pod security in each namespace. Kubernetes defines a set of labels that you can set to define which of the predefined Pod Security Standard levels you want to use for a namespace. The label you select defines what action the control plane takes if a potential violation is detected: Mode | Description :---------|:------------ **enforce** | Policy violations will cause the pod to be rejected. **audit** | Policy violations will trigger the addition of an audit annotation to the event recorded in the audit log, but are otherwise allowed. **warn** | Policy violations will trigger a user-facing warning, but are otherwise allowed. A namespace can configure any or all modes, or even set a different level for different modes. For each mode, there are two labels that determine the policy used: ```yaml # The per-mode level label indicates which policy level to apply for the mode. # # MODE must be one of `enforce`, `audit`, or `warn`. # LEVEL must be one of `privileged`, `baseline`, or `restricted`. pod-security.kubernetes.io/<MODE>: <LEVEL> # Optional: per-mode version label that can be used to pin the policy to the # version that shipped with a given Kubernetes minor version (for example v1.35). # # MODE must be one of `enforce`, `audit`, or `warn`. # VERSION must be a valid Kubernetes minor version, or `latest`. pod-security.kubernetes.io/<MODE>-version: <VERSION> ``` Check out Enforce Pod Security Standards with Namespace Labels to see example usage.

## test-13 · un_passage · fr

**Question** : Quels seuils d'éviction « hard » le kubelet applique-t-il par défaut ?

**Réponse de référence** : memory.available<100Mi (Linux) ou <500Mi (Windows), nodefs.available<10%, imagefs.available<15%, nodefs.inodesFree<5% et imagefs.inodesFree<5% (Linux).

- `en/concepts/scheduling-eviction/node-pressure-eviction.md` :: **Eviction signals and thresholds > Eviction thresholds > Hard eviction thresholds** (`doc_6613212b0d3e`, 255 mots)

  > A hard eviction threshold has no grace period. When a hard eviction threshold is met, the kubelet kills pods immediately without graceful termination to reclaim the starved resource. You can use the `eviction-hard` flag to configure a set of hard eviction thresholds like `memory.available<1Gi`. The kubelet has the following default hard eviction thresholds: - `memory.available<100Mi` (Linux nodes) - `memory.available<500Mi` (Windows nodes) - `nodefs.available<10%` - `imagefs.available<15%` - `nodefs.inodesFree<5%` (Linux nodes) - `imagefs.inodesFree<5%` (Linux nodes) These default values of hard eviction thresholds will only be set if none of the parameters is changed. If you change the value of any parameter, then the values of other parameters will not be inherited as the default values and will be set to zero. In order to provide custom values, you should provide all the thresholds respectively. You can also set the kubelet config MergeDefaultEvictionSettings to true in the kubelet configuration file. If set to true and any parameter is changed, then the other parameters will inherit their default values instead of 0. The `containerfs.available` and `containerfs.inodesFree` (Linux nodes) default eviction thresholds will be set as follows: - If a single filesystem is used for everything, then `containerfs` thresholds are set the same as `nodefs`. - If separate filesystems are configured for both images and containers, then `containerfs` thresholds are set the same as `imagefs`. Setting custom overrides for thresholds related to `containersfs` is currently not supported, and a warning will be issued if an attempt to do so is made; any provided custom values will, as such, be ignored.

## test-14 · un_passage · en

**Question** : Which ServiceAccount does a Pod use when none is specified?

**Réponse de référence** : The ServiceAccount named default of the Pod's namespace, which Kubernetes creates automatically in every namespace.

- `en/concepts/security/service-accounts.md` :: **What are service accounts? > Default service accounts** (`doc_f7e035661d19`, 100 mots)

  > When you create a cluster, Kubernetes automatically creates a ServiceAccount object named `default` for every namespace in your cluster. The `default` service accounts in each namespace get no permissions by default other than the default API discovery permissions that Kubernetes grants to all authenticated principals if role-based access control (RBAC) is enabled. If you delete the `default` ServiceAccount object in a namespace, the control plane replaces it with a new one. If you deploy a Pod in a namespace, and you don't manually assign a ServiceAccount to the Pod, Kubernetes assigns the `default` ServiceAccount for that namespace to the Pod.

## test-15 · un_passage · en

**Question** : Why would I use a RuntimeClass?

**Réponse de référence** : To give different Pods different container runtimes or runtime settings, balancing performance and security; for example, running sensitive workloads in a runtime that uses hardware virtualization.

- `en/concepts/containers/runtime-class.md` :: **Motivation** (`doc_36ea79f89964`, 87 mots)

  > You can set a different RuntimeClass between different Pods to provide a balance of performance versus security. For example, if part of your workload deserves a high level of information security assurance, you might choose to schedule those Pods so that they run in a container runtime that uses hardware virtualization. You'd then benefit from the extra isolation of the alternative runtime, at the expense of some additional overhead. You can also use RuntimeClass to run different Pods with the same container runtime but with different settings.

## test-16 · un_passage · en

**Question** : What do control plane components use Leases for in a highly available cluster?

**Réponse de référence** : For leader election: kube-controller-manager and kube-scheduler use Leases so that only one instance is active while the others stand by.

- `en/concepts/architecture/leases.md` :: **Leader election** (`doc_ba9176b4ef03`, 72 mots)

  > Kubernetes also uses Leases to ensure only one instance of a component is running at any given time. This is used by control plane components like `kube-controller-manager` and `kube-scheduler` in HA configurations, where only one instance of the component should be actively running while the other instances are on stand-by. Read coordinated leader election to learn about how Kubernetes builds on the Lease API to select which component instance acts as leader.
- `en/concepts/cluster-administration/coordinated-leader-election.md` :: **Leader selection for Kubernetes components** (`doc_7fc41bfb701b`, 434 mots)

  > Kubernetes uses the Lease API to perform leader election among multiple instances of the same control-plane component in a high-availability cluster, such as `kube-controller-manager` or `kube-scheduler`. A Lease acts as a lightweight distributed lock. stored by the Kubernetes API server. All running instances of a component watch or periodically read the relevant Lease object to determine which instance is currently acting as the leader. The Lease API defines fields such as: `holderIdentity` : the identity (for example: pod name or hostname-based string) of the current leader. `acquireTime` : timestamp when leadership was acquired. `renewTime` : timestamp of the most recent renewal by the leader. `leaseDurationSeconds` : the validity period of the lease (candidates should wait this long plus a small grace period before attempting to acquire an expired lease). `leaseTransitions` : counter of how many times leadership has changed hands. These fields indicate which instance holds leadership and how long that leadership remains valid. When the Lease does not exist or has expired (current time > `renewTime` + `leaseDurationSeconds`), candidate instances attempt to update the Lease with their identity. Kubernetes relies on _optimistic concurrency control_ via the object's `resourceVersion`: only one update succeeds due to version mismatch on concurrent attempts. The instance whose update is accepted becomes the _leader_. Kubernetes uses the LeaseCandidate API to manage leader elections. Control plane components such as `kube-controller-manager` and `kube-scheduler` register their role as a candidate by creating LeaseCandidate objects, which track all instances competing for leadership and carry metadata including the candidate's identity, binary version, and emulation version. During an election, candidates coordinate through a shared Lease. The Kubernetes control plane guarantees that only one candidate successfully acquires the Lease and assumes the role of _leader_, while all others remain as followers. If the current _leader_ fails to renew the Lease within the selected timeout period, the remaining candidates compete to acquire leadership and elect a new _leader_. Once elected, the leader periodically renews its Lease by updating the `renewTime` field (for example, performing renewal every `leaseDurationSeconds` ÷ 2, in order to avoid conflicts when the Lease is about to expire). As long as renewals occur before the lease expires, the current leader instance retains leadership. If the leader crashes, becomes unreachable, or stops renewing the Lease, that Lease expires. Other healthy instances detect the expired Lease and attempt a new election. This mechanism ensures that even though multiple replicas of a component may be running for stability and recovery, _only one instance actively performs control tasks at a time_, while the others remain on standby, watching the Lease and ready to take over quickly if needed.

## test-17 · un_passage · fr

**Question** : Peut-on faire tourner le plan de contrôle Kubernetes sur Windows ?

**Réponse de référence** : Non : le plan de contrôle ne tourne que sous Linux ; seuls les nœuds de travail peuvent être sous Windows (Windows Server 2022 ou 2025).

- `en/concepts/windows/intro.md` :: **Windows nodes in Kubernetes** (`doc_2bbbb8d188d9`, 105 mots)

  > To enable the orchestration of Windows containers in Kubernetes, include Windows nodes in your existing Linux cluster. Scheduling Windows containers in Pods on Kubernetes is similar to scheduling Linux-based containers. In order to run Windows containers, your Kubernetes cluster must include multiple operating systems. While you can only run the control plane on Linux, you can deploy worker nodes running either Windows or Linux. Windows nodes are supported provided that the operating system is Windows Server 2022 or Windows Server 2025. This document uses the term *Windows containers* to mean Windows containers with process isolation. Kubernetes does not support running Windows containers with Hyper-V isolation.

## test-18 · un_passage · en

**Question** : When should I use a ConfigMap rather than a custom resource?

**Réponse de référence** : When there is an existing configuration file format, the whole configuration fits in one key, it is consumed by a program in a Pod via a file or environment variable rather than the API, or you want rolling updates of a Deployment when it changes.

- `en/concepts/extend-kubernetes/api-extension/custom-resources.md` :: **Should I use a ConfigMap or a custom resource?** (`doc_919d8d1db858`, 232 mots)

  > Use a ConfigMap if any of the following apply: * There is an existing, well-documented configuration file format, such as a `mysql.cnf` or `pom.xml`. * You want to put the entire configuration into one key of a ConfigMap. * The main use of the configuration file is for a program running in a Pod on your cluster to consume the file to configure itself. * Consumers of the file prefer to consume via file in a Pod or environment variable in a pod, rather than the Kubernetes API. * You want to perform rolling updates via Deployment, etc., when the file is updated. Note: Use a Secret for sensitive data, which is similar to a ConfigMap but more secure. Use a custom resource (CRD or Aggregated API) if most of the following apply: * You want to use Kubernetes client libraries and CLIs to create and update the new resource. * You want top-level support from `kubectl`; for example, `kubectl get my-object object-name`. * You want to build new automation that watches for updates on the new object, and then CRUD other objects, or vice versa. * You want to write automation that handles updates to the object. * You want to use Kubernetes API conventions like `.spec`, `.status`, and `.metadata`. * You want the object to be an abstraction over a collection of controlled resources, or a summarization of other resources.

## test-19 · un_passage · en

**Question** : What is Pod overhead?

**Réponse de référence** : The resources consumed by the Pod infrastructure on top of the containers' requests and limits; it is set at admission time from the Pod's RuntimeClass and counted for scheduling.

- `en/concepts/scheduling-eviction/pod-overhead.md` :: **(introduction)** (`doc_085d768d664c`, 120 mots)

  > (Feature state: stable since Kubernetes v1.24) When you run a Pod on a Node, the Pod itself takes an amount of system resources. These resources are additional to the resources needed to run the container(s) inside the Pod. In Kubernetes, _Pod Overhead_ is a way to account for the resources consumed by the Pod infrastructure on top of the container requests & limits. In Kubernetes, the Pod's overhead is set at admission time according to the overhead associated with the Pod's RuntimeClass. A pod's overhead is considered in addition to the sum of container resource requests when scheduling a Pod. Similarly, the kubelet will include the Pod overhead when sizing the Pod cgroup, and when carrying out Pod eviction ranking.
- `en/concepts/containers/runtime-class.md` :: **Scheduling > Pod Overhead** (`doc_36ea79f89964`, 73 mots)

  > (Feature state: stable since Kubernetes v1.24) You can specify _overhead_ resources that are associated with running a Pod. Declaring overhead allows the cluster (including the scheduler) to account for it when making decisions about Pods and resources. Pod overhead is defined in RuntimeClass through the `overhead` field. Through the use of this field, you can specify the overhead of running pods utilizing this RuntimeClass and ensure these overheads are accounted for in Kubernetes.

## test-20 · un_passage · en

**Question** : What is recommended instead of a ReplicationController?

**Réponse de référence** : A Deployment, which configures a ReplicaSet: it is declarative, server-side and supports rolling updates.

- `en/concepts/workloads/controllers/replicationcontroller.md` :: **Alternatives to ReplicationController > Deployment (Recommended)** (`doc_cfa6347ddbd6`, 34 mots)

  > `Deployment` is a higher-level API object that updates its underlying Replica Sets and their Pods. Deployments are recommended if you want the rolling update functionality, because they are declarative, server-side, and have additional features.
- `en/concepts/workloads/controllers/replicationcontroller.md` :: **(introduction)** (`doc_cfa6347ddbd6`, 53 mots)

  > Note: A `Deployment` that configures a `ReplicaSet` is now the recommended way to set up replication. A _ReplicationController_ ensures that a specified number of pod replicas are running at any one time. In other words, a ReplicationController makes sure that a pod or a homogeneous set of pods is always up and available.

## test-21 · un_passage · en

**Question** : What is the pause container in a Pod for?

**Réponse de référence** : It is the infrastructure container created first to hold the Pod's namespaces and network endpoint, so that worker containers can crash or restart without losing the network configuration.

- `en/concepts/windows/intro.md` :: **Pause container** (`doc_2bbbb8d188d9`, 178 mots)

  > In a Kubernetes Pod, an infrastructure or “pause” container is first created to host the container. In Linux, the cgroups and namespaces that make up a pod need a process to maintain their continued existence; the pause process provides this. Containers that belong to the same pod, including infrastructure and worker containers, share a common network endpoint (same IPv4 and / or IPv6 address, same network port spaces). Kubernetes uses pause containers to allow for worker containers crashing or restarting without losing any of the networking configuration. Kubernetes maintains a multi-architecture image that includes support for Windows. For Kubernetes v1.35.0 the recommended pause image is `registry.k8s.io/pause:3.6`. The source code is available on GitHub. Microsoft maintains a different multi-architecture image, with Linux and Windows amd64 support, that you can find as `mcr.microsoft.com/oss/kubernetes/pause:3.6`. This image is built from the same source as the Kubernetes maintained image but all of the Windows binaries are authenticode signed by Microsoft. The Kubernetes project recommends using the Microsoft maintained image if you are deploying to a production or production-like environment that requires signed binaries.

## test-22 · un_passage · en

**Question** : What does maxSkew mean in a topology spread constraint?

**Réponse de référence** : The degree to which Pods may be unevenly distributed; it must be greater than zero. With DoNotSchedule it is the maximum allowed difference between the number of matching Pods in a topology domain and the global minimum.

- `en/concepts/scheduling-eviction/topology-spread-constraints.md` :: **topologySpreadConstraints field > Spread constraint definition** (`doc_4efffa8a1aa5`, 979 mots)

  > You can define one or multiple `topologySpreadConstraints` entries to instruct the kube-scheduler how to place each incoming Pod in relation to the existing Pods across your cluster. Those fields are: - **maxSkew** describes the degree to which Pods may be unevenly distributed. You must specify this field and the number must be greater than zero. Its semantics differ according to the value of `whenUnsatisfiable`: - if you select `whenUnsatisfiable: DoNotSchedule`, then `maxSkew` defines the maximum permitted difference between the number of matching pods in the target topology and the _global minimum_ (the minimum number of matching pods in an eligible domain or zero if the number of eligible domains is less than MinDomains). For example, if you have 3 zones with 2, 2 and 1 matching pods respectively, `MaxSkew` is set to 1 then the global minimum is 1. - if you select `whenUnsatisfiable: ScheduleAnyway`, the scheduler gives higher precedence to topologies that would help reduce the skew. - **minDomains** indicates a minimum number of eligible domains. This field is optional. A domain is a particular instance of a topology. An eligible domain is a domain whose nodes match the node selector. Note: Before Kubernetes v1.30, the `minDomains` field was only available if the `MinDomainsInPodTopologySpread` feature gate was enabled (default since v1.28). In older Kubernetes clusters it might be explicitly disabled or the field might not be available. - The value of `minDomains` must be greater than 0, when specified. You can only specify `minDomains` in conjunction with `whenUnsatisfiable: DoNotSchedule`. - When the number of eligible domains with match topology keys is less than `minDomains`, Pod topology spread treats global minimum as 0, and then the calculation of `skew` is performed. The global minimum is the minimum number of matching Pods in an eligible domain, or zero if the number of eligible domains is less than `minDomains`. - When the number of eligible domains with matching topology keys equals or is greater than `minDomains`, this value has no effect on scheduling. - If you do not specify `minDomains`, the constraint behaves as if `minDomains` is 1. - **topologyKey** is the key of node labels. Nodes that have a label with this key and identical values are considered to be in the same topology. We call each instance of a topology (in other words, a <key, value> pair) a domain. The scheduler will try to put a balanced number of pods into each domain. Also, we define an eligible domain as a domain whose nodes meet the requirements of nodeAffinityPolicy and nodeTaintsPolicy. - **whenUnsatisfiable** indicates how to deal with a Pod if it doesn't satisfy the spread constraint: - `DoNotSchedule` (default) tells the scheduler not to schedule it. - `ScheduleAnyway` tells the scheduler to still schedule it while prioritizing nodes that minimize the skew. - **labelSelector** is used to find matching Pods. Pods that match this label selector are counte […]

## test-23 · un_passage · fr

**Question** : À quoi sert un finalizer ?

**Réponse de référence** : À contrôler la suppression d'un objet : il signale aux contrôleurs des tâches de nettoyage à faire avant de supprimer la ressource. C'est en général une liste de clés sur l'objet, comme des annotations.

- `en/concepts/overview/working-with-objects/finalizers.md` :: **(introduction)** (`doc_1ce812dc2b67`, 57 mots)

  > You can use finalizers to control garbage collection of objects by alerting controllers to perform specific cleanup tasks before deleting the target resource. Finalizers don't usually specify the code to execute. Instead, they are typically lists of keys on a specific resource similar to annotations. Kubernetes specifies some finalizers automatically, but you can also specify your own.

## test-24 · un_passage · en

**Question** : How do annotations differ from labels?

**Réponse de référence** : Labels identify and select objects; annotations hold non-identifying metadata, small or large, structured or not, and are not used to select objects.

- `en/concepts/overview/working-with-objects/annotations.md` :: **Attaching metadata to objects** (`doc_f61e8003e0b2`, 329 mots)

  > You can use either labels or annotations to attach metadata to Kubernetes objects. Labels can be used to select objects and to find collections of objects that satisfy certain conditions. In contrast, annotations are not used to identify and select objects. The metadata in an annotation can be small or large, structured or unstructured, and can include characters not permitted by labels. It is possible to use labels as well as annotations in the metadata of the same object. Annotations, like labels, are key/value maps: ```json "metadata": { "annotations": { "key1" : "value1", "key2" : "value2" } } ``` Note: The keys and the values in the map must be strings. In other words, you cannot use numeric, boolean, list or other types for either the keys or the values. Here are some examples of information that could be recorded in annotations: * Fields managed by a declarative configuration layer. Attaching these fields as annotations distinguishes them from default values set by clients or servers, and from auto-generated fields and fields set by auto-sizing or auto-scaling systems. * Build, release, or image information like timestamps, release IDs, git branch, PR numbers, image hashes, and registry address. * Pointers to logging, monitoring, analytics, or audit repositories. * Client library or tool information that can be used for debugging purposes: for example, name, version, and build information. * User or tool/system provenance information, such as URLs of related objects from other ecosystem components. * Lightweight rollout tool metadata: for example, config or checkpoints. * Phone or pager numbers of persons responsible, or directory entries that specify where that information can be found, such as a team web site. * Directives from the end-user to the implementations to modify behavior or engage non-standard features. Instead of using annotations, you could store this type of information in an external database or directory, but that would make it much harder to produce shared client libraries and tools for deployment, management, introspection, and the like.
- `en/concepts/overview/working-with-objects/annotations.md` :: **(introduction)** (`doc_f61e8003e0b2`, 22 mots)

  > You can use Kubernetes annotations to attach arbitrary non-identifying metadata to objects. Clients such as tools and libraries can retrieve this metadata.
- `en/concepts/overview/working-with-objects/labels.md` :: **(introduction)** (`doc_f1761665a0c7`, 126 mots)

  > _Labels_ are key/value pairs that are attached to objects such as Pods. Labels are intended to be used to specify identifying attributes of objects that are meaningful and relevant to users, but do not directly imply semantics to the core system. Labels can be used to organize and to select subsets of objects. Labels can be attached to objects at creation time and subsequently added and modified at any time. Each object can have a set of key/value labels defined. Each Key must be unique for a given object. ```json "metadata": { "labels": { "key1" : "value1", "key2" : "value2" } } ``` Labels allow for efficient queries and watches and are ideal for use in UIs and CLIs. Non-identifying information should be recorded using annotations.

## test-25 · un_passage · en

**Question** : What DNS policy does a Pod get if dnsPolicy is not set?

**Réponse de référence** : ClusterFirst. The policy named "Default" is not the default: it inherits the node's DNS configuration.

- `en/concepts/services-networking/dns-pod-service.md` :: **Pods > Pod's DNS Policy** (`doc_29dad6c4a41b`, 252 mots)

  > DNS policies can be set on a per-Pod basis. Currently Kubernetes supports the following Pod-specific DNS policies. These policies are specified in the `dnsPolicy` field of a Pod Spec. - "`Default`": The Pod inherits the name resolution configuration from the node that the Pods run on. See related discussion for more details. - "`ClusterFirst`": Any DNS query that does not match the configured cluster domain suffix, such as "`www.kubernetes.io`", is forwarded to an upstream nameserver by the DNS server. Cluster administrators may have extra stub-domain and upstream DNS servers configured. See related discussion for details on how DNS queries are handled in those cases. - "`ClusterFirstWithHostNet`": For Pods running with hostNetwork, you should explicitly set its DNS policy to "`ClusterFirstWithHostNet`". Otherwise, Pods running with hostNetwork and `"ClusterFirst"` will fallback to the behavior of the `"Default"` policy. Note: This is not supported on Windows. See below for details. - "`None`": It allows a Pod to ignore DNS settings from the Kubernetes environment. All DNS settings are supposed to be provided using the `dnsConfig` field in the Pod Spec. See Pod's DNS config subsection below. Note: "Default" is not the default DNS policy. If `dnsPolicy` is not explicitly specified, then "ClusterFirst" is used. The example below shows a Pod with its DNS policy set to "`ClusterFirstWithHostNet`" because it has `hostNetwork` set to `true`. ```yaml apiVersion: v1 kind: Pod metadata: name: busybox namespace: default spec: containers: - image: busybox:1.28 command: - sleep - "3600" imagePullPolicy: IfNotPresent name: busybox restartPolicy: Always hostNetwork: true dnsPolicy: ClusterFirstWithHostNet ```

## test-26 · multi_passages · en

**Question** : What is the difference between voluntary and involuntary disruptions, and which ones does a PodDisruptionBudget limit?

**Réponse de référence** : Involuntary disruptions are unavoidable failures (hardware, VM deleted, kernel panic, network partition, eviction for lack of resources); voluntary ones are actions by the application owner or cluster administrator (deleting a Pod or Deployment, draining a node). A PDB limits how many replicas are down at the same time from voluntary disruptions, though not all of them: deleting a Deployment or a Pod directly bypasses it.

- `en/concepts/workloads/pods/disruptions.md` :: **Voluntary and involuntary disruptions** (`doc_1e271a28d6a8`, 290 mots)

  > Pods do not disappear until someone (a person or a controller) destroys them, or there is an unavoidable hardware or system software error. We call these unavoidable cases *involuntary disruptions* to an application. Examples are: - a hardware failure of the physical machine backing the node - cluster administrator deletes VM (instance) by mistake - cloud provider or hypervisor failure makes VM disappear - a kernel panic - the node disappears from the cluster due to cluster network partition - eviction of a pod due to the node being out-of-resources. Except for the out-of-resources condition, all these conditions should be familiar to most users; they are not specific to Kubernetes. We call other cases *voluntary disruptions*. These include both actions initiated by the application owner and those initiated by a Cluster Administrator. Typical application owner actions include: - deleting the deployment or other controller that manages the pod - updating a deployment's pod template causing a restart - directly deleting a pod (e.g. by accident) Cluster administrator actions include: - Draining a node for repair or upgrade. - Draining a node from a cluster to scale the cluster down (learn about Node Autoscaling). - Removing a pod from a node to permit something else to fit on that node. These actions might be taken directly by the cluster administrator, or by automation run by the cluster administrator, or by your cluster hosting provider. Ask your cluster administrator or consult your cloud provider or distribution documentation to determine if any sources of voluntary disruptions are enabled for your cluster. If none are enabled, you can skip creating Pod Disruption Budgets. Caution: Not all voluntary disruptions are constrained by Pod Disruption Budgets. For example, deleting deployments or pods bypasses Pod Disruption Budgets.
- `en/concepts/workloads/pods/disruptions.md` :: **Pod disruption budgets** (`doc_1e271a28d6a8`, 462 mots)

  > (Feature state: stable since Kubernetes v1.21) Kubernetes offers features to help you run highly available applications even when you introduce frequent voluntary disruptions. As an application owner, you can create a PodDisruptionBudget (PDB) for each application. A PDB limits the number of Pods of a replicated application that are down simultaneously from voluntary disruptions. For example, a quorum-based application would like to ensure that the number of replicas running is never brought below the number needed for a quorum. A web front end might want to ensure that the number of replicas serving load never falls below a certain percentage of the total. Cluster managers and hosting providers should use tools which respect PodDisruptionBudgets by calling the Eviction API instead of directly deleting pods or deployments. For example, the `kubectl drain` subcommand lets you mark a node as going out of service. When you run `kubectl drain`, the tool tries to evict all of the Pods on the Node you're taking out of service. The eviction request that `kubectl` submits on your behalf may be temporarily rejected, so the tool periodically retries all failed requests until all Pods on the target node are terminated, or until a configurable timeout is reached. A PDB specifies the number of replicas that an application can tolerate having, relative to how many it is intended to have. For example, a Deployment which has a `.spec.replicas: 5` is supposed to have 5 pods at any given time. If its PDB allows for there to be 4 at a time, then the Eviction API will allow voluntary disruption of one (but not two) pods at a time. The group of pods that comprise the application is specified using a label selector, the same as the one used by the application's controller (deployment, stateful-set, etc). The "intended" number of pods is computed from the `.spec.replicas` of the workload resource that is managing those pods. The control plane discovers the owning workload resource by examining the `.metadata.ownerReferences` of the Pod. Involuntary disruptions cannot be prevented by PDBs; however they do count against the budget. Pods which are deleted or unavailable due to a rolling upgrade to an application do count against the disruption budget, but workload resources (such as Deployment and StatefulSet) are not limited by PDBs when doing rolling upgrades. Instead, the handling of failures during application updates is configured in the spec for the specific workload resource. It is recommended to set `AlwaysAllow` Unhealthy Pod Eviction Policy to your PodDisruptionBudgets to support eviction of misbehaving applications during a node drain. The default behavior is to wait for the application pods to become healthy before the drain can proceed. When a pod is evicted using the eviction API, it is gracefully terminated, honoring the `terminationGracePeriodSeconds` setting in its PodSpec.

## test-27 · multi_passages · en

**Question** : What is a PriorityClass, and what happens when a high-priority Pod cannot be scheduled?

**Réponse de référence** : A non-namespaced object mapping a class name to an integer priority (up to 1 billion for user classes; higher is more important). If no node fits a pending Pod, preemption looks for a node where evicting lower-priority Pods lets it be scheduled.

- `en/concepts/scheduling-eviction/pod-priority-preemption.md` :: **PriorityClass** (`doc_9814e53fcc34`, 211 mots)

  > A PriorityClass is a non-namespaced object that defines a mapping from a priority class name to the integer value of the priority. The name is specified in the `name` field of the PriorityClass object's metadata. The value is specified in the required `value` field. The higher the value, the higher the priority. The name of a PriorityClass object must be a valid DNS subdomain name, and it cannot be prefixed with `system-`. A PriorityClass object can have any 32-bit integer value smaller than or equal to 1 billion. This means that the range of values for a PriorityClass object is from -2147483648 to 1000000000 inclusive. Larger numbers are reserved for built-in PriorityClasses that represent critical system Pods. A cluster admin should create one PriorityClass object for each such mapping that they want. PriorityClass also has two optional fields: `globalDefault` and `description`. The `globalDefault` field indicates that the value of this PriorityClass should be used for Pods without a `priorityClassName`. Only one PriorityClass with `globalDefault` set to true can exist in the system. If there is no PriorityClass with `globalDefault` set, the priority of Pods with no `priorityClassName` is zero. The `description` field is an arbitrary string. It is meant to tell users of the cluster when they should use this PriorityClass.
- `en/concepts/scheduling-eviction/pod-priority-preemption.md` :: **Preemption** (`doc_9814e53fcc34`, 115 mots)

  > When Pods are created, they go to a queue and wait to be scheduled. The scheduler picks a Pod from the queue and tries to schedule it on a Node. If no Node is found that satisfies all the specified requirements of the Pod, preemption logic is triggered for the pending Pod. Let's call the pending Pod P. Preemption logic tries to find a Node where removal of one or more Pods with lower priority than P would enable P to be scheduled on that Node. If such a Node is found, one or more lower priority Pods get evicted from the Node. After the Pods are gone, P can be scheduled on the Node.

## test-28 · multi_passages · en

**Question** : How do I make a StorageClass the default, and which reclaim policy do its dynamically provisioned volumes get if none is set?

**Réponse de référence** : Set the annotation storageclass.kubernetes.io/is-default-class to true; a PVC without storageClassName then uses it. Without reclaimPolicy, the class defaults to Delete.

- `en/concepts/storage/storage-classes.md` :: **Default StorageClass** (`doc_b668cb47027b`, 301 mots)

  > You can mark a StorageClass as the default for your cluster. For instructions on setting the default StorageClass, see Change the default StorageClass. When a PVC does not specify a `storageClassName`, the default StorageClass is used. If you set the `storageclass.kubernetes.io/is-default-class` annotation to true on more than one StorageClass in your cluster, and you then create a PersistentVolumeClaim with no `storageClassName` set, Kubernetes uses the most recently created default StorageClass. Note: You should try to only have one StorageClass in your cluster that is marked as the default. The reason that Kubernetes allows you to have multiple default StorageClasses is to allow for seamless migration. You can create a PersistentVolumeClaim without specifying a `storageClassName` for the new PVC, and you can do so even when no default StorageClass exists in your cluster. In this case, the new PVC creates as you defined it, and the `storageClassName` of that PVC remains unset until a default becomes available. You can have a cluster without any default StorageClass. If you don't mark any StorageClass as default (and one hasn't been set for you by, for example, a cloud provider), then Kubernetes cannot apply that defaulting for PersistentVolumeClaims that need it. If or when a default StorageClass becomes available, the control plane identifies any existing PVCs without `storageClassName`. For the PVCs that either have an empty value for `storageClassName` or do not have this key, the control plane then updates those PVCs to set `storageClassName` to match the new default StorageClass. If you have an existing PVC where the `storageClassName` is `""`, and you configure a default StorageClass, then this PVC will not get updated. In order to keep binding to PVs with `storageClassName` set to `""` (while a default StorageClass is present), you need to set the `storageClassName` of the associated PVC to `""`.
- `en/concepts/storage/storage-classes.md` :: **Reclaim policy** (`doc_b668cb47027b`, 64 mots)

  > PersistentVolumes that are dynamically created by a StorageClass will have the reclaim policy specified in the `reclaimPolicy` field of the class, which can be either `Delete` or `Retain`. If no `reclaimPolicy` is specified when a StorageClass object is created, it will default to `Delete`. PersistentVolumes that are created manually and managed via a StorageClass will have whatever reclaim policy they were assigned at creation.

## test-29 · multi_passages · fr

**Question** : Qu'est-ce qu'un opérateur Kubernetes, et qu'est-ce qu'une ressource personnalisée sur laquelle il s'appuie ?

**Réponse de référence** : Un opérateur est un client de l'API qui agit comme contrôleur d'une ressource personnalisée, pour étendre le comportement du cluster sans modifier Kubernetes. Une ressource personnalisée est une extension de l'API Kubernetes, absente d'une installation par défaut, enregistrée dynamiquement.

- `en/concepts/extend-kubernetes/operator.md` :: **Operators in Kubernetes** (`doc_1ddb2aa884aa`, 79 mots)

  > Kubernetes is designed for automation. Out of the box, you get lots of built-in automation from the core of Kubernetes. You can use Kubernetes to automate deploying and running workloads, *and* you can automate how Kubernetes does that. Kubernetes' operator pattern concept lets you extend the cluster's behaviour without modifying the code of Kubernetes itself by linking controllers to one or more custom resources. Operators are clients of the Kubernetes API that act as controllers for a Custom Resource.
- `en/concepts/extend-kubernetes/api-extension/custom-resources.md` :: **Custom resources** (`doc_919d8d1db858`, 125 mots)

  > A *resource* is an endpoint in the Kubernetes API that stores a collection of API objects of a certain kind; for example, the built-in *pods* resource contains a collection of Pod objects. A *custom resource* is an extension of the Kubernetes API that is not necessarily available in a default Kubernetes installation. It represents a customization of a particular Kubernetes installation. However, many core Kubernetes functions are now built using custom resources, making Kubernetes more modular. Custom resources can appear and disappear in a running cluster through dynamic registration, and cluster admins can update custom resources independently of the cluster itself. Once a custom resource is installed, users can create and access its objects using kubectl, just as they do for built-in resources like *Pods*.

## test-30 · multi_passages · en

**Question** : How do I roll back a Deployment, and how many old revisions are kept by default?

**Réponse de référence** : With kubectl rollout undo, or --to-revision for a specific revision. By default 10 old ReplicaSets are kept (.spec.revisionHistoryLimit).

- `en/concepts/workloads/controllers/deployment.md` :: **Rolling Back a Deployment > Rolling Back to a Previous Revision** (`doc_f014af52f9a8`, 386 mots)

  > Follow the steps given below to rollback the Deployment from the current version to the previous version, which is version 2. 1. Now you've decided to undo the current rollout and rollback to the previous revision: ```shell kubectl rollout undo deployment/nginx-deployment ``` The output is similar to this: ``` deployment.apps/nginx-deployment rolled back ``` Alternatively, you can rollback to a specific revision by specifying it with `--to-revision`: ```shell kubectl rollout undo deployment/nginx-deployment --to-revision=2 ``` The output is similar to this: ``` deployment.apps/nginx-deployment rolled back ``` For more details about rollout related commands, read `kubectl rollout`. The Deployment is now rolled back to a previous stable revision. As you can see, a `DeploymentRollback` event for rolling back to revision 2 is generated from Deployment controller. 2. Check if the rollback was successful and the Deployment is running as expected, run: ```shell kubectl get deployment nginx-deployment ``` The output is similar to this: ``` NAME READY UP-TO-DATE AVAILABLE AGE nginx-deployment 3/3 3 3 30m ``` 3. Get the description of the Deployment: ```shell kubectl describe deployment nginx-deployment ``` The output is similar to this: ``` Name: nginx-deployment Namespace: default CreationTimestamp: Sun, 02 Sep 2018 18:17:55 -0500 Labels: app=nginx Annotations: deployment.kubernetes.io/revision=4 Selector: app=nginx Replicas: 3 desired | 3 updated | 3 total | 3 available | 0 unavailable StrategyType: RollingUpdate MinReadySeconds: 0 RollingUpdateStrategy: 25% max unavailable, 25% max surge Pod Template: Labels: app=nginx Containers: nginx: Image: nginx:1.16.1 Port: 80/TCP Host Port: 0/TCP Environment: <none> Mounts: <none> Volumes: <none> Conditions: Type Status Reason ---- ------ ------ Available True MinimumReplicasAvailable Progressing True NewReplicaSetAvailable OldReplicaSets: <none> NewReplicaSet: nginx-deployment-c4747d96c (3/3 replicas created) Events: Type Reason Age From Message ---- ------ ---- ---- ------- Normal ScalingReplicaSet 12m deployment-controller Scaled up replica set nginx-deployment-75675f5897 to 3 Normal ScalingReplicaSet 11m deployment-controller Scaled up replica set nginx-deployment-c4747d96c to 1 Normal ScalingReplicaSet 11m deployment-controller Scaled down replica set nginx-deployment-75675f5897 to 2 Normal ScalingReplicaSet 11m deployment-controller Scaled up replica set nginx-deployment-c4747d96c to 2 Normal ScalingReplicaSet 11m deployment-controller Scaled down replica set nginx-deployment-75675f5897 to 1 Normal ScalingReplicaSet 11m deployment-controller Scaled up replica set nginx-deployment-c4747d96c to 3 Normal ScalingReplicaSet 11m deployment-controller Scaled down replica set nginx-deployment-75675f5897 to 0 Normal ScalingReplicaSet 11m deployment-controller Scaled up replica set nginx-deployment-595696685f to 1 Normal DeploymentRollback 15s deployment-controller Rolled back deployment "nginx-deployment" to revisi […]
- `en/concepts/workloads/controllers/deployment.md` :: **Writing a Deployment Spec > Revision History Limit** (`doc_f014af52f9a8`, 129 mots)

  > A Deployment's revision history is stored in the ReplicaSets it controls. `.spec.revisionHistoryLimit` is an optional field that specifies the number of old ReplicaSets to retain to allow rollback. These old ReplicaSets consume resources in `etcd` and crowd the output of `kubectl get rs`. The configuration of each Deployment revision is stored in its ReplicaSets; therefore, once an old ReplicaSet is deleted, you lose the ability to rollback to that revision of Deployment. By default, 10 old ReplicaSets will be kept, however its ideal value depends on the frequency and stability of new Deployments. More specifically, setting this field to zero means that all old ReplicaSets with 0 replicas will be cleaned up. In this case, a new Deployment rollout cannot be undone, since its revision history is cleaned up.

## test-31 · multi_passages · en

**Question** : How can a container find the address of a Service: through environment variables or through DNS?

**Réponse de référence** : Both. Services existing when the container starts are exposed as environment variables such as FOO_SERVICE_HOST and FOO_SERVICE_PORT; with the DNS addon, a Service is reachable at my-svc.my-namespace.svc.cluster-domain.example.

- `en/concepts/containers/container-environment.md` :: **Container environment > Cluster information** (`doc_ac9d704dffa9`, 97 mots)

  > A list of all services that were running when a Container was created is available to that Container as environment variables. This list is limited to services within the same namespace as the new Container's Pod and Kubernetes control plane services. For a service named *foo* that exposes a set of Pods, each running a container named *bar*, the following variables are defined: ```shell FOO_SERVICE_HOST=<the host the service is running on> FOO_SERVICE_PORT=<the port the service is running on> ``` Services have dedicated IP addresses and are available to the Container via DNS, if DNS addon is enabled.
- `en/concepts/services-networking/dns-pod-service.md` :: **Services > A/AAAA records** (`doc_29dad6c4a41b`, 93 mots)

  > "Normal" (not headless) Services are assigned DNS A and/or AAAA records, depending on the IP family or families of the Service, with a name of the form `my-svc.my-namespace.svc.cluster-domain.example`. This resolves to the cluster IP of the Service. Headless Services (without a cluster IP) are also assigned DNS A and/or AAAA records, with a name of the form `my-svc.my-namespace.svc.cluster-domain.example`. Unlike normal Services, this resolves to the set of IPs of all of the Pods selected by the Service. Clients are expected to consume the set or else use standard round-robin selection from the set.

## test-32 · multi_passages · fr

**Question** : Quelle est la différence entre la suppression en cascade au premier plan et en arrière-plan, et laquelle Kubernetes utilise-t-il par défaut ?

**Réponse de référence** : Au premier plan, l'objet propriétaire passe en « suppression en cours », ses dépendants sont supprimés d'abord, puis lui. En arrière-plan, le propriétaire est supprimé tout de suite et le ramasse-miettes supprime les dépendants ensuite. L'arrière-plan est le mode par défaut.

- `en/concepts/architecture/garbage-collection.md` :: **Cascading deletion > Foreground cascading deletion** (`doc_7a1a91dd737f`, 181 mots)

  > In foreground cascading deletion, the owner object you're deleting first enters a *deletion in progress* state. In this state, the following happens to the owner object: * The Kubernetes API server sets the object's `metadata.deletionTimestamp` field to the time the object was marked for deletion. * The Kubernetes API server also sets the `metadata.finalizers` field to `foregroundDeletion`. * The object remains visible through the Kubernetes API until the deletion process is complete. After the owner object enters the *deletion in progress* state, the controller deletes dependents it knows about. After deleting all the dependent objects it knows about, the controller deletes the owner object. At this point, the object is no longer visible in the Kubernetes API. During foreground cascading deletion, the only dependents that block owner deletion are those that have the `ownerReference.blockOwnerDeletion=true` field and are in the garbage collection controller cache. The garbage collection controller cache may not contain objects whose resource type cannot be listed / watched successfully, or objects that are created concurrent with deletion of an owner object. See Use foreground cascading deletion to learn more.
- `en/concepts/architecture/garbage-collection.md` :: **Cascading deletion > Background cascading deletion** (`doc_7a1a91dd737f`, 75 mots)

  > In background cascading deletion, the Kubernetes API server deletes the owner object immediately and the garbage collector controller (custom or default) cleans up the dependent objects in the background. If a finalizer exists, it ensures that objects are not deleted until all necessary clean-up tasks are completed. By default, Kubernetes uses background cascading deletion unless you manually use foreground deletion or choose to orphan the dependent objects. See Use background cascading deletion to learn more.

## test-33 · multi_passages · en

**Question** : How do ephemeral containers differ from regular containers, and when are they useful?

**Réponse de référence** : They have no resource or execution guarantees, are never restarted, cannot have ports or probes, and are added through the ephemeralcontainers API, not kubectl edit. They are useful for interactive troubleshooting when kubectl exec is not enough, for example with distroless images.

- `en/concepts/workloads/pods/ephemeral-containers.md` :: **Understanding ephemeral containers > What is an ephemeral container?** (`doc_9f9756d77fda`, 152 mots)

  > Ephemeral containers differ from other containers in that they lack guarantees for resources or execution, and they will never be automatically restarted, so they are not appropriate for building applications. Ephemeral containers are described using the same `ContainerSpec` as regular containers, but many fields are incompatible and disallowed for ephemeral containers. - Ephemeral containers may not have ports, so fields such as `ports`, `livenessProbe`, `readinessProbe` are disallowed. - Pod resource allocations are immutable, so setting `resources` is disallowed. - For a complete list of allowed fields, see the EphemeralContainer reference documentation. Ephemeral containers are created using a special `ephemeralcontainers` handler in the API rather than by adding them directly to `pod.spec`, so it's not possible to add an ephemeral container using `kubectl edit`. Like regular containers, you may not change or remove an ephemeral container after you have added it to a Pod. Note: Ephemeral containers are not supported by static pods.
- `en/concepts/workloads/pods/ephemeral-containers.md` :: **Uses for ephemeral containers** (`doc_9f9756d77fda`, 87 mots)

  > Ephemeral containers are useful for interactive troubleshooting when `kubectl exec` is insufficient because a container has crashed or a container image doesn't include debugging utilities. In particular, distroless images enable you to deploy minimal container images that reduce attack surface and exposure to bugs and vulnerabilities. Since distroless images do not include a shell or any debugging utilities, it's difficult to troubleshoot distroless images using `kubectl exec` alone. When using ephemeral containers, it's helpful to enable process namespace sharing so you can view processes in other containers.

## test-34 · multi_passages · en

**Question** : What is a projected volume, and how can it give a Pod a service account token?

**Réponse de référence** : A projected volume maps several volume sources (secret, downwardAPI, configMap, serviceAccountToken, clusterTrustBundle, podCertificate) into one directory. A serviceAccountToken source injects a token for the Pod's ServiceAccount at a given path, with an intended audience and a validity (expirationSeconds, 1 hour by default).

- `en/concepts/storage/projected-volumes.md` :: **Introduction** (`doc_1ee140656b12`, 56 mots)

  > A `projected` volume maps several existing volume sources into the same directory. Currently, the following types of volume sources can be projected: * `secret` * `downwardAPI` * `configMap` * `serviceAccountToken` * `clusterTrustBundle` * `podCertificate` All sources are required to be in the same namespace as the Pod. For more details, see the all-in-one volume design document.
- `en/concepts/storage/projected-volumes.md` :: **serviceAccountToken projected volumes** (`doc_1ee140656b12`, 182 mots)

  > You can inject the token for the current service account into a Pod at a specified path. For example: The example Pod has a projected volume containing the injected service account token. Containers in this Pod can use that token to access the Kubernetes API server, authenticating with the identity of the pod's ServiceAccount. The `audience` field contains the intended audience of the token. A recipient of the token must identify itself with an identifier specified in the audience of the token, and otherwise should reject the token. This field is optional and it defaults to the identifier of the API server. The `expirationSeconds` is the expected duration of validity of the service account token. It defaults to 1 hour and must be at least 10 minutes (600 seconds). An administrator can also limit its maximum value by specifying the `--service-account-max-token-expiration` option for the API server. The `path` field specifies a relative path to the mount point of the projected volume. Note: A container using a projected volume source as a `subPath` volume mount will not receive updates for those volume sources.

## test-35 · multi_passages · en

**Question** : Which DNS records can a Pod get, and how do the hostname and subdomain fields change its name?

**Réponse de référence** : Under the older kube-dns scheme (before the DNS specification), a Pod had a record like 172-17-0-3.default.pod.cluster.local; some cluster DNS servers, such as CoreDNS, also provide A records like <pod-ip>.<service>.<namespace>.svc.<cluster-domain> for Pods behind a Service. The hostname is metadata.name unless spec.hostname is set; with spec.subdomain, the FQDN becomes hostname.subdomain.namespace.svc.cluster-domain, and the DNS server returns records for it if a headless Service named like the subdomain exists in the namespace.

- `en/concepts/services-networking/dns-pod-service.md` :: **Pods > A/AAAA records** (`doc_29dad6c4a41b`, 109 mots)

  > Kube-DNS versions, prior to the implementation of the DNS specification, had the following DNS resolution: ``` <pod-IPv4-address>.<namespace>.pod.<cluster-domain> ``` For example, if a Pod in the `default` namespace has the IP address 172.17.0.3, and the domain name for your cluster is `cluster.local`, then the Pod has a DNS name: ``` 172-17-0-3.default.pod.cluster.local ``` Some cluster DNS mechanisms, like CoreDNS, also provide `A` records for: ``` <pod-ipv4-address>.<service-name>.<my-namespace>.svc.<cluster-domain.example> ``` For example, if a Pod in the `cafe` namespace has the IP address 172.17.0.3, is an endpoint of a Service named `barista`, and the domain name for your cluster is `cluster.local`, then the Pod would have this service-scoped DNS `A` record. ``` 172-17-0-3.barista.cafe.svc.cluster.local ```
- `en/concepts/services-networking/dns-pod-service.md` :: **Pods > Pod's hostname and subdomain fields** (`doc_29dad6c4a41b`, 393 mots)

  > Currently when a Pod is created, its hostname (as observed from within the Pod) is the Pod's `metadata.name` value. The Pod spec has an optional `hostname` field, which can be used to specify a different hostname. When specified, it takes precedence over the Pod's name to be the hostname of the Pod (again, as observed from within the Pod). For example, given a Pod with `spec.hostname` set to `"my-host"`, the Pod will have its hostname set to `"my-host"`. The Pod spec also has an optional `subdomain` field which can be used to indicate that the pod is part of sub-group of the namespace. For example, a Pod with `spec.hostname` set to `"foo"`, and `spec.subdomain` set to `"bar"`, in namespace `"my-namespace"`, will have its hostname set to `"foo"` and its fully qualified domain name (FQDN) set to `"foo.bar.my-namespace.svc.cluster.local"` (once more, as observed from within the Pod). If there exists a headless Service in the same namespace as the Pod, with the same name as the subdomain, the cluster's DNS Server also returns A and/or AAAA records for the Pod's fully qualified hostname. Example: ```yaml apiVersion: v1 kind: Service metadata: name: busybox-subdomain spec: selector: name: busybox clusterIP: None ports: - name: foo # name is not required for single-port Services port: 1234 --- apiVersion: v1 kind: Pod metadata: name: busybox1 labels: name: busybox spec: hostname: busybox-1 subdomain: busybox-subdomain containers: - image: busybox:1.28 command: - sleep - "3600" name: busybox --- apiVersion: v1 kind: Pod metadata: name: busybox2 labels: name: busybox spec: hostname: busybox-2 subdomain: busybox-subdomain containers: - image: busybox:1.28 command: - sleep - "3600" name: busybox ``` Given the above Service `"busybox-subdomain"` and the Pods which set `spec.subdomain` to `"busybox-subdomain"`, the first Pod will see its own FQDN as `"busybox-1.busybox-subdomain.my-namespace.svc.cluster-domain.example"`. DNS serves A and/or AAAA records at that name, pointing to the Pod's IP. Both Pods "`busybox1`" and "`busybox2`" will have their own address records. An EndpointSlice can specify the DNS hostname for any endpoint addresses, along with its IP. Note: A and AAAA records are not created for Pod names since `hostname` is missing for the Pod. A Pod with no `hostname` but with `subdomain` will only create the A or AAAA record for the headless Service (`busybox-subdomain.my-namespace.svc.cluster-domain.example`), pointing to the Pods' IP addresses. Also, the Pod needs to be ready in order to have a record unless `publishNotReadyAddresses=True` is set on the Service.

## test-36 · sans_reponse · en

**Question** : How do I configure Argo CD to sync an application from a Git repository?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## test-37 · sans_reponse · en

**Question** : Which Terraform resources create an Amazon EKS cluster?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## test-38 · sans_reponse · fr

**Question** : Comment migrer des services Docker Swarm vers Kubernetes ?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## test-39 · sans_reponse · en

**Question** : How do I install k3s on a Raspberry Pi?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## test-40 · sans_reponse · fr

**Question** : Comment configurer Jenkins pour déployer automatiquement sur un cluster Kubernetes ?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## test-41 · sans_reponse · en

**Question** : How do I back up a namespace with Velero?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## test-42 · sans_reponse · en

**Question** : Which annotations configure the HashiCorp Vault Agent Injector for a Pod?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## test-43 · sans_reponse · en

**Question** : What uptime SLA does Amazon EKS guarantee for the control plane?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## test-44 · sans_reponse · en

**Question** : How should I tune shared_buffers for PostgreSQL running in a StatefulSet?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## test-45 · sans_reponse · en

**Question** : How do I log in to the Kubernetes Dashboard with a bearer token?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## test-46 · ambigue · en

**Question** : How do I set restartPolicy: Always on a Job's Pods so they keep running?

**Réponse de référence** : False premise: at the Pod level, a Job's Pod template only allows restartPolicy Never or OnFailure; Always is not allowed. (Only an init container may set restartPolicy: Always, to run as a sidecar; that does not keep the Job's Pods running.)

- `en/concepts/workloads/controllers/job.md` :: **Writing a Job spec > Pod Template** (`doc_38341aa66e9e`, 73 mots)

  > The `.spec.template` is the only required field of the `.spec`. The `.spec.template` is a pod template. It has exactly the same schema as a Pod, except it is nested and does not have an `apiVersion` or `kind`. In addition to required fields for a Pod, a pod template in a Job must specify appropriate labels (see pod selector) and an appropriate restart policy. Only a `RestartPolicy` equal to `Never` or `OnFailure` is allowed.

## test-47 · ambigue · fr

**Question** : Puisque les Secrets sont chiffrés par défaut dans etcd, faut-il faire autre chose pour les protéger ?

**Réponse de référence** : Prémisse fausse : par défaut, les Secrets sont stockés non chiffrés dans etcd. Il faut activer le chiffrement au repos, limiter l'accès par RBAC, restreindre l'accès aux conteneurs qui en ont besoin, et envisager un gestionnaire de secrets externe.

- `en/concepts/configuration/secret.md` :: **(introduction)** (`doc_7b39556e8ee3`, 263 mots)

  > A Secret is an object that contains a small amount of sensitive data such as a password, a token, or a key. Such information might otherwise be put in a pod specification or in a container image. Using a Secret means that you don't need to include confidential data in your application code. Because Secrets can be created independently of the Pods that use them, there is less risk of the Secret (and its data) being exposed during the workflow of creating, viewing, and editing Pods. Kubernetes, and applications that run in your cluster, can also take additional precautions with Secrets, such as avoiding writing sensitive data to nonvolatile storage. Secrets are similar to ConfigMaps but are specifically intended to hold confidential data. Caution: Kubernetes Secrets are, by default, stored unencrypted in the API server's underlying data store (etcd). Anyone with API access can retrieve or modify a Secret, and so can anyone with access to etcd. Additionally, anyone who is authorized to create a Pod in a namespace can use that access to read any Secret in that namespace; this includes indirect access such as the ability to create a Deployment. In order to safely use Secrets, take at least the following steps: 1. Enable Encryption at Rest for Secrets. 1. Enable or configure RBAC rules with least-privilege access to Secrets. 1. Restrict Secret access to specific containers. 1. Consider using external Secret store providers. For more guidelines to manage and improve the security of your Secrets, refer to Good practices for Kubernetes Secrets. See Information security for Secrets for more details.
- `en/concepts/security/secrets-good-practices.md` :: **Cluster administrators > Configure encryption at rest** (`doc_06b70ffff8db`, 28 mots)

  > By default, Secret objects are stored unencrypted in etcd. You should configure encryption of your Secret data in `etcd`. For instructions, refer to Encrypt Secret Data at Rest.

## test-48 · ambigue · en

**Question** : Since a label is unique to one object, how do I find the object that carries it?

**Réponse de référence** : False premise: unlike names and UIDs, labels do not provide uniqueness; many objects can carry the same label. A label selector returns the set of matching objects.

- `en/concepts/overview/working-with-objects/labels.md` :: **Label selectors** (`doc_f1761665a0c7`, 172 mots)

  > Unlike names and UIDs, labels do not provide uniqueness. In general, we expect many objects to carry the same label(s). Via a _label selector_, the client/user can identify a set of objects. The label selector is the core grouping primitive in Kubernetes. The API currently supports two types of selectors: _equality-based_ and _set-based_. A label selector can be made of multiple _requirements_ which are comma-separated. In the case of multiple requirements, all must be satisfied so the comma separator acts as a logical _AND_ (`&&`) operator. The semantics of empty or non-specified selectors are dependent on the context, and API types that use selectors should document the validity and meaning of them. Note: For some API types, such as ReplicaSets, the label selectors of two instances must not overlap within a namespace, or the controller can see that as conflicting instructions and fail to determine how many replicas should be present. Caution: For both equality-based and set-based conditions there is no logical _OR_ (`||`) operator. Ensure your filter statements are structured accordingly.

## test-49 · ambigue · en

**Question** : Which ConfigMap option encrypts the passwords I store in it?

**Réponse de référence** : False premise: a ConfigMap provides no secrecy or encryption; confidential data belongs in a Secret, or needs a third-party tool.

- `en/concepts/configuration/configmap.md` :: **(introduction)** (`doc_2e3860f6aeb7`, 35 mots)

  > Caution: ConfigMap does not provide secrecy or encryption. If the data you want to store are confidential, use a Secret rather than a ConfigMap, or use additional (third party) tools to keep your data private.

## test-50 · ambigue · en

**Question** : After I delete a Pod that I created directly, how long does Kubernetes take to recreate it on another node?

**Réponse de référence** : False premise: a Pod created directly (bare Pod) is not replaced; only a controller such as a ReplicationController, ReplicaSet or Deployment replaces deleted Pods.

- `en/concepts/workloads/controllers/replicationcontroller.md` :: **Alternatives to ReplicationController > Bare Pods** (`doc_cfa6347ddbd6`, 98 mots)

  > Unlike in the case where a user directly created pods, a ReplicationController replaces pods that are deleted or terminated for any reason, such as in the case of node failure or disruptive node maintenance, such as a kernel upgrade. For this reason, we recommend that you use a ReplicationController even if your application requires only a single pod. Think of it similarly to a process supervisor, only it supervises multiple pods across multiple nodes instead of individual processes on a single node. A ReplicationController delegates local container restarts to some agent on the node, such as the kubelet.
- `en/concepts/workloads/pods/pod-lifecycle.md` :: **Pod lifetime > Pods and fault recovery** (`doc_718b844c12c5`, 211 mots)

  > If one of the containers in the Pod fails, then Kubernetes may try to restart that specific container. Read How Pods handle problems with containers to learn more. Pods can however fail in a way that the cluster cannot recover from, and in that case Kubernetes does not attempt to heal the Pod further; instead, Kubernetes deletes the Pod and relies on other components to provide automatic healing. If a Pod is scheduled to a node and that node then fails, the Pod is treated as unhealthy and Kubernetes eventually deletes the Pod. A Pod won't survive an eviction due to a lack of resources or Node maintenance. Kubernetes uses a higher-level abstraction, called a controller, that handles the work of managing the relatively disposable Pod instances. A given Pod (as defined by a UID) is never "rescheduled" to a different node; instead, that Pod can be replaced by a new, near-identical Pod. If you make a replacement Pod, it can even have same name (as in `.metadata.name`) that the old Pod had, but the replacement would have a different `.metadata.uid` from the old Pod. Kubernetes does not guarantee that a replacement for an existing Pod would be scheduled to the same node as the old Pod that was being replaced.

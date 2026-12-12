# test-v2 : fiche de relecture

Généré depuis `data/jeux/test-v2.jsonl`. Pour chaque question : la réponse de référence, puis chaque section de référence avec son texte dans le corpus nettoyé (jusqu'à 3000 caractères). À vérifier : la question est-elle claire, la réponse est-elle bien dans l'extrait, la section est-elle la bonne ? Pour une question `sans_reponse`, vérifier que le corpus ne répond pas.

Sens des sources : pour une question `multi_passages`, chaque source est une **partie** de la réponse ; pour les autres types, les sources sont des **alternatives** (une seule suffit, comme pour le Recall). Si une autre section du corpus répond aussi, il faut l'ajouter comme alternative : sinon le Recall compterait à tort cette réponse comme manquée.

**Ce jeu sert à la mesure finale.** Une fois relu et validé, il est gelé : il ne sert jamais à régler le système, et l'assistant n'est lancé sur ses questions qu'au moment de la mesure.

## t2-01 · un_passage · en

**Question** : What does the Konnectivity service provide, and how is it made up?

**Réponse de référence** : A TCP-level proxy for control plane to cluster communication, replacing SSH tunnels. It has a Konnectivity server in the control plane network and Konnectivity agents in the nodes network; the agents initiate and maintain the connections, and all control plane to nodes traffic then goes through them.

- `en/concepts/architecture/control-plane-node-communication.md` :: **Control plane to node > Konnectivity service** (`doc_7f648da2a799`, 93 mots)

  > (Feature state: beta since Kubernetes v1.18) As a replacement to the SSH tunnels, the Konnectivity service provides TCP level proxy for the control plane to cluster communication. The Konnectivity service consists of two parts: the Konnectivity server in the control plane network and the Konnectivity agents in the nodes network. The Konnectivity agents initiate connections to the Konnectivity server and maintain the network connections. After enabling the Konnectivity service, all control plane to nodes traffic goes through these connections. Follow the Konnectivity service task to set up the Konnectivity service in your cluster.


## t2-02 · un_passage · fr

**Question** : Quels comportements de swap peut-on choisir pour un nœud Linux ?

**Réponse de référence** : NoSwap (par défaut) : les Pods n'utilisent pas le swap ; LimitedSwap : les charges Kubernetes peuvent utiliser le swap. Avec NoSwap et failSwapOn: false, les processus hors des conteneurs gérés (dont le kubelet) peuvent quand même swapper.

- `en/concepts/cluster-administration/swap-memory-management.md` :: **How does it work? > Swap behaviors** (`doc_6ff6489cbca3`, 113 mots)

  > You need to pick a swap behavior to use. Different nodes in your cluster can use different swap behaviors. The swap behaviors you can choose for Linux nodes are: `NoSwap` (default) : Workloads running as Pods on this node do not and cannot use swap. `LimitedSwap` : Kubernetes workloads can utilize swap memory. Note: If you choose the NoSwap behavior, and you configure the kubelet to tolerate swap space (`failSwapOn: false`), then your workloads don't use any swap. However, processes outside of Kubernetes-managed containers, such as systemi services (and even the kubelet itself!) **can** utilize swap. You can read configuring swap memory on Kubernetes nodes to learn about enabling swap for your cluster.


## t2-03 · un_passage · en

**Question** : With LimitedSwap, how much swap can a container use, and which Pods cannot use swap at all?

**Réponse de référence** : Its limit is (containerMemoryRequest / nodeTotalMemory) × totalPodsSwapAvailable. BestEffort and Guaranteed Pods, and high-priority Pods, cannot use swap; a Burstable container can opt out by setting its memory request equal to its limit.

- `en/concepts/cluster-administration/swap-memory-management.md` :: **Swap behavior details > How is the swap limit being determined with LimitedSwap?** (`doc_6ff6489cbca3`, 339 mots)

  > The configuration of swap memory, including its limitations, presents a significant challenge. Not only is it prone to misconfiguration, but as a system-level property, any misconfiguration could potentially compromise the entire node rather than just a specific workload. To mitigate this risk and ensure the health of the node, we have implemented Swap with automatic configuration of limitations. With `LimitedSwap`, Pods that do not fall under the Burstable QoS classification (i.e. `BestEffort`/`Guaranteed` QoS Pods) are prohibited from utilizing swap memory. `BestEffort` QoS Pods exhibit unpredictable memory consumption patterns and lack information regarding their memory usage, making it difficult to determine a safe allocation of swap memory. Conversely, `Guaranteed` QoS Pods are typically employed for applications that rely on the precise allocation of resources specified by the workload, with memory being immediately available. To maintain the aforementioned security and node health guarantees, these Pods are not permitted to use swap memory when `LimitedSwap` is in effect. In addition, high-priority pods are not permitted to use swap in order to ensure the memory they consume always residents on disk, hence ready to use. Prior to detailing the calculation of the swap limit, it is necessary to define the following terms: * `nodeTotalMemory`: The total amount of physical memory available on the node. * `totalPodsSwapAvailable`: The total amount of swap memory on the node that is available for use by Pods (some swap memory may be reserved for system use). * `containerMemoryRequest`: The container's memory request. Swap limitation is configured as: ( `containerMemoryRequest` / `nodeTotalMemory` ) × `totalPodsSwapAvailable` In other words, the amount of swap that a container is able to use is proportionate to its memory request, the node's total physical memory and the total amount of swap memory on the node that is available for use by Pods. It is important to note that, for containers within Burstable QoS Pods, it is possible to opt-out of swap usage by specifying memory requests that are equal to memory limits. Containers configured in this manner will not have access to swap memory.


## t2-04 · un_passage · en

**Question** : How can I read the kubelet service logs of a node through the API, and what must be enabled first?

**Réponse de référence** : Enable the NodeLogQuery feature gate and set the kubelet options enableSystemLogHandler and enableSystemLogQuery to true; then run kubectl get --raw "/api/v1/nodes/<node>/proxy/logs/?query=kubelet".

- `en/concepts/cluster-administration/system-logs.md` :: **Log query** (`doc_45ecb1a87a0c`, 367 mots)

  > (Feature gate: NodeLogQuery) To help with debugging issues on nodes, Kubernetes v1.27 introduced a feature that allows viewing logs of services running on the node. To use the feature, ensure that the `NodeLogQuery` feature gate is enabled for that node, and that the kubelet configuration options `enableSystemLogHandler` and `enableSystemLogQuery` are both set to true. On Linux the assumption is that service logs are available via journald. On Windows the assumption is that service logs are available in the application log provider. On both operating systems, logs are also available by reading files within `/var/log/`. Provided you are authorized to interact with node objects, you can try out this feature on all your nodes or just a subset. Here is an example to retrieve the kubelet service logs from a node: ```shell # Fetch kubelet logs from a node named node-1.example kubectl get --raw "/api/v1/nodes/node-1.example/proxy/logs/?query=kubelet" ``` You can also fetch files, provided that the files are in a directory that the kubelet allows for log fetches. For example, you can fetch a log from `/var/log` on a Linux node: ```shell kubectl get --raw "/api/v1/nodes/<insert-node-name-here>/proxy/logs/?query=/<insert-log-file-name-here>" ``` The kubelet uses heuristics to retrieve logs. This helps if you are not aware whether a given system service is writing logs to the operating system's native logger like journald or to a log file in `/var/log/`. The heuristics first checks the native logger and if that is not available attempts to retrieve the first logs from `/var/log/<servicename>` or `/var/log/<servicename>.log` or `/var/log/<servicename>/<servicename>.log`. The complete list of options that can be used are: Option | Description ------ | ----------- `boot` | boot show messages from a specific system boot `pattern` | pattern filters log entries by the provided PERL-compatible regular expression `query` | query specifies services(s) or files from which to return logs (required) `sinceTime` | an RFC3339 timestamp from which to show logs (inclusive) `untilTime` | an RFC3339 timestamp until which to show logs (inclusive) `tailLines` | specify how many lines from the end of the log to retrieve; the default is to fetch the whole log Example of a more complex query: ```shell # Fetch kubelet logs from a node named node-1.example that have the word "error" kubectl get --raw "/api/v1/nodes/node-1.example/proxy/logs/?query=kubelet&pattern=error" ```


## t2-05 · un_passage · en

**Question** : What does the -v flag of Kubernetes system components control, and what does level 0 log?

**Réponse de référence** : It controls log verbosity: a higher value logs more (and less severe) events; 0 logs only critical events.

- `en/concepts/cluster-administration/system-logs.md` :: **Klog > Log verbosity level** (`doc_45ecb1a87a0c`, 41 mots)

  > The `-v` flag controls log verbosity. Increasing the value increases the number of logged events. Decreasing the value decreases the number of logged events. Increasing verbosity settings logs increasingly less severe events. A verbosity setting of 0 logs only critical events.


## t2-06 · un_passage · en

**Question** : What happens if the name generated from generateName already exists?

**Réponse de référence** : generateName is only a prefix to which the server appends a suffix; a conflict returns HTTP 409, but since v1.31 the server makes up to 8 attempts to find a unique name before returning 409.

- `en/concepts/overview/working-with-objects/names.md` :: **Names** (`doc_5448c945810f`, 182 mots)

  > **Names must be unique across all API versions of the same resource. API resources are distinguished by their API group, resource type, namespace (for namespaced resources), and name. In other words, API version is irrelevant in this context.** Note: In cases when objects represent a physical entity, like a Node representing a physical host, when the host is re-created under the same name without deleting and re-creating the Node, Kubernetes treats the new host as the old one, which may lead to inconsistencies. The server may generate a name when `generateName` is provided instead of `name` in a resource create request. When `generateName` is used, the provided value is used as a name prefix, which server appends a generated suffix to. Even though the name is generated, it may conflict with existing names resulting in an HTTP 409 response. This became far less likely to happen in Kubernetes v1.31 and later, since the server will make up to 8 attempts to generate a unique name before returning an HTTP 409 response. Below are four types of commonly used name constraints for resources.


## t2-07 · un_passage · en

**Question** : Can a namespaced object have an owner in another namespace?

**Réponse de référence** : No: cross-namespace owner references are disallowed. A namespaced owner must be in the same namespace, otherwise the reference is treated as absent and the dependent can be deleted once all owners are verified absent.

- `en/concepts/overview/working-with-objects/owners-dependents.md` :: **Owner references in object specifications** (`doc_cc473b45d453`, 326 mots)

  > Dependent objects have a `metadata.ownerReferences` field that references their owner object. A valid owner reference consists of the object name and a UID within the same namespace as the dependent object. Kubernetes sets the value of this field automatically for objects that are dependents of other objects like ReplicaSets, DaemonSets, Deployments, Jobs and CronJobs, and ReplicationControllers. You can also configure these relationships manually by changing the value of this field. However, you usually don't need to and can allow Kubernetes to automatically manage the relationships. Dependent objects also have an `ownerReferences.blockOwnerDeletion` field that takes a boolean value and controls whether specific dependents can block garbage collection from deleting their owner object. Kubernetes automatically sets this field to `true` if a controller (for example, the Deployment controller) sets the value of the `metadata.ownerReferences` field. You can also set the value of the `blockOwnerDeletion` field manually to control which dependents block garbage collection. A Kubernetes admission controller controls user access to change this field for dependent resources, based on the delete permissions of the owner. This control prevents unauthorized users from delaying owner object deletion. Note: Cross-namespace owner references are disallowed by design. Namespaced dependents can specify cluster-scoped or namespaced owners. A namespaced owner **must** exist in the same namespace as the dependent. If it does not, the owner reference is treated as absent, and the dependent is subject to deletion once all owners are verified absent. Cluster-scoped dependents can only specify cluster-scoped owners. In v1.20+, if a cluster-scoped dependent specifies a namespaced kind as an owner, it is treated as having an unresolvable owner reference, and is not able to be garbage collected. In v1.20+, if the garbage collector detects an invalid cross-namespace `ownerReference`, or a cluster-scoped dependent with an `ownerReference` referencing a namespaced kind, a warning Event with a reason of `OwnerRefInvalidNamespace` and an `involvedObject` of the invalid dependent is reported. You can check for that kind of Event by running `kubectl get events -A --field-selector=reason=OwnerRefInvalidNamespace`.

- `en/concepts/architecture/garbage-collection.md` :: **Owners and dependents** (`doc_7a1a91dd737f`, 273 mots)

  > Many objects in Kubernetes link to each other through *owner references*. Owner references tell the control plane which objects are dependent on others. Kubernetes uses owner references to give the control plane, and other API clients, the opportunity to clean up related resources before deleting an object. In most cases, Kubernetes manages owner references automatically. Ownership is different from the labels and selectors mechanism that some resources also use. For example, consider a Service that creates `EndpointSlice` objects. The Service uses *labels* to allow the control plane to determine which `EndpointSlice` objects are used for that Service. In addition to the labels, each `EndpointSlice` that is managed on behalf of a Service has an owner reference. Owner references help different parts of Kubernetes avoid interfering with objects they don’t control. Note: Cross-namespace owner references are disallowed by design. Namespaced dependents can specify cluster-scoped or namespaced owners. A namespaced owner **must** exist in the same namespace as the dependent. If it does not, the owner reference is treated as absent, and the dependent is subject to deletion once all owners are verified absent. Cluster-scoped dependents can only specify cluster-scoped owners. In v1.20+, if a cluster-scoped dependent specifies a namespaced kind as an owner, it is treated as having an unresolvable owner reference, and is not able to be garbage collected. In v1.20+, if the garbage collector detects an invalid cross-namespace `ownerReference`, or a cluster-scoped dependent with an `ownerReference` referencing a namespaced kind, a warning Event with a reason of `OwnerRefInvalidNamespace` and an `involvedObject` of the invalid dependent is reported. You can check for that kind of Event by running `kubectl get events -A --field-selector=reason=OwnerRefInvalidNamespace`.


## t2-08 · un_passage · fr

**Question** : Quelle part des nœuds le kube-scheduler évalue-t-il par défaut ?

**Réponse de référence** : Une valeur calculée par une formule linéaire : 50 % pour 100 nœuds, 10 % pour 5 000 nœuds, avec un minimum de 5 % ; mettre percentageOfNodesToScore à 100 pour évaluer tous les nœuds.

- `en/concepts/scheduling-eviction/scheduler-perf-tuning.md` :: **Node scoring threshold > Default threshold** (`doc_8c0c9c15850b`, 84 mots)

  > If you don't specify a threshold, Kubernetes calculates a figure using a linear formula that yields 50% for a 100-node cluster and yields 10% for a 5000-node cluster. The lower bound for the automatic value is 5%. This means that the kube-scheduler always scores at least 5% of your cluster no matter how large the cluster is, unless you have explicitly set `percentageOfNodesToScore` to be smaller than 5. If you want the scheduler to score all nodes in your cluster, set `percentageOfNodesToScore` to 100.


## t2-09 · un_passage · fr

**Question** : Comment indiquer quels Pods supprimer en premier quand on réduit un ReplicaSet ?

**Réponse de référence** : Avec l'annotation controller.kubernetes.io/pod-deletion-cost sur les Pods : ceux au coût le plus bas sont supprimés en premier (0 par défaut, valeurs négatives permises), sans garantie d'ordre.

- `en/concepts/workloads/controllers/replicaset.md` :: **Working with ReplicaSets > Pod deletion cost** (`doc_a65a21df7585`, 171 mots)

  > (Feature state: beta since Kubernetes v1.22) Using the `controller.kubernetes.io/pod-deletion-cost` annotation, users can set a preference regarding which pods to remove first when downscaling a ReplicaSet. The annotation should be set on the pod, the range is [-2147483648, 2147483647]. It represents the cost of deleting a pod compared to other pods belonging to the same ReplicaSet. Pods with lower deletion cost are preferred to be deleted before pods with higher deletion cost. The implicit value for this annotation for pods that don't set it is 0; negative values are permitted. Invalid values will be rejected by the API server. This feature is beta and enabled by default. You can disable it using the feature gate `PodDeletionCost` in both kube-apiserver and kube-controller-manager. Note: - This is honored on a best-effort basis, so it does not offer any guarantees on pod deletion order. - Users should avoid updating the annotation frequently, such as updating it based on a metric value, because doing so will generate a significant number of pod updates on the apiserver.


## t2-10 · un_passage · en

**Question** : What does the Parallel pod management policy change for a StatefulSet?

**Réponse de référence** : The controller launches or terminates all Pods in parallel without waiting for each to be Running and Ready or fully terminated; for rolling updates with maxUnavailable > 1 it replaces up to maxUnavailable Pods at once.

- `en/concepts/workloads/controllers/statefulset.md` :: **Deployment and Scaling Guarantees > Pod Management Policies > Parallel Pod Management** (`doc_9ce2520a8d0b`, 97 mots)

  > `Parallel` pod management tells the StatefulSet controller to launch or terminate all Pods in parallel, and to not wait for Pods to become Running and Ready or completely terminated prior to launching or terminating another Pod. For scaling operations, this means all Pods are created or terminated simultaneously. For rolling updates when `.spec.updateStrategy.rollingUpdate.maxUnavailable` is greater than 1, the StatefulSet controller terminates and creates up to `maxUnavailable` Pods simultaneously (also known as "bursting"). This can speed up updates but may result in Pods becoming ready out of order, which might not be suitable for applications requiring strict ordering.


## t2-11 · un_passage · en

**Question** : What does the VerticalPodAutoscaler InPlaceOrRecreate mode do?

**Réponse de référence** : It updates Pod requests and limits in place, without restart, when possible; if a change cannot be applied in place, it falls back to evicting the Pod so its controller recreates it with the new resources.

- `en/concepts/workloads/autoscaling/vertical-pod-autoscale.md` :: **Update modes > InPlaceOrRecreate** (`doc_74b8ef26df20`, 69 mots)

  > In `InPlaceOrRecreate` mode, VPA attempts to update Pod resource requests and limits without restarting the Pod when possible. However, if in-place updates cannot be performed for a particular resource change, VPA falls back to evicting the Pod (similar to `Recreate` mode) and allowing the workload controller to create a replacement Pod with updated resources. In this mode, the updater applies recommendations in-place using the Resize Container Resources In-Place feature.


## t2-12 · un_passage · en

**Question** : By default, how fast can a HorizontalPodAutoscaler scale up?

**Réponse de référence** : Immediately (no stabilization window for scale up), adding at most 4 Pods or 100% of the current replicas, whichever is more, every 15 seconds.

- `en/concepts/workloads/autoscaling/horizontal-pod-autoscale.md` :: **Configurable scaling behavior > Default behavior** (`doc_3cba34c60ff1`, 185 mots)

  > To use the custom scaling not all fields have to be specified. Only values which need to be customized can be specified. These custom values are merged with default values. The default values match the existing behavior in the HPA algorithm. ```yaml behavior: scaleDown: stabilizationWindowSeconds: 300 policies: - type: Percent value: 100 periodSeconds: 15 scaleUp: stabilizationWindowSeconds: 0 policies: - type: Percent value: 100 periodSeconds: 15 - type: Pods value: 4 periodSeconds: 15 selectPolicy: Max ``` For scaling down the stabilization window is _300_ seconds (or the value of the `--horizontal-pod-autoscaler-downscale-stabilization` command line option, if provided). There is only a single policy for scaling down which allows a 100% of the currently running replicas to be removed which means the scaling target can be scaled down to the minimum allowed replicas. For scaling up there is no stabilization window. When the metrics indicate that the target should be scaled up the target is scaled up immediately. There are 2 policies where 4 pods or a 100% of the currently running replicas may at most be added every 15 seconds till the HPA reaches its steady state.


## t2-13 · un_passage · fr

**Question** : Que devient le snapshot sur le stockage quand on supprime un VolumeSnapshot ?

**Réponse de référence** : Cela dépend du deletionPolicy (obligatoire) de la VolumeSnapshotClass : avec Delete, le snapshot et le VolumeSnapshotContent sont supprimés ; avec Retain, les deux sont conservés.

- `en/concepts/storage/volume-snapshot-classes.md` :: **The VolumeSnapshotClass Resource > DeletionPolicy** (`doc_34a4425079a3`, 77 mots)

  > Volume snapshot classes have a deletionPolicy. It enables you to configure what happens to a VolumeSnapshotContent when the VolumeSnapshot object it is bound to is to be deleted. The deletionPolicy of a volume snapshot class can either be `Retain` or `Delete`. This field must be specified. If the deletionPolicy is `Delete`, then the underlying storage snapshot will be deleted along with the VolumeSnapshotContent object. If the deletionPolicy is `Retain`, then both the underlying snapshot and VolumeSnapshotContent remain.


## t2-14 · un_passage · en

**Question** : What are the conditions for cloning a PersistentVolumeClaim?

**Réponse de référence** : Only with CSI drivers that implement cloning and dynamic provisioners; the source PVC must be bound, not in use, and in the same namespace as the new PVC; the storage class may differ.

- `en/concepts/storage/volume-pvc-datasource.md` :: **Introduction** (`doc_2c5192b8799f`, 247 mots)

  > The CSI Volume Cloning feature adds support for specifying existing PVCs in the `dataSource` field to indicate a user would like to clone a volume. A Clone is defined as a duplicate of an existing Kubernetes Volume that can be consumed as any standard Volume would be. The only difference is that upon provisioning, rather than creating a "new" empty Volume, the back end device creates an exact duplicate of the specified Volume. The implementation of cloning, from the perspective of the Kubernetes API, adds the ability to specify an existing PVC as a dataSource during new PVC creation. The source PVC must be bound and available (not in use). Users need to be aware of the following when using this feature: * Cloning support (`VolumePVCDataSource`) is only available for CSI drivers. * Cloning support is only available for dynamic provisioners. * CSI drivers may or may not have implemented the volume cloning functionality. * You can only clone a PVC when it exists in the same namespace as the destination PVC (source and destination must be in the same namespace). * Cloning is supported with a different Storage Class. - Destination volume can be the same or a different storage class as the source. - Default storage class can be used and storageClassName omitted in the spec. * Cloning can only be performed between two volumes that use the same VolumeMode setting (if you request a block mode volume, the source MUST also be block mode)


## t2-15 · un_passage · en

**Question** : When does the scheduler take storage capacity into account?

**Réponse de référence** : When a Pod uses a volume not yet created, whose StorageClass references a CSI driver with WaitForFirstConsumer binding, and the CSIDriver has StorageCapacity set to true; it then only considers nodes with enough capacity in CSIStorageCapacity objects.

- `en/concepts/storage/storage-capacity.md` :: **Scheduling** (`doc_f6ce6a383901`, 180 mots)

  > Storage capacity information is used by the Kubernetes scheduler if: - a Pod uses a volume that has not been created yet, - that volume uses a StorageClass which references a CSI driver and uses `WaitForFirstConsumer` volume binding mode, and - the `CSIDriver` object for the driver has `StorageCapacity` set to true. In that case, the scheduler only considers nodes for the Pod which have enough storage available to them. This check is very simplistic and only compares the size of the volume against the capacity listed in `CSIStorageCapacity` objects with a topology that includes the node. For volumes with `Immediate` volume binding mode, the storage driver decides where to create the volume, independently of Pods that will use the volume. The scheduler then schedules Pods onto nodes where the volume is available after the volume has been created. For CSI ephemeral volumes, scheduling always happens without considering storage capacity. This is based on the assumption that this volume type is only used by special CSI drivers which are local to a node and do not need significant resources there.


## t2-16 · un_passage · en

**Question** : On a dual-stack cluster, which IP family policy does a new Service get if I don't set one?

**Réponse de référence** : SingleStack, with a cluster IP from the first configured service-cluster-ip-range; PreferDualStack (or RequireDualStack) gives it both an IPv4 and an IPv6 address.

- `en/concepts/services-networking/dual-stack.md` :: **Services > Dual-stack Service configuration scenarios > Dual-stack options on new Services** (`doc_db2069b44faf`, 219 mots)

  > 1. This Service specification does not explicitly define `.spec.ipFamilyPolicy`. When you create this Service, Kubernetes assigns a cluster IP for the Service from the first configured `service-cluster-ip-range` and sets the `.spec.ipFamilyPolicy` to `SingleStack`. (Services without selectors and headless Services with selectors will behave in this same way.) 1. This Service specification explicitly defines `PreferDualStack` in `.spec.ipFamilyPolicy`. When you create this Service on a dual-stack cluster, Kubernetes assigns both IPv4 and IPv6 addresses for the service. The control plane updates the `.spec` for the Service to record the IP address assignments. The field `.spec.clusterIPs` is the primary field, and contains both assigned IP addresses; `.spec.clusterIP` is a secondary field with its value calculated from `.spec.clusterIPs`. * For the `.spec.clusterIP` field, the control plane records the IP address that is from the same address family as the first service cluster IP range. * On a single-stack cluster, the `.spec.clusterIPs` and `.spec.clusterIP` fields both only list one address. * On a cluster with dual-stack enabled, specifying `RequireDualStack` in `.spec.ipFamilyPolicy` behaves the same as `PreferDualStack`. 1. This Service specification explicitly defines `IPv6` and `IPv4` in `.spec.ipFamilies` as well as defining `PreferDualStack` in `.spec.ipFamilyPolicy`. When Kubernetes assigns an IPv6 and IPv4 address in `.spec.clusterIPs`, `.spec.clusterIP` is set to the IPv6 address because that is the first element in the `.spec.clusterIPs` array, overriding the default.


## t2-17 · un_passage · en

**Question** : What are the stable API kinds of the Gateway API?

**Réponse de référence** : GatewayClass, Gateway, HTTPRoute and GRPCRoute; a Gateway references exactly one GatewayClass, and routes attach to Gateways.

- `en/concepts/services-networking/gateway.md` :: **Resource model** (`doc_24e734f3564a`, 181 mots)

  > Gateway API has four stable API kinds: * __GatewayClass:__ Defines a set of gateways with common configuration and managed by a controller that implements the class. * __Gateway:__ Defines an instance of traffic handling infrastructure, such as cloud load balancer. * __HTTPRoute:__ Defines HTTP-specific rules for mapping traffic from a Gateway listener to a representation of backend network endpoints. These endpoints are often represented as a Service. * __GRPCRoute:__ Defines gRPC-specific rules for mapping traffic from a Gateway listener to a representation of backend network endpoints. These endpoints are often represented as a Service. Gateway API is organized into different API kinds that have interdependent relationships to support the role-oriented nature of organizations. A Gateway object is associated with exactly one GatewayClass; the GatewayClass describes the gateway controller responsible for managing Gateways of this class. One or more route kinds such as HTTPRoute, are then associated to Gateways. A Gateway can filter the routes that may be attached to its `listeners`, forming a bidirectional trust model with routes. The following figure illustrates the relationships of the three stable Gateway API kinds:


## t2-18 · un_passage · en

**Question** : Why is permission to create Pods in a namespace a privilege escalation risk?

**Réponse de référence** : It implicitly gives access to the namespace's Secrets, ConfigMaps and PersistentVolumes that can be mounted, and to the API rights of any ServiceAccount there; privileged Pods can give node access. Enforce Baseline or Restricted Pod Security.

- `en/concepts/security/rbac-good-practices.md` :: **Kubernetes RBAC - privilege escalation risks > Workload creation** (`doc_117c1966db30`, 176 mots)

  > Permission to create workloads (either Pods, or workload resources that manage Pods) in a namespace implicitly grants access to many other resources in that namespace, such as Secrets, ConfigMaps, and PersistentVolumes that can be mounted in Pods. Additionally, since Pods can run as any ServiceAccount, granting permission to create workloads also implicitly grants the API access levels of any service account in that namespace. Users who can run privileged Pods can use that access to gain node access and potentially to further elevate their privileges. Where you do not fully trust a user or other principal with the ability to create suitably secure and isolated Pods, you should enforce either the **Baseline** or **Restricted** Pod Security Standard. You can use Pod Security admission or other (third party) mechanisms to implement that enforcement. For these reasons, namespaces should be used to separate resources requiring different levels of trust or tenancy. It is still considered best practice to follow least privilege principles and assign the minimum set of permissions, but boundaries within a namespace should be considered weak.


## t2-19 · un_passage · en

**Question** : What latency must an extension API server meet with the aggregation layer?

**Réponse de référence** : Discovery requests must round-trip from the kube-apiserver in five seconds or less.

- `en/concepts/extend-kubernetes/api-extension/apiserver-aggregation.md` :: **Aggregation layer > Response latency** (`doc_e1d53d6a0ae6`, 45 mots)

  > Extension API servers should have low latency networking to and from the kube-apiserver. Discovery requests are required to round-trip from the kube-apiserver in five seconds or less. If your extension API server cannot achieve that latency requirement, consider making changes that let you meet it.


## t2-20 · un_passage · fr

**Question** : Comment réduire le nombre de Pods aux heures creuses selon un horaire ?

**Réponse de référence** : Avec KEDA et son scaler Cron, qui définit des horaires (et fuseaux) pour augmenter ou réduire la charge.

- `en/concepts/workloads/autoscaling.md` :: **Scaling workloads automatically > Autoscaling based on schedules** (`doc_f90d61f0371f`, 59 mots)

  > Another strategy for scaling your workloads is to **schedule** the scaling operations, for example in order to reduce resource consumption during off-peak hours. Similar to event driven autoscaling, such behavior can be achieved using KEDA in conjunction with its `Cron` scaler. The `Cron` scaler allows you to define schedules (and time zones) for scaling your workloads in or out.


## t2-21 · un_passage · en

**Question** : With the static CPU manager policy, which containers get exclusive CPUs?

**Réponse de référence** : Only containers of Guaranteed Pods with integer CPU requests; BestEffort, Burstable and Guaranteed containers with fractional requests use the shared pool. The policy needs a CPU reservation greater than zero.

- `en/concepts/policy/node-resource-managers.md` :: **Policies for assigning CPUs to Pods > Static policy** (`doc_cd9c8220b15f`, 560 mots)

  > The static policy enables finer-grained CPU management and exclusive CPU assignment. This policy manages a shared pool of CPUs that initially contains all CPUs in the node. The amount of exclusively allocatable CPUs is equal to the total number of CPUs in the node minus any CPU reservations set by the kubelet configuration. CPUs reserved by these options are taken, in integer quantity, from the initial shared pool in ascending order by physical core ID. This shared pool is the set of CPUs on which any containers in `BestEffort` and `Burstable` pods run. Containers in `Guaranteed` pods with fractional CPU `requests` also run on CPUs in the shared pool. Only containers that are part of a `Guaranteed` pod and have integer CPU `requests` are assigned exclusive CPUs. Note: The kubelet requires a CPU reservation greater than zero when the static policy is enabled. This is because a zero CPU reservation would allow the shared pool to become empty. As `Guaranteed` pods whose containers fit the requirements for being statically assigned are scheduled to the node, CPUs are removed from the shared pool and placed in the cpuset for the container. CFS quota is not used to bound the CPU usage of these containers as their usage is bound by the scheduling domain itself. In others words, the number of CPUs in the container cpuset is equal to the integer CPU `limit` specified in the pod spec. This static assignment increases CPU affinity and decreases context switches due to throttling for the CPU-bound workload. Consider the containers in the following pod specs: ```yaml spec: containers: - name: nginx image: nginx ``` The pod above runs in the `BestEffort` QoS class because no resource `requests` or `limits` are specified. It runs in the shared pool. ```yaml spec: containers: - name: nginx image: nginx resources: limits: memory: "200Mi" requests: memory: "100Mi" ``` The pod above runs in the `Burstable` QoS class because resource `requests` do not equal `limits` and the `cpu` quantity is not specified. It runs in the shared pool. ```yaml spec: containers: - name: nginx image: nginx resources: limits: memory: "200Mi" cpu: "2" requests: memory: "100Mi" cpu: "1" ``` The pod above runs in the `Burstable` QoS class because resource `requests` do not equal `limits`. It runs in the shared pool. ```yaml spec: containers: - name: nginx image: nginx resources: limits: memory: "200Mi" cpu: "2" requests: memory: "200Mi" cpu: "2" ``` The pod above runs in the `Guaranteed` QoS class because `requests` are equal to `limits`. And the container's resource limit for the CPU resource is an integer greater than or equal to one. The `nginx` container is granted 2 exclusive CPUs. ```yaml spec: containers: - name: nginx image: nginx resources: limits: memory: "200Mi" cpu: "1.5" requests: memory: "200Mi" cpu: "1.5" ``` The pod above runs in the `Guaranteed` QoS class because `requests` are equal to `limits`. But the container's resource limit for the CPU resource is a fraction. It runs […]


## t2-22 · un_passage · en

**Question** : What are the main differences between Cluster Autoscaler and Karpenter?

**Réponse de référence** : Karpenter has a wider scope (Node lifecycle, e.g. recreating or upgrading Nodes) and supports auto-provisioning; Cluster Autoscaler needs pre-configured Node groups, ships cloud integrations in the project and supports more providers.

- `en/concepts/cluster-administration/node-autoscaling.md` :: **Autoscalers > Autoscaler implementations > Implementation comparison** (`doc_33976f6b75e1`, 159 mots)

  > Main differences between Cluster Autoscaler and Karpenter: * Cluster Autoscaler provides features related to just Node autoscaling. Karpenter has a wider scope, and also provides features intended for managing Node lifecycle altogether (for example, utilizing disruption to auto-recreate Nodes once they reach a certain lifetime, or auto-upgrade them to new versions). * Cluster Autoscaler doesn't support auto-provisioning, the Node groups it can provision from have to be pre-configured. Karpenter supports auto-provisioning, so the user only has to configure a set of constraints for the provisioned Nodes, instead of fully configuring homogenous groups. * Cluster Autoscaler provides cloud provider integrations directly, which means that they're a part of the Kubernetes project. For Karpenter, the Kubernetes project publishes Karpenter as a library that cloud providers can integrate with to build a Node autoscaler. * Cluster Autoscaler provides integrations with numerous cloud providers, including smaller and less popular providers. There are fewer cloud providers that integrate with Karpenter, including AWS, and Azure.


## t2-23 · un_passage · en

**Question** : Why should privileged containers be avoided?

**Réponse de référence** : They override hardening such as seccomp, AppArmor or SELinux and get all Linux capabilities; grant only the needed capabilities in securityContext instead.

- `en/concepts/security/linux-kernel-security-constraints.md` :: **Kernel-level security features and privileged containers > Privileged containers** (`doc_0ec3d32e655e`, 192 mots)

  > Any container in a Pod can enable *Privileged mode* if you set the `privileged: true` field in the `securityContext` field for the container. Privileged containers override or undo many other hardening settings such as the applied seccomp profile, AppArmor profile, or SELinux constraints. Privileged containers are given all Linux capabilities, including capabilities that they don't require. For example, a root user in a privileged container might be able to use the `CAP_SYS_ADMIN` and `CAP_NET_ADMIN` capabilities on the node, bypassing the runtime seccomp configuration and other restrictions. In most cases, you should avoid using privileged containers, and instead grant the specific capabilities required by your container using the `capabilities` field in the `securityContext` field. Only use privileged mode if you have a capability that you can't grant with the securityContext. This is useful for containers that want to use operating system administrative capabilities such as manipulating the network stack or accessing hardware devices. In Kubernetes version 1.26 and later, you can also run Windows containers in a similarly privileged mode by setting the `windowsOptions.hostProcess` flag on the security context of the Pod spec. For details and instructions, see Create a Windows HostProcess Pod.


## t2-24 · un_passage · en

**Question** : How does gang scheduling decide whether to place a group of Pods?

**Réponse de référence** : Pods wait until the Workload and pod group exist and at least minCount Pods are created; if placements for minCount Pods are found they are all bound, otherwise after 5 minutes none are scheduled and they return to the unschedulable queue.

- `en/concepts/scheduling-eviction/gang-scheduling.md` :: **How it works** (`doc_2a6b9c0d62a7`, 220 mots)

  > When the `GangScheduling` plugin is enabled, the scheduler alters the lifecycle for Pods belonging to a `gang` pod group policy within a Workload. The process follows these steps independently for each pod group and its replica key: 1. The scheduler holds Pods in the `PreEnqueue` phase until: * The referenced Workload object is created. * The referenced pod group exists in a Workload. * The number of Pods that have been created for the specific group is at least equal to the `minCount`. Pods do not enter the active scheduling queue until all of these conditions are met. 2. Once the quorum is met, the scheduler attempts to find placements for all Pods in the group. All assigned Pods wait at the `WaitOnPermit` gate during this process. Note that in the Alpha phase of this feature, finding a placement is based on pod-by-pod scheduling, rather than a single-cycle approach. 3. If the scheduler finds valid placements for at least `minCount` Pods, it allows all of them to be bound to their assigned nodes. If it cannot find placements for the entire group within a fixed timeout of 5 minutes, none of the Pods are scheduled. Instead, they are moved to the unschedulable queue to wait for cluster resources to free up, allowing other workloads to be scheduled in the meantime.


## t2-25 · un_passage · en

**Question** : How can I run a canary release next to the stable release behind the same Service?

**Réponse de référence** : Use an extra label such as track: stable and track: canary on the two Deployments, and have the Service select only the common labels, so it spans both.

- `en/concepts/workloads/management.md` :: **Canary deployments** (`doc_00640b33ddd6`, 241 mots)

  > Another scenario where multiple labels are needed is to distinguish deployments of different releases or configurations of the same component. It is common practice to deploy a *canary* of a new application release (specified via image tag in the pod template) side by side with the previous release so that the new release can receive live production traffic before fully rolling it out. For instance, you can use a `track` label to differentiate different releases. The primary, stable release would have a `track` label with value as `stable`: ```none name: frontend replicas: 3 ... labels: app: guestbook tier: frontend track: stable ... image: gb-frontend:v3 ``` and then you can create a new release of the guestbook frontend that carries the `track` label with different value (i.e. `canary`), so that two sets of pods would not overlap: ```none name: frontend-canary replicas: 1 ... labels: app: guestbook tier: frontend track: canary ... image: gb-frontend:v4 ``` The frontend service would span both sets of replicas by selecting the common subset of their labels (i.e. omitting the `track` label), so that the traffic will be redirected to both applications: ```yaml selector: app: guestbook tier: frontend ``` You can tweak the number of replicas of the stable and canary releases to determine the ratio of each release that will receive live production traffic (in this case, 3:1). Once you're confident, you can update the stable track to the new application release and remove the canary one.

- `en/concepts/workloads/controllers/replicationcontroller.md` :: **Common usage patterns > Multiple release tracks** (`doc_cfa6347ddbd6`, 148 mots)

  > In addition to running multiple releases of an application while a rolling update is in progress, it's common to run multiple releases for an extended period of time, or even continuously, using multiple release tracks. The tracks would be differentiated by labels. For instance, a service might target all pods with `tier in (frontend), environment in (prod)`. Now say you have 10 replicated pods that make up this tier. But you want to be able to 'canary' a new version of this component. You could set up a ReplicationController with `replicas` set to 9 for the bulk of the replicas, with labels `tier=frontend, environment=prod, track=stable`, and another ReplicationController with `replicas` set to 1 for the canary, with labels `tier=frontend, environment=prod, track=canary`. Now the service is covering both the canary and non-canary pods. But you can mess with the ReplicationControllers separately to test things out, monitor the results, etc.


## t2-26 · multi_passages · en

**Question** : How can I limit the number of process IDs, both for a whole node and for each Pod?

**Réponse de référence** : Reserve PIDs for the system with pid=<number> in --system-reserved and --kube-reserved; limit each Pod with the kubelet --pod-max-pids option or PodPidsLimit, set per node.

- `en/concepts/policy/pid-limiting.md` :: **Node PID limits** (`doc_f660568bae38`, 60 mots)

  > Kubernetes allows you to reserve a number of process IDs for the system use. To configure the reservation, use the parameter `pid=<number>` in the `--system-reserved` and `--kube-reserved` command line options to the kubelet. The value you specified declares that the specified number of process IDs will be reserved for the system as a whole and for Kubernetes system daemons respectively.

- `en/concepts/policy/pid-limiting.md` :: **Pod PID limits** (`doc_f660568bae38`, 64 mots)

  > Kubernetes allows you to limit the number of processes running in a Pod. You specify this limit at the node level, rather than configuring it as a resource limit for a particular Pod. Each Node can have a different PID limit. To configure the limit, you can specify the command line parameter `--pod-max-pids` to the kubelet, or set `PodPidsLimit` in the kubelet configuration file.


## t2-27 · multi_passages · fr

**Question** : Que se passe-t-il pour les Pods quand un nœud s'éteint, selon que le kubelet le détecte ou non ?

**Réponse de référence** : Détecté (shutdownGracePeriod et shutdownGracePeriodCriticalPods non nuls) : le nœud passe NotReady et le kubelet arrête les Pods normaux puis critiques. Non détecté : les Pods de StatefulSet restent bloqués en Terminating ; ajouter la taint node.kubernetes.io/out-of-service force leur suppression et le détachement des volumes.

- `en/concepts/cluster-administration/node-shutdown.md` :: **Graceful node shutdown > Configuring graceful node shutdown** (`doc_f3a10b72e07a`, 397 mots)

  > Note that by default, both configuration options described below, `shutdownGracePeriod` and `shutdownGracePeriodCriticalPods`, are set to zero, thus not activating the graceful node shutdown functionality. To activate the feature, both options should be configured appropriately and set to non-zero values. Once the kubelet is notified of a node shutdown, it sets a `NotReady` condition on the Node, with the `reason` set to `"node is shutting down"`. The kube-scheduler honors this condition and does not schedule any Pods onto the affected node; other third-party schedulers are expected to follow the same logic. This means that new Pods won't be scheduled onto that node and therefore none will start. The kubelet **also** rejects Pods during the `PodAdmission` phase if an ongoing node shutdown has been detected, so that even Pods with a toleration for `node.kubernetes.io/not-ready:NoSchedule` do not start there. When kubelet is setting that condition on its Node via the API, the kubelet also begins terminating any Pods that are running locally. During a graceful shutdown, kubelet terminates pods in two phases: 1. Terminate regular pods running on the node. 1. Terminate critical pods running on the node. The graceful node shutdown feature is configured with two `KubeletConfiguration` options: - `shutdownGracePeriod`: Specifies the total duration that the node should delay the shutdown by. This is the total grace period for pod termination for both regular and critical pods. - `shutdownGracePeriodCriticalPods`: Specifies the duration used to terminate critical pods during a node shutdown. This value should be less than `shutdownGracePeriod`. Note: There are cases when Node termination was cancelled by the system (or perhaps manually by an administrator). In either of those situations the Node will return to the `Ready` state. However, Pods which already started the process of termination will not be restored by kubelet and will need to be re-scheduled. For example, if `shutdownGracePeriod=30s`, and `shutdownGracePeriodCriticalPods=10s`, kubelet will delay the node shutdown by 30 seconds. During the shutdown, the first 20 (30-10) seconds would be reserved for gracefully terminating normal pods, and the last 10 seconds would be reserved for terminating critical pods. Note: When pods were evicted during the graceful node shutdown, they are marked as shutdown. Running `kubectl get pods` shows the status of the evicted pods as `Terminated`. And `kubectl describe pod` indicates that the pod was evicted because of node shutdown: ``` Reason: Terminated Message: Pod was terminated in response to imminent node shutdown. ```

- `en/concepts/cluster-administration/node-shutdown.md` :: **Non-graceful node shutdown handling** (`doc_f3a10b72e07a`, 398 mots)

  > (Feature gate: NodeOutOfServiceVolumeDetach) A node shutdown action may not be detected by kubelet's Node Shutdown Manager, either because the command does not trigger the inhibitor locks mechanism used by kubelet or because of a user error, i.e., the ShutdownGracePeriod and ShutdownGracePeriodCriticalPods are not configured properly. Please refer to above section Graceful Node Shutdown for more details. When a node is shutdown but not detected by kubelet's Node Shutdown Manager, the pods that are part of a StatefulSet will be stuck in terminating status on the shutdown node and cannot move to a new running node. This is because kubelet on the shutdown node is not available to delete the pods so the StatefulSet cannot create a new pod with the same name. If there are volumes used by the pods, the VolumeAttachments will not be deleted from the original shutdown node so the volumes used by these pods cannot be attached to a new running node. As a result, the application running on the StatefulSet cannot function properly. If the original shutdown node comes up, the pods will be deleted by kubelet and new pods will be created on a different running node. If the original shutdown node does not come up, these pods will be stuck in terminating status on the shutdown node forever. To mitigate the above situation, a user can manually add the taint `node.kubernetes.io/out-of-service` with either `NoExecute` or `NoSchedule` effect to a Node marking it out-of-service. If a Node is marked out-of-service with this taint, the pods on the node will be forcefully deleted if there are no matching tolerations on it and volume detach operations for the pods terminating on the node will happen immediately. This allows the Pods on the out-of-service node to recover quickly on a different node. During a non-graceful shutdown, Pods are terminated in the two phases: 1. Force delete the Pods that do not have matching `out-of-service` tolerations. 1. Immediately perform detach volume operation for such pods. Note: - Before adding the taint `node.kubernetes.io/out-of-service`, it should be verified that the node is already in shutdown or power off state (not in the middle of restarting). - The user is required to manually remove the out-of-service taint after the pods are moved to a new node and the user has checked that the shutdown node has been recovered since the user was the one who originally added the taint.


## t2-28 · multi_passages · en

**Question** : When does a deprecated metric become hidden, and how can I still use it after upgrading?

**Réponse de référence** : Stable metrics are hidden after at least 3 releases or 9 months, beta after 1 release or 4 months, alpha possibly in the same release; use --show-hidden-metrics-for-version with the previous minor version.

- `en/concepts/cluster-administration/system-metrics.md` :: **Metric lifecycle** (`doc_05a11827351b`, 275 mots)

  > Alpha metric → Beta metric → Stable metric → Deprecated metric → Hidden metric → Deleted metric Alpha metrics have no stability guarantees. These metrics can be modified or deleted at any time. Beta metrics observe a looser API contract than its stable counterparts. No labels can be removed from beta metrics during their lifetime, however, labels can be added while the metric is in the beta stage. Stable metrics are guaranteed to not change. This means: * A stable metric without a deprecated signature will not be deleted or renamed * A stable metric's type will not be modified Deprecated metrics are slated for deletion, but are still available for use. These metrics include an annotation about the version in which they became deprecated. For example: * Before deprecation ``` # HELP some_counter this counts things # TYPE some_counter counter some_counter 0 ``` * After deprecation ``` # HELP some_counter (Deprecated since 1.15.0) this counts things # TYPE some_counter counter some_counter 0 ``` Hidden metrics are no longer published for scraping, but are still available for use. A deprecated metric becomes a hidden metric after a period of time, based on its stability level: * **STABLE** metrics become hidden after a minimum of 3 releases or 9 months, whichever is longer. * **BETA** metrics become hidden after a minimum of 1 release or 4 months, whichever is longer. * **ALPHA** metrics can be hidden or removed in the same release in which they are deprecated. To use a hidden metric, you must enable it. For more details, refer to the Show hidden metrics section. Deleted metrics are no longer published and cannot be used.

- `en/concepts/cluster-administration/system-metrics.md` :: **Show hidden metrics** (`doc_05a11827351b`, 255 mots)

  > As described above, admins can enable hidden metrics through a command-line flag on a specific binary. This intends to be used as an escape hatch for admins if they missed the migration of the metrics deprecated in the last release. The flag `show-hidden-metrics-for-version` takes a version for which you want to show metrics deprecated in that release. The version is expressed as x.y, where x is the major version, y is the minor version. The patch version is not needed even though a metrics can be deprecated in a patch release, the reason for that is the metrics deprecation policy runs against the minor release. The flag can only take the previous minor version as its value. If you want to show all metrics hidden in the previous release, you can set the `show-hidden-metrics-for-version` flag to the previous version. Using a version that is too old is not allowed because it violates the metrics deprecation policy. For example, let's assume metric `A` is deprecated in `1.29`. The version in which metric `A` becomes hidden depends on its stability level: * If metric `A` is **ALPHA**, it could be hidden in `1.29`. * If metric `A` is **BETA**, it will be hidden in `1.30` at the earliest. If you are upgrading to `1.30` and still need `A`, you must use the command-line flag `--show-hidden-metrics-for-version=1.29`. * If metric `A` is **STABLE**, it will be hidden in `1.32` at the earliest. If you are upgrading to `1.32` and still need `A`, you must use the command-line flag `--show-hidden-metrics-for-version=1.31`.


## t2-29 · multi_passages · en

**Question** : Which HPA settings keep it from reacting to small or short-lived metric changes?

**Réponse de référence** : The tolerance (default 10% cluster-wide, configurable per HPA) ignores variations below it; the stabilization window uses the highest desired state over a past interval to avoid flapping.

- `en/concepts/workloads/autoscaling/horizontal-pod-autoscale.md` :: **Configurable scaling behavior > Tolerance** (`doc_3cba34c60ff1`, 141 mots)

  > (Feature gate: HPAConfigurableTolerance) The `tolerance` field configures a threshold for metric variations, preventing the autoscaler from scaling for changes below that value. This tolerance is defined as the amount of variation around the desired metric value under which no scaling will occur. For example, consider a HorizontalPodAutoscaler configured with a target memory consumption of 100MiB and a scale-up tolerance of 5%: ```yaml behavior: scaleUp: tolerance: 0.05 # 5% tolerance for scale up ``` With this configuration, the HPA algorithm will only consider scaling up if the memory consumption is higher than 105MiB (that is: 5% above the target). If you don't set this field, the HPA applies the default cluster-wide tolerance of 10%. This default can be updated for both scale-up and scale-down using the kube-controller-manager `--horizontal-pod-autoscaler-tolerance` command line argument. (You can't use the Kubernetes API to configure this default value.)

- `en/concepts/workloads/autoscaling/horizontal-pod-autoscale.md` :: **Configurable scaling behavior > Stabilization window** (`doc_3cba34c60ff1`, 126 mots)

  > The stabilization window is used to restrict the flapping of replica count when the metrics used for scaling keep fluctuating. The autoscaling algorithm uses this window to infer a previous desired state and avoid unwanted changes to workload scale. For example, in the following example snippet, a stabilization window is specified for `scaleDown`. ```yaml behavior: scaleDown: stabilizationWindowSeconds: 300 ``` When the metrics indicate that the target should be scaled down the algorithm looks into previously computed desired states, and uses the highest value from the specified interval. In the above example, all desired states from the past 5 minutes will be considered. This approximates a rolling maximum, and avoids having the scaling algorithm frequently remove Pods only to trigger recreating an equivalent Pod just moments later.


## t2-30 · multi_passages · en

**Question** : How do I turn on topology aware routing, and when does it fall back to cluster-wide routing?

**Réponse de référence** : Set the annotation service.kubernetes.io/topology-mode: Auto; with fewer than 3 endpoints per zone there is about a 50% chance it cannot allocate evenly and falls back to cluster-wide routing.

- `en/concepts/services-networking/topology-aware-routing.md` :: **Enabling Topology Aware Routing** (`doc_b758dbbafd56`, 63 mots)

  > Note: Prior to Kubernetes 1.27, this behavior was controlled using the `service.kubernetes.io/topology-aware-hints` annotation. You can enable Topology Aware Routing for a Service by setting the `service.kubernetes.io/topology-mode` annotation to `Auto`. When there are enough endpoints available in each zone, Topology Hints will be populated on EndpointSlices to allocate individual endpoints to specific zones, resulting in traffic being routed closer to where it originated from.

- `en/concepts/services-networking/topology-aware-routing.md` :: **When it works best > 2. The Service has 3 or more endpoints per zone** (`doc_b758dbbafd56`, 49 mots)

  > In a three zone cluster, this means 9 or more endpoints. If there are fewer than 3 endpoints per zone, there is a high (≈50%) probability that the EndpointSlice controller will not be able to allocate endpoints evenly and instead will fall back to the default cluster-wide routing approach.


## t2-31 · multi_passages · en

**Question** : Can I choose a Service's ClusterIP myself, and what can go wrong with a fixed address like the DNS Service's?

**Réponse de référence** : Yes, statically, within the Service range; it must be unique cluster-wide. A well-known address such as the 10th IP for DNS is not reserved, so a dynamically allocated Service may take it first and creation fails with a conflict.

- `en/concepts/services-networking/cluster-ip-allocation.md` :: **How Service ClusterIPs are allocated?** (`doc_c35c197f3a36`, 87 mots)

  > When Kubernetes needs to assign a virtual IP address for a Service, that assignment happens one of two ways: _dynamically_ : the cluster's control plane automatically picks a free IP address from within the configured IP range for `type: ClusterIP` Services. _statically_ : you specify an IP address of your choice, from within the configured IP range for Services. Across your whole cluster, every Service `ClusterIP` must be unique. Trying to create a Service with a specific `ClusterIP` that has already been allocated will return an error.

- `en/concepts/services-networking/cluster-ip-allocation.md` :: **Why do you need to reserve Service Cluster IPs?** (`doc_c35c197f3a36`, 181 mots)

  > Sometimes you may want to have Services running in well-known IP addresses, so other components and users in the cluster can use them. The best example is the DNS Service for the cluster. As a soft convention, some Kubernetes installers assign the 10th IP address from the Service IP range to the DNS service. Assuming you configured your cluster with Service IP range 10.96.0.0/16 and you want your DNS Service IP to be 10.96.0.10, you'd have to create a Service like this: ```yaml apiVersion: v1 kind: Service metadata: labels: k8s-app: kube-dns kubernetes.io/cluster-service: "true" kubernetes.io/name: CoreDNS name: kube-dns namespace: kube-system spec: clusterIP: 10.96.0.10 ports: - name: dns port: 53 protocol: UDP targetPort: 53 - name: dns-tcp port: 53 protocol: TCP targetPort: 53 selector: k8s-app: kube-dns type: ClusterIP ``` But, as it was explained before, the IP address 10.96.0.10 has not been reserved. If other Services are created before or in parallel with dynamic allocation, there is a chance they can allocate this IP. Hence, you will not be able to create the DNS Service because it will fail with a conflict error.


## t2-32 · multi_passages · fr

**Question** : Les volumes d'un StatefulSet sont-ils supprimés quand on le réduit ou le supprime ?

**Réponse de référence** : Pas par défaut, pour protéger les données. Avec persistentVolumeClaimRetentionPolicy, whenScaled ou whenDeleted à Delete suppriment les PVC concernées ; Retain est la valeur par défaut.

- `en/concepts/workloads/controllers/statefulset.md` :: **Limitations** (`doc_9ce2520a8d0b`, 155 mots)

  > * The storage for a given Pod must either be provisioned by a PersistentVolume Provisioner based on the requested _storage class_, or pre-provisioned by an admin. * Deleting and/or scaling a StatefulSet down will _not_ delete the volumes associated with the StatefulSet. This is done to ensure data safety, which is generally more valuable than an automatic purge of all related StatefulSet resources. * StatefulSets currently require a Headless Service to be responsible for the network identity of the Pods. You are responsible for creating this Service. * StatefulSets do not provide any guarantees on the termination of pods when a StatefulSet is deleted. To achieve ordered and graceful termination of the pods in the StatefulSet, it is possible to scale the StatefulSet down to 0 prior to deletion. * When using Rolling Updates with the default Pod Management Policy (`OrderedReady`), it's possible to get into a broken state that requires manual intervention to repair.

- `en/concepts/workloads/controllers/statefulset.md` :: **PersistentVolumeClaim retention** (`doc_9ce2520a8d0b`, 586 mots)

  > (Feature gate: StatefulSetAutoDeletePVC) The optional `.spec.persistentVolumeClaimRetentionPolicy` field controls if and how PVCs are deleted during the lifecycle of a StatefulSet. You must enable the `StatefulSetAutoDeletePVC` feature gate on the API server and the controller manager to use this field. Once enabled, there are two policies you can configure for each StatefulSet: `whenDeleted` : Configures the volume retention behavior that applies when the StatefulSet is deleted. `whenScaled` : Configures the volume retention behavior that applies when the replica count of the StatefulSet is reduced; for example, when scaling down the set. For each policy that you can configure, you can set the value to either `Delete` or `Retain`. `Delete` : The PVCs created from the StatefulSet `volumeClaimTemplate` are deleted for each Pod affected by the policy. With the `whenDeleted` policy all PVCs from the `volumeClaimTemplate` are deleted after their Pods have been deleted. With the `whenScaled` policy, only PVCs corresponding to Pod replicas being scaled down are deleted, after their Pods have been deleted. `Retain` (default) : PVCs from the `volumeClaimTemplate` are not affected when their Pod is deleted. This is the behavior before this new feature. Bear in mind that these policies **only** apply when Pods are being removed due to the StatefulSet being deleted or scaled down. For example, if a Pod associated with a StatefulSet fails due to node failure, and the control plane creates a replacement Pod, the StatefulSet retains the existing PVC. The existing volume is unaffected, and the cluster will attach it to the node where the new Pod is about to launch. The default for policies is `Retain`, matching the StatefulSet behavior before this new feature. Here is an example policy: ```yaml apiVersion: apps/v1 kind: StatefulSet ... spec: persistentVolumeClaimRetentionPolicy: whenDeleted: Retain whenScaled: Delete ... ``` The StatefulSet controller adds owner references to its PVCs, which are then deleted by the garbage collector after the Pod is terminated. This enables the Pod to cleanly unmount all volumes before the PVCs are deleted (and before the backing PV and volume are deleted, depending on the retain policy). When you set the `whenDeleted` policy to `Delete`, an owner reference to the StatefulSet instance is placed on all PVCs associated with that StatefulSet. The `whenScaled` policy must delete PVCs only when a Pod is scaled down, and not when a Pod is deleted for another reason. When reconciling, the StatefulSet controller compares its desired replica count to the actual Pods present on the cluster. Any StatefulSet Pod whose id greater than the replica count is condemned and marked for deletion. If the `whenScaled` policy is `Delete`, the condemned Pods are first set as owners to the associated StatefulSet template PVCs, before the Pod is deleted. This causes the PVCs to be garbage collected after only the condemned Pods have terminated. This mea […]


## t2-33 · multi_passages · en

**Question** : For a generic ephemeral volume, who deletes the PersistentVolumeClaim and how is it named?

**Réponse de référence** : The Pod owns the PVC, so the garbage collector deletes it with the Pod; its name is <pod name>-<volume name>, and a PVC not created for that Pod is not used.

- `en/concepts/storage/ephemeral-volumes.md` :: **Lifecycle and PersistentVolumeClaim** (`doc_402c1bcaf869`, 267 mots)

  > The key design idea is that the parameters for a volume claim are allowed inside a volume source of the Pod. Labels, annotations and the whole set of fields for a PersistentVolumeClaim are supported. When such a Pod gets created, the ephemeral volume controller then creates an actual PersistentVolumeClaim object in the same namespace as the Pod and ensures that the PersistentVolumeClaim gets deleted when the Pod gets deleted. That triggers volume binding and/or provisioning, either immediately if the StorageClass uses immediate volume binding or when the Pod is tentatively scheduled onto a node (`WaitForFirstConsumer` volume binding mode). The latter is recommended for generic ephemeral volumes because then the scheduler is free to choose a suitable node for the Pod. With immediate binding, the scheduler is forced to select a node that has access to the volume once it is available. In terms of resource ownership, a Pod that has generic ephemeral storage is the owner of the PersistentVolumeClaim(s) that provide that ephemeral storage. When the Pod is deleted, the Kubernetes garbage collector deletes the PVC, which then usually triggers deletion of the volume because the default reclaim policy of storage classes is to delete volumes. You can create quasi-ephemeral local storage using a StorageClass with a reclaim policy of `retain`: the storage outlives the Pod, and in this case you need to ensure that volume clean up happens separately. While these PVCs exist, they can be used like any other PVC. In particular, they can be referenced as data source in volume cloning or snapshotting. The PVC object also holds the current status of the volume.

- `en/concepts/storage/ephemeral-volumes.md` :: **PersistentVolumeClaim naming** (`doc_402c1bcaf869`, 178 mots)

  > Naming of the automatically created PVCs is deterministic: the name is a combination of the Pod name and volume name, with a hyphen (`-`) in the middle. In the example above, the PVC name will be `my-app-scratch-volume`. This deterministic naming makes it easier to interact with the PVC because one does not have to search for it once the Pod name and volume name are known. The deterministic naming also introduces a potential conflict between different Pods (a Pod "pod-a" with volume "scratch" and another Pod with name "pod" and volume "a-scratch" both end up with the same PVC name "pod-a-scratch") and between Pods and manually created PVCs. Such conflicts are detected: a PVC is only used for an ephemeral volume if it was created for the Pod. This check is based on the ownership relationship. An existing PVC is not overwritten or modified. But this does not resolve the conflict because without the right PVC, the Pod cannot start. Caution: Take care when naming Pods and volumes inside the same namespace, so that these conflicts can't occur.


## t2-34 · multi_passages · en

**Question** : How does an init container with restartPolicy: Always behave differently from a regular init container?

**Réponse de référence** : It is a sidecar: it keeps running for the Pod's life, the next init container starts once it has started, it supports probes and is stopped after the main containers. A regular init container must run to completion and supports no probes.

- `en/concepts/workloads/pods/sidecar-containers.md` :: **Sidecar containers and Pod lifecycle** (`doc_e0b5b81427e6`, 244 mots)

  > If an init container is created with its `restartPolicy` set to `Always`, it will start and remain running during the entire life of the Pod. This can be helpful for running supporting services separated from the main application containers. If a `readinessProbe` is specified for this init container, its result will be used to determine the `ready` state of the Pod. Since these containers are defined as init containers, they benefit from the same ordering and sequential guarantees as regular init containers, allowing you to mix sidecar containers with regular init containers for complex Pod initialization flows. Compared to regular init containers, sidecars defined within `initContainers` continue to run after they have started. This is important when there is more than one entry inside `.spec.initContainers` for a Pod. After a sidecar-style init container is running (the kubelet has set the `started` status for that init container to true), the kubelet then starts the next init container from the ordered `.spec.initContainers` list. That status either becomes true because there is a process running in the container and no startup probe defined, or as a result of its `startupProbe` succeeding. Upon Pod termination, the kubelet postpones terminating sidecar containers until the main application container has fully stopped. The sidecar containers are then shut down in the opposite order of their appearance in the Pod specification. This approach ensures that the sidecars remain operational, supporting other containers within the Pod, until their service is no longer required.

- `en/concepts/workloads/pods/init-containers.md` :: **Understanding init containers > Differences from sidecar containers** (`doc_770728807f4f`, 98 mots)

  > Init containers run and complete their tasks before the main application container starts. Unlike sidecar containers, init containers are not continuously running alongside the main containers. Init containers run to completion sequentially, and the main container does not start until all the init containers have successfully completed. init containers do not support `lifecycle`, `livenessProbe`, `readinessProbe`, or `startupProbe` whereas sidecar containers support all these probes to control their lifecycle. Init containers share the same resources (CPU, memory, network) with the main application containers but do not interact directly with them. They can, however, use shared volumes for data exchange.


## t2-35 · multi_passages · en

**Question** : Why does the Eviction API keep answering 429, and what can I do about it?

**Réponse de référence** : 429 means a PodDisruptionBudget does not allow the eviction now (or API rate limiting). If it stays stuck, e.g. new Pods never become Ready, pause the automated operation and investigate, or delete the Pod directly.

- `en/concepts/scheduling-eviction/api-eviction.md` :: **How API-initiated eviction works** (`doc_786a7b30a738`, 283 mots)

  > When you request an eviction using the API, the API server performs admission checks and responds in one of the following ways: * `200 OK`: the eviction is allowed, the `Eviction` subresource is created, and the Pod is deleted, similar to sending a `DELETE` request to the Pod URL. * `429 Too Many Requests`: the eviction is not currently allowed because of the configured PodDisruptionBudget. You may be able to attempt the eviction again later. You might also see this response because of API rate limiting. * `500 Internal Server Error`: the eviction is not allowed because there is a misconfiguration, like if multiple PodDisruptionBudgets reference the same Pod. If the Pod you want to evict isn't part of a workload that has a PodDisruptionBudget, the API server always returns `200 OK` and allows the eviction. If the API server allows the eviction, the Pod is deleted as follows: 1. The `Pod` resource in the API server is updated with a deletion timestamp, after which the API server considers the `Pod` resource to be terminated. The `Pod` resource is also marked with the configured grace period. 1. The kubelet on the node where the local Pod is running notices that the `Pod` resource is marked for termination and starts to gracefully shut down the local Pod. 1. While the kubelet is shutting the Pod down, the control plane removes the Pod from EndpointSlice objects. As a result, controllers no longer consider the Pod as a valid object. 1. After the grace period for the Pod expires, the kubelet forcefully terminates the local Pod. 1. The kubelet tells the API server to remove the `Pod` resource. 1. The API server deletes the `Pod` resource.

- `en/concepts/scheduling-eviction/api-eviction.md` :: **Troubleshooting stuck evictions** (`doc_786a7b30a738`, 115 mots)

  > In some cases, your applications may enter a broken state, where the Eviction API will only return `429` or `500` responses until you intervene. This can happen if, for example, a ReplicaSet creates pods for your application but new pods do not enter a `Ready` state. You may also notice this behavior in cases where the last evicted Pod had a long termination grace period. If you notice stuck evictions, try one of the following solutions: * Abort or pause the automated operation causing the issue. Investigate the stuck application before you restart the operation. * Wait a while, then directly delete the Pod from your cluster control plane instead of using the Eviction API.


## t2-36 · sans_reponse · en

**Question** : How do I configure Alertmanager to send Kubernetes alerts to a Slack channel?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2-37 · sans_reponse · en

**Question** : How do I convert a docker-compose.yml file into Kubernetes manifests with Kompose?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2-38 · sans_reponse · en

**Question** : How do I deploy a Kafka cluster with the Strimzi operator?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2-39 · sans_reponse · en

**Question** : How do I enable mutual TLS between my services with Linkerd?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2-40 · sans_reponse · en

**Question** : What JVM heap size should I set for a Java application in a container limited to 2Gi?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2-41 · sans_reponse · en

**Question** : How do I back up etcd with etcdctl snapshot save?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2-42 · sans_reponse · en

**Question** : How do I issue Let's Encrypt certificates for my Ingress with cert-manager?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2-43 · sans_reponse · en

**Question** : How do I run my Pods on AWS Fargate?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2-44 · sans_reponse · fr

**Question** : Comment déployer automatiquement sur Kubernetes depuis un pipeline GitLab CI ?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2-45 · sans_reponse · fr

**Question** : Comment exécuter des DAG Apache Airflow avec le KubernetesExecutor ?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## t2-46 · ambigue · en

**Question** : How do I add a new scheduling gate to a Pod that has already been created?

**Réponse de référence** : You can't: schedulingGates can only be set when the Pod is created; afterwards gates can only be removed, in any order, and adding one is disallowed.

- `en/concepts/scheduling-eviction/pod-scheduling-readiness.md` :: **Configuring Pod schedulingGates** (`doc_6708ce688d84`, 63 mots)

  > The `schedulingGates` field contains a list of strings, and each string literal is perceived as a criteria that Pod should be satisfied before considered schedulable. This field can be initialized only when a Pod is created (either by the client, or mutated during admission). After creation, each schedulingGate can be removed in arbitrary order, but addition of a new scheduling gate is disallowed.


## t2-47 · ambigue · en

**Question** : Since the API server always verifies the kubelet's serving certificate, why would I need SSH tunnels?

**Réponse de référence** : The premise is wrong: by default the API server does not verify the kubelet's certificate, so the connection is unsafe on untrusted networks. Use --kubelet-certificate-authority, or SSH tunnels if that is not possible.

- `en/concepts/architecture/control-plane-node-communication.md` :: **Control plane to node > API server to kubelet** (`doc_7f648da2a799`, 132 mots)

  > The connections from the API server to the kubelet are used for: * Fetching logs for pods. * Attaching (usually through `kubectl`) to running pods. * Providing the kubelet's port-forwarding functionality. These connections terminate at the kubelet's HTTPS endpoint. By default, the API server does not verify the kubelet's serving certificate, which makes the connection subject to man-in-the-middle attacks and **unsafe** to run over untrusted and/or public networks. To verify this connection, use the `--kubelet-certificate-authority` flag to provide the API server with a root certificate bundle to use to verify the kubelet's serving certificate. If that is not possible, use SSH tunneling between the API server and kubelet if required to avoid connecting over an untrusted or public network. Finally, Kubelet authentication and/or authorization should be enabled to secure the kubelet API.


## t2-48 · ambigue · en

**Question** : Which kubelet setting makes cgroup v1 the default, since it is the recommended version in Kubernetes 1.35?

**Réponse de référence** : cgroup v1 is not recommended: it is deprecated since v1.35 and the kubelet no longer starts on a cgroup v1 node by default; failCgroupV1: false only allows it.

- `en/concepts/architecture/cgroups.md` :: **Deprecation of cgroup v1** (`doc_2e82a4a45498`, 46 mots)

  > (Feature state: deprecated since Kubernetes v1.35) Kubernetes has deprecated cgroup v1. Removal will follow Kubernetes deprecation policy. Kubelet will no longer start on a cgroup v1 node by default. To disable this setting a cluster admin should set `failCgroupV1` to false in the kubelet configuration file.


## t2-49 · ambigue · en

**Question** : Static Pods are managed by the API server, so how do I mount a Secret into one?

**Réponse de référence** : Both parts are wrong: the kubelet manages static Pods, not the API server (only a mirror Pod is visible), and static Pods cannot access other API objects, so they cannot mount a Secret.

- `en/concepts/security/api-server-bypass-risks.md` :: **Static Pods** (`doc_b21439ef0511`, 196 mots)

  > The kubelet on each node loads and directly manages any manifests that are stored in a named directory or fetched from a specific URL as *static Pods* in your cluster. The API server doesn't manage these static Pods. An attacker with write access to this location could modify the configuration of static pods loaded from that source, or could introduce new static Pods. Static Pods are restricted from accessing other objects in the Kubernetes API. For example, you can't configure a static Pod to mount a Secret from the cluster. However, these Pods can take other security sensitive actions, such as using `hostPath` mounts from the underlying node. By default, the kubelet creates a mirror pod so that the static Pods are visible in the Kubernetes API. However, if the attacker uses an invalid namespace name when creating the Pod, it will not be visible in the Kubernetes API and can only be discovered by tooling that has access to the affected host(s). If a static Pod fails admission control, the kubelet won't register the Pod with the API server. However, the Pod still runs on the node. For more information, refer to kubeadm issue #1541.

- `en/concepts/configuration/secret.md` :: **Working with Secrets > Using Secrets with static Pods** (`doc_7b39556e8ee3`, 9 mots)

  > You cannot use ConfigMaps or Secrets with static Pods.

- `en/concepts/workloads/pods/_index.md` :: **Static Pods** (`doc_775b33a69e3a`, 152 mots)

  > _Static Pods_ are managed directly by the kubelet daemon on a specific node, without the API server observing them. Whereas most Pods are managed by the control plane (for example, a Deployment), for static Pods, the kubelet directly supervises each static Pod (and restarts it if it fails). Static Pods are always bound to one kubelet on a specific node. The main use for static Pods is to run a self-hosted control plane: in other words, using the kubelet to supervise the individual control plane components. The kubelet automatically tries to create a mirror Pod on the Kubernetes API server for each static Pod. This means that the Pods running on a node are visible on the API server, but cannot be controlled from there. See the guide Create static Pods for more information. Note: The `spec` of a static Pod cannot refer to other API objects (e.g., ServiceAccount, ConfigMap, Secret, etc).


## t2-50 · ambigue · fr

**Question** : Pourquoi une requête ephemeral-storage de 400m réserve-t-elle 400 mégaoctets ?

**Réponse de référence** : Elle ne le fait pas : 400m veut dire 0,4 octet. Pour 400 mébioctets, écrire 400Mi (ou 400M pour 400 mégaoctets).

- `en/concepts/storage/ephemeral-storage.md` :: **Setting requests and limits for local ephemeral storage** (`doc_0aa59a4a33fb`, 246 mots)

  > You can specify `ephemeral-storage` for managing local ephemeral storage. Each container of a Pod can specify either or both of the following: * `spec.containers[].resources.limits.ephemeral-storage` * `spec.containers[].resources.requests.ephemeral-storage` Limits and requests for `ephemeral-storage` are measured in byte quantities. You can express storage as a plain integer or as a fixed-point number using one of these suffixes: E, P, T, G, M, k. You can also use the power-of-two equivalents: Ei, Pi, Ti, Gi, Mi, Ki. For example, the following quantities all represent roughly the same value: - `128974848` - `129e6` - `129M` - `123Mi` Pay attention to the case of the suffixes. If you request `400m` of ephemeral-storage, this is a request for 0.4 bytes. Someone who types that probably meant to ask for 400 mebibytes (`400Mi`) or 400 megabytes (`400M`). In the following example, the Pod has two containers. Each container has a request of 2GiB of local ephemeral storage. Each container has a limit of 4GiB of local ephemeral storage. Therefore, the Pod has a request of 4GiB of local ephemeral storage, and a limit of 8GiB of local ephemeral storage. 500Mi of that limit could be consumed by the `emptyDir` volume. ```yaml apiVersion: v1 kind: Pod metadata: name: frontend spec: containers: - name: app image: images.my-company.example/app:v4 resources: requests: ephemeral-storage: "2Gi" limits: ephemeral-storage: "4Gi" volumeMounts: - name: ephemeral mountPath: "/tmp" - name: log-aggregator image: images.my-company.example/log-aggregator:v6 resources: requests: ephemeral-storage: "2Gi" limits: ephemeral-storage: "4Gi" volumeMounts: - name: ephemeral mountPath: "/tmp" volumes: - name: ephemeral emptyDir: sizeLimit: 500Mi ```

- `en/concepts/configuration/manage-resources-containers.md` :: **Resource units in Kubernetes > Memory resource units** (`doc_559868821507`, 150 mots)

  > Limits and requests for `memory` are measured in bytes. You can express memory as a plain integer or as a fixed-point number using one of these quantity suffixes: E, P, T, G, M, k. You can also use the power-of-two equivalents: Ei, Pi, Ti, Gi, Mi, Ki. The Kubernetes API also allows m as a suffix (for millibytes: 1/1000 of a byte), but this isn't useful to specify: you must always assign whole numbers of bytes, or sometimes larger chunks such as multiples of 1 gibibyte. Here are some examples of memory quantities that represent roughly the same value: ```shell 128974848, 129e6, 129M, 128974848000m, 123Mi ``` Pay attention to the case of the suffixes. "M" means megabytes, while "m" means millibytes. If you request `400m` of memory, this is a request for 0.4 bytes. Someone who types that probably meant to ask for 400 mebibytes (`400Mi`) or 400 megabytes (`400M`).


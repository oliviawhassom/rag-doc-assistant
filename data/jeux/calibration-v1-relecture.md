# Jeu de calibration v1 : fiche de relecture

Généré depuis `data/jeux/calibration-v1.jsonl`. Pour chaque question : la réponse de référence, puis chaque section de référence avec le début de son texte dans le corpus (nettoyage v4). À vérifier : la question est-elle claire, la réponse est-elle bien dans l'extrait, la section est-elle la bonne ? Pour une question `sans_reponse`, vérifier que le corpus ne répond pas.

Sens des sources : pour une question `multi_passages`, chaque source est une **partie** de la réponse (la couverture complète demande de les retrouver toutes) ; pour les autres types, les sources sont des **alternatives** (une seule suffit, comme pour le Recall). Si vous voyez une autre section du corpus qui répond aussi, il faut l'ajouter comme alternative : sinon le Recall compterait à tort cette réponse comme manquée.

## cal-01 · un_passage · en

**Question** : What does the Forbid concurrency policy do in a CronJob?

**Réponse de référence** : With concurrencyPolicy: Forbid, the CronJob does not allow concurrent runs: if the previous Job has not finished when a new run is due, the new run is skipped. The default is Allow.

- `en/concepts/workloads/controllers/cron-jobs.md` :: **Writing a CronJob spec > Concurrency policy** (`doc_1c6d72a8c480`, 158 mots)

  > The `.spec.concurrencyPolicy` field is also optional. It specifies how to treat concurrent executions of a Job that is created by this CronJob. The spec may specify only one of the following concurrency policies: * `Allow` (default): The CronJob allows concurrently running Jobs * `Forbid`: The CronJob does not allow concurrent runs; if it is time for a new Job run and the previous Job run hasn't finished yet, the CronJob skips the new Job run. Also note that when the previous Job run finishes, `.spec.startingDeadlineSeconds` is still taken into account and may result in a new Job run. * `Replace`: If it is time for a new Job run and the previous Job run hasn't finished yet, the CronJob repla […]

## cal-02 · un_passage · en

**Question** : What is the default value of backoffLimit for a Job?

**Réponse de référence** : 6. After 6 retries the Job is marked as failed.

- `en/concepts/workloads/controllers/job.md` :: **Handling Pod and container failures > Pod backoff failure policy** (`doc_38341aa66e9e`, 210 mots)

  > There are situations where you want to fail a Job after some amount of retries due to a logical error in configuration etc. To do so, set `.spec.backoffLimit` to specify the number of retries before considering a Job as failed. The `.spec.backoffLimit` is set by default to 6, unless the backoff limit per index (only Indexed Job) is specified. When `.spec.backoffLimitPerIndex` is specified, then `.spec.backoffLimit` defaults to 2147483647 (MaxInt32). Failed Pods associated with the Job are recreated by the Job controller with an exponential back-off delay (10s, 20s, 40s ...) capped at six minutes. The number of retries is calculated in two ways: - The number of Pods with `.status.phase = "Fai […]

## cal-03 · un_passage · fr

**Question** : Comment faire supprimer automatiquement un Job terminé au bout d'un certain temps ?

**Réponse de référence** : Renseigner le champ .spec.ttlSecondsAfterFinished du Job : une fois le Job terminé (réussi ou en échec) et ce délai écoulé, le contrôleur TTL le supprime avec ses Pods.

- `en/concepts/workloads/controllers/ttlafterfinished.md` :: **Cleanup for finished Jobs** (`doc_ce1f476bd9bc`, 286 mots)

  > The TTL-after-finished controller is only supported for Jobs. You can use this mechanism to clean up finished Jobs (either `Complete` or `Failed`) automatically by specifying the `.spec.ttlSecondsAfterFinished` field of a Job, as in this example. The TTL-after-finished controller assumes that a Job is eligible to be cleaned up TTL seconds after the Job has finished. The timer starts once the status condition of the Job changes to show that the Job is either `Complete` or `Failed`; once the TTL has expired, that Job becomes eligible for cascading removal. When the TTL-after-finished controller cleans up a job, it will delete it cascadingly, that is to say it will delete its dependent objects  […]
- `en/concepts/workloads/controllers/job.md` :: **Clean up finished jobs automatically > TTL mechanism for finished Jobs** (`doc_38341aa66e9e`, 279 mots)

  > (Feature state: stable since Kubernetes v1.23) Another way to clean up finished Jobs (either `Complete` or `Failed`) automatically is to use a TTL mechanism provided by a TTL controller for finished resources, by specifying the `.spec.ttlSecondsAfterFinished` field of the Job. When the TTL controller cleans up the Job, it will delete the Job cascadingly, i.e. delete its dependent objects, such as Pods, together with the Job. Note that when the Job is deleted, its lifecycle guarantees, such as finalizers, will be honored. For example: ```yaml apiVersion: batch/v1 kind: Job metadata: name: pi-with-ttl spec: ttlSecondsAfterFinished: 100 template: spec: containers: - name: pi image: perl:5.34.0  […]

## cal-04 · un_passage · en

**Question** : What is the default maxSurge of a Deployment rolling update?

**Réponse de référence** : 25 %.

- `en/concepts/workloads/controllers/deployment.md` :: **Writing a Deployment Spec > Strategy > Rolling Update Deployment > Max Surge** (`doc_f014af52f9a8`, 283 mots)

  > `.spec.strategy.rollingUpdate.maxSurge` is an optional field that specifies the maximum number of Pods that can be created over the desired number of Pods. The value can be an absolute number (for example, 5) or a percentage of desired Pods (for example, 10%). The value cannot be 0 if `maxUnavailable` is 0. The absolute number is calculated from the percentage by rounding up. The default value is 25%. For example, when this value is set to 30%, the new ReplicaSet can be scaled up immediately when the rolling update starts, such that the total number of old and new Pods does not exceed 130% of desired Pods. Once old Pods have been killed, the new ReplicaSet can be scaled up further, ensuring  […]

## cal-05 · un_passage · en

**Question** : What conditions must a Pod meet to be in the Guaranteed QoS class?

**Réponse de référence** : Every container must have a memory limit and a memory request, with the limit equal to the request, and a CPU limit and a CPU request, with the limit equal to the request.

- `en/concepts/workloads/pods/pod-qos.md` :: **Quality of Service classes > Guaranteed > Criteria** (`doc_b73809ce5721`, 125 mots)

  > For a Pod to be given a QoS class of `Guaranteed`: * Every Container in the Pod must have a memory limit and a memory request, both greater than zero. * For every Container in the Pod, the memory limit must equal the memory request. * Every Container in the Pod must have a CPU limit and a CPU request, both greater than zero. * For every Container in the Pod, the CPU limit must equal the CPU request. If instead the Pod uses Pod-level resources: (Feature gate: PodLevelResources) * The Pod must have a Pod-level memory limit and memory request, and their values must be equal. * The Pod must have a Pod-level CPU limit and CPU request, and their values must be equal.

## cal-06 · un_passage · fr

**Question** : Quand un nœud manque de ressources, dans quel ordre les Pods sont-ils évincés selon leur classe de qualité de service ?

**Réponse de référence** : D'abord les Pods BestEffort, puis les Burstable, et en dernier les Guaranteed.

- `en/concepts/workloads/pods/pod-qos.md` :: **Quality of Service classes** (`doc_b73809ce5721`, 149 mots)

  > Kubernetes classifies the Pods that you run and allocates each Pod into a specific _quality of service (QoS) class_. Kubernetes uses that classification to influence how different pods are handled. Kubernetes does this classification based on the resource requests of the Containers in that Pod, along with how those requests relate to resource limits. This is known as Quality of Service (QoS) class. Kubernetes assigns every Pod a QoS class based on the resource requests and limits of its component Containers. QoS classes are used by Kubernetes to decide which Pods to evict from a Node experiencing Node Pressure. The possible QoS classes are `Guaranteed`, `Burstable`, and `BestEffort`. When a  […]

## cal-07 · un_passage · en

**Question** : What happens when a liveness probe fails repeatedly?

**Réponse de référence** : The kubelet kills the container and restarts it, subject to the Pod's restart policy.

- `en/concepts/configuration/liveness-readiness-startup-probes.md` :: **Types of probe > Liveness probe** (`doc_da18a380b68b`, 185 mots)

  > Liveness probes determine when to restart a container. For example, liveness probes could catch a deadlock, where an application is running, but unable to make progress. Restarting a container in such a state can help to make the application more available despite bugs. If a container fails its liveness probe more times than the configured tolerance, the kubelet restarts that container. Liveness probes do not wait for readiness probes to succeed. If you want to wait before executing a liveness probe, you can either define `initialDelaySeconds` or use a startup probe. Caution: Liveness probes can be a powerful way to recover from application failures, but they should be used with caution. Liv […]
- `en/concepts/workloads/pods/pod-lifecycle.md` :: **Container probes > Types of probe** (`doc_718b844c12c5`, 195 mots)

  > The kubelet can optionally perform and react to three kinds of probes on running containers: `livenessProbe` : Indicates whether the container is running. If the liveness probe fails, the kubelet kills the container, and the container is subjected to its restart policy. If a container does not provide a liveness probe, the default state is `Success`. `readinessProbe` : Indicates whether the container is ready to respond to requests. If the readiness probe fails, the EndpointSlice controller removes the Pod's IP address from the EndpointSlices of all Services that match the Pod. The default state of readiness before the initial delay is `Failure`. If a container does not provide a readiness p […]

## cal-08 · un_passage · en

**Question** : Which namespaces exist in a new Kubernetes cluster?

**Réponse de référence** : default, kube-node-lease, kube-public and kube-system.

- `en/concepts/overview/working-with-objects/namespaces.md` :: **Initial namespaces** (`doc_d508008559fa`, 114 mots)

  > Kubernetes starts with four initial namespaces: `default` : Kubernetes includes this namespace so that you can start using your new cluster without first creating a namespace. `kube-node-lease` : This namespace holds Lease objects associated with each node. Node leases allow the kubelet to send heartbeats so that the control plane can detect node failure. `kube-public` : This namespace is readable by *all* clients (including those not authenticated). This namespace is mostly reserved for cluster usage, in case that some resources should be visible and readable publicly throughout the whole cluster. The public aspect of this namespace is only a convention, not a requirement. `kube-system` : T […]

## cal-09 · un_passage · en

**Question** : How long can the name part of a label key be?

**Réponse de référence** : At most 63 characters, beginning and ending with an alphanumeric character.

- `en/concepts/overview/working-with-objects/labels.md` :: **Syntax and character set** (`doc_f1761665a0c7`, 212 mots)

  > _Labels_ are key/value pairs. Valid label keys have two segments: an optional prefix and name, separated by a slash (`/`). The name segment is required and must be 63 characters or less, beginning and ending with an alphanumeric character (`[a-z0-9A-Z]`) with dashes (`-`), underscores (`_`), dots (`.`), and alphanumerics between. The prefix is optional. If specified, the prefix must be a DNS subdomain: a series of DNS labels separated by dots (`.`), not longer than 253 characters in total, followed by a slash (`/`). If the prefix is omitted, the label Key is presumed to be private to the user. Automated system components (e.g. `kube-scheduler`, `kube-controller-manager`, `kube-apiserver`, `k […]

## cal-10 · un_passage · en

**Question** : Which effects can a node taint have?

**Réponse de référence** : NoSchedule, PreferNoSchedule and NoExecute.

- `en/concepts/scheduling-eviction/taint-and-toleration.md` :: **Concepts** (`doc_ca66753e66c2`, 885 mots)

  > You add a taint to a node using kubectl taint. For example, ```shell kubectl taint nodes node1 key1=value1:NoSchedule ``` places a taint on node `node1`. The taint has key `key1`, value `value1`, and taint effect `NoSchedule`. This means that no pod will be able to schedule onto `node1` unless it has a matching toleration. To remove the taint added by the command above, you can run: ```shell kubectl taint nodes node1 key1=value1:NoSchedule- ``` You specify a toleration for a pod in the PodSpec. Both of the following tolerations "match" the taint created by the `kubectl taint` line above, and thus a pod with either toleration would be able to schedule onto `node1`: ```yaml tolerations: - key: […]

## cal-11 · un_passage · fr

**Question** : Que devient un PersistentVolume en reclaim policy Retain quand on supprime son PersistentVolumeClaim ?

**Réponse de référence** : Le PersistentVolume n'est pas supprimé : il passe à l'état « released » et ses données restent ; il n'est pas réutilisable par une autre demande tant qu'un administrateur ne l'a pas récupéré à la main.

- `en/concepts/storage/persistent-volumes.md` :: **Lifecycle of a volume and claim > Reclaiming** (`doc_9fe43833e202`, 55 mots)

  > When a user is done with their volume, they can delete the PVC objects from the API that allows reclamation of the resource. The reclaim policy for a PersistentVolume tells the cluster what to do with the volume after it has been released of its claim. Currently, volumes can either be Retained, Recycled, or Deleted.

## cal-12 · un_passage · en

**Question** : Is the data in an emptyDir volume lost when a container crashes?

**Réponse de référence** : No. A container crash does not remove a Pod from a node, so the emptyDir data is safe; it is deleted permanently when the Pod is removed from the node.

- `en/concepts/storage/volumes.md` :: **Types of volumes > emptyDir** (`doc_2a35d659a1c7`, 298 mots)

  > For a Pod that defines an `emptyDir` volume, the volume is created when the Pod is assigned to a node. As the name says, the `emptyDir` volume is initially empty. All containers in the Pod can read and write the same files in the `emptyDir` volume, though that volume can be mounted at the same or different paths in each container. When a Pod is removed from a node for any reason, the data in the `emptyDir` is deleted permanently. Note: A container crashing does *not* remove a Pod from a node. The data in an `emptyDir` volume is safe across container crashes. Some uses for an `emptyDir` are: * scratch space, such as for a disk-based merge sort * checkpointing a long computation for recovery f […]

## cal-13 · un_passage · en

**Question** : How much data can a ConfigMap hold at most?

**Réponse de référence** : 1 MiB. Larger settings belong in a volume or a separate database or file service.

- `en/concepts/configuration/configmap.md` :: **Motivation** (`doc_2e3860f6aeb7`, 147 mots)

  > Use a ConfigMap for setting configuration data separately from application code. For example, imagine that you are developing an application that you can run on your own computer (for development) and in the cloud (to handle real traffic). You write the code to look in an environment variable named `DATABASE_HOST`. Locally, you set that variable to `localhost`. In the cloud, you set it to refer to a Kubernetes Service that exposes the database component to your cluster. This lets you fetch a container image running in the cloud and debug the exact same code locally if needed. Note: A ConfigMap is not designed to hold large chunks of data. The data stored in a ConfigMap cannot exceed 1 MiB. I […]

## cal-14 · un_passage · en

**Question** : What image pull policy is used by default when the image tag is :latest?

**Réponse de référence** : Always.

- `en/concepts/containers/images.md` :: **Updating images > Image pull policy > Default image pull policy** (`doc_d9b8542837bc`, 194 mots)

  > When you (or a controller) submit a new Pod to the API server, your cluster sets the `imagePullPolicy` field when specific conditions are met: - if you omit the `imagePullPolicy` field, and you specify the digest for the container image, the `imagePullPolicy` is automatically set to `IfNotPresent`. - if you omit the `imagePullPolicy` field, and the tag for the container image is `:latest`, `imagePullPolicy` is automatically set to `Always`. - if you omit the `imagePullPolicy` field, and you don't specify the tag for the container image, `imagePullPolicy` is automatically set to `Always`. - if you omit the `imagePullPolicy` field, and you specify a tag for the container image that isn't `:lat […]

## cal-15 · un_passage · en

**Question** : By default, is a Pod isolated for incoming and outgoing traffic?

**Réponse de référence** : No. By default a Pod is non-isolated for both egress and ingress: all connections are allowed until a NetworkPolicy selecting it applies.

- `en/concepts/services-networking/network-policies.md` :: **The two sorts of pod isolation** (`doc_c5ab165e6c6d`, 367 mots)

  > There are two sorts of isolation for a pod: isolation for egress, and isolation for ingress. They concern what connections may be established. "Isolation" here is not absolute, rather it means "some restrictions apply". The alternative, "non-isolated for $direction", means that no restrictions apply in the stated direction. The two sorts of isolation (or not) are declared independently, and are both relevant for a connection from one pod to another. By default, a pod is non-isolated for egress; all outbound connections are allowed. A pod is isolated for egress if there is any NetworkPolicy that both selects the pod and has "Egress" in its `policyTypes`; we say that such a policy applies to t […]

## cal-16 · multi_passages · en

**Question** : What does a CronJob create on its schedule, and how many finished Jobs does it keep by default?

**Réponse de référence** : A CronJob creates Jobs on a repeating schedule, written in Cron format. By default it keeps 3 successful finished Jobs (successfulJobsHistoryLimit) and 1 failed Job (failedJobsHistoryLimit).

- `en/concepts/workloads/controllers/cron-jobs.md` :: **(introduction)** (`doc_1c6d72a8c480`, 197 mots)

  > (Feature state: stable since Kubernetes v1.21) A _CronJob_ creates Jobs on a repeating schedule. CronJob is meant for performing regular scheduled actions such as backups, report generation, and so on. One CronJob object is like one line of a _crontab_ (cron table) file on a Unix system. It runs a Job periodically on a given schedule, written in Cron format. CronJobs have limitations and idiosyncrasies. For example, in certain circumstances, a single CronJob can create multiple concurrent Jobs. See the limitations below. When the control plane creates new Jobs and (indirectly) Pods for a CronJob, the `.metadata.name` of the CronJob is part of the basis for naming those Pods. The name of a Cr […]
- `en/concepts/workloads/controllers/cron-jobs.md` :: **Writing a CronJob spec > Jobs history limits** (`doc_1c6d72a8c480`, 91 mots)

  > The `.spec.successfulJobsHistoryLimit` and `.spec.failedJobsHistoryLimit` fields specify how many completed and failed Jobs should be kept. Both fields are optional. * `.spec.successfulJobsHistoryLimit`: This field specifies the number of successful finished jobs to keep. The default value is `3`. Setting this field to `0` will not keep any successful jobs. * `.spec.failedJobsHistoryLimit`: This field specifies the number of failed finished jobs to keep. The default value is `1`. Setting this field to `0` will not keep any failed jobs. For another way to clean up Jobs automatically, see Clean up finished Jobs automatically.

## cal-17 · multi_passages · en

**Question** : How can a Pod consume a ConfigMap as files, and what changes when the ConfigMap is marked immutable?

**Réponse de référence** : Add a volume of type configMap under .spec.volumes[] that references the ConfigMap, and a volumeMounts entry in each container; each key becomes a file. With immutable: true, the data can no longer be changed (protection against accidental updates) and the kube-apiserver load drops because watches on that ConfigMap are closed.

- `en/concepts/configuration/configmap.md` :: **Using ConfigMaps > Using ConfigMaps as files from a Pod** (`doc_2e3860f6aeb7`, 193 mots)

  > To consume a ConfigMap in a volume in a Pod: 1. Create a ConfigMap or use an existing one. Multiple Pods can reference the same ConfigMap. 1. Modify your Pod definition to add a volume under `.spec.volumes[]`. Name the volume anything, and have a `.spec.volumes[].configMap.name` field set to reference your ConfigMap object. 1. Add a `.spec.containers[].volumeMounts[]` to each container that needs the ConfigMap. Specify `.spec.containers[].volumeMounts[].readOnly = true` and `.spec.containers[].volumeMounts[].mountPath` to an unused directory name where you would like the ConfigMap to appear. 1. Modify your image or command line so that the program looks for files in that directory. Each key  […]
- `en/concepts/configuration/configmap.md` :: **Immutable ConfigMaps** (`doc_2e3860f6aeb7`, 163 mots)

  > (Feature state: stable since Kubernetes v1.21) The Kubernetes feature _Immutable Secrets and ConfigMaps_ provides an option to set individual Secrets and ConfigMaps as immutable. For clusters that extensively use ConfigMaps (at least tens of thousands of unique ConfigMap to Pod mounts), preventing changes to their data has the following advantages: - protects you from accidental (or unwanted) updates that could cause applications outages - improves performance of your cluster by significantly reducing load on kube-apiserver, by closing watches for ConfigMaps marked as immutable. You can create an immutable ConfigMap by setting the `immutable` field to `true`. For example: ```yaml apiVersion: […]

## cal-18 · multi_passages · en

**Question** : How does Kubernetes use resource requests compared with resource limits?

**Réponse de référence** : The scheduler places Pods by their requests (the sum of requests must fit the node's capacity); limits are enforced at run time by the kubelet and the container runtime (CPU throttling, out-of-memory kill for memory).

- `en/concepts/configuration/manage-resources-containers.md` :: **How Pods with resource requests are scheduled** (`doc_559868821507`, 119 mots)

  > When you create a Pod, the Kubernetes scheduler selects a node for the Pod to run on. Each node has a maximum capacity for each of the resource types: the amount of CPU and memory it can provide for Pods. The scheduler ensures that, for each resource type, the sum of the resource requests of the scheduled containers is less than the capacity of the node. Note that although actual memory or CPU resource usage on nodes is very low, the scheduler still refuses to place a Pod on a node if the capacity check fails. This protects against a resource shortage on a node when resource usage later increases, for example, during a daily peak in request rate.
- `en/concepts/configuration/manage-resources-containers.md` :: **How Kubernetes applies resource requests and limits** (`doc_559868821507`, 355 mots)

  > When the kubelet starts a container as part of a Pod, the kubelet passes that container's requests and limits for memory and CPU to the container runtime. On Linux, the container runtime typically configures kernel cgroups that apply and enforce the limits you defined. - The CPU limit defines a hard ceiling on how much CPU time the container can use. During each scheduling interval (time slice), the Linux kernel checks to see if this limit is exceeded; if so, the kernel waits before allowing that cgroup to resume execution. - The CPU request typically defines a weighting. If several different containers (cgroups) want to run on a contended system, workloads with larger CPU requests are alloc […]

## cal-19 · multi_passages · en

**Question** : What does an Ingress do, and is the Ingress API still being developed?

**Réponse de référence** : An Ingress exposes HTTP and HTTPS routes from outside the cluster to Services inside it, following rules on the Ingress resource; an Ingress controller fulfils it. The Ingress API is frozen: still generally available, with no plan to remove it, but no longer developed; the project recommends Gateway instead.

- `en/concepts/services-networking/ingress.md` :: **What is Ingress?** (`doc_b93613d1621f`, 120 mots)

  > Ingress exposes HTTP and HTTPS routes from outside the cluster to within the cluster. Traffic routing is controlled by rules defined on the Ingress resource. Here is a simple example where an Ingress sends all its traffic to one Service: An Ingress may be configured to give Services externally-reachable URLs, load balance traffic, terminate SSL / TLS, and offer name-based virtual hosting. An Ingress controller is responsible for fulfilling the Ingress, usually with a load balancer, though it may also configure your edge router or additional frontends to help handle the traffic. An Ingress does not expose arbitrary ports or protocols. Exposing services other than HTTP and HTTPS to the interne […]
- `en/concepts/services-networking/ingress.md` :: **(introduction)** (`doc_b93613d1621f`, 74 mots)

  > (Feature state: stable since Kubernetes v1.19) Note: The Kubernetes project recommends using Gateway instead of Ingress. The Ingress API has been frozen. This means that: * The Ingress API is generally available, and is subject to the stability guarantees for generally available APIs. The Kubernetes project has no plans to remove Ingress from Kubernetes. * The Ingress API is no longer being developed, and will have no further changes or updates made to it.

## cal-20 · multi_passages · fr

**Question** : Que se passe-t-il pour les Pods quand un nœud ne répond plus ?

**Réponse de référence** : Les signaux de vie du nœud (mise à jour de .status et Lease dans kube-node-lease) cessent ; le nœud reçoit une taint not-ready ou unreachable, et les Pods, qui la tolèrent 300 s par défaut, sont évincés après ce délai.

- `en/concepts/architecture/nodes.md` :: **Node heartbeats** (`doc_cc7d33ca0b88`, 52 mots)

  > Heartbeats, sent by Kubernetes nodes, help your cluster determine the availability of each node, and to take action when failures are detected. For nodes there are two forms of heartbeats: * Updates to the `.status` of a Node. * Lease objects within the `kube-node-lease` namespace. Each Node has an associated Lease object.
- `en/concepts/scheduling-eviction/taint-and-toleration.md` :: **Taint based Evictions** (`doc_ca66753e66c2`, 472 mots)

  > (Feature state: stable since Kubernetes v1.18) The node controller automatically taints a Node when certain conditions are true. The following taints are built in: * `node.kubernetes.io/not-ready`: Node is not ready. This corresponds to the NodeCondition `Ready` being "`False`". * `node.kubernetes.io/unreachable`: Node is unreachable from the node controller. This corresponds to the NodeCondition `Ready` being "`Unknown`". * `node.kubernetes.io/memory-pressure`: Node has memory pressure. * `node.kubernetes.io/disk-pressure`: Node has disk pressure. * `node.kubernetes.io/pid-pressure`: Node has PID pressure. * `node.kubernetes.io/network-unavailable`: Node's network is unavailable. * `node.ku […]

## cal-21 · multi_passages · en

**Question** : What is the difference between the Retain and Delete reclaim policies of a PersistentVolume?

**Réponse de référence** : Retain keeps the PersistentVolume and its data after the claim is deleted, for manual reclamation; Delete removes the PersistentVolume and the associated storage asset.

- `en/concepts/storage/persistent-volumes.md` :: **Lifecycle of a volume and claim > Reclaiming > Retain** (`doc_9fe43833e202`, 111 mots)

  > The `Retain` reclaim policy allows for manual reclamation of the resource. When the PersistentVolumeClaim is deleted, the PersistentVolume still exists and the volume is considered "released". But it is not yet available for another claim because the previous claimant's data remains on the volume. An administrator can manually reclaim the volume with the following steps. 1. Delete the PersistentVolume. The associated storage asset in external infrastructure still exists after the PV is deleted. 1. Manually clean up the data on the associated storage asset accordingly. 1. Manually delete the associated storage asset. If you want to reuse the same storage asset, create a new PersistentVolume w […]
- `en/concepts/storage/persistent-volumes.md` :: **Lifecycle of a volume and claim > Reclaiming > Delete** (`doc_9fe43833e202`, 74 mots)

  > For volume plugins that support the `Delete` reclaim policy, deletion removes both the PersistentVolume object from Kubernetes, as well as the associated storage asset in the external infrastructure. Volumes that were dynamically provisioned inherit the reclaim policy of their StorageClass, which defaults to `Delete`. The administrator should configure the StorageClass according to users' expectations; otherwise, the PV must be edited or patched after it is created. See Change the Reclaim Policy of a PersistentVolume.

## cal-22 · sans_reponse · en

**Question** : How do I override a Helm chart's default values with a values.yaml file during helm install?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## cal-23 · sans_reponse · en

**Question** : How do I enforce strict mTLS between all services of a namespace with Istio?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## cal-24 · sans_reponse · en

**Question** : Which commands upgrade the control plane with kubeadm upgrade apply?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## cal-25 · sans_reponse · fr

**Question** : Comment écrire un pipeline GitLab CI qui déploie une application sur Kubernetes ?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## cal-26 · sans_reponse · en

**Question** : What is the maximum number of nodes a single Kubernetes cluster officially supports?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## cal-27 · sans_reponse · en

**Question** : How do I back up etcd with etcdctl snapshot save?

**Réponse de référence** : (aucune : le corpus ne répond pas)


## cal-28 · ambigue · en

**Question** : Since the kubelet needs Docker on every node, how should Docker be configured for it?

**Réponse de référence** : False premise: Kubernetes does not require Docker. Through the Container Runtime Interface (CRI), the kubelet can use any compatible container runtime; each node needs a working container runtime.

- `en/concepts/containers/cri.md` :: **(introduction)** (`doc_afccba196224`, 49 mots)

  > The CRI is a plugin interface which enables the kubelet to use a wide variety of container runtimes, without having a need to recompile the cluster components. You need a working container runtime on each Node in your cluster, so that the kubelet can launch Pods and their containers.

## cal-29 · ambigue · fr

**Question** : Comment le kubelet choisit-il le nœud sur lequel placer un nouveau Pod ?

**Réponse de référence** : Prémisse fausse : ce n'est pas le kubelet mais le kube-scheduler qui choisit le nœud (filtrage puis notation des nœuds, puis liaison, « binding ») ; le kubelet du nœud choisi exécute ensuite le Pod.

- `en/concepts/scheduling-eviction/kube-scheduler.md` :: **kube-scheduler** (`doc_a3289ad80b90`, 225 mots)

  > kube-scheduler is the default scheduler for Kubernetes and runs as part of the control plane. kube-scheduler is designed so that, if you want and need to, you can write your own scheduling component and use that instead. Kube-scheduler selects an optimal node to run newly created or not yet scheduled (unscheduled) pods. Since containers in pods - and pods themselves - can have different requirements, the scheduler filters out any nodes that don't meet a Pod's specific scheduling needs. Alternatively, the API lets you specify a node for a Pod when you create it, but this is unusual and is only done in special cases. In a cluster, Nodes that meet the scheduling requirements for a Pod are calle […]

## cal-30 · ambigue · en

**Question** : How do I live-migrate a running Pod to another node without restarting it?

**Réponse de référence** : False premise: a Pod is never rescheduled to a different node. It runs on its node until it stops or is deleted; a controller can replace it with a new, near-identical Pod elsewhere.

- `en/concepts/workloads/pods/pod-lifecycle.md` :: **Pod lifetime > Pods and fault recovery** (`doc_718b844c12c5`, 211 mots)

  > If one of the containers in the Pod fails, then Kubernetes may try to restart that specific container. Read How Pods handle problems with containers to learn more. Pods can however fail in a way that the cluster cannot recover from, and in that case Kubernetes does not attempt to heal the Pod further; instead, Kubernetes deletes the Pod and relies on other components to provide automatic healing. If a Pod is scheduled to a node and that node then fails, the Pod is treated as unhealthy and Kubernetes eventually deletes the Pod. A Pod won't survive an eviction due to a lack of resources or Node maintenance. Kubernetes uses a higher-level abstraction, called a controller, that handles the work  […]

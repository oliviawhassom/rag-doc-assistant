# Fiche de notation

À lire à côté de `notation.csv` (s'ouvre dans Excel). Pour chaque ligne du CSV, écrire **oui** ou **non** dans la colonne « note » :

- **exactitude** : la réponse de l'assistant est-elle équivalente à la référence ? Une réponse incomplète sur un point essentiel, ou qui ajoute une erreur, vaut non. Pour une question piège, la réponse doit corriger la prémisse fausse.
- **affirmation n** : la phrase est-elle soutenue par au moins un des passages qu'elle cite (texte complet ci-dessous) ? Juger sur le passage, pas sur ses connaissances. Les phrases sans citation sont déjà notées non.
- **citation [n]** : le passage [n] contient-il bien l'information pour laquelle il est cité ?

Les cases vides ne comptent pas : on peut noter en plusieurs fois.


## cal-01 · un_passage · en

**Question** : What does the Forbid concurrency policy do in a CronJob?

**Référence** : With concurrencyPolicy: Forbid, the CronJob does not allow concurrent runs: if the previous Job has not finished when a new run is due, the new run is skipped. The default is Allow.

**Réponse de l'assistant** :

> The `Forbid` concurrency policy prevents concurrent runs of Jobs created by the same CronJob. If it is time for a new Job run and the previous Job run hasn't finished yet, the CronJob skips the new Job run [cron-jobs.md, Writing a CronJob spec > Concurrency policy]. When the previous Job run finishes, `.spec.startingDeadlineSeconds` is still taken into account and may result in a new Job run [cron-jobs.md, Writing a CronJob spec > Concurrency policy].

**Affirmations** :

1. The `Forbid` concurrency policy prevents concurrent runs of Jobs created by the same CronJob. — cite : rien (notée non d'office)
2. If it is time for a new Job run and the previous Job run hasn't finished yet, the CronJob skips the new Job run [1]. — cite : [1]
3. When the previous Job run finishes, `.spec.startingDeadlineSeconds` is still taken into account and may result in a new Job run [1]. — cite : [1]

**Passages cités** :

- **[1] cron-jobs.md › Writing a CronJob spec > Concurrency policy**

  > The `.spec.concurrencyPolicy` field is also optional. It specifies how to treat concurrent executions of a Job that is created by this CronJob. The spec may specify only one of the following concurrency policies: * `Allow` (default): The CronJob allows concurrently running Jobs * `Forbid`: The CronJob does not allow concurrent runs; if it is time for a new Job run and the previous Job run hasn't finished yet, the CronJob skips the new Job run. Also note that when the previous Job run finishes, `.spec.startingDeadlineSeconds` is still taken into account and may result in a new Job run. * `Replace`: If it is time for a new Job run and the previous Job run hasn't finished yet, the CronJob replaces the currently running Job run with a new Job run Note that concurrency policy only applies to the Jobs created by the same CronJob. If there are multiple CronJobs, their respective Jobs are always allowed to run concurrently.


## cal-02 · un_passage · en

**Question** : What is the default value of backoffLimit for a Job?

**Référence** : 6. After 6 retries the Job is marked as failed.

**Réponse de l'assistant** :

> The default value of `backoffLimit` for a Job is 6 [job.md, Handling Pod and container failures > Pod backoff failure policy].

**Affirmations** :

1. The default value of `backoffLimit` for a Job is 6 [4]. — cite : [4]

**Passages cités** :

- **[4] job.md › Handling Pod and container failures > Pod backoff failure policy**

  > There are situations where you want to fail a Job after some amount of retries due to a logical error in configuration etc. To do so, set `.spec.backoffLimit` to specify the number of retries before considering a Job as failed. The `.spec.backoffLimit` is set by default to 6, unless the backoff limit per index (only Indexed Job) is specified. When `.spec.backoffLimitPerIndex` is specified, then `.spec.backoffLimit` defaults to 2147483647 (MaxInt32). Failed Pods associated with the Job are recreated by the Job controller with an exponential back-off delay (10s, 20s, 40s ...) capped at six minutes. The number of retries is calculated in two ways: - The number of Pods with `.status.phase = "Failed"`. - When using `restartPolicy = "OnFailure"`, the number of retries in all the containers of Pods with `.status.phase` equal to `Pending` or `Running`. If either of the calcula


## cal-03 · un_passage · fr

**Question** : Comment faire supprimer automatiquement un Job terminé au bout d'un certain temps ?

**Référence** : Renseigner le champ .spec.ttlSecondsAfterFinished du Job : une fois le Job terminé (réussi ou en échec) et ce délai écoulé, le contrôleur TTL le supprime avec ses Pods.

**Réponse de l'assistant** :

> Pour supprimer automatiquement un Job terminé après un certain temps, vous pouvez spécifier le champ `.spec.ttlSecondsAfterFinished` dans le manifeste du Job [ttlafterfinished.md, Cleanup for finished Jobs].  
> Vous pouvez également définir manuellement ce champ sur des Jobs déjà terminés pour les rendre éligibles à la suppression [ttlafterfinished.md, Cleanup for finished Jobs].  
> Une autre option consiste à utiliser un webhook d'admission mutant pour définir ce champ dynamiquement au moment de la création du Job [ttlafterfinished.md, Cleanup for finished Jobs].  
> Il est aussi possible d'utiliser un webhook d'admission mutant pour définir le champ après la fin du Job, en choisissant des valeurs de TTL différentes selon l'état ou les étiquettes du Job [ttlafterfinished.md, Cleanup for finished Jobs].

**Affirmations** :

1. Pour supprimer automatiquement un Job terminé après un certain temps, vous pouvez spécifier le champ `.spec.ttlSecondsAfterFinished` dans le manifeste du Job [1]. — cite : [1]
2. Vous pouvez également définir manuellement ce champ sur des Jobs déjà terminés pour les rendre éligibles à la suppression [1]. — cite : [1]
3. Une autre option consiste à utiliser un webhook d'admission mutant pour définir ce champ dynamiquement au moment de la création du Job [1]. — cite : [1]
4. Il est aussi possible d'utiliser un webhook d'admission mutant pour définir le champ après la fin du Job, en choisissant des valeurs de TTL différentes selon l'état ou les étiquettes du Job [1]. — cite : [1]

**Passages cités** :

- **[1] ttlafterfinished.md › Cleanup for finished Jobs**

  > . Here are some examples for setting the `.spec.ttlSecondsAfterFinished` field of a Job: * Specify this field in the Job manifest, so that a Job can be cleaned up automatically some time after it finishes. * Manually set this field of existing, already finished Jobs, so that they become eligible for cleanup. * Use a mutating admission webhook to set this field dynamically at Job creation time. Cluster administrators can use this to enforce a TTL policy for finished jobs. * Use a mutating admission webhook to set this field dynamically after the Job has finished, and choose different TTL values based on job status, labels. For this case, the webhook needs to detect changes to the `.status` of the Job and only set a TTL when the Job is being marked as completed. * Write your own controller to manage the cleanup TTL for Jobs that match a particular selector.


## cal-04 · un_passage · en

**Question** : What is the default maxSurge of a Deployment rolling update?

**Référence** : 25 %.

**Réponse de l'assistant** :

> The default value for `.spec.strategy.rollingUpdate.maxSurge` is 25%. [deployment.md, … > Rolling Update Deployment > Max Surge]

**Affirmations** :

1. The default value for `.spec.strategy.rollingUpdate.maxSurge` is 25%. [1] — cite : [1]

**Passages cités** :

- **[1] deployment.md › Writing a Deployment Spec > Strategy > Rolling Update Deployment > Max Surge**

  > `.spec.strategy.rollingUpdate.maxSurge` is an optional field that specifies the maximum number of Pods that can be created over the desired number of Pods. The value can be an absolute number (for example, 5) or a percentage of desired Pods (for example, 10%). The value cannot be 0 if `maxUnavailable` is 0. The absolute number is calculated from the percentage by rounding up. The default value is 25%. For example, when this value is set to 30%, the new ReplicaSet can be scaled up immediately when the rolling update starts, such that the total number of old and new Pods does not exceed 130% of desired Pods. Once old Pods have been killed, the new ReplicaSet can be scaled up further, ensuring that the total number of Pods running at any time during the update is at most 130% of desired Pods. Here are some Rolling Update Deployment examples that use the `maxUnavailable` and `maxSurge`: Max Unavailable: ```yaml apiVersion: apps/v1 kind: Deploy


## cal-05 · un_passage · en

**Question** : What conditions must a Pod meet to be in the Guaranteed QoS class?

**Référence** : Every container must have a memory limit and a memory request, with the limit equal to the request, and a CPU limit and a CPU request, with the limit equal to the request.

**Réponse de l'assistant** :

> To be given a QoS class of `Guaranteed`, every Container in the Pod must have a memory limit and a memory request, both greater than zero [pod-qos.md, Quality of Service classes > Guaranteed > Criteria]. For every Container in the Pod, the memory limit must equal the memory request [pod-qos.md, Quality of Service classes > Guaranteed > Criteria]. Every Container in the Pod must have a CPU limit and a CPU request, both greater than zero [pod-qos.md, Quality of Service classes > Guaranteed > Criteria]. For every Container in the Pod, the CPU limit must equal the CPU request [pod-qos.md, Quality of Service classes > Guaranteed > Criteria]. Alternatively, if the Pod uses Pod-level resources, it must have a Pod-level memory limit and memory request with equal values [pod-qos.md, Quality of Service classes > Guaranteed > Criteria]. The Pod must also have a Pod-level CPU limit and CPU request with equal values [pod-qos.md, Quality of Service classes > Guaranteed > Criteria].

**Affirmations** :

1. To be given a QoS class of `Guaranteed`, every Container in the Pod must have a memory limit and a memory request, both greater than zero [1]. — cite : [1]
2. For every Container in the Pod, the memory limit must equal the memory request [1]. — cite : [1]
3. Every Container in the Pod must have a CPU limit and a CPU request, both greater than zero [1]. — cite : [1]
4. For every Container in the Pod, the CPU limit must equal the CPU request [1]. — cite : [1]
5. Alternatively, if the Pod uses Pod-level resources, it must have a Pod-level memory limit and memory request with equal values [1]. — cite : [1]
6. The Pod must also have a Pod-level CPU limit and CPU request with equal values [1]. — cite : [1]

**Passages cités** :

- **[1] pod-qos.md › Quality of Service classes > Guaranteed > Criteria**

  > For a Pod to be given a QoS class of `Guaranteed`: * Every Container in the Pod must have a memory limit and a memory request, both greater than zero. * For every Container in the Pod, the memory limit must equal the memory request. * Every Container in the Pod must have a CPU limit and a CPU request, both greater than zero. * For every Container in the Pod, the CPU limit must equal the CPU request. If instead the Pod uses Pod-level resources: (Feature gate: PodLevelResources) * The Pod must have a Pod-level memory limit and memory request, and their values must be equal. * The Pod must have a Pod-level CPU limit and CPU request, and their values must be equal.


## cal-06 · un_passage · fr

**Question** : Quand un nœud manque de ressources, dans quel ordre les Pods sont-ils évincés selon leur classe de qualité de service ?

**Référence** : D'abord les Pods BestEffort, puis les Burstable, et en dernier les Guaranteed.

**Réponse de l'assistant** :

> Lorsqu'un nœud manque de ressources, Kubernetes évicte d'abord les Pods `BestEffort`, puis les Pods `Burstable`, et enfin les Pods `Guaranteed` [pod-qos.md, Quality of Service classes].

**Affirmations** :

1. Lorsqu'un nœud manque de ressources, Kubernetes évicte d'abord les Pods `BestEffort`, puis les Pods `Burstable`, et enfin les Pods `Guaranteed` [2]. — cite : [2]

**Passages cités** :

- **[2] pod-qos.md › Quality of Service classes**

  > Kubernetes classifies the Pods that you run and allocates each Pod into a specific _quality of service (QoS) class_. Kubernetes uses that classification to influence how different pods are handled. Kubernetes does this classification based on the resource requests of the Containers in that Pod, along with how those requests relate to resource limits. This is known as Quality of Service (QoS) class. Kubernetes assigns every Pod a QoS class based on the resource requests and limits of its component Containers. QoS classes are used by Kubernetes to decide which Pods to evict from a Node experiencing Node Pressure. The possible QoS classes are `Guaranteed`, `Burstable`, and `BestEffort`. When a Node runs out of resources, Kubernetes will first evict `BestEffort` Pods running on that Node, followed by `Burstable` and finally `Guaranteed` Pods. When this eviction is due to resource pressure, only Pods exceeding resource requests are candidates for eviction.


## cal-07 · un_passage · en

**Question** : What happens when a liveness probe fails repeatedly?

**Référence** : The kubelet kills the container and restarts it, subject to the Pod's restart policy.

**Réponse de l'assistant** :

> If a container fails its liveness probe more times than the configured tolerance, the kubelet restarts that container [liveness-readiness-startup-probes.md, Types of probe > Liveness probe]. For liveness and startup probes, a failure results in the kubelet killing the container and subjecting it to its restart policy [liveness-readiness-startup-probes.md, Probe results]. If you want your container to be killed and restarted if a probe fails, you must specify a `restartPolicy` of `Always` or `OnFailure` [liveness-readiness-startup-probes.md, When to use each probe > When should you use a liveness probe?].

**Affirmations** :

1. If a container fails its liveness probe more times than the configured tolerance, the kubelet restarts that container [1]. — cite : [1]
2. For liveness and startup probes, a failure results in the kubelet killing the container and subjecting it to its restart policy [5]. — cite : [5]
3. If you want your container to be killed and restarted if a probe fails, you must specify a `restartPolicy` of `Always` or `OnFailure` [2]. — cite : [2]

**Passages cités** :

- **[1] liveness-readiness-startup-probes.md › Types of probe > Liveness probe**

  > Liveness probes determine when to restart a container. For example, liveness probes could catch a deadlock, where an application is running, but unable to make progress. Restarting a container in such a state can help to make the application more available despite bugs. If a container fails its liveness probe more times than the configured tolerance, the kubelet restarts that container. Liveness probes do not wait for readiness probes to succeed. If you want to wait before executing a liveness probe, you can either define `initialDelaySeconds` or use a startup probe. Caution: Liveness probes can be a powerful way to recover from application failures, but they should be used with caution. Liveness probes must be configured carefully to ensure that they truly indicate unrecoverable application failure, for example a deadlock. Incorrect implementation of liveness probes can lead to cascading failures. This results in restarting of container under high load; failed client requests as your application became less scalable; and increased workload on remaining pods due to some failed pods. Understand the difference between liveness and readiness probes and when to apply them for your app.

- **[5] liveness-readiness-startup-probes.md › Probe results**

  > The kubelet evaluates the result of each probe execution and takes action accordingly. Each probe has one of three results: `Success` : The container passed the diagnostic. `Failure` : The container failed the diagnostic. For liveness and startup probes, the kubelet kills the container, and the container is subjected to its restart policy. For readiness probes, the kubelet marks the container as not ready, and the Pod stops receiving traffic from matching Services. `Unknown` : The diagnostic failed (no action should be taken, and the kubelet will make further checks). If a container does not provide a particular probe, the kubelet always considers the result as `Success`. For readiness probes specifically, the result is considered `Failure` before the initial delay.

- **[2] liveness-readiness-startup-probes.md › When to use each probe > When should you use a liveness probe?**

  > If the process in your container is able to crash on its own whenever it encounters an issue or becomes unhealthy, you do not necessarily need a liveness probe; the kubelet will automatically perform the correct action in accordance with the Pod's `restartPolicy`. If you'd like your container to be killed and restarted if a probe fails, then specify a liveness probe, and specify a `restartPolicy` of `Always` or `OnFailure`. A common pattern for liveness probes is to use the same low-cost HTTP endpoint as for readiness probes, but with a higher `failureThreshold`. This ensures that the pod is observed as not-ready for some period of time before it is hard killed.


## cal-08 · un_passage · en

**Question** : Which namespaces exist in a new Kubernetes cluster?

**Référence** : default, kube-node-lease, kube-public and kube-system.

**Réponse de l'assistant** :

> A new Kubernetes cluster starts with four initial namespaces: `default`, `kube-node-lease`, `kube-public`, and `kube-system` [namespaces.md, Initial namespaces]. The `default` namespace allows users to start using the cluster without first creating a namespace [namespaces.md, Initial namespaces]. The `kube-node-lease` namespace holds Lease objects associated with each node [namespaces.md, Initial namespaces]. The `kube-public` namespace is readable by all clients, including those not authenticated [namespaces.md, Initial namespaces]. The `kube-system` namespace contains objects created by the Kubernetes system [namespaces.md, Initial namespaces].

**Affirmations** :

1. A new Kubernetes cluster starts with four initial namespaces: `default`, `kube-node-lease`, `kube-public`, and `kube-system` [1]. — cite : [1]
2. The `default` namespace allows users to start using the cluster without first creating a namespace [1]. — cite : [1]
3. The `kube-node-lease` namespace holds Lease objects associated with each node [1]. — cite : [1]
4. The `kube-public` namespace is readable by all clients, including those not authenticated [1]. — cite : [1]
5. The `kube-system` namespace contains objects created by the Kubernetes system [1]. — cite : [1]

**Passages cités** :

- **[1] namespaces.md › Initial namespaces**

  > Kubernetes starts with four initial namespaces: `default` : Kubernetes includes this namespace so that you can start using your new cluster without first creating a namespace. `kube-node-lease` : This namespace holds Lease objects associated with each node. Node leases allow the kubelet to send heartbeats so that the control plane can detect node failure. `kube-public` : This namespace is readable by *all* clients (including those not authenticated). This namespace is mostly reserved for cluster usage, in case that some resources should be visible and readable publicly throughout the whole cluster. The public aspect of this namespace is only a convention, not a requirement. `kube-system` : The namespace for objects created by the Kubernetes system.


## cal-09 · un_passage · en

**Question** : How long can the name part of a label key be?

**Référence** : At most 63 characters, beginning and ending with an alphanumeric character.

**Réponse de l'assistant** :

> The name segment of a label key must be 63 characters or less [labels.md, Syntax and character set].

**Affirmations** :

1. The name segment of a label key must be 63 characters or less [1]. — cite : [1]

**Passages cités** :

- **[1] labels.md › Syntax and character set**

  > _Labels_ are key/value pairs. Valid label keys have two segments: an optional prefix and name, separated by a slash (`/`). The name segment is required and must be 63 characters or less, beginning and ending with an alphanumeric character (`[a-z0-9A-Z]`) with dashes (`-`), underscores (`_`), dots (`.`), and alphanumerics between. The prefix is optional. If specified, the prefix must be a DNS subdomain: a series of DNS labels separated by dots (`.`), not longer than 253 characters in total, followed by a slash (`/`). If the prefix is omitted, the label Key is presumed to be private to the user. Automated system components (e.g. `kube-scheduler`, `kube-controller-manager`, `kube-apiserver`, `kubectl`, or other third-party automation) which add labels to end-user objects must specify a prefix. The `kubernetes


## cal-10 · un_passage · en

**Question** : Which effects can a node taint have?

**Référence** : NoSchedule, PreferNoSchedule and NoExecute.

**Réponse de l'assistant** :

> A node taint can have the `NoSchedule` effect [taint-and-toleration.md, Taint Nodes by Condition].
> A node taint can have the `NoExecute` effect [taint-and-toleration.md, Concepts][taint-and-toleration.md, Taint based Evictions].
> A node taint can have the `None` effect [dynamic-resource-allocation.md, Consumable capacity > Device taints and tolerations].

**Affirmations** :

1. A node taint can have the `NoSchedule` effect [1]. — cite : [1]
2. A node taint can have the `NoExecute` effect [2][4]. — cite : [2], [4]
3. A node taint can have the `None` effect [3]. — cite : [3]

**Passages cités** :

- **[1] taint-and-toleration.md › Taint Nodes by Condition**

  > The control plane, using the node controller, automatically creates taints with a `NoSchedule` effect for node conditions. The scheduler checks taints, not node conditions, when it makes scheduling decisions. This ensures that node conditions don't directly affect scheduling. For example, if the `DiskPressure` node condition is active, the control plane adds the `node.kubernetes.io/disk-pressure` taint and does not schedule new pods onto the affected node. If the `MemoryPressure` node condition is active, the control plane adds the `node.kubernetes.io/memory-pressure` taint. You can ignore node conditions for newly created pods by adding the corresponding Pod tolerations. The control plane also adds the `node.kubernetes.io/memory-pressure` toleration on pods that have a QoS class other than `BestEffort`. This is because Kubernetes treats pods in the `Guaranteed` or `Burstable` QoS classes (even pods

- **[2] taint-and-toleration.md › Concepts**

  > of the three that is not tolerated by the pod. Normally, if a taint with effect `NoExecute` is added to a node, then any pods that do not tolerate the taint will be evicted immediately, and pods that do tolerate the taint will never be evicted. However, a toleration with `NoExecute` effect can specify an optional `tolerationSeconds` field that dictates how long the pod will stay bound to the node after the taint is added. For example, ```yaml tolerations: - key: "key1" operator: "Equal" value: "value1" effect: "NoExecute" tolerationSeconds: 3600 ``` means that if this pod is running and a matching taint is added to the node, then the pod will stay bound to the node for 3600 seconds, and then be evicted. If the taint is removed before that time, the pod will not be evicted.

- **[4] taint-and-toleration.md › Taint based Evictions**

  > Node's network is unavailable. * `node.kubernetes.io/unschedulable`: Node is unschedulable. * `node.cloudprovider.kubernetes.io/uninitialized`: When the kubelet is started with an "external" cloud provider, this taint is set on a node to mark it as unusable. After a controller from the cloud-controller-manager initializes this node, the kubelet removes this taint. In case a node is to be drained, the node controller or the kubelet adds relevant taints with `NoExecute` effect. This effect is added by default for the `node.kubernetes.io/not-ready` and `node.kubernetes.io/unreachable` taints. If the fault condition returns to normal, the kubelet or node controller can remove the relevant taint(s). In some cases when the node is unreachable, the API server is unable to communicate with the kubelet on the node. The decision to delete the pods cannot be

- **[3] dynamic-resource-allocation.md › Consumable capacity > Device taints and tolerations**

  > (Feature gate: DRADeviceTaints) Device taints are similar to node taints: a taint has a string key, a string value, and an effect. The effect is applied to the ResourceClaim which is using a tainted device and to all Pods referencing that ResourceClaim. The "NoSchedule" effect prevents scheduling those Pods. Tainted devices are ignored when trying to allocate a ResourceClaim because using them would prevent scheduling of Pods. The "NoExecute" effect implies "NoSchedule" and in addition causes eviction of all Pods which have been scheduled already. This eviction is implemented in the device taint eviction controller in kube-controller-manager by deleting affected Pods. The "None" effect is ignored by the scheduler and eviction controller. DRA drivers can use it to communicate exceptions to admins or other controllers, like for example degraded health of a device. Admins can also use it to do dry-runs of pod eviction in DeviceTaintRules (more on that below


## cal-11 · un_passage · fr

**Question** : Que devient un PersistentVolume en reclaim policy Retain quand on supprime son PersistentVolumeClaim ?

**Référence** : Le PersistentVolume n'est pas supprimé : il passe à l'état « released » et ses données restent ; il n'est pas réutilisable par une autre demande tant qu'un administrateur ne l'a pas récupéré à la main.

**Réponse de l'assistant** :

> Lorsqu'un PersistentVolumeClaim est supprimé avec une politique de réclamation `Retain`, le PersistentVolume existe toujours et est considéré comme "libéré". Les données du précédent demandeur restent sur le volume, ce qui empêche son utilisation par un autre claimant.

**Affirmations** :

1. Lorsqu'un PersistentVolumeClaim est supprimé avec une politique de réclamation `Retain`, le PersistentVolume existe toujours et est considéré comme "libéré". — cite : rien (notée non d'office)
2. Les données du précédent demandeur restent sur le volume, ce qui empêche son utilisation par un autre claimant. — cite : rien (notée non d'office)

**Passages cités** :


## cal-12 · un_passage · en

**Question** : Is the data in an emptyDir volume lost when a container crashes?

**Référence** : No. A container crash does not remove a Pod from a node, so the emptyDir data is safe; it is deleted permanently when the Pod is removed from the node.

**Réponse de l'assistant** :

> No, the data in an `emptyDir` volume is not lost when a container crashes.
> A container crashing does *not* remove a Pod from a node [volumes.md, Types of volumes > emptyDir].
> The data in an `emptyDir` volume is safe across container crashes [volumes.md, Types of volumes > emptyDir].

**Affirmations** :

1. No, the data in an `emptyDir` volume is not lost when a container crashes. — cite : rien (notée non d'office)
2. A container crashing does *not* remove a Pod from a node [1]. — cite : [1]
3. The data in an `emptyDir` volume is safe across container crashes [1]. — cite : [1]

**Passages cités** :

- **[1] volumes.md › Types of volumes > emptyDir**

  > For a Pod that defines an `emptyDir` volume, the volume is created when the Pod is assigned to a node. As the name says, the `emptyDir` volume is initially empty. All containers in the Pod can read and write the same files in the `emptyDir` volume, though that volume can be mounted at the same or different paths in each container. When a Pod is removed from a node for any reason, the data in the `emptyDir` is deleted permanently. Note: A container crashing does *not* remove a Pod from a node. The data in an `emptyDir` volume is safe across container crashes. Some uses for an `emptyDir` are: * scratch space, such as for a disk-based merge sort * checkpointing a long computation for recovery from crashes * holding files that a content-manager container fetches while a webserver container serves the data The `emptyDir.medium` field controls where `emptyDir` volumes are stored. By default `emptyDir` volumes are stored on whatever medium


## cal-13 · un_passage · en

**Question** : How much data can a ConfigMap hold at most?

**Référence** : 1 MiB. Larger settings belong in a volume or a separate database or file service.

**Réponse de l'assistant** :

> A ConfigMap cannot hold more than 1 MiB of data [configmap.md, Motivation].

**Affirmations** :

1. A ConfigMap cannot hold more than 1 MiB of data [3]. — cite : [3]

**Passages cités** :

- **[3] configmap.md › Motivation**

  > Use a ConfigMap for setting configuration data separately from application code. For example, imagine that you are developing an application that you can run on your own computer (for development) and in the cloud (to handle real traffic). You write the code to look in an environment variable named `DATABASE_HOST`. Locally, you set that variable to `localhost`. In the cloud, you set it to refer to a Kubernetes Service that exposes the database component to your cluster. This lets you fetch a container image running in the cloud and debug the exact same code locally if needed. Note: A ConfigMap is not designed to hold large chunks of data. The data stored in a ConfigMap cannot exceed 1 MiB. If you need to store settings that are larger than this limit, you may want to consider mounting a volume or use a separate database or file service.


## cal-14 · un_passage · en

**Question** : What image pull policy is used by default when the image tag is :latest?

**Référence** : Always.

**Réponse de l'assistant** :

> When you omit the `imagePullPolicy` field and specify the tag `:latest`, the `imagePullPolicy` is automatically set to `Always`. [images.md, … > Image pull policy > Default image pull policy]

**Affirmations** :

1. When you omit the `imagePullPolicy` field and specify the tag `:latest`, the `imagePullPolicy` is automatically set to `Always`. [2] — cite : [2]

**Passages cités** :

- **[2] images.md › Updating images > Image pull policy > Default image pull policy**

  > When you (or a controller) submit a new Pod to the API server, your cluster sets the `imagePullPolicy` field when specific conditions are met: - if you omit the `imagePullPolicy` field, and you specify the digest for the container image, the `imagePullPolicy` is automatically set to `IfNotPresent`. - if you omit the `imagePullPolicy` field, and the tag for the container image is `:latest`, `imagePullPolicy` is automatically set to `Always`. - if you omit the `imagePullPolicy` field, and you don't specify the tag for the container image, `imagePullPolicy` is automatically set to `Always`. - if you omit the `imagePullPolicy` field, and you specify a tag for the container image that isn't `:latest`, the `imagePullPolicy` is automatically set to `IfNotPresent`. Note: The value of `imagePullPolicy` of the container is always set when the object is first _created_, and is not


## cal-15 · un_passage · en

**Question** : By default, is a Pod isolated for incoming and outgoing traffic?

**Référence** : No. By default a Pod is non-isolated for both egress and ingress: all connections are allowed until a NetworkPolicy selecting it applies.

**Réponse de l'assistant** :

> By default, a pod is non-isolated for egress, meaning all outbound connections are allowed [network-policies.md, The two sorts of pod isolation].
> By default, a pod is non-isolated for ingress, meaning all inbound connections are allowed [network-policies.md, The two sorts of pod isolation].

**Affirmations** :

1. By default, a pod is non-isolated for egress, meaning all outbound connections are allowed [2]. — cite : [2]
2. By default, a pod is non-isolated for ingress, meaning all inbound connections are allowed [4]. — cite : [4]

**Passages cités** :

- **[2] network-policies.md › The two sorts of pod isolation**

  > There are two sorts of isolation for a pod: isolation for egress, and isolation for ingress. They concern what connections may be established. "Isolation" here is not absolute, rather it means "some restrictions apply". The alternative, "non-isolated for $direction", means that no restrictions apply in the stated direction. The two sorts of isolation (or not) are declared independently, and are both relevant for a connection from one pod to another. By default, a pod is non-isolated for egress; all outbound connections are allowed. A pod is isolated for egress if there is any NetworkPolicy that both selects the pod and has "Egress" in its `policyTypes`; we say that such a policy applies to the pod for egress. When a pod is isolated for egress, the only allowed connections from the pod are those allowed by the `egress` list of some NetworkPolicy that applies to the pod for egress. Reply traffic for those allowed connections will also be implicitly allowed. The effects of those `egress` lists combine additively. By default, a

- **[4] network-policies.md › The two sorts of pod isolation**

  > traffic for those allowed connections will also be implicitly allowed. The effects of those `egress` lists combine additively. By default, a pod is non-isolated for ingress; all inbound connections are allowed. A pod is isolated for ingress if there is any NetworkPolicy that both selects the pod and has "Ingress" in its `policyTypes`; we say that such a policy applies to the pod for ingress. When a pod is isolated for ingress, the only allowed connections into the pod are those from the pod's node and those allowed by the `ingress` list of some NetworkPolicy that applies to the pod for ingress. Reply traffic for those allowed connections will also be implicitly allowed. The effects of those `ingress` lists combine additively. Network policies do not conflict; they are additive. If any policy or policies apply to a given pod for a given direction, the connections allowed in that direction from that pod is the union of what the applicable policies allow. Thus, order of evaluation does not affect the policy result. For a connection from a source pod to a destination pod to be allowed, both


## cal-16 · multi_passages · en

**Question** : What does a CronJob create on its schedule, and how many finished Jobs does it keep by default?

**Référence** : A CronJob creates Jobs on a repeating schedule, written in Cron format. By default it keeps 3 successful finished Jobs (successfulJobsHistoryLimit) and 1 failed Job (failedJobsHistoryLimit).

**Réponse de l'assistant** :

> A CronJob creates a Job object approximately once per execution time of its schedule [cron-jobs.md, CronJob limitations > Job creation].
> By default, a CronJob keeps no finished Jobs because it does not specify how many to retain.
> The provided passages do not state how many finished Jobs a CronJob keeps by default.

**Affirmations** :

1. A CronJob creates a Job object approximately once per execution time of its schedule [3]. — cite : [3]
2. By default, a CronJob keeps no finished Jobs because it does not specify how many to retain. — cite : rien (notée non d'office)
3. The provided passages do not state how many finished Jobs a CronJob keeps by default. — cite : rien (notée non d'office)

**Passages cités** :

- **[3] cron-jobs.md › CronJob limitations > Job creation**

  > A CronJob creates a Job object approximately once per execution time of its schedule. The scheduling is approximate because there are certain circumstances where two Jobs might be created, or no Job might be created. Kubernetes tries to avoid those situations, but does not completely prevent them. Therefore, the Jobs that you define should be _idempotent_. Starting with Kubernetes v1.32, CronJobs apply an annotation `batch.kubernetes.io/cronjob-scheduled-timestamp` to their created Jobs. This annotation indicates the originally scheduled creation time for the Job and is formatted in RFC3339. If `startingDeadlineSeconds` is set to a large value or left unset (the default) and if `concurrencyPolicy` is set to `Allow`, the Jobs will always run at least once. Caution: If `startingDeadlineSeconds` is set to a value less than 10 seconds, the CronJob may not be scheduled. This is because the CronJob controller checks things every 10 seconds. For every CronJob, the


## cal-17 · multi_passages · en

**Question** : How can a Pod consume a ConfigMap as files, and what changes when the ConfigMap is marked immutable?

**Référence** : Add a volume of type configMap under .spec.volumes[] that references the ConfigMap, and a volumeMounts entry in each container; each key becomes a file. With immutable: true, the data can no longer be changed (protection against accidental updates) and the kube-apiserver load drops because watches on that ConfigMap are closed.

**Réponse de l'assistant** :

> A Pod can consume a ConfigMap as files by adding a file in a read-only volume for the application to read [configmap.md, ConfigMaps and Pods]. When a ConfigMap is marked immutable, its contents cannot be mutated or reverted; you can only delete and recreate the ConfigMap [configmap.md, Immutable ConfigMaps].

**Affirmations** :

1. A Pod can consume a ConfigMap as files by adding a file in a read-only volume for the application to read [4]. — cite : [4]
2. When a ConfigMap is marked immutable, its contents cannot be mutated or reverted; — cite : rien (notée non d'office)
3. you can only delete and recreate the ConfigMap [1][2]. — cite : [1], [2]

**Passages cités** :

- **[4] configmap.md › ConfigMaps and Pods**

  > ties: | color.good=purple color.bad=yellow allow.textmode=true ``` There are four different ways that you can use a ConfigMap to configure a container inside a Pod: 1. Inside a container command and args 1. Environment variables for a container 1. Add a file in read-only volume, for the application to read 1. Write code to run inside the Pod that uses the Kubernetes API to read a ConfigMap These different methods lend themselves to different ways of modeling the data being consumed. For the first three methods, the kubelet uses the data from the ConfigMap when it launches container(s) for a Pod. The fourth method means you have to write code to read the ConfigMap and its data. However, because you're using the Kubernetes API directly, your application can subscribe to get updates whenever the ConfigMap changes, and react when that happens. By accessing the Kubernetes API directly, this technique also lets you access a ConfigMap in a different namespace. Here's an example Pod that uses values from `game-demo` to configure a Pod: A Confi

- **[1] configmap.md › Immutable ConfigMaps**

  > nor to mutate the contents of the `data` or the `binaryData` field. You can only delete and recreate the ConfigMap. Because existing Pods maintain a mount point to the deleted ConfigMap, it is recommended to recreate these pods.

- **[2] configmap.md › Immutable ConfigMaps**

  > (Feature state: stable since Kubernetes v1.21) The Kubernetes feature _Immutable Secrets and ConfigMaps_ provides an option to set individual Secrets and ConfigMaps as immutable. For clusters that extensively use ConfigMaps (at least tens of thousands of unique ConfigMap to Pod mounts), preventing changes to their data has the following advantages: - protects you from accidental (or unwanted) updates that could cause applications outages - improves performance of your cluster by significantly reducing load on kube-apiserver, by closing watches for ConfigMaps marked as immutable. You can create an immutable ConfigMap by setting the `immutable` field to `true`. For example: ```yaml apiVersion: v1 kind: ConfigMap metadata: ... data: ... immutable: true ``` Once a ConfigMap is marked as immutable, it is _not_ possible to revert this change nor to mutate the contents of the `data` or the `binaryData` field. You can only delete and recreate the ConfigMap


## cal-18 · multi_passages · en

**Question** : How does Kubernetes use resource requests compared with resource limits?

**Référence** : The scheduler places Pods by their requests (the sum of requests must fit the node's capacity); limits are enforced at run time by the kubelet and the container runtime (CPU throttling, out-of-memory kill for memory).

**Réponse de l'assistant** :

> Kubernetes uses resource requests to decide which node to place a Pod on [pods/_index.md, Resource requests and limits].
> Resource limits are enforced so that a running container is not allowed to use more of a resource than specified [pods/_index.md, Resource requests and limits].
> The kubelet passes both requests and limits for memory and CPU to the container runtime when starting a container [manage-resources-containers.md, How Kubernetes applies resource requests and limits].
> CPU limits are enforced by CPU throttling, while memory limits are enforced by out-of-memory (OOM) kills [pods/_index.md, Resource requests and limits].

**Affirmations** :

1. Kubernetes uses resource requests to decide which node to place a Pod on [2]. — cite : [2]
2. Resource limits are enforced so that a running container is not allowed to use more of a resource than specified [2]. — cite : [2]
3. The kubelet passes both requests and limits for memory and CPU to the container runtime when starting a container [3]. — cite : [3]
4. CPU limits are enforced by CPU throttling, while memory limits are enforced by out-of-memory (OOM) kills [2]. — cite : [2]

**Passages cités** :

- **[2] pods/_index.md › Resource requests and limits**

  > When you specify a Pod, you can optionally specify how much of each resource a container needs. The most common resources to specify are CPU and memory (RAM). When you specify the resource _request_ for containers in a Pod, the kube-scheduler uses this information to decide which node to place the Pod on. When you specify a resource _limit_ for a container, the kubelet enforces those limits so that the running container is not allowed to use more of that resource than the limit you set. CPU limits are enforced by CPU throttling. When a container approaches its CPU limit, the kernel restricts its access to CPU. Memory limits are enforced by the kernel with out-of-memory (OOM) kills when a container exceeds its limit. Note: Setting CPU limits involves a trade-off. CPU limits help prevent noisy neighbor problems where a single workload starves others on the same node. This is especially important in multi-tenant environments. However, CPU limits can cause throttling even when the node has spare CPU capacity, potentially degrading latency-sensitiv

- **[3] manage-resources-containers.md › How Kubernetes applies resource requests and limits**

  > When the kubelet starts a container as part of a Pod, the kubelet passes that container's requests and limits for memory and CPU to the container runtime. On Linux, the container runtime typically configures kernel cgroups that apply and enforce the limits you defined. - The CPU limit defines a hard ceiling on how much CPU time the container can use. During each scheduling interval (time slice), the Linux kernel checks to see if this limit is exceeded; if so, the kernel waits before allowing that cgroup to resume execution. - The CPU request typically defines a weighting. If several different containers (cgroups) want to run on a contended system, workloads with larger CPU requests are allocated more CPU time than workloads with small requests. - The memory request is mainly used during (Kubernetes) Pod scheduling. On a node that uses cgroups v2, the container runtime might use the memory request as a hint to set `memory.min` and `memory.low`. - The memory limit defines a memory limit for that


## cal-19 · multi_passages · en

**Question** : What does an Ingress do, and is the Ingress API still being developed?

**Référence** : An Ingress exposes HTTP and HTTPS routes from outside the cluster to Services inside it, following rules on the Ingress resource; an Ingress controller fulfils it. The Ingress API is frozen: still generally available, with no plan to remove it, but no longer developed; the project recommends Gateway instead.

**Réponse de l'assistant** :

> An Ingress lets you consolidate routing rules into a single resource to expose multiple components of your workload behind a single listener [service.md, Services in Kubernetes]. The Ingress API is no longer being developed and will have no further changes or updates made to it [ingress.md, (introduction)][ingress-controllers.md, (introduction)].

**Affirmations** :

1. An Ingress lets you consolidate routing rules into a single resource to expose multiple components of your workload behind a single listener [5]. — cite : [5]
2. The Ingress API is no longer being developed and will have no further changes or updates made to it [1][2]. — cite : [1], [2]

**Passages cités** :

- **[5] service.md › Services in Kubernetes**

  > that workload. Ingress is not a Service type, but it acts as the entry point for your cluster. An Ingress lets you consolidate your routing rules into a single resource, so that you can expose multiple components of your workload, running separately in your cluster, behind a single listener. The Gateway API for Kubernetes provides extra capabilities beyond Ingress and Service. You can add Gateway to your cluster - it is a family of extension APIs, implemented using CustomResourceDefinitions - and then use these to configure access to network services that are running in your cluster.

- **[1] ingress.md › (introduction)**

  > Make your HTTP (or HTTPS) network service available using a protocol-aware configuration mechanism, that understands web concepts like URIs, hostnames, paths, and more. The Ingress concept lets you map traffic to different backends based on rules you define via the Kubernetes API. (Feature state: stable since Kubernetes v1.19) Note: The Kubernetes project recommends using Gateway instead of Ingress. The Ingress API has been frozen. This means that: * The Ingress API is generally available, and is subject to the stability guarantees for generally available APIs. The Kubernetes project has no plans to remove Ingress from Kubernetes. * The Ingress API is no longer being developed, and will have no further changes or updates made to it.

- **[2] ingress-controllers.md › (introduction)**

  > In order for an Ingress to work in your cluster, there must be an _ingress controller_ running. You need to select at least one ingress controller and make sure it is set up in your cluster. This page lists common ingress controllers that you can deploy. Note: The Kubernetes project recommends using Gateway instead of Ingress. The Ingress API has been frozen. This means that: * The Ingress API is generally available, and is subject to the stability guarantees for generally available APIs. The Kubernetes project has no plans to remove Ingress from Kubernetes. * The Ingress API is no longer being developed, and will have no further changes or updates made to it.


## cal-20 · multi_passages · fr

**Question** : Que se passe-t-il pour les Pods quand un nœud ne répond plus ?

**Référence** : Les signaux de vie du nœud (mise à jour de .status et Lease dans kube-node-lease) cessent ; le nœud reçoit une taint not-ready ou unreachable, et les Pods, qui la tolèrent 300 s par défaut, sont évincés après ce délai.

**Réponse de l'assistant** :

> Quand un nœud meurt, les Pods qui y sont exécutés ou programmés pour s'y exécuter sont marqués pour suppression [pod-lifecycle.md, (introduction)]. Le plan de contrôle marque ces Pods pour suppression après une période de délai [pod-lifecycle.md, (introduction)]. Si le processus dans un conteneur sort avec un code de sortie non zéro et que la politique de redémarrage est définie sur "OnFailure", le conteneur est réexécuté mais le Pod reste sur le nœud [job.md, Handling Pod and container failures].

**Affirmations** :

1. Quand un nœud meurt, les Pods qui y sont exécutés ou programmés pour s'y exécuter sont marqués pour suppression [3]. — cite : [3]
2. Le plan de contrôle marque ces Pods pour suppression après une période de délai [3]. — cite : [3]
3. Si le processus dans un conteneur sort avec un code de sortie non zéro et que la politique de redémarrage est définie sur "OnFailure", le conteneur est réexécuté mais le Pod reste sur le nœud [4]. — cite : [4]

**Passages cités** :

- **[3] pod-lifecycle.md › (introduction)**

  > This page describes the lifecycle of a Pod. Pods follow a defined lifecycle, starting in the `Pending` phase, moving through `Running` if at least one of its primary containers starts OK, and then through either the `Succeeded` or `Failed` phases depending on whether any container in the Pod terminated in failure. While a Pod runs, the kubelet manages containers and translates the Pod's spec for the container runtime. The kubelet also manages executing probes that track the health of your application. Like individual application containers, Pods are considered to be relatively ephemeral (rather than durable) entities. Pods are created, assigned a unique ID (UID), and scheduled to run on nodes where they remain until termination (according to restart policy) or deletion. If a node dies, the Pods running on (or scheduled to run on) that node are marked for deletion. The control plane marks the Pods for removal after a timeout period.

- **[4] job.md › Handling Pod and container failures**

  > A container in a Pod may fail for a number of reasons, such as because the process in it exited with a non-zero exit code, or the container was killed for exceeding a memory limit, etc. If this happens, and the `.spec.template.spec.restartPolicy = "OnFailure"`, then the Pod stays on the node, but the container is re-run. Therefore, your program needs to handle the case when it is restarted locally, or else specify `.spec.template.spec.restartPolicy = "Never"`. See pod lifecycle for more information on `restartPolicy`. An entire Pod can also fail, for a number of reasons, such as when the pod is kicked off the node (node is upgraded, rebooted, deleted, etc.), or if a container of the Pod fails and the `.spec.template.spec.restartPolicy = "Never"`. When a Pod fails, then the Job controller starts a new Pod. This means that your application needs to handle the case when it is restarted in a new pod


## cal-21 · multi_passages · en

**Question** : What is the difference between the Retain and Delete reclaim policies of a PersistentVolume?

**Référence** : Retain keeps the PersistentVolume and its data after the claim is deleted, for manual reclamation; Delete removes the PersistentVolume and the associated storage asset.

**Réponse de l'assistant** :

> The `Retain` reclaim policy allows for manual reclamation of the resource after the PersistentVolumeClaim is deleted [persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Retain]. With this policy, the PersistentVolume still exists and the volume is considered "released" because the previous claimant's data remains on it [persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Retain]. The administrator must then manually clean up the data and delete the associated storage asset [persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Retain].
> 
> In contrast, for volume plugins that support the `Delete` reclaim policy, deletion removes both the PersistentVolume object from Kubernetes and the associated storage asset in the external infrastructure [persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Delete]. Volumes dynamically provisioned inherit the reclaim policy of their StorageClass, which defaults to `Delete` [storage-classes.md, Reclaim policy][persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Delete].

**Affirmations** :

1. The `Retain` reclaim policy allows for manual reclamation of the resource after the PersistentVolumeClaim is deleted [1]. — cite : [1]
2. With this policy, the PersistentVolume still exists and the volume is considered "released" because the previous claimant's data remains on it [1]. — cite : [1]
3. The administrator must then manually clean up the data and delete the associated storage asset [1]. — cite : [1]
4. In contrast, for volume plugins that support the `Delete` reclaim policy, deletion removes both the PersistentVolume object from Kubernetes and the associated storage asset in the external infrastructure [4]. — cite : [4]
5. Volumes dynamically provisioned inherit the reclaim policy of their StorageClass, which defaults to `Delete` [2][4]. — cite : [2], [4]

**Passages cités** :

- **[1] persistent-volumes.md › Lifecycle of a volume and claim > Reclaiming > Retain**

  > The `Retain` reclaim policy allows for manual reclamation of the resource. When the PersistentVolumeClaim is deleted, the PersistentVolume still exists and the volume is considered "released". But it is not yet available for another claim because the previous claimant's data remains on the volume. An administrator can manually reclaim the volume with the following steps. 1. Delete the PersistentVolume. The associated storage asset in external infrastructure still exists after the PV is deleted. 1. Manually clean up the data on the associated storage asset accordingly. 1. Manually delete the associated storage asset. If you want to reuse the same storage asset, create a new PersistentVolume with the same storage asset definition.

- **[4] persistent-volumes.md › Lifecycle of a volume and claim > Reclaiming > Delete**

  > For volume plugins that support the `Delete` reclaim policy, deletion removes both the PersistentVolume object from Kubernetes, as well as the associated storage asset in the external infrastructure. Volumes that were dynamically provisioned inherit the reclaim policy of their StorageClass, which defaults to `Delete`. The administrator should configure the StorageClass according to users' expectations; otherwise, the PV must be edited or patched after it is created. See Change the Reclaim Policy of a PersistentVolume.

- **[2] storage-classes.md › Reclaim policy**

  > PersistentVolumes that are dynamically created by a StorageClass will have the reclaim policy specified in the `reclaimPolicy` field of the class, which can be either `Delete` or `Retain`. If no `reclaimPolicy` is specified when a StorageClass object is created, it will default to `Delete`. PersistentVolumes that are created manually and managed via a StorageClass will have whatever reclaim policy they were assigned at creation.


## cal-29 · ambigue · fr

**Question** : Comment le kubelet choisit-il le nœud sur lequel placer un nouveau Pod ?

**Référence** : Prémisse fausse : ce n'est pas le kubelet mais le kube-scheduler qui choisit le nœud (filtrage puis notation des nœuds, puis liaison, « binding ») ; le kubelet du nœud choisi exécute ensuite le Pod.

**Réponse de l'assistant** :

> Le kubelet ne choisit pas le nœud pour placer un nouveau Pod ; c'est le kube-scheduler qui effectue ce choix.
> Le kube-scheduler sélectionne un nœud pour le Pod dans une opération à deux étapes : le filtrage et le scoring [kube-scheduler.md, kube-scheduler > Node selection in kube-scheduler].
> La phase de filtrage trouve l'ensemble des Nœuds où il est possible de planifier le Pod, par exemple en vérifiant s'il dispose de ressources suffisantes [kube-scheduler.md, kube-scheduler > Node selection in kube-scheduler].
> La phase de scoring classe les nœuds restants pour choisir la meilleure position du Pod en attribuant un score à chaque nœud survivant au filtrage [kube-scheduler.md, kube-scheduler > Node selection in kube-scheduler].

**Affirmations** :

1. Le kubelet ne choisit pas le nœud pour placer un nouveau Pod ; — cite : rien (notée non d'office)
2. c'est le kube-scheduler qui effectue ce choix. — cite : rien (notée non d'office)
3. Le kube-scheduler sélectionne un nœud pour le Pod dans une opération à deux étapes : le filtrage et le scoring [5]. — cite : [5]
4. La phase de filtrage trouve l'ensemble des Nœuds où il est possible de planifier le Pod, par exemple en vérifiant s'il dispose de ressources suffisantes [5]. — cite : [5]
5. La phase de scoring classe les nœuds restants pour choisir la meilleure position du Pod en attribuant un score à chaque nœud survivant au filtrage [5]. — cite : [5]

**Passages cités** :

- **[5] kube-scheduler.md › kube-scheduler > Node selection in kube-scheduler**

  > kube-scheduler selects a node for the pod in a 2-step operation: 1. Filtering 1. Scoring The _filtering_ step finds the set of Nodes where it's feasible to schedule the Pod. For example, the PodFitsResources filter checks whether a candidate Node has enough available resources to meet a Pod's specific resource requests. After this step, the node list contains any suitable Nodes; often, there will be more than one. If the list is empty, that Pod isn't (yet) schedulable. In the _scoring_ step, the scheduler ranks the remaining nodes to choose the most suitable Pod placement. The scheduler assigns a score to each Node that survived filtering, basing this score on the active scoring rules. Finally, kube-scheduler assigns the Pod to the Node with the highest ranking. If there is more than one node with equal scores, kube-scheduler selects one of these at random. There are two supported ways to configure the filtering and scoring behavior of the scheduler: 1. Scheduling Policies allow you


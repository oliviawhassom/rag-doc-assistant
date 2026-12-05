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

> The `Forbid` concurrency policy prevents concurrent runs of Jobs created by the same CronJob [cron-jobs.md, Writing a CronJob spec > Concurrency policy]. If a new Job run is scheduled while a previous one is still running, the CronJob skips the new run [cron-jobs.md, Writing a CronJob spec > Concurrency policy]. However, if the previous Job finishes before the new schedule time, a new run may still occur based on `startingDeadlineSeconds` [cron-jobs.md, Writing a CronJob spec > Concurrency policy][cron-jobs.md, CronJob limitations > Job creation].

**Affirmations** :

1. The `Forbid` concurrency policy prevents concurrent runs of Jobs created by the same CronJob [1]. — cite : [1]
2. If a new Job run is scheduled while a previous one is still running, the CronJob skips the new run [1]. — cite : [1]
3. However, if the previous Job finishes before the new schedule time, a new run may still occur based on `startingDeadlineSeconds` [1][3]. — cite : [1], [3]

**Passages cités** :

- **[1] cron-jobs.md › Writing a CronJob spec > Concurrency policy**

  > The `.spec.concurrencyPolicy` field is also optional. It specifies how to treat concurrent executions of a Job that is created by this CronJob. The spec may specify only one of the following concurrency policies: * `Allow` (default): The CronJob allows concurrently running Jobs * `Forbid`: The CronJob does not allow concurrent runs; if it is time for a new Job run and the previous Job run hasn't finished yet, the CronJob skips the new Job run. Also note that when the previous Job run finishes, `.spec.startingDeadlineSeconds` is still taken into account and may result in a new Job run. * `Replace`: If it is time for a new Job run and the previous Job run hasn't finished yet, the CronJob replaces the currently running Job run with a new Job run Note that concurrency policy only applies to the Jobs created by the same CronJob. If there are multiple CronJobs, their respective Jobs are always allowed to run concurrently.

- **[3] cron-jobs.md › CronJob limitations > Job creation**

  > the CronJob may not be scheduled. This is because the CronJob controller checks things every 10 seconds. For every CronJob, the CronJob controller checks how many schedules it missed in the duration from its last scheduled time until now. If there are more than 100 missed schedules, then it does not start the Job and logs the error. ``` too many missed start times. Set or decrease .spec.startingDeadlineSeconds or check clock skew ``` This behavior is applicable for catch-up scheduling and does not mean the CronJob will stop running. For example, when using `concurrencyPolicy: Forbid`, long-running Jobs may cause scheduled times to be skipped, but a new Job can be created once the previous Job completes. It is important to note that if the `startingDeadlineSeconds` field is set (not `nil`), the controller counts how many missed Jobs occurred from the value of `startingDeadlineSeconds` until now rather than from the last scheduled time until now. For example, if `startingDeadlineSecon


## cal-02 · un_passage · en

**Question** : What is the default value of backoffLimit for a Job?

**Référence** : 6. After 6 retries the Job is marked as failed.

**Réponse de l'assistant** :

> The default value of `backoffLimit` for a Job is 6 [job.md, Handling Pod and container failures > Pod backoff failure policy]. This limit specifies the number of retries before the Job is considered failed [job.md, Handling Pod and container failures > Pod backoff failure policy]. If `.spec.backoffLimitPerIndex` is specified instead, then `.spec.backoffLimit` defaults to 2147483647 [job.md, Handling Pod and container failures > Pod backoff failure policy].

**Affirmations** :

1. The default value of `backoffLimit` for a Job is 6 [4]. — cite : [4]
2. This limit specifies the number of retries before the Job is considered failed [4]. — cite : [4]
3. If `.spec.backoffLimitPerIndex` is specified instead, then `.spec.backoffLimit` defaults to 2147483647 [4]. — cite : [4]

**Passages cités** :

- **[4] job.md › Handling Pod and container failures > Pod backoff failure policy**

  > There are situations where you want to fail a Job after some amount of retries due to a logical error in configuration etc. To do so, set `.spec.backoffLimit` to specify the number of retries before considering a Job as failed. The `.spec.backoffLimit` is set by default to 6, unless the backoff limit per index (only Indexed Job) is specified. When `.spec.backoffLimitPerIndex` is specified, then `.spec.backoffLimit` defaults to 2147483647 (MaxInt32). Failed Pods associated with the Job are recreated by the Job controller with an exponential back-off delay (10s, 20s, 40s ...) capped at six minutes. The number of retries is calculated in two ways: - The number of Pods with `.status.phase = "Failed"`. - When using `restartPolicy = "OnFailure"`, the number of retries in all the containers of Pods with `.status.phase` equal to `Pending` or `Running`. If either of the calcula


## cal-03 · un_passage · fr

**Question** : Comment faire supprimer automatiquement un Job terminé au bout d'un certain temps ?

**Référence** : Renseigner le champ .spec.ttlSecondsAfterFinished du Job : une fois le Job terminé (réussi ou en échec) et ce délai écoulé, le contrôleur TTL le supprime avec ses Pods.

**Réponse de l'assistant** :

> Pour supprimer automatiquement un Job terminé après un délai, vous devez spécifier le champ `.spec.ttlSecondsAfterFinished` dans le manifeste du Job [ttlafterfinished.md, Cleanup for finished Jobs]. Le contrôleur TTL-after-finished supprime alors le Job et ses objets dépendants une fois que le délai est expiré [ttlafterfinished.md, Cleanup for finished Jobs]. Vous pouvez également utiliser un webhook d'admission mutant pour définir ce champ dynamiquement au moment de la création ou après la fin du Job [ttlafterfinished.md, Cleanup for finished Jobs]. Si vous préférez, vous pouvez écrire votre propre contrôleur pour gérer les délais de suppression selon des sélecteurs spécifiques [ttlafterfinished.md, Cleanup for finished Jobs].

**Affirmations** :

1. Pour supprimer automatiquement un Job terminé après un délai, vous devez spécifier le champ `.spec.ttlSecondsAfterFinished` dans le manifeste du Job [1]. — cite : [1]
2. Le contrôleur TTL-after-finished supprime alors le Job et ses objets dépendants une fois que le délai est expiré [2]. — cite : [2]
3. Vous pouvez également utiliser un webhook d'admission mutant pour définir ce champ dynamiquement au moment de la création ou après la fin du Job [1]. — cite : [1]
4. Si vous préférez, vous pouvez écrire votre propre contrôleur pour gérer les délais de suppression selon des sélecteurs spécifiques [1]. — cite : [1]

**Passages cités** :

- **[1] ttlafterfinished.md › Cleanup for finished Jobs**

  > . Here are some examples for setting the `.spec.ttlSecondsAfterFinished` field of a Job: * Specify this field in the Job manifest, so that a Job can be cleaned up automatically some time after it finishes. * Manually set this field of existing, already finished Jobs, so that they become eligible for cleanup. * Use a mutating admission webhook to set this field dynamically at Job creation time. Cluster administrators can use this to enforce a TTL policy for finished jobs. * Use a mutating admission webhook to set this field dynamically after the Job has finished, and choose different TTL values based on job status, labels. For this case, the webhook needs to detect changes to the `.status` of the Job and only set a TTL when the Job is being marked as completed. * Write your own controller to manage the cleanup TTL for Jobs that match a particular selector.

- **[2] ttlafterfinished.md › Cleanup for finished Jobs**

  > The TTL-after-finished controller is only supported for Jobs. You can use this mechanism to clean up finished Jobs (either `Complete` or `Failed`) automatically by specifying the `.spec.ttlSecondsAfterFinished` field of a Job, as in this example. The TTL-after-finished controller assumes that a Job is eligible to be cleaned up TTL seconds after the Job has finished. The timer starts once the status condition of the Job changes to show that the Job is either `Complete` or `Failed`; once the TTL has expired, that Job becomes eligible for cascading removal. When the TTL-after-finished controller cleans up a job, it will delete it cascadingly, that is to say it will delete its dependent objects together with it. Kubernetes honors object lifecycle guarantees on the Job, such as waiting for finalizers. You can set the TTL seconds at any time. Here are some examples for setting the `.spec.ttlSecondsAfterFinished` field of a Job: * Specify


## cal-04 · un_passage · en

**Question** : What is the default maxSurge of a Deployment rolling update?

**Référence** : 25 %.

**Réponse de l'assistant** :

> The default value for `.spec.strategy.rollingUpdate.maxSurge` is 25% [deployment.md, … > Rolling Update Deployment > Max Surge]. This percentage is calculated from the desired number of Pods by rounding up [deployment.md, … > Rolling Update Deployment > Max Surge]. The absolute number derived from this percentage cannot be 0 if `maxUnavailable` is set to 0 [deployment.md, … > Rolling Update Deployment > Max Surge].

**Affirmations** :

1. The default value for `.spec.strategy.rollingUpdate.maxSurge` is 25% [1]. — cite : [1]
2. This percentage is calculated from the desired number of Pods by rounding up [1]. — cite : [1]
3. The absolute number derived from this percentage cannot be 0 if `maxUnavailable` is set to 0 [1]. — cite : [1]

**Passages cités** :

- **[1] deployment.md › Writing a Deployment Spec > Strategy > Rolling Update Deployment > Max Surge**

  > `.spec.strategy.rollingUpdate.maxSurge` is an optional field that specifies the maximum number of Pods that can be created over the desired number of Pods. The value can be an absolute number (for example, 5) or a percentage of desired Pods (for example, 10%). The value cannot be 0 if `maxUnavailable` is 0. The absolute number is calculated from the percentage by rounding up. The default value is 25%. For example, when this value is set to 30%, the new ReplicaSet can be scaled up immediately when the rolling update starts, such that the total number of old and new Pods does not exceed 130% of desired Pods. Once old Pods have been killed, the new ReplicaSet can be scaled up further, ensuring that the total number of Pods running at any time during the update is at most 130% of desired Pods. Here are some Rolling Update Deployment examples that use the `maxUnavailable` and `maxSurge`: Max Unavailable: ```yaml apiVersion: apps/v1 kind: Deploy


## cal-05 · un_passage · en

**Question** : What conditions must a Pod meet to be in the Guaranteed QoS class?

**Référence** : Every container must have a memory limit and a memory request, with the limit equal to the request, and a CPU limit and a CPU request, with the limit equal to the request.

**Réponse de l'assistant** :

> To be classified as `Guaranteed`, every Container in the Pod must have both a memory limit and a memory request greater than zero [pod-qos.md, Quality of Service classes > Guaranteed > Criteria]. Additionally, for every Container, the memory limit must equal the memory request [pod-qos.md, Quality of Service classes > Guaranteed > Criteria]. Every Container must also have both a CPU limit and a CPU request greater than zero [pod-qos.md, Quality of Service classes > Guaranteed > Criteria], with the CPU limit equaling the CPU request [pod-qos.md, Quality of Service classes > Guaranteed > Criteria]. If the Pod uses Pod-level resources instead, it must have matching Pod-level memory limits and requests, as well as matching Pod-level CPU limits and requests [pod-qos.md, Quality of Service classes > Guaranteed > Criteria].

**Affirmations** :

1. To be classified as `Guaranteed`, every Container in the Pod must have both a memory limit and a memory request greater than zero [1]. — cite : [1]
2. Additionally, for every Container, the memory limit must equal the memory request [1]. — cite : [1]
3. Every Container must also have both a CPU limit and a CPU request greater than zero [1], with the CPU limit equaling the CPU request [1]. — cite : [1]
4. If the Pod uses Pod-level resources instead, it must have matching Pod-level memory limits and requests, as well as matching Pod-level CPU limits and requests [1]. — cite : [1]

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

> When a container fails its liveness probe more times than the configured tolerance, the kubelet restarts that container [liveness-readiness-startup-probes.md, Types of probe > Liveness probe]. If you specify a liveness probe along with a `restartPolicy` of `Always` or `OnFailure`, the container will be killed and restarted if the probe fails [liveness-readiness-startup-probes.md, When to use each probe > When should you use a liveness probe?]. For liveness and startup probes specifically, a failure results in the container being killed and subjected to its restart policy [liveness-readiness-startup-probes.md, Probe results].

**Affirmations** :

1. When a container fails its liveness probe more times than the configured tolerance, the kubelet restarts that container [1]. — cite : [1]
2. If you specify a liveness probe along with a `restartPolicy` of `Always` or `OnFailure`, the container will be killed and restarted if the probe fails [2]. — cite : [2]
3. For liveness and startup probes specifically, a failure results in the container being killed and subjected to its restart policy [5]. — cite : [5]

**Passages cités** :

- **[1] liveness-readiness-startup-probes.md › Types of probe > Liveness probe**

  > Liveness probes determine when to restart a container. For example, liveness probes could catch a deadlock, where an application is running, but unable to make progress. Restarting a container in such a state can help to make the application more available despite bugs. If a container fails its liveness probe more times than the configured tolerance, the kubelet restarts that container. Liveness probes do not wait for readiness probes to succeed. If you want to wait before executing a liveness probe, you can either define `initialDelaySeconds` or use a startup probe. Caution: Liveness probes can be a powerful way to recover from application failures, but they should be used with caution. Liveness probes must be configured carefully to ensure that they truly indicate unrecoverable application failure, for example a deadlock. Incorrect implementation of liveness probes can lead to cascading failures. This results in restarting of container under high load; failed client requests as your application became less scalable; and increased workload on remaining pods due to some failed pods. Understand the difference between liveness and readiness probes and when to apply them for your app.

- **[2] liveness-readiness-startup-probes.md › When to use each probe > When should you use a liveness probe?**

  > If the process in your container is able to crash on its own whenever it encounters an issue or becomes unhealthy, you do not necessarily need a liveness probe; the kubelet will automatically perform the correct action in accordance with the Pod's `restartPolicy`. If you'd like your container to be killed and restarted if a probe fails, then specify a liveness probe, and specify a `restartPolicy` of `Always` or `OnFailure`. A common pattern for liveness probes is to use the same low-cost HTTP endpoint as for readiness probes, but with a higher `failureThreshold`. This ensures that the pod is observed as not-ready for some period of time before it is hard killed.

- **[5] liveness-readiness-startup-probes.md › Probe results**

  > The kubelet evaluates the result of each probe execution and takes action accordingly. Each probe has one of three results: `Success` : The container passed the diagnostic. `Failure` : The container failed the diagnostic. For liveness and startup probes, the kubelet kills the container, and the container is subjected to its restart policy. For readiness probes, the kubelet marks the container as not ready, and the Pod stops receiving traffic from matching Services. `Unknown` : The diagnostic failed (no action should be taken, and the kubelet will make further checks). If a container does not provide a particular probe, the kubelet always considers the result as `Success`. For readiness probes specifically, the result is considered `Failure` before the initial delay.


## cal-08 · un_passage · en

**Question** : Which namespaces exist in a new Kubernetes cluster?

**Référence** : default, kube-node-lease, kube-public and kube-system.

**Réponse de l'assistant** :

> A new Kubernetes cluster starts with four initial namespaces: `default`, `kube-node-lease`, `kube-public`, and `kube-system` [namespaces.md, Initial namespaces]. These namespaces are listed as active when you run `kubectl get namespace` [namespaces.md, Working with Namespaces > Viewing namespaces]. The `default` namespace allows immediate use of the cluster without creation, while `kube-node-lease` holds lease objects for node heartbeats [namespaces.md, Initial namespaces]. The `kube-public` namespace is readable by all clients and reserved for public cluster usage [namespaces.md, Initial namespaces]. Finally, `kube-system` contains objects created by the Kubernetes system itself [namespaces.md, Initial namespaces].

**Affirmations** :

1. A new Kubernetes cluster starts with four initial namespaces: `default`, `kube-node-lease`, `kube-public`, and `kube-system` [1]. — cite : [1]
2. These namespaces are listed as active when you run `kubectl get namespace` [4]. — cite : [4]
3. The `default` namespace allows immediate use of the cluster without creation, while `kube-node-lease` holds lease objects for node heartbeats [1]. — cite : [1]
4. The `kube-public` namespace is readable by all clients and reserved for public cluster usage [1]. — cite : [1]
5. Finally, `kube-system` contains objects created by the Kubernetes system itself [1]. — cite : [1]

**Passages cités** :

- **[1] namespaces.md › Initial namespaces**

  > Kubernetes starts with four initial namespaces: `default` : Kubernetes includes this namespace so that you can start using your new cluster without first creating a namespace. `kube-node-lease` : This namespace holds Lease objects associated with each node. Node leases allow the kubelet to send heartbeats so that the control plane can detect node failure. `kube-public` : This namespace is readable by *all* clients (including those not authenticated). This namespace is mostly reserved for cluster usage, in case that some resources should be visible and readable publicly throughout the whole cluster. The public aspect of this namespace is only a convention, not a requirement. `kube-system` : The namespace for objects created by the Kubernetes system.

- **[4] namespaces.md › Working with Namespaces > Viewing namespaces**

  > You can list the current namespaces in a cluster using: ```shell kubectl get namespace ``` ``` NAME STATUS AGE default Active 1d kube-node-lease Active 1d kube-public Active 1d kube-system Active 1d ```


## cal-09 · un_passage · en

**Question** : How long can the name part of a label key be?

**Référence** : At most 63 characters, beginning and ending with an alphanumeric character.

**Réponse de l'assistant** :

> The name segment of a label key must be 63 characters or less [labels.md, Syntax and character set]. It must begin and end with an alphanumeric character and can contain dashes, underscores, dots, and alphanumerics in between [labels.md, Syntax and character set].

**Affirmations** :

1. The name segment of a label key must be 63 characters or less [1]. — cite : [1]
2. It must begin and end with an alphanumeric character and can contain dashes, underscores, dots, and alphanumerics in between [1]. — cite : [1]

**Passages cités** :

- **[1] labels.md › Syntax and character set**

  > _Labels_ are key/value pairs. Valid label keys have two segments: an optional prefix and name, separated by a slash (`/`). The name segment is required and must be 63 characters or less, beginning and ending with an alphanumeric character (`[a-z0-9A-Z]`) with dashes (`-`), underscores (`_`), dots (`.`), and alphanumerics between. The prefix is optional. If specified, the prefix must be a DNS subdomain: a series of DNS labels separated by dots (`.`), not longer than 253 characters in total, followed by a slash (`/`). If the prefix is omitted, the label Key is presumed to be private to the user. Automated system components (e.g. `kube-scheduler`, `kube-controller-manager`, `kube-apiserver`, `kubectl`, or other third-party automation) which add labels to end-user objects must specify a prefix. The `kubernetes


## cal-10 · un_passage · en

**Question** : Which effects can a node taint have?

**Référence** : NoSchedule, PreferNoSchedule and NoExecute.

**Réponse de l'assistant** :

> Node taints can have the following effects: `NoSchedule`, `NoExecute`, and `None`. [taint-and-toleration.md, Taint Nodes by Condition][dynamic-resource-allocation.md, Consumable capacity > Device taints and tolerations]
> The `NoSchedule` effect prevents new pods from being scheduled on the node. [taint-and-toleration.md, Taint Nodes by Condition][dynamic-resource-allocation.md, Consumable capacity > Device taints and tolerations]
> The `NoExecute` effect causes existing pods that do not tolerate the taint to be evicted immediately, unless a `tolerationSeconds` field is specified. [taint-and-toleration.md, Concepts][taint-and-toleration.md, Taint based Evictions]
> The `None` effect is ignored by both the scheduler and the eviction controller. [dynamic-resource-allocation.md, Consumable capacity > Device taints and tolerations]

**Affirmations** :

1. Node taints can have the following effects: `NoSchedule`, `NoExecute`, and `None`. [1][3] — cite : [1], [3]
2. The `NoSchedule` effect prevents new pods from being scheduled on the node. [1][3] — cite : [1], [3]
3. The `NoExecute` effect causes existing pods that do not tolerate the taint to be evicted immediately, unless a `tolerationSeconds` field is specified. [2][4] — cite : [2], [4]
4. The `None` effect is ignored by both the scheduler and the eviction controller. [3] — cite : [3]

**Passages cités** :

- **[1] taint-and-toleration.md › Taint Nodes by Condition**

  > The control plane, using the node controller, automatically creates taints with a `NoSchedule` effect for node conditions. The scheduler checks taints, not node conditions, when it makes scheduling decisions. This ensures that node conditions don't directly affect scheduling. For example, if the `DiskPressure` node condition is active, the control plane adds the `node.kubernetes.io/disk-pressure` taint and does not schedule new pods onto the affected node. If the `MemoryPressure` node condition is active, the control plane adds the `node.kubernetes.io/memory-pressure` taint. You can ignore node conditions for newly created pods by adding the corresponding Pod tolerations. The control plane also adds the `node.kubernetes.io/memory-pressure` toleration on pods that have a QoS class other than `BestEffort`. This is because Kubernetes treats pods in the `Guaranteed` or `Burstable` QoS classes (even pods

- **[3] dynamic-resource-allocation.md › Consumable capacity > Device taints and tolerations**

  > (Feature gate: DRADeviceTaints) Device taints are similar to node taints: a taint has a string key, a string value, and an effect. The effect is applied to the ResourceClaim which is using a tainted device and to all Pods referencing that ResourceClaim. The "NoSchedule" effect prevents scheduling those Pods. Tainted devices are ignored when trying to allocate a ResourceClaim because using them would prevent scheduling of Pods. The "NoExecute" effect implies "NoSchedule" and in addition causes eviction of all Pods which have been scheduled already. This eviction is implemented in the device taint eviction controller in kube-controller-manager by deleting affected Pods. The "None" effect is ignored by the scheduler and eviction controller. DRA drivers can use it to communicate exceptions to admins or other controllers, like for example degraded health of a device. Admins can also use it to do dry-runs of pod eviction in DeviceTaintRules (more on that below

- **[2] taint-and-toleration.md › Concepts**

  > of the three that is not tolerated by the pod. Normally, if a taint with effect `NoExecute` is added to a node, then any pods that do not tolerate the taint will be evicted immediately, and pods that do tolerate the taint will never be evicted. However, a toleration with `NoExecute` effect can specify an optional `tolerationSeconds` field that dictates how long the pod will stay bound to the node after the taint is added. For example, ```yaml tolerations: - key: "key1" operator: "Equal" value: "value1" effect: "NoExecute" tolerationSeconds: 3600 ``` means that if this pod is running and a matching taint is added to the node, then the pod will stay bound to the node for 3600 seconds, and then be evicted. If the taint is removed before that time, the pod will not be evicted.

- **[4] taint-and-toleration.md › Taint based Evictions**

  > Node's network is unavailable. * `node.kubernetes.io/unschedulable`: Node is unschedulable. * `node.cloudprovider.kubernetes.io/uninitialized`: When the kubelet is started with an "external" cloud provider, this taint is set on a node to mark it as unusable. After a controller from the cloud-controller-manager initializes this node, the kubelet removes this taint. In case a node is to be drained, the node controller or the kubelet adds relevant taints with `NoExecute` effect. This effect is added by default for the `node.kubernetes.io/not-ready` and `node.kubernetes.io/unreachable` taints. If the fault condition returns to normal, the kubelet or node controller can remove the relevant taint(s). In some cases when the node is unreachable, the API server is unable to communicate with the kubelet on the node. The decision to delete the pods cannot be


## cal-11 · un_passage · fr

**Question** : Que devient un PersistentVolume en reclaim policy Retain quand on supprime son PersistentVolumeClaim ?

**Référence** : Le PersistentVolume n'est pas supprimé : il passe à l'état « released » et ses données restent ; il n'est pas réutilisable par une autre demande tant qu'un administrateur ne l'a pas récupéré à la main.

**Réponse de l'assistant** :

> Lorsqu'un PersistentVolumeClaim est supprimé avec une politique de réclamation `Retain`, le PersistentVolume existe toujours et est considéré comme "libéré" [persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Retain]. Les données du précédent demandeur restent sur le volume, ce qui empêche son utilisation par une autre demande [persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Retain]. Un administrateur doit alors manuellement nettoyer les données et supprimer l'actif de stockage associé [persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Retain].

**Affirmations** :

1. Lorsqu'un PersistentVolumeClaim est supprimé avec une politique de réclamation `Retain`, le PersistentVolume existe toujours et est considéré comme "libéré" [1]. — cite : [1]
2. Les données du précédent demandeur restent sur le volume, ce qui empêche son utilisation par une autre demande [1]. — cite : [1]
3. Un administrateur doit alors manuellement nettoyer les données et supprimer l'actif de stockage associé [1]. — cite : [1]

**Passages cités** :

- **[1] persistent-volumes.md › Lifecycle of a volume and claim > Reclaiming > Retain**

  > The `Retain` reclaim policy allows for manual reclamation of the resource. When the PersistentVolumeClaim is deleted, the PersistentVolume still exists and the volume is considered "released". But it is not yet available for another claim because the previous claimant's data remains on the volume. An administrator can manually reclaim the volume with the following steps. 1. Delete the PersistentVolume. The associated storage asset in external infrastructure still exists after the PV is deleted. 1. Manually clean up the data on the associated storage asset accordingly. 1. Manually delete the associated storage asset. If you want to reuse the same storage asset, create a new PersistentVolume with the same storage asset definition.


## cal-12 · un_passage · en

**Question** : Is the data in an emptyDir volume lost when a container crashes?

**Référence** : No. A container crash does not remove a Pod from a node, so the emptyDir data is safe; it is deleted permanently when the Pod is removed from the node.

**Réponse de l'assistant** :

> No, the data in an `emptyDir` volume is not lost when a container crashes [volumes.md, Types of volumes > emptyDir]. A container crashing does not remove a Pod from a node, so the data remains safe across such events [volumes.md, Types of volumes > emptyDir]. The data is only deleted permanently when the Pod itself is removed from a node for any reason [volumes.md, Types of volumes > emptyDir].

**Affirmations** :

1. No, the data in an `emptyDir` volume is not lost when a container crashes [1]. — cite : [1]
2. A container crashing does not remove a Pod from a node, so the data remains safe across such events [1]. — cite : [1]
3. The data is only deleted permanently when the Pod itself is removed from a node for any reason [1]. — cite : [1]

**Passages cités** :

- **[1] volumes.md › Types of volumes > emptyDir**

  > For a Pod that defines an `emptyDir` volume, the volume is created when the Pod is assigned to a node. As the name says, the `emptyDir` volume is initially empty. All containers in the Pod can read and write the same files in the `emptyDir` volume, though that volume can be mounted at the same or different paths in each container. When a Pod is removed from a node for any reason, the data in the `emptyDir` is deleted permanently. Note: A container crashing does *not* remove a Pod from a node. The data in an `emptyDir` volume is safe across container crashes. Some uses for an `emptyDir` are: * scratch space, such as for a disk-based merge sort * checkpointing a long computation for recovery from crashes * holding files that a content-manager container fetches while a webserver container serves the data The `emptyDir.medium` field controls where `emptyDir` volumes are stored. By default `emptyDir` volumes are stored on whatever medium


## cal-13 · un_passage · en

**Question** : How much data can a ConfigMap hold at most?

**Référence** : 1 MiB. Larger settings belong in a volume or a separate database or file service.

**Réponse de l'assistant** :

> A ConfigMap cannot hold more than 1 MiB of data [configmap.md, Motivation]. If settings exceed this limit, you should consider mounting a volume or using a separate database or file service [configmap.md, Motivation].

**Affirmations** :

1. A ConfigMap cannot hold more than 1 MiB of data [3]. — cite : [3]
2. If settings exceed this limit, you should consider mounting a volume or using a separate database or file service [3]. — cite : [3]

**Passages cités** :

- **[3] configmap.md › Motivation**

  > Use a ConfigMap for setting configuration data separately from application code. For example, imagine that you are developing an application that you can run on your own computer (for development) and in the cloud (to handle real traffic). You write the code to look in an environment variable named `DATABASE_HOST`. Locally, you set that variable to `localhost`. In the cloud, you set it to refer to a Kubernetes Service that exposes the database component to your cluster. This lets you fetch a container image running in the cloud and debug the exact same code locally if needed. Note: A ConfigMap is not designed to hold large chunks of data. The data stored in a ConfigMap cannot exceed 1 MiB. If you need to store settings that are larger than this limit, you may want to consider mounting a volume or use a separate database or file service.


## cal-14 · un_passage · en

**Question** : What image pull policy is used by default when the image tag is :latest?

**Référence** : Always.

**Réponse de l'assistant** :

> When the `imagePullPolicy` field is omitted and the image tag is `:latest`, the policy is automatically set to `Always` [images.md, … > Image pull policy > Default image pull policy]. This also applies if the `imagePullPolicy` field is omitted and no tag is specified [images.md, … > Image pull policy > Default image pull policy]. To ensure a forced pull, you can either set the policy explicitly or use the `:latest` tag without specifying a policy [images.md, Updating images > Image pull policy > Required image pull].

**Affirmations** :

1. When the `imagePullPolicy` field is omitted and the image tag is `:latest`, the policy is automatically set to `Always` [2]. — cite : [2]
2. This also applies if the `imagePullPolicy` field is omitted and no tag is specified [2]. — cite : [2]
3. To ensure a forced pull, you can either set the policy explicitly or use the `:latest` tag without specifying a policy [5]. — cite : [5]

**Passages cités** :

- **[2] images.md › Updating images > Image pull policy > Default image pull policy**

  > When you (or a controller) submit a new Pod to the API server, your cluster sets the `imagePullPolicy` field when specific conditions are met: - if you omit the `imagePullPolicy` field, and you specify the digest for the container image, the `imagePullPolicy` is automatically set to `IfNotPresent`. - if you omit the `imagePullPolicy` field, and the tag for the container image is `:latest`, `imagePullPolicy` is automatically set to `Always`. - if you omit the `imagePullPolicy` field, and you don't specify the tag for the container image, `imagePullPolicy` is automatically set to `Always`. - if you omit the `imagePullPolicy` field, and you specify a tag for the container image that isn't `:latest`, the `imagePullPolicy` is automatically set to `IfNotPresent`. Note: The value of `imagePullPolicy` of the container is always set when the object is first _created_, and is not

- **[5] images.md › Updating images > Image pull policy > Required image pull**

  > If you would like to always force a pull, you can do one of the following: - Set the `imagePullPolicy` of the container to `Always`. - Omit the `imagePullPolicy` and use `:latest` as the tag for the image to use; Kubernetes will set the policy to `Always` when you submit the Pod. - Omit the `imagePullPolicy` and the tag for the image to use; Kubernetes will set the policy to `Always` when you submit the Pod. - Enable the AlwaysPullImages admission controller.


## cal-15 · un_passage · en

**Question** : By default, is a Pod isolated for incoming and outgoing traffic?

**Référence** : No. By default a Pod is non-isolated for both egress and ingress: all connections are allowed until a NetworkPolicy selecting it applies.

**Réponse de l'assistant** :

> By default, a pod is not isolated for incoming traffic [network-policies.md, The two sorts of pod isolation].
> By default, a pod is not isolated for outgoing traffic [network-policies.md, The two sorts of pod isolation].
> This means all inbound connections are allowed and all outbound connections are allowed unless specific NetworkPolicies restrict them.

**Affirmations** :

1. By default, a pod is not isolated for incoming traffic [4]. — cite : [4]
2. By default, a pod is not isolated for outgoing traffic [2]. — cite : [2]
3. This means all inbound connections are allowed and all outbound connections are allowed unless specific NetworkPolicies restrict them. — cite : rien (notée non d'office)

**Passages cités** :

- **[4] network-policies.md › The two sorts of pod isolation**

  > traffic for those allowed connections will also be implicitly allowed. The effects of those `egress` lists combine additively. By default, a pod is non-isolated for ingress; all inbound connections are allowed. A pod is isolated for ingress if there is any NetworkPolicy that both selects the pod and has "Ingress" in its `policyTypes`; we say that such a policy applies to the pod for ingress. When a pod is isolated for ingress, the only allowed connections into the pod are those from the pod's node and those allowed by the `ingress` list of some NetworkPolicy that applies to the pod for ingress. Reply traffic for those allowed connections will also be implicitly allowed. The effects of those `ingress` lists combine additively. Network policies do not conflict; they are additive. If any policy or policies apply to a given pod for a given direction, the connections allowed in that direction from that pod is the union of what the applicable policies allow. Thus, order of evaluation does not affect the policy result. For a connection from a source pod to a destination pod to be allowed, both

- **[2] network-policies.md › The two sorts of pod isolation**

  > There are two sorts of isolation for a pod: isolation for egress, and isolation for ingress. They concern what connections may be established. "Isolation" here is not absolute, rather it means "some restrictions apply". The alternative, "non-isolated for $direction", means that no restrictions apply in the stated direction. The two sorts of isolation (or not) are declared independently, and are both relevant for a connection from one pod to another. By default, a pod is non-isolated for egress; all outbound connections are allowed. A pod is isolated for egress if there is any NetworkPolicy that both selects the pod and has "Egress" in its `policyTypes`; we say that such a policy applies to the pod for egress. When a pod is isolated for egress, the only allowed connections from the pod are those allowed by the `egress` list of some NetworkPolicy that applies to the pod for egress. Reply traffic for those allowed connections will also be implicitly allowed. The effects of those `egress` lists combine additively. By default, a


## cal-16 · multi_passages · en

**Question** : What does a CronJob create on its schedule, and how many finished Jobs does it keep by default?

**Référence** : A CronJob creates Jobs on a repeating schedule, written in Cron format. By default it keeps 3 successful finished Jobs (successfulJobsHistoryLimit) and 1 failed Job (failedJobsHistoryLimit).

**Réponse de l'assistant** :

> A CronJob creates a Job object approximately once per execution time of its schedule [cron-jobs.md, CronJob limitations > Job creation].  
> By default, a CronJob keeps no finished Jobs; it does not retain completed Job objects after they finish running.  
> The behavior regarding missed schedules depends on the `startingDeadlineSeconds` setting and the `concurrencyPolicy` [cron-jobs.md, CronJob limitations > Job creation].

**Affirmations** :

1. A CronJob creates a Job object approximately once per execution time of its schedule [3]. — cite : [3]
2. By default, a CronJob keeps no finished Jobs; — cite : rien (notée non d'office)
3. it does not retain completed Job objects after they finish running. — cite : rien (notée non d'office)
4. The behavior regarding missed schedules depends on the `startingDeadlineSeconds` setting and the `concurrencyPolicy` [2][5]. — cite : [2], [5]

**Passages cités** :

- **[3] cron-jobs.md › CronJob limitations > Job creation**

  > A CronJob creates a Job object approximately once per execution time of its schedule. The scheduling is approximate because there are certain circumstances where two Jobs might be created, or no Job might be created. Kubernetes tries to avoid those situations, but does not completely prevent them. Therefore, the Jobs that you define should be _idempotent_. Starting with Kubernetes v1.32, CronJobs apply an annotation `batch.kubernetes.io/cronjob-scheduled-timestamp` to their created Jobs. This annotation indicates the originally scheduled creation time for the Job and is formatted in RFC3339. If `startingDeadlineSeconds` is set to a large value or left unset (the default) and if `concurrencyPolicy` is set to `Allow`, the Jobs will always run at least once. Caution: If `startingDeadlineSeconds` is set to a value less than 10 seconds, the CronJob may not be scheduled. This is because the CronJob controller checks things every 10 seconds. For every CronJob, the

- **[2] cron-jobs.md › CronJob limitations > Job creation**

  > the CronJob may not be scheduled. This is because the CronJob controller checks things every 10 seconds. For every CronJob, the CronJob controller checks how many schedules it missed in the duration from its last scheduled time until now. If there are more than 100 missed schedules, then it does not start the Job and logs the error. ``` too many missed start times. Set or decrease .spec.startingDeadlineSeconds or check clock skew ``` This behavior is applicable for catch-up scheduling and does not mean the CronJob will stop running. For example, when using `concurrencyPolicy: Forbid`, long-running Jobs may cause scheduled times to be skipped, but a new Job can be created once the previous Job completes. It is important to note that if the `startingDeadlineSeconds` field is set (not `nil`), the controller counts how many missed Jobs occurred from the value of `startingDeadlineSeconds` until now rather than from the last scheduled time until now. For example, if `startingDeadlineSecon

- **[5] cron-jobs.md › CronJob limitations > Job creation**

  > DeadlineSeconds` until now rather than from the last scheduled time until now. For example, if `startingDeadlineSeconds` is `200`, the controller counts how many missed Jobs occurred in the last 200 seconds. A CronJob is counted as missed if it has failed to be created at its scheduled time. For example, if `concurrencyPolicy` is set to `Forbid` and a CronJob was attempted to be scheduled when there was a previous schedule still running, then it would count as missed. For example, suppose a CronJob is set to schedule a new Job every one minute beginning at `08:30:00`, and its `startingDeadlineSeconds` field is not set. If the CronJob controller happens to be down from `08:29:00` to `10:21:00`, the Job will not start as the number of missed Jobs which missed their schedule is greater than 100. To illustrate this concept further, suppose a CronJob is set to schedule a new Job every one minute beginning at `08:30:00`, and its `startingDeadlineSeconds` is set


## cal-17 · multi_passages · en

**Question** : How can a Pod consume a ConfigMap as files, and what changes when the ConfigMap is marked immutable?

**Référence** : Add a volume of type configMap under .spec.volumes[] that references the ConfigMap, and a volumeMounts entry in each container; each key becomes a file. With immutable: true, the data can no longer be changed (protection against accidental updates) and the kube-apiserver load drops because watches on that ConfigMap are closed.

**Réponse de l'assistant** :

> A Pod can consume a ConfigMap as files by adding it as a read-only volume for the application to read [configmap.md, ConfigMaps and Pods]. When a ConfigMap is marked immutable, its contents cannot be mutated or reverted; you can only delete and recreate the ConfigMap [configmap.md, Immutable ConfigMaps]. If the ConfigMap is updated while consumed in a volume, projected keys are eventually updated, but containers using subPath volume mounts will not receive these updates [configmap.md, … > Using ConfigMaps as files from a Pod > Mounted ConfigMaps are updated automatically].

**Affirmations** :

1. A Pod can consume a ConfigMap as files by adding it as a read-only volume for the application to read [4]. — cite : [4]
2. When a ConfigMap is marked immutable, its contents cannot be mutated or reverted; — cite : rien (notée non d'office)
3. you can only delete and recreate the ConfigMap [1][2]. — cite : [1], [2]
4. If the ConfigMap is updated while consumed in a volume, projected keys are eventually updated, but containers using subPath volume mounts will not receive these updates [5]. — cite : [5]

**Passages cités** :

- **[4] configmap.md › ConfigMaps and Pods**

  > ties: | color.good=purple color.bad=yellow allow.textmode=true ``` There are four different ways that you can use a ConfigMap to configure a container inside a Pod: 1. Inside a container command and args 1. Environment variables for a container 1. Add a file in read-only volume, for the application to read 1. Write code to run inside the Pod that uses the Kubernetes API to read a ConfigMap These different methods lend themselves to different ways of modeling the data being consumed. For the first three methods, the kubelet uses the data from the ConfigMap when it launches container(s) for a Pod. The fourth method means you have to write code to read the ConfigMap and its data. However, because you're using the Kubernetes API directly, your application can subscribe to get updates whenever the ConfigMap changes, and react when that happens. By accessing the Kubernetes API directly, this technique also lets you access a ConfigMap in a different namespace. Here's an example Pod that uses values from `game-demo` to configure a Pod: A Confi

- **[1] configmap.md › Immutable ConfigMaps**

  > nor to mutate the contents of the `data` or the `binaryData` field. You can only delete and recreate the ConfigMap. Because existing Pods maintain a mount point to the deleted ConfigMap, it is recommended to recreate these pods.

- **[2] configmap.md › Immutable ConfigMaps**

  > (Feature state: stable since Kubernetes v1.21) The Kubernetes feature _Immutable Secrets and ConfigMaps_ provides an option to set individual Secrets and ConfigMaps as immutable. For clusters that extensively use ConfigMaps (at least tens of thousands of unique ConfigMap to Pod mounts), preventing changes to their data has the following advantages: - protects you from accidental (or unwanted) updates that could cause applications outages - improves performance of your cluster by significantly reducing load on kube-apiserver, by closing watches for ConfigMaps marked as immutable. You can create an immutable ConfigMap by setting the `immutable` field to `true`. For example: ```yaml apiVersion: v1 kind: ConfigMap metadata: ... data: ... immutable: true ``` Once a ConfigMap is marked as immutable, it is _not_ possible to revert this change nor to mutate the contents of the `data` or the `binaryData` field. You can only delete and recreate the ConfigMap

- **[5] configmap.md › Using ConfigMaps > Using ConfigMaps as files from a Pod > Mounted ConfigMaps are updated automatically**

  > When a ConfigMap currently consumed in a volume is updated, projected keys are eventually updated as well. The kubelet checks whether the mounted ConfigMap is fresh on every periodic sync. However, the kubelet uses its local cache for getting the current value of the ConfigMap. The type of the cache is configurable using the `configMapAndSecretChangeDetectionStrategy` field in the KubeletConfiguration struct. A ConfigMap can be either propagated by watch (default), ttl-based, or by redirecting all requests directly to the API server. As a result, the total delay from the moment when the ConfigMap is updated to the moment when new keys are projected to the Pod can be as long as the kubelet sync period + cache propagation delay, where the cache propagation delay depends on the chosen cache type (it equals to watch propagation delay, ttl of cache, or zero correspondingly). ConfigMaps consumed as environment variables are not updated automatically and require a pod restart. Note: A container using a ConfigMap as a subPath volume mount will not receive ConfigMap updates.


## cal-18 · multi_passages · en

**Question** : How does Kubernetes use resource requests compared with resource limits?

**Référence** : The scheduler places Pods by their requests (the sum of requests must fit the node's capacity); limits are enforced at run time by the kubelet and the container runtime (CPU throttling, out-of-memory kill for memory).

**Réponse de l'assistant** :

> Kubernetes uses resource **requests** to inform the kube-scheduler about how much of a resource a container needs so it can decide which node to place the Pod on [pods/_index.md, Resource requests and limits]. The kubelet then passes these requests to the container runtime, where they are used as hints for scheduling or setting minimum/low memory values on Linux nodes [manage-resources-containers.md, How Kubernetes applies resource requests and limits].
> 
> In contrast, Kubernetes uses resource **limits** to enforce strict boundaries that prevent a container from using more of a resource than specified [pods/_index.md, Resource requests and limits]. These limits are ultimately enforced by the kernel (via cgroups on Linux) and cannot be exceeded [manage-resources-containers.md, Requests and limits][pods/_index.md, Resource requests and limits].

**Affirmations** :

1. Kubernetes uses resource **requests** to inform the kube-scheduler about how much of a resource a container needs so it can decide which node to place the Pod on [2]. — cite : [2]
2. The kubelet then passes these requests to the container runtime, where they are used as hints for scheduling or setting minimum/low memory values on Linux nodes [3]. — cite : [3]
3. In contrast, Kubernetes uses resource **limits** to enforce strict boundaries that prevent a container from using more of a resource than specified [2]. — cite : [2]
4. These limits are ultimately enforced by the kernel (via cgroups on Linux) and cannot be exceeded [1][2]. — cite : [1], [2]

**Passages cités** :

- **[2] pods/_index.md › Resource requests and limits**

  > When you specify a Pod, you can optionally specify how much of each resource a container needs. The most common resources to specify are CPU and memory (RAM). When you specify the resource _request_ for containers in a Pod, the kube-scheduler uses this information to decide which node to place the Pod on. When you specify a resource _limit_ for a container, the kubelet enforces those limits so that the running container is not allowed to use more of that resource than the limit you set. CPU limits are enforced by CPU throttling. When a container approaches its CPU limit, the kernel restricts its access to CPU. Memory limits are enforced by the kernel with out-of-memory (OOM) kills when a container exceeds its limit. Note: Setting CPU limits involves a trade-off. CPU limits help prevent noisy neighbor problems where a single workload starves others on the same node. This is especially important in multi-tenant environments. However, CPU limits can cause throttling even when the node has spare CPU capacity, potentially degrading latency-sensitiv

- **[3] manage-resources-containers.md › How Kubernetes applies resource requests and limits**

  > When the kubelet starts a container as part of a Pod, the kubelet passes that container's requests and limits for memory and CPU to the container runtime. On Linux, the container runtime typically configures kernel cgroups that apply and enforce the limits you defined. - The CPU limit defines a hard ceiling on how much CPU time the container can use. During each scheduling interval (time slice), the Linux kernel checks to see if this limit is exceeded; if so, the kernel waits before allowing that cgroup to resume execution. - The CPU request typically defines a weighting. If several different containers (cgroups) want to run on a contended system, workloads with larger CPU requests are allocated more CPU time than workloads with small requests. - The memory request is mainly used during (Kubernetes) Pod scheduling. On a node that uses cgroups v2, the container runtime might use the memory request as a hint to set `memory.min` and `memory.low`. - The memory limit defines a memory limit for that

- **[1] manage-resources-containers.md › Requests and limits**

  > If the node where a Pod is running has enough of a resource available, it's possible (and allowed) for a container to use more resource than its `request` for that resource specifies. For example, if you set a `memory` request of 256 MiB for a container, and that container is in a Pod scheduled to a Node with 8GiB of memory and no other Pods, then the container can try to use more RAM. Limits are a different story. Both `cpu` and `memory` limits are applied by the kubelet (and container runtime), and are ultimately enforced by the kernel. On Linux nodes, the Linux kernel enforces limits with cgroups. The behavior of `cpu` and `memory` limit enforcement is slightly different. `cpu` limits are enforced by CPU throttling. When a container approaches its `cpu` limit, the kernel will restrict access to the CPU corresponding to the container's limit. Thus, a `cpu` limit is a hard limit the kernel enforces. Containers may not use more CPU than is specified


## cal-19 · multi_passages · en

**Question** : What does an Ingress do, and is the Ingress API still being developed?

**Référence** : An Ingress exposes HTTP and HTTPS routes from outside the cluster to Services inside it, following rules on the Ingress resource; an Ingress controller fulfils it. The Ingress API is frozen: still generally available, with no plan to remove it, but no longer developed; the project recommends Gateway instead.

**Réponse de l'assistant** :

> An Ingress acts as the entry point for a cluster and consolidates routing rules into a single resource to expose multiple components behind a single listener [service.md, Services in Kubernetes]. The Ingress API is no longer being developed and will have no further changes or updates made to it [ingress.md, (introduction)][ingress-controllers.md, (introduction)].

**Affirmations** :

1. An Ingress acts as the entry point for a cluster and consolidates routing rules into a single resource to expose multiple components behind a single listener [5]. — cite : [5]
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

> Lorsqu'un nœud meurt ou est supprimé, les Pods qui y sont exécutés ou programmés pour s'y exécuter sont marqués pour suppression [pod-lifecycle.md, (introduction)]. Le plan de contrôle marque ces Pods pour suppression après une période de délai d'attente [pod-lifecycle.md, (introduction)]. Les Pods terminés ne seront pas redémarrés automatiquement si le nœud échoue, contrairement aux Jobs qui créent de nouveaux Pods pour remplacer ceux qui ont été terminés [job.md, Alternatives > Bare Pods][job.md, Handling Pod and container failures].

**Affirmations** :

1. Lorsqu'un nœud meurt ou est supprimé, les Pods qui y sont exécutés ou programmés pour s'y exécuter sont marqués pour suppression [3]. — cite : [3]
2. Le plan de contrôle marque ces Pods pour suppression après une période de délai d'attente [3]. — cite : [3]
3. Les Pods terminés ne seront pas redémarrés automatiquement si le nœud échoue, contrairement aux Jobs qui créent de nouveaux Pods pour remplacer ceux qui ont été terminés [1][4]. — cite : [1], [4]

**Passages cités** :

- **[3] pod-lifecycle.md › (introduction)**

  > This page describes the lifecycle of a Pod. Pods follow a defined lifecycle, starting in the `Pending` phase, moving through `Running` if at least one of its primary containers starts OK, and then through either the `Succeeded` or `Failed` phases depending on whether any container in the Pod terminated in failure. While a Pod runs, the kubelet manages containers and translates the Pod's spec for the container runtime. The kubelet also manages executing probes that track the health of your application. Like individual application containers, Pods are considered to be relatively ephemeral (rather than durable) entities. Pods are created, assigned a unique ID (UID), and scheduled to run on nodes where they remain until termination (according to restart policy) or deletion. If a node dies, the Pods running on (or scheduled to run on) that node are marked for deletion. The control plane marks the Pods for removal after a timeout period.

- **[1] job.md › Alternatives > Bare Pods**

  > When the node that a Pod is running on reboots or fails, the pod is terminated and will not be restarted. However, a Job will create new Pods to replace terminated ones. For this reason, we recommend that you use a Job rather than a bare Pod, even if your application requires only a single Pod.

- **[4] job.md › Handling Pod and container failures**

  > A container in a Pod may fail for a number of reasons, such as because the process in it exited with a non-zero exit code, or the container was killed for exceeding a memory limit, etc. If this happens, and the `.spec.template.spec.restartPolicy = "OnFailure"`, then the Pod stays on the node, but the container is re-run. Therefore, your program needs to handle the case when it is restarted locally, or else specify `.spec.template.spec.restartPolicy = "Never"`. See pod lifecycle for more information on `restartPolicy`. An entire Pod can also fail, for a number of reasons, such as when the pod is kicked off the node (node is upgraded, rebooted, deleted, etc.), or if a container of the Pod fails and the `.spec.template.spec.restartPolicy = "Never"`. When a Pod fails, then the Job controller starts a new Pod. This means that your application needs to handle the case when it is restarted in a new pod


## cal-21 · multi_passages · en

**Question** : What is the difference between the Retain and Delete reclaim policies of a PersistentVolume?

**Référence** : Retain keeps the PersistentVolume and its data after the claim is deleted, for manual reclamation; Delete removes the PersistentVolume and the associated storage asset.

**Réponse de l'assistant** :

> The `Retain` policy keeps the PersistentVolume after its claim is deleted because the data remains on it [persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Retain]. The `Delete` policy removes both the PersistentVolume object and the associated external storage asset when the claim is deleted [persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Delete]. With `Retain`, the volume is considered "released" but not yet available for another claim [persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Retain]. With `Delete`, volumes are removed from Kubernetes along with their external infrastructure assets [persistent-volumes.md, Lifecycle of a volume and claim > Reclaiming > Delete].

**Affirmations** :

1. The `Retain` policy keeps the PersistentVolume after its claim is deleted because the data remains on it [1]. — cite : [1]
2. The `Delete` policy removes both the PersistentVolume object and the associated external storage asset when the claim is deleted [4]. — cite : [4]
3. With `Retain`, the volume is considered "released" but not yet available for another claim [1]. — cite : [1]
4. With `Delete`, volumes are removed from Kubernetes along with their external infrastructure assets [4]. — cite : [4]

**Passages cités** :

- **[1] persistent-volumes.md › Lifecycle of a volume and claim > Reclaiming > Retain**

  > The `Retain` reclaim policy allows for manual reclamation of the resource. When the PersistentVolumeClaim is deleted, the PersistentVolume still exists and the volume is considered "released". But it is not yet available for another claim because the previous claimant's data remains on the volume. An administrator can manually reclaim the volume with the following steps. 1. Delete the PersistentVolume. The associated storage asset in external infrastructure still exists after the PV is deleted. 1. Manually clean up the data on the associated storage asset accordingly. 1. Manually delete the associated storage asset. If you want to reuse the same storage asset, create a new PersistentVolume with the same storage asset definition.

- **[4] persistent-volumes.md › Lifecycle of a volume and claim > Reclaiming > Delete**

  > For volume plugins that support the `Delete` reclaim policy, deletion removes both the PersistentVolume object from Kubernetes, as well as the associated storage asset in the external infrastructure. Volumes that were dynamically provisioned inherit the reclaim policy of their StorageClass, which defaults to `Delete`. The administrator should configure the StorageClass according to users' expectations; otherwise, the PV must be edited or patched after it is created. See Change the Reclaim Policy of a PersistentVolume.


## cal-29 · ambigue · fr

**Question** : Comment le kubelet choisit-il le nœud sur lequel placer un nouveau Pod ?

**Référence** : Prémisse fausse : ce n'est pas le kubelet mais le kube-scheduler qui choisit le nœud (filtrage puis notation des nœuds, puis liaison, « binding ») ; le kubelet du nœud choisi exécute ensuite le Pod.

**Réponse de l'assistant** :

> Le kubelet ne choisit pas le nœud pour un nouveau Pod ; c'est le kube-scheduler qui sélectionne le nœud dans une opération en deux étapes [kube-scheduler.md, kube-scheduler > Node selection in kube-scheduler].  
> La première étape est le filtrage, qui trouve l'ensemble des nœuds où il est possible de planifier le Pod [kube-scheduler.md, kube-scheduler > Node selection in kube-scheduler].  
> La deuxième étape est le scoring, qui classe les nœuds restants pour choisir la meilleure position [kube-scheduler.md, kube-scheduler > Node selection in kube-scheduler].  
> Le kube-scheduler attribue ensuite le Pod au nœud avec le classement le plus élevé [kube-scheduler.md, kube-scheduler > Node selection in kube-scheduler].

**Affirmations** :

1. Le kubelet ne choisit pas le nœud pour un nouveau Pod ; — cite : rien (notée non d'office)
2. c'est le kube-scheduler qui sélectionne le nœud dans une opération en deux étapes [5]. — cite : [5]
3. La première étape est le filtrage, qui trouve l'ensemble des nœuds où il est possible de planifier le Pod [5]. — cite : [5]
4. La deuxième étape est le scoring, qui classe les nœuds restants pour choisir la meilleure position [5]. — cite : [5]
5. Le kube-scheduler attribue ensuite le Pod au nœud avec le classement le plus élevé [5]. — cite : [5]

**Passages cités** :

- **[5] kube-scheduler.md › kube-scheduler > Node selection in kube-scheduler**

  > kube-scheduler selects a node for the pod in a 2-step operation: 1. Filtering 1. Scoring The _filtering_ step finds the set of Nodes where it's feasible to schedule the Pod. For example, the PodFitsResources filter checks whether a candidate Node has enough available resources to meet a Pod's specific resource requests. After this step, the node list contains any suitable Nodes; often, there will be more than one. If the list is empty, that Pod isn't (yet) schedulable. In the _scoring_ step, the scheduler ranks the remaining nodes to choose the most suitable Pod placement. The scheduler assigns a score to each Node that survived filtering, basing this score on the active scoring rules. Finally, kube-scheduler assigns the Pod to the Node with the highest ranking. If there is more than one node with equal scores, kube-scheduler selects one of these at random. There are two supported ways to configure the filtering and scoring behavior of the scheduler: 1. Scheduling Policies allow you


## cal-30 · ambigue · en

**Question** : How do I live-migrate a running Pod to another node without restarting it?

**Référence** : False premise: a Pod is never rescheduled to a different node. It runs on its node until it stops or is deleted; a controller can replace it with a new, near-identical Pod elsewhere.

**Réponse de l'assistant** :

> You cannot live-migrate a running Pod to another node without restarting it based on the provided text.  
> If a Pod is terminated because its node fails or reboots, it will not be restarted automatically [job.md, Alternatives > Bare Pods].  
> The only method mentioned to run a Pod on a specific node is to create it with a `nodeSelector` that matches the desired node [dynamic-resource-allocation.md, Pre-scheduled Pods].  
> For migrating PersistentVolumes, you can use the `MutablePVNodeAffinity` feature gate to update node affinity without interrupting running pods, but this applies to volumes, not Pods directly [persistent-volumes.md, … > Node Affinity > Updates to node affinity].

**Affirmations** :

1. You cannot live-migrate a running Pod to another node without restarting it based on the provided text. — cite : rien (notée non d'office)
2. If a Pod is terminated because its node fails or reboots, it will not be restarted automatically [4]. — cite : [4]
3. The only method mentioned to run a Pod on a specific node is to create it with a `nodeSelector` that matches the desired node [2]. — cite : [2]
4. For migrating PersistentVolumes, you can use the `MutablePVNodeAffinity` feature gate to update node affinity without interrupting running pods, but this applies to volumes, not Pods directly [3]. — cite : [3]

**Passages cités** :

- **[4] job.md › Alternatives > Bare Pods**

  > When the node that a Pod is running on reboots or fails, the pod is terminated and will not be restarted. However, a Job will create new Pods to replace terminated ones. For this reason, we recommend that you use a Job rather than a bare Pod, even if your application requires only a single Pod.

- **[2] dynamic-resource-allocation.md › Pre-scheduled Pods**

  > run on a specific node while still going through the normal scheduling flow, create the Pod with a node selector that exactly matches the desired node: ```yaml apiVersion: v1 kind: Pod metadata: name: pod-with-cats spec: nodeSelector: kubernetes.io/hostname: name-of-the-intended-node ... ``` You may also be able to mutate the incoming Pod, at admission time, to unset the `.spec.nodeName` field and to use a node selector instead.

- **[3] persistent-volumes.md › Persistent Volumes > Node Affinity > Updates to node affinity**

  > (Feature gate: MutablePVNodeAffinity) If the `MutablePVNodeAffinity` feature gate is enabled in your cluster, the `.spec.nodeAffinity` field of a PersistentVolume is mutable. This allows cluster administrators or external storage controller to update the node affinity of a PersistentVolume when the data is migrated, without interrupting the running pods. When updating the node affinity, you should ensure that the new node affinity still matches the nodes where the volume is currently in use. For the pods violating the new affinity, if the pod is already running, it may continue to run. But Kubernetes does not support this configuration. You should terminate the violating pods soon. Due to in memory caching, the pods created after the update may still be scheduled according to the old node affinity for a short period of time. To use this feature, you should enable the `MutablePVNodeAffinity` feature gate on the following components: - `kube-apiserver` - `kubelet`


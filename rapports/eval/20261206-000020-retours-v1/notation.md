# Fiche de notation

À lire à côté de `notation.csv` (s'ouvre dans Excel). Pour chaque ligne du CSV, écrire **oui** ou **non** dans la colonne « note » :

- **exactitude** : la réponse de l'assistant est-elle équivalente à la référence ? Une réponse incomplète sur un point essentiel, ou qui ajoute une erreur, vaut non. Pour une question piège, la réponse doit corriger la prémisse fausse.
- **affirmation n** : la phrase est-elle soutenue par au moins un des passages qu'elle cite (texte complet ci-dessous) ? Juger sur le passage, pas sur ses connaissances. Les phrases sans citation sont déjà notées non.
- **citation [n]** : le passage [n] contient-il bien l'information pour laquelle il est cité ?

Les cases vides ne comptent pas : on peut noter en plusieurs fois.


## retour-01 · un_passage · en

**Question** : What is Kubernetes and what problem does it solve?

**Référence** : A portable, extensible, open source platform for managing containerized workloads and services, with declarative configuration and automation. It runs distributed systems resiliently in production: scaling and failover, self-healing, service discovery and load balancing, rollouts and rollbacks, storage orchestration.

**Réponse de l'assistant** :

> Kubernetes is a portable, extensible, open source platform for managing containerized workloads and services [overview/_index.md, (introduction)]. It facilitates both declarative configuration and automation while supporting a diverse variety of workloads including stateless, stateful, and data-processing tasks [overview/_index.md, What Kubernetes is not][overview/_index.md, (introduction)]. The platform solves the challenge of coordinating ports across multiple developers to avoid cluster-level issues when sharing machines among applications [networking.md, (introduction)].

**Affirmations** :

1. Kubernetes is a portable, extensible, open source platform for managing containerized workloads and services [4]. — cite : [4]
2. It facilitates both declarative configuration and automation while supporting a diverse variety of workloads including stateless, stateful, and data-processing tasks [3][4]. — cite : [3], [4]
3. The platform solves the challenge of coordinating ports across multiple developers to avoid cluster-level issues when sharing machines among applications [2]. — cite : [2]

**Passages cités** :

- **[4] overview/_index.md › (introduction)**

  > Kubernetes is a portable, extensible, open source platform for managing containerized workloads and services that facilitate both declarative configuration and automation. It has a large, rapidly growing ecosystem. Kubernetes services, support, and tools are widely available. This page is an overview of Kubernetes. The name Kubernetes originates from Greek, meaning helmsman or pilot. K8s as an abbreviation results from counting the eight letters between the "K" and the "s". Google open sourced the Kubernetes project in 2014. Kubernetes combines over 15 years of Google's experience running production workloads at scale with best-of-breed ideas and practices from the community.

- **[3] overview/_index.md › What Kubernetes is not**

  > Kubernetes is not a traditional, all-inclusive PaaS (Platform as a Service) system. Since Kubernetes operates at the container level rather than at the hardware level, it provides some generally applicable features common to PaaS offerings, such as deployment, scaling, load balancing, and lets users integrate their logging, monitoring, and alerting solutions. However, Kubernetes is not monolithic, and these default solutions are optional and pluggable. Kubernetes provides the building blocks for building developer platforms, but preserves user choice and flexibility where it is important. Kubernetes: * Does not limit the types of applications supported. Kubernetes aims to support an extremely diverse variety of workloads, including stateless, stateful, and data-processing workloads. If an application can run in a container, it should run great on Kubernetes. * Does not deploy source code and does not build your application. Continuous Integration, Delivery, and Deployment (CI/CD) workflows are determined by organization cultures and preferences as well as technical requirements. * Does not provide application-

- **[2] networking.md › (introduction)**

  > Networking is a central part of Kubernetes, but it can be challenging to understand exactly how it is expected to work. There are 4 distinct networking problems to address: 1. Highly-coupled container-to-container communications: this is solved by Pods and `localhost` communications. 2. Pod-to-Pod communications: this is the primary focus of this document. 3. Pod-to-Service communications: this is covered by Services. 4. External-to-Service communications: this is also covered by Services. Kubernetes is all about sharing machines among applications. Typically, sharing machines requires ensuring that two applications do not try to use the same ports. Coordinating ports across multiple developers is very difficult to do at scale and exposes users to cluster-level issues outside of their control. Dynamic port allocation brings a lot of complications to the system - every application has to take ports as flags, the API servers have to know how to insert dynamic port numbers into configuration blocks, services have to know how to find each other, etc. Rather than deal with this, Kubernetes takes a different approach. To learn about the Kubernetes networking model, see here.


## retour-02 · un_passage · fr

**Question** : Qu'est-ce que Kubernetes et à quoi sert-il ?

**Référence** : Une plateforme open source, portable et extensible, pour gérer des charges de travail et des services conteneurisés, par configuration déclarative et automatisation. Elle fait tourner des systèmes distribués de façon résiliente : mise à l'échelle, reprise après panne, auto-réparation, découverte de services et répartition de charge, déploiements progressifs.

**Réponse de l'assistant** :

> Kubernetes est une plateforme open source portable et extensible pour gérer des charges de travail et services conteneurisés [overview/_index.md, (introduction)]. Il facilite la configuration déclarative et l'automatisation [overview/_index.md, (introduction)]. Son nom signifie en grec capitaine ou pilote [overview/_index.md, (introduction)]. Il combine plus de 15 ans d'expérience de Google avec les meilleures idées de la communauté [overview/_index.md, (introduction)].

**Affirmations** :

1. Kubernetes est une plateforme open source portable et extensible pour gérer des charges de travail et services conteneurisés [1]. — cite : [1]
2. Il facilite la configuration déclarative et l'automatisation [1]. — cite : [1]
3. Son nom signifie en grec capitaine ou pilote [1]. — cite : [1]
4. Il combine plus de 15 ans d'expérience de Google avec les meilleures idées de la communauté [1]. — cite : [1]

**Passages cités** :

- **[1] overview/_index.md › (introduction)**

  > Kubernetes is a portable, extensible, open source platform for managing containerized workloads and services that facilitate both declarative configuration and automation. It has a large, rapidly growing ecosystem. Kubernetes services, support, and tools are widely available. This page is an overview of Kubernetes. The name Kubernetes originates from Greek, meaning helmsman or pilot. K8s as an abbreviation results from counting the eight letters between the "K" and the "s". Google open sourced the Kubernetes project in 2014. Kubernetes combines over 15 years of Google's experience running production workloads at scale with best-of-breed ideas and practices from the community.


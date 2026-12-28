<picture>
  <source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/argos-logo-dark.svg">
  <img src="ui/dist/brand/argos-logo.svg" alt="ARGOS" width="300">
</picture>

# La suite Argos

**La supervision des systèmes Kafka, de la conception à l'exécution.** Argos est une suite open source de
six applications. Son but : vérifier que ce qui tourne en production est bien ce que l'architecture avait
prévu, et le dit preuves à l'appui.

[Site](https://devdownin.github.io/Argos/) · [Présentation et démarrage](README.fr.md) · [Concepts](docs/concepts.md)

## Le problème

Un système événementiel se conçoit à un endroit et s'observe à un autre. L'architecture nomme les topics, les
consommateurs et les exigences. La supervision, elle, est configurée à la main, ailleurs, et finit par diverger.
Lors d'un incident, personne ne sait dire si le système s'est écarté de sa conception ou si la conception était
fausse.

## Les objectifs

1. **Partir de la conception.** Chaque application déclare son identité, ses flux Kafka et ses exigences dans son
   dépôt. Rien n'est deviné.
2. **En déduire la supervision.** Les métriques à suivre sont proposées à partir de ce contrat, au lieu d'être
   configurées à la main.
3. **Laisser la décision aux humains.** Une personne habilitée valide chaque proposition avant son application.
4. **Comparer le prévu et le réel.** Les écarts sont signalés avec leurs preuves. Une mesure absente n'est jamais
   lue comme une faute, ni comme un succès.
5. **Nourrir la conception suivante.** Les constats reviennent aux architectes, pour que la revue suivante parte
   des faits.

Les objectifs 1 à 3 sont couverts aujourd'hui, et désactivés par défaut. L'objectif 4 l'est en partie : la dérive
des métriques est signalée, la conformité continue reste à construire. L'objectif 5 est à venir. Le détail est
dans [la feuille de route](README.fr.md#feuille-de-route).

## Les applications

Chacune fonctionne aussi seule.

### Argos Portal (`AS-PTL`)

Le point d'entrée de la suite. Il présente le projet, réunit la documentation commune et le socle d'interface
partagé, et démarre les autres applications en une seule pile Docker.
[Dépôt](https://github.com/devdownin/Argos) · [Site](https://devdownin.github.io/Argos/)

### Argos Architect (`AS-ARC`)

La conception. Il lit le code d'un ou de plusieurs dépôts, en tire des spécifications et des dossiers
d'architecture dont chaque constat cite ses lignes de code, et audite leur conformité. Il exporte le manifeste de
supervision, le contrat que les autres applications utilisent. Anciennement MyArchitec.
[Dépôt](https://github.com/devdownin/myarchitect) · [Site](https://devdownin.github.io/myarchitect/)

### Argos Explorer (`AS-EXP`)

L'observation. Cette application web parcourt un cluster Kafka, l'interroge en Flink SQL, suit un message d'un
topic à l'autre, mesure les flux et prévoit leurs dépassements. Elle sert ces lectures aux agents IA par un serveur
MCP, en lecture seule par défaut. Anciennement Kafka SQL Explorer.
[Dépôt](https://github.com/devdownin/Kafkaexplorer) · [Site](https://devdownin.github.io/Kafkaexplorer/)

### Argos Supervisor (`AS-SUP`)

La supervision. Cet agent IA reçoit les manifestes d'Argos Architect, propose les métriques à créer dans Argos
Explorer, surveille les processus et explique les anomalies. Il n'agit que dans les limites fixées par des humains
et garde une trace de chaque décision. Anciennement Kex.
[Dépôt](https://github.com/devdownin/Kex-anHarness) · [Site](https://devdownin.github.io/Kex-anHarness/)

### Argos RAG (`AS-RAG`)

La connaissance. Cette application locale transforme des documents privés (runbooks, dossiers d'architecture,
procédures, PDF, wikis) en base documentaire interrogée en RAG hybride avec sources citées, en modèle fine-tuné
exportable en GGUF, et en serveur MCP en lecture seule pour les agents. Anciennement SpectraLLM.
[Dépôt](https://github.com/devdownin/SpectraLLM) · [Site](https://devdownin.github.io/SpectraLLM/)

### Argos Pocket (`AS-PKT`)

Le cockpit mobile SRE (Android 15+). Client natif léger connecté à Argos Supervisor (REST + A2A v1.0) pour
suivre la supervision, les incidents et les enquêtes sur le terrain, dialoguer avec l'agent et approuver les
décisions ou propositions sous garde biométrique. Anciennement Kex Pocket.
[Dépôt](https://github.com/devdownin/kex-pocket) · [Site](https://devdownin.github.io/kex-pocket/)

## Comment elles travaillent ensemble

```mermaid
flowchart LR
    A[Argos Architect<br/>conception] -- manifeste de supervision --> S[Argos Supervisor<br/>supervision]
    E[Argos Explorer<br/>observation] -- mesures, en lecture seule --> S
    R[Argos RAG<br/>connaissance] -- corpus cité, MCP --> S
    P[Argos Pocket<br/>cockpit mobile SRE] -- REST &amp; A2A v1.0 --> S
    S -- métriques approuvées --> E
    S -. constats, à venir .-> A
```

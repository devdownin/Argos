<picture>
  <source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/argos-logo-dark.svg">
  <img src="ui/dist/brand/argos-logo.svg" alt="ARGOS" width="300">
</picture>

# ARGOS

**La supervision des systèmes Kafka, de la conception à l'exécution.** ARGOS vérifie que ce qui
tourne en production est bien ce que l'architecture avait prévu, et le dit preuves à l'appui.

[Site](https://devdownin.github.io/Argos/) · [English](README.md) · [Le projet et ses applications](argos.md) · [Concepts](docs/concepts.md) · [Démarrage rapide](#démarrage-rapide)

## Le problème

Un système événementiel se conçoit à un endroit et s'observe à un autre. Les documents
d'architecture nomment les topics, les consommateurs, les clés métier et les exigences non
fonctionnelles (« p95 sous 2 s de la commande à la facture »). La supervision est configurée à la
main, ailleurs, et dérive. Lors d'un incident, personne ne sait dire si le système s'est écarté de sa
conception ou si la conception était fausse.

## Comment ARGOS ferme la boucle

ARGOS relie quatre applications open source, chacune dans son rôle. La boucle ci-dessous est la
cible ; [État](#état) dit ce qui tourne aujourd'hui.

| Application | Rôle dans ARGOS |
|---|---|
| [Argos Architect](https://github.com/devdownin/myarchitect) | **Conception.** Lit le code et le `catalog-info.yaml` de chaque dépôt, et exporte un manifeste de supervision : identité, contrats Kafka, flux et exigences typées, avec une empreinte de contenu |
| [Argos Explorer](https://github.com/devdownin/Kafkaexplorer) | **Observation.** Flink SQL sur les topics, métriques, traçage de flux et événements de déploiement, servis aux agents par un serveur MCP en lecture seule |
| [Argos Supervisor](https://github.com/devdownin/Kex-anHarness) | **Supervision.** Un agent qui compare le manifeste à ce qu'Argos Explorer observe, propose la supervision nécessaire et n'agit que sous une politique d'autonomie gouvernée par des humains |
| [Argos RAG](https://github.com/devdownin/SpectraLLM) | **Connaissance.** RAG documentaire 100 % local avec sources citées, fine-tuning QLoRA/DPO en GGUF et serveur MCP en lecture seule exposant runbooks et dossiers d'architecture aux agents |

## La suite Argos

Ce dépôt est **Argos Portal**, le point d'entrée de la suite Argos : il présente les six applications, héberge
le socle d'interface et les contrats canoniques (`contracts/`), et démarre la pile serveur en un seul assemblage
Compose. Chaque application a un nom et un code. Les dépôts, images, commandes et variables gardent leur nom technique.

| Nom | Code | Dépôt | Ancien nom |
|---|---|---|---|
| Argos Portal | `AS-PTL` | [`Argos`](https://github.com/devdownin/Argos) (celui-ci) | portail ARGOS |
| Argos Explorer | `AS-EXP` | [`Kafkaexplorer`](https://github.com/devdownin/Kafkaexplorer) | Kafka Explorer, Kafka SQL Explorer |
| Argos Supervisor | `AS-SUP` | [`Kex-anHarness`](https://github.com/devdownin/Kex-anHarness) | Kex, Kex Agent AI |
| Argos Architect | `AS-ARC` | [`myarchitect`](https://github.com/devdownin/myarchitect) | MyArchitect, MyArchitec |
| Argos RAG | `AS-RAG` | [`SpectraLLM`](https://github.com/devdownin/SpectraLLM) | SpectraLLM, Spectra |
| Argos Pocket | `AS-PKT` | [`kex-pocket`](https://github.com/devdownin/kex-pocket) | Kex Pocket, kex-pocket |

```mermaid
flowchart LR
    R[Dépôts<br/>code + catalog-info.yaml] --> M[Argos Architect<br/>manifeste de supervision]
    M -- manifeste, par commit --> K[Argos Supervisor<br/>conformité]
    E[Argos Explorer<br/>métriques, flux, déploiements] -- MCP, lecture seule --> K
    G[Argos RAG<br/>runbooks et corpus cités] -- MCP, lecture seule --> K
    K -- réconciliation des métriques --> E
    K -- preuves signées --> M
```

1. **Déclarer.** Chaque dépôt porte un `catalog-info.yaml` Backstage standard. L'identité du
   composant y est déclarée, jamais devinée d'un nom de répertoire.
2. **Exporter.** Argos Architect traduit la conception en manifeste de supervision, haché selon la RFC
   8785 : une conception inchangée garde la même empreinte.
3. **Configurer.** Argos Supervisor propose les métriques dont le manifeste a besoin ; un humain valide ; Argos Explorer
   les crée par un point de réconciliation idempotent.
4. **Vérifier.** Argos Supervisor compare l'attendu à l'observé, corrèle les dérives aux déploiements et qualifie
   chaque constat de L0 à L4. Une preuve absente n'est jamais lue comme une faute de conception.
5. **Restituer.** Les constats reviennent à Argos Architect sous forme de preuves signées : la revue
   d'architecture suivante part des faits.

## État

ARGOS se construit à découvert, étape par étape. Chaque étape arrive **désactivée par défaut**.

| Étape | Ce qui tourne aujourd'hui | Où |
|---|---|---|
| Déclarer | Identité du composant dans `catalog-info.yaml`, à toute profondeur d'un monodépôt ; contrat de supervision (topics Kafka, liens de flux, ENF typées, environnements) dans `argos-supervision.yaml` | Argos Architect |
| Suggérer | ENF candidates tirées des seuils de configuration (`propose_nfr_candidates`), à valider par une personne avant d'entrer dans le contrat | Argos Architect |
| Exporter | `myarchitec supervision-manifest` : un manifeste par composant déclaré, empreinte RFC 8785, refus motivé | Argos Architect |
| Publier | `myarchitec publish-manifests` et le workflow réutilisable `supervision-manifest.yml` : export, signature Sigstore sans clé, dépôt immuable, événement « manifeste publié » | Argos Architect, cette pile |
| Recevoir | Manifestes reçus par API, par événement et par rattrapage après un arrêt ; empreinte recalculée, jamais crue | Argos Supervisor |
| Réconcilier l'architecture | Graphe attendu de tous les manifestes en vigueur, incompatibilités nommées (consommateur sans producteur, groupe partagé…) | Argos Supervisor |
| Valider | Une proposition par composant et par commit, approuvée par un ADMIN ou par le propriétaire déclaré du composant, jamais par celui qui l'applique | Argos Supervisor |
| Appliquer | Propositions approuvées appliquées à Argos Explorer en métriques gérées, vérifiées par relecture, reprises sans doublon ; dérive signalée | Argos Supervisor, Argos Explorer |
| Console | Écran *Décisions & approbations* d'Argos Supervisor : approuver, refuser, appliquer ou reprendre une proposition, voir son plan et la dérive | Argos Supervisor |
| Mesurer ARGOS | Métriques `kex_argos_*` : fraîcheur des manifestes, délai d'approbation, issue et délai des réconciliations, dérive | Argos Supervisor |
| Vue Kafka transverse | `myarchitec kafka-landscape` : topics, producteurs, consommateurs et groupes sur plusieurs dépôts | Argos Architect |

Ensuite : la conformité continue, la qualification L0–L4 des constats et les preuves signées renvoyées à
Argos Architect.

[docs/supervision-loop.md](docs/supervision-loop.md) explique comment allumer la boucle.

## Démarrage rapide

Prérequis : Docker avec Compose, et une clé de modèle pour l'agent (OpenRouter, Anthropic, OpenAI, Google Gemini ou Mistral AI — voir [docs/llm-providers.md](docs/llm-providers.md) pour les recettes `.env` prêtes à copier et la vérification).

```bash
git clone https://github.com/devdownin/Argos.git && cd Argos
cp .env.example .env        # renseigner les deux jetons et la clé du modèle
docker compose up -d
```

| Service | Adresse |
|---|---|
| Argos Explorer | http://localhost:8080 |
| Console Argos Supervisor | http://localhost:8081 (clé : `KEX_AGENT_API_KEY`) |
| MCP Argos Architect | http://localhost:8090/mcp |
| Dépôt des manifestes | http://localhost:8095/manifests/ (écriture : `ARGOS_MANIFESTS_TOKEN`) |
| Kafka | localhost:9092 |

La pile tire les images publiées `latest` : rien n'est construit. Fixer les versions dans `.env` pour
une installation reproductible. Argos Architect décrit par défaut le dossier [`examples`](examples) ;
`ARGOS_TARGET` le pointe sur l'un de vos dépôts.

Tout est lié à `127.0.0.1`, et le serveur MCP d'Argos Explorer accepte le clair uniquement parce que la pile
est locale. Ne l'exposez pas telle quelle : voir les notes de sécurité de chaque application.

### Identités de service et alertes

`compose.identity.yml` ajoute Keycloak et remplace les jetons statiques entre les applications par des
jetons de service de courte durée (`client_credentials`). `compose.alerts.yml` ajoute un Alertmanager qui
ouvre des investigations dans Argos Supervisor sous sa propre identité. `compose.prometheus.yml` ajoute
Prometheus (collecte `kex_argos_*`, règles d'alerte dans `stack/prometheus/argos-alerts.yml`, et
contrôle lecture seule des ENF `data_source: prometheus`). Voir [docs/identity.md](docs/identity.md) et
[docs/supervision-loop.md](docs/supervision-loop.md).

### Base de connaissances privée (Argos RAG)

`compose.rag.yml` ajoute [Argos RAG](https://github.com/devdownin/SpectraLLM) (interface sur
`http://localhost:8088`, API et MCP en lecture seule sur `http://localhost:8089/mcp`) depuis les images
Docker Hub publiées, monte les volumes `audit_output` (Argos Architect) et `rag_feedback` (Argos
Supervisor) en lecture seule dans Argos RAG, et active par défaut la synchronisation événementielle
sur `argos.manifests.published`, le retour d'expérience (`POSTMORTEM` `CLOSED` et `RUNBOOK` `APPROVED`)
et le contrôle de fraîcheur documentaire `STALE`/`MISSING` (chacun désactivable dans `.env`).
Renseignez `SPECTRA_API_KEY` dans `.env` (prévoir ~16 Go de RAM et ~4,8 Go de modèles GGUF locaux au
premier démarrage). Voir [docs/rag-sync.md](docs/rag-sync.md) :

```bash
docker compose -f compose.yml -f compose.rag.yml -f compose.prometheus.yml up -d
```

## Exemples

- [`examples/catalog-info.yaml`](examples/catalog-info.yaml) : l'identité d'un composant.
- [`examples/argos-supervision.yaml`](examples/argos-supervision.yaml) : le contrat de supervision que
  l'équipe déclare : topics Kafka, liens de flux, ENF et environnements.
- [`examples/supervision-manifest.json`](examples/supervision-manifest.json) : le manifeste
  qu'Argos Architect exporte de ces deux fichiers. `myarchitec supervision-manifest examples` donne la même
  empreinte.

## Socle d'interface commun

[`ui/`](ui/README.md) réunit ce que les applications partagent à l'écran : jetons, composants, icônes,
messages en anglais et en français, formats d'échange. Chaque application en garde une copie, et
[`check_ui.py`](ui/check_ui.py) échoue quand une copie est modifiée.

## Licence

GPL-3.0, [`ui/`](ui/README.md) compris. Chaque application garde sa propre licence.

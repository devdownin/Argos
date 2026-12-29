<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/argos-logo-dark.svg">
  <img src="ui/dist/brand/argos-logo.svg" alt="ARGOS" width="320">
</picture>

# ARGOS Portal (`AS-PTL`)

### Le portail unifié et point d'entrée de la suite ARGOS

**Comprendre les systèmes. Anticiper les incidents. Maîtriser la complexité.**

[![Stack & Contracts](https://github.com/devdownin/Argos/actions/workflows/stack.yml/badge.svg)](https://github.com/devdownin/Argos/actions/workflows/stack.yml)
[![UI Base](https://github.com/devdownin/Argos/actions/workflows/ui.yml/badge.svg)](https://github.com/devdownin/Argos/actions/workflows/ui.yml)
[![Pages](https://github.com/devdownin/Argos/actions/workflows/static.yml/badge.svg)](https://devdownin.github.io/Argos/)
[![Licence : GPL v3](https://img.shields.io/badge/License-GPLv3-0866C6.svg)](LICENSE)
[![Suite : 6 Apps](https://img.shields.io/badge/Suite_ARGOS-6_Applications-071B3A.svg)](#écosystème-argos)

[Site](https://devdownin.github.io/Argos/) · [Présentation produit](#présentation-produit) · [Écosystème ARGOS](#écosystème-argos) · [Architecture](#vue-darchitecture) · [Démarrage rapide](#démarrage-rapide) · [Feuille de route](#feuille-de-route) · [Documentation](#documentation) · [English](README.md)

</div>

---

## Présentation produit

**ARGOS** est une suite logicielle open source dédiée à **l'observabilité opérationnelle, à la supervision de la conception à l'exécution et à la compréhension architecturale** des systèmes d'information distribués.

Sa promesse centrale est directe : **vérifier que ce qui tourne en production correspond à ce que l'architecture avait prévu — et le démontrer preuves à l'appui.**

**ARGOS Portal (`AS-PTL`)** est le **point d'entrée et le socle d'assemblage** de la suite ARGOS. Ce dépôt réunit :

- **La vitrine unifiée de la suite** et le portail public ([devdownin.github.io/Argos](https://devdownin.github.io/Argos/)).
- **Les contrats canoniques inter-applications** ([`contracts/`](contracts/README.md)) qui garantissent l'interopérabilité entre conception, observation, supervision et connaissance.
- **Le socle d'interface partagé** ([`ui/`](ui/README.md)) assurant la cohérence visuelle, l'accessibilité et l'identité de marque commune à toutes les applications ARGOS.
- **L'assemblage Docker Compose modulaire** ([`compose.yml`](compose.yml) et ses surcouches) pour démarrer la pile serveur ARGOS complète, avec identités de service OIDC, ingestion Alertmanager, contrôles Prometheus et RAG privé local en option.

---

> Ce dépôt est le seul endroit où la suite est présentée dans son ensemble. Le README de chaque application présente son propre produit, et chacune fonctionne sans les autres.

---

## Le défi

Les environnements distribués modernes — microservices, applications Java et .NET, Kubernetes, cloud hybride et flux événementiels Kafka — souffrent d'une rupture structurelle :

- **L'architecture et l'exploitation vivent dans deux mondes séparés.** Les dossiers d'architecture nomment les services, les topics Kafka, les flux métier et les exigences non fonctionnelles (*« p95 sous 2 s de la commande à la facture »*), tandis que la supervision est configurée à la main ailleurs et dérive silencieusement.
- **Les signaux se multiplient sans contexte partagé.** Métriques, logs, alertes, schémas et runbooks sont dispersés dans des outils spécialisés ; lors d'un incident, les équipes perdent un temps précieux à déterminer si le système s'est écarté de sa conception ou si la conception est obsolète.
- **L'automatisation manque de gouvernance.** Les équipes veulent accélérer le diagnostic grâce à l'IA, sans pour autant laisser un agent deviner des faits ou modifier la production sans preuves vérifiables ni validation humaine.

---

## Vision produit

**Philosophie ARGOS : Comprendre les systèmes. Anticiper les incidents. Maîtriser la complexité.**

ARGOS est conçu comme une **suite intégrée, modulaire et extensible** où chaque application conserve toute son autonomie tout en partageant un contrat opérationnel commun :

1. **Partir de la conception vérifiée.** L'identité des composants (`catalog-info.yaml`) et les contrats de supervision (`argos-supervision.yaml`) sont déclarés dans les dépôts sources — jamais devinés à partir d'un nom de répertoire.
2. **Déduire la supervision au lieu de la ressaisir.** Les propositions de métriques sont générées depuis des manifestes canoniques et réconciliées sans ressaisie manuelle.
3. **Garder l'humain aux commandes.** Chaque changement de configuration et chaque action opérationnelle passe par une validation humaine explicite, une séparation des rôles et un journal d'audit chaîné.
4. **Ne jamais confondre absence de mesure et conformité.** Un état illisible vaut `UNKNOWN`, une mesure absente ne vaut jamais `0`, et chaque constat cite ses preuves.
5. **Fermer la boucle avec la connaissance opérationnelle.** Les dossiers d'architecture alimentent le RAG privé local lors des enquêtes, tandis que les post-mortems clos et runbooks approuvés enrichissent en retour la base de connaissances.

---

## Capacités clés

| Capacité | Ce qu'apporte ARGOS Portal (`AS-PTL`) |
|---|---|
| **Pile multi-applications clé en main** | Démarre Kafka 4.4 (KRaft), Argos Explorer, Argos Architect MCP, Argos Supervisor et un dépôt immuable de manifestes depuis les images publiées en une commande `docker compose up -d`. |
| **Surcouches composables sécurité & observabilité** | Surcouches Compose opt-in : identités de service Keycloak OIDC (`compose.identity.yml`), webhooks Alertmanager (`compose.alerts.yml`), collecte Prometheus & contrôle d'ENF (`compose.prometheus.yml`) et RAG privé 100 % local (`compose.rag.yml`). |
| **Contrats canoniques d'interopérabilité** | Publie et valide en CI les schémas JSON et vecteurs de hachage partagés ([`contracts/`](contracts/README.md)) : manifestes de supervision (RFC 8785 JCS), vocabulaire fermé Prometheus, frontmatter RAG (`argos-rag-doc/v1`) et taxonomie de retours opérateurs. |
| **Système de design & charte partagés** | Maintient le socle UI sans framework ([`ui/`](ui/README.md), contraste WCAG AA vérifié) : jetons, icônes, polices, messages FR/EN, logos SVG et vérificateur de copies (`check_ui.py`). |
| **Flexibilité multi-fournisseurs LLM** | Recettes `.env` prêtes à l'emploi pour OpenRouter, Anthropic, OpenAI, Google Gemini, Mistral AI et moteurs locaux compatibles OpenAI (Ollama, vLLM, `llama.cpp`, Argos RAG). |

---

## Cas d'usage

- **Déployer l'environnement complet d'évaluation ARGOS en quelques minutes** — Les équipes d'architecture, plateforme et SRE lancent Explorer, Architect, Supervisor, Kafka et le dépôt de manifestes sur un poste sans aucune compilation locale.
- **Valider les contrats de supervision conception-exécution** — Les équipes s'appuient sur les exemples fournis (`examples/catalog-info.yaml`, `examples/argos-supervision.yaml`, `examples/supervision-manifest.json`) pour vérifier le hachage RFC 8785, les approbations et la réconciliation de métriques.
- **Évaluer une authentification inter-services sans secrets statiques** — Les équipes sécurité combinent `compose.identity.yml` et `compose.alerts.yml` pour remplacer les jetons statiques par des jetons Keycloak OAuth 2.1 `client_credentials` à courte durée de vie.
- **Relier la documentation d'architecture au diagnostic d'incident** — Les équipes plateforme activent `compose.rag.yml` afin que les exports Markdown d'Argos Architect et les post-mortems/runbooks d'Argos Supervisor alimentent automatiquement la recherche hybride et les alertes de fraîcheur d'Argos RAG.

---

## Pourquoi ARGOS

ARGOS ne prétend **pas** remplacer les outils d'infrastructure spécialisés déjà en place tels que **Prometheus**, **Alertmanager**, **Grafana**, **Backstage** ou **ELK**. Il les **complète et les relie** en apportant une vision architecturale et opérationnelle transversale :

- **Avec Backstage et Git :** ARGOS réutilise le standard `catalog-info.yaml` plutôt que d'imposer un nouvel annuaire propriétaire.
- **Avec Prometheus et Alertmanager :** ARGOS collecte, interroge en lecture seule, normalise et corrèle alertes et métriques via Argos Supervisor et son service d'intégration **AMIS**, en rattachant les signaux aux ENF d'architecture.
- **Avec Kafka et Flink :** Argos Explorer apporte l'exploration SQL, le traçage et l'accès MCP en lecture seule sans installation côté brokers.
- **Avec les modèles d'IA :** Chaque appel IA est ancré sur des outils déterministes, des serveurs MCP en lecture seule, un RAG local privé et une gouvernance humaine stricte.

### Périmètre — Ce que fait et ne fait pas ARGOS Portal (`AS-PTL`)

| ARGOS Portal (`AS-PTL`) **fait** | ARGOS Portal (`AS-PTL`) **ne fait pas** |
|---|---|
| Présenter les six applications ARGOS et héberger le portail public (`site/`) | Exécuter un serveur backend reverse-proxy ou un portail SSO centralisé (chaque application sert sa propre interface/API ; Keycloak dans `compose.identity.yml` est une surcouche d'identité de dev) |
| Maintenir les schémas JSON canoniques et vecteurs de hachage (`contracts/`) | Réaliser l'analyse statique de code ou les audits d'architecture (rôle d'**Argos Architect**) |
| Maintenir le socle UI partagé et les éléments de marque (`ui/`) | Interroger des topics Kafka ou exécuter Flink SQL (rôle d'**Argos Explorer**) |
| Assembler et valider en CI la pile Docker Compose multi-surcouches | Exécuter les enquêtes IA, l'ingestion AMIS ou les validations humaines (rôle d'**Argos Supervisor** & **Argos Pocket**) |
| Documenter les flux inter-applications (`docs/`, `ROADMAP.md`, `BRAND-GUIDELINES.md`) | Indexer des documents ou fine-tuner des modèles locaux (rôle d'**Argos RAG**) |

---

## Écosystème ARGOS

Chaque application ARGOS est un produit open source autonome qui fonctionne seul et démultiplie sa valeur au sein de la suite. Les dépôts, images, commandes et variables conservent leurs identifiants techniques.

| Application | Code | Positionnement | Rôle dans la suite | Liens |
|---|---|---|---|---|
| **Argos Portal** *(ce dépôt)* | `AS-PTL` | *The Unified Operations Portal* | Point d'entrée, socle UI partagé (`ui/`), contrats canoniques (`contracts/`) et assemblage Docker Compose | [Site](https://devdownin.github.io/Argos/) · [Dépôt](https://github.com/devdownin/Argos) |
| **Argos Architect** | `AS-ARC` | *Understand Your System Architecture* | Analyse statique déterministe (Java, .NET, Python, TypeScript), dossiers vivants (DAT/DAA/DEX/CAT), graphe AKM v2, serveur MCP et export du manifeste de supervision | [Site](https://devdownin.github.io/myarchitect/) · [Dépôt](https://github.com/devdownin/myarchitect) |
| **Argos Explorer** | `AS-EXP` | *Explore. Investigate. Understand.* | Observation Kafka, Flink SQL embarqué, traçage Stream Flow, inférence du modèle de données, Strata 3D, prévisions TimesFM et serveur MCP en lecture seule | [Site](https://devdownin.github.io/Kafkaexplorer/) · [Dépôt](https://github.com/devdownin/Kafkaexplorer) |
| **Argos Supervisor** | `AS-SUP` | *Monitor. Detect. Correlate. Act.* | Agent IA de supervision gouverné par des humains, moteur d'enquêtes AIOps, MCP/A2A v1.0.1, réconciliation des manifestes et module d'intégration **AMIS** intégré | [Site](https://devdownin.github.io/Kex-anHarness/) · [Dépôt](https://github.com/devdownin/Kex-anHarness) |
| **Argos RAG** | `AS-RAG` | *Connaissance opérationnelle privée et citée* | RAG hybride 100 % local avec sources citées, fine-tuning QLoRA/DPO en GGUF, passerelle OpenAI gouvernée et serveur MCP en lecture seule | [Site](https://devdownin.github.io/SpectraLLM/) · [Dépôt](https://github.com/devdownin/SpectraLLM) |
| **Argos Pocket** | `AS-PKT` | *Cockpit mobile SRE* | Client natif Android 15+ pour Argos Supervisor (REST & A2A v1.0) avec garde biométrique et zéro logique d'agent embarquée | [Site](https://devdownin.github.io/kex-pocket/) · [Dépôt](https://github.com/devdownin/kex-pocket) |

> **À propos d'AMIS (Monitoring Integration Service) :** **AMIS** n'est **pas** une application utilisateur distincte ni un dépôt séparé. C'est une brique d'intégration technique opt-in intégrée dans **Argos Supervisor** (`AS-SUP`, paquet `amis/`) assurant le Pull multi-Prometheus (`PromqlGuard`), le Push Alertmanager/webhooks, la réconciliation Push/Pull, la normalisation déclarative RE2/J et une outbox shardée.

---

## Vue d'architecture

Le schéma ci-dessous ne représente que les **intégrations réellement implémentées** dans la suite (flèches pleines) et distingue explicitement les flux **planifiés** (flèches pointillées). Voir [`docs/architecture.md`](docs/architecture.md) pour la référence complète.

```mermaid
flowchart LR
    subgraph Sources["Systèmes externes & dépôts sources"]
        Repos["Dépôts Git<br/>code + catalog-info.yaml<br/>+ argos-supervision.yaml"]
        Kafka["Apache Kafka 4.4<br/>topics &amp; argos.manifests.published"]
        Prom["Prometheus &amp;<br/>Alertmanager"]
        IdP["Keycloak OIDC<br/>(surcouche optionnelle)"]
    end

    subgraph Suite["Suite ARGOS (assemblée par Argos Portal — AS-PTL)"]
        ARC["Argos Architect (AS-ARC)<br/>Analyse statique, dossiers,<br/>MCP &amp; export manifeste"]
        MRepo["Dépôt des manifestes<br/>(HTTP PUT immuable)"]
        EXP["Argos Explorer (AS-EXP)<br/>Flink SQL, traçage, métriques,<br/>MCP lecture seule"]
        SUP["Argos Supervisor (AS-SUP)<br/>Supervision IA, enquêtes,<br/>propositions &amp; intégration AMIS"]
        RAG["Argos RAG (AS-RAG)<br/>RAG hybride local, GGUF,<br/>MCP lecture seule &amp; passerelle /v1"]
        PKT["Argos Pocket (AS-PKT)<br/>Cockpit mobile Android 15+"]
    end

    Repos --> ARC
    ARC -- "manifeste RFC 8785 + Sigstore" --> MRepo
    ARC -- "export argos-rag-doc/v1" --> RAG
    MRepo -- "rattrapage / API" --> SUP
    Kafka -- "événements manifeste publié" --> SUP
    Kafka -- "synchronisation manifestes" --> RAG
    Kafka <--> EXP
    EXP -- "MCP lecture seule" --> SUP
    SUP -- "réconciliation métriques approuvées" --> EXP
    ARC -- "MCP lecture seule &amp; skills" --> SUP
    RAG -- "MCP lecture seule &amp; fraîcheur" --> SUP
    SUP -- "post-mortems CLOSED &amp; runbooks" --> RAG
    Prom -- "webhooks / PromQL lecture seule (AMIS)" --> SUP
    Prom -. "collecte /actuator/prometheus" .- EXP
    Prom -. "collecte /actuator/prometheus" .- SUP
    PKT -- "REST &amp; A2A v1.0" --> SUP
    IdP -. "OAuth 2.1 client_credentials" .- SUP
    SUP -. "preuves signées (Planifié)" .-> ARC
```

### Fonctionnement de la boucle conception-exécution

1. **Déclarer** — Chaque dépôt porte un `catalog-info.yaml` Backstage standard (identité, système, propriétaire) et un contrat `argos-supervision.yaml` (topics Kafka, liens de flux, ENF typées, environnements).
2. **Exporter et publier** — Argos Architect exporte un manifeste canonique haché selon RFC 8785 (`myarchitec supervision-manifest`), le publie vers le dépôt immuable (`myarchitec publish-manifests` / workflow CI réutilisable) et émet un événement Kafka `argos.manifests.published`.
3. **Réconcilier et approuver** — Argos Supervisor recalcule l'empreinte, assemble le graphe d'architecture attendu (en nommant les incompatibilités), génère une proposition par composant et par commit, et exige l'approbation d'un `ADMIN` ou du propriétaire déclaré (jamais de l'exécutant).
4. **Appliquer et surveiller** — Les propositions approuvées sont appliquées via l'endpoint idempotent d'Argos Explorer, vérifiées par relecture et suivies en dérive aux côtés des vérifications ENF Prometheus en lecture seule et de l'ingestion AMIS.
5. **Enquêter et capitaliser** — Lors d'un incident, Argos Supervisor corrèle alertes, déploiements, observations MCP Explorer et dossiers d'architecture cités d'Argos RAG (`DEX`, `DAT`, `PR_IMPACT`), puis exporte les post-mortems clos et runbooks approuvés vers Argos RAG.

---

## Identité visuelle & ressources graphiques

ARGOS Portal héberge les marques officielles et jetons UI partagés dans [`ui/dist/brand/`](ui/dist/brand/) (repris dans [`site/brand/`](site/brand/) pour le portail). Les six applications partagent le bleu marine ARGOS Dark Navy (`#071B3A`) avec une couleur d'identité propre :

| Portal (`AS-PTL`) | Architect (`AS-ARC`) | Explorer (`AS-EXP`) | Supervisor (`AS-SUP`) | RAG (`AS-RAG`) | Pocket (`AS-PKT`) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/portal-dark.svg"><img src="ui/dist/brand/portal.svg" alt="Argos Portal" width="56"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/architect-dark.svg"><img src="ui/dist/brand/architect.svg" alt="Argos Architect" width="56"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/explorer-dark.svg"><img src="ui/dist/brand/explorer.svg" alt="Argos Explorer" width="56"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/supervisor-dark.svg"><img src="ui/dist/brand/supervisor.svg" alt="Argos Supervisor" width="56"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/rag-dark.svg"><img src="ui/dist/brand/rag.svg" alt="Argos RAG" width="56"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/pocket-dark.svg"><img src="ui/dist/brand/pocket.svg" alt="Argos Pocket" width="56"></picture> |
| `#0866C6` | `#00B4D8` | `#008BF8` | `#F38D18` | `#6D4AFF` | `#9D2466` |

> Les captures réelles des interfaces sont publiées dans chaque dépôt produit ([Argos Architect](https://github.com/devdownin/myarchitect/blob/main/README.fr.md), [Argos Explorer](https://github.com/devdownin/Kafkaexplorer/blob/main/README.fr.md), [Argos Supervisor](https://github.com/devdownin/Kex-anHarness/blob/main/README.fr.md), [Argos RAG](https://github.com/devdownin/SpectraLLM/blob/main/README.fr.md), [Argos Pocket](https://github.com/devdownin/kex-pocket/blob/main/README.fr.md)). Voir [`BRAND-GUIDELINES.md`](BRAND-GUIDELINES.md) pour la charte complète.

---

## Démarrage rapide

### Prérequis

- **Docker Engine** avec **Docker Compose v2**
- Une clé d'API LLM pour Argos Supervisor (OpenRouter, Anthropic, OpenAI, Google Gemini ou Mistral AI — voir [`docs/llm-providers.md`](docs/llm-providers.md) pour les recettes `.env` et les moteurs locaux)
- Pour la surcouche optionnelle `compose.rag.yml` : ~16 Go de RAM et ~4,8 Go d'espace disque pour les modèles GGUF locaux au premier démarrage

### Démarrer la pile de base

```bash
git clone https://github.com/devdownin/Argos.git && cd Argos
cp .env.example .env        # renseigner EXPLORER_MCP_AUTH_TOKEN, MYARCHITECT_MCP_AUTH_TOKEN, KEX_AGENT_API_KEY et la clé LLM
docker compose up -d
```

La pile tire les images publiées (`latest` par défaut ; figez les tags dans `.env` pour un déploiement reproductible). Par défaut, Argos Architect décrit le dossier [`examples/`](examples/) ; pointez `ARGOS_TARGET` vers l'un de vos dépôts pour l'analyser.

### Services & ports

Tous les ports hôtes sont liés par défaut à `${BIND_ADDR:-127.0.0.1}`.

| Service | Fichier Compose | Adresse locale | Notes |
|---|---|---|---|
| **Argos Explorer** | `compose.yml` | `http://localhost:8080` | Interface Kafka, Flink SQL & MCP lecture seule (`/mcp`) |
| **Argos Supervisor** | `compose.yml` | `http://localhost:8081` | Centre d'opérations & API REST/A2A (clé : `KEX_AGENT_API_KEY`) |
| **Argos Architect MCP** | `compose.yml` | `http://localhost:8090/mcp` | MCP lecture seule & galerie de livrables (`/reports/`) |
| **Dépôt des manifestes** | `compose.yml` | `http://localhost:8095/manifests/` | Dépôt WebDAV PUT immuable (écriture : `ARGOS_MANIFESTS_TOKEN`) |
| **Apache Kafka (KRaft)** | `compose.yml` | `localhost:9092` | Broker (`kafka:29092` dans Compose) + `argos.manifests.published` |
| **Keycloak OIDC** | `compose.identity.yml` | `http://localhost:8180` | Realm dev `argos` (`client_credentials`, jetons 5 min) |
| **Prometheus** | `compose.prometheus.yml` | `http://localhost:9090` | Collecte `kex` & `explorer`, 7 règles dans `stack/prometheus/argos-alerts.yml` |
| **Alertmanager** | `compose.alerts.yml` | `http://localhost:9093` | Ouvre des enquêtes dans Argos Supervisor via OIDC |
| **Interface Argos RAG** | `compose.rag.yml` | `http://localhost:8088` | Interface RAG documentaire privé & fine-tuning |
| **API & MCP Argos RAG** | `compose.rag.yml` | `http://localhost:8089/mcp` | MCP lecture seule & passerelle OpenAI (`/v1`, clé : `SPECTRA_API_KEY`) |

> **Note de sécurité :** Les réglages locaux lient les ports à `127.0.0.1` et autorisent MCP en clair dans le réseau local Compose. N'exposez pas cette pile telle quelle sur un réseau non fiable ; consultez les notes de sécurité de chaque application et [`docs/identity.md`](docs/identity.md).

---

## Configuration & intégration

### Surcouches composables

Combinez les surcouches selon votre besoin :

```bash
# 1. Identités de service (Keycloak OIDC) + ingestion d'alertes Alertmanager
docker compose -f compose.yml -f compose.identity.yml -f compose.alerts.yml up -d

# 2. Base de connaissances privée (Argos RAG) + contrôle d'ENF & alertes Prometheus
docker compose -f compose.yml -f compose.rag.yml -f compose.prometheus.yml up -d

# 3. Pile complète (OIDC + Alertes + Prometheus + RAG privé)
docker compose -f compose.yml -f compose.identity.yml -f compose.alerts.yml -f compose.prometheus.yml -f compose.rag.yml up -d
```

- **Activation de la boucle de supervision :** Chaque étape arrive **désactivée par défaut**. Suivez [`docs/supervision-loop.md`](docs/supervision-loop.md) pour activer la réception des manifestes, la réconciliation d'architecture, les propositions et la synchronisation vers Explorer. *(Note : comme documenté dans ce guide, la boucle complète n'a pas encore été rejouée de bout en bout sur la pile de démarrage.)*
- **Réponses plus riches, actives par défaut ici :** Argos Supervisor montre les résultats d'outils en tableaux et en courbes sous ses réponses, avec des liens vers Argos Explorer. Renseignez `KEX_UI_A2UI_EXPLORER_BASE_URL` si Explorer n'est pas sur `localhost`, ou `KEX_UI_A2UI_ENABLED=false` pour du texte seul.
- **Boucle de connaissance RAG :** [`docs/rag-sync.md`](docs/rag-sync.md) détaille `myarchitec rag-export`, la synchronisation sur `argos.manifests.published`, le retour d'expérience post-mortem/runbook et les alertes de fraîcheur `STALE`/`MISSING`.
- **Exemples de référence :**
  - [`examples/catalog-info.yaml`](examples/catalog-info.yaml) — identité d'un composant (`order-service`).
  - [`examples/argos-supervision.yaml`](examples/argos-supervision.yaml) — topics Kafka, liens de flux, ENF typées et environnements déclarés.
  - [`examples/supervision-manifest.json`](examples/supervision-manifest.json) — manifeste déterministe exporté par `myarchitec supervision-manifest examples`.

---

## Socle technique

| Couche | Technologies dans `devdownin/Argos` |
|---|---|
| **Orchestration** | Docker Compose v2 (`compose.yml`, `compose.identity.yml`, `compose.alerts.yml`, `compose.prometheus.yml`, `compose.rag.yml`) |
| **Contrats canoniques** | JSON Schema Draft 2020-12 (`contracts/`), vecteurs SHA-256 RFC 8785 JCS, schéma frontmatter YAML (`argos-rag-doc/v1`) |
| **Socle UI partagé** | Variables CSS sans framework (`ui/tokens.json` → `ui/dist/argos.css`), SVG standards, icônes Lucide, polices Inter & JetBrains Mono, build & vérificateur Python (`ui/build.py`, `ui/check_ui.py`) |
| **Services d'infrastructure** | Apache Kafka `4.4.0` (KRaft), Nginx (`stable-alpine`), Keycloak `26.8.2` (surcouche dev), Prometheus `v3.2.1`, Alertmanager, Qdrant `v1.21.0`, serveur `llama.cpp` |
| **Validation CI** | Suite Python 3 (`scripts/validate-stack.py`, `ui/tests/test_ui.py`) & GitHub Actions |

---

## Feuille de route

ARGOS se construit à découvert, étape par étape. Chaque nouvelle capacité d'automatisation arrive **désactivée par défaut**. Voir la feuille de route complète de la suite dans [`ROADMAP.md`](ROADMAP.md).

| Statut | Jalon | Périmètre |
|---|---|---|
| **Implémenté** | **Déclaration de composants & suggestions d'ENF** | `catalog-info.yaml`, `argos-supervision.yaml`, `propose_nfr_candidates`, `kafka-landscape` (Argos Architect) |
| **Implémenté** | **Export & publication de manifestes canoniques** | `supervision-manifest` (RFC 8785 JCS), `publish-manifests`, workflow CI Sigstore sans clé, dépôt immuable & événement Kafka (Architect, Portal) |
| **Implémenté** | **Réception, graphe attendu & propositions** | Ingestion API/événement/rattrapage, vérification d'empreinte, 5 types d'incompatibilités, machine à états des propositions ADMIN/propriétaire (Supervisor) |
| **Implémenté** | **Synchronisation des métriques & dérive** | Application idempotente vers Argos Explorer, vérification par relecture, signalement de dérive, métriques `kex_argos_*` & 7 règles Prometheus (Supervisor, Explorer, Portal) |
| **Implémenté** | **Identités OIDC & ingestion Alertmanager** | Surcouche Keycloak `client_credentials` (`compose.identity.yml`) et webhook d'enquêtes Alertmanager (`compose.alerts.yml`) |
| **Implémenté** | **ENF Prometheus & socle AMIS v3.0** | Évaluation lecture seule du vocabulaire fermé (10 métriques) et socle AMIS multi-Prometheus Pull / Push webhooks / normalisation RE2/J (Supervisor, Portal) |
| **Implémenté** | **Boucle bidirectionnelle Argos RAG** | Export `argos-rag-doc/v1`, synchronisation Kafka, retour d'expérience `CLOSED`/`APPROVED`, contrôle de fraîcheur `STALE`/`MISSING` (Architect, RAG, Supervisor, Portal) |
| **En cours** | **Rejeu bout-en-bout & états métriques gérées** | Rejeu complet sur la pile de démarrage, automatisation `UNAVAILABLE`/`SOURCE_LOST`, benchmarks d'enquêtes SRE |
| **Planifié** | **Conformité continue & qualification L0–L4** | Vérification continue attendu/observé corrélée aux déploiements avec qualification des constats L0–L4 (Supervisor) |
| **Planifié** | **Retour de preuves signées vers Argos Architect** | Renvoi de constats d'exécution signés Ed25519 vers Argos Architect pour partir des faits en revue d'architecture (Supervisor → Architect) |
| **À l'étude** | **Coquille web unifiée & observabilité étendue** | Navigation inter-applications bâtie sur `ui/`, nouveaux connecteurs télémétrie/CMDB, OIDC pour les derniers jetons statiques |

---

## Documentation

| Document | Contenu | Langue |
|---|---|---|
| [`docs/architecture.md`](docs/architecture.md) | Architecture globale de la suite ARGOS, flux de données, rôle d'AMIS et limites | EN |
| [`ROADMAP.md`](ROADMAP.md) | Feuille de route globale de la suite (Implemented / In Progress / Planned / Under Consideration) | EN |
| [`BRAND-GUIDELINES.md`](BRAND-GUIDELINES.md) | Identité visuelle officielle ARGOS, jetons couleur, logos et règles éditoriales | EN |
| [`argos.md`](argos.md) | Présentation synthétique des six applications ARGOS | FR |
| [`docs/concepts.md`](docs/concepts.md) | Notions partagées : identité, manifestes, ENF, propositions, conflits, dérive | FR |
| [`docs/supervision-loop.md`](docs/supervision-loop.md) | Activation pas à pas de la boucle de supervision conception-exécution | FR |
| [`docs/identity.md`](docs/identity.md) | Identités de service Keycloak OIDC (`compose.identity.yml`) & Alertmanager (`compose.alerts.yml`) | EN |
| [`docs/rag-sync.md`](docs/rag-sync.md) | Synchronisation Argos RAG, export `argos-rag-doc/v1`, retour d'expérience et fraîcheur | FR |
| [`docs/llm-providers.md`](docs/llm-providers.md) | Recettes `.env` pour OpenRouter, Anthropic, OpenAI, Gemini, Mistral & moteurs locaux | FR |
| [`contracts/README.md`](contracts/README.md) | Schémas JSON canoniques et vecteurs RFC 8785 | EN |
| [`ui/README.md`](ui/README.md) | Socle UI partagé, jetons, accessibilité et `check_ui.py` | EN |

---

## Contribuer

Les contributions sur les surcouches Compose, les contrats canoniques, le socle UI partagé et la documentation sont bienvenues :

1. Valider les surcouches et contrats localement avant d'ouvrir une PR :
   ```bash
   python3 scripts/validate-stack.py
   ```
2. Valider le socle UI et la parité des logos si `ui/` ou `site/brand/` sont modifiés :
   ```bash
   python3 ui/build.py --check
   python3 -m unittest discover -s ui/tests
   ```
3. Ne jamais modifier directement les copies `ui/` dans les applications clientes — faites évoluer la source ici puis synchronisez via [`ui/check_ui.py`](ui/check_ui.py).

---

## Licence & statut du projet

- **Statut :** Développement open source actif. Les surcouches Compose, contrats canoniques, socle UI (`ui/` v1.1.0) et briques de la boucle de supervision sont implémentés et vérifiés en CI ; la conformité continue L0–L4 et le retour de preuves signées sont planifiés.
- **Licence :** [GNU General Public License v3.0](LICENSE) (`GPL-3.0`), [`ui/`](ui/README.md) compris. Chaque application de la suite conserve sa propre licence (GPL-3.0 ou AGPL-3.0).

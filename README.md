<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/argos-logo-dark.svg">
  <img src="ui/dist/brand/argos-logo.svg" alt="ARGOS" width="320">
</picture>

# ARGOS Portal (`AS-PTL`)

### The Unified Operations Portal & Entry Point of the ARGOS Suite

**Understand systems. Anticipate incidents. Master complexity.**

[![Stack & Contracts](https://github.com/devdownin/Argos/actions/workflows/stack.yml/badge.svg)](https://github.com/devdownin/Argos/actions/workflows/stack.yml)
[![UI Base](https://github.com/devdownin/Argos/actions/workflows/ui.yml/badge.svg)](https://github.com/devdownin/Argos/actions/workflows/ui.yml)
[![Pages](https://github.com/devdownin/Argos/actions/workflows/static.yml/badge.svg)](https://devdownin.github.io/Argos/)
[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-0866C6.svg)](LICENSE)
[![Suite: 6 Apps](https://img.shields.io/badge/ARGOS_Suite-6_Applications-071B3A.svg)](#argos-ecosystem)

[Website](https://devdownin.github.io/Argos/) · [Product Overview](#product-overview) · [ARGOS Ecosystem](#argos-ecosystem) · [Architecture](#architecture-overview) · [Quick Start](#quick-start) · [Roadmap](#roadmap) · [Documentation](#documentation) · [Français](README.fr.md)

</div>

---

## Product Overview

**ARGOS** is an open-source software suite dedicated to **operational observability, design-to-runtime supervision, and architectural understanding** for distributed information systems.

Its core promise is direct: **verify that what runs in production matches what the architecture intended — and prove it with traceable evidence.**

**ARGOS Portal (`AS-PTL`)** is the **entry point and assembly hub** of the ARGOS suite. This repository brings together:

- **The unified product showcase** and public portal landing site ([devdownin.github.io/Argos](https://devdownin.github.io/Argos/)).
- **The canonical cross-application contracts** ([`contracts/`](contracts/README.md)) that guarantee interoperability across architecture, observation, supervision, and knowledge.
- **The shared UI design system** ([`ui/`](ui/README.md)) ensuring visual consistency, accessibility, and shared brand identity across every ARGOS application.
- **The modular Docker Compose assembly** ([`compose.yml`](compose.yml) and overlays) to run the full ARGOS server stack locally or as a reference deployment architecture, with optional OIDC service identities, Alertmanager ingestion, Prometheus compliance checks, and private local RAG.

---

> This repository is the one place where the suite is presented as a whole. Each application's own README presents that product, and each one works without the others.

---

## The Challenge

Modern distributed environments — microservices, Java and .NET workloads, Kubernetes clusters, hybrid cloud topologies, and event-driven Kafka backbones — suffer from a structural disconnect:

- **Architecture and operations live in separate worlds.** Architecture dossiers name the services, Kafka topics, business flows, and non-functional requirements (*"p95 under 2 s from order to invoice"*), while monitoring is configured manually elsewhere and silently drifts.
- **Signals multiply without shared context.** Metrics, logs, alerts, schemas, and runbooks are scattered across specialized tools; during an incident, teams lose critical time deciding whether the system drifted from its design or the design itself is outdated.
- **Automation lacks governance.** Teams want faster triage and AI-assisted diagnostics, yet cannot let an autonomous tool guess facts or mutate production without verifiable evidence and human approval.

---

## Product Vision

**ARGOS Philosophy: Understand systems. Anticipate incidents. Master complexity.**

ARGOS is built as an **integrated, modular, extensible suite** where every application excels independently while sharing a common operational contract:

1. **Start from verified design.** Component identities (`catalog-info.yaml`) and supervision contracts (`argos-supervision.yaml`) are declared in source repositories — never guessed from folder names.
2. **Derive monitoring instead of re-keying it.** Supervision proposals are generated from canonical manifests and reconciled into observable metrics without manual duplication.
3. **Keep humans in command.** Every configuration change and operational action passes through explicit human approval, role separation, and tamper-evident audit trails.
4. **Never confuse missing data with compliance.** Unreadable state is `UNKNOWN`, an absent measurement is never `0`, and every finding cites concrete evidence.
5. **Close the loop with operational knowledge.** Architecture dossiers feed private local RAG for incident investigations, while closed post-mortems and approved runbooks flow back into the knowledge base.

---

## Key Capabilities

| Capability | What ARGOS Portal (`AS-PTL`) delivers |
|---|---|
| **Turnkey Multi-App Stack** | Launches Kafka 4.4 (KRaft), Argos Explorer, Argos Architect MCP, Argos Supervisor, and an immutable Manifest Repository from published container images with a single `docker compose up -d`. |
| **Composable Security & Observability Overlays** | Opt-in Compose overlays add Keycloak OIDC service identities (`compose.identity.yml`), Alertmanager investigation webhooks (`compose.alerts.yml`), Prometheus scraping & ENF checks (`compose.prometheus.yml`), and 100% local private RAG (`compose.rag.yml`). |
| **Canonical Interoperability Contracts** | Publishes and CI-validates the shared JSON Schemas and hash test vectors ([`contracts/`](contracts/README.md)) for supervision manifests (RFC 8785 JCS), closed Prometheus NFR vocabulary, RAG document frontmatter (`argos-rag-doc/v1`), and operator rejection feedback. |
| **Unified Design System & Brand Base** | Maintains the framework-free shared UI base ([`ui/`](ui/README.md), WCAG AA contrast verified) — tokens, icons, fonts, EN/FR messages, brand SVGs, and lockfile verification (`check_ui.py`) distributed across all ARGOS apps. |
| **Multi-Provider LLM Flexibility** | Ready-to-use `.env` wiring across OpenRouter, Anthropic, OpenAI, Google Gemini, Mistral AI, and local OpenAI-compatible engines (Ollama, vLLM, `llama.cpp`, Argos RAG). |

---

## Use Cases

- **Standing up the full ARGOS evaluation environment in minutes** — Architecture, platform, and SRE teams launch Explorer, Architect, Supervisor, Kafka, and the manifest repository on one workstation with zero local builds.
- **Validating design-to-runtime supervision contracts** — Teams use the reference examples (`examples/catalog-info.yaml`, `examples/argos-supervision.yaml`, `examples/supervision-manifest.json`) to verify deterministic RFC 8785 manifest generation, approval workflows, and metric reconciliation.
- **Evaluating zero-static-secret service-to-service trust** — Security engineers layer `compose.identity.yml` and `compose.alerts.yml` to replace static bearer tokens with short-lived Keycloak OAuth 2.1 `client_credentials` tokens across Explorer, Architect, Supervisor, and Alertmanager.
- **Connecting architecture knowledge to incident investigation** — Platform teams enable `compose.rag.yml` so Argos Architect's Markdown exports and Argos Supervisor's closed post-mortems/runbooks automatically feed Argos RAG's local hybrid search and freshness alerts.

---

## Why ARGOS

ARGOS does **not** seek to replace established specialized infrastructure tools such as **Prometheus**, **Alertmanager**, **Grafana**, **Backstage**, or **ELK**. Instead, it **complements and connects them** with a cross-cutting architectural and operational layer:

- **With Backstage & Git:** ARGOS reuses standard `catalog-info.yaml` component identities rather than inventing another service registry.
- **With Prometheus & Alertmanager:** ARGOS scrapes, queries (read-only), normalizes, and correlates alerts and metrics via Argos Supervisor and its built-in **AMIS** integration service, tying runtime signals back to architectural NFRs.
- **With Kafka & Flink:** Argos Explorer adds zero-cluster-install SQL exploration, tracing, and read-only MCP access without altering broker topologies.
- **With AI Models:** Every AI interaction is grounded in deterministic tools, read-only MCP servers, local private RAG, and human-governed approval gates.

### Scope Boundaries — What ARGOS Portal (`AS-PTL`) Does and Does Not Do

| ARGOS Portal (`AS-PTL`) **does** | ARGOS Portal (`AS-PTL`) **does not** |
|---|---|
| Present the six ARGOS applications and host the public suite portal (`site/`) | Run a centralized reverse-proxy web backend or unified SSO gateway server (each app serves its own UI/API; Keycloak in `compose.identity.yml` is a dev identity overlay) |
| Maintain the canonical JSON Schemas and hash vectors (`contracts/`) | Perform static code analysis or architecture auditing itself (handled by **Argos Architect**) |
| Maintain the shared UI design system and brand assets (`ui/`) | Query Kafka topics or run Flink SQL (handled by **Argos Explorer**) |
| Assemble and CI-validate the multi-overlay Docker Compose stack | Run AI investigations, AMIS alert ingestion, or human approvals (handled by **Argos Supervisor** & **Argos Pocket**) |
| Document cross-application flows (`docs/`, `ROADMAP.md`, `BRAND-GUIDELINES.md`) | Index documents or run local LLM fine-tuning (handled by **Argos RAG**) |

---

## ARGOS Ecosystem

Each ARGOS application is an independent open-source product that works standalone and multiplies its value inside the suite. Repositories, container images, CLI commands, and environment variables preserve their technical identifiers.

| Application | Code | Positioning | Role in the Suite | Links |
|---|---|---|---|---|
| **Argos Portal** *(this repository)* | `AS-PTL` | *The Unified Operations Portal* | Entry point, shared UI base (`ui/`), canonical contracts (`contracts/`), and multi-overlay Docker Compose assembly | [Site](https://devdownin.github.io/Argos/) · [Repo](https://github.com/devdownin/Argos) |
| **Argos Architect** | `AS-ARC` | *Understand Your System Architecture* | Deterministic static analysis (Java, .NET, Python, TypeScript), living dossiers (DAT/DAA/DEX/CAT), AKM v2 graph, MCP server & supervision manifest export | [Site](https://devdownin.github.io/myarchitect/) · [Repo](https://github.com/devdownin/myarchitect) |
| **Argos Explorer** | `AS-EXP` | *Explore. Investigate. Understand.* | Kafka observation, embedded Flink SQL, Stream Flow tracing, Data Model inference, Strata 3D, TimesFM forecasting, and read-only MCP server | [Site](https://devdownin.github.io/Kafkaexplorer/) · [Repo](https://github.com/devdownin/Kafkaexplorer) |
| **Argos Supervisor** | `AS-SUP` | *Monitor. Detect. Correlate. Act.* | Human-governed AI supervision agent, AIOps investigation engine, MCP/A2A v1.0.1, manifest reconciliation, and built-in **AMIS** monitoring integration | [Site](https://devdownin.github.io/Kex-anHarness/) · [Repo](https://github.com/devdownin/Kex-anHarness) |
| **Argos RAG** | `AS-RAG` | *Private, Cited Operational Knowledge* | 100% local hybrid RAG with verified citations, QLoRA/DPO fine-tuning to GGUF, governed OpenAI gateway, and read-only MCP server | [Site](https://devdownin.github.io/SpectraLLM/) · [Repo](https://github.com/devdownin/SpectraLLM) |
| **Argos Pocket** | `AS-PKT` | *Mobile SRE Cockpit* | Native Android 15+ client for Argos Supervisor (REST & A2A v1.0) with biometric approval guard and zero embedded agent logic | [Site](https://devdownin.github.io/kex-pocket/) · [Repo](https://github.com/devdownin/kex-pocket) |

> **About AMIS (Monitoring Integration Service):** **AMIS** is **not** a separate user application or repository. It is an opt-in technical integration module built inside **Argos Supervisor** (`AS-SUP`, package `amis/`) providing multi-Prometheus Pull (`PromqlGuard`), Alertmanager/generic webhook Push, Push/Pull reconciliation, RE2/J declarative format normalization, and sharded outbox delivery.

---

## Architecture Overview

The diagram below shows only **verified, implemented integrations** across the suite (solid arrows) and explicitly marks **planned** return flows (dashed arrows). See [`docs/architecture.md`](docs/architecture.md) for the complete architecture reference.

```mermaid
flowchart LR
    subgraph Sources["External Systems & Source Repositories"]
        Repos["Git Repositories<br/>code + catalog-info.yaml<br/>+ argos-supervision.yaml"]
        Kafka["Apache Kafka 4.4<br/>topics &amp; argos.manifests.published"]
        Prom["Prometheus &amp;<br/>Alertmanager"]
        IdP["Keycloak OIDC<br/>(optional overlay)"]
    end

    subgraph Suite["ARGOS Suite (assembled by Argos Portal — AS-PTL)"]
        ARC["Argos Architect (AS-ARC)<br/>Static analysis, dossiers,<br/>MCP &amp; manifest export"]
        MRepo["Manifest Repository<br/>(immutable HTTP PUT)"]
        EXP["Argos Explorer (AS-EXP)<br/>Flink SQL, tracing, metrics,<br/>read-only MCP"]
        SUP["Argos Supervisor (AS-SUP)<br/>AI supervision, investigations,<br/>proposals &amp; AMIS integration"]
        RAG["Argos RAG (AS-RAG)<br/>Local hybrid RAG, GGUF,<br/>read-only MCP &amp; /v1 gateway"]
        PKT["Argos Pocket (AS-PKT)<br/>Android 15+ mobile SRE"]
    end

    Repos --> ARC
    ARC -- "RFC 8785 manifest + Sigstore" --> MRepo
    ARC -- "argos-rag-doc/v1 export" --> RAG
    MRepo -- "catch-up / API" --> SUP
    Kafka -- "manifest published events" --> SUP
    Kafka -- "manifest sync events" --> RAG
    Kafka <--> EXP
    EXP -- "MCP read-only" --> SUP
    SUP -- "approved metric reconciliation" --> EXP
    ARC -- "MCP read-only &amp; skills" --> SUP
    RAG -- "MCP read-only &amp; freshness" --> SUP
    SUP -- "CLOSED postmortems &amp; runbooks" --> RAG
    Prom -- "webhooks / read-only PromQL (AMIS)" --> SUP
    Prom -. "scrapes /actuator/prometheus" .- EXP
    Prom -. "scrapes /actuator/prometheus" .- SUP
    PKT -- "REST &amp; A2A v1.0" --> SUP
    IdP -. "OAuth 2.1 client_credentials" .- SUP
    SUP -. "signed evidence (Planned)" .-> ARC
```

### How the Design-to-Runtime Loop Works

1. **Declare** — Each repository carries a standard Backstage `catalog-info.yaml` (component identity, system, owner) and an `argos-supervision.yaml` contract (Kafka topics, flow links, typed NFRs, environments).
2. **Export & Publish** — Argos Architect exports a canonical supervision manifest hashed with RFC 8785 (`myarchitec supervision-manifest`) and publishes it to the immutable manifest repository (`myarchitec publish-manifests` / reusable CI workflow) while emitting an `argos.manifests.published` Kafka event.
3. **Reconcile & Approve** — Argos Supervisor verifies the manifest hash, assembles the expected architecture graph (surfacing incompatibilities), generates one supervision proposal per component/commit, and requires approval from an `ADMIN` or declared component owner (never the executor).
4. **Apply & Monitor** — Approved proposals are applied to Argos Explorer's idempotent metric reconciliation endpoint, verified by read-back, and monitored for drift alongside read-only Prometheus ENF evaluations and AMIS alert/metric ingestion.
5. **Investigate & Learn** — During incidents, Argos Supervisor correlates alerts, deployments, Explorer MCP observations, and Argos RAG's cited architecture dossiers (`DEX`, `DAT`, `PR_IMPACT`), exporting closed post-mortems and approved runbooks back into Argos RAG.

---

## Brand Identity & Visual Assets

ARGOS Portal hosts the official brand marks and shared UI tokens in [`ui/dist/brand/`](ui/dist/brand/) (also mirrored for the public portal in [`site/brand/`](site/brand/)). All six applications share ARGOS Dark Navy (`#071B3A`) with a distinct identity accent:

| Portal (`AS-PTL`) | Architect (`AS-ARC`) | Explorer (`AS-EXP`) | Supervisor (`AS-SUP`) | RAG (`AS-RAG`) | Pocket (`AS-PKT`) |
| :---: | :---: | :---: | :---: | :---: | :---: |
| <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/portal-dark.svg"><img src="ui/dist/brand/portal.svg" alt="Argos Portal" width="56"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/architect-dark.svg"><img src="ui/dist/brand/architect.svg" alt="Argos Architect" width="56"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/explorer-dark.svg"><img src="ui/dist/brand/explorer.svg" alt="Argos Explorer" width="56"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/supervisor-dark.svg"><img src="ui/dist/brand/supervisor.svg" alt="Argos Supervisor" width="56"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/rag-dark.svg"><img src="ui/dist/brand/rag.svg" alt="Argos RAG" width="56"></picture> | <picture><source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/pocket-dark.svg"><img src="ui/dist/brand/pocket.svg" alt="Argos Pocket" width="56"></picture> |
| `#0866C6` | `#00B4D8` | `#008BF8` | `#F38D18` | `#6D4AFF` | `#9D2466` |

> Live application UI screenshots are published in each product repository ([Argos Architect](https://github.com/devdownin/myarchitect#what-you-get), [Argos Explorer](https://github.com/devdownin/Kafkaexplorer#a-guided-tour), [Argos Supervisor](https://github.com/devdownin/Kex-anHarness#from-alert-to-action), [Argos RAG](https://github.com/devdownin/SpectraLLM#a-guided-tour), [Argos Pocket](https://github.com/devdownin/kex-pocket#five-screens)). See [`BRAND-GUIDELINES.md`](BRAND-GUIDELINES.md) for the complete visual specification.

---

## Quick Start

### Prerequisites

- **Docker Engine** with **Docker Compose v2**
- An LLM API key for Argos Supervisor (OpenRouter, Anthropic, OpenAI, Google Gemini, or Mistral AI — see [`docs/llm-providers.md`](docs/llm-providers.md) for copy-paste `.env` setups and local model options)
- For the optional `compose.rag.yml` overlay: ~16 GB RAM and ~4.8 GB disk space for local GGUF models on first boot

### Start the Base Stack

```bash
git clone https://github.com/devdownin/Argos.git && cd Argos
cp .env.example .env        # configure EXPLORER_MCP_AUTH_TOKEN, MYARCHITECT_MCP_AUTH_TOKEN, KEX_AGENT_API_KEY and your LLM key
docker compose up -d
```

The base stack pulls published container images (`latest` by default; pin image tags in `.env` for reproducible deployments). By default, Argos Architect inspects [`examples/`](examples/); point `ARGOS_TARGET` to one of your repositories to inspect it instead.

### Services & Ports

All host ports bind to `${BIND_ADDR:-127.0.0.1}` by default.

| Service | Compose File | Local Address | Notes |
|---|---|---|---|
| **Argos Explorer** | `compose.yml` | `http://localhost:8080` | Kafka UI, Flink SQL & read-only MCP (`/mcp`) |
| **Argos Supervisor** | `compose.yml` | `http://localhost:8081` | Control Center & REST/A2A API (key: `KEX_AGENT_API_KEY`) |
| **Argos Architect MCP** | `compose.yml` | `http://localhost:8090/mcp` | Read-only MCP & deliverable gallery (`/reports/`) |
| **Manifest Repository** | `compose.yml` | `http://localhost:8095/manifests/` | Immutable WebDAV PUT store (writes: `ARGOS_MANIFESTS_TOKEN`) |
| **Apache Kafka (KRaft)** | `compose.yml` | `localhost:9092` | Broker (`kafka:29092` inside Compose) + `argos.manifests.published` |
| **Keycloak OIDC** | `compose.identity.yml` | `http://localhost:8180` | Dev realm `argos` (`client_credentials`, 5-min tokens) |
| **Prometheus** | `compose.prometheus.yml` | `http://localhost:9090` | Scrapes `kex` & `explorer`, 7 rules in `stack/prometheus/argos-alerts.yml` |
| **Alertmanager** | `compose.alerts.yml` | `http://localhost:9093` | Opens investigations in Argos Supervisor via OIDC |
| **Argos RAG UI** | `compose.rag.yml` | `http://localhost:8088` | Private document RAG & fine-tuning UI |
| **Argos RAG API & MCP** | `compose.rag.yml` | `http://localhost:8089/mcp` | Read-only MCP & governed OpenAI gateway (`/v1`, key: `SPECTRA_API_KEY`) |

> **Security notice:** Local defaults bind to `127.0.0.1` and allow cleartext MCP inside the local Compose network. Do not expose this starter stack directly to untrusted networks; see each application's security guide and [`docs/identity.md`](docs/identity.md).

---

## Configuration & Integration

### Composable Overlays

Combine overlays according to your scenario:

```bash
# 1. Service identities (Keycloak OIDC) + Alertmanager investigation intake
docker compose -f compose.yml -f compose.identity.yml -f compose.alerts.yml up -d

# 2. Private knowledge base (Argos RAG) + Prometheus ENF compliance & alerts
docker compose -f compose.yml -f compose.rag.yml -f compose.prometheus.yml up -d

# 3. Full stack (OIDC + Alerts + Prometheus + Private RAG)
docker compose -f compose.yml -f compose.identity.yml -f compose.alerts.yml -f compose.prometheus.yml -f compose.rag.yml up -d
```

- **Supervision loop activation:** Every phase of the design-to-runtime supervision loop ships **disabled by default**. Follow [`docs/supervision-loop.md`](docs/supervision-loop.md) to enable manifest reception, architecture reconciliation, proposal approval, and Explorer metric sync. *(Note: as documented there, the full loop has not yet been replayed end-to-end on the starter Compose stack.)*
- **Richer answers, on by default here:** Argos Supervisor shows tool results as tables and charts below its chat answers, with links to Argos Explorer. Set `KEX_UI_A2UI_EXPLORER_BASE_URL` when Explorer is not on `localhost`, or `KEX_UI_A2UI_ENABLED=false` for text only.
- **RAG knowledge loop:** [`docs/rag-sync.md`](docs/rag-sync.md) details `myarchitec rag-export`, event-driven sync on `argos.manifests.published`, post-mortem/runbook feedback export, and `STALE`/`MISSING` freshness checks.
- **Reference examples:**
  - [`examples/catalog-info.yaml`](examples/catalog-info.yaml) — component identity (`order-service`).
  - [`examples/argos-supervision.yaml`](examples/argos-supervision.yaml) — declared Kafka topics, flow links, typed NFRs, and environments.
  - [`examples/supervision-manifest.json`](examples/supervision-manifest.json) — deterministic manifest exported by `myarchitec supervision-manifest examples`.

---

## Technology Stack

| Layer | Technologies in `devdownin/Argos` |
|---|---|
| **Orchestration** | Docker Compose v2 (`compose.yml`, `compose.identity.yml`, `compose.alerts.yml`, `compose.prometheus.yml`, `compose.rag.yml`) |
| **Canonical Contracts** | JSON Schema Draft 2020-12 (`contracts/`), RFC 8785 JCS SHA-256 test vectors, YAML frontmatter schema (`argos-rag-doc/v1`) |
| **Shared UI Base** | Framework-free CSS custom properties (`ui/tokens.json` → `ui/dist/argos.css`), plain SVGs, Lucide icons, Inter & JetBrains Mono fonts, Python build & lock verifier (`ui/build.py`, `ui/check_ui.py`) |
| **Infrastructure Services** | Apache Kafka `4.4.0` (KRaft), Nginx (`stable-alpine`), Keycloak `26.8.2` (dev overlay), Prometheus `v3.2.1`, Alertmanager, Qdrant `v1.21.0`, `llama.cpp` server |
| **CI Validation** | Python 3 validation suite (`scripts/validate-stack.py`, `ui/tests/test_ui.py`) & GitHub Actions |

---

## Roadmap

ARGOS is built in the open, step by step. Every new automation capability ships **disabled by default**. See the full suite roadmap in [`ROADMAP.md`](ROADMAP.md).

| Status | Milestone | Scope |
|---|---|---|
| **Implemented** | **Component declaration & NFR suggestions** | `catalog-info.yaml`, `argos-supervision.yaml`, `propose_nfr_candidates`, `kafka-landscape` (Argos Architect) |
| **Implemented** | **Canonical manifest export & publication** | `supervision-manifest` (RFC 8785 JCS), `publish-manifests`, keyless Sigstore CI workflow, immutable repo & Kafka event (Architect, Portal) |
| **Implemented** | **Manifest reception, expected graph & proposals** | API/event/catch-up ingestion, hash verification, 5 architecture conflict types, ADMIN/owner proposal state machine (Supervisor) |
| **Implemented** | **Managed metric sync & drift detection** | Idempotent application to Argos Explorer, read-back verification, drift reporting, `kex_argos_*` self-metrics & 7 Prometheus alert rules (Supervisor, Explorer, Portal) |
| **Implemented** | **OIDC service identities & Alertmanager intake** | Keycloak `client_credentials` overlay (`compose.identity.yml`) and Alertmanager investigation webhook (`compose.alerts.yml`) |
| **Implemented** | **Prometheus ENF & AMIS v3.0 core** | Read-only 10-metric closed-vocabulary Prometheus ENF evaluation and AMIS multi-Prometheus Pull / webhook Push / RE2/J normalization (Supervisor, Portal) |
| **Implemented** | **Bidirectional ARGOS RAG knowledge loop** | `argos-rag-doc/v1` export, Kafka manifest sync, `CLOSED` post-mortem & `APPROVED` runbook feedback, `STALE`/`MISSING` freshness checks (Architect, RAG, Supervisor, Portal) |
| **In Progress** | **End-to-end starter stack replay & managed metric states** | Full starter-stack loop replay, `UNAVAILABLE`/`SOURCE_LOST` managed metric automation, live SRE investigation benchmarks |
| **Planned** | **Continuous conformance & L0–L4 finding grading** | Ongoing expected-vs-observed conformance checks with deployment correlation and L0–L4 evidence grading (Supervisor) |
| **Planned** | **Signed evidence feedback to Argos Architect** | Returning Ed25519-signed runtime findings to Argos Architect so architecture reviews start from verified production facts (Supervisor → Architect) |
| **Under Consideration** | **Unified operational web shell & expanded observability** | Cross-application navigation shell built on `ui/`, additional telemetry/CMDB connectors, OIDC for remaining static sync tokens |

---

## Documentation

| Document | Scope | Language |
|---|---|---|
| [`docs/architecture.md`](docs/architecture.md) | Global ARGOS suite architecture, data flows, AMIS role, and boundaries | EN |
| [`ROADMAP.md`](ROADMAP.md) | Suite-wide roadmap (Implemented / In Progress / Planned / Under Consideration) | EN |
| [`BRAND-GUIDELINES.md`](BRAND-GUIDELINES.md) | Official ARGOS visual identity, color tokens, logos, and editorial rules | EN |
| [`argos.md`](argos.md) | Concise presentation of the six ARGOS applications | FR |
| [`docs/concepts.md`](docs/concepts.md) | Shared concepts: identity, manifests, NFRs, proposals, conflicts, drift | FR |
| [`docs/supervision-loop.md`](docs/supervision-loop.md) | Step-by-step activation of the design-to-runtime supervision loop | FR |
| [`docs/identity.md`](docs/identity.md) | Keycloak OIDC service identities (`compose.identity.yml`) & Alertmanager (`compose.alerts.yml`) | EN |
| [`docs/rag-sync.md`](docs/rag-sync.md) | Argos RAG sync, `argos-rag-doc/v1` export, feedback loop, and freshness checks | FR |
| [`docs/llm-providers.md`](docs/llm-providers.md) | Copy-paste `.env` recipes for OpenRouter, Anthropic, OpenAI, Gemini, Mistral & local models | FR |
| [`contracts/README.md`](contracts/README.md) | Canonical JSON Schemas and RFC 8785 hash vectors | EN |
| [`ui/README.md`](ui/README.md) | Shared UI base, tokens, accessibility rules, and `check_ui.py` | EN |

---

## Contributing

Contributions to the stack overlays, canonical contracts, shared UI base, and documentation are welcome:

1. Validate stack overlays and contracts locally before opening a pull request:
   ```bash
   python3 scripts/validate-stack.py
   ```
2. Validate the shared UI base and brand asset parity whenever touching `ui/` or `site/brand/`:
   ```bash
   python3 ui/build.py --check
   python3 -m unittest discover -s ui/tests
   ```
3. Never edit copied `ui/` files directly inside consumer apps — update them here and sync via [`ui/check_ui.py`](ui/check_ui.py).

---

## License & Project Status

- **Status:** Active open-source development. Core stack overlays, canonical contracts, shared UI base (`ui/` v1.1.0), and supervision loop building blocks are implemented and CI-verified; continuous L0–L4 conformance and signed evidence return are planned.
- **License:** [GNU General Public License v3.0](LICENSE) (`GPL-3.0`), [`ui/`](ui/README.md) included. Each ARGOS application repository retains its own license (GPL-3.0 or AGPL-3.0).

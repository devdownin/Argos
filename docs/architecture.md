# ARGOS Suite — Global Architecture

> Part of the [ARGOS suite](../README.md): **Argos Portal (`AS-PTL`)** · [Argos Architect (`AS-ARC`)](https://github.com/devdownin/myarchitect) · [Argos Explorer (`AS-EXP`)](https://github.com/devdownin/Kafkaexplorer) · [Argos Supervisor (`AS-SUP`)](https://github.com/devdownin/Kex-anHarness) · [Argos RAG (`AS-RAG`)](https://github.com/devdownin/SpectraLLM) · [Argos Pocket (`AS-PKT`)](https://github.com/devdownin/kex-pocket)

This document maps the **implemented** architecture, verified inter-application interfaces, and strict responsibility boundaries of the ARGOS ecosystem.

---

## 1. End-to-End Architecture

Solid arrows represent verified, implemented protocols and data flows. Dashed arrows indicate optional scraping/OIDC overlays or explicitly marked **Planned** flows.

```mermaid
flowchart TB
    subgraph External["External Infrastructure & Repositories"]
        GIT["Git Repositories<br/>Source code + catalog-info.yaml<br/>+ argos-supervision.yaml"]
        KAFKA["Apache Kafka 4.4 (KRaft)<br/>Business topics + argos.manifests.published"]
        PROM["Prometheus Server(s)"]
        AM["Alertmanager /<br/>External Webhooks"]
        KC["Keycloak OIDC<br/>(compose.identity.yml)"]
    end

    subgraph Portal["ARGOS Portal (AS-PTL) — Assembly, Contracts & Shared UI"]
        MREPO["Immutable Manifest Repository<br/>HTTP PUT :8095/manifests/"]
        CONTRACTS["Canonical Contracts<br/>contracts/*.schema.json"]
    end

    subgraph Design["Design Layer"]
        ARC["Argos Architect (AS-ARC)<br/>Static AST/AKM v2 analysis<br/>MCP :8090 · Studio :8096"]
    end

    subgraph Observe["Observation Layer"]
        EXP["Argos Explorer (AS-EXP)<br/>Flink SQL, Stream Flow, Strata 3D,<br/>TimesFM, Read-only MCP :8080"]
    end

    subgraph Supervise["Supervision & Integration Layer"]
        SUP["Argos Supervisor (AS-SUP)<br/>AI Agent, Investigations, Proposals,<br/>Control Center &amp; A2A v1.0.1 :8081"]
        AMIS["AMIS v3.0 Module (inside AS-SUP)<br/>Multi-Prometheus Pull (PromqlGuard)<br/>Webhook Push · RE2/J DSL · Outbox"]
        SUP --- AMIS
    end

    subgraph Knowledge["Knowledge Layer"]
        RAG["Argos RAG (AS-RAG)<br/>Hybrid Qdrant/BM25 RAG, QLoRA/DPO,<br/>Read-only MCP &amp; /v1 Gateway :8089"]
    end

    subgraph Mobile["Mobile SRE Cockpit"]
        PKT["Argos Pocket (AS-PKT)<br/>Android 15+ Native Client"]
    end

    GIT --> ARC
    ARC -- "RFC 8785 manifest + Sigstore" --> MREPO
    ARC -- "argos-rag-doc/v1 Markdown (audit_output)" --> RAG
    ARC -- "MCP streamable-http + 14 Skills" --> SUP

    MREPO -- "Catch-up / HTTP GET" --> SUP
    KAFKA -- "argos.manifests.published" --> SUP
    KAFKA -- "argos.manifests.published" --> RAG
    KAFKA <--> EXP

    EXP -- "MCP read-only (41+ tools)" --> SUP
    SUP -- "POST /api/mcp/metrics/reconcile" --> EXP
    RAG -- "MCP read-only + /api/sources/argos-freshness" --> SUP
    SUP -- "CLOSED postmortems &amp; APPROVED runbooks" --> RAG
    RAG -. "Optional private LLM (/v1)" .-> EXP
    RAG -. "Optional private LLM (/v1)" .-> SUP

    PROM -- "Read-only PromQL (ENF &amp; AMIS Pull)" --> AMIS
    AM -- "Alertmanager v4 / Generic Push" --> AMIS
    AM -- "POST /api/agent/investigations/alerts" --> SUP
    PROM -. "Scrapes /actuator/prometheus" .- EXP
    PROM -. "Scrapes /actuator/prometheus" .- SUP

    PKT -- "REST /api/agent/* + A2A v1.0 SSE" --> SUP
    KC -. "OAuth 2.1 client_credentials" .- SUP
    KC -. "JWT verification" .- EXP
    KC -. "JWT verification" .- ARC
    SUP -. "Signed runtime evidence (Planned)" .-> ARC
```

---

## 2. Role of Each Component & Strict Boundaries

| Component | Owns | Explicitly Does NOT Own |
|---|---|---|
| **Argos Portal (`AS-PTL`)** | Suite entry point (`site/`), canonical contracts (`contracts/`), shared UI base (`ui/`), multi-overlay Docker Compose assembly (`compose*.yml`). | Running a central web reverse-proxy backend, executing code audits, querying Kafka, or running AI agents. |
| **Argos Architect (`AS-ARC`)** | Read-only static code & config analysis, AKM v2 graph, living dossiers (DAT/DAA/DEX/CAT), PR drift (`impact-pr`), supervision manifest export (`RFC 8785`), RAG corpus export (`argos-rag-doc/v1`), read-only MCP server. | Connecting live to Kafka brokers or Prometheus, modifying analyzed repositories, or executing operational actions. |
| **Argos Explorer (`AS-EXP`)** | Live Kafka observation, embedded Flink SQL (`SELECT`/`EXPLAIN`/`SHOW`/`DESCRIBE`/`CREATE TABLE`), Stream Flow tracing, Data Model inference, Strata 3D, Topography, TimesFM forecasting, read-only MCP server, managed metrics reconciliation endpoint. | Architecture auditing, multi-source Prometheus/Alertmanager alert normalization, or autonomous remediation. |
| **Argos Supervisor (`AS-SUP`)** | Human-governed AI supervision agent, manifest reception & expected architecture graph, proposal approval workflow, Explorer metric sync & drift reporting, Evolution 3 SRE investigations, A2A v1.0.1 client/server, A2UI 1.0 views, and the built-in **AMIS v3.0** module. | Replacing Kafka brokers, acting as a Prometheus time-series database, or performing static source-code AST analysis. |
| **AMIS v3.0 (inside `AS-SUP`)** | Multi-tenant Prometheus Pull (`PromqlGuard`), hardened Alertmanager/generic webhook Push (`202 Accepted`), Push/Pull reconciliation (`CycleLock`), RE2/J declarative format normalization (four-eyes, Shadow), sharded outbox, bounded replay, `AlertIntake` bridge. | Being a standalone user-facing application or a replacement for Prometheus/Alertmanager storage. |
| **Argos RAG (`AS-RAG`)** | 100% local document ingestion & GED lifecycle, hybrid Qdrant/BM25/ONNX search with verified citations, QLoRA/DPO fine-tuning to GGUF, governed OpenAI `/v1` gateway, read-only MCP server (`spectra_*`), `argos-rag-doc/v1` freshness tracking. | Live cluster telemetry querying, operational action execution, or hosted cloud SaaS dependencies. |
| **Argos Pocket (`AS-PKT`)** | Native Android 15+ mobile SRE cockpit connected to Argos Supervisor over REST and A2A v1.0, local biometric approval guard (`BiometricPrompt`), Keystore token storage, and Room offline cache. | Any embedded AI/agent logic, or direct connections to Kafka, Prometheus, Explorer, Architect, or RAG. |

---

## 3. Canonical Contracts (`contracts/`)

All cross-application payloads are versioned and CI-validated in [`contracts/`](../contracts/README.md):

| Contract File | Producers → Consumers | Purpose |
|---|---|---|
| `supervision-manifest.schema.json` | `AS-ARC` → `AS-PTL` (repo) → `AS-SUP` | Canonical component identity, Kafka topics, flows, typed NFRs, environments |
| `manifest-hash-vectors.json` | `AS-ARC` (Python) ↔ `AS-SUP` (Java) | Cross-language `SHA-256(JCS RFC 8785)` deterministic fingerprint parity |
| `prometheus-vocabulary.json` | `AS-ARC` → `AS-SUP` / AMIS | Closed 10-metric Prometheus NFR vocabulary (`availability`, `http_latency`, etc.) |
| `argos-rag-doc-v1.schema.json` | `AS-ARC` & `AS-SUP` → `AS-RAG` | Structured YAML frontmatter (`argos_component_id`, `argos_doc_type`, `argos_commit_sha`) |
| `rejection-feedback-v1.schema.json` | `AS-PKT` & `AS-SUP` Console → `AS-SUP` | Structured operator rejection categories for NFR recalibration & learning |

---

## 4. Security & Trust Boundaries

- **Read-only by default:** Both Argos Explorer (`explorer.mcp.readonly=true`) and Argos RAG (`/mcp`) expose read-only MCP surfaces by default; Argos Architect runs read-only against isolated `git worktree` / read-only mounts.
- **Human-in-the-loop governance:** Argos Supervisor enforces `N0`–`N3` risk tiers (`N3` is permanently forbidden to the agent), role separation on supervision proposals (approver ≠ applier), four-eyes promotion on AMIS declarative parsers, and SHA-256 chained audit logs.
- **Service identities (`compose.identity.yml`):** Optional Keycloak OAuth 2.1 `client_credentials` replaces static inter-service bearer tokens with 5-minute JWTs verified by audience and scope (`mcp.read`, `myarchitec.read`, `ALERTS`). See [`docs/identity.md`](identity.md).
- **Epistemic honesty:** Across Explorer, Supervisor, AMIS, and Pocket, unreadable states resolve to `UNKNOWN`, missing measurements are never coerced to `0`, and partial scans always report exact coverage.

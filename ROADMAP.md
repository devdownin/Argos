# ARGOS Suite Roadmap

> Part of the [ARGOS suite](README.md): **Argos Portal (`AS-PTL`)** · [Argos Architect (`AS-ARC`)](https://github.com/devdownin/myarchitect) · [Argos Explorer (`AS-EXP`)](https://github.com/devdownin/Kafkaexplorer) · [Argos Supervisor (`AS-SUP`)](https://github.com/devdownin/Kex-anHarness) · [Argos RAG (`AS-RAG`)](https://github.com/devdownin/SpectraLLM) · [Argos Pocket (`AS-PKT`)](https://github.com/devdownin/kex-pocket)

This roadmap tracks verified capabilities across all six ARGOS applications and the built-in **AMIS** integration layer. Every item is strictly classified into four states:

- **Implemented** — shipped in code and verified by tests.
- **In Progress** — partially wired or undergoing field/benchmark validation.
- **Planned** — scoped in design/roadmap documents and scheduled.
- **Under Consideration** — explored or evaluated, no delivery commitment yet.

---

## Cross-Suite Design-to-Runtime Loop

| Status | Capability | Applications |
|---|---|---|
| **Implemented** | Standard `catalog-info.yaml` identity & `argos-supervision.yaml` supervision contract (`propose_nfr_candidates`, `supervision-candidates`) | `AS-ARC`, `AS-PTL` |
| **Implemented** | Canonical supervision manifest export (`RFC 8785 JCS` SHA-256), keyless Sigstore signing, immutable WebDAV repository, `argos.manifests.published` Kafka event | `AS-ARC`, `AS-PTL` |
| **Implemented** | Manifest reception (API, Kafka event, catch-up), hash recomputation, expected architecture graph & 5 incompatibility types | `AS-SUP` |
| **Implemented** | Human-approved supervision proposals (ADMIN or component owner, separation from executor) & idempotent metric sync to Explorer with drift detection | `AS-SUP`, `AS-EXP` |
| **Implemented** | Closed 10-metric Prometheus ENF vocabulary evaluation (read-only) & 7 `kex_argos_*` Prometheus alert rules | `AS-SUP`, `AS-PTL` |
| **Implemented** | OAuth 2.1 `client_credentials` service identities (Keycloak dev overlay) & Alertmanager investigation webhook intake | `AS-PTL`, `AS-EXP`, `AS-ARC`, `AS-SUP` |
| **Implemented** | Bidirectional knowledge loop: `argos-rag-doc/v1` Markdown export, Kafka manifest sync, `CLOSED` post-mortem & `APPROVED` runbook feedback, `STALE`/`MISSING` doc freshness checks | `AS-ARC`, `AS-RAG`, `AS-SUP`, `AS-PTL` |
| **Implemented** | Cross-repository shared UI design system (`ui/` v1.1.0) & canonical contract schema suite (`contracts/`) | `AS-PTL` & all apps |
| **In Progress** | Full end-to-end starter-stack replay of the complete supervision loop & automatic `UNAVAILABLE`/`SOURCE_LOST` managed metric state transitions | `AS-PTL`, `AS-EXP`, `AS-SUP` |
| **Planned** | Continuous conformance evaluation correlating runtime drift with deployments and grading findings `L0`–`L4` | `AS-SUP`, `AS-EXP` |
| **Planned** | Ed25519-signed runtime evidence returned from Argos Supervisor to Argos Architect for fact-based architecture reviews | `AS-SUP` → `AS-ARC` |
| **Under Consideration** | OAuth 2.1 `client_credentials` for remaining static sync tokens (`ARGOS_MANIFESTS_TOKEN`, Supervisor → Explorer metric reconciliation) | `AS-PTL`, `AS-SUP`, `AS-EXP` |

---

## Per-Application Roadmap

### ARGOS Architect (`AS-ARC` — `myarchitect`)
- **Implemented:** Deterministic static analysis (Java/Spring/JAX-RS, .NET/ASP.NET Core, Python, TypeScript), AKM v2 (`v2.1`) graph, Auto-DAT (arc42), DAA, DEX (`DEX-STD-001`), CAT Go/No-Go audits (10 packs / 60 requirements), consolidated multi-repo dossiers, deterministic PR `STALE` impact (`impact-pr`), OpenAPI 3.1 / Structurizr C4 / FINOS CALM / MADR ADR / Backstage TechDocs exports, 72 unified MCP tools / 12 Resources / 12 Prompts / 14 Agent Skills, OIDC JWT auth, `supervision-manifest`, `publish-manifests`, `rag-export`, Argos Architect Studio (`:8096`).
- **In Progress:** Finalizing `0.9.0` release packaging and visual/storytelling enhancements on `main`.
- **Under Consideration:** Non-ORM SQL access parsers (Dapper, JDBC, MyBatis, NHibernate), optional semantic AST adapters (`--allow-exec` Roslyn / JavaParser), full Helm/Kustomize rendering.

### ARGOS Explorer (`AS-EXP` — `Kafkaexplorer`)
- **Implemented:** Kafka 4.4 KRaft / KIP-848 / KIP-932 observation, Topic Hierarchy, Click-to-Query, embedded Flink SQL 2.4 (`SELECT`/`EXPLAIN`/`SHOW`/`DESCRIBE`/`CREATE TABLE`), Visual Lineage, Stream Flow tracing & compare, Data Model inference, Kafka Strata 3D (Lots A–E), Topography (`/topography`), Dead Letter supervision, Cluster Audit, Prometheus metrics & contextual KPIs, TimesFM 2.5 forecasting pilot (`SHADOW` → `ACTIVE`), Process Mining (deterministic + 8 LLM providers), opt-in local SQL & Metric Assistant, read-only MCP server (42 tools, 6 prompts, 5 resources/templates, 7 skills, DLP, KIP-1318 guards, OAuth 2.1 JWT), managed metrics reconciliation (`POST /api/mcp/metrics/reconcile`).
- **In Progress:** Automatic `UNAVAILABLE` / `SOURCE_LOST` managed metric states and `managedBy` UI indicator; TimesFM v3 variable-context CPU/RSS benchmarks.
- **Planned:** MCP Tasks protocol lifecycle (`tasks/create`, `tasks/get`, `tasks/result`, `tasks/cancel`) with bounded persistent task store.
- **Under Consideration:** Continuous `INSERT INTO` Flink job submission over HTTP (deliberately unexposed), OAuth 2.1 write-mode per-principal policies, KIP-1318 tool-name aliases.

### ARGOS Supervisor (`AS-SUP` — `Kex-anHarness`, including AMIS v3.0)
- **Implemented:** Governed AI agent (Java 21, Spring Boot 4.2.1, Spring AI 2.1.1), MCP client (2025-11-25 & 2026-07-28) & opt-in server, `RoutingChatModel` (8 task profiles, circuit breakers, Canary, Shadow Mode A), A2A v1.0.1 client/registry/read-only server/orchestrator, A2UI 1.0 deterministic views (Architect, Explorer and RAG results), alert follow-up (ownership, notes, handover, resolution only on a measured process), human-governed autonomy (`N0`–`N3`, SHA-256 chained audit, Slack/Teams/Email/webhooks, structured rejection feedback), durable tasks, bi-temporal memory & 5-channel RRF hybrid recall, Evolution 3 checkpointed `InvestigationRunner` (14-state machine, computed `HypothesisEngine`, episodic/procedural/semantic memory, 1-hop alert correlation, Alertmanager v4 webhook, proactive TimesFM pre-investigations), and **AMIS v3.0 core** (multi-Prometheus Pull + `PromqlGuard`, hardened webhook Push, Push/Pull reconciler, RE2/J declarative DSL + four-eyes + Shadow reports, deterministic `DRAFT` structural proposer, 16-shard outbox, bounded replay, `AlertIntake` bridge, 7 isolated AMIS RBAC roles).
- **In Progress:** Real-LLM `bench-single` evaluation & MTTI metrics; Model Routing `Looped-Qwen3.8-27B` hardware benchmarks.
- **Planned:** Evolution 3 specialized SRE sub-agents (`kafka`/`app`/`database`/`kubernetes`) & N0/N1 autonomous remediation with `T+5m`/`T+15m` verification; A2A P3 organization catalog & cross-SDK interop tests; AMIS industrial extensions (S3 raw payload object store, PostgreSQL monthly partitioning, LLM-assisted mapping generation, 200 notif/s load/chaos tests).
- **Under Consideration:** Explorer-native MCP A2UI views, in-chat approval decisions (A2UI S3), OpenTelemetry trace topology enrichment for `SemanticMemory`.

### ARGOS RAG (`AS-RAG` — `SpectraLLM`)
- **Implemented:** 100% local hybrid RAG (Qdrant v1.21.0, INT8/TurboQuant, BM25+RRF, in-JVM ONNX cross-encoder reranker, exact-ID expansion, 3 adaptive routing strategies + composable pipeline modules, verified citations), PDF/DOCX/HTML/MD/CSV/JSON/XML/Avro/ZIP/URL/Kafka + PDF OCR + 4 synchronized connectors (Local folder, S3/MinIO, Web/Sitemap, SharePoint Online), GED lifecycle & optional read-only Cleanup ("Désherber"), QLoRA/DPO fine-tuning to quantized GGUF with model lineage, Playground Trace / A/B comparison / RAG Advisor / offline RAGAS CI gate, read-only MCP server (6 `spectra_*` tools, 3 resources, 2 prompts, `Origin` check), governed OpenAI gateway (`/v1`), ARGOS `argos-rag-doc/v1` sync & freshness API.
- **In Progress:** Real-corpus retrieval benchmark calibration (`retrieval_eval.py`), live CI RAGAS judge runs, field validation of SharePoint Cleanup and quantization quality retention.
- **Planned:** Multi-user OIDC/JWT authentication & per-document RBAC/ACLs in RAG and MCP; Confluence, Google Drive, and OneDrive connectors; versioned DB migrations if schema outgrows `schema.sql`.
- **Under Consideration:** Multi-instance horizontal scaling (PostgreSQL replacing file H2), team workspaces, knowledge-graph multi-hop RAG, multimodal diagram indexing, OpenTelemetry tracing.

### ARGOS Pocket (`AS-PKT` — `kex-pocket`)
- **Implemented:** Native Android 15+ (API 35) 14-module Clean Architecture cockpit (`mock` & `prod` flavors), 5 tabs (Supervision + Process History + Kafka Topics/Lag + Agent Performance, Incidents, Agent IA via A2A v1.0 SSE/JSON-RPC, Investigations, Actions + Audit), Android Keystore AES-256-GCM, `BiometricPrompt` guard (mandatory in `PROD-EU-WEST`), `Idempotency-Key` approvals, `/whoami` RBAC sync, Room timestamped offline cache & staleness detection, Roborazzi + OpenAPI 3.1 CI gates.
- **In Progress (API/network layer ready, UI wiring pending):** ARGOS Supervision Proposals governance UI, planned MCP call preview before decision approval, human confirmation UI for `CONFIRMING` investigations, and runtime server URL switcher UI.
- **Planned / Under Consideration:** Interactive OIDC Authorization Code + PKCE login & automatic token refresh, real-time push notifications (FCM) & global supervision SSE (pending server support), A2UI component rendering in Agent chat.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="ui/dist/brand/argos-logo-dark.svg">
  <img src="ui/dist/brand/argos-logo.svg" alt="ARGOS" width="300">
</picture>

# ARGOS

**Design-to-runtime supervision for Kafka systems.** ARGOS checks that what runs in production is what
the architecture said would run, and says so with evidence.

[Website](https://devdownin.github.io/Argos/) · [Français](README.fr.md) · [Project overview (French)](argos.md) · [Concepts](docs/concepts.md) · [Quick start](#quick-start)

## The problem

An event-driven system is designed in one place and observed in another. Architecture documents
name the topics, the consumers, the business keys and the non-functional requirements ("p95 under
2 s from order to invoice"). Monitoring is configured by hand, somewhere else, and drifts. When an
incident happens, nobody can say whether the system departed from its design or the design was
wrong.

## How ARGOS closes the loop

ARGOS connects four open-source applications. Each one keeps its own job. The loop below is the
target; [Status](#status) says what runs today.

| Application | Role in ARGOS |
|---|---|
| [Argos Architect](https://github.com/devdownin/myarchitect) | **Design.** Reads the code and `catalog-info.yaml` of each repository, and exports a supervision manifest: identity, Kafka contracts, flows and typed NFRs, with a content hash |
| [Argos Explorer](https://github.com/devdownin/Kafkaexplorer) | **Observation.** Flink SQL on Kafka topics, metrics, flow tracing and deployment events, served to agents through a read-only MCP server |
| [Argos Supervisor](https://github.com/devdownin/Kex-anHarness) | **Supervision.** An agent that compares the manifest with what Argos Explorer observes, proposes the monitoring it needs and acts only under a human-governed autonomy policy |
| [Argos RAG](https://github.com/devdownin/SpectraLLM) | **Knowledge.** 100% local document RAG with cited sources, QLoRA/DPO fine-tuning to GGUF, and a read-only MCP server exposing runbooks and architecture docs to agents |

## The Argos suite

This repository is **Argos Portal**, the entry point of the Argos suite: it presents the six applications, hosts
their shared UI base and canonical contracts (`contracts/`), and starts the server stack as one Compose assembly.
Each application has a name and a code. The repositories, images, commands and variables keep their technical names.

| Name | Code | Repository | Formerly |
|---|---|---|---|
| Argos Portal | `AS-PTL` | [`Argos`](https://github.com/devdownin/Argos) (this one) | ARGOS portal |
| Argos Explorer | `AS-EXP` | [`Kafkaexplorer`](https://github.com/devdownin/Kafkaexplorer) | Kafka Explorer, Kafka SQL Explorer |
| Argos Supervisor | `AS-SUP` | [`Kex-anHarness`](https://github.com/devdownin/Kex-anHarness) | Kex, Kex Agent AI |
| Argos Architect | `AS-ARC` | [`myarchitect`](https://github.com/devdownin/myarchitect) | MyArchitect, MyArchitec |
| Argos RAG | `AS-RAG` | [`SpectraLLM`](https://github.com/devdownin/SpectraLLM) | SpectraLLM, Spectra |
| Argos Pocket | `AS-PKT` | [`kex-pocket`](https://github.com/devdownin/kex-pocket) | Kex Pocket, kex-pocket |

```mermaid
flowchart LR
    R[Repositories<br/>code + catalog-info.yaml] --> M[Argos Architect<br/>supervision manifest]
    M -- manifest, per commit --> K[Argos Supervisor<br/>conformance]
    E[Argos Explorer<br/>metrics, flows, deployments] -- MCP, read-only --> K
    G[Argos RAG<br/>cited runbooks &amp; corpus] -- MCP, read-only --> K
    K -- metric reconciliation --> E
    K -- signed evidence --> M
```

1. **Declare.** Each repository carries a standard Backstage `catalog-info.yaml`. The component's
   identity is declared there and never guessed from a directory name.
2. **Export.** Argos Architect turns the design into a supervision manifest, hashed with RFC 8785 so
   that an unchanged design keeps the same fingerprint.
3. **Configure.** Argos Supervisor proposes the metrics the manifest needs; a human approves; Argos Explorer creates them
   through an idempotent reconciliation endpoint.
4. **Check.** Argos Supervisor compares expected and observed behaviour, correlates drift with deployments, and
   grades each finding from L0 to L4. Missing evidence is never read as a design fault.
5. **Report.** Findings go back to Argos Architect as signed evidence, so the next architecture review
   starts from facts.

## Status

ARGOS is being built in the open, step by step. Every step ships **disabled by default**.

| Step | What runs today | Where |
|---|---|---|
| Declare | Component identity in `catalog-info.yaml`, at any depth of a monorepo; the supervision contract (Kafka topics, flow links, typed NFRs, environments) in `argos-supervision.yaml` | Argos Architect |
| Suggest | NFR candidates read from the configuration thresholds (`propose_nfr_candidates`), to be validated by a person before they enter the contract | Argos Architect |
| Export | `myarchitec supervision-manifest`: one manifest per declared component, RFC 8785 content hash, refusal with reasons | Argos Architect |
| Publish | `myarchitec publish-manifests` and the reusable `supervision-manifest.yml` workflow: export, keyless Sigstore signature, immutable upload, "manifest published" event | Argos Architect, this stack |
| Receive | Manifests received by API, by event and by catch-up after a restart; hash recomputed, never trusted | Argos Supervisor |
| Reconcile the architecture | Expected graph of all current manifests, with conflicts named (consumer without producer, shared consumer group…) | Argos Supervisor |
| Approve | One proposal per component and commit; approved by an ADMIN or by the component's declared owner, never by whoever applies it | Argos Supervisor |
| Apply | Approved proposals applied to Argos Explorer as managed metrics, verified by read-back, resumed without duplicates; drift reported | Argos Supervisor, Argos Explorer |
| Console | Argos Supervisor's *Décisions & approbations* screen: approve, reject, apply or resume a proposal, see its plan and the drift | Argos Supervisor |
| Measure ARGOS itself | `kex_argos_*` metrics: manifest freshness, approval delay, reconciliation outcome and lead time, drift | Argos Supervisor |
| Kafka landscape | `myarchitec kafka-landscape`: topics, producers, consumers and groups across many repositories | Argos Architect |

Next: continuous conformance, findings graded L0 to L4, and signed evidence sent back to Argos Architect.

[docs/supervision-loop.md](docs/supervision-loop.md) explains how to turn the loop on.

## Quick start

Requirements: Docker with Compose, and a model key for the agent (OpenRouter, Anthropic, OpenAI, Google Gemini or Mistral AI — see [docs/llm-providers.md](docs/llm-providers.md) for copy-paste `.env` setups and verification steps).

```bash
git clone https://github.com/devdownin/Argos.git && cd Argos
cp .env.example .env        # fill in the two tokens and the model key
docker compose up -d
```

| Service | Address |
|---|---|
| Argos Explorer | http://localhost:8080 |
| Argos Supervisor console | http://localhost:8081 (key: `KEX_AGENT_API_KEY`) |
| Argos Architect MCP | http://localhost:8090/mcp |
| Manifest repository | http://localhost:8095/manifests/ (writes: `ARGOS_MANIFESTS_TOKEN`) |
| Kafka | localhost:9092 |

The stack pulls the `latest` published images: nothing is built. Pin versions in `.env` for a
reproducible setup. By default Argos Architect describes the [`examples`](examples) folder; point
`ARGOS_TARGET` at one of your repositories to describe it instead.

Everything is bound to `127.0.0.1` and Argos Explorer's MCP server accepts cleartext only because the stack
is local. Do not expose it as is: see each application's security notes.

### Service identities and alerts

`compose.identity.yml` adds Keycloak and replaces the static tokens between the applications with
short-lived service tokens (`client_credentials`). `compose.alerts.yml` adds an Alertmanager that opens
investigations in Argos Supervisor under its own identity. `compose.prometheus.yml` adds Prometheus
(scraping `kex_argos_*`, alert rules in `stack/prometheus/argos-alerts.yml`, and read-only
`data_source: prometheus` ENF compliance checks). See [docs/identity.md](docs/identity.md) and
[docs/supervision-loop.md](docs/supervision-loop.md).

### Private knowledge base (Argos RAG)

`compose.rag.yml` adds [Argos RAG](https://github.com/devdownin/SpectraLLM) (UI on `http://localhost:8088`,
API & read-only MCP on `http://localhost:8089/mcp`) from published Docker Hub images, mounts Argos
Architect's `audit_output` and Argos Supervisor's `rag_feedback` volumes read-only into Argos RAG,
and enables by default event-driven sync on `argos.manifests.published`, operational feedback export
(`CLOSED` post-mortems & `APPROVED` runbooks), and `STALE`/`MISSING` documentation freshness checks
(each individually toggleable in `.env`). Set `SPECTRA_API_KEY` in `.env` (requires ~16 GB RAM and
~4.8 GB of local GGUF model downloads on first boot). See [docs/rag-sync.md](docs/rag-sync.md):

```bash
docker compose -f compose.yml -f compose.rag.yml -f compose.prometheus.yml up -d
```

## Examples

- [`examples/catalog-info.yaml`](examples/catalog-info.yaml): the identity of one component.
- [`examples/argos-supervision.yaml`](examples/argos-supervision.yaml): the supervision contract the
  team declares: Kafka topics, flow links, NFRs and environments.
- [`examples/supervision-manifest.json`](examples/supervision-manifest.json): the manifest Argos Architect
  exports from those two files. `myarchitec supervision-manifest examples` gives the same content hash.

## Shared UI base

[`ui/`](ui/README.md) holds what the applications share on screen: tokens, components, icons, messages in
English and French, and exchange formats. Each application carries its own copy, and
[`check_ui.py`](ui/check_ui.py) fails when a copy is edited.

## License

GPL-3.0, [`ui/`](ui/README.md) included. Each application keeps its own license.

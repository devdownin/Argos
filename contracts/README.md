# ARGOS shared contracts

This directory is the canonical source of truth for cross-application exchange formats and conformance test vectors across the six Argos applications (`AS-PTL`, `AS-EXP`, `AS-SUP`, `AS-ARC`, `AS-RAG`, `AS-PKT`).

UI-specific contracts (`whoami`, `error`, `preferences`) live in [`../ui/contracts/`](../ui/contracts/).

| File | Producers / Consumers | Purpose |
|---|---|---|
| [`supervision-manifest.schema.json`](supervision-manifest.schema.json) | `Argos Architect` → `Argos Supervisor` | JSON Schema (Draft 2020-12) for `supervision-manifest.json` (`1.0.0`). |
| [`manifest-hash-vectors.json`](manifest-hash-vectors.json) | `Argos Architect` (Python) ↔ `Argos Supervisor` (Java) | Golden test vectors proving bit-for-bit parity of `SHA-256(JCS RFC 8785)` content hashing. |
| [`prometheus-vocabulary.json`](prometheus-vocabulary.json) | `Argos Architect` ↔ `Argos Supervisor` | Closed vocabulary of supported Prometheus NFR metrics, units and aggregations. |
| [`argos-rag-doc-v1.schema.json`](argos-rag-doc-v1.schema.json) | `Argos Architect` & `Argos Supervisor` → `Argos RAG` | Frontmatter metadata schema for indexed architecture docs, post-mortems and runbooks. |
| [`rejection-feedback-v1.schema.json`](rejection-feedback-v1.schema.json) | `Argos Pocket` & `Argos Supervisor` → `Argos Architect` & `Argos RAG` | Closed taxonomy and summary contract for structured operator rejection signals (NFR recalibration and DPO). |

## Verification

Run the stack and contract validator locally (also executed by [`.github/workflows/stack.yml`](../.github/workflows/stack.yml)):

```bash
python3 scripts/validate-stack.py
```

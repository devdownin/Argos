# Service identities (A4.1) and alert ingestion (A4.5)

> Part of the [Argos suite](https://devdownin.github.io/Argos/): **Argos Portal** · [Argos Explorer](https://github.com/devdownin/Kafkaexplorer) · [Argos Supervisor](https://github.com/devdownin/Kex-anHarness) · [Argos Architect](https://github.com/devdownin/myarchitect) · [Argos RAG](https://github.com/devdownin/SpectraLLM) · [Argos Pocket](https://github.com/devdownin/kex-pocket)

Without the overlays, the three applications trust each other through **static tokens** set in `.env`:
`EXPLORER_MCP_AUTH_TOKEN` (Argos Supervisor → Argos Explorer), `MYARCHITECT_MCP_AUTH_TOKEN` (Argos Supervisor → Argos Architect). A token
that never expires and is copied into several containers is the easiest secret to leak and the hardest
to rotate.

`compose.identity.yml` replaces them with **service identities** issued by Keycloak:

| Caller → callee | How the caller authenticates | What the callee checks |
|---|---|---|
| Argos Supervisor → Argos Explorer MCP | `client_credentials` as client `kex`, scope `mcp.read` | signature, issuer, audience `http://explorer:8080/mcp`, scope `mcp.read` (`auth-mode: oauth2`) |
| Argos Supervisor → Argos Architect MCP | `client_credentials` as client `kex`, scope `myarchitec.read` | signature, issuer, audience `myarchitect`, scope `myarchitec.read` (`--auth-mode oidc`) |
| Alertmanager → Argos Supervisor | `client_credentials` as client `alertmanager` (`compose.alerts.yml`) | signature, issuer; realm role `alerts` → Argos Supervisor role `ALERTS`, which opens the alert webhook and nothing else |

Tokens last five minutes and are renewed by the caller before they expire. In these modes Argos Explorer and
Argos Architect **refuse** their static token: it is not kept as a fallback.

## Start

```bash
# .env: KEYCLOAK_ADMIN_PASSWORD, KEX_OIDC_CLIENT_SECRET, ALERTMANAGER_OIDC_CLIENT_SECRET (openssl rand -hex 32)
docker compose -f compose.yml -f compose.identity.yml up -d

# + Alertmanager, then one alert sent twice: one investigation, then a duplicate of it
docker compose -f compose.yml -f compose.identity.yml -f compose.alerts.yml up -d
docker compose -f compose.yml -f compose.identity.yml -f compose.alerts.yml run --rm alert-demo
```

The base file still asks for `EXPLORER_MCP_AUTH_TOKEN`, `MYARCHITECT_MCP_AUTH_TOKEN` and `KEX_AGENT_API_KEY`. With the identity
overlay the Argos Explorer and Argos Architect tokens are blanked in the containers; `KEX_AGENT_API_KEY` remains
the console's key for a person.

After `alert-demo`, list the investigations with `KEX_AGENT_API_KEY`: provider tokens write into that
key's tenant (`kex-agent-api`, set by `KEX_AGENT_OIDC_DEFAULT_TENANT`). The demo alert carries no end
time, so Alertmanager declares it resolved about five minutes later; an investigation not yet triaged is
then cancelled (outcome `CANCELLED`), which is the expected end of the demo.

The realm is declared in [`stack/identity/realm-argos.json`](../stack/identity/realm-argos.json) and
re-imported at each start. The client secrets are not in that file: Keycloak reads them from the
environment when it imports the realm.

## Requirements

- Argos Explorer with `explorer.mcp.auth-mode: oauth2` (2.x).
- Argos Architect with `--auth-mode oidc` ([devdownin/myarchitect#32](https://github.com/devdownin/myarchitect/pull/32)).
- Argos Supervisor with the alert webhook ([devdownin/Kex-anHarness#341](https://github.com/devdownin/Kex-anHarness/pull/341)) for `compose.alerts.yml`.

Until those are released under `latest`, pin images that carry them in `.env`.

## Limits

- **Development mode.** Keycloak runs `start-dev`: an in-memory database, HTTP, and the realm re-imported
  at each start. It is the shape of the deployment, not a production identity provider.
- **The issuer is `http://keycloak:8080`**, the name containers reach. To get a token from the host, map
  `127.0.0.1 keycloak` in `/etc/hosts` and use port `KEYCLOAK_PORT` (8180).
- **Still static:** the manifest repository's write token (`ARGOS_MANIFESTS_TOKEN`, used by the CI
  publisher), and Argos Supervisor's metric reconciliation towards Argos Explorer (`kex.agent.argos.sync.token`), which
  does not use `client_credentials` yet.
- **Client secrets come from `.env`, and no Vault in the demo** (decided 15 Dec. 2026). In a real
  deployment, keep them in a secret manager (Vault or the platform's own) and hand them to the containers
  as files or injected variables; nothing in the applications depends on where they come from.

# Alimenter Argos RAG depuis Argos Architect

> Fait partie de la [suite Argos](https://devdownin.github.io/Argos/) : **Argos Portal** · [Argos Explorer](https://github.com/devdownin/Kafkaexplorer) · [Argos Supervisor](https://github.com/devdownin/Kex-anHarness) · [Argos Architect](https://github.com/devdownin/myarchitect) · [Argos RAG](https://github.com/devdownin/SpectraLLM)

Ce guide décrit la boucle complète qui alimente **Argos RAG** (`AS-RAG`) à partir des dossiers
générés par **Argos Architect** (`AS-ARC`), puis permet à **Argos Supervisor** (`AS-SUP`) de
retrouver les procédures d'exploitation exactes (DEX, DAT, DAA, specs, ADR) par `component_id`.

```mermaid
flowchart LR
    A[Argos Architect<br/>myarchitec rag-export] -- "/audit-output/rag/&lt;component_id&gt;/*.md<br/>(argos-rag-doc/v1)" --> V[(volume audit_output)]
    V -- lecture seule --> R[Argos RAG<br/>LOCAL_FOLDER + Qdrant/BM25]
    K[(Kafka<br/>argos.manifests.published)] -. synchro événementielle opt-in .-> R
    R -- "spectra_search(componentId, docType)" --> S[Argos Supervisor<br/>AMIS &amp; investigations]
    S -- "POSTMORTEM (CLOSED) &amp; RUNBOOK (APPROVED)<br/>(opt-in, masqué)" --> F[(volume rag_feedback)]
    F -- lecture seule --> R
```

## 1. Exporter le corpus Markdown depuis Argos Architect

Après avoir généré le DEX, le DAT, le DAA ou les spécifications dans `/audit-output`, lancez :

```bash
myarchitec rag-export /audit-output --source /target
```

Ce que fait `rag-export` :

- ne retient que le **Markdown métier** (`dex.md`, `dat.md`, `daa.md`, `specs/*.md`, `ADR-*.md`,
  `dossier-index.md`, `kafka-flow.md`, `pr-impact.md`, `remediation-issues.md`) — les doublons
  `.docx`/`.html`/`.json` et les dossiers `work/`/`raw/` sont écartés ;
- résout l'identité explicite du composant (`component_id`, `system`, `owner`) depuis
  `catalog-info.yaml` (règle ARGOS A1.2, jamais devinée) ;
- préfixe chaque `.md` d'un en-tête YAML canonique `argos-rag-doc/v1` (`argos_component_id`,
  `argos_doc_type`, `argos_commit_sha`, `argos_source_file`) ;
- bloque l'export si un secret non masqué est détecté (`SECRET_EXPOSURE_BLOCKED`) ;
- écrit sous `/audit-output/rag/<component_id>/` et retire les anciens `.md` obsolètes.

## 2. Démarrer la pile avec `compose.rag.yml`

`compose.rag.yml` monte `audit_output` en lecture seule sur `/audit-output` et `rag_feedback` en
lecture seule sur `/rag-feedback` dans `spectra-api`, avec
`SPECTRA_SOURCES_LOCAL_ROOTS=/app/sources,/audit-output,/rag-feedback`.

Pour activer la **synchronisation événementielle** sur `argos.manifests.published` et/ou le
**retour d'expérience Supervisor → RAG** (tous deux éteints par défaut, comme chaque étape d'ARGOS),
ajoutez dans `.env` :

```dotenv
SPECTRA_API_KEY=<votre-clé-32-octets>
SPECTRA_ARGOS_MANIFEST_SYNC_ENABLED=true
SPECTRA_ARGOS_COLLECTION=argos_architecture
KEX_ARGOS_RAG_FEEDBACK_ENABLED=true
```

Puis démarrez la pile :

```bash
docker compose -f compose.yml -f compose.rag.yml up -d
```

## 3. Enregistrer les sources synchronisées dans Argos RAG

Une seule fois (les scripts sont idempotents et peuvent partager la même collection
`argos_architecture` sans interférer) :

```bash
SPECTRA_API_KEY=<votre-clé> ./stack/rag/register-architect-source.sh --sync
SPECTRA_API_KEY=<votre-clé> ./stack/rag/register-feedback-source.sh --sync
```

Lors de la synchronisation, Argos RAG :

1. lit l'en-tête `argos-rag-doc/v1` (sans désérialiseur YAML générique), enregistre
   `argos_component_id`, `argos_doc_type` et `argos_commit_sha` sur la fiche documentaire et les
   métadonnées des chunks, puis retire le bloc frontmatter du texte avant vectorisation ;
2. remplace atomiquement un document modifié (Qdrant + BM25) et purge les fichiers disparus
   (notamment lorsqu'un runbook est retiré côté Supervisor) ;
3. déclenche automatiquement une synchronisation (avec cooldown de 15 s) à chaque événement
   `argos.manifests.published` lorsque `SPECTRA_ARGOS_MANIFEST_SYNC_ENABLED=true`.

## 4. Interroger par composant depuis Argos Supervisor

L'outil MCP en lecture seule `spectra_search` accepte deux filtres optionnels :

- `componentId` : identifiant Backstage/Argos du composant (ex. `order-service`) ;
- `docType` : type de livrable Architect (`DEX`, `DAT`, `DAA`, `SPEC`, `ADR`, `DOSSIER`…) ou de
  retour d'expérience Supervisor (`POSTMORTEM`, `RUNBOOK`).

Exemple d'appel MCP lors d'une alerte AMIS sur `order-service` :

```json
{
  "name": "spectra_search",
  "arguments": {
    "question": "procédure d'escalade lag consommateur orders.created",
    "collection": "argos_architecture",
    "componentId": "order-service",
    "docType": "DEX",
    "maxPassages": 5
  }
}
```

## 5. Retour d'expérience Supervisor → Argos RAG (`POSTMORTEM` & `RUNBOOK`)

Lorsque `KEX_ARGOS_RAG_FEEDBACK_ENABLED=true` :

- chaque investigation clôturée (`CLOSED`, validée par vérification ou confirmation humaine) est
  exportée dans `/app/rag-feedback/postmortems/<component_id|_unscoped>/INC-*.md` avec
  `argos_doc_type: "POSTMORTEM"`, masquée par `ToolOutputScrubber`, et sans jamais deviner
  `component_id` ;
- chaque compétence/runbook approuvé (`APPROVED` par un `ADMIN`) est exporté dans
  `/app/rag-feedback/runbooks/<id>.md` avec `argos_doc_type: "RUNBOOK"` ; un retrait (`RETIRED`)
  efface immédiatement le fichier pour que la synchronisation suivante d'Argos RAG purge ses chunks ;
- un `ADMIN` peut déclencher un rattrapage complet ou consulter l'état via :
  ```bash
  curl -fsS -H "Authorization: Bearer $KEX_AGENT_API_KEY" http://localhost:8081/api/agent/rag-feedback/status
  curl -fsS -X POST -H "Authorization: Bearer $KEX_AGENT_API_KEY" http://localhost:8081/api/agent/rag-feedback/export
  ```

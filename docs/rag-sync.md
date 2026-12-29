# Alimenter Argos RAG depuis Argos Architect

> Fait partie de la [suite Argos](https://devdownin.github.io/Argos/) : **Argos Portal** · [Argos Explorer](https://github.com/devdownin/Kafkaexplorer) · [Argos Supervisor](https://github.com/devdownin/Kex-anHarness) · [Argos Architect](https://github.com/devdownin/myarchitect) · [Argos RAG](https://github.com/devdownin/SpectraLLM) · [Argos Pocket](https://github.com/devdownin/kex-pocket)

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

## 2. Démarrer la pile avec `compose.rag.yml` (synergies actives par défaut)

`compose.rag.yml` monte `audit_output` en lecture seule sur `/audit-output` et `rag_feedback` en
lecture seule sur `/rag-feedback` dans `spectra-api`, avec
`SPECTRA_SOURCES_LOCAL_ROOTS=/app/sources,/audit-output,/rag-feedback`.

Dès que la surcouche `compose.rag.yml` est lancée, les synergies suivantes sont **activées par
défaut** (chacune reste désactivable dans `.env` en la passant à `false`) :

- `SPECTRA_ARGOS_MANIFEST_SYNC_ENABLED=true` : resynchronisation événementielle sur
  `argos.manifests.published` (avec cooldown de 15 s) ;
- `KEX_ARGOS_RAG_FEEDBACK_ENABLED=true` : export des post-mortems `CLOSED` et runbooks `APPROVED`
  (masqués par `ToolOutputScrubber`) vers `/rag-feedback` ;
- `KEX_ARGOS_DOC_FRESHNESS_ENABLED=true` : contrôle en lecture seule de la fraîcheur documentaire
  (`FRESH` / `STALE` / `MISSING`) par rapport aux manifestes en vigueur.

**Pourquoi par défaut dans la surcouche ?** Ces trois mécanismes respectent strictement les
garde-fous ARGOS (aucune mutation de production, lecture seule côté MCP et fraîcheur, export limité
aux seuls artefacts validés `CLOSED`/`APPROVED`, identité `component_id` jamais devinée, masquage
anti-secrets obligatoire). Il suffit donc de poser `SPECTRA_API_KEY` dans `.env` et de démarrer :

```bash
docker compose -f compose.yml -f compose.rag.yml -f compose.prometheus.yml up -d
```

**Depuis Argos RAG 0.22.0.** La pile utilise la 0.30.0, première version à écouter
`argos.manifests.published` et à lire les en-têtes `argos-rag-doc/v1`. Sauvegardez d'abord les
volumes `spectra_data` et `spectra_qdrant`. Les documents déjà indexés reçoivent leur composant et
leur commit à la première synchronisation de leur source : lancez les scripts ci-dessous avec
`--sync`, ou attendez l'intervalle de la source. Si l'interface est servie en HTTPS ou depuis un
autre hôte que `localhost`, renseignez `SPECTRA_CORS_ALLOWED_ORIGIN_PATTERNS` dans `.env`.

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
   `argos.manifests.published`.

## 4. Interroger par composant et corréler les déploiements depuis Argos Supervisor

L'outil MCP en lecture seule `spectra_search` accepte deux filtres optionnels :

- `componentId` : identifiant Backstage/Argos du composant (ex. `order-service`) ;
- `docType` : livrable Architect (`DEX`, `DAT`, `DAA`, `SPEC`, `ADR`, `PR_IMPACT`, `DOSSIER`…) ou
  retour d'expérience Supervisor (`POSTMORTEM`, `RUNBOOK`).

Pendant une investigation d'alerte, `InvestigationRunner` combine automatiquement :

1. **les preuves de déploiement et de changement** (`kex_deployment_events`, famille indépendante
   `deployments`, et `kex_recent_changes` sur une fenêtre de 2 h) pour tester ou écarter une
   régression de release dès le premier tour ;
2. **le recoupement `PR_IMPACT`** : si un déploiement récent ressort, l'agent interroge
   `spectra_search(componentId=..., docType="PR_IMPACT")` pour voir exactement quels contrats,
   topics ou règles ont changé dans cette PR ;
3. **la recherche ciblée `DEX` / `POSTMORTEM` / `RUNBOOK`** suivie de `spectra_read_document`.

## 5. Retour d'expérience Supervisor → Argos RAG (`POSTMORTEM` & `RUNBOOK`)

Actif par défaut dans `compose.rag.yml` (`KEX_ARGOS_RAG_FEEDBACK_ENABLED=true`) :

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

## 6. Détection de fraîcheur documentaire (`STALE` / `MISSING`) et rafraîchissement

Actif par défaut dans `compose.rag.yml` (`KEX_ARGOS_DOC_FRESHNESS_ENABLED=true`) : Argos Supervisor
interroge `GET /api/sources/argos-freshness?collection=argos_architecture` côté Argos RAG (requête
SQL pure, sans charge Qdrant) et compare le `argos_commit_sha` indexé au commit du manifeste en
vigueur :

- `FRESH` : `argos_commit_sha` aligné avec le manifeste en vigueur et `DEX` présent ;
- `STALE` : `argos_commit_sha` en retard sur la version déployée → alerte Prometheus
  `ArgosDocumentationStale` et avertissement explicite injecté dans `InvestigationRunner` pour
  empêcher l'agent de suivre un vieux `DEX` sans recoupement runtime ;
- `MISSING` : composant supervisé sans `DEX` indexé → alerte `ArgosDocumentationMissing`.

Consulter ou forcer un contrôle immédiat :

```bash
curl -fsS -H "Authorization: Bearer $KEX_AGENT_API_KEY" http://localhost:8081/api/agent/supervision/sync/doc-freshness
curl -fsS -X POST -H "Authorization: Bearer $KEX_AGENT_API_KEY" http://localhost:8081/api/agent/supervision/sync/doc-freshness/check
```

Pour rafraîchir un composant `STALE` :

```bash
myarchitec rag-export /audit-output --source /target
SPECTRA_API_KEY=<votre-clé> ./stack/rag/register-architect-source.sh --sync
```

## 7. Passerelle OpenAI gouvernée (`/v1`), mode air-gap et cumul avec `compose.identity.yml`

- **Cumul `compose.identity.yml` + `compose.rag.yml`** : `compose.rag.yml` déclare l'authentification
  MCP d'Argos RAG sous la carte nommée `KEX_MCP_TOKENS_SPECTRALLM_*` (`X-API-Key`), qui fusionne
  sans collision avec les entrées OIDC `KEX_MCP_TOKENS_EXPLORER_*` et `KEX_MCP_TOKENS_MYARCHITEC_*`.
- **Passerelle OpenAI gouvernée (`/v1`)** : `spectra-api` expose `GET /v1/models` et
  `POST /v1/chat/completions` (bloquant et SSE `stream: true`) protégés par `SPECTRA_API_KEY`
  (`X-API-Key` ou `Authorization: Bearer`), soumis au seau de débit `QUERY` et mesurés dans
  Prometheus. Argos Supervisor peut ainsi router des tâches locales vers le modèle GGUF fine-tuné
  d'Argos RAG sans exposer `llama-server`.
- **Mode air-gap** : le frontal Nginx d'Argos RAG relaie désormais `/mcp` (sans tampon) et `/v1/`
  en plus de `/api/` et `/api/sse/`.


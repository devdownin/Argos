# Alimenter Argos RAG depuis Argos Architect

> Fait partie de la [suite Argos](https://devdownin.github.io/Argos/) : **Argos Portal** · [Argos Explorer](https://github.com/devdownin/Kafkaexplorer) · [Argos Supervisor](https://github.com/devdownin/Kex-anHarness) · [Argos Architect](https://github.com/devdownin/myarchitect) · [Argos RAG](https://github.com/devdownin/SpectraLLM)

Ce guide décrit la boucle complète qui alimente **Argos RAG** (`AS-RAG`) à partir des dossiers
générés par **Argos Architect** (`AS-ARC`), puis permet à **Argos Supervisor** (`AS-SUP`) de
retrouver les procédures d'exploitation exactes (DEX, DAT, DAA, specs, ADR) par `component_id`.

```mermaid
flowchart LR
    A[Argos Architect<br/>myarchitec rag-export] -- "/audit-output/rag/&lt;component_id&gt;/*.md<br/>(frontmatter argos-rag-doc/v1)" --> V[(volume audit_output)]
    V -- lecture seule --> R[Argos RAG<br/>LOCAL_FOLDER + Qdrant/BM25]
    K[(Kafka<br/>argos.manifests.published)] -. synchro événementielle opt-in .-> R
    R -- "spectra_search(componentId, docType)" --> S[Argos Supervisor<br/>AMIS &amp; investigations]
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

`compose.rag.yml` monte déjà `audit_output` en lecture seule sur `/audit-output` dans `spectra-api`
et autorise `SPECTRA_SOURCES_LOCAL_ROOTS=/app/sources,/audit-output`.

Pour activer la **synchronisation événementielle** sur `argos.manifests.published` (éteinte par
défaut, comme chaque étape d'ARGOS), ajoutez dans `.env` :

```dotenv
SPECTRA_API_KEY=<votre-clé-32-octets>
SPECTRA_ARGOS_MANIFEST_SYNC_ENABLED=true
SPECTRA_ARGOS_COLLECTION=argos_architecture
```

Puis démarrez la pile :

```bash
docker compose -f compose.yml -f compose.rag.yml up -d
```

## 3. Enregistrer la source synchronisée dans Argos RAG

Une seule fois (le script est idempotent) :

```bash
SPECTRA_API_KEY=<votre-clé> ./stack/rag/register-architect-source.sh --sync
```

Lors de la synchronisation, Argos RAG :

1. lit l'en-tête `argos-rag-doc/v1` (sans désérialiseur YAML générique), enregistre
   `argos_component_id`, `argos_doc_type` et `argos_commit_sha` sur la fiche documentaire et les
   métadonnées des chunks, puis retire le bloc frontmatter du texte avant vectorisation ;
2. remplace atomiquement un document modifié (Qdrant + BM25) et purge les fichiers disparus ;
3. déclenche automatiquement une synchronisation (avec cooldown de 15 s) à chaque événement
   `argos.manifests.published` lorsque `SPECTRA_ARGOS_MANIFEST_SYNC_ENABLED=true`.

## 4. Interroger par composant depuis Argos Supervisor

L'outil MCP en lecture seule `spectra_search` accepte désormais deux filtres optionnels :

- `componentId` : identifiant Backstage/Argos du composant (ex. `order-service`) ;
- `docType` : type de livrable Architect (`DEX`, `DAT`, `DAA`, `SPEC`, `ADR`, `DOSSIER`, …).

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

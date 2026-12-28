# Allumer la boucle de supervision

> Fait partie de la [suite Argos](https://devdownin.github.io/Argos/) : **Argos Portal** · [Argos Explorer](https://github.com/devdownin/Kafkaexplorer) · [Argos Supervisor](https://github.com/devdownin/Kex-anHarness) · [Argos Architect](https://github.com/devdownin/myarchitect) · [Argos RAG](https://github.com/devdownin/SpectraLLM) · [Argos Pocket](https://github.com/devdownin/kex-pocket)

La pile de démarrage lance les trois applications avec la boucle ARGOS **éteinte** : chaque étape
arrive désactivée par défaut. Ce guide l'allume de bout en bout, de la déclaration d'un composant à
la métrique vérifiée dans Argos Explorer. Les notions sont définies dans [concepts.md](concepts.md).

## 1. Déclarer le composant (dans son dépôt)

À côté de chaque application, deux fichiers :

- `catalog-info.yaml`, au format Backstage : l'identité (`metadata.name` = `component_id`),
  `spec.system` et `spec.owner`. Dans un monodépôt, un fichier par application, à toute profondeur ;
- `argos-supervision.yaml` : le contrat de supervision, c'est-à-dire les topics Kafka produits et
  consommés, les liens de flux, les ENF typées et les noms physiques par environnement.

[`examples/`](../examples) contient les deux. Pour amorcer les ENF, l'outil MCP
`propose_nfr_candidates` d'Argos Architect lit les seuils chiffrés de la configuration (`.properties`,
`.yml`, `appsettings*.json`…) et les met en forme d'ENF candidates. Une candidate n'a ni source de
mesure ni criticité : une personne la valide avant de la recopier dans `argos-supervision.yaml`.

## 2. Exporter et publier le manifeste

```bash
myarchitec supervision-manifest ./mon-depot --out manifests-out     # code 1 sur un refus
ARGOS_MANIFESTS_TOKEN=… myarchitec publish-manifests manifests-out \
  --repository http://localhost:8095 --events-out manifests-out/events.txt
docker compose exec -T kafka /opt/kafka/bin/kafka-console-producer.sh \
  --bootstrap-server localhost:9092 --topic argos.manifests.published \
  --property parse.key=true --property key.separator=$'\t' < manifests-out/events.txt
```

En CI, le workflow réutilisable `supervision-manifest.yml` d'Argos Architect enchaîne export, signature
Sigstore sans clé, publication et événement sur un merge. Un runner hébergé par GitHub n'atteint pas
une pile lancée sur un poste : utilisez un runner auto-hébergé à côté de la pile, ou les commandes
ci-dessus. Le détail est dans
[`docs/supervision-manifest.md`](https://github.com/devdownin/myarchitect/blob/main/docs/supervision-manifest.md)
d'Argos Architect.

## 3. Allumer la réception, les propositions et la réconciliation

Créez un `compose.override.yml` à côté de `compose.yml` (Compose le lit tout seul) :

```yaml
services:
  explorer:
    environment:
      # Point d'entrée de réconciliation des métriques gérées, éteint par défaut.
      EXPLORER_MCP_METRICRECONCILIATION: "true"
  kex:
    environment:
      # Réception des manifestes, graphe attendu et propositions.
      KEX_ARGOS_MANIFESTS_ENABLED: "true"
      KEX_ARGOS_MANIFESTS_REPOSITORY_URL: http://manifests:8080
      KEX_ARGOS_MANIFESTS_EVENTS_ENABLED: "true"
      KEX_ARGOS_KAFKA_BOOTSTRAP: kafka:29092
      # Application des propositions approuvées à Argos Explorer et (en opt-in) aux processus Supervisor.
      KEX_ARGOS_SYNC_ENABLED: "true"
      KEX_ARGOS_SYNC_PROCESSES: "true"        # pousse les flow_links (topics physiques) vers les processus Supervisor
      KEX_ARGOS_SYNC_ENVIRONMENT: prod        # obligatoire : le démarrage échoue sans
      # Qui représente chaque spec.owner des catalog-info. Sans entrée, seul un ADMIN tranche.
      SPRING_APPLICATION_JSON: '{"kex":{"agent":{"argos":{"proposals":{"owners":{"team-orders":["alice"]}}}}}}'
```

Puis `docker compose up -d`. Pour ajouter **Prometheus** (collecte de `kex_argos_*`, règles d'alerte
prêtes à l'emploi et contrôle des ENF `data_source: prometheus`), ajoutez la surcouche :

```bash
docker compose -f compose.yml -f compose.prometheus.yml up -d
```

Les images `latest` doivent contenir ces fonctions : si vous fixez des
versions dans `.env`, prenez-les assez récentes. Toutes les propriétés sont décrites dans
[`docs/CONFIGURATION.md`](https://github.com/devdownin/Kex-anHarness/blob/main/docs/CONFIGURATION.md)
d'Argos Supervisor.

## 4. Suivre une proposition

Avec la clé d'Argos Supervisor (`Authorization: Bearer $KEX_AGENT_API_KEY`, rôle OPERATOR ou ADMIN) :

| Geste | Appel |
|---|---|
| Rattraper le dépôt des manifestes | `POST /api/agent/supervision/manifests/catch-up` |
| Manifestes en vigueur | `GET /api/agent/supervision/manifests` |
| Graphe attendu et incompatibilités | `GET /api/agent/supervision/architecture/snapshots/latest` |
| Propositions | `GET /api/agent/supervision/proposals?state=PROPOSED` |
| Approuver / refuser (motif obligatoire) | `POST …/proposals/{id}/approve`, `POST …/proposals/{id}/reject` |
| Voir ce qui serait envoyé (Explorer + processus Supervisor) | `GET …/proposals/{id}/plan` |
| Appliquer (pas par l'approbateur) | `POST …/proposals/{id}/apply` |
| Dérive (Explorer + processus Supervisor) | `GET /api/agent/supervision/sync/drift` |
| Fraîcheur documentaire Argos RAG (`FRESH`/`STALE`/`MISSING`) | `GET /api/agent/supervision/sync/doc-freshness` |
| Dépassements prédits par Argos Explorer & pré-investigation proactive | `GET /api/agent/forecasts/breaches`, `POST /api/agent/forecasts/breaches/pre-investigate` |
| Synthèse des motifs structurés de rejet (recalibrage ENF / DPO) | `GET /api/agent/supervision/feedback/summary` |
| Exigences mesurées dans Prometheus | `GET /api/agent/supervision/requirements` |

Le cycle de réconciliation tourne aussi seul, toutes les cinq minutes. Les mêmes gestes sont dans la
console d'Argos Supervisor, écran *Décisions & approbations*, panneau « Configuration de la supervision » : il
n'apparaît que si la réception est allumée, et le bouton d'application que si la réconciliation l'est.

Lorsque `KEX_ARGOS_SYNC_PROCESSES=true` (actif par défaut dans `compose.prometheus.yml`), chaque
processus déclaré dans les `flow_links` d'une proposition approuvée est réconcilié dans Argos
Supervisor avec ses topics physiques résolus pour `KEX_ARGOS_SYNC_ENVIRONMENT`, ses consumer
groups, sa clé métier et son `componentId`. Un processus statique d'`application.yml` ou saisi
manuellement sans le même `componentId` n'est **jamais** écrasé (la réconciliation passe en `FAILED`
avec motif de conflit).

## 5. Mesurer la boucle dans Prometheus

`http://localhost:8081/actuator/prometheus` (collecté automatiquement par `compose.prometheus.yml`
sur `http://localhost:9090` avec les 7 règles [`stack/prometheus/argos-alerts.yml`](../stack/prometheus/argos-alerts.yml))
expose les métriques `kex_argos_*` :

| Métrique | Couvre |
|---|---|
| `kex_argos_manifest_last_received_age_seconds` | Temps depuis le dernier manifeste reçu (`NaN` sans manifeste) |
| `kex_argos_manifest_delivery_delay_seconds` | De la publication à la réception |
| `kex_argos_proposals{state}` | Propositions par état |
| `kex_argos_proposal_approval_delay_seconds` | De la proposition à l'approbation |
| `kex_argos_reconciliations_total{outcome}` | Réconciliations terminées (`verified`, `failed`) |
| `kex_argos_reconciliation_duration_seconds{outcome}` | Durée du dernier essai d'application |
| `kex_argos_proposal_lead_time_seconds` | De l'approbation à la vérification, reprises comprises |
| `kex_argos_process_reconciliations_total{outcome}` | Réconciliations de processus vers Supervisor (`created`, `updated`, `unchanged`, `conflict`) |
| `kex_argos_managed_processes` | Nombre de processus supervisés gérés par un manifeste ARGOS |
| `kex_argos_drift_components{status}` | Composants par état de dérive (Explorer + processus Supervisor), `UNKNOWN` compris |
| `kex_argos_drift_check_age_seconds` | Âge du plus ancien contrôle de dérive (`NaN` sans contrôle) |
| `kex_argos_doc_freshness_components{status}` | Composants par fraîcheur documentaire Argos RAG (`FRESH`, `STALE`, `MISSING`, `UNKNOWN`) |
| `kex_argos_doc_freshness_check_age_seconds` | Âge du plus ancien contrôle de fraîcheur documentaire (`NaN` sans contrôle) |
| `kex_argos_requirements{status}` | Exigences `data_source: prometheus` par verdict (`HELD`, `BREACHED`, `INCONCLUSIVE`, `UNSUPPORTED`) |

## Limites connues

- Seules les ENF `data_source: kafka_explorer` qui correspondent à un modèle de métrique d'Argos Explorer
  sont appliquées (`consumer_time_lag`, `latest_record_age`). `transit_latency`, celle de l'exemple,
  est écartée avec sa raison : le modèle d'Argos Explorer correspondant demande du SQL, qu'un manifeste ne
  doit pas produire.
- Ce parcours n'a pas encore été rejoué de bout en bout sur la pile de démarrage.

# ARGOS

**La supervision des systèmes Kafka, de la conception à l'exécution.** ARGOS vérifie que ce qui
tourne en production est bien ce que l'architecture avait prévu, et le dit preuves à l'appui.

[English](README.md) · [Concepts](docs/concepts.md) · [Démarrage rapide](#démarrage-rapide)

## Le problème

Un système événementiel se conçoit à un endroit et s'observe à un autre. Les documents
d'architecture nomment les topics, les consommateurs, les clés métier et les exigences non
fonctionnelles (« p95 sous 2 s de la commande à la facture »). La supervision est configurée à la
main, ailleurs, et dérive. Lors d'un incident, personne ne sait dire si le système s'est écarté de sa
conception ou si la conception était fausse.

## Comment ARGOS ferme la boucle

ARGOS relie trois applications open source, chacune dans son rôle. La boucle ci-dessous est la
cible ; [État d'avancement](#état-davancement) dit ce qui tourne aujourd'hui.

| Application | Rôle dans ARGOS |
|---|---|
| [MyArchitect](https://github.com/devdownin/myarchitect) | **Conception.** Lit le code et le `catalog-info.yaml` de chaque dépôt, et exporte un manifeste de supervision : identité, contrats Kafka, flux et exigences typées, avec une empreinte de contenu |
| [Kafka Explorer](https://github.com/devdownin/Kafkaexplorer) | **Observation.** Flink SQL sur les topics, métriques, traçage de flux et événements de déploiement, servis aux agents par un serveur MCP en lecture seule |
| [Kex](https://github.com/devdownin/Kex-anHarness) | **Supervision.** Un agent qui compare le manifeste à ce qu'Explorer observe, propose la supervision nécessaire et n'agit que sous une politique d'autonomie gouvernée par des humains |

```mermaid
flowchart LR
    R[Dépôts<br/>code + catalog-info.yaml] --> M[MyArchitect<br/>manifeste de supervision]
    M -- manifeste, par commit --> K[Kex<br/>conformité]
    E[Kafka Explorer<br/>métriques, flux, déploiements] -- MCP, lecture seule --> K
    K -- réconciliation des métriques --> E
    K -- preuves signées --> M
```

1. **Déclarer.** Chaque dépôt porte un `catalog-info.yaml` Backstage standard. L'identité du
   composant y est déclarée, jamais devinée d'un nom de répertoire.
2. **Exporter.** MyArchitect traduit la conception en manifeste de supervision, haché selon la RFC
   8785 : une conception inchangée garde la même empreinte.
3. **Configurer.** Kex propose les métriques dont le manifeste a besoin ; un humain valide ; Explorer
   les crée par un point de réconciliation idempotent.
4. **Vérifier.** Kex compare l'attendu à l'observé, corrèle les dérives aux déploiements et qualifie
   chaque constat de L0 à L4. Une preuve absente n'est jamais lue comme une faute de conception.
5. **Restituer.** Les constats reviennent à MyArchitect sous forme de preuves signées : la revue
   d'architecture suivante part des faits.

## État d'avancement

ARGOS se construit en public, étape par étape. Disponible aujourd'hui :

- le modèle du manifeste de supervision, son schéma JSON et son empreinte (MyArchitect) ;
- l'identité du composant lue dans `catalog-info.yaml` (MyArchitect) ;
- `componentId` et `commit` dans les événements de déploiement, et un jeu de déploiements de démo (Kafka Explorer) ;
- les métriques gérées par un réconciliateur, avec cinq états et un point d'entrée idempotent par lot (Kafka Explorer) ;
- l'observation typée des processus : topics, groupes, clé métier, DLQ, composant (Kex) ;
- le contrat de supervision déclaré dans `argos-supervision.yaml`, et l'export du manifeste avec son
  empreinte (`myarchitec supervision-manifest`, MyArchitect) ;
- un dépôt des manifestes et un topic « manifeste publié » dans la pile de démarrage.

Ensuite : la publication des manifestes en CI, l'import, la réconciliation dans Kex, puis la conformité continue
et les preuves signées. Chaque étape arrive désactivée par défaut.

## Démarrage rapide

Prérequis : Docker avec Compose, et une clé de modèle pour l'agent (OpenRouter ou Anthropic).

```bash
git clone https://github.com/devdownin/Argos.git && cd Argos
cp .env.example .env        # renseigner les deux jetons et la clé du modèle
docker compose up -d
```

| Service | Adresse |
|---|---|
| Kafka Explorer | http://localhost:8080 |
| Console Kex | http://localhost:8081 (clé : `KEX_AGENT_API_KEY`) |
| MCP MyArchitect | http://localhost:8090/mcp |
| Dépôt des manifestes | http://localhost:8095/manifests/ (écriture : `ARGOS_MANIFESTS_TOKEN`) |
| Kafka | localhost:9092 |

La pile tire les images publiées `latest` : rien n'est construit. Fixer les versions dans `.env` pour
une installation reproductible. MyArchitect décrit par défaut le dossier [`examples`](examples) ;
`ARGOS_TARGET` le pointe sur l'un de vos dépôts.

Tout est lié à `127.0.0.1`, et le serveur MCP d'Explorer accepte le clair uniquement parce que la pile
est locale. Ne l'exposez pas telle quelle : voir les notes de sécurité de chaque application.

## Exemples

- [`examples/catalog-info.yaml`](examples/catalog-info.yaml) : l'identité d'un composant.
- [`examples/argos-supervision.yaml`](examples/argos-supervision.yaml) : le contrat de supervision que
  l'équipe déclare : topics Kafka, liens de flux, ENF et environnements.
- [`examples/supervision-manifest.json`](examples/supervision-manifest.json) : le manifeste que
  MyArchitect exporte de ces deux fichiers. `myarchitec supervision-manifest examples` donne la même
  empreinte.

## Licence

GPL-3.0. Chaque application garde sa propre licence.

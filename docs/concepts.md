# Concepts

> Fait partie de la [suite Argos](https://devdownin.github.io/Argos/) : **Argos Portal** · [Argos Explorer](https://github.com/devdownin/Kafkaexplorer) · [Argos Supervisor](https://github.com/devdownin/Kex-anHarness) · [Argos Architect](https://github.com/devdownin/myarchitect) · [Argos RAG](https://github.com/devdownin/SpectraLLM) · [Argos Pocket](https://github.com/devdownin/kex-pocket)

Les notions qu'ARGOS partage entre ses trois applications. Chacune est définie une fois ici ; le
détail technique vit dans le dépôt qui la porte. Une section marquée *à venir* décrit la cible, pas
encore le code.

## Identité d'un composant

Un composant est identifié par le `metadata.name` de son `catalog-info.yaml`, au format Backstage
standard, à la racine de son dépôt. ARGOS en lit trois champs : `metadata.name` (le `component_id`),
`spec.system` et `spec.owner`. L'annotation facultative `argos.io/previous-ids` liste ses anciens
noms, pour qu'un renommage ne passe pas pour un nouveau composant.

Une identité n'est **jamais déduite** d'un nom de répertoire ou de module. Sans fichier, elle est
`absent` ; quand plusieurs déclarations peuvent s'appliquer (deux composants dans un fichier, un
service qui relève de plusieurs fichiers), `ambiguous` ; avec un fichier illisible, `invalid`.
C'est le même `component_id` qui relie le manifeste, les événements de déploiement et les processus
supervisés.

## Manifeste de supervision

Ce que la conception dit d'un composant, sous une forme qu'une machine peut vérifier :

- l'identité (`component`) et l'origine (`source` : dépôt, commit, fichier) ;
- les contrats Kafka : topics produits et consommés, type d'événement, chemin de la clé métier ;
- les liens de flux : la place du composant dans un processus métier ;
- les exigences non fonctionnelles (ENF) typées : métrique, unité, agrégation, fenêtre, seuil,
  criticité, couverture minimale.

Le manifeste porte une **empreinte** (`content_hash`) calculée sur sa forme canonique (RFC 8785).
Les champs d'origine en sont exclus : un commit qui ne change pas la conception garde la même
empreinte, et Argos Supervisor n'a rien à reconfigurer. Le schéma JSON est publié par Argos Architect.

## Dépôt des manifestes et événement « manifeste publié »

Un manifeste publié est rangé dans le **dépôt des manifestes**, un fichier par composant et par
commit : `/manifests/<component_id>/<commit>.json`. Un fichier publié n'est jamais remplacé : le
contrat d'un commit ne change pas après coup, et une deuxième publication du même commit reçoit un
`409`, que l'éditeur traite comme un rejeu. Le dépôt garde ainsi tout l'historique, et Argos Supervisor y rattrape
ce qu'il a manqué pendant un arrêt.

Chaque publication est annoncée sur le topic `argos.manifests.published` (compacté). La clé du
message est le `component_id`, et la valeur suit ce format :

```json
{
  "component_id": "order-service",
  "commit": "3f2a9c1",
  "content_hash": "sha256:5f4ac75d…",
  "schema_version": "1.0.0",
  "location": "/manifests/order-service/3f2a9c1.json",
  "published_at": "2026-12-10T12:00:00Z"
}
```

L'événement dit seulement qu'un manifeste existe. Le manifeste lui-même se lit dans le dépôt, et
c'est son `content_hash` qui dit si le contrat a changé.

Dans la pile de démarrage, le dépôt est un serveur nginx (`manifests`, port 8095). La lecture y est
libre ; l'écriture exige `ARGOS_MANIFESTS_TOKEN` et est refusée si ce jeton est vide. Un dépôt Git
dédié ou un stockage objet tiennent le même rôle en production, à condition de garder les mêmes
règles : un fichier par commit, jamais réécrit.

## Exigence non fonctionnelle typée

Une ENF n'est utile à la supervision que si elle dit ce qu'il faut mesurer et où. Chaque ENF a un
type (`kafka`, `application`, `infrastructure`, `business`, `architecture`, `resilience`) et une
source de données. Une ENF sans source de mesure est marquée `NON_SUPERVISED` côté Argos Supervisor plutôt que
réputée respectée.

## Observation d'un processus

Côté Argos Supervisor, un processus supervisé déclare où l'observer en champs typés : topics, groupes de
consommateurs, clé métier, file de rejets et sa source, composant. Ce sont ces champs que liront la
réconciliation et la conformité ; une phrase libre reste une note pour le modèle.

## Métrique gérée

Une métrique créée dans Argos Explorer par un réconciliateur, et non à la main. Elle porte un
marqueur (`managedBy`, `externalKey`) et un état parmi cinq :

| État | Calculée | Sens |
|---|---|---|
| `ACTIVE` | oui | Demandée par la conception, mesurée |
| `DEPRECATED` | non | Retirée de la conception ; historique conservé |
| `NOT_APPLICABLE` | non | Déclarée sans objet dans cet environnement |
| `UNAVAILABLE` | oui | La source ne répond pas |
| `SOURCE_LOST` | oui | Le topic ou le groupe mesuré a disparu |

Les commandes de réconciliation sont **idempotentes** : l'identifiant de la métrique est dérivé du
réconciliateur et de la clé externe, et rejouer une commande ne crée rien. Une métrique gérée ne se
supprime qu'après une période de dépréciation.

## Événement de déploiement

Un déploiement publié sur un topic dédié, avec le composant (`component_id`) et le `commit`. Ces
deux champs sont lus tels qu'émis, jamais devinés. Ils permettent de rattacher une dérive au
déploiement qui l'a précédée et au manifeste de ce commit.

## Réception d'un manifeste

Argos Supervisor reçoit un manifeste par trois chemins : `POST /api/agent/supervision/manifests`, l'événement
`argos.manifests.published`, et un **rattrapage** qui relit le dépôt des manifestes au démarrage (ou
sur demande). Un merge publié pendant un arrêt d'Argos Supervisor est donc rattrapé à son retour.

L'empreinte est **recalculée** en Java, à l'octet près de celle d'Argos Architect, et un écart est un
refus motivé (`400`). Un second contrat pour un commit déjà reçu est refusé (`409`), comme dans le
dépôt. Pour chaque composant, le manifeste publié le plus récemment est le seul `PENDING` ; les autres
passent `SUPERSEDED`. Un ancien commit livré tard par le rattrapage ne prend pas la place d'un plus
récent.

## Graphe attendu et incompatibilités

À chaque manifeste neuf, Argos Supervisor réassemble le **graphe attendu** de tous les manifestes en vigueur : pour
chaque topic logique, ses producteurs et ses consommateurs avec leurs groupes et types d'événements.
L'instantané est identifié par l'empreinte des versions lues ; le même ensemble redonne le même
identifiant. Les déclarations qui ne s'accordent pas sont nommées, avec les composants touchés :

| Incompatibilité | Sens |
|---|---|
| `CONSUMER_WITHOUT_PRODUCER` | Un topic consommé qu'aucun composant déclaré ne produit |
| `EVENT_TYPE_NOT_PRODUCED` | Un consommateur attend sur un topic un type d'événement que ses producteurs déclarés ne publient pas |
| `SHARED_CONSUMER_GROUP` | Deux composants sous un même groupe se partageraient les messages |
| `FLOW_STEP_CONFLICT` | Deux étapes au même rang d'un processus |
| `PRODUCER_WITHOUT_CONSUMER` | Information seulement : un consommateur hors d'ARGOS est légitime |

« Aucun composant déclaré » n'est pas une preuve d'absence : un producteur hors d'ARGOS existe peut-être.

## Proposition de supervision et validation

Chaque manifeste en vigueur devient une **proposition** `PROPOSED`, une par couple (composant,
commit). Elle recopie le manifeste sans rien deviner : les processus et leurs étapes, les ENF
mesurables, les ENF sans source (citées pour ne pas disparaître en silence), les incompatibilités qui
touchent le composant.

Elle ne change d'état que par la table des transitions, chacune persistée avec son acteur :

| De | Vers |
|---|---|
| `PROPOSED` | `APPROVED`, `REJECTED`, `SUPERSEDED` |
| `APPROVED` | `APPLYING`, `SUPERSEDED` |
| `APPLYING` | `APPLIED`, `FAILED` |
| `APPLIED` | `VERIFIED`, `FAILED` |
| `FAILED` | `APPLYING` (reprise), `SUPERSEDED` |
| `VERIFIED` | `SUPERSEDED` |

Peuvent approuver ou refuser : un ADMIN, ou un principal que l'exploitant déclare pour le
**propriétaire** du composant (`spec.owner` du `catalog-info.yaml`). Rien n'est déduit. Un refus dit
pourquoi. **Celui qui approuve n'applique pas** : le passage à `APPLYING` lui est refusé. Un manifeste
plus récent remplace les propositions qui n'ont encore rien appliqué.

## Réconciliation vers Argos Explorer

Une proposition approuvée est appliquée à Argos Explorer sous forme de **métriques gérées**, par son
point d'entrée de réconciliation idempotent, puis vérifiée par relecture :
`APPROVED → APPLYING → APPLIED → VERIFIED`. La commande porte un identifiant stable (`argos-<id>`) :
Argos Explorer coupé pendant `APPLYING` donne `FAILED`, et la reprise renvoie la même commande, à laquelle
Argos Explorer répond `UNCHANGED`. Rien n'est créé deux fois.

Seules les ENF `data_source: kafka_explorer` qui correspondent sans ambiguïté à un modèle de métrique
d'Argos Explorer sont traduites ; les autres sont écartées avec leur raison, jamais approchées. Une ENF qui
disparaît du manifeste rend sa métrique `DEPRECATED`. Ensuite, Argos Supervisor compare Argos Explorer à la dernière
proposition vérifiée et signale la **dérive** (`CONFORM`, `DRIFTED`, ou `UNKNOWN` si Argos Explorer ne
répond pas) sans la corriger.

## Indicateurs d'ARGOS

ARGOS se mesure lui-même, sur `/actuator/prometheus` d'Argos Supervisor : fraîcheur du dernier manifeste reçu,
délai de publication à réception, propositions par état, délai d'approbation, réconciliations par
issue et leur durée, délai de l'approbation à la vérification, composants par état de dérive. Une
mesure absente vaut `NaN`, jamais zéro, et aucun composant ni commit n'apparaît en étiquette.

## Qualification des constats *(à venir)*

Un écart entre l'attendu et l'observé est qualifié de L0 à L4, du simple signal à la cause
établie. Un constat n'est jamais attribué à la conception par absence de preuve : une mesure
manquante ou partielle laisse le constat au niveau où les preuves le placent.

## Preuves *(à venir)*

Les constats de conformité reviennent à Argos Architect comme preuves signées (Ed25519, avec
l'identifiant de la clé). Les clés métier y sont remplacées par leur HMAC, et une preuve rejouée est
refusée.

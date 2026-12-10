# Concepts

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
empreinte, et Kex n'a rien à reconfigurer. Le schéma JSON est publié par MyArchitect.

## Dépôt des manifestes et événement « manifeste publié »

Un manifeste publié est rangé dans le **dépôt des manifestes**, un fichier par composant et par
commit : `/manifests/<component_id>/<commit>.json`. Un fichier publié n'est jamais remplacé : le
contrat d'un commit ne change pas après coup, et une deuxième publication du même commit reçoit un
`409`, que l'éditeur traite comme un rejeu. Le dépôt garde ainsi tout l'historique, et Kex y rattrape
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
source de données. Une ENF sans source de mesure est marquée `NON_SUPERVISED` côté Kex plutôt que
réputée respectée.

## Observation d'un processus

Côté Kex, un processus supervisé déclare où l'observer en champs typés : topics, groupes de
consommateurs, clé métier, file de rejets et sa source, composant. Ce sont ces champs que liront la
réconciliation et la conformité ; une phrase libre reste une note pour le modèle.

## Métrique gérée

Une métrique créée dans Kafka Explorer par un réconciliateur, et non à la main. Elle porte un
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

## Qualification des constats *(à venir)*

Un écart entre l'attendu et l'observé est qualifié de L0 à L4, du simple signal à la cause
établie. Un constat n'est jamais attribué à la conception par absence de preuve : une mesure
manquante ou partielle laisse le constat au niveau où les preuves le placent.

## Réconciliation *(à venir côté Kex)*

Le passage d'une proposition de supervision à une configuration en place suit des états explicites :
`PROPOSED` → `APPROVED` → `APPLYING` → `APPLIED` → `VERIFIED`. Un humain approuve ; l'approbateur
n'est pas l'exécutant ; une reprise après panne ne crée pas de doublon.

## Preuves *(à venir)*

Les constats de conformité reviennent à MyArchitect comme preuves signées (Ed25519, avec
l'identifiant de la clé). Les clés métier y sont remplacées par leur HMAC, et une preuve rejouée est
refusée.

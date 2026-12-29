# Intégrer un fournisseur de modèle LLM dans Argos

> Fait partie de la [suite Argos](https://devdownin.github.io/Argos/) : **Argos Portal** · [Argos Explorer](https://github.com/devdownin/Kafkaexplorer) · [Argos Supervisor](https://github.com/devdownin/Kex-anHarness) · [Argos Architect](https://github.com/devdownin/myarchitect) · [Argos RAG](https://github.com/devdownin/SpectraLLM) · [Argos Pocket](https://github.com/devdownin/kex-pocket)

La pile Docker Compose Argos ([`compose.yml`](../compose.yml)) prend en charge nativement **cinq
fournisseurs LLM hébergés** — **OpenRouter**, **Anthropic**, **OpenAI**, **Google Gemini** et
**Mistral AI** — ainsi que des moteurs locaux (`llama.cpp`, `Ollama`, `vLLM`, **Argos RAG /
SpectraLLM**), sans dépendance SDK supplémentaire.

Un même fichier `.env` pilote à la fois **Argos Supervisor** (`kex`, qui converse, supervise et
investigue) et **Argos Explorer** (`explorer`, pour le Process Mining et l'assistant Flink SQL).
Vous pouvez utiliser le même fournisseur pour les deux services ou les panacher.

## 1. Tableau comparatif rapide

| Fournisseur | Type d'accès | Variable de clé | Supervisor (`KEX_AGENT_LLM_PROVIDER`) | Explorer (`CLAUDE_PROVIDER`) | Modèles par défaut (Supervisor / Explorer) | Console clé API |
|---|---|---|---|---|---|---|
| **OpenRouter** *(défaut)* | Passerelle hébergée (tiers) | `OPENROUTER_API_KEY` | `openrouter` | `OPENROUTER` | `openai/gpt-oss-120b:free` / `openai/gpt-4o-mini` | https://openrouter.ai/keys |
| **Anthropic** | Direct fournisseur | `ANTHROPIC_API_KEY` | `anthropic` | `ANTHROPIC` | `claude-opus-5` / `claude-3-5-sonnet-20241022` | https://console.anthropic.com/ |
| **OpenAI** | Direct fournisseur | `OPENAI_API_KEY` | `openai` | `OPENAI` | `gpt-4o` / `gpt-4o-mini` | https://platform.openai.com/api-keys |
| **Google Gemini** | Direct fournisseur | `GEMINI_API_KEY` | `gemini` | `GEMINI` | `gemini-2.5-flash` / `gemini-2.5-flash` | https://aistudio.google.com/apikey |
| **Mistral AI** | Direct fournisseur | `MISTRAL_API_KEY` | `mistral` | `MISTRAL` | `mistral-large-latest` / `mistral-small-latest` | https://console.mistral.ai/api-keys |
| **Local** *(privé)* | Sur votre machine / LAN | *(aucune)* | profil `ollama` ou `vllm` | `LLAMA_CPP` ou `SPECTRA` | modèle GGUF / local servi | — |

> **Confidentialité :** avec **OpenRouter**, les prompts et extraits de messages Kafka transitent
> par une passerelle tierce avant d'atteindre le fournisseur du modèle. Les quatre fournisseurs
> **directs** suppriment cet intermédiaire. Pour qu'aucune donnée ne quitte votre réseau, utilisez
> un serveur local (`llama.cpp`, `Ollama`, `vLLM` ou **Argos RAG / SpectraLLM**).

## 2. Recettes `.env` prêtes à l'emploi

Commencez par copier le modèle et générer les trois jetons de sécurité obligatoires :

```bash
cp .env.example .env
# Renseigner dans .env :
# EXPLORER_MCP_AUTH_TOKEN=$(openssl rand -hex 32)
# MYARCHITECT_MCP_AUTH_TOKEN=$(openssl rand -hex 32)
# KEX_AGENT_API_KEY=$(openssl rand -hex 32)
```

Ajoutez ensuite l'un des blocs ci-dessous dans `.env`, puis lancez `docker compose up -d`.

### OpenRouter (défaut — un compte, plusieurs fournisseurs)

Idéal pour évaluer rapidement différents modèles avec une seule clé :

```dotenv
KEX_AGENT_LLM_PROVIDER=openrouter
CLAUDE_PROVIDER=OPENROUTER
OPENROUTER_API_KEY=sk-or-v1-...
OPENROUTER_MODEL=openai/gpt-oss-120b:free   # ou tout modèle compatible tool-calling sur openrouter.ai/models
```

### Anthropic Claude (en direct)

Appel direct à `https://api.anthropic.com`, recommandé pour les investigations longues et le cache
de prompt :

```dotenv
KEX_AGENT_LLM_PROVIDER=anthropic
CLAUDE_PROVIDER=ANTHROPIC
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-opus-5               # ou claude-sonnet-4-6 / claude-haiku-4-5
```

### OpenAI (en direct)

Appel direct à `https://api.openai.com/v1` (sortie structurée et appel d'outils natifs) :

```dotenv
KEX_AGENT_LLM_PROVIDER=openai
CLAUDE_PROVIDER=OPENAI
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o                         # ex. gpt-4o, gpt-4.1, gpt-4o-mini
```

### Google Gemini (en direct)

Appel direct au point d'accès officiel compatible OpenAI de Google Gemini
(`https://generativelanguage.googleapis.com/v1beta/openai`) — aucun SDK Google à installer :

```dotenv
KEX_AGENT_LLM_PROVIDER=gemini
CLAUDE_PROVIDER=GEMINI
GEMINI_API_KEY=AIza...
GEMINI_MODEL=gemini-2.5-flash               # ex. gemini-2.5-flash, gemini-2.5-pro
```

### Mistral AI (en direct)

Appel direct à `https://api.mistral.ai/v1` (hébergement européen, appel d'outils et sortie
structurée natifs) :

```dotenv
KEX_AGENT_LLM_PROVIDER=mistral
CLAUDE_PROVIDER=MISTRAL
MISTRAL_API_KEY=...
MISTRAL_MODEL=mistral-large-latest          # ex. mistral-large-latest, mistral-small-latest
```

## 3. Panacher deux fournisseurs

Les variables de **Supervisor** (`KEX_AGENT_LLM_PROVIDER`) et d'**Explorer** (`CLAUDE_PROVIDER`)
sont indépendantes. Par exemple, utiliser **Anthropic** ou **Mistral Large** pour les investigations
de Supervisor et **Google Gemini Flash** (ou **OpenAI `gpt-4o-mini`**) pour le Process Mining
d'Explorer :

```dotenv
# Argos Supervisor -> Mistral Large
KEX_AGENT_LLM_PROVIDER=mistral
MISTRAL_API_KEY=...
MISTRAL_MODEL=mistral-large-latest

# Argos Explorer -> Google Gemini Flash (préciser CLAUDE_API_KEY si plusieurs clés coexistent)
CLAUDE_PROVIDER=GEMINI
CLAUDE_API_KEY=AIza...
CLAUDE_MODEL=gemini-2.5-flash
```

> **Note multi-clés :** si plusieurs variables `*_API_KEY` sont exportées en même temps dans `.env`,
> définissez explicitement `CLAUDE_API_KEY` pour lever toute ambiguïté côté **Argos Explorer**. Côté
> **Argos Supervisor**, chaque valeur de `KEX_AGENT_LLM_PROVIDER` lit strictement sa propre clé.

Pour aller plus loin côté Supervisor (routage multi-modèles par tâche `CHAT` / `TRIAGE` /
`DIAGNOSTIC` / `SQL` avec repli automatique et disjoncteurs), consultez le guide complet
[Argos Supervisor — Choisir le fournisseur de modèle](https://github.com/devdownin/Kex-anHarness/blob/main/docs/CONFIGURATION.md#choisir-le-fournisseur-de-modele).

Pour les réglages avancés côté Explorer (fenêtre de contexte, politique `openrouter-data-collection`,
modèles locaux `llama.cpp` et `SpectraLLM`), consultez
[Argos Explorer — LLM Provider Guide](https://github.com/devdownin/Kafkaexplorer/blob/main/docs/LLM-PROVIDERS.md).

## 4. Vérifier l'intégration après démarrage

1. **Vérifier la configuration résolue d'Argos Supervisor** (aucune clé n'est jamais renvoyée) :

   ```bash
   curl -fsS -H "Authorization: Bearer $KEX_AGENT_API_KEY" \
     http://localhost:8081/api/agent/llm | jq .
   ```

   Contrôlez les champs `provider`, `model`, `baseUrl`, `apiKeyConfigured: true` et `gateway`
   (`false` pour Anthropic, OpenAI, Google Gemini et Mistral AI en direct ; `true` pour OpenRouter).
   Les mêmes informations sont visibles en lecture seule dans la console (`http://localhost:8081`,
   onglet **Configuration**).

2. **Tester un appel réel sur Argos Explorer** :
   - Ouvrez `http://localhost:8080`, onglet **Config** ;
   - Vérifiez que le fournisseur, l'URL de base et le modèle correspondent à votre choix ;
   - Cliquez sur **Test LLM** (la sonde vérifie la connectivité et le modèle sans modifier la
     configuration en cours).

## 5. Dépannage rapide

| Symptôme | Cause fréquente | Correctif |
|---|---|---|
| `401 Unauthorized` dès le premier appel | Clé absente, expirée ou associée à un autre fournisseur | Vérifier la variable correspondant au fournisseur actif (`OPENAI_API_KEY`, `GEMINI_API_KEY`, `MISTRAL_API_KEY`, `ANTHROPIC_API_KEY`, `OPENROUTER_API_KEY`), puis `docker compose up -d --force-recreate kex explorer` |
| Explorer utilise la mauvaise clé quand plusieurs clés sont dans `.env` | `application.yml` lit `OPENROUTER` → `OPENAI` → `GEMINI` → `MISTRAL` → `ANTHROPIC` par ordre de repli | Définir explicitement `CLAUDE_API_KEY` dans `.env` ou enregistrer la clé dans l'écran **Config** d'Explorer |
| `404` sur Google Gemini | URL surchargée manuellement avec `/v1` en trop | Laisser `GEMINI_BASE_URL` / `CLAUDE_BASE_URL` vide (défaut : `https://generativelanguage.googleapis.com/v1beta/openai`) |
| `KEX_AGENT_LLM_PROVIDER=openai` part encore vers OpenRouter | `OPENROUTER_API_KEY` présent mais `OPENAI_API_KEY` vide (rétrocompatibilité) | Définir `OPENAI_API_KEY` (et vider `OPENROUTER_API_KEY` si inutile) |
| Le cycle de supervision échoue sur le schéma JSON ou n'appelle aucun outil | Modèle choisi sur OpenRouter sans support *tool calling* ou *structured outputs* | Choisir un modèle prenant en charge les deux (indiqué dans l'écran **Configuration** de Supervisor et le sélecteur **Browse models** d'Explorer) |
| `429 Too Many Requests` sur OpenRouter | Plafond du tiers gratuit (~20 req/min) atteint lors d'un cycle multi-outils | Passer sur un fournisseur direct (Gemini, Mistral, OpenAI, Anthropic) ou un modèle payant OpenRouter |

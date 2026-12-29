# ARGOS Brand & Visual Identity Guidelines

> Canonical visual tokens and SVG assets live in [`ui/tokens.json`](ui/tokens.json), [`ui/apps.json`](ui/apps.json), and [`ui/dist/brand/`](ui/dist/brand/) (mirrored to [`site/brand/`](site/brand/) and verified by [`ui/tests/test_ui.py`](ui/tests/test_ui.py)).

---

## 1. Brand Architecture

**ARGOS** is the umbrella brand; the six applications are complementary products that share a recognizable visual system while keeping distinct product accents.

- **Suite Philosophy:** *Understand systems. Anticipate incidents. Master complexity.*
- **Design Principles:** Contemporary technical design, restraint and clarity, controlled WCAG AA contrast (≥ 4.5:1 for text, ≥ 3:1 for UI outlines), immediate suite recognition, zero amateur clutter.
- **Technical Identifiers:** Renaming user-facing labels under the ARGOS brand never breaks existing technical contracts — repository names, Docker image names, CLI commands, MCP tool prefixes, and environment variables keep their technical names.

---

## 2. Official Application Matrix & Color Palette

All brand marks anchor on **ARGOS Dark Navy (`#071B3A`)** in light mode and **Deep Slate (`#0B1220`)** in dark mode, paired with each product's dedicated identity color.

| Application | Code | Positioning | Identity Token | Light Token | Dark Token | Brand Mark Accent (SVG) |
|---|---|---|---|---|---|---|
| **Argos Portal** | `AS-PTL` | *The Unified Operations Portal* | `ar-id-portal` | `#0866C6` | `#6FB1F7` | `#0866C6` (Blue) |
| **Argos Architect** | `AS-ARC` | *Understand Your System Architecture* | `ar-id-architect` | `#00738A` | `#00B4D8` | `#00B4D8` (Cyan) |
| **Argos Explorer** | `AS-EXP` | *Explore. Investigate. Understand.* | `ar-id-explorer` | `#006FC6` | `#4DAFFF` | `#008BF8` / `#00B4D8` (Vivid Blue) |
| **Argos Supervisor** | `AS-SUP` | *Monitor. Detect. Correlate. Act.* | `ar-id-supervisor` | `#A35700` | `#F38D18` | `#F38D18` (Orange) |
| **Argos RAG** | `AS-RAG` | *Private, Cited Operational Knowledge* | `ar-id-rag` | `#5E43C0` | `#A78BFA` | `#6D4AFF` / `#7C5CFF` (Violet) |
| **Argos Pocket** | `AS-PKT` | *Mobile SRE Cockpit* | `ar-id-pocket` | `#9D2466` | `#F472B6` | `#9D2466` / `#F472B6` (Magenta) |

> **Usage rule (`ui/README.md`):** Product identity colors (`ar-id-*`) are reserved for product badges, logos, and navigation markers. Interactive controls across all web UIs share a single accessible accent token (`ar-accent`: `#0F6F68` light / `#6CC9BD` dark) so buttons, focus rings, and links behave identically across the suite.

### Shared Surface & Semantic Tokens (`ui/tokens.json`)

| Category | Token | Light Mode | Dark Mode | Purpose |
|---|---|---|---|---|
| **Surfaces** | `ar-bg` | `#F3F6FA` | `#0C1117` | Page background |
| **Surfaces** | `ar-surface` | `#FFFFFF` | `#141B24` | Cards, panels, tables |
| **Surfaces** | `ar-raised` | `#EAEFF5` | `#1D2632` | Elevated bars, headers |
| **Typography** | `ar-ink` | `#17212E` | `#E7ECF2` | Primary copy |
| **Typography** | `ar-ink-2` | `#4A586A` | `#A5B1C0` | Secondary labels & metadata |
| **Borders** | `ar-line` | `#D3DBE5` | `#2B3645` | Hairlines & table rules |
| **Interactive** | `ar-accent` | `#0F6F68` | `#6CC9BD` | Primary interactive accent |
| **Semantic** | `ar-ok` | `#17693D` | `#6DDB9A` | Healthy / verified / conform |
| **Semantic** | `ar-warn` | `#8A4B00` | `#F3BD62` | Degraded / drift / warning |
| **Semantic** | `ar-err` | `#B42332` | `#F79292` | Critical / error / failed |
| **Semantic** | `ar-info` | `#1F5FA8` | `#8FBDF5` | Informational / in progress |
| **Semantic** | `ar-pending` | `#6A3FA8` | `#C6AEF6` | Pending human approval |
| **Semantic** | `ar-unknown` | `#4A586A` | `#A5B1C0` | Unmeasured / `UNKNOWN` state |

### Typography

- **UI & Documentation Sans:** `Inter` (bundled in `ui/dist/fonts/`).
- **Code, Identifiers & Metrics:** `JetBrains Mono` (bundled in `ui/dist/fonts/`).
- **Icons:** Lucide icons (`ui/dist/icons/`).

---

## 3. Official Brand Assets

All canonical brand files live in [`ui/dist/brand/`](ui/dist/brand/):

- **Suite Wordmarks (`1200×320`):** `argos-logo.svg` (light), `argos-logo-dark.svg` (dark).
- **Suite Symbols (`512×512`):** `argos.svg`, `argos-mono.svg`, `argos-white.svg`.
- **Per-Application Marks (`512×512` SVG + `32×32` & `180×180` PNG):**
  - `portal.svg` / `portal-dark.svg`
  - `architect.svg` / `architect-dark.svg`
  - `explorer.svg` / `explorer-dark.svg`
  - `supervisor.svg` / `supervisor-dark.svg`
  - `rag.svg` / `rag-dark.svg`
  - `pocket.svg` / `pocket-dark.svg`

### README Hero Convention

Every ARGOS repository README renders its light/dark adaptive brand mark using `<picture>`:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="path/to/<app>-dark.svg">
  <img src="path/to/<app>.svg" alt="Argos <App>" width="96">
</picture>
```

---

## 4. Editorial & Visual Honesty Standards

1. **The product first:** A product README or site opens on the problem its user has and what the product does about it, then shows it, then explains how to run it. Technical detail follows. The structure belongs to the product: do not copy the section list of a sibling repository.
2. **The suite once:** The suite is presented in full in this repository only. Elsewhere it is a reminder of one or two sentences with a link here, never the list of applications, their table or the design-to-runtime diagram. A sibling is named where the product really uses it.
3. **Real screenshots only:** Embed only authentic captures of running applications (preferring adaptive `<picture>` light/dark pairs where both exist). Never fabricate concept mockups or depict unimplemented UI.
4. **Verified architecture diagrams only:** Every solid arrow in a Mermaid diagram must correspond to code or Compose wiring verified in the repositories. Mark future integrations with dashed arrows and an explicit `(Planned)` label.
5. **Honest naming of technical bricks:** Present **AMIS** as the Monitoring Integration Service built inside Argos Supervisor (`AS-SUP`), never as a separate user application.
6. **Syncing brand copies:** Update source assets in `Argos/ui/` and synchronize downstream copies using [`ui/check_ui.py`](ui/check_ui.py) — never hand-edit synchronized copies.

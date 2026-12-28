# ARGOS UI changelog

A fix is a patch version, an addition a minor one. Removing or renaming a token, a class, a message
key or a contract field is a major version, announced one minor version earlier.

## 1.1.0

- Accessible mobile navigation drawer (`dialog.ar-drawer`, `.ar-drawer-panel`, `.ar-drawer-trigger`) in `src/components.css` and `templates/shell.html`.
- Suite application switcher popover (`.ar-switcher`, `.ar-switcher-panel`, `.ar-switcher-item`) using native Popover API + CSS Anchor Positioning with JS fallback (`dist/switcher.js`).
- Shared host language cookie `argos_lang` (`en` / `fr`) alongside `argos_theme`, `<meta name="color-scheme">` sync in `dist/theme.js`, `color-scheme: light dark` default in `build.py`, and updated `contracts/preferences.schema.json`.
- Shared messages for menu and suite switcher (`common.menu`, `common.close_menu`, `suite.switcher`, `suite.current`).

## 1.0.0 (unreleased)

- Tokens for the light and dark themes, components, icons and fonts.
- Shared messages in English (default) and French.
- Application names and codes (`apps.json`).
- Contracts: identity, error, preferences.
- Reference HTML shell.
- Argos visual identity: the suite logo and symbol, one icon per application (`dist/brand/`, `ar-appicon`),
  including Argos RAG (`AS-RAG`, `ar-id-rag`, `brand/rag`) and Argos Pocket (`AS-PKT`, `ar-id-pocket`, `brand/pocket`).
  The application colours follow it, darkened or lightened until text on them reads at 4.5:1.
- `whoami.schema.json`: accepts the `alerts` role (Keycloak/Alertmanager) and optional `tenant`.
- `check_ui.py`: installs a copy in an application, then fails when the copy is edited.

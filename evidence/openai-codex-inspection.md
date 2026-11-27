# /Applications/ChatGPT.app — inspection notes

Date: 2026-10-20 (app files stamped Oct 20 23:15)

## Identity
- CFBundleIdentifier `com.openai.codex`, CFBundleName "ChatGPT", display name "ChatGPT",
  alternate name "Codex". Internal package: `openai-codex-electron`, version `26.1016.51333`,
  CFBundleVersion 21161. Bundle signature `OAIO`, LSApplicationCategoryType developer-tools.
- URL schemes: `codex` (+ ASWebAuthenticationSession browser capabilities).
- Signed by "Developer ID Application: OpenAI OpCo, LLC (2DC432GLL2)", hardened runtime,
  notarization stapled, TeamIdentifier 2DC432GLL2.
- ElectronAsarIntegrity pinned in Info.plist: Resources/app.asar SHA256
  454ce29c0bc1a4bcbfc30504d8713a283d7d8afb08209b2aed8b066b2c6bff20.
- Chromium 155.0.8059.80 (ChromiumBaseBundleVersion 8059.80), macOS 15.5 SDK, min macOS 13.
- NSAllowsArbitraryLoads = true; NSAppleEventsUsageDescription present (drives other Mac apps).

## Layout
- Contents/MacOS/ChatGPT — 71 KB stub launcher.
- Frameworks: "Codex Framework.framework" (thin loader) + Sparkle.framework (auto-update,
  fed by https://updates.oaistatic.com/codex/app/appcast).
- PlugIns/CodexDockTilePlugin.docktileplugin.
- Resources/app.asar — 626 MB packed, 21,346 entries (16 unpacked).
  - webview/assets — 598 MB across 20,206 files: 14,971 .js, 2,388 .svg, 937 .webp,
    871 .json, 554 .png, 333 .css, 33 .wasm, 25 woff2, 3 .mp4/.xlsx/.pptx/.docx.
  - .vite/build — 11 MB, 37 chunks. Entry `early-bootstrap.js` ->
    `main-JI9qDiXp.js` (4.1 MB), `worker.js` (2.5 MB), `browser-page-preload.js` (535 KB),
    `browser-background-switches-oSaaOz4s.js`, `application-network-startup-*`,
    `startup-requirements-*`, `mcp-app-attachment-*`, `conversation-turn-mutations-*`.
  - node_modules: @worklouder (10 MB), better-sqlite3, objc-js, node-pty, node-addon-api.
  - native-menu-locales/*.json (~70 languages) + webview locale chunks (5-6 MB each).
- Resources/codex-cli: nested CodexCLI.app, bin/codex, codex-resources/voice
  (codex-voice-host + libglib/libgio/libffi), codex-package.json version 0.163.0-alpha.11.
- Resources/cua_node: "computer use agent" Node runtime, node 24.21.0-cua.2,
  runtime archive 0.0.33/20261020111233, bin/node_repl.
- Resources/default_app — Electron default shell (main.js/preload.js/index.html), unused in prod.
- Resources/artifact-template-picker.

## Start-up behavior visible in early-bootstrap.js
- Force-enables Chromium features `WebMCP` and `DevToolsWebMCPSupport`.
- `owl-scoped-user-agent-*` switches: appends `CodexBrowser` UA and scopes it to
  openai.com, chatgpt.com, chatgpt.site, chatgpt-team.site when packaged.
- Dev-only escape hatch: `CODEX_ELECTRON_CHROMIUM_SWITCHES` JSON of extra Chromium switches.
- Disables blink feature `ReplacedNormalFlowStackingInlinePaint`; enables
  `DocumentPolicyIncludeJSCallStacksInCrashReports`.

## Network surface found in extracted JS
- https://chatgpt.com, /backend-api, /s/, /codex, /pricing/credits, /admin, /space/,
  /cloud-environments/new; chatgpt-staging.com; ab.chatgpt.com/v1 (+ /sdk_exception);
  api.openai.com/auth, /profile; chat.openai.com/ces/v1/telemetry/intake;
  Statsig (statsigcdn.openai.com, statsigapi.net, api.oaistatsig.com);
  persistent.oaistatic.com (codex-app-prod / codex-app-beta windows release JSONs);
  oaisidekickupdates.blob.core.windows.net/owl; updates.oaistatic.com codex appcast;
  cloudflare-dns.com/dns-query.
- Chrome extension IDs referenced: codex `lfkehkpjohcoelkpembgemeipeppanef`,
  chatgpt `hehggadaopoacecdllhhajmbjkdcmajg`, Edge `odlomjlbamekndcpllcnffbgeohgkmjh`.

## Internal names / codenames spotted
- Model slugs: `gpt-5.6-terra`, `gpt-5.6-sol`, `gpt-6-luna`, `gpt-6.1-sol`.
- Telemetry keys: codex_app, codex_apps, codex_pages, codex_desktop, codex_cloud,
  codex_approval_kind, codex_delegation, codex_app_browser, codex_artifacts, codex_fast_mode,
  codex_rollout_api_key_model_discovery, codex_rollout_api_key_daybreak,
  codex_web_routing_free_v2_group, codex_ephemeral_{visualization,generation}_model_slug,
  codex_ambient_suggestions{,_safety}_model_slug, codex_optimistic_steering_*.
- "aeon" entities with avatar_type `orbit` / `rendered-interactive` / `codex-pet`
  (orbit-characters.wasm, single-thread variant), endpoints `/tbo/{tbo_id}`, codex-pet
  pet_id + snapshot manifest.
- Other feature strings: codex-micro (69 hits), codex-claude-import (6),
  codex-workspaces/worktrees/runtimes/sandbox/plugin/automation.

## Note on patching
app.asar is integrity-pinned via ElectronAsarIntegrity and the bundle is notarized with a
sealed resource list, so editing the archive in place breaks the seal and the live app's
own integrity check. Anything experimental is better run from a copy of app.asar elsewhere.

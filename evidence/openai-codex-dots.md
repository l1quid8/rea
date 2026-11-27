# "dots" in ChatGPT.app / Codex 26.1016.51333

Source: `openai-codex-extract/` (main process `.vite/build/main-JI9qDiXp.js`, webview
`webview/assets/app-initial-f3e281fb9a71.js`, settings catalog `src-CSKkIr_z.js` / `worker.js` /
`app-shared-60f4bb85435f.js`). All quotes below are verbatim from those bundles.

## What a dot is

A **dot is an assistant persona owned by the user**, not a UI element. Evidence:

- i18n message ids carry a `productName` of literally `dot`:
  `values:{productName:\`dot\`}` on `restricted.aeon.renameDialog.ariaLabel.productName.dot`,
  `sidebarElectron.aeonRouteNavLink.productName.dot`, `sidebarFeatureNavigation.orbit.yourAssistant.dot.brandName`.
- The i18n `description` fields say so explicitly: *"The lowercase product name dot is not
  translated."* and *"productName is the untranslated term for the user's agent"*. So `dot` is a
  codename that ships through a brand-name substitution.
- Underlying entity is an **aeon** with `aeon_kind === 'orbit'`. A dot's id **is** an orbit id:
  `dXt(e){return e.orbitId!=null||e.routeTemplate===hXt||e.routeTemplate===mXt}` and the thread
  scope key is `` `route:dot:${e.orbitId}` ``.
- `aeon_kind` values seen: `orbit` (13 hits), `space`, `comet`.

## Routes

Defined in one initializer: `wy='/dots'`, `fXt='/dots/start'`, `Ty='/dots/home'`,
`pXt='/dots/new'`, `mXt='/dots/thread/:threadId'`, `hXt='/dots/:id'`.

Reserved (excluded from the `:id` matcher, handled server-side):
`/dots/claim-email`, `/dots/approve`. No client implementation of those pages exists in the asar.

Aliases / entry points:
- `/o/:id` is an alias — main-process regex `/^\/(?:o|dots)\/([^/?#]+)(?:[?#].*)?$/u`, same
  `[home,new,claim-email,approve]` exclusion list.
- Deep link `codex://dots` (from `?target=dots`), resolved in bootstrap to `{kind:'dotsHome'}`,
  which main turns into `navigateToRoute(win, '/dots')`.
- `routeKind==='dotsHome'` case in the entry-point dispatcher, alongside `agentOnboarding`,
  `cloudEnvironmentCreate`, `pluginInstall`.

Path helpers: `aXt(id)` = `/dots/${id}`, `oXt(id)` = `/dots/thread/${id}`, `sXt(e)` = `/dots/${e}`,
`cXt(e)` = is `/dots` or `/dots/start`, `lXt(path)` = extract id or `undefined` for reserved paths.

## The dot's computer + browser surface

A dot has its own cloud computer and drives a browser. The browser-use registry distinguishes
surfaces via `browserSurface`:

- `` let p=[]; t.externalBrowserUse&&p.push(`chrome`), t.inAppBrowserUse&&(p.push(`iab`), t.dotBrowserUse&&p.push(`dot`), t.mcpAppsBrowserUse&&p.push(`mcpapps`)) ``
- Capability override keyed on the surface:
  `` apiSupportOverrides:{"Browser.user":t.browserSurface===`dot`, "BrowserUser.getTabContext":!1, ...} ``
  i.e. **only a dot may use `Browser.user` (see/claim the human's tabs)**. Outside the dot surface
  both `getUserTabs` and `claimUserTab` throw `` Error(`browser.user is unavailable.`) ``.
- `` async claimUserTab(e){ ... if(typeof e.turn_id!==`string`||e.turn_id.length===0) throw Error(`claimUserTab requires a turn_id`) ``

### Tab claim arbitration (`cU`, `dotTabClaims`)

A tiny mutex per `routeKey\0browserTabId`:

```
var cU=class{claims=new Map;
 get(e,t){return this.claims.get(`${e}\0${t}`)}
 claim(e,t,n){let r=this.get(e,t);
   if(r!=null&&(r.sessionId!==n.sessionId||r.releasing))
     throw Error(`Tab is busy: thread ${r.sessionId} currently holds control.`);
   return r?.owner===n.owner&&r.turnId===n.turnId?r:(this.claims.set(`${e}\0${t}`,n),n)}
 ...
```

Owner token is `dotClaimOwner=Symbol('dot-tab-owner')`. Claims carry `{owner, sessionId, turnId}` and
a `releasing` flag. So **two dot threads cannot type into the same tab at once** — the second gets
"Tab is busy: thread <id> currently holds control."

Claim lifecycle hooks in the CDP/browser-use request path:
- `prepareDotSessionRoute(e)`: bails unless `browserSurface==='dot'`; requires a **dot thread and an
  active turn** (`` throw Error(`Dot browser requires a Dot thread and an active turn.`) ``), then
  resolves `getDotBrowserTarget(ownerWebContentsId, conversationId)`.
- `hasPreparedDotSessionRoute`, `beginDotSessionRouteCleanup` (sets `ending` →
  `` `Dot browser turn is no longer available.` ``), `disposeDotSessionRoutes(windowId, conversationId)`
  called from `handleWindowClosed`, `reassignRoute`, `disposeBrowserUseRoute`.
- `disposeBrowserUseRoute` / turn-end release only tabs the dot owns:
  `` t.browserSurface===`dot` ? this.ownsDotTab(t,e) : e.sessionControlled && n==null ``
- `getDotBrowserTarget` is wired as
  `` async(e,t)=>{ let r=this.options.appViewsByWebContentsId.get(e); ... let i=await n.u(await r.services).dotBrowser?.getTarget(t) ... } ``
  — a per-webContents `services.dotBrowser` handle.
- Mid-open cancellation: `` throw Error(`Dot tab claim ended while opening the tab.`) `` then releases.

## Messaging layer ("calpico")

The dot is texted, not just chatted to. Transport is a WebSocket subscription:

- topics `calpico-chatgpt-messaging` / `calpico-chatgpt-messaging-all`, URL from
  `GET /celsius/ws/user` → `websocket_url`.
- event types: `calpico-room-read-receipt`, `calpico-is-responding-heartbeat` (typing),
  `calpico-message-add`, `calpico-message-update`, `calpico-message-task-associated`,
  `calpico-room-update` (`room.aeon_id`), `calpico-room-read`, `calpico-room-metadata-update`,
  `calpico-room-leave`.
- MCP-ish connectors: `connector_openai_aeon_chatgpt_messaging` (`send_message`,
  `aeon_send_message`, `send_voice_memo`, `send_message_with_effect`, `reply_to_message`),
  `connector_openai_orbit_user_channel`.
- Error code `restricted.aeon.messaging.deliveryUnknown` — "Message delivery is unknown; check the
  conversation before sending again" (so sends are not idempotent-guaranteed).

## Primary dot ("used for texting")

Stored selection, cache key `primary-aeon-selection-v1`, query key `['primary-aeon', accountId, userId]`:

```
{accountId, userId, response:{selection:{
   thread_id, generation, selected_at,
   aeon_id: string|null|undefined,
   available: boolean,
   messaging_room_id: string|null|undefined }}}
```

- `` throw Error(`Your primary dot requires an authenticated account`) ``
- eligibility-change sentinel: `new DOMException('Primary dot eligibility changed','AbortError')`
- one primary per **pair** of account+user id (`restricted.primaryAeon.make` = "Use for texting",
  `.remove` = "Stop using for text", `.textingIndicator` = "Used for texting").

## Mini overlay integration

Mini is the floating overlay (`Alt+Space` macOS / `Super+Alt+P` else, command `openAvatarOverlay`,
menu title "Toggle Mini"). It has two presentation modes — **pet** and **dot**:

- storage key `mini-orbit-preference-v1` = `{accountId, agentId, petVisibleBeforeOrbit}`
- onboarding defaults Mini into dot mode: log `` `Defaulted Mini to Dot mode during onboarding` ``
- strings: "Chat with your dot in Mini, or right click for more options",
  "Right click to switch to your dot anytime"
- `restricted.orbit.voiceCall.*` → the dot also does voice calls inside the overlay.
- `settings.nav.miniAndPets` → the settings page is "Mini & Pets".

## Sidebar

- `sidebarElectron.orbitThreads.dot` = "Your dot"; empty state `sidebarElectron.orbitThreads.empty.dots` = "No dots"
- `sidebarElectron.aeonThreads.v2` = "Agents" (v2 rename)
- `sidebarElectron.addOrbit` = "Add", `sidebarFeatureNavigation.orbit.loading.productName` = "Loading your {dot}…"
- `sidebar.recents.showYourDot.productName` "Your {dot}'s chats", `.hideYourDotChats.productName`
  "Hide all chats from your {dot}", `.yourDotSaveError` "Couldn't save sidebar preference"
- unread badge driven by `has_unread_turn` → `showUnreadDot`

## Agent actions on a dot

Pause / Resume (`Pausing…`, `Resuming…`, `Paused`), pin / unpin, rename, delete
(`restricted.aeon.resetOrbit.action.named.dot`), archive thread, side chat, compact/detailed view.
Failure strings are deliberately "unconfirmed" rather than "failed":
`Could not confirm that your dot paused` / `... that your {dot} resumed` —
so these are async commands against a remote runtime, reconciled later.
Runtime error codes found: `aeon_pause_failed`, `aeon_resume_failed`,
`aeon_initialization_not_received`, `aeon_runtime_reconciliation_failed`,
`cloud_aeon_profile_unavailable`, `orbit_name_not_allowed`, `aeon_wait_agent_disabled`,
`aeon_reply_text_only`, `aeon_child`.

## Gating

- Desktop feature flag **`dotBrowserUse`**, default `false`:
  `` dotBrowserUse:!1 `` in the availability defaults, and it is part of the reconcile key passed to
  the bundled-plugin reconciler (`JSON.stringify({...,inAppBrowserUse,dotBrowserUse})`).
- Settings keys: `notifications-dot-enabled` ("Whether dot message notifications are shown",
  used to suppress `agent-message` notifications) and `sidebarShowYourDotInRecents`
  ("Whether Recents includes chats created by your dot", default true, `agentAccess:'hidden'`).
- Request attribution: when `responsesapi_client_metadata.aeon_kind === 'orbit'`, the originator
  becomes `orbit_cca_desktop` / `orbit_cca_web` / `orbit_cca` — dot traffic is separated from normal
  Codex traffic at the API layer.
- Agent config for a dot: `isAeon && isDurable` → `"features.orchestrator_skills": true`,
  `"features.send_message_to_user_async": false`. So dots are durable agents with orchestrator
  skills on and async user-messaging off.
- Telemetry: histogram `codex_orbit` / `startup_stage`, log `Orbit startup stage`
  (`orbit.startup.stage` with `flow: reopen|create`, `boundary: room_mount|...`).

## Avatar / character link

`avatar_type` values `orbit`, `rendered-interactive`, `codex-pet`, `pet`; `avatar_manifest`
`{pet_id, snapshot}`; patched through `/tbo/{tbo_id}` with `pet_id` + snapshot manifest; backed by
`orbit-characters.wasm`. Guard: `` throw Error(`A legacy avatar cannot replace a rendered character`) ``.

## Not in the client

`/dots/claim-email` and `/dots/approve` are reserved path segments only — the app excludes them from
id parsing and otherwise doesn't implement them. They are server-rendered inside the web view.

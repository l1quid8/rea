# thread/startAeon: client request and remote boundary

The client constructs a configurable startup request, rather than shipping a recovered Dot handbook or memory implementation. Top-level instruction fields and dynamic-tool schemas can survive the durable config filter. A skill feature switch survives by default; a concrete skill catalogue is not constructed on this path. Explicit memory preferences can be sent, but local memory prompt/pipeline overrides are removed. The completed request is serialized and sent to the cloud backend over an authenticated WebSocket.

This is a static trace of available code plus a synthetic branch exercise. It is **not a captured request from Null**, nor a demonstrated Lantern storage operation. Exact runtime values depend on callers, feature flags, host state, policy and server responses.

## Provenance and coverage

Source: `/Applications/ChatGPT.app/Contents/Resources/app.asar`, read without modifying the application. See `provenance.json` for the archive SHA256, size, bundle version and identifier. The current frontend bundle is `app-initial-c95ddb62696e.js`; earlier investigations used a different archive with `app-initial-f3e281fb9a71.js`. The current archive was re-scanned directly instead of trusting old extracted code.

Installed bundle: `26.1016.61520`, build `21421`. Archive SHA256: `c9945f821fcbaf48424933a82860beac4dd4ad8b8a5444a75568fa6e38a1ad4b`.

`scan.mjs` scanned 15,271 packed JS/MJS/CJS entries for the recorded needles; this is a full packed JavaScript scan, not a claim of native binary disassembly or decoded compressed asset inspection. The 37 packed native build JavaScript modules were also extracted to trace transport and configuration bridges. `excerpts.json` contains 31 exact excerpts with entry SHA256, UTF-8 byte offset/length and excerpt SHA256. `verify.mjs` rereads every excerpt from the installed archive and checks hashes and exact bytes.

## Recovered call graph

```text
jpn.createConversation
  -> kpn.prepareConversation
     -> Epn(...).prepareStart()
        -> Dpn
           -> kpn.buildNewConversationParams
              -> Han
                 -> Bpe [import Wft from app-shared; implementation $ot]
                 -> optional dynamic-tool and instruction preparation
              -> $an -> lan [aeon defaults, model policy]
              -> Uan [compatibility/permission/history adjustment]
           -> Cpn [durable config allowlist]
           -> add apps, Orbit network requirements, explicit memory preferences
           -> return method thread/startAeon and request O
  -> requestClient.sendRequest(h.method, h.request, options)
  -> desktop request bridge / host request transport
  -> clientRequestQueue -> Pz.sendMessage
  -> durable serializer Zr [src-CSKkIr_z export la]
  -> connection.send(serialized JSON)
  -> authenticated cloud WebSocket
```

The native build has the corresponding `UM.buildNewConversationParams -> Kw -> tT -> HM -> BM` implementation. This is a second bundled implementation, not evidence of two runtime executions.

## Instructions: the exact assembly rules

The base request builder `$ot` returns these top-level fields: `cwd`, `model`, `modelProvider`, `serviceTier`, `config`, `approvalsReviewer`, permission-selection fields, optional `runtimeWorkspaceRoots`, `personality`, `ephemeral`, `baseInstructions`, `threadSource`, `mockExperimentalField`, `experimentalRawEvents`, `dynamicTools`. Its instruction assignment is:

```js
baseInstructions:c?.baseInstructions??null
```

`Han` passes the caller's `baseInstructions` into that builder. `baseInstructions` is **not** a field inside `config`, so `Cpn` does not strip it.

The normal desktop developer-instruction reader is disabled for aeon startup:

```js
let c=this.params.inputs.hasDesktopRuntime,
    l=c||this.params.inputs.hasDeveloperInstructions,
    u=l&&s.threadStartKind!==`aeon`
// later, in Han dependencies:
readDeveloperInstructions:u?this.params.configuration.readDeveloperInstructions:void 0
```

This proves that this particular instruction reader is skipped. It does not prove the agent receives no developer instructions. `Han` can still assemble `developerInstructions` from:

1. The running-summary instruction `Tan`, if the discovered tools include `update_running_summary`.
2. The writing-block instruction `Aan`, if `writingBlockInstructions` is true (the caller derives this from writing-block feature availability and everyday-work mode).
3. The caller's `additionalDeveloperInstructions`, appended with two newlines if an earlier developer instruction exists.

Actual concatenation for the third case:

```js
e.additionalDeveloperInstructions!=null&&(o.developerInstructions=o.developerInstructions?`${o.developerInstructions}\n\n${e.additionalDeveloperInstructions}`:e.additionalDeveloperInstructions)
```

The final durable filter only replaces `O.config`, clears `personality`, and handles workspace fields. It does not delete top-level `baseInstructions` or `developerInstructions`. The serializer also leaves these fields intact for `thread/startAeon`; it explicitly clears them for `thread/resume` instead.

**Confirmed:** the client has channels for caller-supplied base and additional developer instructions; aeon startup skips the standard desktop developer-instruction callback. **Unknown:** the actual strings supplied for Null, any server template, backend-added instructions, ordering in the final model prompt, or server acceptance/override behavior.

## Skills and agent defaults

`$an` checks an aeon model against `persistentModelPolicy.allowedModelIds` and falls back to `defaultModelId` if needed. For durable aeons it sets:

```js
"features.orchestrator_skills":!0,
"features.send_message_to_user_async":!1
```

`lan` additionally constructs:

```js
"features.concurrent_reasoning_summaries":!0,
"features.current_time_reminder.enabled":!0,
"features.code_mode.direct_only_tool_namespaces":[`mcp__codex_apps__hotline`],
"tools.experimental_request_user_input.enabled":!1
```

It sets top-level `approvalPolicy: "on-request"` and `approvalsReviewer: "auto_review"` for durable aeons. The non-durable aeon branch enables the sleep-tool flag; that branch is not this durable startup.

Important order: `Dpn` merges an explicit caller `config` **after** the builder defaults, so a caller can override these feature values. It then filters config. `features.concurrent_reasoning_summaries` and `tools.experimental_request_user_input.enabled` are absent from the allowlist and are dropped on this branch. The time-reminder, direct-namespace, orchestrator-skills and async-message keys are allowlisted.

**Confirmed:** a feature switch enables orchestrator skills by default. **Not recovered:** a skill ID list, skill paths, SKILL.md contents, a skill-selection request, a loaded skill manifest, or a mapping from that flag to PDF/memory skills. The dynamic app tools described below are a separate mechanism and cannot be equated with the orchestrator skill catalogue.

## Exactly which config can survive

`Cpn` retains only these exact flat keys (no prefix wildcard):

```text
model_reasoning_effort
model_verbosity
responsesapi_client_metadata
web_search
agents.max_threads
agents.max_depth
mcp_servers
features.code_mode
features.code_mode.direct_only_tool_namespaces
features.current_time_reminder.enabled
features.multi_agent
features.orchestrator_skills
features.send_message_to_user_async
```

After the allowlist, `Dpn` adds `apps` for durable aeons. If `responsesapi_client_metadata.aeon_kind === "orbit"`, `eon` derives `orbit_cca_desktop`, `orbit_cca_web`, or `orbit_cca`; a caller-supplied `serviceName` takes precedence. Orbit-attributed startup adds `network_requirements` only if its merged object has `enabled === true`. `ton` merges the object and dotted `network_requirements.*` entries. Metadata is retained as an object; we have not recovered Null's concrete metadata values.

Explicit reasoning effort becomes `config.model_reasoning_effort`. A `projectId` may also be added as a top-level field. Supplied browser environments become top-level `environments`. Durable starts clear local `cwd` and `runtimeWorkspaceRoots`, except the explicit cloud side-conversation branch preserves them. A saved environment configuration, when applicable and accepted by the delivery guards, can be converted by the serializer into environment-config references. This is environment routing, not a memory record.

## Memory: forwarding preferences, not a note operation

`Dpn` constructs preferences only when supplied:

```js
let k=p==null?null:{
  "memories.generate_memories":p.generateMemories,
  "memories.use_memories":p.useMemories
}
```

After durable filtering:

```js
k!=null&&(O.config={...O.config,...k})
```

Therefore explicit false values survive as well as true values. When preferences are absent, this code does not impose either value. Undefined properties are omitted by JSON serialization.

`Han` can construct `memories.read_prompt`, `memories.phase_one_prompt`, and `memories.phase_two_prompt` only when `allowMemoryPromptOverrides` is enabled; the builder enables it only for host `local`. Independently, none of those keys is in `Cpn`'s allowlist. `Dpn` can provisionally add `memories.version` and `memories.dual_write` from `inputs.memoryPipeline`, but these are also filtered out on the durable branch.

`readCreationInputs` selects the local pipeline only for desktop + local host + default mode + default thread kind + no side conversation + memories not explicitly disabled. The durable aeon path fails those mode/thread-kind requirements. The local selector's `memory/status` request is consequently not evidence of Dot memory retrieval.

**Confirmed:** two optional preferences can cross the startup boundary. **Not recovered:** a persistent-note write, retrieval query, note identifier, memory payload, Lantern fact, or backend store implementation. These preferences alone do not establish that Dot's claimed persistent notes use the Codex memory pipeline.

## Tools: schemas, MCP config, and what gets removed

The builder asks `readDynamicTools` with mode, thread kind, feature overrides, requested history mode and optional voice-tool settings. The renderer handler constructs tool specs through `Elu -> plu -> T1l`. Availability depends on host, feature gates, authentication, pages/project availability, voice state, version and other inputs. `T1l` wraps specs as `{type:"namespace",name:...,tools:[...]}` with individual function specs and optional deferred loading. See the complete captured `plu` function for every conditional branch.

`Han` first flattens tool names for bookkeeping, then uses this exact branch:

```js
o.dynamicTools=void 0,
e.registerDynamicTools!==!1&&(o.dynamicTools=e.usesDesktopMcp?[]:xme(n)),
e.usesDesktopMcp&&(o.config={...o.config,[yie(r.getAppServerVersion())]:a})
```

Thus:

- If dynamic registration is enabled and `usesDesktopMcp` is false: filtered dynamic schemas go in top-level `dynamicTools`.
- If `usesDesktopMcp` is true: `dynamicTools` is an empty array and tool names are written to the version-selected enabled-tools config key. Those flat keys are **not** in the durable allowlist; do not assume the enabled-tools key survives this startup branch.
- If no dynamic-tool reader is available, the initial builder's dynamicTools value is null. The bridge can time out to an empty tool list. No concrete list for Null was captured.

`xme` maps to shared function `kit`, which removes the function names `automation_update`, `create_thread`, `send_message_to_thread`, `fork_thread`, and `handoff_thread` both from standalone function entries and from a `codex_app` namespace. Other schemas/namespaces can remain. The builder separately disables the fork-thread tool branch when mode is durable or thread kind is aeon.

`mcp_servers`, if supplied as the exact nested config key, survives the allowlist. Dotted plugin MCP overrides do not survive merely because they name MCP tools. Local desktop configuration bridge `readMcpConfig -> buildMcpCodexConfig` can build browser/computer/other local MCP configuration, while nonlocal host handling is separately conditional on version, desktop MCP config and saved configuration. That shared infrastructure does not establish that every desktop MCP server is sent for Dot.

The durable wire serializer adds:

```js
o.config={...e.params.config,"features.mcp_app_ui":!0}
```

In this serializer, the ordinary `thread/start` branch also sets `pluginsMcp:{productSku:"codex"}`; its `thread/startAeon` branch is just `break`. Therefore that ordinary-start injection cannot be attributed to aeon startup. Any pre-existing caller field is a separate question.

The cloud request adapter normalizes service tier (`priority` to `fast`, allows listed tiers) and removes personality. In the request finalizer personality has already been cleared.

## Where the remote runtime takes over

The request selector is exact:

```js
method:w===`durable`&&T===`aeon`?`thread/startAeon`:`thread/start`
```

The creator sends the prepared method and request. For the durable host, message delivery calls the cloud serializer and then `i.send(d)`. The default long-lived host config points to:

```js
wss://codex-cloud-backend.chatgpt.com/
```

`L5` constructs the WebSocket transport, obtains ChatGPT authentication from the desktop auth client, supplies account/product context and authenticated protocols, and wraps the socket in `JZe`. That wrapper diverts an explicit schema of **read** methods to HTTP; `thread/startAeon` is not one of them, so its serialized message passes through to the socket. The lower transport constructs a WebSocket with the configured URL, headers/protocols and CA setup.

**Confirmed local boundary:** serialized startup request sent through the authenticated cloud connection. **Not visible here:** the server handler for `thread/startAeon`, the runtime's complete instruction/skill assembly, server defaults/validation, tool registry expansion, persistent-note storage or memory retrieval. The returned thread/model/permissions/environment fields are consumed locally; that consumption is not the remote implementation.

The separate `/onboarding/aeon-initialization` and message-admission paths exist in shared turn-submission code. They are not the handler implementation for this startup RPC. Existing Dot messaging also need not create a new aeon thread for every text.

## Verification and limits

`node evidence/dot-start-aeon/verify.mjs` rechecked all 31 excerpts against the current installed archive and exercised captured builder/default/filter/serializer functions with mocked I/O. Checks passed for instruction survival, skipped desktop instruction reader, tool filtering, allowlisted settings, dropped prompt/pipeline keys, re-added preferences, caller overrides, cleared local workspace fields, service attribution, approval defaults and transport UI injection. `verification.json` includes the explicitly synthetic example payload.

The harness mocks the initial base request builder and feature compatibility helpers; it is a focused branch check, not a complete desktop integration test. It performs no authenticated requests or remote operations. It does not prove that the backend accepts or obeys any synthetic field. Raw code and provenance are the primary evidence.

## Exact code index

- [excerpt 01-request-builder](excerpts.txt#L3): `/webview/assets/app-shared-2eda13eb7044.js`, byte 1676222, 744 bytes.
- [excerpt 02-instruction-tool-preparation](excerpts.txt#L9): `/webview/assets/app-initial-c95ddb62696e.js`, byte 2613332, 3173 bytes.
- [excerpt 03-builder-aeon-gates](excerpts.txt#L15): `/webview/assets/app-initial-c95ddb62696e.js`, byte 2819505, 1856 bytes.
- [excerpt 04-aeon-defaults](excerpts.txt#L21): `/webview/assets/app-initial-c95ddb62696e.js`, byte 2601590, 501 bytes.
- [excerpt 05-aeon-skills-model-policy](excerpts.txt#L27): `/webview/assets/app-initial-c95ddb62696e.js`, byte 2623498, 519 bytes.
- [excerpt 06-durable-filter](excerpts.txt#L33): `/webview/assets/app-initial-c95ddb62696e.js`, byte 2811923, 555 bytes.
- [excerpt 07-start-request-finalization](excerpts.txt#L39): `/webview/assets/app-initial-c95ddb62696e.js`, byte 2816660, 2627 bytes.
- [excerpt 08-send-start-request](excerpts.txt#L45): `/webview/assets/app-initial-c95ddb62696e.js`, byte 2825495, 2900 bytes.
- [excerpt 09-memory-pipeline-gate](excerpts.txt#L51): `/webview/assets/app-initial-c95ddb62696e.js`, byte 7675009, 1523 bytes.
- [excerpt 10-memory-pipeline-selection](excerpts.txt#L57): `/webview/assets/app-initial-c95ddb62696e.js`, byte 7673857, 966 bytes.
- [excerpt 11-network-config](excerpts.txt#L63): `/webview/assets/app-initial-c95ddb62696e.js`, byte 2624017, 225 bytes.
- [excerpt 12-host-mcp-selection](excerpts.txt#L69): `/webview/assets/app-initial-c95ddb62696e.js`, byte 3116289, 118 bytes.
- [excerpt 13-dynamic-tool-builder](excerpts.txt#L75): `/webview/assets/app-initial-c95ddb62696e.js`, byte 12468636, 2681 bytes.
- [excerpt 14-dynamic-namespaces](excerpts.txt#L81): `/webview/assets/app-initial-c95ddb62696e.js`, byte 12101233, 291 bytes.
- [excerpt 15-dynamic-tool-filter](excerpts.txt#L87): `/webview/assets/app-shared-2eda13eb7044.js`, byte 1641701, 178 bytes.
- [excerpt 16-dynamic-enabled-tools-key](excerpts.txt#L93): `/webview/assets/app-shared-2eda13eb7044.js`, byte 1641639, 240 bytes.
- [excerpt 17-dynamic-request-bridge](excerpts.txt#L99): `/webview/assets/app-initial-c95ddb62696e.js`, byte 3115042, 840 bytes.
- [excerpt 18-dynamic-request-handler](excerpts.txt#L105): `/webview/assets/app-initial-c95ddb62696e.js`, byte 12522207, 3400 bytes.
- [excerpt 19-thread-configuration-bridge](excerpts.txt#L111): `/.vite/build/main-JI9qDiXp.js`, byte 1460627, 329 bytes.
- [excerpt 20-mcp-config-builder](excerpts.txt#L117): `/.vite/build/main-JI9qDiXp.js`, byte 1480010, 1284 bytes.
- [excerpt 21-host-request-transport](excerpts.txt#L123): `/.vite/build/main-JI9qDiXp.js`, byte 752692, 2480 bytes.
- [excerpt 22-bridge-cloud-adapter](excerpts.txt#L129): `/.vite/build/main-JI9qDiXp.js`, byte 2171981, 2200 bytes.
- [excerpt 23-cloud-request-adapter](excerpts.txt#L135): `/.vite/build/src-CSKkIr_z.js`, byte 32855, 2994 bytes.
- [excerpt 24-wire-serializer](excerpts.txt#L141): `/.vite/build/src-CSKkIr_z.js`, byte 35849, 1959 bytes.
- [excerpt 25-message-delivery](excerpts.txt#L147): `/.vite/build/src-CsH31EEu.js`, byte 1210774, 2105 bytes.
- [excerpt 26-durable-endpoint](excerpts.txt#L153): `/.vite/build/main-JI9qDiXp.js`, byte 732815, 181 bytes.
- [excerpt 27-transport-selection-auth](excerpts.txt#L159): `/.vite/build/main-JI9qDiXp.js`, byte 3530009, 2040 bytes.
- [excerpt 28-http-read-wrapper](excerpts.txt#L165): `/.vite/build/main-JI9qDiXp.js`, byte 3326670, 4785 bytes.
- [excerpt 29-wrapper-read-schema](excerpts.txt#L171): `/.vite/build/main-JI9qDiXp.js`, byte 3325556, 1200 bytes.
- [excerpt 30-websocket-connect](excerpts.txt#L177): `/.vite/build/application-network-startup-BG13czUt.js`, byte 224723, 845 bytes.
- [excerpt 31-native-start-dispatch](excerpts.txt#L183): `/.vite/build/src-CsH31EEu.js`, byte 938519, 2618 bytes.

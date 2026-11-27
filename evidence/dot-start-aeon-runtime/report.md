# Actual Null startup payload: capture attempt

**Result: no runtime `thread/startAeon` payload captured.** No concrete instruction strings, memory preferences, dynamic-tool schemas, or MCP configuration can be attributed to Null from this inspection. This directory contains diagnostic observations and static code evidence, not a synthetic startup payload presented as a capture.

## Runtime observations

At `2026-10-22T08:14:59.455529Z` (01:14:59 PDT), `ps` showed three processes running bundled `cua_node` executables, but no `/Applications/ChatGPT.app/Contents/MacOS/ChatGPT` main process and no framework helper/renderer from that app. These tool processes do not establish a running Null desktop session. No ChatGPT/Codex-named TCP listener was present in the listener inventory. This does not exclude every possible IPC endpoint.

The newest desktop log modification was `2026-10-22T07:55:25.463956Z`. All 264 available desktop `.log` files, totaling 144,881,732 bytes at inspection time, were searched. There were:

- Zero lines containing `thread/startAeon`.
- Zero lines containing `baseInstructions`, `developerInstructions`, `dynamicTools`, `mcp_servers`, or `memories.generate_memories`.
- Zero lines containing the transport trace message `Sending message to transport`.
- 26 lines mentioning ordinary `thread/start`, principally request lifecycle metadata; these are not Null startup payloads.

The app's `Local Traces` directory contained zero files. A byte substring scan of 22 files in the top-level app IndexedDB, Local Storage and Session Storage found no requested startup field markers. This was not a decoded, exhaustive database/cache search and cannot rule out compressed or differently represented records.

Sources: `runtime-status.json`, `log-search.json`, `saved-state-search.json`. The user was asked to open ChatGPT and select Null for a live inspection; no subsequent live startup request was captured during this attempt.

## Archive correlation

The installed archive remains build `21421`, version `26.1016.61520`, SHA256 `c9945f821fcbaf48424933a82860beac4dd4ad8b8a5444a75568fa6e38a1ad4b`.

The full packed-JavaScript diagnostic-marker scan covered 15,271 entries. Its results are in `diagnostic-code-scan.json`; a separate native-build scan is in `native-diagnostics-scan.json`. Marker searches are discovery aids, not proof that all instrumentation mechanisms were exhaustively excluded.

Four exact excerpts were read afresh from the installed archive, with source hashes, UTF-8 byte offsets and excerpt hashes in `verified-code-excerpts.json` and `.txt`.

In `/.vite/build/src-CsH31EEu.js`, the request branch of `jz(e)` produces:

```js
{kind:rR(e)?`server-request`:`client-request`,id:e.id,method:e.method}
```

It does not include `params`. The send method computes the serialized request in `d`, computes its byte size `f`, obtains metadata in `c`, then executes this exact fragment:

```js
this.options.logger.trace(`Sending message to transport`,{safe:{transportKind:this.options.transportKind,messageBytes:f},sensitive:{},...c}),this.rememberSharedThread(e,t),i.send(d)
```

**Confirmed:** this trace call records metadata and size, while the actual serialized body is passed to `i.send(d)`. Raising the verbosity of this particular log call would not turn it into a body capture. This does not prove that no other possible diagnostic facility can observe bodies.

The network module constructs the WebSocket using authenticated handshake data; those credentials were neither collected nor printed. Static serialization code from the earlier `dot-start-aeon` investigation describes how fields can be forwarded, but cannot recover their actual values retrospectively.

The built-in trace-recording code configures Electron `contentTracing`, including V8 CPU profiling categories, and records a `.pftrace`. No such trace was available here. The existence of this performance recorder does not establish that it records WebSocket request bodies.

## Field status

| Requested data | Captured value |
|---|---|
| `baseInstructions` | Not captured |
| `developerInstructions` | Not captured |
| `memories.generate_memories` | Not captured |
| `memories.use_memories` | Not captured |
| `dynamicTools` | Not captured |
| `config.mcp_servers` | Not captured |
| `pluginsMcp` | Not captured |

“Not captured” does not mean absent, null, false or an empty array/object. No synthetic values were substituted for these fields.

## What remains necessary

A live, permitted diagnostic observation of the actual outgoing serialized request is required. The app must be running, a diagnostic connection capable of observing that transport must be available, and an actual `thread/startAeon` event must occur. Opening the existing Null conversation may instead resume an existing thread or use room messaging; this inspection has not established a safe action that forces a new Null startup request. Nor has it established that Null's original root-thread startup was sent by this desktop client rather than another component.

No app modification, relaunch with debug flags, TLS interception, debugger injection, authenticated backend request, or new Dot creation was performed. Authentication files, cookies and token stores were not collected. There was no captured payload containing credentials to redact.

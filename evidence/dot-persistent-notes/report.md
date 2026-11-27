# Dot persistent-note storage: archive findings

The installed app contains concrete memory readers and memory-management requests, but this investigation did not establish a Dot-specific note writer or reader. In particular, no recovered call chain identifies the operation that allegedly persisted or retrieved Lantern. The important new distinction is that the local Codex memory pipeline is explicitly gated away from durable aeon startup.

## Scope and provenance

- Source: `/Applications/ChatGPT.app/Contents/Resources/app.asar`, read without changing the application.
- Full header inventory: 21,346 entries; 21,330 packed entries totaling 625,144,158 payload bytes, plus 16 unpacked entries (listed in scan.json).
- `scan.mjs` searched 16,513 packed text entries for persistent note/memory patterns, memory-related read/write verbs, paths and nearby aeon/orbit references. This was not limited to the earlier 49-file extraction.
- `trace-scan.mjs` searched every packed `.js` entry for candidate identifiers, imports, runtime operations and Dot endpoints, saving matching modules.
- `endpoint-scan.mjs` searched **every packed entry's bytes** for specified literal identifiers, and JS/MJS/CJS/JSON/TS/MD/TXT/HTML/YAML/YML text for candidate path literals. Literal scans are case-sensitive UTF-8 and do not decode compressed payloads or construct dynamic paths. Unpacked native modules were not disassembled.
- 28 exact excerpts were reread directly from the installed archive. `excerpts.json` records source SHA256, excerpt SHA256, zero-based UTF-8 byte offset and length. `excerpts.txt` provides readable indexing. Extracted source files retain archive paths under `source/`.
- `scan.json` records the full archive SHA256. `verification.json` independently checks each captured excerpt against the current archive.
- No authenticated backend requests, app patching, message sends, memory changes or live debugger attachment were performed.

## 1. Explicit Dot/aeon connections

### Startup and runtime attribution

`app-initial-f3e281fb9a71.js`:

- D1: `eon` inspects `responsesapi_client_metadata.aeon_kind === 'orbit'` and selects `orbit_cca_desktop`, `orbit_cca_web` or `orbit_cca` service attribution. This is the explicit Orbit identity connection.
- D2: `$an` distinguishes aeon thread kind and durable mode. It enables orchestrator skills and disables asynchronous user-message delivery for that combination. Neither flag names a memory tool.
- D3: `Dpn` selects `thread/startAeon` when mode is durable and thread kind is aeon. Other starts use `thread/start`.

Confirmed chain:

`Apn.buildNewConversationParams` -> `$an` (aeon/durable configuration) -> `Dpn` (durable filter and service attribution via `eon`) -> `thread/startAeon`.

This is a recovered startup request path, not the implementation of the remote aeon runtime.

### The local memory pipeline is a different startup branch

D5 (`zBo.readCreationInputs`) only invokes `FBo` if all relevant conditions hold: desktop runtime, host `local`, default mode, default thread kind, no side conversation, and memory preferences not explicitly disabled. A durable aeon fails the mode/thread-kind conditions. D6 (`FBo`) reads config, checks the memories feature and generate/use settings, then asks `memory/status` and chooses pipeline version/dual-write settings.

D8 (`Apn.buildNewConversationParams`) only allows memory prompt overrides on a `local` host, and excludes aeons from the normal desktop developer-instruction reader. D7 (`Han`) can assign `memories.read_prompt`, `memories.phase_one_prompt` and `memories.phase_two_prompt`, but only when that override permission is enabled.

D4 (`Cpn`, `wpn`) limits durable configuration to an explicit allowlist that excludes these local memory prompt keys. **Qualification:** D3 separately re-adds explicit `memories.generate_memories` and `memories.use_memories` preferences after filtering when supplied. Therefore the filter does not prove that durable agents lack memory, and it is inaccurate to say that every memory setting is discarded.

Confirmed: this desktop-selected local pipeline is not selected by the demonstrated durable aeon startup branch. Unknown: remote defaults, additional runtime paths, remote memory prompt construction and the aeon's real persistence implementation.

## 2. Persistent-file reader: confirmed Workspace Agent infrastructure

Confirmed caller chain:

`workspace-agent-landing-ac5864b5b632.js` / `WorkspaceAgentLanding`
-> published agent config `persistent_folder === 'per_user'` enables the Memory tab (W2)
-> lazy import `memory-f83447bfde9f.js` / `WorkspaceAgentMemory` (W3, W1)
-> `memory-b678f2c23aa6.js` / `Ue`
-> `Be` tree query (W4)
-> per-file `Ve` preview query (W5)
-> `Fe` download/preview reader (W6).

Actual requests:

- `GET /hermes/agent/{agent_id}/persistent-folder/tree`
- `GET /hermes/agent/{agent_id}/persistent-folder/files/{file_id}/download_url`
- `GET /hermes/agent/{agent_id}/persistent-folder/files/{file_id}/download_raw` when authenticated raw download is required; otherwise fetch the validated download URL.

The requests carry account/user identity checks. Tree queries carry channel binding (`chatgpt`, `api`, or Slack link/channel). Preview query keys include the file identifier and `updatedAt`. Reader code checks content type/size, cancellation and account changes, then decodes supported file content. These details prove that the bundled Workspace Agent UI can read persistent files; they do not prove which files exist for Null.

**A tempting false lead:** `assistant-55eb9b2a8a49.js` has a `set_memory` handler (W7), but it parses an `enabled` boolean and updates `persistentFolder` to `per_user` or `none`. The module explicitly exports `WorkspaceAgentStudioAssistant`. W8 serializes that setting into agent configuration. This enables/disables persistent-folder capability; it does not write the text of a remembered fact.

No inspected caller connects this reader to `aeon_kind: orbit`, a `/tbo` Dot profile, or Lantern. No persistent-folder file-content writer was located in this module. Shared backend implementation remains possible; a demonstrated client connection is absent.

## 3. ChatGPT saved memories and About You: confirmed shared infrastructure

### Actual saved-memory entries reader

C1: `chatgpt-saved-memory-state-fa3731d858dd.js` defines query `k`, exported as `t`, with `GET /memories` and `include_memory_entries: true`, scoped by ChatGPT account ID.

C2: `saved-memories-385516c3c951.js` imports that query as `Be` and calls `A(Be,o)` in its memory manager. Other imported consumers include ChatGPT Sources and markdown rendering. This is a concrete entries reader, whereas the capacity-only query in the initial bundle explicitly sets `include_memory_entries: false`.

The manager can delete records using `/memories/{memory_id}`, clear memory, and update memory priority at `/memories/{memory_id}/status`. These are real client-side management requests. None was linked to the user's Dot note operation.

### Memory-update display is not a writer

C3: `nYr` only recognizes assistant messages addressed to `bio` or `bio.update`. Its finished-update branch checks a successful `bio` tool reply, no write-failure marker, and reply text beginning `Model set context`; then it returns a `chatgpt-memory-update` UI item.

C4: its caller invokes this under `s === 'conversation'` and pushes the returned item into the shared rendered conversation items. `nYr` itself sends no storage request and calls no persistence API. It cannot identify Lantern's writer without an actual associated tool exchange.

### About You summary read and correction request

C5: `Zn` retrieves the summary through `/memories/about_you/summary/stream` with fallback to `POST /memories/about_you/summary`. The request can force regeneration when contextual hints are supplied, so it is not necessarily a pure read in all cases.

C6: `Jn` sends a streaming POST to `/memories/about_you/correction`; C7's UI callback supplies conversation ID, correction text, current sections, target action, target section and target text. It processes update/deletion/result events. This is a concrete shared memory-correction request, but the storage write happens behind the endpoint; the bundled client does not expose its implementation.

No inspected Dot caller invokes these operations for Lantern. Account-scoped ChatGPT memory and aeon notes must not be equated on the basis of the word 'memory'.

## 4. Local Codex summary and ChatGPT import

C8: `sKe.readSummary()` reads `<executionHost.codexHome()>/memories/memory_summary.md`. C9 registers its instance under `this.realtime.memory`. This is a concrete local file reader attached to the realtime services object, not evidence of a Dot-specific note file. No Lantern content was read in this investigation.

C10: `app-primary` also has a ChatGPT-to-Codex import flow: `GET /wham/memories/import`, then `o(Ost(e))`. The `Ost` prompt asks the assistant to add useful stable facts via the normal Codex memory workflow and treats JSON as untrusted data. This is a user-triggered bridge exposed in composer UI; it does not prove automatic sharing of ChatGPT memory with Dots.

## 5. Dot activity feed: confirmed connection, not a recovered storage audit

A2: the Dot side panel fetches `/tbo/{tbo_id}/activity` and subscribes to `/tbo/{tbo_id}/activity/stream`.

A1: the parser's `Ya` schema contains thread ID/parent, title, image/emoji, status/outcome, created/updated timestamps and an optional preview with turn ID/text/image. The stream handles snapshot/upsert/remove events. That parsed schema contains no named storage ID, read/write operation or memory payload field. Preview text could describe arbitrary work; there is no proof that this feed is a tool audit trail. These endpoints were inspected statically, not requested.

## 6. Negative results and their limits

No UTF-8 literal hit in any packed entry for: `persistent_note`, `persistent-note`, `persistent notes`, `persistent_notes`, `orbit_memory`, `aeon_memory`, `agentMemory`, `memory_store`, `memory_search`, or `/memory/`.

The `/notes/` hit belongs to writing-block font asset URLs, not note storage. Other note identifiers belong to document annotations/footnotes. 'Persistent memory' in biology lesson data and RAM/flash-library symbols are unrelated false positives. `financial_memories` is under the separate AIP ledger API; `trusted-contact/personal-note` is an onboarding route.

Absence of these names does not prove absence of a feature. Names can differ, paths can be generated, tools can be supplied remotely, and server code is outside app.asar. No such possibility should be promoted to an observed mechanism.

## Conclusion: proof versus inference

**Confirmed:** explicit Orbit runtime attribution; durable aeon startup; the local memory pipeline's incompatible startup gates; Workspace Agent persistent-file retrieval and callers; shared ChatGPT saved-memory retrieval/correction/display code; local Codex summary reader and user-triggered ChatGPT import; Dot activity schema.

**Not established:** a Dot -> persistent-folder, Dot -> bio, or Dot -> About You caller chain; the tool/file/API that wrote or read Lantern; a Lantern record ID or actual tool result; any connection between the claimed `2026-10-22T07:18:52.870981Z` modification time and a storage operation.

**Inference only:** if Null's reported note reads/writes occurred, remote runtime persistence fits the client/runtime boundary. This archive does not identify that store, and these findings neither verify nor disprove Null's report.

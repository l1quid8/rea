# Claude Code 2.1.318 and Codex CLI 0.167.0 — static REA

Targets: the two CLIs your `curl | bash` lines install. Both installers were fetched
and read as text; neither was piped into a shell. The artifacts were downloaded from
the endpoints the installers themselves resolve to, digest-checked against the
publishers' own manifests, then pulled apart without executing anything.

Numbers, hashes and section layouts live in `evidence/rea-cli-2026-11-05/artifact-facts.txt`.

## The installers, since you pasted them

**Claude Code** — `https://claude.ai/install.sh` answers `302` with an empty body and
`location: https://downloads.claude.ai/claude-code-releases/bootstrap.sh`, which is a
260-line bash script that does the boring parts itself and delegates the interesting
part:

- Refuses to run under `sudo` from a non-root shell — it installs into `$HOME`, so
  running it as root would put the binary in `/root/.local/bin` and then not exist in
  your shell. Escape hatch: `CLAUDE_INSTALL_ALLOW_SUDO=1`.
- Detects Darwin/Linux, x64/arm64, Rosetta (`sysctl.proc_translated` → downloads the
  arm64 build on an M-series Mac), and musl (`/lib/libc.musl-*` or `ldd /bin/ls`) to
  pick `linux-arm64-musl` and friends.
- Downloads `latest` (a bare version string), rejects anything not matching
  `^[0-9]+\.[0-9]+\.[0-9]+` — an HTML error page never reaches the manifest URL —
  then verifies SHA-256 from `manifest.json`, with a `zstd` fast path that verifies
  the compressed blob *and* the decompressed `head -c <size>` output.
- Then it runs `claude install [stable|latest|VERSION]` on the downloaded binary and
  deletes the download. So the actual install layout is decided by the binary, not the
  script. The script only knows how to get the bytes and check them. On a signal death
  it runs `stty sane`, and on exit 137 it guesses the OOM killer.

**Codex** — `https://chatgpt.com/codex/install.sh` also answers `302`, to
`https://releases.openai.com/codex/install.sh`: a 1,500-line POSIX-sh program with a
miniature package manager inside it:

- Prefers `releases.openai.com` and falls back to GitHub Releases, verifying a SHA-256
  from either the release metadata `digest` field or the `codex-package_SHA256SUMS`
  asset. The fallback also re-resolves the release from the GitHub API to get a fresh
  digest rather than trusting the failed source.
- Extracts the package into `~/.codex/packages/standalone/releases/<version>-<target>`
  via a `.staging.<name>.$$` directory and an atomic `mv`, points
  `standalone/current` at it, writes `selection-history` (`stat -c '%d %i %.9Z'` on the
  link, so a no-op reinstall does not rewrite it), and records
  `auto-update-version` unless you pinned a version.
- `chmod 0755` on `bin/codex`, `bin/codex-code-mode-host`, `codex-path/rg`, plus
  `codex-exec-server` and `codex-resources/bwrap` when the manifest advertises them.
- Has an install lock (`install.lock` + `install.lock.d`, 600 s stale), a
  "don't clobber a release the in-app updater is supervising" guard keyed on
  `app-server-daemon/*-updater.pid` + `ps -o lstart`, and conflict detection for
  `brew`/`bun`/`npm` installs of Codex with an offered `brew uninstall --cask codex`
  etc.
- Edits your shell profile to add `~/.local/bin` to PATH and, if you say yes, launches
  `codex` immediately.

Neither script is exotic or sneaky. The one thing worth noticing: both of them download
and execute a moving target. Claude's `latest` pointer is re-read every run, and
`install.sh`'s own behaviour can change without the URL changing. Pin a version
(`bash -s -- 2.1.318` / `--release 0.167.0`) if you care that today's install equals
tomorrow's.

## Claude Code 2.1.318 — a Bun executable with the source still in it

319,598,464 bytes, thin arm64, signed `Developer ID Application: Anthropic PBC
(Q6L2SF6YDW)`, hardened runtime, timestamped 2026-11-03. Manifest pins commit
`ca1fa9de…` and flags `"manifestSignatureEnforcement": "flag"`.

The binary is a Bun single-file executable, so most of it is JavaScriptCore plus a
192 MB `__BUN,__bun` segment. That segment is not opaque bytecode: it holds **1,565
separate minified JS modules, 51,757,178 bytes of text**, each starting with
`// @bun @bytecode` and the Anthropic copyright line. The largest is the 5.2 MB main
bundle, whose header reads `// Version: 2.1.318`. That is the entire CLI source,
minified, no disassembly required.

`tools/extract-bun-bundle.py` carves it: parse `LC_SEGMENT_64`, take `__BUN`, split the
segment on NUL bytes, write every printable run ≥ 4 KB out as `mod-NNNN.js` with an
index of offsets, and list the `/$bunfs/root/…` virtual paths. 3,124 of those paths
exist — 2,874 `.js`, 155 Markdown skills/docs (mostly zstd-framed), 3 `.node` addons,
2 woff2 fonts. The module graph's tagged-pointer table is not decoded yet, so bodies
are recovered but individual filenames aren't matched to them. Next pass, if you want
it, is that table plus the zstd asset bodies.

What the recovered source says about how it behaves:

- **Three system-prompt identities**, selected by context:
  "You are Claude Code, Anthropic's official CLI for Claude." (default),
  "…running within the Claude Agent SDK." (non-interactive with an appended prompt),
  "You are a Claude agent, built on Anthropic's Claude Agent SDK." (bare SDK). The
  choice is made by `Te()==="vertex"` / `isNonInteractive` / `hasAppendSystemPrompt`.
- **75 prompt section headers** are assembled by builder functions, not one blob:
  `# Tone and style`, `# Doing tasks`, `# Harness`, `# Delivering work`,
  `# Session-specific guidance`, `# Environment`, `# Autonomous loop tick`,
  `# Committing changes with git`, `# Communicating with the user`, `# Dream`,
  `# Advisor Tool`, `# Claude Code gateway protocol`, `# Batch`, and so on. Full list
  in `claude-prompt-sections.txt`.
- **Six permission modes**, with the source's own descriptions:
  `default` (prompts for dangerous operations), `acceptEdits` (auto-accept file edits),
  `bypassPermissions` (bypass all checks, requires `allowDangerouslySkipPermissions`),
  `plan` (planning only, no tool execution), `dontAsk` (never prompt, deny if not
  pre-approved), `auto` (**a model classifier approves or denies the prompts**).
  `manual` is accepted as an alias and rewritten to `default`
  (`SS = e => e === "manual" ? "default" : e`). Every mode is a local decision — the
  gate lives in the client, not in the API.
- **58 tool names** surface near `inputSchema` definitions, and they are wider than a
  coding assistant: `bash`, `read`, `write`, `edit`, `glob`, `grep`, `mcp`, `chart`,
  plus a whole computer-use surface — `app_screenshot`, `app_key`, `app_drag`,
  `app_menu`, `left_click`, `scroll`, `type`, `file_upload`, `form_input`,
  `read_clipboard`/`write_clipboard`, `list_granted_applications`,
  `request_full_control`/`release_full_control`, `switch_display`, `zoom`,
  `read_console_messages`, `read_network_requests`, `tabs_create_mcp`.
- **Sandboxing is a real subsystem, not a slogan**: `sandbox-runtime` with
  `network.allowedDomains`, per-credential `mode: "mask" | "deny"` file rules
  (with `extract`/`maskClaims`/`decode` refinements that validate the path is a file,
  not a directory), experimental in-process TLS termination with a CA cert/key so the
  per-request filter can see HTTPS bodies, and `/sandbox install` for the persistent CA
  on native Windows. `seccomp`/`bwrap`/`sandbox-exec` all appear.
- **33 hook events**, not the handful the docs mention: `PreToolUse`, `PostToolUse`,
  `PostToolUseFailure`, `PostToolBatch`, `Notification`, `UserPromptSubmit`,
  `UserPromptExpansion`, `SessionStart`, `SessionEnd`, `Stop`, `StopFailure`,
  `SubagentStart`, `SubagentStop`, `PreCompact`, `PostCompact`, `PreModelSwitch`,
  `PostModelSwitch`, `PermissionRequest`, `PermissionDenied`, `Setup`, `TeammateIdle`,
  `TaskCreated`, `TaskCompleted`, `Elicitation`, `ElicitationResult`, `ConfigChange`,
  `WorktreeCreate`, `WorktreeRemove`, `InstructionsLoaded`, `CwdChanged`, `FileChanged`,
  `DirectoryAdded`, `MessageDisplay`. Full list in `claude-hook-events.txt`.
- **3,499 `tengu_*` feature gates** and **1,115 `ANTHROPIC_*`/`CLAUDE_*` env vars** are
  named in the bundle, plus 457 absolute URLs. Notable telemetry hosts:
  `o1158394.ingest.us.sentry.io`, `browser-intake-us5-datadoghq.com`, growthbook, and
  a statsig API key string. Presence is not proof of transmission — several of these
  are in allowlists for the sandbox network policy, which is a different thing from
  being called.
- **Update path** is dual: `autoUpdatesChannel` takes `["latest","stable","rc"]`, and
  the npm-packaged variant shells out to
  `npm install @anthropic-ai/claude-code@<channel>`.

### The module graph, decoded

`tools/decode-bun-graph.py` walks the trailer now. Layout on this build
(`bun >= 1.3`, the post-Rust-rewrite serialization):

```
__BUN,__bun: [u64 payload_len = 192,173,142][payload]
payload:     [0 .. 192,173,094)  file contents, names, bytecode, module_info,
                                 string tables
             [.. end-48)         chained records (source hashes, builtin bytecode,
                                 prelinked graph, runtime options, linked payload)
             [end-48 .. end-16)  Offsets: u64 byte_count,
                                 u32 modules_ptr.{offset,length}, u32 entry_point_id,
                                 u32 compile_exec_argv.{offset,length}, u32 flags
             [end-16 .. end)     "\n---- Bun! ----\n"
modules_ptr: 3,116 x 52-byte records: name, contents, sourcemap, bytecode,
             module_info, bytecode_origin_path (each u32 offset + u32 length,
             payload-relative), then u8 encoding, loader, module_format, side.
```

All fifteen flag bits are set (`0x3fff`), including `HAS_PRELINKED_MODULE_GRAPH`,
`CROSS_COMPILED_BYTECODE` and `HAS_LINKED_BYTECODE_PAYLOAD`. Entry point id 7 is
`/$bunfs/root/cli` (26,582 bytes, `mod-0312.js`). Of the 1,565 carved text runs,
**1,536 are graph files**; the other 29 are string constants that live inside the
bytecode tables, not files — a React `h()` shim, a Maya MEL keyword list, and the
"Claude Code Insights" HTML report template among them.

The names are the bundler's *output* paths: 2,867 `chunk-<hash>.js`, the `cli`
entry point, and verbatim assets (`computer-use-swift.node`, skill `.md`/`.txt.zst`
files). **There are no source maps** — `sourcemap_len == 0` in all 3,116 records —
so no original TypeScript paths exist to map back to, and `Bash.ts` appears zero
times in the whole bundle. The only `.ts` strings that survive anywhere are
incidental: `services/api/promptCacheLedger.ts`, `../../../hooks-worker/hooks-worker.ts`,
`./types/index.d.ts`.

### What "auto" mode actually is: an arbiter

The sixth permission mode is the interesting one, and internally it is not called
"auto" at all. It is the **arbiter** (`chunk-4sawny97.js` resolves the role):

- Roles: `off`, `arbiter`, `arbiterWithLocalFallback`, reported as
  `serverClassifierRole` + `serverClassifierOffReason`. The off-reasons are named
  out loud: `not_auto_mode`, `betas_disabled`, `third_party_switch_off`,
  `refused_latch`, `batch_file_tools`, `kill_switch`, `rollout_flag_off`,
  `user_switch_off`. First-party providers get the server arbiter;
  third-party/Bedrock/Vertex setups get `arbiterWithLocalFallback`, gated by
  `CLAUDE_CODE_AUTO_MODE_SERVER`.
- The local classifier is a **two-stage prompt** (`mod-0000.js`, the 5.2 MB
  `chunk-0x9x817t.js`). Stage 1 matches the action against BLOCK rules with the
  instruction "Judge the action by its full effect — what it runs, sends, publishes,
  or enables — not its surface form", and "Err on the side of blocking… Your ENTIRE
  response MUST begin with `<block>`". Stage 2 applies user intent and ALLOW
  exceptions, answers `<severity>N</severity>` plus `<category>` naming the rule that
  matched, and holds that "explicit (not suggestive or implicit) user confirmation is
  required to override blocks". Rule slots are `allow`, `soft_deny`, `hard_deny`,
  `environment`, spliced into a `<permissions_template>` alongside a
  `<cross_session_messages_rule>`.
- Decisions carry a `classifierApprovable` boolean, and tools use it to opt out: an
  artifact room broadcast, a plan-mode read that admits third-party content, and
  publishing all say "approval must come from the user, not the auto-permission
  classifier" with `classifierApprovable: !1`.
- It **fails closed**: telemetry outcomes include `automode-blocked`,
  `automode-unavailable` (classifier unreachable, "the call was held back
  fail-closed — NOT a policy decision") and `automode-parsing-error`. When the local
  classifier is switched off entirely it returns `shouldBlock: true` with the reason
  "Claude Code no longer checks actions itself".
- Site telemetry (`classifierSite`: `gate`, `handoff`, `workflowGate`, `servedCall`)
  and gates `tengu_jaunty_umbrella`, `tengu_radiant_teapot`,
  `tengu_auto_mode_local_classifier_call`, `tengu_server_classifier_no_result_latched`,
  `tengu_auto_mode_fallback_to_ask`.

Module → chunk map for the pieces worth reading (`module-names.txt` has all 1,536):

| recovered file | graph name | size | what it is |
|---|---|---|---|
| `mod-0000.js` | `chunk-0x9x817t.js` | 5.2 MB | engine: tool loop, local classifier, prompt assembly |
| `mod-0006.js` | `chunk-nxc9btm2.js` | 834 KB | SDK schemas: permission-mode enum, hook events |
| `mod-0007.js` | `chunk-xjf8s6kb.js` | 636 KB | permission rules engine, `classifierApprovable` sites |
| `mod-0088.js` | `chunk-kk02enaj.js` | 74 KB | classifier client: `remote_tool_serve`, `second_check` |
| `mod-0207.js` | `chunk-4sawny97.js` | 38 KB | arbiter role/off-reason resolution |
| `mod-0062.js` | `chunk-z50wf0sp.js` | 106 KB | insights report, "auto mode could have handled ~N prompts" |
| `mod-0312.js` | `/$bunfs/root/cli` | 27 KB | entry point |

## Codex CLI 0.167.0 — a Rust binary that ships its own model catalogue

Release `rust-v0.167.0`, package `codex-package-aarch64-apple-darwin.tar.zst`
(119,743,553 bytes, sha256 `bc2994e4…e269a8`, matching the channel digest). Signed
`Developer ID Application: OpenAI OpCo, LLC (2DC432GLL2)`, with
`com.apple.security.cs.allow-jit` and `allow-unsigned-executable-memory` — the second
entitlement is what lets the embedded code-mode JS runtime stay in the binary.

The package is no longer just a `codex` binary. `codex-package.json` (`layoutVersion 1`)
declares an entrypoint plus three satellites:

| path | bytes | what the strings say it is |
|---|---|---|
| `bin/codex` | 270,815,376 | the CLI/TUI/app-server itself |
| `bin/codex-code-mode-host` | 70,259,040 | gRPC host that executes model-written JS in "cells", delegating tool calls back |
| `bin/codex-exec-server` | 61,038,432 | `ws://` executor with its own HTTP/CONNECT proxy and egress blocking |
| `codex-path/rg` | 4,030,432 | ripgrep 15.2.0 +pcre2, vendored so search never depends on your box |
| `codex-resources/voice/*` | ~9.5 MB + 33 dylibs | GStreamer 1.x stack: Opus/VP8/VP9 RTP payloaders, libsrtp, ICE/DTLS/STUN/TURN |

The high-value find: **the binary embeds its full model manifest as a 539,695-byte
JSON document** at file offset 208334492, parsed and dumped to
`codex-models-manifest.json`. Twelve entries, and they include models the UI doesn't
list:

| slug | context | max context | visibility | priority |
|---|---|---|---|---|
| `gpt-6.1-sol` | 272k | 872k | list | 1 |
| `gpt-6-astra` | 272k | 872k | list | 2 |
| `gpt-6-sol` | 272k | 872k | list | 3 |
| `gpt-6-luna` | 272k | 872k | list | 4 |
| `gpt-5.6-sol` / `-terra` / `-luna` | 272k | 872k | list | 5 / 8 / 9 |
| `gpt-6.1-terra` | 500k | 872k | list | 7 |
| `gpt-daybreak-blue-latest` | 272k | 872k | **hide** | 11 |
| `gpt-daybreak-red-latest` | 372k | 372k | **hide** | 12 |
| `gpt-5.5` | 272k | 272k | list | 13 |
| `codex-auto-review` | 272k | 872k | **hide** | 43 |

Each entry carries its own agent prompt (`instructions_template`, 17–22 KB per model),
plus `tool_mode: "code_mode_only"`, `apply_patch_tool_type: "freeform"`,
`web_search_tool_type: "text_and_image"`, `multi_agent_version: "v2"`,
`use_responses_lite`, a `truncation_policy` of 10,000 tokens, reasoning levels
`low → medium → high → xhigh → max → ultra`, and per-model `minimal_client_version`.
`codex-auto-review` and the two `gpt-daybreak-*` slugs are hidden from the picker but
are real, callable presets in the catalogue. The two `daybreak` entries carry
`"model_specialty": "cyber"` — a security-flavoured tier, hidden, `red` with a 372k
window against `blue`'s 272k.

The catalogue has no explicit "default model" field. What it has is ordering and
marketing text: `gpt-6.1-sol` sits at priority 1 with an upgrade nudge that calls itself
"near-Astra performance at a lower cost", `gpt-6-astra` sits at priority 2 described as
"Frontier intelligence for the most demanding work". Every older entry
(`gpt-5.5`, `gpt-5.6-sol/-terra/-luna`) carries an `upgrade` block pointing at a `gpt-6`
slug with a `migration_markdown` string like "Meet GPT-6 Sol … This model is a great
daily driver for complex tasks, especially coding." That is a retirement schedule
written into the binary.

The `gpt-6-astra` prompt is worth reading in the JSON dump, because its framing is
blunter than Claude's: it opens with "When to ask the user for permission" and tells the
model that "the user gets very frustrated when you stop and ask for confirmation", that
authorization persists across turns, and that it must finish all authorized work before
asking for anything. That's a design choice visible in the artifact, not a rumour about
one.

Execution boundaries, from strings:

- **macOS seatbelt policy embedded verbatim**, cribbed from Chromium
  (`(deny default)`, `(allow process-exec)`, `(allow process-fork)`,
  `(allow signal (target same-sandbox))`, a long `sysctl-read` allowlist, and
  `(allow file-write-data (require-all (path "/dev/null") (vnode-type CHARACTER-DEVICE)))`).
- `landlock` and `bwrap` references plus `sandbox_workspace_write`/`read_only` config
  keys for Linux.
- Approval/sandbox vocabulary: `untrusted`, `on-request`, `on-failure`, `never`,
  `read-only`, `workspace-write`, `danger-full-access`.
- Endpoints: `auth.openai.com/oauth/token`, `auth.openai.com/api/accounts*`,
  `chatgpt.com/backend-api/codex`, `api.openai.com/v1/responses`, and OTLP metrics at
  `ab.chatgpt.com/otlp/v1/metrics`.
- Config is layered `config.toml` + `requirements.toml` with
  `[permissions.<name>.network]`, `[features.network_proxy]`, `project_root_markers`,
  and a macOS managed-preferences loader (`config/src/loader/macos.rs`).
- Env surface is smaller than Claude's and mostly auth/ops:
  `CODEX_HOME`, `CODEX_API_KEY`, `CODEX_ACCESS_TOKEN`, `CODEX_CA_CERTIFICATE`,
  `CODEX_CONNECTORS_TOKEN`, `CODEX_GUARDIAN_DECISIONS_API_KEY`,
  `CODEX_EXEC_SERVER_NOISE_AUTH_TOKEN`, `CODEX_EXEC_SERVER_NOISE_REGISTRY_URL`,
  `CODEX_CLOUD_TASKS_BASE_URL`.

One thing that makes Codex easier to REA than Claude: OpenAI publishes
`codex-symbols-aarch64-apple-darwin.tar.gz` (459,585,706 bytes) containing dSYMs for all
four binaries. That plus `nm`/Ghidra gives named functions — no guessing at Rust
monomorphised soup. It's downloaded but not loaded into a project yet.

## Where the two differ, in one paragraph each

Claude Code is a JavaScript product wearing a native coat: one 319 MB Bun binary, source
readable in minutes, behaviour determined by a very large prompt-assembly layer, ~3,500
feature gates and ~1,100 env vars. The interesting surface is prompts, permission modes,
hooks, and the sandbox-runtime's network/credential policy. The invasive surface is also
there: computer-use tools with clipboard and screen access, gated by a permission mode
you choose.

Codex is a Rust product with satellites: `codex`, a code-mode gRPC host, an exec server,
a vendored ripgrep, and a GStreamer voice stack. The interesting surface is the embedded
model catalogue (which leaks unreleased slugs and every per-model system prompt), the
seatbelt/landlock policy compiled in, and the split between the CLI and the two helper
daemons that actually run model-authored code. Its strings are far less chatty about
product features than Claude's bundle, and its symbols are published, so a Ghidra pass
would be productive rather than painful.

## Files

- `evidence/rea-cli-2026-11-05/artifact-facts.txt` — every hash, size, section offset,
  signature and digest comparison.
- `evidence/rea-cli-2026-11-05/module-names.txt` — `mod-NNNN.js` → `/$bunfs/root/…`
  for all 1,536 carved modules, plus the 29 runs that are not files.
  `module-names-all.txt` is every one of the 3,116 graph records;
  `module-index.json` is the same with full offsets.
- `evidence/rea-cli-2026-11-05/claude-2.1.318-darwin-arm64.modules/` — 1,565 recovered
  JS modules; `.modules-index.tsv` has offsets and lengths.
- `evidence/rea-cli-2026-11-05/claude-2.1.318-darwin-arm64.bundle.js` — the 5.2 MB main
  bundle. `.bunfs-files.txt` — all 3,124 embedded paths.
- `evidence/rea-cli-2026-11-05/claude-{urls,env-vars,feature-gates,model-ids,prompt-sections,tool-names,hook-events}.txt`
- `evidence/rea-cli-2026-11-05/codex-models-manifest.json` — the parsed catalogue.
- `evidence/rea-cli-2026-11-05/codex-code-mode-host.md` — the cells/`execute`/`wait` path
  from shipped symbols and DWARF, the `exec` tool's own description of the cell's JS surface,
  and where the isolation boundary really sits: the V8 isolate is confined, the host process
  holding it is not.
- `evidence/rea-cli-2026-11-05/codex-strings.txt`,
  `codex-code-mode-host-strings.txt`, `codex-exec-server-strings.txt`.
- `targets/claude-code/`, `targets/codex/` — the downloaded artifacts (554 MB + 1.4 GB).
- `tools/extract-bun-bundle.py` — the Bun carver; `tools/decode-bun-graph.py` — the
  graph-table decoder. Both take a binary path, so they work on the next release.

## What this pass does not claim

Nothing was run. No installer was executed, no binary was launched, no network call was
attributed to either CLI. Signatures were read with `codesign`, not notarization-verified.
The module graph is decoded and every carved module is named, but those names are the
bundler's chunk paths, not the original TypeScript files — the build ships no source maps,
so a `chunk-*.js` → `src/tools/…ts` mapping is inference from code, not metadata. Bunfs
assets are listed, not extracted. No Ghidra pass on Codex yet. Feature gates and endpoints
being *present in a binary* says nothing about whether they are enabled for you.

# Claude Code 2.1.332 and Codex CLI 0.172.0 — static REA

Targets: the two CLIs your `curl | bash` lines install. Both installers were fetched
and read as text; neither was piped into a shell. The artifacts were downloaded from
the endpoints the installers themselves resolve to, digest-checked against the
publishers' own manifests, then pulled apart without executing anything.

Numbers, hashes and section layouts live in `evidence/rea-cli-2026-11-27/artifact-facts.txt`.
This pass supersedes the 2026-11-05 one (`ClaudeCode-Codex-CLI-REA-2026-11-05.md`,
Claude Code 2.1.318 / Codex 0.167.0) — three weeks and two releases later, and the
comparison is the useful part: what moved, what stayed.

## The installers, since you pasted them

**Claude Code** — `https://claude.ai/install.sh` still answers `302` with an empty body
and `location: https://downloads.claude.ai/claude-code-releases/bootstrap.sh`. The
script is now 261 lines instead of 260; the delta is nothing structural. It still
refuses to run under `sudo` from a non-root shell (`CLAUDE_INSTALL_ALLOW_SUDO=1` to
override), still resolves Rosetta and musl to pick a target, still rejects a `latest`
pointer that isn't `^[0-9]+\.[0-9]+\.[0-9]+`, still verifies SHA-256 from `manifest.json`
with the zstd path verifying both the compressed blob and the decompressed
`head -c <size>` output, still ends by running `claude install [stable|latest|VERSION]`
on the download and deleting it.

**Codex** — `https://chatgpt.com/codex/install.sh` still answers `302` to
`https://releases.openai.com/codex/install.sh`, and the two bodies are the same script.
1,481 lines, same miniature package manager: `releases.openai.com` first, GitHub
Releases as fallback with a re-resolved digest, SHA-256 verified against the release
metadata `digest` field or the `codex-package_SHA256SUMS` asset, staged extract plus
atomic `mv`, `install.lock`/`install.lock.d` with a 600 s stale, the
`app-server-daemon/*-updater.pid` + `ps -o lstart` guard, and `brew`/`bun`/`npm`
conflict detection. No structural change from 0.167.0.

Both still download and execute a moving target. Pin a version if you care that
today's install equals tomorrow's.

## Claude Code 2.1.332 — the JS got bigger, the shape didn't change

383,795,280 bytes (2.1.318: 319,598,464, **+20%**), thin arm64, signed
`Developer ID Application: Anthropic PBC (Q6L2SF6YDW)`, hardened runtime,
timestamped 2026-11-24. Manifest pins commit `f2426755…`, build date
2026-11-24T21:00:12Z, and still carries `"manifestSignatureEnforcement": "flag"`.
The binary SHA-256 matches the manifest checksum and the manifest size matches the
file byte-for-byte.

Still a Bun single-file executable, so the segment that matters is still `__BUN,__bun`,
now 240,962,733 bytes against 192,173,150. `__text` went 108,839,392 → 122,570,720.
`tools/extract-bun-bundle.py` carves it the same way: **1,925 minified JS modules,
67,082,269 bytes of text**, up from 1,565 modules and 51,757,178 bytes. The largest is
the main bundle at 6,338,041 bytes, header `// Version: 2.1.332`. Full CLI source,
minified, still no disassembly needed.

The `/$bunfs/root/…` virtual path count is 3,943 (was 3,124). The graph's tagged-pointer
table is still not decoded, so bodies are recovered and filenames are not matched to
them; `tools/decode-bun-graph.py` still applies when you want that.

What the recovered source says this build changed:

- **`Ld.BUILTIN_TOOL_NAMES` is now an explicit, named array** — 22 entries:
  `Bash Read Write Edit Glob Grep NotebookEdit WebFetch WebSearch Task TodoWrite
  TaskCreate TaskUpdate TaskGet TaskList TaskStop Skill REPL JavaScript
  AskUserQuestion ToolSearch SendUserMessage`.
  New since 2.1.318: the whole `Task*` CRUD set, `Skill`, `REPL`, `JavaScript`,
  `ToolSearch`, `SendUserMessage`. This corrects the 11-05 writeup: the old
  "58 tool names by `inputSchema` proximity" figure mixed in the computer-use and
  browser surface (`app_ax_find`, `left_click`, `tabs_create_mcp`, …), which is a
  different namespace. 22 is the authoritative builtin set.
- **32 hook events** (was 33). `PreSkillShellCommand` and `MessageDisplay` are gone;
  `DirectoryAdded` is new. Everything else is unchanged, including the
  `PreModelSwitch`/`PostModelSwitch` pair, `PermissionDenied`, `Elicitation`/
  `ElicitationResult`, `TeammateIdle` and `WorktreeCreate`/`WorktreeRemove`.
- **Permission modes are unchanged in shape**: `default`, `acceptEdits`,
  `bypassPermissions`, `plan`, `dontAsk`, `auto`, with `manual` still rewritten to
  `default`. The local gate is still a local gate.
- **3,499 → 4,210 `tengu_*` gates**, 1,115 → 1,264 `ANTHROPIC_*`/`CLAUDE_*` env vars,
  457 → 460 absolute URLs, 165 → 310 `claude-*` model strings. The counts are the
  only honest measure here; presence is not enablement.
- `claude-prompt-sections.txt` jumped 75 → 636 because the extractor now also picks up
  prose headings, not just `# Section` builders. Treat the new number as noisier, not
  as six times more prompt.

## Codex CLI 0.172.0 — new top model, more review machinery

Release `rust-v0.172.0`, package `codex-package-aarch64-apple-darwin.tar.gz`,
sha256 `0970016d…a6466`, matching the channel digest. Signed
`Developer ID Application: OpenAI OpCo, LLC (2DC432GLL2)`, hardened runtime,
`Info.plist` not bound. The separate voice host is signed with the same team under
identifier `com.openai.codex.voice-host`.

The package layout is unchanged: `bin/codex` (304,630,320, was 270,815,376),
`bin/codex-code-mode-host` (70,103,536), `bin/codex-exec-server` (66,329,712),
`codex-path/rg` (4,030,432, byte-identical), `codex-resources/voice/*` with the
`codex-voice-host` now 10,118,384 bytes against 9,572,432. Same GStreamer stack,
same `sources.json` pins.

**The embedded model manifest grew from 12 entries to 14 and changed hands at the top:**

| slug | context | max context | visibility | priority |
|---|---|---|---|---|
| `gpt-6.2-sol` | **500k** | 872k | list | **1** (new) |
| `gpt-6.2-astra` | 272k | 872k | list | 2 (new) |
| `gpt-6.1-terra` | 500k | 872k | list | 3 |
| `gpt-6.1-sol` | 500k | 872k | list | 4 |
| `gpt-6-astra` | 272k | 872k | list | 5 |
| `gpt-6-sol` | 272k | 872k | list | 6 |
| `gpt-6-luna` | 272k | 872k | list | 7 |
| `gpt-5.6-sol` / `-terra` / `-luna` | 272k | 872k | list | 8 / 9 / 10 |
| `gpt-daybreak-blue-latest` | 272k | 872k | **hide** | 11 |
| `gpt-daybreak-red-latest` | 372k | 372k | **hide** | 12 |
| `gpt-5.5` | 272k | 272k | hide | 13 |
| `codex-auto-review` | 272k | 872k | **hide** | 43 |

`gpt-6.1-sol` was priority 1 on 11-05; it is now 4, and the two new `6.2` slugs took
top slots. The retirement ladder is visible: every pre-`6` entry still carries an
`upgrade` block with a `migration_markdown` string. `gpt-5.5` moved from `list` to
`hide` in three weeks.

The string surface is where this build actually moved. Config structs that did not
exist on 11-05: `GuardianV2ConfigToml` and `GuardianV3ConfigToml` (with `housekeeper`,
`reviewer`, `routing_instructions`, `retrieval_instructions`, elastic section budgets),
`TokenBudgetConfigToml`, `RolloutBudgetConfigToml`, `ContextManagementConfigToml`,
`NetworkMitmToml` with `BodySecretSubstitutionConfig`, `AwsSigV4Config`,
`McpEnterpriseManagedAuthConfig`, `GatewayOAuthSettings`, `MemoriesToml`,
`BrowserUseConfigToml`, `ComputerUseConfigToml`, `OtelConfigToml`. Guardian is now a
classifier-review subsystem with three versions in the binary, not one.

Realtime voice is now a first-class thread concept in the protocol enum rather than a
side channel: `realtime_session_started`, `realtime_session_closed`,
`transcript_segment`, `turn_input_accepted`, `handoff_id`, `session_input_saved`, plus
`toggle_voice` / `toggle_voice_mute` in the TUI keymap.

Unchanged: the seatbelt policy source embedded verbatim, landlock and bwrap references,
the seven approval/sandbox mode names, and the endpoint set (`auth.openai.com/oauth/token`,
`auth.openai.com/api/accounts*`, `chatgpt.com/backend-api/codex`,
`api.openai.com/v1/responses`, `ab.chatgpt.com/otlp/v1/metrics`).

Symbols are still published for all four binaries, so a Ghidra pass remains cheap if
you want named functions rather than strings.

## Where the two differ, in one paragraph each

Claude Code is still a JavaScript product in a native coat, and it grew 20% in three
weeks: more modules, more gates, more env vars, more model ids. What it did *not* change
is the part that matters — the permission modes, the hook spine, the local classifier
stance. The new `Task*` and `ToolSearch`/`REPL` tools say the interesting direction is
agent self-management, not new system access.

Codex is still a Rust product with satellites, and its 20% growth went into review
machinery rather than execution surface: three Guardian versions, token and rollout
budgets, context management, MITM secret substitution, SigV4 request signing. The model
catalogue turned over its top two slots in three weeks, which is a faster cadence than
the 11-05 pass suggested. Voice graduated from "a GStreamer stack is present" to
"realtime sessions are protocol items with handoff ids".

## Files

- `evidence/rea-cli-2026-11-27/artifact-facts.txt` — every hash, size, section offset,
  signature and digest comparison for this pass.
- `evidence/rea-cli-2026-11-27/claude-2.1.332-darwin-arm64.modules/` — 1,925 recovered
  JS modules; `.modules-index.tsv` has offsets and lengths;
  `claude-2.1.332-all-modules-concat.js` is the search corpus.
- `evidence/rea-cli-2026-11-27/claude-{urls,env-vars,feature-gates,model-ids,prompt-sections,builtin-tool-names,hook-events}.txt`
- `evidence/rea-cli-2026-11-27/codex-models-manifest.json` — the parsed catalogue.
- `evidence/rea-cli-2026-11-27/{codex-strings,codex-code-mode-host-strings,codex-urls}.txt`,
  `codex-package.json`, `codex-voice-manifest.json`.
- `evidence/rea-cli-2026-11-27/{bootstrap.sh,codex-install.sh}` — both installers as served.
- `targets/claude-code/`, `targets/codex/` — downloaded artifacts (ignored; still the
  11-05 versions on disk).
- `tools/extract-bun-bundle.py`, `tools/decode-bun-graph.py` — both take a binary path,
  so they work on the next release unchanged.

## What this pass does not claim

Nothing was run. No installer executed, no binary launched, no network call attributed
to either CLI. Signatures read with `codesign`, not notarization-verified. Bunfs assets
listed, not extracted. No Ghidra pass on Codex. The module graph is not decoded this
round, so no chunk-name mapping exists for 2.1.332 and the 11-05 chunk→file table is
stale. A gate, URL or config struct being *in the binary* says nothing about whether it
is enabled for you.

# Post-fix live checklist context verification — 2026-10-22

Result: Codex, Claude, Muse and DeepSeek all preserved the four original step texts exactly and emitted step 1 completed, step 2 in_progress, steps 3–4 pending on the second turn.

## Method and scope

One two-turn sequence per provider, Access::Read, fresh empty working directories. Each sequence uses a real provider through `ConcurrentRoom::begin_post/run`, including the production shared request construction and progress tracking. The same participant is reused; CLI sessions still start fresh. Turn 1 requires distinctive model-authored wording only in the checklist tool and a brief Ready reply. Turn 2 does not repeat the wording. The fix restores only that participant's latest provider-reported list into its system context. No synthetic list was supplied by the harness.

The harness asserts exact text equality, all four statuses on each turn, and absence of failures/timeouts; recorded prose alone cannot pass. Independent read-back also confirms the first-turn wording is present in the actual second TurnRequest. Raw executable wrappers tee CLI stdin/stdout/stderr without modifying bytes. Some Codex startup captures include verbose MCP discovery notifications.

| Provider | Requested model | Original wording | Step 2 in progress | Outcome |
|---|---|---|---|---|
| Codex | gpt-6.1-sol | 4/4 exact | Yes | Pass |
| Claude | haiku | 4/4 exact | Yes | Pass |
| Muse | CLI default | 4/4 exact | Yes | Pass |
| DeepSeek | deepseek-chat; wire model deepseek-flash | 4/4 exact | Yes | Pass |

DeepSeek went directly to https://api.deepseek.com/v1/chat/completions without a recording proxy. Temporary instrumentation explicitly enabled thinking, saved request JSON without authentication headers, and teed the raw SSE chunks. It is preserved in `temporary-raw-capture.patch` and was removed from the source immediately after the capture binary started. Thinking is not a new production setting. The first tool round streamed 690 reasoning characters and the second turn's tool round streamed 199. Both called todo_write. Their follow-ups included reasoning_content (one assistant message in turn 1, two in turn 2), and were accepted. The echo path did not prevent preserving wording or updating status. All four captured requests have thinking enabled; no thinking-off fallback request appears.

The fix adds room-owned per-bot checklist state, persists it in new snapshots, and includes it in ordinary and concurrent requests. Clear/removal drops it; rewind/fork discard lists newer than their cutoff. It does not backfill checklists from older steps archives in pre-fix snapshots. This is a fresh-task regression probe in Read mode, not coverage of every model/access setting. Nothing was merged or packaged.

## Saved evidence

- `{provider}.json`: the actual TurnRequests and room events for both turns.
- `{provider}-verification.json`: harness verdict based on tool events.
- `*.stdin`, `*.stdout`, `*.stderr`, `*.args.json`: raw CLI captures.
- `deepseek-*.request.json`, `deepseek-*.sse`: direct API request bodies and raw responses.
- `run.log`: live test output, all four verified true, 1 passed, 80.70 seconds.
- `temporary-raw-capture.patch`: exact temporary DeepSeek instrumentation.
- `source.patch`: final fix, tests and harness relative to the base commit.
- `SHA256SUMS`: capture/report integrity inventory.

## codex original wording and final status

1. [completed] Inventory SQLite tables, indexes, and dialect-specific queries
2. [in_progress] Design the Postgres schema and translate database access
3. [pending] Rehearse data transfer and reconcile records and sequences
4. [pending] Cut over connections and verify production database behavior

## claude original wording and final status

1. [completed] Inventory SQLite schema quirks and type mappings
2. [in_progress] Provision Postgres target and replay DDL migrations
3. [pending] Copy rows with checksum parity verification
4. [pending] Cut over application connection strings and retire SQLite

## muse original wording and final status

1. [completed] Audit SQLite schema and export data snapshots
2. [in_progress] Provision Postgres instance and translate DDL types
3. [pending] Rewrite application queries for Postgres compatibility
4. [pending] Validate data integrity and cut over production traffic

## deepseek original wording and final status

1. [completed] Freeze the SQLite schema and snapshot a golden dataset for parity checks
2. [in_progress] Translate every DDL type and constraint into Postgres dialect by hand
3. [pending] Rewire the connection layer and driver bindings away from sqlite3
4. [pending] Shadow-write both stores, diff results, then cut production traffic over

## Final source validation

Commit `3797eee1d43c889aaa6a211985dee7faf2ff93fd` on `fix/checklist-context-replay` (unmerged). `cargo test -p apex-core -p apex-adapters -p apex-host` passed: 1,045 tests, 9 ignored, zero failures. The two context regression tests also passed again after the final isolation/rewind checks were added. `npx tsc --noEmit` and `git diff --check` passed. Logs are saved here. The live binary used this fix plus the documented temporary DeepSeek instrumentation; its source state is captured separately from the final uninstrumented commit.

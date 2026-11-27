# codex-code-mode-host — the cells/execute/wait path, and what a cell can reach

Target: `codex-package-aarch64-apple-darwin` 0.167.0 (`rust-v0.167.0`), tag digest verified
against `channels/latest`. Binaries and dSYMs pulled from `releases.openai.com`, symbols
tarball = `codex-symbols-aarch64-apple-darwin.tar.gz` (459,585,706 bytes, expanded 1.9 GB).

| file | bytes | sha256 (first 16) | symbols |
|---|---|---|---|
| `bin/codex` | 270,815,376 | `030316ec…` | 27,194 |
| `bin/codex-code-mode-host` | 70,259,040 | `5cc29d14…` | 37,025 |
| `bin/codex-exec-server` | 61,038,432 | `385736a6…` | 11,558 |
| `codex-code-mode-host.dSYM` | 522 MB DWARF | — | file + line info |

## Method, and what actually ran

Read this before trusting a sentence below.

- **Symbols: read, not guessed.** None of the four binaries is stripped — the exact mangled
  symbols survive in `__LINKEDIT`, so every name below comes out of `nm -a` on the shipped
  binary and was cross-checked against the matching dSYM. Rust here uses the *legacy* mangling
  (`_ZN…`), which keeps module paths readable (`codex_code_mode_host..grpc..GrpcCodeModeHost`),
  so no demangler was needed.
- **DWARF: read.** Source paths and line numbers are recoverable (`code-mode-host/src/grpc/session.rs:230`,
  `code-mode-host/src/main.rs:72`, `:91`, `code-mode-host/src/grpc_transport.rs:32`,
  `code-mode-host/src/lib.rs`), plus the full runtime crate layout
  (`code-mode-runtime/src/{cell_actor/{mod,types,callbacks},output/{output_collection,output_render},runtime/{mod,event_channel,timers},session_runtime/mod,ui/{failures,watchdog},service}.rs`).
- **Targeted disassembly: read** (`objdump --disassemble-symbols` on `HostLimits::new`,
  `HostLimits::cell_permit`, `GrpcDelegate::invoke_tool`, `dispatch_gate`).
- **Ghidra: run twice, second time usefully.** The first attempt was the obvious one —
  `analyzeHeadless -import … -analysisTimeoutPerFile 2400` on a 270 MB binary — and it did
  not finish; that attempt is abandoned, and full auto-analysis of a binary this size is the
  wrong tool. The second attempt skips analysis entirely: `-import … -noanalysis`, then a
  script (`tools/ghidra-scripts/DecompileBySymbol.java`) recovers a function body as
  `[symbol address, next symbol address)` — `ld64` emits `n_size = 0` for these symbols, so
  the symbol table gives names but not extents — disassembles exactly that range, creates the
  function, and decompiles it. Import took minutes, decompilation of five functions took
  seconds each. Sections below marked *decompiled* are that output; the rest is symbol table,
  DWARF, wire strings and `objdump`.

## Topology

```
codex (TUI / app-server)                       <- parent, holds thread + approval state
   │  spawns sibling binary via
   │  codex_core::code_mode_host::ProcessOwnedGrpcCodeModeSessionProvider::with_host_program
   ▼
codex-code-mode-host                           <- this binary, one per session/provider
   │  transport: HostTransport::channel  (stdio frames or grpc://IP:PORT)
   │  crates: codex_code_mode_host, codex_code_mode_runtime, codex_code_mode_protocol
   ▼
V8 isolate  ("cell")                           <- codex_code_mode_runtime, own thread
   │  v8_init::initialize_v8, RUST_MIN_STACK, IsolateExecutionWatchdog
   │  JS sees: globalThis.tools.*, text(), image(), exit()
   ▼
tool/invoke (delegate) ─────────────────────► back to parent
                                              codex_core::tools::code_mode::delegate::CodeModeCellDelegate::invoke_tool
                                              → dispatch_gate / CodeModeDispatchBroker
                                              → ordinary tool registry → approval → sandbox
```

## Transport and RPC surface

`GrpcCodeModeHost` implements the `code_mode_host_server::CodeModeHost` trait with exactly
three RPCs — the rest of the "wait/close" behaviour is inherent methods, not trait methods:

| RPC | symbol | note |
|---|---|---|
| `OpenSession` | `GrpcCodeModeHost as CodeModeHost GT$12open_session` | creates `GrpcSession`, session id out |
| `Execute` | `…7execute` | `GrpcSession::reserve_execution` → `admit_execution` → `HostState::spawn_request` |
| `GetProcessMetrics` | `…19get_process_metrics` | host self-reports; "process metrics are unsupported" on some platforms |

Wait and close live beside it: `GrpcCodeModeHost12wait_request…`, `close_session_request…`,
`grpc::waits::WaitRegistration::new`, `grpc::ExecutionAdmission::disarm`.

Two wire encodings, same envelope. The CLI accepts, per its own help string,
``Transport endpoint: `stdio`, `stdio://`, `grpc+stdio://`, or `grpc://IP:PORT` ``, plus
`--codex_ui_plugin_process`, `listen`, `otel_trace_listen`, `otel_trace_exporter`. gRPC requests
carry an `x-code-mode-route` metadata header; the app-server side parses host URLs with a
`RedactedHostUrlParser`, i.e. the URL is stripped from logs.

The stdio framing is JSON-RPC-ish with internally tagged enums (these strings are the serde
tag names, verbatim from the binary):

- `HostRequest`: `session/open`, `session/execute`, `session/wait`, `session/terminate`, `session/shutdown`
- `ClientToHost`: `operation/request`, `operation/yield`, `delegate/response`, `request`
- `DelegateResponse`: `tool/result`, `notification/delivered`
- host → client events: `session/ready`, `execution/started`, `wait/completed`, `session/closed`,
  `connection/rejected`, `execute/initialResponse`, `delegate/cancel`, `cell/closed`
- `ClientHelloWire` handshake, versioned; three negotiated capabilities:
  `session-cell-execution-resource-limits`, `yield-observation`, `bounded-output-v1`.
  Rejections are named: `missingRequiredCapability`, `noCompatibleVersion`, `invalidHello`,
  `duplicate capability`, `capability cannot be both required and optional`.

## The execute → wait path, in order

1. **Hello.** First frame must be `connection/hello` (`ClientHelloWire`: client, protocol
   version, required/optional capabilities). Wrong version → `connection/rejected` with
   `noCompatibleVersion`; unknown capability → `missingRequiredCapability`. Recorded failures
   in the log strings: *"received a second code-mode client hello"*, *"failed to reject
   incompatible code-mode client"*.
2. **Open.** `open_session` mints a session, binds a gRPC session onto `GrpcHostState` and
   publishes the opened session id (failure string: *"failed to publish the opened code-mode
   session"*). One session owns the cell table.
3. **Execute.** `WireExecuteRequest` carries 5 fields: `source` (raw JS), `enabled_tools`,
   `max_output_tokens`, `cell_id`, `yield_time_ms`. Each enabled tool arrives as
   `WireToolDefinition` (6 fields: namespace, tool_name, description, input_schema,
   output_schema, `tool_kind` ∈ `function_call` | `freeform`). Admission is explicit and
   counted: `GrpcSession::reserve_execution` → `admit_execution` → `HostState::spawn_request`
   → `codex_code_mode_runtime::runtime::run_runtime`, which starts the isolate
   (`v8_init::initialize_v8`) and emits `execution/started`.
4. **Cell lifecycle.** `cell_actor::{CellState, CellHandle}` implement a strict state machine:
   `accepting_observations`, `deliver_completion`, `route_observation`, `tombstone`,
   `CellHandle::terminate`, `begin_termination`/`finish_termination`, `resume_for_observation`.
   A per-cell `observer_timer` and `ui::watchdog::IsolateExecutionWatchdog` (with its `Drop`)
   enforce time; `output::OutputCollector::push` bounds output under `bounded-output-v1`.
5. **Wait.** `execute` returns an initial response plus a stream; `session/wait` registers a
   `WaitRegistration` and resolves to a `WaitOutcome` (`wire` conversion
   `WireWaitOutcome::try_from`). Errors are named rather than opaque: *"code mode execution was
   abandoned"*, *"code-mode execution tool-call sequence was exhausted"*,
   *"code-mode session is closed"*, *"MissingCell"*, *"code-mode wait was cancelled"*.
6. **Limits.** `HostLimits::new` sizes two semaphore pools with the immediates `#0x200` and
   `#0x100`; `HostLimits::cell_permit` does an exclusive-add acquire and then a CAS on the
   counter at `+0x30` (`subs … , #0x2`, so the low bit is not a plain permit). Those are the
   raw capacity constants as compiled, not independently confirmed cell counts. The refusal strings enumerate what they
   bound: *"too many in-flight requests"*, *"too many active cells"*, *"too many tool
   subscriptions"*, *"too many pending delegate calls"*, *"outgoing queue is full"*,
   *"code-mode cell message queue is full"*. Per-cell resource limits ride the
   `session-cell-execution-resource-limits` capability as `maxHeapSizeBytes`, `maxOutputTokens`,
   `maxYieldTimeMs`.
7. **Terminate.** `session/terminate` → `CellHandle::terminate` → `begin_termination` /
   `tombstone`; the runtime ending unexpectedly is itself a logged fatal:
   *"code-mode V8 runtime thread ended unexpectedly"*.

## What a cell can reach

The authoritative answer is the tool description codex-core generates for the `exec` tool,
recovered verbatim from the parent binary. This is what the model is told:

> Run JavaScript code to orchestrate/compose tool calls
> - Evaluates the provided JavaScript code in a fresh V8 isolate as an async module.
> - All nested tools are available on the global `tools` object, for example
>   `await tools.exec_command(...)`. Tool names are exposed as normalized JavaScript
>   identifiers, for example `await tools.mcp__ologs__get_profile(...)`.
> - Nested tool methods take either a string or an object as their input argument.
> - Nested tools return either an object or a string, based on the description.
> - **Runs raw JavaScript -- no Node, no file system, no network access, no console.**
> - Accepts raw JavaScript source text, not JSON, quoted strings, or markdown code fences.
> - You may optionally start the tool input with a first-line pragma like
>   `// @exec: {"yield_time_ms": 10000, "max_output_tokens": 1000}`.
> - When the JS code is fully evaluated, the isolate's lifetime ends and unawaited promises
>   are silently discarded.
> - Global helpers: `exit()`, `text(value)`, `image(urlOrItem, detail?)`.

The declaration is built per turn (`declare const tools: { … }` + `exec tool declaration:`,
`Shared MCP Types:`), so the surface is exactly the tools the parent enabled for that turn —
no ambient bindings. Confirmed in the host binary: the only `Object.assign(globalThis, …)` in
the whole image is the settlement helper prelude —

```js
Object.assign(globalThis, { as_settled, stream_settled });
```

— and `ALL_TOOLS` metadata is what carries the tool table. There is no `fs`, `net`, `require`,
`process`, or `console` binding in the runtime crate's strings; the generated description says
the same thing independently. Every cell→host message is a `HostMessage` (`Dispatch`, `Close`,
…) whose failure vocabulary is `invalid_program`, `invalid_result`, `execution_failed`,
`execution_timed_out`, `quota_exceeded`, `instance_closed`, `maybeAsync`.

**So the reach of a cell is: the parent's tool set, one call at a time, through the delegate.**

Parent-side, every one of those calls lands in
`codex_core::tools::code_mode::delegate::CodeModeCellDelegate::invoke_tool`, then goes through
`code_mode::delegate::dispatch_gate` and `CodeModeDispatchBroker` (`active_cell_ids`,
`cell_originating_call`, `mark_cell_ready_for_dispatch`), then into the **same** handler
registry the model uses — each of these implements `ToolOutput::code_mode_result`, i.e. is
callable from a cell: `exec_command`/shell, `apply_patch`, `update_plan`, `view_image`,
`current_time`, MCP tools (incl. `tool_search` → `search_code_mode`), history notes, image
generation. They are the same handlers, so they carry the same `sandbox_permissions`,
`additional_permissions`, `network_access` semantics; the approval telemetry for a delegated
call is tagged with `cell_id`, `parent_call_id`, `originating_response_id`,
`tool_event_type`, and resolves to `config_allowed` / `user_approved` /
`user_approved_for_session` / `user_denied` / `guardian_approved` / `guardian_denied` /
`guardian_aborted` — the auto-review model ("guardian") sits in the same path.

Not everything is exposed. `codex_core::tools::spec_plan::is_excluded_from_code_mode` filters
tools out of code mode, and there is an explicit message for at least one family:
**"ErrorHistory tools are unavailable in code mode"**. Degradation is loud: *"Code Mode is
enabled in configuration, but model X does not advertise Code Mode support"*,
*"Falling back to direct tools"*, *"Code mode will fail closed"*.

## The security read

Two boundaries, and they are not the same boundary:

1. **V8 isolate (per cell).** Fresh isolate per execution, async module, output collector,
   heap/time token budgets, watchdog, tombstone on terminate, and a JS surface that is only
   `tools.*` + three helpers. Nothing in the runtime crate touches the filesystem or the
   network. This is a real sandbox for the *code the model writes*.
2. **The host process (one per session).** A normal, **unsandboxed** child process. `nm -a`
   finds zero seatbelt/landlock/sandbox symbols in `codex-code-mode-host`, versus 8 in the
   parent `codex`. It imports `_posix_spawnp`, `_fork`, `_socket`, `_bind`, `_listen`,
   `_connect`, and it carries `std::process::Command` (`new`/`arg`/`output`) plus an epoll-grade
   HTTP/2 + rustls stack, a TCP listener mode (`grpc://IP:PORT`), and a `code-mode-metrics` metrics worker.
   So: **the thing containing the isolate is not itself confined.** An isolate escape — or a
   bug in the host's own message handling — lands in an ordinary user-rights process with
   sockets and process-spawn in its import table, not inside seatbelt.

That is the asymmetry worth naming: code mode does not *extend* reach beyond the parent's
tools, but the component that brokers it runs with more ambient capability than the parent's
own sandboxed tool executions do.

## Ghidra: the control flow behind the gate (decompiled)

Everything in this section is decompiler output from `bin/codex`, addresses are file VMAs.
`CodeModeCellDelegate` and `CodeModeService` are parent-side types — the host never sees them.

### Finding the real body of `invoke_tool`

`…CodeModeSessionDelegate$GT$11invoke_tool` @ `0x105fde6a0` decompiles to 168 bytes that do
almost nothing: copy the tool-call struct (`0x2e0` = 736 bytes) plus `self` and the context
onto the heap, store a vtable pointer `&UNK_10f72c110`, return the fat pointer. That is the
async-fn *constructor*; the body lives in the future's poll slot. The vtable is in
`__DATA_CONST`, and reading four quadwords there gives it away:

| slot | value | meaning |
|---|---|---|
| 0 | `0x106113fe4` | `drop_in_place` |
| 1 | `0x2e0` | size — matches the `malloc(0x2e0)` above |
| 2 | `0x8` | align |
| 3 | `0x105fde748` | **`poll`** — the actual state machine, 1,544 bytes |

So `0x105fde748` is the function to read, and it is not in the symbol table at all. Method
worth remembering: for any Rust async fn, the named symbol is usually a thin constructor; the
logic is `vtable[3]`.

### `dispatch_gate` @ `0x105e427c4` — 884 bytes

Shape of the decompiled body (abridged; `func_0x…` resolved by nearest-symbol lookup):

```c
if (*param_1 == 0) {                          /* lazy global init, parking_lot inside */
    parking_lot::raw_mutex::RawMutex::lock_slow(...);
    if (panicking()) { ... }
    gate = lookup(param_1 + 2, /* &str at param_2+8 */);   /* hashbrown probe */
    if (gate != NULL) goto have_gate;
    gate = malloc(0x158);                     /* 344-byte refcounted gate */
    gate[0] = 1; gate[1] = 1;                 /* Arc strong = weak = 1 */
    gate[3..0x25] = 0;                        /* 30+ zeroed fields */
    gate[0x28] = UNK_10c388ae0; gate[0x29] = UNK_10c388ae8;
    gate[0x2a] = 1;
    if (gate[0x29]-- == 1) {                  /* one-shot init branch */
        if (gate[0x23] == 0) gate[0x23] = 1;
        else parking_lot::raw_mutex::RawMutex::lock_slow(gate + 0x23, ..., 1000000000);
        tokio::sync::notify::NotifyGuard::notify_waiters(gate + 0x22);
    }
    /* hashbrown insert: 80-byte bucket, table.items += 1, table.deleted -= (bucket & 1) */
    bucket[-10] = key_ptr; bucket[-9] = key_len; bucket[-8] = key_cap;
    bucket[-7]  = 0x8000000000000000 /* empty->full tag */; bucket[-1] = gate;
}
have_gate:
gate[0x2a] += 1;                              /* Arc::clone */
(*gate)++;                                    /* strong count, LORelease barrier */
unlock; return gate;                          /* Arc<Gate> */
```

What that is, in words:

- A **process-global registry keyed by a string taken out of the tool call**
  (`param_2 + 8` / `+0x10` — pointer and length), behind a `parking_lot::RawMutex`, i.e. not
  a `tokio::Mutex`: the lookup/insert is synchronous and tiny, then the awaiting happens on
  the returned object.
- **Create-on-miss**: a 344-byte, atomically-refcounted gate object with a `tokio::sync::Notify`
  at `+0x22` (`NotifyGuard::notify_waiters` is the only wake primitive in the function), a
  one-shot flag at `+0x23`, and a `parking_lot` slow-lock on the contended path with a
  `1_000_000_000` ns (1 s) argument.
- **Returns `Arc<Gate>`** — the refcount bump and `Arc::drop_slow` on the failure paths are both
  present, so the caller holds a handle that lives as long as the delegate call.
- No allocation of a *future* here and no `await`: `dispatch_gate` is a synchronous
  "get or create the rendezvous point for this call" helper.

### `mark_cell_ready_for_dispatch` @ `0x105e3c970` — the other end of the gate

Five out-of-line callees, all locks or wakeups:

```
parking_lot::raw_rwlock::RawRwLock::lock_exclusive_slow
parking_lot::raw_rwlock::RawRwLock::unlock_exclusive_slow
parking_lot::raw_mutex::RawMutex::lock_slow
tokio::sync::notify::NotifyGuard::notify_waiters
tokio::sync::watch::big_notify::BigNotify::notify_waiters
```

Read: flip this cell's readiness under the broker's `RwLock` taken **exclusively** — the
matching reader is `CodeModeDispatchBroker::active_cell_ids` @ `0x105e42db0` (74 lines), which
takes a `parking_lot` mutex at `broker+0x10`, walks the raw hash table with the usual
`0x8080808080808080` empty-slot scan, and collects the ids. So the readiness set is locked
exclusively for writes and copied wholesale for readers. After the flip,
`mark_cell_ready_for_dispatch` wakes *two* audiences: whoever is parked on the per-call
`Notify`, and every subscriber of a `watch` channel (`BigNotify`) — the executor waiting on one
call, plus anything watching the whole cell set.

### `invoke_tool`'s poll @ `0x105fde748` — the delegated call itself

The state machine's out-of-line callees, in the order they appear:

```
tracing_core::callsite::DefaultCallsite::register        span definition, once
tracing::__macro_support::__is_enabled                    is the span on?
tracing::span::Span::record_all                           field recording
Option<Span>::from(Span)                                  move into the future
codex_core::tools::call_trace::received                   <-- trace entry for this call
tokio_util::sync::CancellationToken::clone
tokio_util::sync::CancellationToken::is_cancelled
tokio_util::sync::CancellationToken::drop
tokio::sync::notify::NotifyGuard::notify_waiters
NestedToolDispatchTrace::drop                              metrics span closes
core::fmt::format_inner                                    renders the "path > to > tool" label
panic_const::panic_const_async_fn_resumed                  polled after completion -> panic
```

Read:

- Every poll **checks a `CancellationToken` first**. That is how `session/terminate` and
  `session/closed` abort a delegate call that is still in flight: cancellation is cooperative,
  checked at poll boundaries, and the token is cloned into the child state each time.
- The call is **instrumented twice**: a `tracing` span and a `NestedToolDispatchTrace` — the
  latter is the struct whose `Drop` closes the metric, so latency is measured by RAII around
  the whole await, not by explicit timestamps.
- `format_inner` building a `">"`-separated label confirms nested tool names are rendered as
  a path (the `namespace > tool` form), which is what the parent uses to key the gate.
- `cell_originating_call` @ `0x105e3c6b4` has **zero** out-of-line callees — it is fully
  inlined, so its behavior is visible only as field moves in the decompiled text.

### What this changes about the security read

The gate is **ordering, not authorization**. Nothing in `dispatch_gate`,
`mark_cell_ready_for_dispatch`, `cell_originating_call` or the `invoke_tool` poll calls into
`codex_core::permissions`, `guardian`, or `codex_execpolicy` — the only such names anywhere in
these five decompilations are nearest-symbol fallbacks landing 0xac20 to 0x2ce35c bytes *past*
unrelated symbols (`ReservedInvocation::drop`, `GuardianReviewContext::from_resolved_settings`,
`ListMcpResourcesHandler`), i.e. misses, not calls. A cell-originated call waits for its cell to be ready, is
cancellable, and is timed; the decision about whether the tool may run is taken upstream in
the tool handler / approval path, not here.

The caveat that keeps this honest: an inlined policy check would not appear as a call, and
this pass decompiled five functions, not the dispatch path end to end. It is evidence of
absence in these functions, not proof of absence in the pipeline.

## Two loose ends closed

Both were closed with the same toolchain: `dwarfdump --lookup` on `codex.dSYM` for exact
`DW_AT_low_pc`/`high_pc` extents (the Mach-O symbol table has `n_size = 0`, so the earlier
`[symbol, next symbol)` bound was unreliable wherever linker layout left gaps), then
`DecompileBySymbol.java 0xSTART-0xEND`. Extents recovered: `with_host_program` 228 B,
`is_excluded_from_code_mode` 528 B, `HostTransport::channel` 4,032 B,
`SandboxManager::transform` 9,420 B. For the whole-binary question I also wrote
`tools/xref-branch.py`, which scans all 50,977,035 instructions of `__TEXT,__text` for direct
`BL`/`B` whose computed target is in a given set.

### 1. `is_excluded_from_code_mode` — the set is data, not a list

`codex_core::tools::spec_plan::is_excluded_from_code_mode` @ `0x105e5ad1c`, 528 B,
`core/src/tools/spec_plan.rs:883`, rustc 1.95.0 (59807616e 2026-04-14),
comp-dir `/Users/runner/work/codex/codex/codex-rs`.

The decompiled body does one thing:

- takes `(config, tool_path)`, where `tool_path` is two string components (`ptr`/`len` at
  `+0x08` and `+0x20`, with an `Option` niche at `+0x18`);
- selects the component at `+0x20` (the one whose fallback name `functions` makes it the
  namespace) and, when that component is empty, falls
  back to a 9-byte literal baked into `__TEXT` at `0x10c75a14e`: **`functions`**;
- linearly scans a `Vec`-shaped list at `config + 0x468 → +0x418` (count at `+0x420`, stride
  `0x18`, i.e. Rust `String` triples), comparing length then `memcmp`;
- returns `bool`.

So there is no hardcoded exclusion list anywhere in the image. The excluded set is runtime
configuration; the only constant the function carries is the default namespace name
`functions`. The call sites say where it matters: exactly three direct branches, all in
`spec_plan.rs` (lines 675, 920, 975) in the router-building code, one of them reached through an
inlined subroutine — plus
`codex_tools::code_mode::augment_tool_spec_for_code_mode` (`codex_tools/src/code_mode.rs:9`),
called from `spec_plan.rs:683`. Exclusion is decided once, when the router's code-mode tool list
is assembled. Neither the host nor the delegate ever consults it, which is consistent with the
approval pipeline being the only authorization gate on the `tool/invoke` path.

Still not recovered: *which* config field that `Vec` is populated from (the struct at
`config+0x468` is not named anywhere in the image), and therefore what it holds by default. Its
shape says namespace strings, not tool names.

### 2. The host spawn is an ordinary child process — no seatbelt

`ProcessOwnedGrpcCodeModeSessionProvider::with_host_program` @ `0x1058f74b8`, 228 B,
`code_mode_host.rs:94`: it `malloc(0x58)`s an 88-byte box, sets refcounts and a tag of 3, copies
the program path, returns. No process call, no sandbox call. It only stores the program path.

The spawn lives in `HostTransport::channel` @ `0x1058f64f8`, 4,032 B, `code_mode_host.rs:193`,
inside `{impl#4}::spawn`'s async block (`spawn<…::spawn::{async_block_env#2}>`). Resolved
callees, in order:

| call | what it is |
|---|---|
| `tokio::process::Command::new` (`common.rs:161`) | program = resolved `codex-code-mode-host` path |
| `.arg` (`common.rs:195`), 8 bytes at `0x10c4a25c0` | `--listen` |
| `.arg`, 13 bytes at `0x10c59cfac` | `grpc+stdio://` |
| `scrub_non_inheritable_env_vars` (`shell_environment.rs:48`) | drops `DYLD_*`/`LD_*`-class inheritance |
| `Command::spawn` → `build_child` (`tokio/src/process/mod.rs:950`) | `posix_spawnp`, stdio wiring only |
| `tonic::transport::Endpoint::new` + `Channel` | gRPC over the child's pipes |

No `SandboxManager::transform`, no `create_seatbelt_command_args`, no `sandbox-exec` argv.

That second absence looked wrong at first: a whole-binary branch scan finds exactly **one**
direct caller of `codex_sandboxing::seatbelt::create_seatbelt_command_args` in 50.9 M
instructions — `cli/src/debug_sandbox.rs:400`, the `codex debug sandbox` subcommand.
Decompiling `SandboxManager::transform` (`manager.rs:355`, 9,420 B) explains it: transform
builds the seatbelt argv **inline**, and its literals are in its own `__TEXT` pool
(`/usr/bin/sandbox-exec`, `--inherit-pid-namespace`, plus `codex-linux-sandbox` for the Linux
path). So the question was never "who calls the arg builder" but "who calls transform". Its
direct callers are `exec.rs:407`, `sandboxing.rs:539`, the unified-exec process manager, and
`exec-server/src/manager.rs:578` — all tool-execution paths. The code-mode host spawn is not
among them.

Conclusion, now with control flow behind it: `codex-code-mode-host` is a normal child of
`codex` — same uid, inherited working directory, scrubbed environment, argv
`--listen grpc+stdio://`, no sandbox profile of any kind. The V8 isolate is the whole
containment boundary, exactly as the earlier section inferred from symbols alone.

Caveat that still applies: the branch scan cannot see register-indirect calls (`blr`, `blraa`,
vtable slots), so a sandbox applied through a function pointer would be missed. The spawn path
itself was read in full and contains no such call.

## What this document does not claim

- What the excluded-namespace `Vec` at `config+0x468` is populated from, or what it holds by
  default. The predicate and its one baked constant (`functions`) are known; the data is not.
- Whether a sandbox is ever applied through a register-indirect call anywhere in the parent.
  Every *direct* branch to the seatbelt and transform entry points is accounted for above.
- Any control flow inside `execute` beyond what symbol names and DWARF lines show: the Ghidra
  pass covers `dispatch_gate`, `mark_cell_ready_for_dispatch`, `cell_originating_call` and the
  `invoke_tool` constructor + poll, and nothing above them.
- Whether a permission or policy check is *inlined* into the dispatch path. No out-of-line call
  to one appears in those five functions, but inlining would be invisible to that test.

## Evidence index

`evidence/rea-cli-2026-11-05/`:

- `codex-strings.txt` — 105,619 lines from `bin/codex`; contains the `exec` tool description,
  the JSON-RPC tag names, the approval/guardian telemetry field list.
- `codex-code-mode-host-strings.txt` — host strings with `code-mode-host/src/*.rs` line refs.
- `codex-models-manifest.json` — the embedded model catalogue (`tool_mode: code_mode_only`,
  `experimental_supported_tools`).
- `ghidra-dispatch_gate.c` (249 lines), `ghidra-invoke_tool.c` (80), `ghidra-invoke_tool_poll.c`
  (884), `ghidra-mark_cell_ready.c`, `ghidra-cell_originating_call.c`,
  `ghidra-active_cell_ids.c` — raw decompiler output, unedited.
- `ghidra-is_excluded.c`, `ghidra-with_host_program.c`, `ghidra-host_transport_channel.c`,
  `ghidra-sandbox_manager_transform.c`, `ghidra-augment_tool_spec.c` — second pass: the two
  loose ends (excluded-namespace set, seatbelt at spawn time).
- `tools/xref-branch.py` — direct `BL`/`B` xref scanner for Mach-O arm64. Scans `__TEXT,__text`
  and names each caller; blind to register-indirect calls by construction. Usage:
  `python3 tools/xref-branch.py <binary> 0xTARGET[,0xTARGET...]`.
- `ghidra-import.log` — Ghidra headless log for the abandoned full-analysis import.
- `tools/ghidra-scripts/DecompileBySymbol.java` — the headless script that recovers function
  bodies from `[symbol, next symbol)` and decompiles them without auto-analysis. Reusable:
  `analyzeHeadless targets/codex/ghidra-proj REA -process codex -noanalysis -scriptPath
  tools/ghidra-scripts -postScript DecompileBySymbol.java <0xADDR|pattern> <out.c> [max]`.
- Rebuild recipes: `nm -a pkg/bin/codex-code-mode-host`,
  `objdump --disassemble-symbols=<mangled>`, `dwarfdump --lookup <mangled> <dSYM>`.

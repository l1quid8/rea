# Running terminal UI comparison

Observed 2026-11-05 in interactive 80-column PTYs: Apex 0.9.8,
Claude Code 2.1.318, and installed Codex CLI 0.166.0. The earlier static
Codex REA targeted 0.167.0; this is a different installed version.

## Method and limits

The computer-use tool refused Ghostty with: `Computer Use is not allowed to
use the app 'com.mitchellh.ghostty' for safety reasons.` Consequently there
are no side-by-side GUI windows or screenshots. These are observations of
live interactive terminal output, not a visual screenshot review. Colors,
font rendering, mouse behavior, and actual terminal-emulator keyboard
compatibility remain untested. Escape sequences were sent through PTYs.

Each CLI used a separate directory under `/tmp/apex-cli-ui-review/`, with
`greeting.txt` initially containing `Hello world\n`. The edit request was to
replace that line with `Hello Apex`, using a file edit/patch tool and no shell.
Existing user configuration was retained; this is not a clean-default study.
Claude's workspace trust prompt was accepted for this newly created fixture.
No CLI updates were requested. Claude itself reported an update already installed.

## Side-by-side findings

| Area | Apex | Claude Code | Codex |
|---|---|---|---|
| Layout | Full-screen application shell; top Welcome/Chat/Threads/Agents/Requests navigation, boxed composer and connection/agent-count footer. | Branded header with model/account/cwd, conversation and tool transcript, horizontal composer rules and mode/effort/status information. | Compact header/cwd and composer with model, effort, permission and warning footer; tested with `--no-alt-screen`, so scrollback behavior is an explicit launch choice. |
| Keyboard | F1 Welcome, F2 Requests, F3 Threads, F4 Agents responded; arrows selected menu items, Enter activated commands; bracketed paste inserted a prompt without sending it. Escape stopped the fixture turn. | `?` exposed shortcuts; `/help` opened tabbed help; Escape closed panels. Left arrow on an empty composer opened the agent/session view. | `?` opened a grouped shortcut sheet with compose/session/transcript actions. `/permissions` and `/agents` opened their panels; arrows/Enter and Escape operated menus. |
| Diffs | The approval contained a unified diff inside escaped JSON, clipped horizontally in the menu row; no full readable diff pane was observed. | Before approval, an Edit file panel showed `1 -Hello world` / `1 +Hello Apex`; the applied edit also appeared in the transcript. | An inline `Edited greeting.txt (+1 -1)` event showed removed/added lines. This event alone did not establish a completed write; fixture read-back remained unchanged. |
| Approvals | F2 displayed Reject first and Approve second, with `default is no approval`. Selecting Approve and trying Enter/Tab did not resolve the request during this run. F4 still showed Waiting for approval and `A command is still pending`; Escape stopped it. | The edit prompt offered Yes, Yes plus session-wide accept-edits, or No; Escape cancels and Tab amends. Plain Yes completed the edit, confirmed by file read-back. `/permissions` exposed searchable Allow/Ask/Deny plus Recently blocked, Auto mode and Workspace tabs. | `/permissions` offered Ask for approval, Approve for me, Full Access and Read Only, with explanatory text. Read Only was selected via launch flags. No actionable edit approval screen was observed before stopping the test; no approval-usability conclusion is justified. |
| Agent visibility | Add-agent picker showed saved profiles; F4 showed member handle, model and activity. The daemon returned `Responder state unavailable from this daemon`, so authoritative responder stars were unavailable. | Empty-composer left arrow showed session cards grouped by input/work/completion state, plus controls to open/reply/create a session. `/agents` completion said that command was removed and directed agent management through conversation or `.claude/agents/`. | With the shared daemon, `/agents` opened an Agent command center grouped by project, with All/Needs you/Working/Ready/Inactive filters, task status and update age. Initial `--no-daemon` invocation instead explained that shared agents were unavailable; the shared-daemon retry established the command-center observation. |

## Apex fixture details

A new Work thread was created for `/tmp/apex-cli-ui-review/apex`, ID
`work-48e0ec1cec084e4695dcba8bf2e23923`. The saved Null profile was added,
and access was set to Ask for this disposable thread. Changing access had
a confirmation menu with Cancel selected first. No saved profile defaults
were intentionally changed. The actual edit request reached an approval,
but did not complete. This is a pending-approval observation, not a successful
approval round trip. The fixture turn was stopped with Escape.

The checked-out Apex documentation describes a Shift-Tab settings panel;
sending Shift-Tab did not visibly open one in this installed run. Source
documentation therefore cannot substitute for installed UI acceptance here.

## Result verification and recommendations

Direct read-back after the edit attempts:

```
apex   'Hello world\n'
claude 'Hello Apex\n'
codex  'Hello world\n'
```

Only Claude's edit completed in this experiment. Codex continued Working
without a visible actionable approval; attempts were interrupted. That is
an unresolved run result, not proof that Codex lacks approval UI or has a
sandbox defect. Likewise, Apex's stalled approval does not establish its
cause or whether another build behaves the same way.

The strongest Apex UI improvement supported by this run is a readable,
expandable approval/diff panel: show filename, before/after lines and scope,
then explicit per-request approve/reject actions. Fix and retest the pending
approval round trip before considering that flow accepted. Resolve CLI/daemon
compatibility for responder visibility. Codex's project/status agent view is
a useful reference for many concurrent sessions; Apex already has direct
thread-member visibility and dedicated navigation.

GUI screenshots, a true side-by-side window arrangement, long-diff navigation,
mouse interaction, and successful Codex/Apex approval round trips remain open.

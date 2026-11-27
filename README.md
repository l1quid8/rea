# REA

A working pile of reverse-engineering evidence, not a product. Targets are inspected
statically — nothing here is executed, piped into a shell, or network-attributed.

Most of the artifacts are downloaded binaries and generated JSON; those are ignored by
git and regenerate from the committed scripts. What is committed is the evidence that
can't be re-derived cheaply: extracted source, inventories, protocol tables, hashes,
and the writeups.

## Layout

| path | what it is |
|---|---|
| `ClaudeCode-Codex-CLI-REA.md` | current writeup — Claude Code 2.1.332, Codex 0.172.0 |
| `ClaudeCode-Codex-CLI-REA-2026-11-05.md` | superseded pass (2.1.318 / 0.167.0), kept for comparison |
| `evidence/rea-cli-*/` | per-pass facts, extracted modules, string inventories, installers as served |
| `evidence/claude-voice-mode/` | Claude.app 3.1623.0 voice-session protocol, source chunks, caveats |
| `evidence/claude-landing-texture/` | Claude.app landing-field code |
| `evidence/dot-*/` | Dot app internals, startup, trace and LAN correlation |
| `evidence/checklist-context-*/` | Codex checklist/context probes |
| `evidence/kling-4-omni-*`, `evidence/video-metadata-*` | video model and metadata probes |
| `clay-mockup/` | interactive Clay theme mock and its structural diff |
| `narrow-panes/` | before/after screenshots for the narrow-pane overflow fix |
| `mockups/`, `openai-codex-extract/`, `pipeline/`, `results/` | older mock assets and the video pipeline |
| `tools/` | carvers and decoders — `extract-bun-bundle.py`, `decode-bun-graph.py`, `asar-inspect.mjs`, `mp4meta.py` |
| `verification/` | smoke harnesses used to prove the Ghidra MCP round trip |
| `targets/` | downloaded binaries (ignored) |

## Ignored on purpose

`tools/ghidra*`, `targets/*`, the pipeline's Python venv and ONNX weights, Ghidra
project stores, and three multi-hundred-megabyte generated JSON dumps under
`evidence/dot-rea-670/`. Re-fetch Ghidra from its release page; re-derive the dumps from
the committed `scan.mjs`/`trace.mjs` against the target.

## Reading a pass

Every `artifact-facts.txt` opens with what was fetched, from where, and the digest it
was checked against, and closes with what the pass does *not* claim. Keep that shape.

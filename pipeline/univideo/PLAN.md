# UniVideo two-shot runner implementation plan

## Review correction plan (2026-10-27)

Spec: Jigga's review requests an external session log, original plus head-and-
shoulders crop of the same photo per shot, crop boxes/hashes in the manifest,
and s02_her rendered first. Keep all work local until re-review. Optional weight
download/hash optimizations are deferred to keep this correction scoped.

- [x] Session: reproduce tee-before-validation with a real local shell and real
  job validation; move the log to a sibling of the job; verify recovery uses it.
  Owner files: `thunder_session.py`, `tests/test_session.py`.
- [x] References: test a lossless integer-pixel crop, recorded source/crop hashes
  and boxes, rejection of invalid boxes/tampering, and two references in the
  pipeline call. Implement in `prepare.py`, `render.py`, `tests/test_prepare.py`.
  Keep originals byte-for-byte and record reference order explicitly.
- [x] Order: preserve source frame mappings and export names, while a validated
  `render_order` runs s02_her before s01_him.
- [x] Handoff: freeze a new `jobs/pair-originals-crops` job, inspect both crops,
  run the complete local suites and syntax/default checks, update README and
  verification evidence, then hand the concrete artifacts to Jigga. No GPU run.

The original `jobs/pair-originals` artifact remains an archived schema-v1 record;
the corrected schema-v2 runner will require the newly prepared crop job.

Correction verification: 42 UniVideo tests passed with no skips, 6 existing Wan
tests passed, syntax/compilation/default checks passed, and Thunder read-back was
`[]`. Independent local review reported no important findings. Both originals
and prepared clips match the archived baseline; both crops are pixel-exact at
their recorded boxes. GPU inference, two-reference editing quality, Linux setup,
memory/runtime and real cloud recovery/cleanup remain untested. No GPU launched.

## Original implementation scope (historical)

The scope below records the original one-reference implementation. The review
corrections above supersede its reference handling, schema, job path and render
order; the original verification totals below are historical checkpoints.

**Goal:** Prepare the exact first two shots for an independent UniVideo comparison,
without launching a GPU before Jigga reviews the runner and Tyler approves spending.

**Spec:** Jigga's request in the group chat: one original photo per shot, s01_him
and s02_her from `../rented/shots_full.csv`, single-person versions of the recovered
Kling prompt, isolated environment, pinned upstream code/models, bounded Thunder
session, copy completed output back, delete only the created instance.

**Architecture:** Local standard-library Python freezes source/reference hashes,
prompts and frame mappings into a portable job. A separate CUDA adapter loads the
hidden checkpoint once and renders the two jobs. A separate Thunder controller
owns provisioning, elapsed-time limits, output recovery and deletion.

**Tech stack:** Python 3.11 on Linux, PyTorch 2.4.1/cu121, stock UniVideo dependencies,
FFmpeg locally/remotely, Thunder CLI. REA has no Git repository; new work stays in
this directory and does not modify Wan's runner or environment.

## Constraints and review focus

- No paid command during implementation; default/help/dry-run do not create instances.
- s01: source frames 0..46 inclusive, 47 real frames. Repeat its last frame twice
  to 49 (4n+1); trim output back to 47. s02: 47..75, 29 frames, no padding.
- Preserve 24 fps, source order and native geometry. No forced 1280x720 resize.
- Retain original photos byte-for-byte; upstream's square padding happens inside
  its normal reference preprocessing. No face pass, crop, restoration or upscaling.
- Pin code and three model repositories to immutable commits. Validate downloads,
  hardware and imports before loading models. Fail on missing checkpoint keys.
- A $3 proposal is an estimate converted into an elapsed-time deadline using an
  explicit assumed total hourly rate and reserve; it is not a provider hard limit.
  Time must include setup/transfers/render, not just diffusion. Cleanup must still
  run on errors, timeouts and ordinary interruption. SIGKILL/network loss remain
  documented limitations; never claim unconditional deletion.
- Completed shot files must be copied back before deletion even if the next fails.
- Reject absent inputs, wrong fps/count, nonfinite budgets, stale reused output,
  mixed identities, mismatched pinned revisions, and truncated exports.

## Tasks

1. **Preparation and render adapter** (`prepare.py`, `render.py`, `pins.json`,
   `download_models.py`, `requirements.txt`, `bootstrap.sh`). Write failing local
   tests for exact casting/frame padding and safe default operation. Implement
   the portable job, immutable downloads, explicit pipeline initialization and
   native exports. Verify using real local FFmpeg and source inputs, without
   installing GPU dependencies or downloading weights on the Mac.
2. **Disposable session** (`thunder_session.py`, `thunder_run.sh`, session tests).
   Test simulated failures after creation, deadline accounting and own-instance
   cleanup before adding the controller. Upload the portable job and only this
   runner's files. Use an overall monotonic deadline; recover completed outputs
   and logs before deletion. Verify deletion by read-back. Default is a printed
   plan; `--run` is the explicit future paid action.
3. **Review handoff** (`README.md`). Run both local test suites and syntax/help
   checks, prepare real inputs, inspect probes/hashes and get an independent
   review. Document commands, pinned revisions, framing/padding, estimated cost
   assumptions and untested GPU behavior. Hand to Jigga; launch nothing.

## Execution record

- Existing Wan baseline: 6 local tests passed before changes.
- Thunder status read-back: empty at preparation start.
- Ruling: use a sibling directory instead of a worktree because REA is not a Git
  repository and the requested boundary is its own folder/environment.
- Task 1 complete: portable original-input job validated; exact casting and
  47-to-49/29-to-29 mappings checked with real FFmpeg. Raw QP0/YUV420 frames are
  retained; the trimmed viewing copy uses one CRF14 High-profile encode.
- Task 2 complete: deadline includes creation/setup/transfers, reserves the
  estimated cost of the whole cleanup window, and verifies recovered provenance,
  hashes, decoded counts, fps and geometry before atomic local publication.
- Task 3 complete: independent review found and resolved the fresh-clone dirty
  gate, an excessive disk-free threshold, and missing recovery integrity checks.
  Final encoding patch received a scoped independent recheck.
- Final local verification: 37 UniVideo tests passed with no skips under Python
  3.11; all 6 existing Wan tests passed under Python 3.14. Syntax, compilation,
  help/dry-run checks and immutable job read-back passed. Linux/CUDA metadata
  resolution found 49 packages; no GPU packages or model weights were installed
  for that check.
- Ruling: stock area-budget geometry remains 832x464; raw output is retained and
  the preview is not upscaled. A full-size comparison must preserve that geometry.
  Visual acceptance remains Tyler's after the reviewed paid test.
- No GPU instance was launched by this work. Provider fit, actual Linux setup,
  peak memory, runtime and likeness remain unvalidated. No paid run is implied
  by completion of this implementation plan.

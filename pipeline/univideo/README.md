# UniVideo two-shot experiment

This is a separate runner for **s02_her first, then s01_him**. Each shot uses its
untouched original full-body photo plus a head-and-shoulders crop of that same
photo, in that order. It implements Jigga's reviewed corrections for re-review.
**No GPU generation has been validated.** Local checks cannot establish
identity likeness, wardrobe fidelity, GPU fit or runtime.

The Wan runner and its environment remain separate in `../rented/`.

## Prepare locally (no cloud commands)

From the REA directory:

```sh
python3.11 pipeline/univideo/prepare.py --output-dir pipeline/univideo/jobs/NEW-JOB
```

Defaults use `pipeline/work/source_720p24.mp4`, the first two rows of
`pipeline/rented/shots_full.csv`, and `~/Downloads/{him,her}_reference.jpg`.
The corrected job is already prepared at
[`jobs/pair-originals-crops/manifest.json`](jobs/pair-originals-crops/manifest.json).
An existing output directory is rejected. `manifest.json` freezes the source,
shot list, recovered prompt and original reference hashes, the per-shot prompts,
prepared clip hashes, model/code pins, frame mapping and render order. Original
photos are copied byte-for-byte. `reference_crops.json` provides explicit crop
boxes; a copy and its hash are frozen under `inputs/`. Each shot's `reference_crop`
records the source photo path/hash/dimensions, exclusive-right/bottom pixel box,
output dimensions and lossless PNG hash. FFmpeg crops decoded RGB pixels without
resizing, restoration or synthesis. The model's normal square white padding and
encoder resizing are applied independently to both references later.

| Person | Original dimensions | Crop box `[left, top, right, bottom)` | Crop dimensions |
| --- | --- | --- | --- |
| him | 968×1548 | `[270, 50, 650, 430)` | 380×380 |
| her | 1002×1599 | `[365, 55, 745, 435)` | 380×380 |

Inspect [his crop](jobs/pair-originals-crops/s01_him/him_head_shoulders.png) and
[her crop](jobs/pair-originals-crops/s02_her/her_head_shoulders.png). These expose
existing face pixels at a larger fraction of the encoder input; they add no
captured detail. Remaining cutout fragments in the originals are preserved.
Both images are of the same person, not two subjects. The prompt explicitly
assigns the first reference to outfit/build and the second to facial identity.
On the GPU (run `20261028-042113`) both shots ignored the source motion and
stood still in their full-body photo's pose.

`--reference-mode crop` sends only the face crop, as in UniVideo's own id_swap
demo, and swaps the two-reference sentences for one. `--only s02_her` renders a
single shot. Both are frozen in the manifest; jobs without `reference_mode` are
original+crop. The crop-only test job is `jobs/her-crop-only`:

```bash
python3.11 pipeline/univideo/prepare.py --output-dir pipeline/univideo/jobs/her-crop-only --reference-mode crop --only s02_her
```

The archived [`jobs/pair-originals/manifest.json`](jobs/pair-originals/manifest.json)
remains untouched. It uses schema 1 and is rejected by the corrected schema-2
runner; use the new crop job for re-review and any later approved run.

| Shot | Reference | Real source frames at 24 fps | Prepared/model frames | Export |
| --- | --- | --- | --- | --- |
| s01_him | him_reference.jpg | 0–46 inclusive: 47 | 49: duplicate final frame twice | First 47 frames |
| s02_her | her_reference.jpg | 47–75 inclusive: 29 | 29 | All 29 frames |

The manifest keeps shots in source order, while its validated `render_order`
prioritizes the shorter s02_her. Filenames, source timing and joining order stay
unchanged. UniVideo requires frame counts of `4n+1`. Its stock loader would otherwise
truncate the first shot to 45 frames. Padding is confined to that shot; no frame
from the next shot enters its conditioning. No frame interpolation is used.

Prompts preserve the recovered Kling instruction's identity, full reference
outfit, source motion, white background and camera framing requirements, scoped
to the one person in each shot. This tests whole-person replacement; the stock
UniVideo example demonstrates face replacement, so outfit behavior is untested.

## Review before spending

```sh
python3 pipeline/univideo/thunder_session.py --help
bash pipeline/univideo/thunder_run.sh
```

Default invocation prints a plan and does not contact Thunder. Review the
manifest and all scripts before using `--run`. A future paid invocation requires
an explicit assumed **total** hourly rate via `--hourly-usd`, including compute
and storage; the runner does not fetch or verify a current quote.

The proposed $3 envelope is converted to an elapsed-time deadline after reserving
the larger of $0.35 or the assumed cost of the 165-second cleanup window.
Timing starts before creation and includes
provisioning, installation, downloading, transfers and inference. It is **not a
provider-enforced dollar limit**. Network loss, SIGKILL, host shutdown, ambiguous
creation responses or provider deletion failures can leave billing running.
Deletion failures are surfaced with the known instance ID; check the Thunder
console if an interrupted create returned no ID.

The remote live log is `/home/ubuntu/rea-univideo-session.log`, a sibling of
`/home/ubuntu/rea-univideo-job`. It exists outside the strict immutable job file
allowlist before bootstrap validation. Recovery downloads that same external
path as the local `session.log`. A log placed inside the job is still rejected.

The render runs detached on the instance (`nohup setsid`, under the same remote
`timeout`). The Mac launches it with one short SSH call, then polls every 20 s with
short calls that return the render's state and the new log bytes, which are appended
to the local log. A failed poll is retried; only 10 minutes with no successful contact
ends the session (recovery and deletion still run). `mkdir /home/ubuntu/rea-univideo-run`
is the launch lock, so a retried launch never starts a second render. The pid and
exit status live in that directory. `thunder_run.sh --run` holds the Mac awake with
`caffeinate -is`. Before this, the render lived inside one long SSH session, and a
dropped connection at 04:00 on 2026-10-28 killed it after a paid setup.

The controller refuses existing Thunder instances, records its created ID,
tries to retrieve completed shots, incomplete raw renders and logs on failure, deletes only that ID,
then checks that it is absent. It does not delete unrelated instances.

## Isolated GPU environment

`bootstrap.sh JOB` is the remote entrypoint. It uses only
`$HOME/rea-univideo/{venv,upstream,models}` and the uploaded job. No Wan dependency
environment is reused. The pinned commit and model repository revisions live in
`pins.json`; key Python dependencies are exact versions in `requirements.txt`.
Transitive dependencies are resolved at installation and are not a complete
environment lock.

The GPU environment requires Python 3.11.14 and PyTorch 2.4.1/CUDA 12.1.
Its resolved package list is printed into the retained session log.
The hidden variant uses Qwen2.5-VL-7B, HunyuanVideo transformer/VAE/scheduler and
the released UniVideo checkpoint. Selected weight downloads total roughly
69 GB before caches, packages and outputs. The optional transformer-download and
repeated-hashing optimizations from review are deferred; this correction keeps
the existing model-loading and integrity checks. Bootstrap checks hardware, free disk,
imports and a CUDA operation before downloading models. Gates require 110 GiB
free before downloading and 20 GiB afterward, 58 GiB total host RAM and 48 GiB
available. Actual peak host/GPU memory use remains unvalidated.

Inference uses the stock swap task `i+v2v_edit`, 50 steps, text guidance 7,
image guidance 2, timestep shift 7 and seed 42 for each shot. Global Python,
NumPy and Torch RNGs are seeded as well as the pipeline's noise generator.
Missing or mismatched checkpoint parameters stop the run.

## Geometry and results

The stock `height=480,width=832` arguments specify an **area budget**, not an
exact output canvas. For this 1280×720 input, upstream resizes to approximately
843×474 then crops the bottom/right to multiples of 16, producing **832×464**.
Metadata records the actual preprocessing and generated dimensions. No output is
stretched to 1280×720, upscaled, restored or face-swapped.

Completed results retain `raw.mp4` (including the first shot's padded tail),
`video.mp4` (47 or 29 real frames at 24 fps), and `metadata.json` with timing and
geometry. Raw frames use lossless H.264/YUV420 encoding; the trimmed viewing copy
uses one H.264 CRF 14 encode from that raw file. Inspect each trimmed shot at native size alongside the source and
Kling, scoring likeness, reference outfit, motion, background and temporal
artifacts separately. A face-only match does not pass the whole-person target.

If preview export, probing or metadata creation fails, the renderer retains any
nonempty `raw.mp4` at `out/.incomplete-SHOT/raw.mp4` and propagates the original
failure. Recovery copies it to local `incomplete/SHOT/raw.mp4` before deleting
the owned instance. These files are unverified and may be truncated, including
when the raw encoder itself failed. They never count as completed shots;
`session.json` records them separately under `recovered_raw_shots`. Failed raw
transfers retain any bytes at `incomplete/SHOT/.raw.mp4.partial`. Recovery uses
the existing bounded window, so transfer failures or a deadline can still prevent
a complete copy; those errors are recorded and deletion is still attempted.

For a later comparison, bound Kling to its own cut intervals: shot 1 starts at
frame 0 and ends before 48; shot 2 starts at 48 and ends before 78. The corresponding
source starts are 0 and 47. Do not use a global timing offset or cross a cut to
fill a panel. `../rented/compare.sh` requires 1280×720 candidate input, so it is
not directly suitable for these native UniVideo files.

## Local verification

```sh
python3.11 -m unittest discover -s pipeline/univideo/tests -v
python3 -m unittest discover -s pipeline/rented/tests -v
bash -n pipeline/univideo/bootstrap.sh pipeline/univideo/thunder_run.sh
```

Session tests simulate cloud commands. Shell regressions run the controller's
actual launch and poll commands in local bash against a real prepared manifest and
validator: one checks the live log sits outside the job and is recovered byte for
byte; one drops four polls and loses the launch reply mid-render, and checks the
render finishes once, the log streams completely and the instance is deleted. Only
the Linux `timeout`/`setsid` commands and cloud transport are replaced. The
launch/poll commands were also run once over real SSH against Ubuntu 22.04 in Docker,
with sshd killed mid-render; the old single-session design died there, the new one finished. Preparation checks use
real local FFmpeg, including exact decoded crop-pixel equality, invalid boxes,
crop/provenance tampering and reference ordering.
Neither exercises paid provisioning, Linux package installation, downloading
weights, model loading or inference.

`test_raw_recovery.py` drives real raw encoding, injected post-render failures,
the recovery shell and local file transfers through session cleanup. It checks
that raw bytes reach local storage before the simulated deletion, that the
original export failure remains visible, and that incomplete shots cannot be
published as verified results. No GPU is used by these regressions.

Original local review checkpoint: **42 UniVideo tests and 6 existing Wan tests passed**. See
[`verification/summary.json`](verification/summary.json) and the adjacent test logs
for the checked artifact hashes and limits of this verification.

Use Python 3.11 for the complete UniVideo local suite, including the NumPy frame
export tests. On a Python without NumPy, those two tests are skipped. The
Linux/CUDA dependency metadata resolved successfully; the snapshot in
[`verification/requirements-linux-resolved.txt`](verification/requirements-linux-resolved.txt)
is evidence from this check and is not used as an installation constraint.

## Sources

- [Pinned UniVideo source and stock swap example](https://github.com/KlingAIResearch/UniVideo/blob/893c9da04b87fdf5099e8e0e9ef164bca6753327/univideo_inference.py#L233)
- [Pinned frame/geometry preprocessing](https://github.com/KlingAIResearch/UniVideo/blob/893c9da04b87fdf5099e8e0e9ef164bca6753327/utils.py#L90)
- [Released checkpoint](https://huggingface.co/KlingTeam/UniVideo)
- [Recovered successful job and research evidence](../../evidence/kling-4-omni-2026-10-27/README.md)

See `PLAN.md` for implementation scope and the local verification record.

# Thunder test runner

No instance has been created or GPU render tested by this change.

After Tyler approves spending, the local entrypoint is:

```sh
bash pipeline/rented/thunder_run.sh --run
```

Without `--run`, it only prints help. It requires `tnr` authentication and the
existing source file in `pipeline/work/`; reference photos and Kling's file
default to `~/Downloads` (`--media-dir` overrides this). Results and the created
instance ID are saved in a timestamped `pipeline/rented/results/` directory.

The runner refuses to start when Thunder already has instances. It creates one
A100 with 150 GB disk. Only then can it inspect the actual hardware and software.
The first remote step prints Python, PyTorch, CUDA and nvidia-smi information,
and requires exactly one A100 with at least 79 GiB usable physical memory.

## FlashAttention compatibility gate

`preflight.py` selects a wheel from the pinned official Dao-AILab FlashAttention
2.8.3.post2 GitHub release using the actual Python ABI, Torch major/minor,
Torch CUDA major and C++ ABI. Upstream names CUDA 12.x wheels `cu12`; the CUDA
13 toolkit installed on the host is not the Torch runtime version.

At preparation time, that release has **no Torch 2.9 wheels**. Therefore, a
Thunder image with Torch 2.9 currently stops before uploading media, installing
Wan or downloading weights. Do not describe this setup as GPU validated or
ready for a $2 render. A compatible official wheel or a separately verified
older environment is still needed; the runner will not compile or silently
downgrade Torch. Successful wheel installation must also pass a real CUDA
FlashAttention operation. Torch/vision/audio and flash-attn versions are then
constrained during Wan dependency installation.

`run_test.sh` defaults `ROOT` to `$HOME`, with `JOB=$ROOT/job`,
`WAN=$ROOT/Wan2.2`, and `CKPT=$ROOT/Wan2.2-Animate-14B`. It supports explicit
path overrides. Thunder uses the `ubuntu` user, so apt runs through sudo.
The original independent-shot render plan is unchanged.

## Two render modes

`MODE` selects what Wan is asked to do with the person in the shot:

| `MODE` | `replace_flag` | What it does | Preprocess outputs |
| --- | --- | --- | --- |
| `replace` | on | inpaints the masked person into the shot's own pixels | `src_ref.png`, `src_pose.mp4`, `src_face.mp4`, `src_bg.mp4`, `src_mask.mp4` |
| `animate` | off | **generates** the character from the reference image, driven by the shot's pose/face | `src_ref.png`, `src_pose.mp4`, `src_face.mp4` |

Source: `wan/animate.py` (`generate(..., replace_flag=False)`), and
`wan/modules/animate/preprocess/preprocess_data.py`. Animate mode needs no SAM2
mask and no background video, and `use_relighting_lora` is only set in replace
mode (`wan/animate.py` documents the LoRA as "for character replacement").
**`replace` is the default** (it keeps the source scene, like Kling's Recreate).
Animate mode rebuilds clothing and background from the reference, and sizes the
output from the reference image: with the portrait photos it rendered 752x1200,
which an old `scale=1280:720` then stretched ~2.8x. Animate is now opt-in
(`MODE=animate`) and pads the reference onto a white 1280x720 canvas first.
Every render must be 1280x720: the run stops after preprocessing if
`src_pose.mp4` isn't, and nothing anywhere rescales a render to fit.

Shot lists: `shots_test.csv` (3 s window), `shots_full.csv` (all 11 shots),
`shots_pair.csv` (one shot of each person, for a cheap likeness test).

```sh
bash pipeline/rented/thunder_run.sh --run --shots pair   # 45 min render cap
```

## Comparison (local, after the pod)

```sh
bash pipeline/rented/compare.sh pipeline/rented/results/<run> [shots.csv]
```

Writes `compare_wide.mp4` (source | ours | Kling, 3840x760) and
`compare_tall.mp4` (same, stacked, 1280x2280). Every panel is full 1280x720 with a
label bar; Kling is aligned per shot from `kling_offsets.csv` (0-5 frames,
measured). Judge it by eye at full size.

The face pass (`face_pass.py`, `local_finish.sh`, `identity_score.py`) is parked
in `parked/` and is not part of the pipeline. It fitted faces on stretched renders
and pasted guesses on frames with no detected face; if a face step comes back it
should be FaceFusion on correctly sized video.

## Cleanup and limits

A `finally` block attempts deletion of only the created instance on success,
ordinary errors, Ctrl-C and SIGTERM; deletion is retried and empty status is
required before reporting cleanup success. Render/setup has a 100-minute
remote deadline. This is not a hard dollar budget; provisioning, preflight,
transfers, disk and failed work also cost money.

No local cleanup handler can survive SIGKILL, a laptop shutdown, network loss,
or an ambiguous create response that never returned an instance ID. If
interrupted, run `tnr status --json` and resolve any remaining instance in the
Thunder console/CLI. A failed deletion is reported loudly with the recorded ID.

Tests use simulated CLI/SSH responses; they do not exercise Thunder billing,
SSH, package installation or model generation:

```sh
python3 -m unittest discover -s pipeline/rented/tests -v
bash -n pipeline/rented/run_test.sh pipeline/rented/thunder_run.sh
```

References: [Thunder CLI connection implementation](https://github.com/Thunder-Compute/thunder-cli/blob/main/cmd/connect.go),
[official flash-attn release](https://github.com/Dao-AILab/flash-attention/releases/tag/v2.8.3.post2).

# Kling 4.0 / Omni reference: reproduction brief

Research date: October 27, 2026, America/Los_Angeles. This pass inspected public
sources, existing local artifacts, and the signed-in saved Kling result. It
started no GPU instance and submitted no generation. This is a reproduction
target and experiment proposal; no replacement model has passed it yet.

## Recovered successful job

The saved result's `materialId=324961452318568` matches the suffix of the local
download's `AIGC.ProduceID`. Its visible badges read **Video / Kling 4.0 /
Adaptive / 720p**. The player shows approximately 15 seconds. The present
1080p / 10s toolbar is a separate observation.

The saved prompt assigns the man to the `him_reference.jpg` chip and the woman
to `her_reference.jpg`. Those filenames were recovered from the inline chips'
DOM-backed CDN paths. The attached source-video asset is named `my_movie_3.mov`.
The prompt specifies faces, complete reference outfits, movement, cuts, static
framing, and the white studio background. This is a whole-person reference edit
with preservation requirements.

- [Saved result](https://kling.ai/app/creations/grid?project=930308675758469135&ac=1&slotId=943556721174921282&materialId=324961452318568)
- [Recovered prompt](successful-prompt.txt): bracketed filenames replace the two inline image chips; they are not recovered API syntax.
- [Provenance record](provenance.json): observations, local SHA-256 hashes, probes, candidate commit, and unresolved fields.

The browser could inventory both remote video assets, but both asset downloads
failed. Uploaded/local byte equality remains unverified. The original request
body, historical mode flags, seed, hidden expanded prompt, and backend revision
have not been recovered.

## What the sources establish

**4.0 behavior.** The current guide explicitly includes Creative Recreation and
subject replacement. It distinguishes editing an existing clip from using a
clip as a generative reference, and recommends explicit asset roles. That
distinction belongs in our own pipeline's task contract.
[Official 4.0 guide, sections 2.1 and 3.1](https://kling.ai/quickstart/kling-4-model-user-guide)

**Disclosed architecture.** The supplied report identifies Kling-O1, dated
December 18, 2025. It describes a multimodal prompt enhancer, an Omni-Generator,
and diffusion super-resolution conditioned on both low-resolution latents and
multimodal references. Reference/edit training and identity-consistency data
filtering are relevant mechanisms. The report does not establish the exact 4.0
architecture or prove that a dedicated face encoder is absent. It also does
not establish a quality ceiling for an independent implementation.
[Kling-Omni report, sections 2–3](https://arxiv.org/html/2512.16776v1)

**A direct implementation candidate.** UniVideo is released Kling Team/Waterloo
research using Qwen2.5-VL and HunyuanVideo. Its `i+v2v_edit` example accepts a
reference image and a source video for face replacement. Source/reference
latents condition generation; there is no pixel-preservation guarantee. The
stock example targets one face, so full-body outfit replacement and two-person
binding remain tests. Its multi-reference `multiid` demo is generation without
a source video and should not be substituted for editing.
[Pinned code](https://github.com/KlingAIResearch/UniVideo/tree/893c9da04b87fdf5099e8e0e9ef164bca6753327),
[swap example](https://github.com/KlingAIResearch/UniVideo/blob/893c9da04b87fdf5099e8e0e9ef164bca6753327/univideo_inference.py#L233),
[released model](https://huggingface.co/KlingTeam/UniVideo)

An author estimates approximately 60 GB GPU memory for editing demos; this
makes an A100 80 GB plausible at the demo's pixel budget, without validating
our case or its runtime. There is no measured cost estimate for our input.
[Author's memory estimate](https://github.com/KlingAIResearch/UniVideo/issues/1#issuecomment-3749993804)

## Existing evidence needs a clean baseline

Fresh probes verify 367 normalized source frames versus 361 Kling frames at
24 fps. Their cuts drift. The old pair's raw renders are 752×1200, then stretched
to 1280×720; the old replacement render used the wrong casting. Neither
validates today's corrected pipeline.

The current comparison aligns shot starts but does not bound Kling's slice at
its next cut. Consequently s04 crosses its next cut by two frames, s09 by four,
and s11 repeats the final Kling frame for nine of sixteen displayed frames.
These views are useful for watching, but unsuitable for strict timing scores.
See [comparison construction](../../pipeline/rented/compare.sh#L48) and
[cut offsets](../../pipeline/rented/kling_offsets.csv).

## Proposed first experiment

1. Keep the same two original photos, natural casting, and recovered intent.
   Additional photos, face-only crops, restoration, and training are separate
   later experiments. Preserve every raw output.
2. Adapt UniVideo's **hidden** checkpoint and `i+v2v_edit` path. Its reference
   list will contain both original images, ordered **him, her**, within one
   batch entry: `ref_images=[[him_image, her_image]]`. Translate the recovered
   prompt's inline chips into explicit reference-image-1/man and
   reference-image-2/woman instructions. The editor accepts a list, but its
   supplied swap demo uses one image; two-person binding is experimental.
   Start with one 77-frame input window from the normalized source, frames 0–76. Only score
   the first two complete shots, frames 0–75; frame 76 begins a third shot.
   Use the stock 480×832 pixel budget, source aspect ratio, 50 steps, seed 42,
   text guidance 7, and image guidance 2. This is an initial feasibility test.
3. Record actual preprocessing dimensions and the source-frame-to-output-time
   mapping. Pin model revisions and seed global Torch/CUDA RNGs as well as the
   pipeline's noise generator. The stock CLI hardcodes inputs; its 24 fps
   exporter and preprocessing must be checked before using other source rates.
4. Compare within each video's own cut boundaries, at the candidate's native
   geometry and with undistorted Kling/source panels. Score each person's
   likeness, identity crossing, reference wardrobe, expression/pose timing,
   background/camera drift, and temporal artifacts separately. Report failed
   face detections as failures/coverage; do not silently omit them. Human
   full-size review is the acceptance decision.
5. If the candidate preserves identity and performance, test harder shots and
   reference-conditioned resolution refinement. A face-only success does not
   pass the whole-person target. Keep the corrected Wan replacement test as
   an independent baseline; it has not become evidence against UniVideo.

Before any paid run, prepare an isolated dependency environment and bounded
runner, validate downloads and hardware assumptions, and resolve the test's
spending cap. This research pass makes no changes to the existing runner.

Fallback candidates for later investigation are
[Kiwi-Edit](https://github.com/showlab/Kiwi-Edit) and
[Stand-In with VACE](https://github.com/WeChatCV/Stand-In). Their availability
does not establish Kling-level likeness on this movie.

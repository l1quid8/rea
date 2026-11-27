# AI-generated video: what the container metadata actually says

Scope: 45 video files in `~/Downloads` (top level, mp4/MOV/webm). Read-only inspection.
Tooling: `REA/tools/mp4meta.py` (hand-rolled ISO-BMFF box walker), `ffprobe`.

## What was found

Two distinct, machine-readable labeling regimes, and nothing else:

| file | regime | carrier |
|---|---|---|
| `kling_20261026_VIDEO_{Recreate,Replace}_*.mp4` (5 files) | China AIGC label (TC260) | `moov/udta/meta` mdta key `AIGC` |
| `Put_a_"for_sale"_sign_in_the_f.mp4` | C2PA Content Credentials + SynthID | top-level `uuid` box (6,137 bytes, JUMBF) |

Everything else is either unlabeled or a false positive. `AIGC` / `jumb` / `c2pa`
string hits inside `mdat` of `woo.mp4`, `My Movie 3.mov`, `GANGANG.mp4`,
`04137a80….mob.mp4` and `2510310470-….mp4` are random bytes in compressed
video data, not boxes. There is no manifest in those files.

## Kling: AIGC mdta key

`ffprobe -show_format` surfaces it as a format tag:

```json
{"Label":"1",
 "ContentProducer":"kling",
 "ProduceID":"SGP_PROD_ai_web_324957823306648",
 "ReservedCode1":null,
 "ContentPropagator":"kling",
 "PropagateID":"SGP_PROD_ai_web_324957823306648",
 "ReservedCode2":null}
```

Structure: `moov/udta/meta/{hdlr,keys,ilst}` with five mdta keys
(`com.apple.quicktime.minor_version`, `major_brand`, `compatible_brands`,
`AIGC`, `encoder`). `ProduceID == PropagateID` here because producer and
propagator are the same service. Prefix `SGP` = the serving region of the
generation worker; `ai_web` = the web client. One ID per render
(`…324957823306648`, `…324958856303533`, `…324961452318568`,
`…324997250301180`, `…324959876308815`).

Container fingerprint of all five files (server-side transcode, not the user's):

- muxer `Lavf60.16.100` (FFmpeg 6.0.x), `compatible_brands isomiso2avc1mp41`
- stream encoder tag `Lavc60.31.102 h264_slapi` — libavcodec 60.31.102 with a
  codec named `h264_slapi` that is **not** in upstream FFmpeg (8.1 here exposes
  only `libx264`/`h264_videotoolbox`), i.e. a patched/hardware encoder
- moov-first layout + trailing `free` box (faststart), `VideoHandler`/`SoundHandler`
  handler names, AAC-LC 44.1 kHz stereo ≈128 kb/s with an audio track placed
  **before** video (track 0 = aac)
- 24 fps everywhere; durations land on frame counts, not whole seconds
  (353 f = 14.708 s, 361 f = 15.042 s, 265 f = 11.042 s)

Geometry per file (the filename is the strongest hint about the task type —
`Recreate` preserves a source aspect, `Replace th…` is video-to-video):

| file | WxH | frames | s | video kb/s |
|---|---|---|---|---|
| Recreate_t_3002 | 1416x648 (2.19:1) | 353 | 14.708 | 5,273 |
| Recreate_t_3085 | 1280x720 | 361 | 15.042 | 5,308 |
| Recreate_t_3250 | 1280x720 | 361 | 15.042 | 3,937 |
| Recreate_t_5804 | 720x1280 | 265 | 11.042 | 12,948 |
| Replace_th_3149 | 1080x1920 | 353 | 14.708 | 12,356 |

## Google: C2PA + SynthID

`Put_a_"for_sale"_sign_in_the_f.mp4` carries a signed manifest in a top-level
`uuid` box (uuid `d8fec3d6-1b0e-483c-9297-5828877ec481`) with JUMBF blocks
`c2pa.claim.v2`, `c2pa.signature`, `c2pa.hash.bmff.v3`, `c2pa.actions.v2`.

Claim (`c2pa.claim.v2`):

- `instanceID` `c71e843d-cb38-319f-b02e-4043cb4514f3`
- manifest URN `urn:c2pa:e6ad9ee7-07fd-0dd9-fcc5-4bea01cab300`
- `claim_generator_info.name` = `Google C2PA Core Generator Library`,
  version `943635414:943635414`
- hard binding `c2pa.hash.bmff.v3`, sha256 over the BMFF byte ranges, with
  exclusions `/ftyp`, `/uuid`, `/mfra`, `/free` (offset/value pairs recorded)

Actions (`c2pa.actions.v2`) — the interesting part, two actions:

1. `c2pa.created`, description `Created by Google Generative AI`,
   `digitalSourceType` `trainedAlgorithmicMedia`
2. `c2pa.edited`, description `Applied imperceptible SynthID watermark`,
   `digitalSourceType` `trainedAlgorithmicMedia`

No `parentOf`/ingredient assertion is present, so the manifest claims no input
asset — nothing in it names the model, the prompt, or a user account. The only
prompt trace is the download filename, which the pipeline derives from the
prompt ("Put a "for sale" sign in the f…"). The signed timestamp token is
`2026-07-09T17:26:36Z`, matching the file's Jul 9 mtime (10:31 local).

Codec side: `encoder` tag `Google`, 1280x720, 24 fps, 240 frames = exactly 10.000 s,
AAC 44.1 kHz, `moov` after the uuid box.

Related but unsigned: `Glass_Mango_ASMR_Video_Creation.mp4`,
`Glass_Strawberry_ASMR_Video_Ready.mp4`, `Stormtrooper_s_Snowman_Battlefield_Video.mp4`,
`Lab_log__202506090353_7kisf.mp4` are all 1280x720, 24 fps, **8.000 s / 192 frames**,
mdat-before-moov, SEI `x264 - core 155 r2901 7d0ff22`, `©too` = `Google`. Same
8 s @ 24 fps generator signature, no provenance box.

## Durability test (provenance vs. a plain remux)

Both labels are pure container metadata, so they die the moment anything
re-muxes the file:

- `ffmpeg -i kling_…_3002_0.mp4 -c copy -movflags +faststart out.mp4` →
  `AIGC` tag gone (only `encoder=Lavf62.12.101` left); video bitstream untouched.
- `ffmpeg -i Put_a_"for_sale"….mp4 -c copy out.mp4` → `uuid` C2PA box gone;
  manifest unrecoverable, since the hard binding is also the only copy of the hash.
- Re-encoding obviously drops both as well (tested with a 2 s libx264 transcode).

C2PA is cryptographically verifiable *if* the file is unmodified. The AIGC key
is not signed at all — it is just a tag anyone can add, edit, or drop.

## Reproduce

```
python3 REA/tools/mp4meta.py <file>            # box tree + mdta keys + uuid payload
ffprobe -v error -show_format -show_streams <file>
```

#!/usr/bin/env python3
"""Freeze exactly the first two source shots into a portable, verified CPU-only job."""
import argparse
import csv
from fractions import Fraction
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
DEFAULT_SOURCE = HERE.parent / "work/source_720p24.mp4"
DEFAULT_SHOTS = HERE.parent / "rented/shots_full.csv"
DEFAULT_PROMPT = HERE.parents[1] / "evidence/kling-4-omni-2026-10-27/successful-prompt.txt"
DEFAULT_CROPS = HERE / "reference_crops.json"
EXPECTED_SHOTS = [("s01_him", 0, 46, "him"), ("s02_her", 47, 75, "her")]
RENDER_ORDER = ["s02_her", "s01_him"]
# A single-shot test renders one of the frozen shots; s02_her still comes first in a full run.
RENDER_ORDERS = (RENDER_ORDER, ["s02_her"], ["s01_him"])
# "crop" sends only the head-and-shoulders crop, as in UniVideo's own id_swap demo.
REFERENCE_MODES = ("original+crop", "crop")
CROP_OPERATION = "crop decoded RGB pixels; no resize, restoration, or synthesis"
SETTINGS = {"task": "i+v2v_edit", "height": 480, "width": 832,
            "num_inference_steps": 50, "guidance_scale": 7.0,
            "image_guidance_scale": 2.0, "timestep_shift": 7.0, "seed": 42,
            "dtype": "bfloat16", "mllm_cond_video_num_frames": 2,
            "geometry": "stock area budget; source aspect then bottom/right crop to multiples of 16"}
NEGATIVE_PROMPT = ("Bright tones, overexposed, oversharpening, static, blurred details, subtitles, style, works, "
                   "paintings, images, static, overall gray, worst quality, low quality, JPEG compression residue, "
                   "ugly, incomplete, extra fingers, poorly drawn hands, poorly drawn faces, deformed, disfigured, "
                   "misshapen limbs, fused fingers, still picture, messy background, three legs, walking backwards, "
                   "computer-generated environment, weak dynamics, distorted and erratic motions, unstable framing "
                   "and a disorganized composition.")


def load_pins():
    return json.loads((HERE / "pins.json").read_text())


def sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def command(args):
    result = subprocess.run([str(a) for a in args], capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(f"{args[0]} failed ({result.returncode}): {result.stderr[-6000:]}")
    return result.stdout


def probe_video(path):
    data = json.loads(command(["ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
                               "-show_entries", "stream=width,height,avg_frame_rate,r_frame_rate,nb_read_frames:format=duration",
                               "-of", "json", path]))
    streams = data.get("streams", [])
    if len(streams) != 1:
        raise ValueError(f"Expected one readable video stream: {path}")
    stream = streams[0]
    for key in ("avg_frame_rate", "r_frame_rate"):
        try:
            rate = Fraction(stream[key])
        except (KeyError, ValueError, ZeroDivisionError) as exc:
            raise ValueError(f"Missing valid 24 fps metadata in {path}") from exc
        if rate != 24:
            raise ValueError(f"Expected exactly 24 fps, got {key}={rate} in {path}")
    frames = int(stream.get("nb_read_frames", 0))
    if frames <= 0:
        raise ValueError(f"Empty video: {path}")
    return {"width": int(stream["width"]), "height": int(stream["height"]),
            "frames": frames, "fps": 24}


def image_dimensions(path):
    data = json.loads(command(["ffprobe", "-v", "error", "-select_streams", "v:0",
                               "-show_entries", "stream=width,height", "-of", "json", path]))
    streams = data.get("streams", [])
    if len(streams) != 1:
        raise ValueError(f"Expected one readable reference image: {path}")
    return [int(streams[0]["width"]), int(streams[0]["height"])]


def read_crop_boxes(path):
    config = json.loads(Path(path).read_text())
    boxes = config.get("boxes", {})
    if config.get("schema_version") != 1 or set(boxes) != {"him", "her"}:
        raise ValueError("Crop config requires schema 1 and exactly him/her boxes")
    for box in boxes.values():
        if (not isinstance(box, list) or len(box) != 4 or any(type(v) is not int for v in box)
                or box[0] < 0 or box[1] < 0 or box[2] <= box[0] or box[3] <= box[1]):
            raise ValueError("Crop box must be integer [left, top, right, bottom) with positive area")
    return boxes


def crop_metadata(shot, box, dimensions):
    if box[2] > dimensions[0] or box[3] > dimensions[1]:
        raise ValueError(f"Crop box is outside {shot['who']} reference dimensions")
    return {"path": f"{shot['name']}/{shot['who']}_head_shoulders.png",
            "source_reference": shot["reference"], "source_sha256": shot["reference_sha256"],
            "source_dimensions": dimensions, "box_xyxy": box,
            "output_dimensions": [box[2] - box[0], box[3] - box[1]], "operation": CROP_OPERATION}


def read_shots(path):
    with Path(path).open(newline="") as stream:
        rows = list(csv.reader(line for line in stream if line.strip() and not line.lstrip().startswith("#")))
    parsed = []
    for row in rows[:2]:
        if len(row) != 4:
            raise ValueError("Shot CSV requires name,first_frame,last_frame,who")
        name, first, last, who = [value.strip() for value in row]
        parsed.append((name, int(first), int(last), who))
    if parsed != EXPECTED_SHOTS:
        raise ValueError("First two CSV shots must be s01_him 0..46 and s02_her 47..75 with natural casting")
    result = []
    for name, first, last, who in parsed:
        count = last - first + 1
        model = ((count - 1 + 3) // 4) * 4 + 1
        result.append({"name": name, "who": who, "first_frame": first, "last_frame": last,
                       "source_frames": count, "model_frames": model, "tail_padding": model - count,
                       "frame_mapping": [min(first + index, last) for index in range(model)]})
    return result


def make_prompt(original, who, reference_mode="original+crop"):
    if who == "him":
        pattern = r"In every shot with the man, replace him with (.*?) In every shot with the woman,"
        person = "man"
    elif who == "her":
        pattern = r"In every shot with the woman, replace her with (.*?) Copy each person's motion exactly:"
        person = "woman"
    else:
        raise ValueError("Unknown reference identity")
    match = re.search(pattern, " ".join(original.split()))
    if not match:
        raise ValueError("Recovered prompt has unexpected person descriptions")
    description = re.sub(r"\[(?:him|her)_reference\.jpg\]", "the reference image", match.group(1))
    if reference_mode == "original+crop":
        references = ("The first reference is the original full-body photo for the complete outfit and build. "
                      "The second reference is a head-and-shoulders crop of the same person from that original photo for facial identity. "
                      "Both references show the same person; replace only the one person in this shot. ")
    elif reference_mode == "crop":
        references = ("The reference image is a head-and-shoulders photo of this person for facial identity; "
                      "the description gives the rest of the outfit. Replace only the one person in this shot. ")
    else:
        raise ValueError(f"Unknown reference mode: {reference_mode!r}")
    return (f"Replace the {person} in this source shot with {description} " + references +
            "Copy the person's motion in this source shot exactly, including expressions, gestures, and gaze. "
            "Keep the clean white studio background, bright even lighting, and source camera framing. "
            "Preserve this person's face, build, and skin tone throughout. "
            "No additional people, extra limbs, face changes, or warped clothing.")


def native_geometry(source_width, source_height, settings=SETTINGS):
    aspect = source_width / source_height
    height = math.sqrt(settings["height"] * settings["width"] / aspect)
    resized = [round(height * aspect), round(height)]
    return {"resized_width": resized[0], "resized_height": resized[1],
            "width": resized[0] // 16 * 16, "height": resized[1] // 16 * 16}


def contained_file(job, relative):
    if not isinstance(relative, str) or not relative or Path(relative).is_absolute():
        raise ValueError(f"Expected a relative job path: {relative!r}")
    path = (job / relative).resolve()
    if not path.is_relative_to(job.resolve()):
        raise ValueError(f"Job path escapes root: {relative}")
    if not path.is_file():
        raise FileNotFoundError(path)
    return path


def validate_job(job: Path) -> dict:
    """Validate a portable unused job. No heavy imports, network, or GPU operations."""
    job = Path(job).resolve()
    manifest = json.loads((job / "manifest.json").read_text())
    if manifest.get("schema_version") != 2 or manifest.get("fps") != 24:
        raise ValueError("Unsupported job schema or fps")
    if manifest.get("render_order") not in RENDER_ORDERS:
        raise ValueError("Render order must prioritize s02_her before s01_him, or render one shot alone")
    # Jobs frozen before reference modes existed always used original+crop.
    reference_mode = manifest.get("reference_mode", "original+crop")
    if reference_mode not in REFERENCE_MODES:
        raise ValueError(f"Unknown reference mode: {reference_mode!r}")
    if manifest.get("pins") != load_pins():
        raise ValueError("Job pins do not match this runner's immutable revisions")
    if manifest.get("settings") != SETTINGS or manifest.get("negative_prompt") != NEGATIVE_PROMPT:
        raise ValueError("Job settings differ from reviewed settings")
    # Reject symlinks, unexpected files, and anything that could be uploaded outside the job.
    if any(path.is_symlink() for path in job.rglob("*")):
        raise ValueError("Job must not contain symlinks")
    if (job / "out").exists() or any(job.glob(".render-*")):
        raise ValueError("Job out/staging already exists; refuse stale output reuse")
    inputs = manifest.get("inputs", {})
    for name in ("shots_csv", "recovered_prompt", "reference_crops"):
        item = inputs[name]
        path = contained_file(job, item["path"])
        if sha256(path) != item["sha256"]:
            raise ValueError(f"Input hash mismatch: {name}")
    source = inputs.get("source", {})
    if source.get("probe", {}).get("fps") != 24 or source.get("probe", {}).get("frames", 0) < 76:
        raise ValueError("Invalid source provenance")
    if not re.fullmatch(r"[a-f0-9]{64}", source.get("sha256", "")):
        raise ValueError("Invalid original source hash")
    expected = read_shots(contained_file(job, inputs["shots_csv"]["path"]))
    boxes = read_crop_boxes(contained_file(job, inputs["reference_crops"]["path"]))
    text = contained_file(job, inputs["recovered_prompt"]["path"]).read_text()
    shots = manifest.get("shots", [])
    if len(shots) != 2:
        raise ValueError("Exactly two shots required")
    allowed_files = {"manifest.json", *(inputs[name]["path"] for name in
                                        ("shots_csv", "recovered_prompt", "reference_crops"))}
    for shot, required in zip(shots, expected):
        if any(shot.get(key) != value for key, value in required.items()):
            raise ValueError("Shot casting, frame counts, or padding differ from reviewed mapping")
        if shot.get("prompt") != make_prompt(text, shot["who"], reference_mode):
            raise ValueError("Shot prompt differs from single-person recovered prompt")
        for key in ("video", "reference"):
            expected_name = f"{shot['name']}/" + ("input.mp4" if key == "video" else f"{shot['who']}_reference.jpg")
            if shot.get(key) != expected_name:
                raise ValueError(f"Unexpected {key} path for {shot['name']}")
            path = contained_file(job, shot[key])
            if sha256(path) != shot.get(f"{key}_sha256"):
                raise ValueError(f"{key} hash mismatch for {shot['name']}")
            allowed_files.add(shot[key])
        required_crop = crop_metadata(shot, boxes[shot["who"]], image_dimensions(job / shot["reference"]))
        crop = shot.get("reference_crop", {})
        if set(crop) != set(required_crop) | {"sha256"} or any(crop.get(k) != v for k, v in required_crop.items()):
            raise ValueError(f"Crop provenance differs from recorded source and box for {shot['name']}")
        crop_path = contained_file(job, crop["path"])
        if sha256(crop_path) != crop["sha256"]:
            raise ValueError(f"Crop hash mismatch for {shot['name']}")
        if image_dimensions(crop_path) != crop["output_dimensions"]:
            raise ValueError(f"Crop dimensions mismatch for {shot['name']}")
        allowed_files.add(crop["path"])
        probe = probe_video(job / shot["video"])
        if probe["frames"] != shot["model_frames"] or probe != shot.get("clip_probe"):
            raise ValueError(f"Clip count or dimensions mismatch for {shot['name']}")
        if (probe["width"], probe["height"]) != (source["probe"]["width"], source["probe"]["height"]):
            raise ValueError("Prepared clip changed source geometry")
        if shot.get("native_geometry") != native_geometry(probe["width"], probe["height"]):
            raise ValueError("Incorrect native model geometry")
    actual_files = {str(path.relative_to(job)) for path in job.rglob("*") if path.is_file()}
    if actual_files != allowed_files:
        raise ValueError("Unexpected or missing job files")
    return manifest


def prepare_job(output_dir, source=DEFAULT_SOURCE, media_dir=Path.home() / "Downloads",
                shots_csv=DEFAULT_SHOTS, prompt_file=DEFAULT_PROMPT, crop_file=DEFAULT_CROPS,
                reference_mode="original+crop", render_order=RENDER_ORDER):
    output_dir, source, media_dir = Path(output_dir), Path(source), Path(media_dir)
    if reference_mode not in REFERENCE_MODES or list(render_order) not in RENDER_ORDERS:
        raise ValueError("Unsupported reference mode or render order")
    if output_dir.exists():
        raise FileExistsError(f"Refuse to reuse job destination: {output_dir}")
    paths = [source, Path(shots_csv), Path(prompt_file), Path(crop_file)] + [media_dir / f"{who}_reference.jpg" for who in ("him", "her")]
    for path in paths:
        if not path.is_file():
            raise FileNotFoundError(path)
    source_probe = probe_video(source)
    if source_probe["frames"] < 76:
        raise ValueError("Source must contain at least 76 frames")
    shots = read_shots(shots_csv)
    boxes = read_crop_boxes(crop_file)
    original_prompt = Path(prompt_file).read_text()
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f".{output_dir.name}.prepare-", dir=output_dir.parent))
    try:
        (staging / "inputs").mkdir()
        shutil.copyfile(shots_csv, staging / "inputs/shots_full.csv")
        shutil.copyfile(prompt_file, staging / "inputs/recovered_prompt.txt")
        shutil.copyfile(crop_file, staging / "inputs/reference_crops.json")
        for shot in shots:
            folder = staging / shot["name"]
            folder.mkdir()
            shot["video"] = f"{shot['name']}/input.mp4"
            shot["reference"] = f"{shot['name']}/{shot['who']}_reference.jpg"
            shutil.copyfile(media_dir / f"{shot['who']}_reference.jpg", staging / shot["reference"])
            filters = (f"trim=start_frame={shot['first_frame']}:end_frame={shot['last_frame'] + 1},"
                       f"setpts=N/(24*TB),tpad=stop_mode=clone:stop={shot['tail_padding']}")
            command(["ffmpeg", "-v", "error", "-nostdin", "-i", source, "-vf", filters,
                     "-frames:v", str(shot["model_frames"]), "-an", "-c:v", "libx264", "-preset", "medium",
                     "-qp", "0", "-r", "24", "-fps_mode", "cfr", staging / shot["video"]])
            shot["prompt"] = make_prompt(original_prompt, shot["who"], reference_mode)
            shot["video_sha256"] = sha256(staging / shot["video"])
            shot["reference_sha256"] = sha256(staging / shot["reference"])
            crop = crop_metadata(shot, boxes[shot["who"]], image_dimensions(staging / shot["reference"]))
            left, top, right, bottom = crop["box_xyxy"]
            command(["ffmpeg", "-v", "error", "-nostdin", "-noautorotate", "-i", staging / shot["reference"],
                     "-vf", f"format=rgb24,crop={right-left}:{bottom-top}:{left}:{top}:exact=1",
                     "-frames:v", "1", "-pix_fmt", "rgb24", staging / crop["path"]])
            crop["sha256"] = sha256(staging / crop["path"])
            shot["reference_crop"] = crop
            shot["clip_probe"] = probe_video(staging / shot["video"])
            shot["native_geometry"] = native_geometry(source_probe["width"], source_probe["height"])
        manifest = {"schema_version": 2, "fps": 24, "settings": dict(SETTINGS), "negative_prompt": NEGATIVE_PROMPT,
                    "pins": load_pins(), "shots": shots, "render_order": list(render_order),
                    "reference_mode": reference_mode,
                    "inputs": {"source": {"name": source.name, "sha256": sha256(source), "probe": source_probe},
                               "shots_csv": {"path": "inputs/shots_full.csv", "sha256": sha256(Path(shots_csv))},
                               "recovered_prompt": {"path": "inputs/recovered_prompt.txt", "sha256": sha256(Path(prompt_file))},
                               "reference_crops": {"path": "inputs/reference_crops.json", "sha256": sha256(Path(crop_file))}}}
        (staging / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        validate_job(staging)
        if output_dir.exists():
            raise FileExistsError(output_dir)
        os.rename(staging, output_dir)
        return manifest
    except BaseException:
        shutil.rmtree(staging)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True, type=Path, help="Fresh portable job directory")
    parser.add_argument("--source", type=Path, default=DEFAULT_SOURCE)
    parser.add_argument("--media-dir", type=Path, default=Path.home() / "Downloads")
    parser.add_argument("--shots-csv", type=Path, default=DEFAULT_SHOTS)
    parser.add_argument("--prompt-file", type=Path, default=DEFAULT_PROMPT)
    parser.add_argument("--crop-file", type=Path, default=DEFAULT_CROPS,
                        help="Integer source-pixel crop boxes, exclusive right/bottom; no image resizing")
    parser.add_argument("--reference-mode", choices=REFERENCE_MODES, default="original+crop",
                        help="original+crop sends the photo then its face crop; crop sends only the face crop")
    parser.add_argument("--only", choices=RENDER_ORDER, help="Render just this shot")
    args = parser.parse_args()
    try:
        manifest = prepare_job(args.output_dir, args.source, args.media_dir, args.shots_csv, args.prompt_file, args.crop_file,
                               args.reference_mode, [args.only] if args.only else RENDER_ORDER)
    except (ValueError, OSError, RuntimeError, KeyError) as exc:
        parser.exit(1, f"Preparation failed: {exc}\n")
    print(json.dumps({"job": str(args.output_dir.resolve()), "render_order": manifest["render_order"],
                      "reference_mode": manifest["reference_mode"]}, indent=2))


if __name__ == "__main__":
    main()

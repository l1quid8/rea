#!/usr/bin/env python3
"""Run the frozen job; publish completed shots and retain incomplete raw exports."""
import argparse
import gc
import importlib.metadata
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time

from prepare import command, load_pins, probe_video, sha256, validate_job


def validate_parameter_shapes(parameters, state, buffer_names):
    missing = sorted(set(parameters) - set(state))
    unexpected = sorted(set(state) - set(parameters) - set(buffer_names))
    mismatched = [name for name, param in parameters.items()
                  if name in state and tuple(param.shape) != tuple(getattr(state[name], "shape", ()))]
    if missing or unexpected or mismatched:
        raise ValueError(f"Checkpoint parameter validation failed: missing={missing[:20]}, "
                         f"unexpected={unexpected[:20]}, wrong_shape={mismatched[:20]}")


def pipeline_kwargs(job, manifest, shot, references):
    settings = manifest["settings"]
    return {"prompts": [shot["prompt"]], "negative_prompt": manifest["negative_prompt"],
            "ref_images": [references], "cond_video_path": str(job / shot["video"]),
            "height": settings["height"], "width": settings["width"],
            "num_frames": shot["model_frames"], "fps": 24,
            "num_inference_steps": settings["num_inference_steps"],
            "guidance_scale": settings["guidance_scale"],
            "image_guidance_scale": settings["image_guidance_scale"],
            "seed": settings["seed"], "timestep_shift": settings["timestep_shift"],
            "task": "i+v2v_edit"}


def reference_paths(manifest, shot):
    """Original first for outfit/build, then its same-photo crop for the face; crop mode sends only the crop."""
    crop = shot["reference_crop"]["path"]
    if manifest.get("reference_mode", "original+crop") == "crop":
        return [crop]
    return [shot["reference"], crop]


def export_frames(frames, destination):
    import numpy as np
    count, height, width, channels = frames.shape
    if channels != 3 or not np.isfinite(frames).all() or frames.min() < 0 or frames.max() > 1:
        raise ValueError("Pipeline must return finite RGB frames in [0,1]")
    args = ["ffmpeg", "-v", "error", "-nostdin", "-f", "rawvideo", "-pix_fmt", "rgb24",
            "-s:v", f"{width}x{height}", "-r", "24", "-i", "pipe:0", "-an", "-c:v", "libx264",
            "-preset", "medium", "-qp", "0", "-pix_fmt", "yuv420p", "-frames:v", str(count), str(destination)]
    with tempfile.TemporaryFile() as errors:
        process = subprocess.Popen(args, stdin=subprocess.PIPE, stderr=errors)
        try:
            for frame in frames:
                process.stdin.write((np.clip(frame, 0, 1) * 255).round().astype(np.uint8).tobytes())
            process.stdin.close()
            code = process.wait()
        except BaseException:
            process.stdin.close()
            process.kill()
            process.wait()
            raise
        if code:
            errors.seek(0)
            raise RuntimeError(f"FFmpeg export failed: {errors.read().decode(errors='replace')[-6000:]}")


def export_preview(raw, destination, frame_count):
    """Trim decoded raw frames without scaling, interpolation, or a frame-rate conversion."""
    # Options must exist in Ubuntu 22.04's ffmpeg 4.4 (no -fps_mode). setpts already makes the
    # timestamps exact 24 fps, and probe_video checks the frame count afterwards.
    command(["ffmpeg", "-v", "error", "-nostdin", "-i", raw, "-vf",
             f"trim=end_frame={frame_count},setpts=N/(24*TB)", "-frames:v", str(frame_count),
             "-an", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-profile:v", "high",
             "-pix_fmt", "yuv420p", "-r", "24", "-movflags", "+faststart", destination])


def smoke_export(height=464, width=832, model_frames=9, source_frames=7):
    """Run the exact post-render export path on synthetic frames, on the real machine, before any download."""
    import numpy as np
    frames = np.random.default_rng(0).random((model_frames, height, width, 3), dtype=np.float32)
    with tempfile.TemporaryDirectory() as scratch:
        raw, preview = Path(scratch) / "raw.mp4", Path(scratch) / "video.mp4"
        export_frames(frames, raw)
        export_preview(raw, preview, source_frames)
        for path, count in ((raw, model_frames), (preview, source_frames)):
            probe = probe_video(path)
            if (probe["frames"], probe["width"], probe["height"]) != (count, width, height):
                raise ValueError(f"Smoke export produced {probe}, expected {count} frames at {width}x{height}")


def render_shot(pipeline, job, manifest, shot, references, runtime_metadata=None):
    final = job / "out" / shot["name"]
    staging = final.parent / (".incomplete-" + shot["name"])
    for path in (final, staging):
        if path.exists() or path.is_symlink():
            raise FileExistsError(f"Refuse completed/stale shot reuse: {path}")
    started = time.monotonic()
    result = pipeline(**pipeline_kwargs(job, manifest, shot, references))
    frames = result.frames[0]
    expected = (shot["model_frames"], shot["native_geometry"]["height"], shot["native_geometry"]["width"], 3)
    if tuple(frames.shape) != expected:
        raise ValueError(f"Unexpected pipeline output {tuple(frames.shape)}, expected {expected}; refusing resize/retime")
    final.parent.mkdir(exist_ok=True)
    staging.mkdir()
    raw = staging / "raw.mp4"
    try:
        export_frames(frames, raw)
        export_preview(raw, staging / "video.mp4", shot["source_frames"])
        raw_probe, final_probe = probe_video(raw), probe_video(staging / "video.mp4")
        for probe, count in ((raw_probe, shot["model_frames"]), (final_probe, shot["source_frames"])):
            if (probe["frames"], probe["width"], probe["height"]) != (count, expected[2], expected[1]):
                raise ValueError("Export was truncated or changed native geometry")
        metadata = {"schema_version": 1, "shot": shot, "fps": 24,
                    "reference_mode": manifest.get("reference_mode", "original+crop"),
                    "pins": manifest["pins"], "settings": manifest["settings"],
                    "manifest_sha256": sha256(job / "manifest.json"),
                    "runtime": runtime_metadata or {}, "elapsed_seconds": time.monotonic() - started,
                    "raw": {**raw_probe, "sha256": sha256(raw)},
                    "video": {**final_probe, "sha256": sha256(staging / "video.mp4")},
                    "postprocessing": "raw lossless H.264 YUV420 (QP0); trimmed preview H.264 High/YUV420 (CRF14); no resize, face pass, restoration, or upscaling"}
        (staging / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
        if final.exists():
            raise FileExistsError(final)
        os.rename(staging, final)
    except BaseException:
        # The controller can find this fixed path even after an interrupted export.
        # A nonempty raw file may still be truncated; recover it as incomplete.
        if raw.is_file() and raw.stat().st_size:
            print(f"Incomplete export; retaining raw render at {raw}", file=sys.stderr, flush=True)
        else:
            shutil.rmtree(staging)
        raise
    print(f"Completed {shot['name']}: {final}", flush=True)


def check_upstream(upstream):
    revision = command(["git", "-C", upstream, "rev-parse", "HEAD"]).strip()
    if revision != load_pins()["upstream"]["revision"]:
        raise ValueError("Upstream checkout revision differs from pins.json")
    if command(["git", "-C", upstream, "status", "--porcelain", "--untracked-files=no"]).strip():
        raise ValueError("Upstream tracked files have local changes")


def runtime_gate(models_root, before_download=False):
    """Feasibility checks only; these thresholds do not prove that inference fits."""
    if sys.version_info[:3] != (3, 11, 14):
        raise ValueError("Renderer requires pinned Python 3.11.14")
    import torch
    import torchvision
    import diffusers
    import transformers
    import decord
    import cv2
    import numpy
    import yaml
    from PIL import Image
    for package, version in (("torch", "2.4.1+cu121"), ("torchvision", "0.19.1+cu121"),
                             ("diffusers", "0.34.0"), ("transformers", "4.51.3")):
        if importlib.metadata.version(package) != version:
            raise ValueError(f"Unexpected {package} version: {importlib.metadata.version(package)}")
    gpu_lines = command(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader,nounits"]).splitlines()
    if len(gpu_lines) != 1 or "A100" not in gpu_lines[0] or torch.cuda.device_count() != 1:
        raise ValueError("Requires exactly one A100 GPU; no hardware fallbacks")
    gpu = torch.cuda.get_device_properties(0)
    if "A100" not in gpu.name or gpu.total_memory < 79 * 1024**3:
        raise ValueError("Requires an A100 with at least 79 GiB usable device memory")
    memory = {}
    for line in Path("/proc/meminfo").read_text().splitlines():
        key, value = line.split(":", 1)
        memory[key] = int(value.strip().split()[0]) * 1024
    models_root.mkdir(parents=True, exist_ok=True)
    free = shutil.disk_usage(models_root).free
    report = {"python": sys.version, "torch": torch.__version__, "cuda": torch.version.cuda,
              "cpu_count": os.cpu_count(), "memory_total_gib": memory["MemTotal"] / 1024**3,
              "memory_available_gib": memory["MemAvailable"] / 1024**3,
              "disk_free_gib": free / 1024**3, "gpu": gpu.name, "gpu_memory_gib": gpu.total_memory / 1024**3,
              "gates": {"memory_total_gib": 58, "memory_available_gib": 48,
                        "disk_free_gib": 110 if before_download else 20},
              "memory_strategy": "BF16 resident models; mmap checkpoint parameter copies; no CPU offload",
              "fit_validated": False}
    print(json.dumps({"runtime_probe": report}, indent=2), flush=True)
    if (os.cpu_count() or 0) < 8 or memory["MemTotal"] < 58 * 1024**3 or memory["MemAvailable"] < 48 * 1024**3:
        raise ValueError("Host below CPU/RAM feasibility gates")
    if free < (110 if before_download else 20) * 1024**3:
        raise ValueError("Insufficient free disk for selected model files and outputs")
    # Import and tiny CUDA operation before any weight download or model construction.
    value = torch.ones((16, 16), device="cuda", dtype=torch.bfloat16)
    if not torch.isfinite(value @ value).all().item():
        raise ValueError("CUDA BF16 operation failed")
    torch.cuda.synchronize()
    del value
    torch.cuda.empty_cache()
    return report


def load_pipeline(upstream, models_root):
    import torch
    import yaml
    from diffusers.models.autoencoders.autoencoder_kl_hunyuan_video import AutoencoderKLHunyuanVideo
    from diffusers.schedulers import FlowMatchEulerDiscreteScheduler
    from mllm_encoder import MLLMInContext, MLLMInContextConfig
    from pipeline_univideo import UniVideoPipeline, UniVideoPipelineConfig
    from transformer_univideo_hunyuan_video import HunyuanVideoTransformer3DModel, TwoLayerMLP
    from download_models import validate_models
    pins = load_pins()
    validate_models(models_root)
    config = yaml.safe_load((upstream / "configs/univideo_qwen2p5vl7b_hidden_hunyuanvideo.yaml").read_text())
    qwen = models_root / pins["models"]["qwen"]["local_dir"]
    hunyuan = models_root / pins["models"]["hunyuan"]["local_dir"]
    checkpoint = models_root / pins["models"]["univideo"]["local_dir"] / "univideo_qwen2p5vl7b_hidden_hunyuanvideo/model.ckpt"
    config["mllm_config"]["mllm_id"] = str(qwen)
    config["pipeline_config"]["hunyuan_model_id"] = str(hunyuan)
    mllm = MLLMInContext(MLLMInContextConfig(**config["mllm_config"]))
    mllm.requires_grad_(False).eval()
    vae = AutoencoderKLHunyuanVideo.from_pretrained(str(hunyuan), subfolder="vae", local_files_only=True,
                                                  torch_dtype=torch.bfloat16, low_cpu_mem_usage=False, device_map=None)
    transformer = HunyuanVideoTransformer3DModel.from_pretrained(
        str(hunyuan), subfolder="transformer", local_files_only=True, torch_dtype=torch.bfloat16,
        low_cpu_mem_usage=False, device_map=None, text_embed_dim=3584)
    transformer.qwen_project_in = TwoLayerMLP(3584, 3584 * 4, 4096).to(dtype=torch.bfloat16)
    state = torch.load(checkpoint, map_location="cpu", weights_only=True, mmap=True)
    state = {key.removeprefix("transformer."): value for key, value in state.items()}
    parameters = dict(transformer.named_parameters())
    buffers = set(dict(transformer.named_buffers()))
    validate_parameter_shapes(parameters, state, buffers)
    with torch.no_grad():
        for name, param in parameters.items():
            param.copy_(state[name])
    checkpoint_report = {"validated_parameters": len(parameters), "ignored_buffer_keys": sorted(set(state) & buffers),
                         "checkpoint_sha256": pins["models"]["univideo"]["checkpoint_sha256"]}
    del state, parameters
    gc.collect()
    vae.requires_grad_(False).eval()
    transformer.requires_grad_(False).eval()
    scheduler = FlowMatchEulerDiscreteScheduler.from_pretrained(str(hunyuan), subfolder="scheduler", local_files_only=True)
    pipeline = UniVideoPipeline(transformer=transformer, vae=vae, scheduler=scheduler, mllm_encoder=mllm,
                                univideo_config=UniVideoPipelineConfig(**config["pipeline_config"]))
    pipeline.to(device="cuda", dtype=torch.bfloat16)
    return pipeline, checkpoint_report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--job", type=Path, required=True)
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--models-root", type=Path, required=True)
    parser.add_argument("--check-runtime", action="store_true", help="Import/CUDA/resource gate only; no model construction")
    args = parser.parse_args()
    job, upstream, models_root = args.job.resolve(), args.upstream.resolve(), args.models_root.resolve()
    # This gate intentionally precedes all GPU-dependent imports and any model load.
    manifest = validate_job(job)
    check_upstream(upstream)
    sys.path.insert(0, str(upstream))
    runtime = runtime_gate(models_root, before_download=args.check_runtime)
    import mllm_encoder
    import pipeline_univideo
    import transformer_univideo_hunyuan_video
    if args.check_runtime:
        smoke_export()
        print("Imports, tiny CUDA operation, export smoke test and resource gates passed; inference remains unvalidated.", flush=True)
        return
    # All from_pretrained calls are local. Refuse network fallback while rendering.
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["TRANSFORMERS_OFFLINE"] = "1"
    lock = job / ".render-lock"
    descriptor = os.open(lock, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.close(descriptor)
    try:
        pipeline, checkpoint_report = load_pipeline(upstream, models_root)
        import numpy as np
        import torch
        from PIL import Image
        from utils import pad_image_pil_to_square
        runtime["checkpoint"] = checkpoint_report
        shots = {shot["name"]: shot for shot in manifest["shots"]}
        for name in manifest["render_order"]:
            shot = shots[name]
            seed = manifest["settings"]["seed"]
            random.seed(seed)
            np.random.seed(seed)
            torch.manual_seed(seed)
            torch.cuda.manual_seed_all(seed)
            # Each reference is padded independently using stock UniVideo preprocessing.
            references = []
            for relative in reference_paths(manifest, shot):
                with Image.open(job / relative) as image:
                    references.append(pad_image_pil_to_square(image.convert("RGB")))
            render_shot(pipeline, job, manifest, shot, references, runtime)
    finally:
        lock.unlink()


if __name__ == "__main__":
    main()

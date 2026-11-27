#!/usr/bin/env python3
"""Download only the three immutable model selections and verify every file."""
import argparse
import fnmatch
import hashlib
import json
import os
from pathlib import Path

from prepare import contained_file, load_pins, sha256


def selected_files(siblings, pin):
    return [item for item in siblings if any(fnmatch.fnmatchcase(item.rfilename, pattern)
                                             for pattern in pin["allow_patterns"])]


def verify_file(path, size, expected_sha256=None, blob_id=None):
    if path.stat().st_size != size:
        raise ValueError(f"Downloaded size mismatch: {path}")
    digest = sha256(path)
    if expected_sha256:
        if digest != expected_sha256:
            raise ValueError(f"Downloaded hash mismatch: {path}")
    elif blob_id:
        git_digest = hashlib.sha1(f"blob {size}\0".encode())
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(8 * 1024 * 1024), b""):
                git_digest.update(chunk)
        if git_digest.hexdigest() != blob_id:
            raise ValueError(f"Downloaded Git blob hash mismatch: {path}")
    else:
        raise ValueError(f"No upstream integrity hash for {path}")
    return digest


def validate_models(root):
    root = Path(root).resolve()
    data = json.loads((root / "manifest.json").read_text())
    pins = load_pins()
    if data.get("pins") != pins or set(data.get("models", {})) != set(pins["models"]):
        raise ValueError("Downloaded model manifest revisions differ from pins.json")
    for key, pin in pins["models"].items():
        model = data["models"][key]
        if model.get("revision") != pin["revision"] or model.get("repo_id") != pin["repo_id"]:
            raise ValueError(f"Wrong model identity: {key}")
        records = model.get("files", [])
        if not records:
            raise ValueError(f"Missing downloaded files for {key}")
        expected = set()
        for record in records:
            relative = record["path"]
            if not any(fnmatch.fnmatchcase(relative, pattern) for pattern in pin["allow_patterns"]):
                raise ValueError(f"Unselected component in model manifest: {relative}")
            path = contained_file(root, f"{pin['local_dir']}/{relative}")
            verify_file(path, record["size"], record["sha256"])
            expected.add(relative)
            if key == "univideo" and record["sha256"] != pin["checkpoint_sha256"]:
                raise ValueError("Hidden checkpoint hash differs from reviewed checksum")
        folder = root / pin["local_dir"]
        actual = {str(path.relative_to(folder)) for path in folder.rglob("*")
                  if path.is_file() and ".cache" not in path.relative_to(folder).parts}
        if actual != expected or any(path.is_symlink() for path in folder.rglob("*")):
            raise ValueError(f"Unexpected files/symlinks in model directory: {folder}")
    return data


def download(root):
    from huggingface_hub import HfApi, snapshot_download
    root = Path(root).resolve()
    root.mkdir(parents=True, exist_ok=True)
    pins = load_pins()
    existing = root / "manifest.json"
    if existing.exists():
        validate_models(root)
        print("Existing immutable model files validated; no downloads.", flush=True)
        return
    api = HfApi()
    plan = {}
    total = 0
    for key, pin in pins["models"].items():
        info = api.model_info(pin["repo_id"], revision=pin["revision"], files_metadata=True)
        if info.sha != pin["revision"]:
            raise ValueError(f"Hugging Face returned a different revision for {key}")
        files = selected_files(info.siblings, pin)
        if not files or any(item.size is None or item.size <= 0 for item in files):
            raise ValueError(f"Missing selected file sizes for {key}")
        if key == "univideo" and len(files) != 1:
            raise ValueError("Only the hidden model.ckpt may be downloaded")
        plan[key] = files
        total += sum(item.size for item in files)
    print(json.dumps({"selected_download_bytes": total, "selected_download_gb": total / 1e9,
                      "components": {key: [item.rfilename for item in items] for key, items in plan.items()}}, indent=2), flush=True)
    # Refuse a changed upstream selection rather than quietly downloading an expanded repository.
    if not 68_000_000_000 <= total <= 71_000_000_000:
        raise ValueError("Selected download size differs from reviewed approximately 69 GB selection")
    models = {}
    for key, pin in pins["models"].items():
        folder = root / pin["local_dir"]
        snapshot_download(repo_id=pin["repo_id"], revision=pin["revision"],
                          allow_patterns=pin["allow_patterns"], local_dir=folder)
        records = []
        for item in plan[key]:
            path = contained_file(root, f"{pin['local_dir']}/{item.rfilename}")
            lfs_hash = getattr(item.lfs, "sha256", None) if item.lfs else None
            digest = verify_file(path, item.size, lfs_hash, item.blob_id)
            if key == "univideo" and digest != pin["checkpoint_sha256"]:
                raise ValueError("Hidden checkpoint differs from reviewed SHA256")
            records.append({"path": item.rfilename, "size": item.size, "sha256": digest})
        models[key] = {"repo_id": pin["repo_id"], "revision": pin["revision"], "files": records}
    data = {"schema_version": 1, "pins": pins, "models": models, "selected_download_bytes": total}
    temporary = root / ".manifest.json.tmp"
    temporary.write_text(json.dumps(data, indent=2) + "\n")
    os.replace(temporary, existing)
    validate_models(root)
    print("All selected model files passed immutable-revision and hash checks.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--models-root", type=Path, required=True)
    parser.add_argument("--validate-only", action="store_true")
    args = parser.parse_args()
    if args.validate_only:
        validate_models(args.models_root)
    else:
        download(args.models_root)


if __name__ == "__main__":
    main()

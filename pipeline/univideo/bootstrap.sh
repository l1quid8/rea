#!/usr/bin/env bash
# Future remote entrypoint. The controller's overall deadline wraps this entire command.
set -euo pipefail

rea_checkout_upstream() {
  local rea_repository="$1" rea_revision="$2" rea_checkout="$3"
  if [[ ! -d "$rea_checkout" ]]; then
    git clone --filter=blob:none --no-checkout "$rea_repository" "$rea_checkout"
  elif [[ -n "$(git -C "$rea_checkout" status --porcelain --untracked-files=no)" ]]; then
    echo "Refuse modified upstream tracked files" >&2
    return 1
  fi
  # A fresh --no-checkout clone reports all tracked paths deleted until this checkout.
  git -C "$rea_checkout" fetch --depth 1 origin "$rea_revision"
  git -C "$rea_checkout" checkout --detach "$rea_revision"
}

# decord 0.6.0's wheel says cp36-cp36m inside but py3-none in its filename, so pip check calls it
# unsupported on Python 3.11. Allow exactly that line; render.py's runtime gate still imports decord.
rea_pip_check() {
  local rea_output
  if rea_output="$("$1" -m pip check 2>&1)"; then
    echo "$rea_output"
  elif [[ "$rea_output" == "decord 0.6.0 is not supported on this platform" ]]; then
    echo "Allowed known decord wheel-tag mismatch: $rea_output"
  else
    echo "$rea_output" >&2
    return 1
  fi
}

# Sourcing exposes the code-checkout helper for offline local-Git verification only.
if [[ "${BASH_SOURCE[0]}" != "$0" ]]; then
  return 0
fi
if [[ "${1:-}" == "--help" || "${1:-}" == "-h" ]]; then
  echo "Usage: bash bootstrap.sh JOB"
  echo 'Runs the frozen job in $HOME/rea-univideo/{venv,upstream,models} on one A100 80GB.'
  exit 0
fi
if [[ "$#" != 1 ]]; then
  echo "Usage: bash bootstrap.sh JOB" >&2
  exit 2
fi
REA_HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
REA_JOB="$1"
if [[ "$(uname -s)" != Linux || "$(uname -m)" != x86_64 ]]; then
  echo "Requires Linux x86_64; no platform fallback." >&2
  exit 1
fi
# Thunder's base template ships without ffmpeg; install it the way the Wan runner does.
if ! command -v ffmpeg >/dev/null || ! command -v ffprobe >/dev/null; then
  REA_PRIVILEGE=()
  [[ "$(id -u)" -eq 0 ]] || REA_PRIVILEGE=(sudo -n)
  "${REA_PRIVILEGE[@]}" apt-get update -qq
  "${REA_PRIVILEGE[@]}" apt-get install -y -qq ffmpeg >/dev/null
fi
for REA_COMMAND in python3 git ffmpeg ffprobe nvidia-smi; do
  command -v "$REA_COMMAND" >/dev/null || { echo "Missing $REA_COMMAND" >&2; exit 1; }
done
# Validate input identity, hashes and unused output before modifying the isolated environment.
python3 "$REA_HERE/prepare.py" --help >/dev/null
python3 - "$REA_HERE" "$REA_JOB" <<'PY'
from pathlib import Path
import sys
sys.path.insert(0, sys.argv[1])
from prepare import validate_job
validate_job(Path(sys.argv[2]))
PY
REA_ROOT="$HOME/rea-univideo"
mkdir -p "$REA_ROOT"
export PIP_NO_CACHE_DIR=1
export HF_HUB_DISABLE_XET=1
if command -v python3.11 >/dev/null && python3.11 -c 'import sys; assert sys.version_info[:3] == (3,11,14)'; then
  REA_PYTHON="$(command -v python3.11)"
else
  # uv is installed only into a dedicated tool venv, never the system Python.
  python3 -m venv "$REA_ROOT/uv-bootstrap"
  "$REA_ROOT/uv-bootstrap/bin/python" -m pip install --no-input 'uv==0.9.7'
  export UV_CACHE_DIR="$REA_ROOT/uv-cache"
  export UV_PYTHON_INSTALL_DIR="$REA_ROOT/python"
  "$REA_ROOT/uv-bootstrap/bin/uv" python install 3.11.14
  REA_PYTHON="$("$REA_ROOT/uv-bootstrap/bin/uv" python find 3.11.14)"
fi
if [[ ! -d "$REA_ROOT/venv" ]]; then
  "$REA_PYTHON" -m venv "$REA_ROOT/venv"
fi
REA_PY="$REA_ROOT/venv/bin/python"
"$REA_PY" -c 'import sys; assert sys.version_info[:3] == (3,11,14), sys.version'
"$REA_PY" -m pip install --no-input 'pip==25.2'
"$REA_PY" -m pip install --no-input 'torch==2.4.1' 'torchvision==0.19.1' --index-url https://download.pytorch.org/whl/cu121
"$REA_PY" -m pip install --no-input -r "$REA_HERE/requirements.txt"
rea_pip_check "$REA_PY"
"$REA_PY" -m pip freeze > "$REA_ROOT/environment-freeze.txt"
cat "$REA_ROOT/environment-freeze.txt"
REA_REVISION="$("$REA_PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["upstream"]["revision"])' "$REA_HERE/pins.json")"
REA_REPOSITORY="$("$REA_PY" -c 'import json,sys; print(json.load(open(sys.argv[1]))["upstream"]["url"])' "$REA_HERE/pins.json")"
rea_checkout_upstream "$REA_REPOSITORY" "$REA_REVISION" "$REA_ROOT/upstream"
export PYTHONUNBUFFERED=1
export TOKENIZERS_PARALLELISM=false
export HF_HOME="$REA_ROOT/hf-cache"
"$REA_PY" "$REA_HERE/render.py" --job "$REA_JOB" --upstream "$REA_ROOT/upstream" --models-root "$REA_ROOT/models" --check-runtime
"$REA_PY" "$REA_HERE/download_models.py" --models-root "$REA_ROOT/models"
"$REA_PY" "$REA_HERE/render.py" --job "$REA_JOB" --upstream "$REA_ROOT/upstream" --models-root "$REA_ROOT/models"

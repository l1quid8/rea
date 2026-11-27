#!/usr/bin/env bash
# Local entrypoint; --help/default never creates an instance.
set -euo pipefail
HERE=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
# A billable run keeps the Mac awake; sleeping would stall polling while the instance bills.
if [[ " $* " == *" --run "* ]] && command -v caffeinate >/dev/null; then
  exec caffeinate -is python3 "$HERE/thunder_session.py" "$@"
fi
exec python3 "$HERE/thunder_session.py" "$@"

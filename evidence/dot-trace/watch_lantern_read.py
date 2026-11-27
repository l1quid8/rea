"""Bounded passive diagnostic capture; candidates are not verified tool calls."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import re
import subprocess
import time

ROOT = Path('/Users/tylercaldwell/Library/Logs/com.openai.codex')
utc = lambda: datetime.now(timezone.utc).isoformat()
started = time.time()
OUT = Path(__file__).parent / ('lantern-read-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
OUT.mkdir(mode=0o700)
os.umask(0o077)
MATCH = re.compile(r'Lantern|cobalt-731|870981|memor(?:y|ies)|persistent|bio(?:\.update)?\b|tool[_. /-]?(?:call|result|execution)|(?:read|write)[_. /-]?(?:file|note)|orbit.messaging|Orbit messaging|host.network|thread/(?:startAeon|resume)', re.I)

def redact(s):
    s = re.sub(r'(?i)\b(Bearer|Basic)\s+[A-Za-z0-9._~+/=-]+', r'\1 [REDACTED]', s)
    s = re.sub(r'(?i)(["\']?(?:authorization|proxy-authorization|cookie|set-cookie|access[_-]?token|refresh[_-]?token|id[_-]?token|api[_-]?key|secret|password)["\']?\s*[:=]\s*)(?:"[^"\n]*"|\'[^\'\n]*\'|[^\s,;}]+)', r'\1[REDACTED]', s)
    s = re.sub(r'\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b', '[REDACTED_JWT]', s)
    s = re.sub(r'\bsk-[A-Za-z0-9_-]{16,}\b', '[REDACTED_KEY]', s)
    s = re.sub(r'(https?://[^\s?"\']+)\?[^\s"\']+', r'\1?[REDACTED_QUERY]', s)
    return s

def processes():
    p = subprocess.run(['ps', '-axo', 'pid,ppid,comm'], capture_output=True, text=True)
    rows = [x.strip() for x in p.stdout.splitlines() if '/Applications/ChatGPT.app/' in x]
    return {'main_or_renderer': [x for x in rows if '/Contents/MacOS/' in x], 'bundled_helpers': [x for x in rows if '/Contents/MacOS/' not in x]}

offsets = {str(p): p.stat().st_size for p in ROOT.rglob('*.log')}
counts = {'new_lines': 0, 'candidate_lines': 0}
base = {'started_utc': utc(), 'ends_utc': datetime.fromtimestamp(started + 900, timezone.utc).isoformat(), 'pid': os.getpid(), 'duration_seconds': 900, 'source': str(ROOT), 'initial_offsets': offsets.copy(), 'redaction': 'credential patterns and URL queries removed before persistence', 'scope': 'passive desktop logs and process names; no wire or debugger capture', 'initial_processes': processes()}
(OUT / 'baseline.json').write_text(json.dumps(base, indent=2))
(OUT / 'watcher.pid').write_text(str(os.getpid()))
print(json.dumps({'capture': str(OUT), 'pid': os.getpid(), 'ends_utc': base['ends_utc']}), flush=True)
last_status = 0
with (OUT / 'candidates.jsonl').open('w') as candidates:
    while time.time() < started + 900:
        for p in ROOT.rglob('*.log'):
            try:
                key = str(p)
                size = p.stat().st_size
                offset = offsets.get(key, 0)
                if size < offset:
                    offset = 0
                if size == offset:
                    continue
                with p.open('rb') as src:
                    src.seek(offset)
                    data = src.read(8 * 1024 * 1024)
                end = data.rfind(b'\n')
                if end < 0:
                    continue
                data = data[:end + 1]
                for raw in data.splitlines(keepends=True):
                    line = raw.decode(errors='replace').rstrip('\r\n')
                    counts['new_lines'] += 1
                    if MATCH.search(line):
                        counts['candidate_lines'] += 1
                        event = {'captured_utc': utc(), 'source': key, 'byte_offset': offset, 'source_line_sha256': hashlib.sha256(raw).hexdigest(), 'redacted_log': redact(line), 'evidence_status': 'candidate diagnostic line; not automatically a memory operation'}
                        candidates.write(json.dumps(event) + '\n')
                        candidates.flush()
                    offset += len(raw)
                offsets[key] = offset
            except (FileNotFoundError, PermissionError) as e:
                (OUT / 'errors.jsonl').open('a').write(json.dumps({'utc': utc(), 'error': str(e)}) + '\n')
        if time.time() - last_status >= 10:
            state = {'updated_utc': utc(), 'state': 'watching', **counts, 'processes': processes(), 'tool_name': 'not_captured', 'arguments': 'not_captured', 'result': 'not_captured'}
            (OUT / 'status.json').write_text(json.dumps(state, indent=2))
            last_status = time.time()
        time.sleep(1)
state.update(updated_utc=utc(), state='finished', **counts)
(OUT / 'status.json').write_text(json.dumps(state, indent=2))

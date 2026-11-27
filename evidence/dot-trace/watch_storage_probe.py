from pathlib import Path
from datetime import datetime, timezone
import json, time, os, re
root=Path('/Users/tylercaldwell/Library/Logs/com.openai.codex')
now=lambda:datetime.now(timezone.utc).isoformat()
start=datetime.now(timezone.utc)
out=Path(__file__).parent/('storage-probe-'+start.strftime('%Y%m%dT%H%M%SZ'))
out.mkdir()
(out/'watcher.pid').write_text(str(os.getpid()))
offsets={str(p):p.stat().st_size for p in root.rglob('*.log')}
(out/'baseline.json').write_text(json.dumps({'started_utc':now(),'duration_seconds':900,'offsets':offsets},indent=2))
pattern=re.compile(r'Lantern|cobalt-731|870981|memory|memories|persistent|note[_ /-]?(?:id|read|write|store)|bio\.update|bio\b|storage|tool[_ /.-]?(?:call|result|execution)|read[_ /.-]?file|write[_ /.-]?file|orbit.messaging|calpico|Orbit|host.network',re.I)
def emit(f,entry):
 f.write(json.dumps(entry)+'\n');f.flush()
with (out/'lookback.jsonl').open('w') as f:
 for p in root.rglob('*.log'):
  if p.stat().st_mtime < time.time()-600:continue
  for n,line in enumerate(p.read_text(errors='replace').splitlines(),1):
   if line[:10]==start.strftime('%Y-%m-%d') and line[:19]>=datetime.fromtimestamp(start.timestamp()-300,timezone.utc).strftime('%Y-%m-%dT%H:%M:%S') and pattern.search(line):
    emit(f,{'source':str(p),'source_line':n,'raw':line})
with (out/'events.jsonl').open('w') as f, (out/'matches.jsonl').open('w') as m:
 emit(f,{'watcher':'started','utc':now()})
 print(json.dumps({'capture':str(out.resolve()),'pid':os.getpid(),'started_utc':now()}),flush=True)
 while time.time()<start.timestamp()+900:
  for p in root.rglob('*.log'):
   key=str(p); offset=offsets.get(key,0);size=p.stat().st_size
   if size<offset:offset=0
   if size==offset:continue
   with p.open('rb') as src:
    src.seek(offset);data=src.read();last=data.rfind(b'\n')
    if last<0:continue
    data=data[:last+1];offsets[key]=offset+len(data)
   for line in data.decode(errors='replace').splitlines():
    entry={'captured_utc':now(),'source':key,'raw':line}
    emit(f,entry)
    if pattern.search(line):emit(m,entry)
  time.sleep(1)
 emit(f,{'watcher':'finished','utc':now()})

from pathlib import Path
import shutil
root=Path(__file__).parent
for name in ['codex','claude','muse','grok']:
    real=shutil.which(name)
    code='''#!/usr/bin/env python3
import os,sys,subprocess,threading,json,time
from pathlib import Path
root=Path(%r)
name=%r
prefix=root/(name+'-'+str(time.time_ns()))
prefix.with_suffix('.args.json').write_text(json.dumps(sys.argv[1:]))
p=subprocess.Popen([%r,*sys.argv[1:]],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
def pipe(src,dst,suffix,close=False):
    try:
        with open(str(prefix)+suffix,'wb',buffering=0) as log:
            while True:
                data=os.read(src.fileno(),65536)
                if not data: break
                log.write(data)
                dst.write(data); dst.flush()
    except (BrokenPipeError,OSError): pass
    finally:
        if close:
            try: dst.close()
            except OSError: pass
threads=[threading.Thread(target=pipe,args=(sys.stdin.buffer,p.stdin,'.stdin',True),daemon=True),threading.Thread(target=pipe,args=(p.stdout,sys.stdout.buffer,'.stdout')),threading.Thread(target=pipe,args=(p.stderr,sys.stderr.buffer,'.stderr'))]
for t in threads:t.start()
rc=p.wait()
for t in threads[1:]:t.join()
sys.exit(rc)
'''%(str(root),name,real)
    path=root/'bin'/name
    path.write_text(code);path.chmod(0o755)

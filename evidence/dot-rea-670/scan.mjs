import fs from 'node:fs/promises';
import crypto from 'node:crypto';
import {openAsar, walk, readFileFromAsar} from '../../tools/asar-inspect.mjs';
const archive='/Applications/ChatGPT.app/Contents/Resources/app.asar';
const a=await openAsar(archive);
const terms=['persistent_note','persistent-note','persistent notes','persistent_notes','note_id','noteId','memory_search','memory_store','orbit_memory','aeon_memory','memory/status','memoryMode/set','memories.generate_memories','memories.use_memories','persistent-folder','persistent_folder','bio.update','/memories','memory_summary.md','thread/startAeon','readSummary','consolidate','memory/write','memory/read','memory/create','memory/update','notes/create','notes/read','cobalt-731','Lantern'];
const hits=[];let packedEntries=0,packedBytes=0,jsEntries=0;const unpacked=[];
for(const f of walk(a.json)){
 if(f.unpacked){unpacked.push(f.path);continue;}
 packedEntries++;packedBytes+=f.size;if(f.path.endsWith('.js'))jsEntries++;
 const {data}=await readFileFromAsar(a,f.path);let matches=[];
 for(const term of terms){let p=-1,count=0,positions=[];const b=Buffer.from(term);while((p=data.indexOf(b,p+1))>=0){count++;if(positions.length<30)positions.push(p);}if(count)matches.push({term,count,byteOffsets:positions});}
 if(matches.length){hits.push({path:f.path,size:f.size,sha256:crypto.createHash('sha256').update(data).digest('hex'),matches});}
}
await a.fh.close();
await fs.writeFile(new URL('./full-scan.json',import.meta.url),JSON.stringify({archive,packedEntries,packedBytes,jsEntries,unpacked,terms,hits},null,2));
console.log(JSON.stringify({packedEntries,packedBytes,jsEntries,matchingEntries:hits.length,nonLocaleHits:hits.filter(f=>!/^\/webview\/assets\/[a-z]{2}(?:-[A-Za-z0-9]+)?-[a-f0-9]+\.js$/.test(f.path)).map(f=>({path:f.path,matches:f.matches.map(x=>[x.term,x.count])}))},null,2));

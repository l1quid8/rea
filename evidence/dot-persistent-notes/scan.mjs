import {openAsar,walk,readFileFromAsar} from '../../tools/asar-inspect.mjs';
import fs from 'node:fs/promises';
import crypto from 'node:crypto';
const archive='/Applications/ChatGPT.app/Contents/Resources/app.asar';
const a=await openAsar(archive);
const terms=[/persistent[\s_-]?(?:note|memor|folder|storage|file)/ig,/(?:note|memor)[\s_-]?(?:store|write|read|retriev|search|save)/ig,/(?:write|read|retriev|search|save)[\s_-]?(?:note|memor)/ig,/\/memories(?:\/|`|\")/g,/memory_summary\.md|MEMORY\.md|notes\.md|\/notes\//g,/aeon.{0,50}memor|orbit.{0,50}memor|memor.{0,50}aeon|memor.{0,50}orbit/ig,/persistent notes|saved notes|personal notes/ig];
let entries=0,packed=0,bytes=0,textFiles=0;const hits=[];const paths=[];const skipped=[];
for(const f of walk(a.json)){entries++;if(f.unpacked){skipped.push(f.path);continue;}packed++;bytes+=f.size;if(!/\.(?:js|json|html|md|txt|yaml|yml|ts|map)$/.test(f.path))continue;textFiles++;const r=await readFileFromAsar(a,f.path);const s=r.data.toString('utf8');let matches=[];
for(let pi=0;pi<terms.length;pi++){const re=terms[pi];re.lastIndex=0;for(const m of s.matchAll(re)){matches.push({pattern:pi,match:m[0],charOffset:m.index,byteOffset:Buffer.byteLength(s.slice(0,m.index)),context:s.slice(Math.max(0,m.index-260),m.index+Math.max(m[0].length,1)+550)});}}
if(matches.length){const sha=crypto.createHash('sha256').update(r.data).digest('hex');hits.push({path:f.path,size:f.size,sha256:sha,matches});const out='source'+f.path;await fs.mkdir(out.slice(0,out.lastIndexOf('/')),{recursive:true});await fs.writeFile(out,r.data);paths.push(f.path);}}
await a.fh.close();
const hash=crypto.createHash('sha256');const stream=(await import('node:fs')).createReadStream(archive);for await(const chunk of stream)hash.update(chunk);
await fs.writeFile('scan.json',JSON.stringify({archive,archiveSHA256:hash.digest('hex'),at:new Date().toISOString(),entries,packed,bytes,textFiles,skipped,patterns:terms.map(String),hits},null,2));
console.log(JSON.stringify({entries,packed,bytes,textFiles,hitFiles:hits.length,matches:hits.reduce((n,h)=>n+h.matches.length,0),paths},null,2));

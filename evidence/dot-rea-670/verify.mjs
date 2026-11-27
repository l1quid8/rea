import fs from 'node:fs/promises';
import {createReadStream} from 'node:fs';
import crypto from 'node:crypto';
import {openAsar,readFileFromAsar} from '../../tools/asar-inspect.mjs';
const archive='/Applications/ChatGPT.app/Contents/Resources/app.asar',a=await openAsar(archive);
const digest=b=>crypto.createHash('sha256').update(b).digest('hex');
const excerpts=JSON.parse(await fs.readFile(new URL('./excerpts.json',import.meta.url),'utf8')),checks=[];
for(const e of excerpts){if(e.error){checks.push({id:e.id,ok:false,error:e.error});continue;}const {data}=await readFileFromAsar(a,e.path),slice=data.subarray(e.byteOffset,e.byteOffset+e.byteLength);checks.push({id:e.id,sourceHashMatches:digest(data)===e.sourceSHA256,excerptHashMatches:digest(slice)===e.excerptSHA256,verbatimMatches:slice.equals(Buffer.from(e.code))});}
await a.fh.close();const h=crypto.createHash('sha256');for await(const chunk of createReadStream(archive))h.update(chunk);const archiveSHA256=h.digest('hex');
const r={archive,archiveSHA256,checkedAt:new Date().toISOString(),checks,allPassed:checks.every(x=>x.sourceHashMatches&&x.excerptHashMatches&&x.verbatimMatches)};
await fs.writeFile(new URL('./verification.json',import.meta.url),JSON.stringify(r,null,2));console.log(JSON.stringify({archiveSHA256,checks:checks.length,allPassed:r.allPassed}));if(!r.allPassed)process.exitCode=1;

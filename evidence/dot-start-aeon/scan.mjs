import {openAsar,readFileFromAsar,walk} from '../../tools/asar-inspect.mjs';
import {mkdir,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
const a=await openAsar('/Applications/ChatGPT.app/Contents/Resources/app.asar');
const needles=['handleHostRequest(','function plu(','dynamic-tools-for-thread-start-requested','features.mcp_app_ui','thread/startAeon','function Bpe(','Bpe as',' as Bpe','orchestrator_skills','aeonExecutionTarget','async readCodexConfig(','threadStartKind===`aeon`','threadStartKind!==`aeon`','app-server-request','app_server_request','/onboarding/aeon-initialization'];
const hits=[];let count=0;
for(const ent of walk(a.json)){
 if(ent.unpacked||! /\.(?:js|mjs|cjs)$/.test(ent.path))continue;
 count++;
 const {data}=await readFileFromAsar(a,ent.path),s=data.toString();
 const matches=[];
 for(const n of needles){let off=0,positions=[];while((off=s.indexOf(n,off))>=0){positions.push(off);off+=n.length;}if(positions.length)matches.push({needle:n,positions});}
 if(matches.length){const dest='evidence/dot-start-aeon/source'+ent.path;await mkdir(dest.slice(0,dest.lastIndexOf('/')),{recursive:true});await writeFile(dest,data);hits.push({path:ent.path,size:data.length,sha256:createHash('sha256').update(data).digest('hex'),matches});}
}
await writeFile('evidence/dot-start-aeon/scan.json',JSON.stringify({archive:'/Applications/ChatGPT.app/Contents/Resources/app.asar',packedJsFilesScanned:count,hits},null,2));
console.log(JSON.stringify({count,hits:hits.map(x=>({path:x.path,matches:x.matches.map(y=>({needle:y.needle,count:y.positions.length}))}))},null,2));await a.fh.close();

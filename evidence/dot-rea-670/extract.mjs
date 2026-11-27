import fs from 'node:fs/promises';
import crypto from 'node:crypto';
import {createRequire} from 'node:module';
import {openAsar,readFileFromAsar} from '../../tools/asar-inspect.mjs';
const require=createRequire('/Users/tylercaldwell/.npm/_npx/a1722018f28f9df2/node_modules/rea-agents/package.json');
const {parse}=require('@babel/parser');
const a=await openAsar('/Applications/ChatGPT.app/Contents/Resources/app.asar');
const specs=[
 ['dot-start','webview/assets/app-initial-c95ddb62696e.js','method:w===`durable`'],
 ['dot-attribution','webview/assets/app-initial-c95ddb62696e.js','r.aeon_kind===`orbit`'],
 ['dot-config','webview/assets/app-initial-c95ddb62696e.js','"features.orchestrator_skills":!0'],
 ['host-start','.vite/build/src-CsH31EEu.js','async function HM('],
 ['local-pipeline-gate','webview/assets/app-initial-c95ddb62696e.js','n.memoryPipeline=await'],
 ['local-pipeline-status','webview/assets/app-initial-c95ddb62696e.js','sendRequest(`memory/status`'],
 ['bio-renderer','webview/assets/app-initial-c95ddb62696e.js','e.recipient!==`bio`'],
 ['memory-tree','webview/assets/memory-cb5b077b85cb.js','/hermes/agent/{agent_id}/persistent-folder/tree'],
 ['memory-preview-query','webview/assets/memory-cb5b077b85cb.js','queryKey:[`workspace-agent`,`memory-file`'],
 ['memory-preview','webview/assets/memory-cb5b077b85cb.js','async function Fe('],
 ['memory-component','webview/assets/memory-cb5b077b85cb.js','function Ue('],
 ['workspace-tab','webview/assets/workspace-agent-landing-608d1c4804c0.js','persistent_folder===`per_user`'],
 ['workspace-import','webview/assets/workspace-agent-landing-608d1c4804c0.js','let{WorkspaceAgentMemory:e}'],
 ['workspace-dialog','webview/assets/dialog-9034fef6d8cf.js','(ct,{agentId:n,version:r.version,canViewConfig:!0})'],
 ['workspace-toggle','webview/assets/assistant-ddb08c74d2ab.js','t.name===`set_memory`'],
 ['saved-memory-reader','webview/assets/chatgpt-saved-memory-state-d2dc2e694a63.js','include_memory_entries:!0'],
 ['saved-memory-ui','webview/assets/saved-memories-4aa8e9b94c99.js','A(Be,'],
 ['about-you-correction','webview/assets/about-you-summary-4520551c2071.js','/memories/about_you/correction'],
 ['about-you-summary','webview/assets/about-you-summary-4520551c2071.js','async function Zn('],
 ['local-summary','\.vite/build/main-JI9qDiXp.js','memory_summary.md'],
];
const cache=new Map(),out=[];
for(let[id,path,term]of specs){
 path=path.replace('\\.','.');let item=cache.get(path);
 if(!item){const {data}=await readFileFromAsar(a,path);const s=data.toString('utf8');const ast=parse(s,{sourceType:'unambiguous',errorRecovery:false});const nodes=[];const visit=(n,parent)=>{if(!n||typeof n!=='object')return;if(Array.isArray(n)){for(const v of n)visit(v,parent);return;}if(n.type){nodes.push({n,parent});for(const[k,v]of Object.entries(n))if(!['loc','comments','tokens','errors'].includes(k))visit(v,n);}};visit(ast,null);item={data,s,nodes};cache.set(path,item);}
 const {data,s,nodes}=item,p=s.indexOf(term);if(p<0){out.push({id,path,term,error:'no match'});continue;}
 const candidates=nodes.filter(({n})=>n.start<=p&&n.end>=p+term.length&&(/Function|Method/.test(n.type))).sort((x,y)=>(x.n.end-x.n.start)-(y.n.end-y.n.start));
 let selected=candidates.find(({n})=>n.type==='FunctionDeclaration'||n.type==='ClassMethod'||n.type==='ObjectMethod')??candidates[0];
 let start=selected?.n.start??Math.max(0,p-120),end=selected?.n.end??Math.min(s.length,p+term.length+400);
 if(end-start>12000){start=Math.max(0,p-200);end=Math.min(s.length,p+term.length+650);}
 const code=s.slice(start,end),byteOffset=Buffer.byteLength(s.slice(0,start)),byteLength=Buffer.byteLength(code);
 out.push({id,path,term,owner:selected?.n.id?.name??selected?.n.key?.name??null,nodeType:selected?.n.type??null,charOffset:start,byteOffset,byteLength,sourceSHA256:crypto.createHash('sha256').update(data).digest('hex'),excerptSHA256:crypto.createHash('sha256').update(code).digest('hex'),code});
}
for(const label of ['file-reader','correction','summary','startup','attribution','aeon-config']){
 const evidence=JSON.parse(await fs.readFile(new URL(`trace-${label}.json`,import.meta.url),'utf8'));
 for(const n of evidence.normalized_result.nodes.filter(n=>n.kind==='call-site')){
  const path=n.identity.module_path,{data}=await readFileFromAsar(a,path),s=data.toString('utf8'),range=n.identity.source_range;
  const offset=p=>s.split('\n').slice(0,p.line-1).reduce((a,l)=>a+l.length+1,0)+p.column;
  const start=offset(range.start),end=offset(range.end),code=s.slice(start,end);
  out.push({id:`rea-caller-${label}`,path,owner:null,nodeType:'CallExpression',byteOffset:Buffer.byteLength(s.slice(0,start)),byteLength:Buffer.byteLength(code),sourceSHA256:crypto.createHash('sha256').update(data).digest('hex'),excerptSHA256:crypto.createHash('sha256').update(code).digest('hex'),reaEvidenceId:evidence.evidence_id,reaNodeId:n.node_id,code});
 }
}
await a.fh.close();await fs.writeFile(new URL('./excerpts.json',import.meta.url),JSON.stringify(out,null,2));
let txt='Verbatim code from installed app.asar. Offsets are UTF-8 bytes within each entry.\n';
for(const x of out){x.reportLine=txt.split('\n').length+1;txt+=`\n${x.id}\n${x.path}\nbyteOffset=${x.byteOffset} byteLength=${x.byteLength}\nsourceSHA256=${x.sourceSHA256}\nowner=${x.owner}\n${x.code??x.error}\n`;}
await fs.writeFile(new URL('./excerpts.txt',import.meta.url),txt);await fs.writeFile(new URL('./excerpts.json',import.meta.url),JSON.stringify(out,null,2));console.log(out.map(({id,owner,byteLength,error})=>({id,owner,byteLength,error})));

// Use REA 6.7.0's authenticated graph reader once, then its unmodified query
// and Evidence constructors. No target JavaScript is executed.
import fs from 'node:fs/promises';
import {parseApplicationGraphEvidence} from '/Users/tylercaldwell/.npm/_npx/a1722018f28f9df2/node_modules/rea-agents/dist/application/javascript/JavaScriptApplicationEvidenceGraph.js';
import {queryJavaScriptSemanticGraph} from '/Users/tylercaldwell/.npm/_npx/a1722018f28f9df2/node_modules/rea-agents/dist/domain/javascript/javascriptSemanticQuery.js';
import {createJavaScriptSemanticTraceEvidence} from '/Users/tylercaldwell/.npm/_npx/a1722018f28f9df2/node_modules/rea-agents/dist/application/javascript/JavaScriptApplicationWorkflowEvidence.js';
const startup=process.argv[2]==='startup',file=startup?'startup-analysis.json':'analysis.json';
let input=JSON.parse(await fs.readFile(new URL(file,import.meta.url),'utf8'));
const parsed=parseApplicationGraphEvidence(input);if(!parsed.ok)throw Error(JSON.stringify(parsed.error));input=null;
const source=parsed.value;
const targets=startup?[['startup','HM'],['attribution','nT'],['aeon-config','tT']]:[['file-reader','Fe'],['correction','Jn'],['summary','Zn'],['workspace-ui','Ue']];
const summaries=[];
for(const[label,name]of targets){
 const candidates=source.semanticGraph.nodes.filter(n=>n.kind==='function'&&n.properties.name===name&&(!['Fe','Ue'].includes(name)||n.identity.module_path==='webview/assets/memory-cb5b077b85cb.js'));
 if(candidates.length!==1){summaries.push({label,name,error:'ambiguous or missing',candidates:candidates.map(n=>n.identity)});continue;}
 const node=candidates[0],query={seed:{kind:'semantic-node',node_id:node.node_id},direction:'callers'};
 const result=queryJavaScriptSemanticGraph(source.semanticGraph,query);
 const evidence=createJavaScriptSemanticTraceEvidence({application_evidence_id:source.evidence.evidence_id,query},{...result,source_evidence_id:source.evidence.evidence_id,evidence_links:[source.evidence.evidence_id]});
 await fs.writeFile(new URL(`trace-${label}.json`,import.meta.url),JSON.stringify(evidence,null,2));
 summaries.push({label,name,evidence_id:evidence.evidence_id,status:result.status,summary:result.summary,nodes:result.nodes.map(n=>({kind:n.kind,label:n.label,properties:n.properties,identity:n.identity})),relations:result.relations});
}
await fs.writeFile(new URL(`${startup?'startup-':''}caller-summary.json`,import.meta.url),JSON.stringify(summaries,null,2));console.log(summaries.map(({label,name,evidence_id,status,summary,error})=>({label,name,evidence_id,status,summary,error})));

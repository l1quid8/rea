import {readFile,writeFile} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
import assert from 'node:assert/strict';
import {openAsar,readFileFromAsar} from '../../tools/asar-inspect.mjs';
const es=JSON.parse(await readFile('evidence/dot-start-aeon/excerpts.json','utf8'));
const a=await openAsar('/Applications/ChatGPT.app/Contents/Resources/app.asar');
const checks=[];
for(const e of es){const {data}=await readFileFromAsar(a,e.path);const sourceHash=createHash('sha256').update(data).digest('hex');const slice=data.subarray(e.byteOffset,e.byteOffset+e.byteLength);assert.equal(sourceHash,e.sourceSHA256);assert.equal(slice.toString(),e.code);assert.equal(createHash('sha256').update(slice).digest('hex'),e.excerptSHA256);checks.push({id:e.id,sourceSHA256:sourceHash,exactMatch:true});}
await a.fh.close();
const code=id=>es.find(x=>x.id===id).code;
const c=vm.createContext({
 Bpe:async(model,req,proxy,cwd,perms,config,personality,reviewer,options)=>({model,cwd,config:await config(),personality,baseInstructions:options.baseInstructions??null,dynamicTools:null,approvalsReviewer:reviewer}),
 Ban:async(x)=>x,Rce:x=>x,Hae:()=>null,Uan:x=>x,xme:()=>[],yie:()=> 'mcp_servers.codex_app.enabled_tools',
 g3t:()=>false,wan:'update_running_summary',Tan:'synthetic-status-instruction',Aan:'synthetic-writing-instruction',
 Fre:x=>x,uan:x=>x,non:{parse:x=>x},Kan:()=>{},Kb:30000,a4t:60000,
 wpn:new Set(['model_reasoning_effort','model_verbosity','responsesapi_client_metadata','web_search','agents.max_threads','agents.max_depth','mcp_servers','features.code_mode','features.code_mode.direct_only_tool_namespaces','features.current_time_reminder.enabled','features.multi_agent','features.orchestrator_skills','features.send_message_to_user_async']),
});
// Evaluate only the captured request-building functions, with all I/O mocked.
for(const id of ['02-instruction-tool-preparation','04-aeon-defaults','05-aeon-skills-model-policy','07-start-request-finalization','11-network-config'])vm.runInContext(code(id),c);
vm.runInContext(code('06-durable-filter').slice(0,code('06-durable-filter').indexOf('var wpn;')),c);
vm.runInContext('class CapturedBuilder{constructor(params){this.params=params}'+code('03-builder-aeon-gates')+'};this.CapturedBuilder=CapturedBuilder',c);
// Register both a prohibited dynamic function and a surviving namespace.
const shared=await readFile('evidence/dot-start-aeon/source/webview/assets/app-shared-2eda13eb7044.js','utf8');
const filterCode=code('15-dynamic-tool-filter');
vm.runInContext('const cG=new Set(["automation_update","create_thread","send_message_to_thread","fork_thread","handoff_thread"]);'+filterCode+';this.xme=kit;',c);
let devReads=0,memStatusRequests=0;
const params={hostId:'durable',inputs:{hasDesktopRuntime:true,isBrowserRuntime:false,everydayWork:false,usesDesktopMcp:false,hasDeveloperInstructions:true,persistentModelPolicy:null},logger:{},requestClient:{sendRequest:async()=>{memStatusRequests++;return{}},getAppServerVersion:()=>null},configuration:{fetchProxyConfig:async()=>null,readCodexConfig:async()=>({
 responsesapi_client_metadata:{aeon_kind:'orbit'},apps:{synthetic_app:{enabled:true}},
 'memories.read_prompt':'synthetic-memory-prompt','memories.phase_one_prompt':'synthetic-phase-one',
 'memories.version':'v2','memories.dual_write':true,'plugins.synthetic':{enabled:true},
 network_requirements:{enabled:true,synthetic_requirement:true},
}),readDeveloperInstructions:async()=>{devReads++;return{instructions:'should-not-run'}}}};
params.inputs.readDynamicTools=async()=>[{type:'function',name:'create_thread'},{type:'namespace',name:'codex_app',tools:[{name:'create_thread'},{name:'synthetic_surviving_tool'}]}];
const builder=new c.CapturedBuilder(params);
const input={model:'synthetic-model',cwd:'/synthetic-local',runtimeWorkspaceRoots:['/synthetic-local'],mode:'durable',threadStartKind:'aeon',baseInstructions:'SYNTHETIC BASE',additionalDeveloperInstructions:'SYNTHETIC ADDITIONAL'};
const result=await c.Dpn({...params,buildNewConversationParams:builder.buildNewConversationParams.bind(builder)},input);
assert.equal(result.method,'thread/startAeon');assert.equal(devReads,0);
assert.equal(result.request.baseInstructions,'SYNTHETIC BASE');assert.equal(result.request.developerInstructions,'SYNTHETIC ADDITIONAL');
assert.equal(result.request.config['features.orchestrator_skills'],true);
assert.equal(result.request.config['features.send_message_to_user_async'],false);
assert.equal(result.request.config['features.current_time_reminder.enabled'],true);
assert.equal(result.request.config['features.concurrent_reasoning_summaries'],undefined);
assert.equal(result.request.config['tools.experimental_request_user_input.enabled'],undefined);
assert.equal(result.request.config['memories.read_prompt'],undefined);assert.equal(result.request.config['memories.version'],undefined);
assert.equal(result.request.config['plugins.synthetic'],undefined);
assert.equal(result.request.cwd,undefined);assert.equal(result.request.runtimeWorkspaceRoots,undefined);
assert.equal(result.request.config.apps.synthetic_app.enabled,true);assert.equal(result.request.config.network_requirements.enabled,true);
assert.equal(result.request.serviceName,'orbit_cca_desktop');assert.equal(result.request.approvalPolicy,'on-request');assert.equal(result.request.approvalsReviewer,'auto_review');
assert.equal(result.request.dynamicTools.length,1);assert.equal(result.request.dynamicTools[0].tools.length,1);assert.equal(result.request.dynamicTools[0].tools[0].name,'synthetic_surviving_tool');
const withMemory=await c.Dpn({...params,buildNewConversationParams:builder.buildNewConversationParams.bind(builder)},{...input,memoryPreferences:{generateMemories:false,useMemories:true},config:{'features.orchestrator_skills':false}});
assert.equal(withMemory.request.config['memories.generate_memories'],false);assert.equal(withMemory.request.config['memories.use_memories'],true);
assert.equal(withMemory.request.config['features.orchestrator_skills'],false); // caller override wins after defaults
vm.runInContext(code('24-wire-serializer'),c);
const wire=JSON.parse(c.Zr({id:'synthetic-request',method:result.method,params:result.request}));
assert.equal(wire.params.config['features.mcp_app_ui'],true);assert.equal(wire.params.cwd,undefined);
assert.equal(wire.params.baseInstructions,'SYNTHETIC BASE');assert.equal(wire.params.developerInstructions,'SYNTHETIC ADDITIONAL');
assert.equal(wire.params.pluginsMcp,undefined);
const record={description:'Synthetic branch exercise of captured JavaScript, mocked I/O. Not a Null runtime capture. Bpe, feature compatibility helpers and external dependencies are stubbed; named builder, instruction assembly, aeon defaults, durable filtering, dynamic filtering, finalization and serializer are captured code.',excerptChecks:checks,checksPassed:['31 exact archive excerpts','aeon skips desktop developer-instruction reader','top-level base/additional instructions survive','dynamic schemas survive after thread-control tool filtering','durable config allowlist applied','apps/network re-added','memory preferences re-added when supplied','caller override can override injected skills default','local cwd and roots cleared','serializer adds MCP App UI','startAeon does not inject ordinary thread/start pluginsMcp'],syntheticWire:wire,syntheticMemoryConfig:withMemory.request.config};
await writeFile('evidence/dot-start-aeon/verification.json',JSON.stringify(record,null,2));
console.log(JSON.stringify({archiveExcerptsVerified:checks.length,branchChecks:record.checksPassed,syntheticWire:wire},null,2));

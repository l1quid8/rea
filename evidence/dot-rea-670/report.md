# Dot memory callers — REA 6.7.0

**Result:** The current archive exposes Dot memory-preference forwarding, Workspace Agent persistent-file retrieval, and shared ChatGPT memory-management operations. Neither the REA semantic traces nor the byte/source checks establish a Dot caller of a persistent-note write or retrieval operation. Lantern's actual writer and reader remain unidentified.

This is static analysis of shipped code, not a startup payload or a runtime tool execution capture. No synthetic payload is presented as captured data.

## Tool, artifact, and scope

- Latest release checked: [REA 6.7.0](https://github.com/morluto/rea/releases/tag/rea-agents-6.7.0); npm also reported 6.7.0. Used the version-pinned package through its CLI and unmodified REA query/Evidence modules.
- Target: `/Applications/ChatGPT.app/Contents/Resources/app.asar`.
- App: `26.1016.61520`, build `21421`.
- SHA256: `c9945f821fcbaf48424933a82860beac4dd4ad8b8a5444a75568fa6e38a1ad4b`.
- The earlier persistent-notes report used archive hash `9d0260...` and different hashed filenames. Those filenames were not reused as current evidence. The later startup report and this investigation use the current `c9945f...` archive.
- Read-only full-byte scan: 21,330 packed entries, 625,144,538 payload bytes, 15,251 packed JavaScript entries. Sixteen unpacked entries were listed but not scanned by the custom packed-byte scanner.
- REA retained the complete archive inventory. AST/semantic analysis was source-selected: 25 memory-related JS files plus package metadata; a separate pass selected two host startup/transport JS files plus metadata. It was **not** whole-archive semantic analysis. Other modules were checked through full-byte scans, exact source reads, and import-reference searches.
- REA initially refused analysis because of unpacked native module integrity contradictions. The rerun explicitly used `record-and-continue`; seven contradictions are recorded in the canonical analysis. These observed native bytes remain untrusted. This does not establish the cause of the mismatches. The application was not changed.
- Both semantic graphs and caller coverage are partial. Selection, unresolved dynamic calls, node/unknown limits, and unanalysed dependencies prevent exhaustive negative conclusions.
- All 26 saved code excerpts were independently reread and matched by source hash, excerpt hash, offset, and bytes. See `verification.json`.

## 1. Dot/Orbit: confirmed startup connection, not a note operation

The current renderer contains `eon`, which checks `responsesapi_client_metadata.aeon_kind === "orbit"` and assigns Orbit service attribution. `Dpn` chooses `thread/startAeon` for durable aeon startup. Its memory preferences are optional caller inputs, added to request config after durable filtering.

### Exact Orbit identity check

`webview/assets/app-initial-c95ddb62696e.js`, byte offset 2623833, length 184.

```js
function eon(e,t,n){let r=e?.responsesapi_client_metadata;if(typeof r==`object`&&r&&!Array.isArray(r)&&r.aeon_kind===`orbit`)return t?`orbit_cca_desktop`:n?`orbit_cca_web`:`orbit_cca`}
```

The following are verbatim fragments within the full `Dpn` excerpt:

```js
let k=p==null?null:{"memories.generate_memories":p.generateMemories,"memories.use_memories":p.useMemories};
```

```js
k!=null&&(O.config={...O.config,...k})
```

```js
method:w===`durable`&&T===`aeon`?`thread/startAeon`:`thread/start`
```

These fragments establish configuration plumbing. They do not identify a store, write request, retrieval request, or the values actually supplied for Null.

REA also resolved the current host startup caller `HM(...)`, the call to Orbit attribution `nT(...)`, and the aeon configuration call `tT(...)`. Their exact call sites are saved as `rea-caller-startup`, `rea-caller-attribution`, and `rea-caller-aeon-config` in `excerpts.txt`. This corroborates host startup wiring; it does not prove that a particular branch ran for Null.

### Local Codex memory is separately gated

`webview/assets/app-initial-c95ddb62696e.js`, byte offset 7675009, length 773.

```js
async readCreationInputs(e,t){let n=await this.readInputs(e.collaborationMode?.settings.model??null,e.mode??`default`,e.threadStartKind??`default`,!1,e.projectAssignment);return n.hasDesktopRuntime&&this.params.hostId===`local`&&(e.mode??`default`)==="default"&&(e.threadStartKind??`default`)==="default"&&e.sideConversation==null&&e.memoryPreferences?.useMemories!==!1&&e.memoryPreferences?.generateMemories!==!1&&(n.memoryPipeline=await FBo(this.params.scope?.get(Nh)??null,this.params.requestClient,{cwd:e.cwd,featureOverrides:e.defaultFeatureOverrides})),this.params.hostId===`local`&&(e.mode??`default`)==="default"&&e.sideConversation==null&&e.projectAssignment!=null&&(n.projectId=await Js.threadProjectAssignments?.getThreadStartProjectId?.(e.projectAssignment)),n}
```

The local pipeline selector requires a local host, default mode and default thread kind. The durable aeon branch does not satisfy those conditions. `FBo` then reads config, checks memory generation/use preferences, and calls `memory/status`. This is not a recovered Dot note reader. Optional generation/use flags can still be forwarded to a durable aeon; excluding this local selector does not imply that Dot has no memory.

## 2. Workspace Agents: a verified persistent-file reader

The source caller chain is:

```text
WorkspaceAgentLanding / Ye
  published config: persistent_folder === "per_user"
  lazy import: memory-390589c0fd41.js
  exported WorkspaceAgentMemory -> Ue in memory-cb5b077b85cb.js
  Be query: GET persistent-folder/tree
  Ve preview query callback -> Fe
  GET persistent-folder/files/{file_id}/download_url
  authenticated download_raw or validated download URL
```

A second consumer, `WorkspaceAgentResourceDialog`, imports the same component as `ct` and renders it with `{agentId:n,version:r.version,canViewConfig:!0}`. This was verified directly in `dialog-9034fef6d8cf.js`; that module was not selected in the REA semantic pass.

### Exact lazy import and export selection

`webview/assets/workspace-agent-landing-608d1c4804c0.js`, byte offset 20823, length 670.

```js
function tt(){return(tt=e((()=>{Ze=p(),X(),E(),Qe=s(),S(),u(),G(),F(),P(),T(),J(),Y(),d(),_(),o(),R(),se(),Je(),Ne(),I(),Te(),De(),xe(),ke(),Me(),$=l(),k(),$e=c(async()=>(await f(async()=>{let{WorkspaceAgentMemory:e}=await import(`./memory-390589c0fd41.js`);return{WorkspaceAgentMemory:e}},__vite__mapDeps([21,2,1,3,22,4,5,23,24,14,12]),import.meta.url)).WorkspaceAgentMemory,{fallback:(0,$.jsx)(Xe,{})}),et=c(async()=>(await f(async()=>{let{WorkspaceAgentApps:e}=await import(`./apps-3abe95acf037.js`);return{WorkspaceAgentApps:e}},__vite__mapDeps([25,1,2,3,4,5,26,12,14,18,15,17,27,28,29,30,31]),import.meta.url)).WorkspaceAgentApps,{fallback:(0,$.jsx)(Xe,{})})})))()}
```

### Exact tree and preview query definitions

`webview/assets/memory-cb5b077b85cb.js`, byte offset 8407, length 1110.

```js
function He(){return(He=e((()=>{T(),Ee(),_e(),we(),de(),De(),i(),he(),a(),h(),Se(),q=1e5,Be=k(y,({agentId:e,channel:t},{get:n,scope:r})=>{let i=n(U),a=n(L),o=n(F).accountUserId??null;return{enabled:i!=null&&a!=null&&n(V)===!0,queryKey:[`workspace-agent`,`memory`,i,a,e,o,t],queryFn:async({signal:n})=>{let s=K(r,i,a,o),c=await z.safeGet(`/hermes/agent/{agent_id}/persistent-folder/tree`,{parameters:{path:{agent_id:e},query:{channel_binding_type:t.type,channel_binding_link_id:t.type===`slack`?t.linkId:void 0,channel_binding_channel_id:t.type===`slack`?t.channelId:void 0}},expectedIdentity:{accountId:s.accountId,userId:s.userId},signal:n});return K(r,i,a,o),c},retry:!1,staleTime:N.ONE_MINUTE}}),Ve=k(y,({agentId:e,fileId:t,fileName:n,mimeType:r,sizeBytes:i,updatedAt:a},{get:o,scope:s})=>{let c=o(U),l=o(L),u=o(F).accountUserId??null;return{enabled:c!=null&&l!=null&&t!=null&&o(V)===!0,queryKey:[`workspace-agent`,`memory-file`,c,l,e,u,t,a,n,r,i],queryFn:({signal:a})=>{if(t==null)throw Error(`Missing memory file ID`);return Fe(s,K(s,c,l,u),e,t,n,r,i,a)},gcTime:0,retry:!1,staleTime:N.ONE_MINUTE}})})))()}
```

### REA-resolved reader caller

`webview/assets/memory-cb5b077b85cb.js`, byte offset 9437, length 28.

```js
Fe(s,K(s,c,l,u),e,t,n,r,i,a)
```

### Exact file reader

`webview/assets/memory-cb5b077b85cb.js`, byte offset 4458, length 1493.

```js
async function Fe(e,t,n,r,i,a,s,c){let l={accountId:t.accountId,userId:t.userId},u={path:{agent_id:n,file_id:r}},d=await z.safeGet(`/hermes/agent/{agent_id}/persistent-folder/files/{file_id}/download_url`,{parameters:u,expectedIdentity:l,signal:c});K(e,t.accountId,t.userId,t.accountUserId),c.throwIfAborted();let f=Le(d.mime_type??a,d.file_name??i);if(f==null&&!Ie(d.mime_type??a,d.file_name??i))return{kind:`unsupported`,reason:`binary`};let p=q;f!=null&&(p=f.kind===`pdf`?ve:Te);let m=d.size_bytes??s;if(m!=null&&m>p)return{kind:`unsupported`,reason:`too-large`};let h;if(d.needs_auth_token===!0)h=await z.getResponse(`/hermes/agent/{agent_id}/persistent-folder/files/{file_id}/download_raw`,{parameters:u,expectedIdentity:l,signal:c});else{let e=H(d.download_url);if(e==null)throw Error(`Workspace Agent memory file download URL is unsafe`);h=await o.getInstance().fetch(P(e)??e,{signal:c})}try{K(e,t.accountId,t.userId,t.accountUserId),c.throwIfAborted()}catch(e){throw await h.body?.cancel().catch(()=>{}),e}if(!h.ok)throw await h.body?.cancel(),Error(`Memory file download failed`);let g=Number(h.headers.get(`Content-Length`));if(Number.isFinite(g)&&g>p)return await h.body?.cancel(),{kind:`unsupported`,reason:`too-large`};if(f!=null){let n=await Re(h,c,p);return K(e,t.accountId,t.userId,t.accountUserId),n==null?{kind:`unsupported`,reason:`too-large`}:{kind:f.kind,dataUrl:`data:${f.mimeType};base64,${le(n)}`}}let _=await ze(h,c);return K(e,t.accountId,t.userId,t.accountUserId),_}
```

REA resolved the direct preview callback call to `Fe`, with 18 relevant unknown records retained. Its caller query reported `found` with **partial coverage**. The UI/export/import steps above are supported by direct source inspection; they are not a claim that REA resolved a complete cross-module runtime chain.

**Confirmed:** Workspace Agent file retrieval uses real file IDs and can read text and supported previews. **Unconfirmed:** any association of those file IDs or this store with Dot/Orbit or Lantern. No file-content create/update request was found in this memory module.

### Why set_memory is not the fact writer

`webview/assets/assistant-ddb08c74d2ab.js`, byte offset 14698, length 829.

```js
function bt(e,t){if(e.assertCurrent(),e.canEdit()){if(t.name===`show_ui_location`){let n=Tt.safeParse(t.data);n.success&&e.open(n.data.target);return}if(t.name===`update_agent_instructions`){let n=Ct.safeParse(t.data);n.success&&e.update({instructions:n.data.resolved_instructions??n.data.instructions})}if(t.name===`set_memory`){let n=wt.safeParse(t.data);n.success&&e.update({persistentFolder:n.data.enabled?`per_user`:`none`})}if(t.name===`update_agent_details`){let n=Dt.safeParse(t.data);if(n.success){let{name:t,icon_name:r,icon_color:i,agent_description:a,starter_prompts:o,field_results:s}=n.data,c=e=>e===`updated`,l={};c(s.name)&&t!=null&&(l.name=t),c(s.agent_description)&&a!=null&&(l.tagline=a),c(s.icon)&&r!=null&&i!=null&&(l.icon={name:r,color:i}),c(s.starter_prompts)&&o!=null&&(l.starterPrompts=o),e.update(l)}}}}
```

This handler parses an enabled flag and updates `persistentFolder` to `per_user` or `none`. It configures persistence capability. It does not contain or submit a fact to be remembered.

## 3. Shared ChatGPT memory: saved entries and a correction request

The saved-memory manager imports `t as Be` from the saved-memory-state module, then uses `A(Be,o)`. The query calls `/memories` with `include_memory_entries: true` and an account header. That is a concrete saved-entries reader. Import-reference matches in dependency arrays were kept separate from executable imports and calls.

### Exact saved-entry query

`webview/assets/chatgpt-saved-memory-state-d2dc2e694a63.js`, byte offset 2687, length 510.

```js
function M(){return(M=e((()=>{l(),s(),o(),y(),t(),n(),S(),r(),g(),w(),C(),x(),k=d(i,e=>({enabled:e!=null,queryFn:e==null?c:()=>b.safeGet(`/memories`,{additionalHeaders:{"ChatGPT-Account-ID":e},parameters:{query:{include_memory_entries:!0}}}),queryKey:[`chatgpt-saved-memories`,e],staleTime:m.THIRTY_SECONDS,refetchOnMount:!0})),A=a(i,e=>[]),j=p(i,({accountId:e,memoryId:t},{get:n})=>{if(t==null)return!1;let{data:r,isSuccess:i}=n(k,e);return n(A,e).includes(t)||i&&!r.memories.some(e=>e.id.trim()===t)})})))()}
```

### Exact correction request

`webview/assets/about-you-summary-4520551c2071.js`, byte offset 54701, length 1635.

```js
function Jn(e,t){return new Promise((n,r)=>{let i=null,a=!1,o=null,s=()=>{a||(a=!0,o!=null&&dt.cancelStream(o),r(new DOMException(`Memory correction cancelled`,`AbortError`)))},c=e=>{a||(a=!0,t.signal?.removeEventListener(`abort`,s),r(Error(e)))};if(t.signal?.aborted){s();return}o=dt.streamPost(`/memories/about_you/correction`,{additionalHeaders:{"ChatGPT-Account-ID":t.accountId},body:JSON.stringify(e),onComplete:()=>{c(`About You correction stream ended without a result`)},onError:e=>{c(e.error)},onEvent:e=>{if(!a){if(e.event===`correction_targets`){let n=Gt.safeParse(e.data);n.success&&t.onCorrectionTargets?.(n.data);return}if(e.event===`assistant_response`){let n=Vt.safeParse(e.data);n.success&&n.data.response.trim()&&(i=n.data.response.trim(),t.onAssistantResponse?.({didUpdateSummary:n.data.didUpdateSummary,text:i}));return}if(e.event===`section`){let n=Ht.safeParse(e.data);if(n.success&&n.data.section!=null)try{let e=At(n.data.changes===void 0?void 0:[n.data.changes],[n.data.section]);t.onUpdatedSection?.(n.data.section,e[0]??null)}catch(e){c(e instanceof Error?e.message:`Invalid About You section changes`)}return}if(e.event===`section_deleted`){let n=Ut.safeParse(e.data);n.success&&n.data.sectionId!=null&&t.onDeletedSection?.(n.data.sectionId);return}if(e.event===`error`){c(`About You correction stream failed`);return}if(!(e.event!==`done`||a))try{let r=Xn(e.data,i);if(!r.ok){c(`About You correction failed`);return}a=!0,t.signal?.removeEventListener(`abort`,s),n(r)}catch(e){c(e instanceof Error?e.message:`Invalid About You correction response`)}}}}),a||t.signal?.addEventListener(`abort`,s,{once:!0})})}
```

### REA-resolved correction caller

`webview/assets/about-you-summary-4520551c2071.js`, byte offset 31897, length 616.

```js
Jn({conversationId:ge,correction:e.correction,currentSections:n,targetAction:e.targetAction,targetSection:i,targetSectionId:i?.id??null,targetText:i==null?null:e.targetText},{accountId:r,signal:Ge.current.signal,onAssistantResponse:e=>{let{didUpdateSummary:t,text:n}=e;g&&!t&&B(n)},onCorrectionTargets:ke,onDeletedSection:e=>{We.current.add(e),st(e)},onUpdatedSection:(e,t)=>{let n=!m.getQueryData(x)?.sections.some(t=>t.id===e.id);ke(t=>t==null?t:{...t,createNewSection:t.createNewSection&&(!n||t.newSection!=null&&t.newSection.id!==e.id),sections:t.sections.filter(t=>t.id!==e.id)}),We.current.add(e.id),at(e,t)}})
```

REA resolved the About You UI callback to `Jn`, which posts correction/current-section/target fields. This is an actual client mutation request definition; the backend implementation of its storage changes is absent. The direct caller trace retains one relevant unknown and partial coverage. The `Zn` summary-reader caller was also resolved, with two relevant unknowns.

**Confirmed:** shared ChatGPT saved-entry retrieval and a correction flow. **Unconfirmed:** Dot invoking either operation for Lantern, or that these are the same storage system as Dot persistent notes.

### bio/bio.update only renders a tool exchange

`webview/assets/app-initial-c95ddb62696e.js`, byte offset 4393726, length 906.

```js
function nYr(e,t,n){if(e.author.role!==`assistant`||e.recipient!==`bio`&&e.recipient!==`bio.update`)return null;if(n&&(e.status===`in_progress`||e.status===`finished_successfully`&&pS(e).trim().length>0)&&(t==null||t.author.role===`tool`&&t.author.name===`bio`&&t.recipient===`assistant`&&t.status===`in_progress`&&t.metadata?.memory_write_failure_reason==null&&t.metadata?.pending_memory_info==null))return{type:`chatgpt-memory-update`,isUpdating:!0,writes:[]};if(e.status!==`finished_successfully`||t?.author.role!==`tool`||t.author.name!==`bio`||t.recipient!==`assistant`||t.status!==`finished_successfully`||t.metadata?.memory_write_failure_reason!=null||!pS(t).startsWith(`Model set context`)||t.metadata?.pending_memory_info!=null&&hS(t.metadata.pending_memory_info)?.confirm_result!==!0)return null;let r=pS(e);return r.trim().length===0?null:{type:`chatgpt-memory-update`,isUpdating:!1,writes:[r]}}
```

`nYr` recognizes an assistant/tool exchange and returns `chatgpt-memory-update` display data. It neither calls a storage API nor implements the tool. Without a matching Lantern tool exchange, this code does not identify its writer.

## 4. Local summary file

### Exact desktop summary reader

`.vite/build/main-JI9qDiXp.js`, byte offset 2775732, length 248.

```js
async readSummary(){let[e,t]=await Promise.all([this.executionHost.codexHome(),this.executionHost.platformPath()]);try{let n=await a.bi.readFile(t.join(e,`memories`,`memory_summary.md`),this.executionHost);return n.trim()?n:null}catch{return null}}
```

The service is exposed as `realtimeMemory:this.realtime.memory` in desktop service registration. It reads the execution host Codex home summary file, returning null on failure/empty content. There is no demonstrated connection from this reader to Lantern. The nearby real-time voice summary settings are not evidence of a separate persistent-note store.

## 5. Negative searches and limits

The packed-byte scan found no exact matches for `persistent_note`, `persistent-note`, `persistent notes`, `persistent_notes`, `memory_search`, `memory_store`, `orbit_memory`, `aeon_memory`, `memory/write`, `memory/read`, `memory/create`, `memory/update`, `notes/create`, or `cobalt-731`. `Lantern` hits refer to automation execution selection (`isLanternEnabled`), not the test note. `notes/read` was prose about lecture notes/readings. A follow-up `save_memory` hit was `local_save_memory_fallback`, a local editor-draft/outbox diagnostic, not fact persistence.

The first REA caller query seeded with the tree endpoint literal returned no retained seed and partial coverage, even though the bytes plainly contain the endpoint. That failed seed query is preserved in `tree-trace.json`; it is **not** evidence that the endpoint does not exist. The successful query instead used the exact source-scoped `Fe` function node.

These are bounded literal searches and partial static traces. They do not decode arbitrary generated paths, establish runtime reachability, inspect all unpacked/native code, or reveal code/tool definitions supplied by a server.

## Evidence ledger

| Finding | Evidence | Status |
|---|---|---|
| analysis.json | `ev_af9e6968bb15c7186844cc4e2b4303e5cef8327309a212b26b356ef8012ce5f7` | partial; inspect coverage/unknowns |
| startup-analysis.json | `ev_d1b8edea9e13e61996c6a1404fb831d732f024eca47d570d23cd03cd7c93eb59` | partial; inspect coverage/unknowns |
| trace-file-reader.json | `ev_eb7a7de6a82e824e6af56f2eb701aa32a50c9e6b30f6c945604834da8f9ed6b1` | found; inspect coverage/unknowns |
| trace-correction.json | `ev_cd4028645e50ad1db500210975e6dc402f9a87e677d07dd27485e4c02e58c1e1` | found; inspect coverage/unknowns |
| trace-summary.json | `ev_1e359cfa99130b03c290205e73f980d03cb7827951d590d1720204c8bbf463c7` | found; inspect coverage/unknowns |
| trace-startup.json | `ev_f8c10780a52659e6921d40fd59f3de2edecb0c409df7114ca1c2ff5f9cdb393b` | found; inspect coverage/unknowns |
| trace-attribution.json | `ev_b843a4b5c713dc852a9deb43f4caf375837af02a2511860ee762feb1ac7605ed` | found; inspect coverage/unknowns |
| trace-aeon-config.json | `ev_95a64b920a51d3cea8d9cf44dbd3093a5f1fc26191e211dd6312c56dbdb51cd4` | found; inspect coverage/unknowns |

## What is and is not established

- **Proved from current shipped bytes:** Orbit-specific attribution, durable-aeon startup dispatch, optional memory-preference forwarding, a separate local memory selector, Workspace Agent persistent-file reads and their UI consumers, shared ChatGPT saved-memory reads/correction requests, and the bio update renderer.
- **Not established:** a Dot -> persistent-folder, Dot -> saved-memory, or Dot -> About You caller path; the operation or record that wrote Lantern; its actual retrieval operation; any relation between the claimed modification timestamp and a storage call.
- **Inference only:** remote persistence fits a remotely hosted durable agent if Null's reported writes/reads occurred. REA did not recover or independently verify that remote mechanism.

## Reproduction and artifacts

`command.json` preserves the main version-pinned CLI invocation. `scan.mjs` and `full-scan.json` preserve the packed-byte scan. `trace.mjs` uses REA 6.7.0's graph authentication, semantic query, and Evidence constructors without executing target code. `excerpts.txt`/`excerpts.json` retain exact code, hashes and offsets; `verify.mjs` independently rereads all excerpts. `analysis-summary.json` and `startup-summary.json` preserve scope and limitations; the much larger original canonical analysis files remain available locally.

The only network access for this pass was public REA release/package acquisition. No backend endpoint was invoked, no message was sent, no user memory was read or changed, and the installed app was not patched.

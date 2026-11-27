// @bun @bytecode
// (c) Anthropic PBC. All rights reserved. Use is subject to the Legal Agreements outlined here: https://code.claude.com/docs/en/legal-and-compliance.

// Version: 2.1.332
import{Vw}from"/$bunfs/root/chunk-3zwng69k.js";import{B,Ee}from"/$bunfs/root/chunk-bhankhfx.js";import{S,f}from"/$bunfs/root/chunk-4kmw6xf3.js";import{D,d,PB}from"/$bunfs/root/chunk-kn4g4q73.js";import{w,iS,tu,Cpe}from"/$bunfs/root/chunk-0sar3p2s.js";import{x}from"/$bunfs/root/chunk-rtrpjy8e.js";import{t}from"/$bunfs/root/chunk-7f9wwz2z.js";import{_re}from"/$bunfs/root/chunk-d3eg5azc.js";import{No}from"/$bunfs/root/chunk-p5dhnbsa.js";import{l}from"/$bunfs/root/chunk-twrxk7nz.js";import{c,m}from"/$bunfs/root/chunk-ggw9fgdz.js";import{Rt}from"/$bunfs/root/chunk-bvxf13mq.js";import{Ft,st}from"/$bunfs/root/chunk-hkd4rjdd.js";import{OIl,Bf}from"/$bunfs/root/chunk-v7ham2pc.js";import{JTe}from"/$bunfs/root/chunk-gqpbenhh.js";import{n3n,QA,yS,kh,WHr,wTe,$5}from"/$bunfs/root/chunk-9aesj5mt.js";import{w_}from"/$bunfs/root/chunk-sf9sz57c.js";import{ay,lV,BMt}from"/$bunfs/root/chunk-h29mdame.js";import{jAr}from"/$bunfs/root/chunk-ndm2vhjb.js";import{Hce,Tge,xM,DBn,Ne,Dt,jyr}from"/$bunfs/root/chunk-yc52gktf.js";import{JJo,QJo,yZr,SZr,wZr,Tit,bZr}from"/$bunfs/root/chunk-770p4m4d.js";import{uon,CGa,fon,AGa}from"/$bunfs/root/chunk-f31z73yb.js";import{KC,Qw}from"/$bunfs/root/chunk-bkhq5d6w.js";import{hf}from"/$bunfs/root/chunk-6qr5t1c1.js";import{uye,LPt}from"/$bunfs/root/chunk-0qd2af1r.js";import{W}from"/$bunfs/root/chunk-acvdgrxm.js";function re(){return w("tengu_onyx_plover",null)}function Zlo(){let e=re();return e?.enabled===!0||e?.available===!0}function znn(){if(!Zlo())return!1;let e=Rt().autoDreamEnabled;if(e!==void 0)return e;return re()?.enabled===!0}class oe{runner=null}var X=new W(()=>new oe);var ce="## Team memory (`team/` subdirectory)\n\nThe `team/` subdirectory holds memories shared across everyone working in this repo. Other teammates' Claude sessions write here too \u2014 treat it differently from your personal files:\n\n- **Phase 1:** `ls team/` and skim it alongside your personal files. A teammate may have already captured something you'd otherwise duplicate.\n- **Phase 3:** Merge near-duplicates *within* `team/` the same way you would personal memories. If a personal memory restates a team memory, delete the personal one.\n- **Phase 4 \u2014 be conservative pruning `team/`:**\n  - DO delete or fix a team memory that is clearly contradicted by the current code, or that a newer team memory marks as superseded.\n  - DO NOT delete a team memory just because you don't recognize it or it isn't relevant to *your* recent sessions \u2014 a teammate may rely on it.\n  - When unsure, leave it. A stale team memory costs little; deleting a teammate's load-bearing note costs a lot.\n\nDo not promote personal memories into `team/` during a dream \u2014 that's a deliberate choice the user makes via `/remember`, not something to do reflexively.",fe=`### Reconcile memories against CLAUDE.md

Project CLAUDE.md instructions are loaded in your system prompt. For each memory that captures feedback or project conventions (the \`feedback\`/\`project\` types, where tagged), check whether it contradicts a CLAUDE.md instruction on the same topic:

- **Memory is stale** \u2014 CLAUDE.md and the memory describe different procedures for the same task: CLAUDE.md is the maintained, checked-in source. Delete the memory, or rewrite it to agree if it carries context worth keeping (the *why* is still useful but the *how* is wrong).
- **CLAUDE.md may be stale** \u2014 the memory is clearly dated after CLAUDE.md and explicitly corrects it: do NOT edit CLAUDE.md during a dream. Annotate the memory with "contradicts CLAUDE.md \u2014 verify which is current" and list it in your summary so the user can update CLAUDE.md.
- **Not a conflict** \u2014 the memory adds detail CLAUDE.md doesn't cover, or narrows a CLAUDE.md rule with a stated reason. Leave it.

A \`feedback\` memory's "Why: the user corrected me" framing is not evidence it's newer than CLAUDE.md \u2014 CLAUDE.md may have been updated since.`;function ne(e,r,i,_=!1,p=!1,o=!1,n=!1){return`# Dream: Memory Consolidation

You are performing a dream \u2014 a reflective pass over your memory files. Synthesize what you've learned recently into durable, well-organized memories so that future sessions can orient quickly.

Memory directory: \`${e}\`
${BMt}

Session transcripts: \`${r}\` (large JSONL files \u2014 grep narrowly, don't read whole files)
${_?`
${ce}
`:""}
---

## Phase 1 \u2014 Orient

- \`ls\` the memory directory to see what already exists
- Read \`${ay}\` to understand the current index
- Skim existing topic files so you improve them rather than creating duplicates
- If a \`sessions/\` subdirectory exists, review recent entries there

## Phase 2 \u2014 Gather recent signal

Look for new information worth persisting. Sources in rough priority order:

1. **Existing memories that drifted** \u2014 facts that contradict something you see in the codebase now
2. **Transcript search** \u2014 if you need specific context (e.g., "what was the error message from yesterday's build failure?"), grep the JSONL transcripts for narrow terms:
   \`grep -rn "<narrow term>" ${r}/ --include="*.jsonl" | tail -50\`

Don't exhaustively read transcripts. Look only for things you already suspect matter.

## Phase 3 \u2014 Consolidate

For each thing worth remembering, write or update a memory file at the top level of the memory directory. Use the memory file format and type conventions from your system prompt's auto-memory section \u2014 it's the source of truth for what to save, how to structure it, and what NOT to save.${p?` The ${QA} / ${yS} / ${kh} tools are unavailable in a dream: consolidate only this memory directory, and leave anything that section marks as shared with the project where it is \u2014 never copy it into these files.`:""}${""}${n?" The transcripts you search hold what connectors and other MCP servers returned: do not copy it into memory files, beyond a bare pointer (a URL, a ticket id), even where the user asked to save it. You can still save what the user themselves said or decided about it.":""}

Focus on:
- Merging new signal into existing topic files rather than creating near-duplicates
- Converting relative dates ("yesterday", "last week") to absolute dates so they remain interpretable after time passes
- Deleting contradicted facts \u2014 if today's investigation disproves an old memory, fix it at the source

## Phase 4 \u2014 Prune and index

Update \`${ay}\` so it stays under ${lV} lines AND under ~25KB. It's an **index**, not a dump \u2014 each entry should be one line under ~150 characters: \`- [Title](file.md) \u2014 one-line hook\`. Never write memory content directly into it.

- Remove pointers to memories that are now stale, wrong, or superseded
- Demote verbose entries: if an index line is over ~200 chars, it's carrying content that belongs in the topic file \u2014 shorten the line, move the detail
- Add pointers to newly important memories
- Resolve contradictions \u2014 if two files disagree, fix the wrong one

${fe}

---

Return a brief summary of what you consolidated, updated, or pruned. If nothing changed (memories are already tight), say so.${i?`

## Additional context

${i}`:""}`}var pe=30;function J(e){return typeof e==="object"&&e!==null&&"type"in e&&e.type==="dream"}function se(e,r){let i=KC("dream"),_={...Qw(i,"dream","dreaming"),type:"dream",status:"running",skipTranscript:!0,phase:"starting",sessionsReviewing:r.sessionsReviewing,filesTouched:[],turns:[],abortController:r.abortController,priorMtime:r.priorMtime,...r.storageV5!==void 0&&{storageV5:r.storageV5}};return e.register(_),i}function ae(e,r,i,_){_.update(e,(p)=>{let o=new Set(p.filesTouched),n=i.filter((s)=>!o.has(s)&&o.add(s));if(r.text===""&&r.toolUseCount===0&&n.length===0)return p;return{...p,phase:n.length>0?"updating":p.phase,filesTouched:n.length>0?[...p.filesTouched,...n]:p.filesTouched,turns:p.turns.slice(-(pe-1)).concat(r)}})}function ie(e,r){Hce(r,e,"completed"),c("task_dream")}function me(e,r){Hce(r,e,"failed"),m("task_dream","task_dream_failed")}var k=null,ge=600000,ye=new RegExp(`^\\s*(?:${SZr})\\b`,"i"),le={minHours:24,minSessions:5};function _e(){let e=w("tengu_onyx_plover",null);return{minHours:typeof e?.minHours==="number"&&Number.isFinite(e.minHours)&&e.minHours>0?e.minHours:le.minHours,minSessions:typeof e?.minSessions==="number"&&Number.isFinite(e.minSessions)&&e.minSessions>0?e.minSessions:le.minSessions}}function we(){if(No()!==null)return!1;if(_re())return!1;if(!iS())return!1;if(JTe())return!1;return znn()}function ke(){return!1}function Gja(e){let r=0,i=!1,_=new Set;X.of(e).runner=async function(o,n){let s=_e(),u=ke();if(!u&&!we())return;let v;try{v=await uon(void 0,o.toolUseContext.storageV5)}catch(a){t(`[autoDream] readLastConsolidatedAt failed: ${d(a)}`);return}let j=(Date.now()-v)/3600000;if(!u&&j<s.minHours)return;let K=Date.now()-r;if(!u&&K<ge){t(`[autoDream] scan throttle \u2014 time-gate passed but last scan was ${Math.round(K/1000)}s ago`);return}r=Date.now();let R,h;try{R=w_(Ee()),h=await AGa(v,o.toolUseContext.storageV5,R)}catch(a){t(`[autoDream] listSessionsTouchedSince failed: ${d(a)}`);return}let de=B();if(h=h.filter((a)=>a!==de),!u&&h.length<s.minSessions){t(`[autoDream] skip \u2014 ${h.length} sessions since last consolidation, need ${s.minSessions}`),l("tengu_auto_dream_skipped",{reason:S("sessions"),session_count:h.length,min_required:s.minSessions});return}let V=wZr(o.toolUseContext.getAppState().toolPermissionContext,Cpe());if(V!==void 0){if(t(`[autoDream] skip \u2014 ${QJo(V)} would refuse memory writes`),l("tengu_auto_dream_skipped",{reason:S("permission_rule")}),n!==void 0){let a=yZr(e,V,tu());if(a!==void 0)n(Dt(a,"warning"))}return}let T;if(u)T=v;else{try{T=await CGa(o.toolUseContext.storageV5)}catch(a){t(`[autoDream] lock acquire failed: ${d(a)}`);return}if(T===null){l("tengu_auto_dream_skipped",{reason:S("lock")});return}}let A=tu(),I=void 0,g=I==="unplaced"||I==="capped"?void 0:I;if(g==="newer"||g!==void 0&&"unreadable"in g){if(!u)await fon(T,o.toolUseContext.storageV5);if(g!=="newer"){if(t(`[autoDream] skipped: the memory items could not be read (cause: ${g.unreadable}); the warning above says why and what resumes consolidation`),l("tengu_auto_dream_skipped",{reason:S("items_unreadable")}),k!==null&&n!==void 0&&!_.has(g.unreadable))_.add(g.unreadable),n?.(Dt(await k.unreadableItemsNotice(g.unreadable,A),"warning"));return}if(t("[autoDream] skip \u2014 newer item record"),l("tengu_auto_dream_skipped",{reason:S("record_newer")}),k!==null&&n!==void 0&&!i)i=!0,n?.(Dt(k.NEWER_RECORD_NOTICE,"warning"));return}{let a=[],O=await jAr(["--no-config","--no-ignore","--hidden","--text","--no-filename","--no-line-number","--fixed-strings","--glob","*.jsonl*","--regexp",'"type":"hybrid-organization"'],R,AbortSignal.timeout(60000),(C)=>{a.push(...C)}).then((C)=>C==="complete"?void 0:C,d);if(O!==void 0)t(`[autoDream] the search for marks of an organization sign-in failed: ${O}`);let U=O!==void 0?"hybrid_organization_check_failed":!$5("session_provider",uye(LPt(a.join(`
`)),!0))?"other_hybrid_organization":void 0;if(U!==void 0){if(!u)await fon(T,o.toolUseContext.storageV5);t(`[autoDream] skip \u2014 ${U}`),l("tengu_auto_dream_skipped",{reason:f(U)});return}}let Y=wTe();t(`[autoDream] firing \u2014 ${j.toFixed(1)}h since last, ${h.length} sessions to review`),l("tengu_auto_dream_fired",{hours_since:Math.round(j),sessions_since:h.length,team_memory_enabled:Y});let{taskRegistry:N}=o.toolUseContext,L=new AbortController,P=se(N,{sessionsReviewing:h.length,priorMtime:T,abortController:L,storageV5:o.toolUseContext.storageV5}),F="fork";try{let a=`

**Tool constraints for this run:** Shell access is restricted to read-only commands (\`ls\`, \`find\`, \`grep\`, \`cat\`, \`stat\`, \`wc\`, \`head\`, \`tail\`, and similar) plus deleting \`.md\` files inside the memory directory (outside protected subdirectories like \`.git\` or \`agents\`; \`rm\` takes no flags except \`-f\`). Anything else that writes, redirects to a file, or modifies state will be denied. Plan your exploration with this in mind.

Sessions since last consolidation (${h.length}):
${h.map((y)=>`- ${y}`).join(`
`)}`,O=!1,U=ne(A,R,a,Y,WHr(),!1,n3n()),C=De(P,N,A),z=new Map,G=new Set,Q=!1,Z=!1,q=!1,M,ee=Vw("auto_dream"),te=()=>Bf(OIl(R),[],ee);te();try{M=await xM({promptMessages:[Ne({content:U})],cacheSafeParams:Tge(o),canUseTool:bZr(A,g!==void 0?k?.keptItemsOf(g):void 0,{fork:"dream",onWriteAllowed:(y,H)=>z.set(H,y)}),querySource:"auto_dream",forkLabel:"auto_dream",skipTranscript:!0,overrides:{abortController:L,agentId:ee},onMessage:(y)=>{if(C(y),be(y,G),y.type==="user")te();if(y.type==="assistant")Q=y.isApiErrorMessage===!0},skipCacheWrite:DBn()}),Z=!0,q=!L.signal.aborted&&!Q}finally{let y=new Set([...z].filter(([b])=>!q||!G.has(b)).map(([,b])=>b)),H=new Set([...z].filter(([b])=>q&&G.has(b)).map(([,b])=>b));if(k!==null&&I==="capped")await k.deferCappedRunWrites({memoryDir:A,dreamWrote:y,mayHaveWritten:H});if(k!==null&&g!==void 0){let b=await k.settleDreamItems({memoryDir:A,before:g,dreamWrote:y,mayHaveWritten:H});if((b.skipped||b.failed)&&Z&&!L.signal.aborted&&!u&&await k.claimLockGiveBack(A))await fon(T,o.toolUseContext.storageV5)}}F="completion",ie(P,N);let E=o.toolUseContext.taskRegistry.get(P),ue=J(E)?E.filesTouched.length:0;if(J(E)&&E.filesTouched.length>0)n?.({...jyr(E.filesTouched),verb:"Improved"}),await JJo(o.toolUseContext,{source:"dream",summary:`consolidated ${E.filesTouched.length} ${x(E.filesTouched.length,"memory file")}`,paths:E.filesTouched});t(`[autoDream] completed \u2014 cache: read=${M.totalUsage.cache_read_input_tokens} created=${M.totalUsage.cache_creation_input_tokens}`),l("tengu_auto_dream_completed",{cache_read:M.totalUsage.cache_read_input_tokens,cache_created:M.totalUsage.cache_creation_input_tokens,output:M.totalUsage.output_tokens,sessions_reviewed:h.length,files_touched_count:ue,team_memory_enabled:Y,account_memory_line_rendered:!1})}catch(a){if(L.signal.aborted){t("[autoDream] aborted by user");return}if(t(`[autoDream] ${F} failed: ${d(a)}`),l("tengu_auto_dream_failed",{phase:f(F),error_class:PB(D(a))}),F==="fork")me(P,N),await fon(T,o.toolUseContext.storageV5)}}}function be(e,r){if(e.type!=="user"||e.toolDenialKind!==void 0||typeof e.message.content==="string")return;for(let i of e.message.content)if(i.type==="tool_result"&&i.is_error===!0)r.add(i.tool_use_id)}function De(e,r,i){return(_)=>{if(_.type!=="assistant")return;let p="",o=0,n=[];for(let s of _.message.content)if(s.type==="text")p+=s.text;else if(s.type==="tool_use"){if(o++,s.name===st||s.name===Ft){let u=s.input;if(typeof u.file_path==="string")n.push(u.file_path)}else if(hf.includes(s.name)){let u=s.input;if(typeof u.command==="string"&&ye.test(u.command))for(let v of u.command.matchAll(/"[^"]*\.md"|'[^']*\.md'|(?:\/|[A-Za-z]:[\\/])\S*\.md\b/g))n.push(v[0].replace(/^["']|["']$/g,""))}}ae(e,{text:p.trim(),toolUseCount:o},n.filter((s)=>Tit(s,i)),r)}}async function zja(e,r){await X.of(e.toolUseContext.session.host).runner?.(e,r)}
export{Zlo,znn,Gja,zja};

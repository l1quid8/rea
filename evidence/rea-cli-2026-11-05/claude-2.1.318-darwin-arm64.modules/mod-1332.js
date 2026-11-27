// @bun @bytecode
// (c) Anthropic PBC. All rights reserved. Use is subject to the Legal Agreements outlined here: https://code.claude.com/docs/en/legal-and-compliance.

// Version: 2.1.318
import{uDo}from"/$bunfs/root/chunk-363wfywp.js";import{lp}from"/$bunfs/root/chunk-sktwb66b.js";import{nb}from"/$bunfs/root/chunk-ecyypctx.js";import{pd}from"/$bunfs/root/chunk-0hhpn19t.js";import{ae}from"/$bunfs/root/chunk-6y108fxb.js";import{Fi}from"/$bunfs/root/chunk-7a2yp37r.js";import{Zn,rp}from"/$bunfs/root/chunk-9vtk14cn.js";import{Ga}from"/$bunfs/root/chunk-vwrk0vjp.js";import{Ay}from"/$bunfs/root/chunk-wv7b91vf.js";import{$A,Ya,Ie,_s}from"/$bunfs/root/chunk-0x9x817t.js";import{Jkt}from"/$bunfs/root/chunk-56swczar.js";import{ih}from"/$bunfs/root/chunk-f5ddgzr7.js";var w=/^\/btw\b/gi,A="_/btw can't run tools: any tool calls or tool output shown above were not executed and may not reflect your actual files or data. Ask in the main conversation to check._",E="(That answer wrote tool calls as text. Nothing was executed, so it is omitted here.)",b="_(This answer was cut off before it finished. Ask again to retry.)_",_="(That answer was cut off before it finished, so it is omitted here.)",k="[No result yet \u2014 this call is still in progress in the main conversation (running, awaiting approval, or queued)]";function fUr(s){let r=[],i=s.matchAll(w);for(let o of i)if(o.index!==void 0)r.push({start:o.index,end:o.index+o[0].length});return r}async function Kjt({question:s,cacheSafeParams:r,parentController:i,onRetry:o,threadHistory:a=!0,history:l,turnInProgress:t=!0,agentId:e}){let g=i?rp(i):Zn(),f=a?r.toolUseContext.session.btwHistory:null,M=(l??f?.exchanges.filter((n)=>n.agentId===e)??[]).flatMap((n)=>{let u=uDo(n.response)?E:n.response.endsWith(b)?_:n.response;return[Ie({content:n.question}),Ya({content:n.fallbackNotice?`\u26A0 ${n.fallbackNotice}

${u}`:u})]}),h=t?x(r.forkContextMessages):void 0;try{let n=await $A({promptMessages:[...h?[h]:[],...M,Ie({content:[{type:"text",text:`<system-reminder>This is a side question from the user. You must answer this question directly in a single response.

IMPORTANT CONTEXT:
- You are a separate, lightweight agent spawned to answer this one question
- The main agent is NOT interrupted - it continues working independently in the background
- You share the conversation context but are a completely separate instance
- Do NOT reference being interrupted or what you were "previously doing" - that framing is incorrect

CRITICAL CONSTRAINTS:
- You have NO tools available - you cannot read files, run commands, search, or take any actions
- Do NOT write tool calls or tool output as text (for example invoke or function_calls XML blocks) - nothing you write here is executed; if answering would need reading files, running commands, or searching, say that can't be checked from a side question and suggest asking in the main conversation
- This is a one-off response - there will be no follow-up turns
- You can ONLY provide information based on what you already know from the conversation context
- NEVER say things like "Let me try...", "I'll now...", "Let me check...", or promise to take any action
- If you don't know the answer, say so - do not offer to look it up or investigate

Simply answer the question with the information you have.</system-reminder>

`},{type:"text",text:s}]})],cacheSafeParams:r,canUseTool:async()=>({behavior:"deny",message:"Side questions cannot use tools",decisionReason:{type:"other",reason:"side_question"}}),querySource:"side_question",forkLabel:"side_question",maxTurns:1,skipCacheWrite:!0,skipTranscript:!0,overrides:{abortController:g},onMessage:o?(c)=>{if(T(c))o({retryAttempt:c.retryAttempt,maxRetries:c.maxRetries,retryInMs:c.retryInMs,status:c.error.status})}:void 0}),{live:u,notice:d}=Jkt(n.messages),{response:p,synthetic:m}=N(u),y=d&&{originalModel:d.originalModel,fallbackModel:d.fallbackModel,content:d.content};if(f&&p&&!m)f.append(s,p,y?.content,e);return{response:p,synthetic:m,usage:n.totalUsage,...y&&!m&&{refusalFallback:y}}}catch(n){if(n instanceof lp||g.signal.aborted)return{response:null,synthetic:!1,usage:ih,aborted:!0};throw n}}function x(s){let r=s.filter((t)=>!nb(t)),i=r.findLast((t)=>t.type==="assistant");if(!i)return;let o=new Set,a=[];for(let t of r)if(t.type==="user"&&Array.isArray(t.message.content)){for(let e of t.message.content)if(e.type==="tool_result")o.add(e.tool_use_id)}else if(t.type==="assistant"&&t.message.id===i.message.id){for(let e of t.message.content)if(e.type==="tool_use")a.push(e.id)}let l=a.filter((t)=>!o.has(t));if(l.length===0)return;return Ie({content:l.map((t)=>({type:"tool_result",tool_use_id:t,content:k})),isMeta:!0})}function N(s){let r=s.flatMap((e)=>e.type==="assistant"&&!e.isApiErrorMessage?e.message.content:[]),i=s.find((e)=>e.type==="assistant"&&e.isApiErrorMessage===!0),o=_s(r,`

`).trim();if(o){let e=[...uDo(o)?[A]:[],...i?[b]:[]];return{response:[o,...e].join(`

`),synthetic:!1}}let a=r.find((e)=>e.type==="tool_use");if(a)return{response:`(The model tried to call ${"name"in a&&!(ae()&&(Ga(a.name)||a.name===Fi&&Ay()))?a.name:"a tool"} instead of answering directly. Try rephrasing or ask in the main conversation.)`,synthetic:!0};let l=i?_s(i.message.content,`

`).trim():"";if(l)return{response:`(API error: ${l.startsWith(`${pd}: `)?l.slice(pd.length+2):l})`,synthetic:!0};let t=s.find(T);if(t)return{response:`(API error: ${t.error.formatted})`,synthetic:!0};return{response:null,synthetic:!1}}function T(s){return s.type==="system"&&"subtype"in s&&s.subtype==="api_error"}
export{fUr,Kjt};

// @bun @bytecode
// (c) Anthropic PBC. All rights reserved. Use is subject to the Legal Agreements outlined here: https://code.claude.com/docs/en/legal-and-compliance.

// Version: 2.1.332
import{He,mi}from"/$bunfs/root/chunk-h5r42mbr.js";import{vf,AB,Ke,wno,DPa}from"/$bunfs/root/chunk-bhankhfx.js";import{bu,Ja,xn,w,zt,iYt}from"/$bunfs/root/chunk-0sar3p2s.js";import{hg,ibe}from"/$bunfs/root/chunk-gsfsf27m.js";import{s}from"/$bunfs/root/chunk-e49737k9.js";import{t}from"/$bunfs/root/chunk-7f9wwz2z.js";import{yNt}from"/$bunfs/root/chunk-b1veg6gh.js";import{jm,Ij,kf}from"/$bunfs/root/chunk-d3eg5azc.js";import{O6r}from"/$bunfs/root/chunk-hbrwk192.js";import{Wh}from"/$bunfs/root/chunk-fa9bfc1w.js";import{lSa,Koe}from"/$bunfs/root/chunk-bvxf13mq.js";import{be}from"/$bunfs/root/chunk-mv82w4aa.js";import{Ek}from"/$bunfs/root/chunk-2zpkqm46.js";import{_3e,QGr,iCn}from"/$bunfs/root/chunk-e3hksk7s.js";import{ol}from"/$bunfs/root/chunk-2jw39vxt.js";import{t_}from"/$bunfs/root/chunk-1zacbvba.js";import{xfe,zDr}from"/$bunfs/root/chunk-76vnne5e.js";import{ko}from"/$bunfs/root/chunk-ch5s16jr.js";import{E}from"/$bunfs/root/chunk-vp0h7dqq.js";var d="force";function GDr(){try{if(Ek())return!1;if(be()!=="firstParty")return!1;let e=Koe("ENABLE_TOOL_SEARCH");if(e===d)return!0;if(lSa()!==d)return!1;if(He(Koe("CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS")))return!1;return e===void 0||!b(e)}catch(e){return t(`isToolSearchForceOverride: settings read failed: ${e}`,{level:"error"}),!1}}function b(e){if(e.startsWith("auto:")){let o=hg(e.slice(5));return!isNaN(o)&&o>=100}return mi(e)}function sZi(){return!Ja()&&xfe()}function iZi(){try{return Ek()&&!s.CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS&&!wno()&&_3e("allow_tool_search")===!0&&QGr()&&sZi()&&(t_()==="hosted_worker"?!Wh()&&Ij():t_()==="none"&&!s.CLAUDE_CODE_REMOTE)}catch(e){return t(`isToolSearchAllowedUnderCompliance: ${e}`,{level:"error"}),!1}}function uNs(){let e=iCn(),o=Ek()||(wno()||e&&!O6r())&&zDr();if(o)DPa();return o}function kLo(){return uNs()?!iZi():s.CLAUDE_CODE_DISABLE_EXPERIMENTAL_BETAS&&!GDr()}var T='ToolSearch with query "select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__tabs_close_mcp"'.replace(/"$/,',mcp__claude-in-chrome__browser_batch"');function p(e){return e.replace('ToolSearch with query "select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__tabs_close_mcp"',T)}var _="Add task-specific tools to the same call when the task obviously needs them: read_console_messages / read_network_requests for debugging, form_input for forms, gif_creator for recordings, javascript_tool for page scripting.",m=`# Claude in Chrome browser automation

You have access to browser automation tools (mcp__claude-in-chrome__*) for interacting with web pages in Chrome. Follow these guidelines for effective browser automation.`,S=`## Loading deferred tools

If the mcp__claude-in-chrome__* tools are deferred (must be loaded via ToolSearch before use), load every tool you expect to need in ONE ToolSearch call \u2014 the select query accepts a comma-separated list \u2014 never one call per tool. Start with the core set:

${'ToolSearch with query "select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__tabs_close_mcp"'}

${_}`,h=`## GIF recording

When performing multi-step browser interactions that the user may want to review or share, use mcp__claude-in-chrome__gif_creator to record them.

You must ALWAYS:
* Capture extra frames before and after taking actions to ensure smooth playback
* Name the file meaningfully to help the user identify it later (e.g., "login_process.gif")

## Console log debugging

You can use mcp__claude-in-chrome__read_console_messages to read console output. Console output may be verbose. If you are looking for specific log entries, use the 'pattern' parameter with a regex-compatible pattern. This filters results efficiently and avoids overwhelming output. For example, use pattern: "[MyApp]" to filter for application-specific logs rather than reading all console output.

## Alerts and dialogs

IMPORTANT: Do not trigger JavaScript alerts, confirms, prompts, or browser modal dialogs through your actions. These browser dialogs block all further browser events and will prevent the extension from receiving any subsequent commands. Instead, when possible, use console.log for debugging and then use the mcp__claude-in-chrome__read_console_messages tool to read those log messages. If a page has dialog-triggering elements:
1. Avoid clicking buttons or links that may trigger alerts (e.g., "Delete" buttons with confirmation dialogs)
2. If you must interact with such elements, warn the user first that this may interrupt the session
3. Use mcp__claude-in-chrome__javascript_tool to check for and dismiss any existing dialogs before proceeding

If you accidentally trigger a dialog and lose responsiveness, inform the user they need to manually dismiss it in the browser.

## Avoid rabbit holes and loops

When using browser automation tools, stay focused on the specific task. If you encounter any of the following, stop and ask the user for guidance:
- Unexpected complexity or tangential browser exploration
- Browser tool calls failing or returning errors after 2-3 attempts
- No response from the browser extension
- Page elements not responding to clicks or input
- Pages not loading or timing out
- Unable to complete the browser task despite multiple approaches

Explain what you attempted, what went wrong, and ask how the user would like to proceed. Do not keep retrying the same failing browser action or explore unrelated pages without checking in first.

## Tab context and session startup

IMPORTANT: At the start of each browser automation session, call mcp__claude-in-chrome__tabs_context_mcp first to get information about the user's current browser tabs. Use this context to understand what the user might want to work with before creating new tabs.

Never reuse tab IDs from a previous/other session. Follow these guidelines:
1. Only reuse an existing tab if the user explicitly asks to work with it
2. Otherwise, create a new tab with mcp__claude-in-chrome__tabs_create_mcp
3. If a tool returns an error indicating the tab doesn't exist or is invalid, call tabs_context_mcp to get fresh tab IDs
4. When a tab is closed by the user or a navigation error occurs, call tabs_context_mcp to see what tabs are available`,y=`${m}

${S}

${h}`,O=`${m}

${h}`,ojl=`**IMPORTANT: If the Chrome browser tools are deferred (must be loaded via ToolSearch before use), load them with ToolSearch before calling them, and batch every tool you expect to need into ONE ToolSearch call (the select query accepts a comma-separated list). Do NOT load tools one at a time; each separate ToolSearch call wastes a full round-trip.**

Start a browser task whose tools are not yet loaded with a single call loading the core set:

ToolSearch with query "select:mcp__claude-in-chrome__tabs_context_mcp,mcp__claude-in-chrome__navigate,mcp__claude-in-chrome__computer,mcp__claude-in-chrome__read_page,mcp__claude-in-chrome__tabs_create_mcp,mcp__claude-in-chrome__tabs_close_mcp"

${_} Only issue a second ToolSearch if the task later needs a tool you did not anticipate.`;function M3t(e){return e?y:O}function fNs(e,o){let r=/^claude-([a-z]+)-(\d+(?:-\d+)*)$/.exec(e),n=r?.[1],a=r?.[2];if(!n||!a)return!1;let l=o.find(([i])=>i===n)?.[1];if(!l)return!1;let u=a.split("-").map(Number);for(let i=0;i<Math.max(u.length,l.length);i++){let f=(u[i]??0)-(l[i]??0);if(f!==0)return f>0}return!0}function aZi(e){if(!e.startsWith("auto:"))return null;let o=e.slice(5),r=hg(o);if(isNaN(r))return t(`Invalid ENABLE_TOOL_SEARCH value "${e}": expected auto:N where N is a number.`),null;return Math.max(0,Math.min(100,r))}function C(e){if(!e)return!1;return e==="auto"||e.startsWith("auto:")}function vne(){if(kLo())return"standard";if(GDr())return"tst";let e=process.env.ENABLE_TOOL_SEARCH,o=e?aZi(e):null;if(o===0)return"tst";if(o===100)return"standard";if(C(e))return"tst-auto";if(He(e))return"tst";if(mi(e))return"standard";return"tst"}var A=["claude-3-opus","claude-3-sonnet","claude-3-haiku","claude-3-5-sonnet","claude-3-5-haiku","claude-3-7-sonnet"],R=[["opus",[4,5]],["sonnet",[4,5]],["haiku",[4,5]]];function a1e(e){if(be()!=="vertex")return!1;let o=ko(e).replace(/[@-]\d{8}$/,"");if(/^claude-3(-|$)/.test(o))return!0;return/^claude-(opus|sonnet|haiku)-\d/.test(o)&&!fNs(o,R)}function x(){try{let e=w("tengu_tool_search_unsupported_models",null);if(Array.isArray(e))return e}catch{}return A}var c=[];function L(e){if(!E(e))return e;let o=vf(),r=o!==void 0?o:AB();if(typeof r==="string"){let n=r.toLowerCase();for(let a of Object.keys(e))if(a!=="*"&&a.length>0&&n.includes(a.toLowerCase()))return e[a]}return e["*"]}function pD(){let e=new Set;try{let o=L(w("tengu_non_deferrable_builtins",null));if(Array.isArray(o)){for(let r of o)if(typeof r==="string")e.add(r)}}catch{}try{let o=iYt("non_deferrable_builtins");if(Array.isArray(o)){for(let r of o)if(typeof r==="string")e.add(r)}}catch{}if(e.size===0)return c;return[...e]}function rjl(){return zt("tengu_shiny_stardust",!1)}var g=new Map,lZi=400;function ELo(){let e=zt("tengu_snug_nautilus",null);if(typeof e!=="object"||e===null||!("whenToUse"in e)||e.whenToUse!==!0)return{whenToUse:!1,defer:c,sentences:g};return{whenToUse:!0,defer:"defer"in e&&Array.isArray(e.defer)?e.defer.filter((o)=>typeof o==="string"):c,sentences:"sentences"in e&&typeof e.sentences==="object"&&e.sentences!==null?new Map(Object.entries(e.sentences).flatMap(([o,r])=>{let n=yNt(r);return n!==null&&n.length<=lZi?[[o,n]]:[]})):g}}var v="tengu_drifting_heron";function sjl(){return zt(v,!0)!==!1}function ijl(e){return Ke()&&e(vf())}var N="tengu_fancy_milner";function pNs(){return bu()&&zt(N,!0)!==!1}function H3t(e){let o=e.toLowerCase(),r=x();for(let n of r)if(o.includes(n.toLowerCase()))return!1;return!0}function RTe(e){if(H3t(e))return!0;let o=w("tengu_swift_pelican",null);return be()==="firstParty"&&Array.isArray(o)&&ibe(e,o)}function yet(e){let o=p(e);return o!==e&&zt("tengu_tranquil_starlight",!1)?o:e}function tS(){let e=vne();if(e==="standard"){if(ol().claim("tool_search_optimistic_decision"))t(`[ToolSearch:optimistic] mode=${e}, ENABLE_TOOL_SEARCH=${s.ENABLE_TOOL_SEARCH}, result=false`);return!1}if(ol().claim("tool_search_optimistic_decision"))t(`[ToolSearch:optimistic] mode=${e}, ENABLE_TOOL_SEARCH=${s.ENABLE_TOOL_SEARCH}, result=true`);return!0}function mNs(){return w("tengu_surface_failed_mcp_servers",!0)}function GPt(){let e=s.CLAUDE_CODE_SORTED_OTTER;if(e!==void 0)return e;return w("tengu_sorted_otter",!1)}function ajl(){let{value:e,source:o}=xn("tengu_precious_koala","off"),r=typeof e==="string"?e.trim().toLowerCase():e,n=jm();return{inForce:r==="everywhere"||r==="hosted"&&n,flagSource:o,coworkSurface:n}}function ljl(){return w("tengu_modular_marble",!1)===!0}function djl(){return kf()&&w("tengu_sunny_perlis",!1)===!0}
export{GDr,sZi,iZi,uNs,kLo,ojl,M3t,fNs,aZi,vne,a1e,pD,rjl,lZi,ELo,sjl,ijl,pNs,H3t,RTe,yet,tS,mNs,GPt,ajl,ljl,djl};

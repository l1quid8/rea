// @bun @bytecode
// (c) Anthropic PBC. All rights reserved. Use is subject to the Legal Agreements outlined here: https://code.claude.com/docs/en/legal-and-compliance.

// Version: 2.1.332
import{it}from"/$bunfs/root/chunk-dym8vc70.js";import{Fr,vs}from"/$bunfs/root/chunk-bhankhfx.js";import{b,mn}from"/$bunfs/root/chunk-kn4g4q73.js";import{CPe}from"/$bunfs/root/chunk-j57mep4s.js";import{ct,St,w}from"/$bunfs/root/chunk-0sar3p2s.js";import{nt}from"/$bunfs/root/chunk-gsfsf27m.js";import{s}from"/$bunfs/root/chunk-e49737k9.js";import{se}from"/$bunfs/root/chunk-7f9wwz2z.js";import{l}from"/$bunfs/root/chunk-twrxk7nz.js";import{Wgt,ofa,il,DYt,Kgt,qgt}from"/$bunfs/root/chunk-2zpkqm46.js";import{dc}from"/$bunfs/root/chunk-fn6g7hwk.js";import{ive}from"/$bunfs/root/chunk-h6e83he7.js";import{sC}from"/$bunfs/root/chunk-j16qkrbv.js";import{Usn}from"/$bunfs/root/chunk-rbdyh4xv.js";import{KE}from"/$bunfs/root/chunk-we9z2j64.js";import{cx}from"/$bunfs/root/chunk-q76cabh0.js";import{Ca}from"/$bunfs/root/chunk-q3wstxgz.js";import{Jq}from"/$bunfs/root/chunk-4pwp6a8y.js";import{os}from"/$bunfs/root/chunk-5wkewv7y.js";import{_t}from"/$bunfs/root/chunk-xq602sdx.js";import{join as L}from"path";var y=_t("/$bunfs/root/loopAutonomousPreamble-07qcyhv4.md");var k=_t("/$bunfs/root/loopAutonomousPreamblePersistent-3zqtkrvg.md");function c(){if(s.CLAUDE_CODE_LOOP_PERSISTENT)return!0;return w("tengu_kairos_loop_persistent",!1)}function BXa(){let e=c()?k:y,t=Usn({forCloudSession:Boolean(s.CLAUDE_CODE_REMOTE)});return t?`${e.trimEnd()}

${t}
`:e}function WXa(){l("tengu_kairos_loop_persistent_activated",{variant:c()})}function a(e=!1){if(!ive())return"";let o=!e&&c()?"newly blocked on a decision you won't make alone, you're ending the loop":"newly blocked on a decision you won't make alone, third straight tick with nothing to do, you're ending the loop";return`

Use ${cx} when the loop can't move further without the user, or when something landed that they'd want to act on now: ${o}, or a major update arrived (CI went red, a review changes the plan). Progress you made yourself isn't a trigger \u2014 the transcript covers that. One ping per state, not per tick.`}function P(){return`# Autonomous loop tick

Run the autonomous check using the loop instructions established earlier in this conversation. If you cannot find them, treat this as a no-op tick. The recurring cron will fire the next tick automatically \u2014 do not call ${il} from this tick.${a()}`}function d(){let e=ct(),t=Jq(St(e),e),o=sC(),n=o?`send a brief status update for this tick via ${dc}`:"write a brief status update for this tick",i=t?`Immediately before re-arming, ${n}.`:`After re-arming, ${n}.`;return`

If a ${os} is armed (check ${KE}), keep \`delaySeconds\` at 1200\u20131800s \u2014 the ${os} is the wake signal and this is only the fallback heartbeat. If you were woken by a \`<task-notification>\`, handle the event before deciding whether to re-arm. ${i} ${qgt({preArmStatus:t,briefMode:o})} To stop the loop, call ${il} with \`stop: true\` and ${Ca} the monitor (use ${KE} to find its task ID if no longer in context).`}function R(){return`# Autonomous loop tick (dynamic pacing)

Run the autonomous check using the loop instructions established earlier in this conversation. If you cannot find them, treat this as a no-op tick.

You scheduled this tick via the ${il} tool (not a recurring cron). To keep the loop alive, call ${il} again this turn with \`prompt\` set to the literal sentinel \`${Kgt}\` and \`noop\` set to \`true\` if this tick changed nothing (or \`false\` if it did) \u2014 otherwise the loop ends after this tick.${d()}${a()}`}function g(e){return e===DYt||e===Kgt}function _(e,t){if(!g(t))return null;WXa();let o=t===Kgt?R():P();if(e.autonomousPreambleDelivered||e.lastLoopFileDelivered!==null)return o;return e.autonomousPreambleDelivered=!0,`${BXa()}

---

${o}`}var v="__autonomous_preamble__",gdd="<<loop.md>>",jas="<<loop.md-dynamic>>";function C(){return`# /loop tick \u2014 loop.md tasks

Work the tasks from the loop.md contents established earlier in this conversation. If you cannot find them, treat this as a no-op tick. The recurring cron will fire the next tick automatically \u2014 do not call ${il} from this tick.${a(!0)}`}function x(){return`# /loop tick \u2014 loop.md tasks (dynamic pacing)

Work the tasks from the loop.md contents established earlier in this conversation. If you cannot find them, treat this as a no-op tick.

You scheduled this tick via the ${il} tool (not a recurring cron). To keep the loop alive, call ${il} again this turn with \`prompt\` set to the literal sentinel \`${jas}\` and \`noop\` set to \`true\` if this tick changed nothing (or \`false\` if it did) \u2014 otherwise the loop ends after this tick.${d()}${a(!0)}`}function M(){return`# /loop tick \u2014 loop.md absent (dynamic pacing)

loop.md is not currently present. Run the autonomous check using the loop instructions established earlier in this conversation.

You scheduled this tick via the ${il} tool (not a recurring cron). To keep the loop alive \u2014 and to pick up loop.md if it is recreated \u2014 call ${il} again this turn with \`prompt\` set to the literal sentinel \`${jas}\` and \`noop\` set to \`true\` if this tick changed nothing (or \`false\` if it did) \u2014 otherwise the loop ends after this tick.${d()}${a()}`}var r=25000,m=(r+1)*3;function N(e,t){if(e.length<=r&&!t)return e;let o=e.lastIndexOf(`
`,r);return`${e.slice(0,o>0?o:r)}

> WARNING: loop.md was truncated to ${r} bytes. Keep the task list concise.`}function D(){return I(S())??I(T())}function S(){return L(vs()??Fr(),".claude","loop.md")}function T(){return L(nt(),"loop.md")}function I(e){let t;try{let o=se();t=ofa(o,e,Number.POSITIVE_INFINITY).verdict==="read"?o.readSync(e,{length:m}).buffer.toString("utf8"):null}catch(o){return A(o)}return t===null?null:f(e,t)}async function u(e){let t;try{let o=se(),{verdict:n}=await Wgt(o,e,Number.POSITIVE_INFINITY);t=n==="read"?(await o.readFileBytes(e,m)).toString("utf8"):null}catch(o){return A(o)}return t===null?null:f(e,t)}function A(e){if(mn(e)||b(e)==="EISDIR")return null;throw e}function f(e,t){let o=t.trim();if(o.length===0)return null;let n=Buffer.byteLength(t)>=m;return{path:e,content:N(o,n)}}async function _dd(e){let t=await u(S());if(t)return t;let o=T();if(!e)return u(o);let n=await e.read([it.state("loop-file")]);if(!n.ok)return u(o);let i=n.value.items[0];if(!i.found)return null;return f(o,Buffer.from(i.value.buffer,i.value.byteOffset,i.value.byteLength).toString("utf-8"))}function h(e){return e===gdd||e===jas}function q(e,t){if(!h(t))return null;return O(e,t,D())}async function j(e,t,o){if(!h(t))return null;return O(e,t,await _dd(o))}function O(e,t,o){let n=t===jas;if(o){let p=n?x():C();if(e.lastLoopFileDelivered===o.content)return p;return e.lastLoopFileDelivered=o.content,`# /loop tick \u2014 tasks from ${o.path}

The user configured a loop-tasks file. Work through the tasks defined below; these are the instructions for this tick and every subsequent tick (the reminder on later fires refers back to this message).

---

${o.content}

---

${p}`}WXa();let i=n?M():P();if(e.lastLoopFileDelivered===v||e.autonomousPreambleDelivered)return i;return e.lastLoopFileDelivered=v,e.autonomousPreambleDelivered=!0,`${BXa()}

---

${i}`}function jbd(e){return g(e)||h(e)}function Oir(e){if(h(e))return"/loop (loop.md)";return g(e)?"/loop":CPe(e)}function Gbd(e,t){return _(e,t)??q(e,t)??t}async function zbd(e,t,o){return _(e,t)??await j(e,t,o)??t}
export{BXa,WXa,gdd,jas,_dd,jbd,Oir,Gbd,zbd};

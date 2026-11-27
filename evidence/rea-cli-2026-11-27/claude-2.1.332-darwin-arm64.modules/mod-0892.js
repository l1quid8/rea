// @bun @bytecode
// (c) Anthropic PBC. All rights reserved. Use is subject to the Legal Agreements outlined here: https://code.claude.com/docs/en/legal-and-compliance.

// Version: 2.1.332
import{x}from"/$bunfs/root/chunk-rtrpjy8e.js";import{Bj,V}from"/$bunfs/root/chunk-bhankhfx.js";import{w,zt}from"/$bunfs/root/chunk-0sar3p2s.js";import{s}from"/$bunfs/root/chunk-e49737k9.js";import{MR}from"/$bunfs/root/chunk-d3eg5azc.js";import{On}from"/$bunfs/root/chunk-0dhtd7pr.js";import{DS,NIt,Jfe}from"/$bunfs/root/chunk-x08a3v8x.js";import{Wp}from"/$bunfs/root/chunk-xtd01xtk.js";import{xl}from"/$bunfs/root/chunk-ykzk90bn.js";import{cx}from"/$bunfs/root/chunk-q76cabh0.js";import{os}from"/$bunfs/root/chunk-5wkewv7y.js";import{ke}from"/$bunfs/root/chunk-dt06c7wh.js";var iC="Yield",nmn=`To wait on background work, call ${iC}.`,PCl="The wait has ended. The line after this result says why.",ICl="none of your background work is running. If you have nothing left to do, end your turn.",Kvr="something arrived; it follows this line.",MCl="a message arrived. If it follows this line, deal with it as you judge right, then end your turn rather than waiting again: a reply before another wait may not be shown to the person. If it doesn't follow, end your turn and it reaches you then.",HCl="the wait was interrupted.",DCl="an earlier call to this tool in this reply already waited.",LCl="something is queued for the end of your turn. It is handled once you end your turn.",qvr="a scheduled prompt is due. It starts a new turn once you end this one.",NCl="a message is waiting for you. If it doesn't follow this line, it reaches you once you end your turn.";function c(e){if(e<1000)return"Resumed at once";let t=Math.round(e/1000);if(t<120)return`Resumed after ${t} ${x(t,"second")}`;return`Resumed after ${Math.round(t/60)} minutes`}function FCl(e,t){return`${c(t)}: ${e}`}var $Cl="Pause until one of your asynchronous tools reports something. Call it only when you have no other work. You resume as soon as a report or a message arrives (shown after the line that follows this call's result, before your next reply, unless that line says it waits for the end of your turn), at once if none of your asynchronous tools has anything under way that could produce a report, or when a tool you are waiting on reaches its own time limit. Also resumes shortly before the prompt cache would expire, with a line saying how many tasks are still running; call it again to keep waiting.";var PRt=300000,BAo=3600000,i=1800000,d=600000;function FJe(){return Bj()||V()?d:i}function IRt(){return V()&&Wp().backgroundWaitAfterReplyMinutes===0}var m="[Monitor timed out \u2014 re-arm if needed.]";function APe(){return V()||zt("tengu_breezy_crescent",!0)}function Q6t(e){return`${Math.round(e/60000)} minutes`}function UCl(e,t){if(t)return{timeout_ms:Math.min(e.timeout_ms,FJe()),persistent:!1};let o=e.persistent===!0;if(!s.CLAUDE_CODE_REMOTE)return{timeout_ms:e.timeout_ms,persistent:o};return{timeout_ms:o?i:Math.min(e.timeout_ms,i),persistent:!1}}function IAs(e,t,o,n){let r=t===0&&n?`Its command wrote to stderr, which isn't delivered as events and may mean it failed: see \`${n}\`. `:"";if(!o){let u=r?`Monitor timed out with no events delivered. ${r}`:"Monitor timed out. ";if(DS())return`[${u}Re-arm it only if you have more to do before you reply; a few minutes after your reply a new watch is likely stopped, so tell the user what to check instead.]`;return r?`[${u}Re-arm if needed.]`:m}let a=On(e,{hideTrailingZeros:!0}),l=IRt()?"Re-arm it only if you have more to do before you reply; after your reply a new watch may stop within a minute, so tell the user what to check instead":DS()?"Re-arm it only if you have more to do before you reply; a few minutes after your reply a new watch is likely stopped, so tell the user what to check instead":"Re-arm it if you still need the watch";if(t===0)return`[Monitor expired after ${a} with no events delivered. ${r}${l} \u2014 and widen the filter if silence was unexpected.]`;return`[Monitor expired after ${a} with ${t} ${x(t,"event")} delivered. ${l}.]`}var f="<routine_summary>";function Z6t(){return w("tengu_kairos_push_notifications",!1)}function Yvr(){return w("tengu_kairos_input_needed_push",!1)}function ive(){return Z6t()&&xl("agentPushNotifEnabled",!1).value}var BCl="Send a notification to the user via their terminal and, when Remote Control is connected, also push to their mobile device",h=`This tool sends a desktop notification in the user's terminal. If Remote Control is connected, it also pushes to their phone. Either way, it pulls their attention from whatever they're doing \u2014 a meeting, another task, dinner \u2014 to this session. That's the cost. The benefit is they learn something now that they'd want to know now: a long task finished while they were away, a build is ready, you've hit something that needs their decision before you can continue.

Because a notification they didn't need is annoying in a way that accumulates, err toward not sending one. Don't notify for routine progress, or to announce you've answered something they asked seconds ago and are clearly still watching, or when a quick task completes. Notify when there's a real chance they've walked away and there's something worth coming back for \u2014 or when they've explicitly asked you to notify them.

Keep the message under 200 characters, one line, no markdown. Lead with what they'd act on \u2014 "build failed: 2 auth tests" tells them more than "task done" and more than a status dump.

When the user is actively at the terminal, your output already reaches them \u2014 a notification on top of it would be a duplicate, so the tool skips it and says so. A "not sent" result is expected and only ever about this one notification: it was redundant, turned off, or had nowhere to go.`,p=`

This is a scheduled task run \u2014 the notification is how the run reaches its owner. Wrap the message in ${f} tags: the first sentence becomes the phone banner, the full text becomes the email body.`;function WCl(){return MR()?h+p:h}function zji(){return ive()?`

When an event lands that the user would want to act on now \u2014 an error appeared, the status they were waiting on flipped \u2014 send a ${cx}. Not every event is worth a push; the ones that change what they'd do next are.`:""}function Vji(e=!1){let t=Jfe()||IRt()||DS(),o='- **One** ("tell me when the server is ready / the build finishes") \u2192 '+(t?'run the command in the **foreground with Bash**, exiting when the condition is true, e.g. `until grep -q "Ready in" dev.log; do sleep 0.5; done`.':'use **Bash with `run_in_background`** and a command that exits when the condition is true, e.g. `until grep -q "Ready in" dev.log; do sleep 0.5; done`. You get a single completion notification when it exits.'),n=t?"use a foreground Bash `until` loop instead":"use Bash `run_in_background` with an `until` loop instead (one notification, ends in seconds)";return`Start a background monitor that streams events from a long-running script. Each stdout line is an event \u2014 you keep working and notifications arrive in the chat. Events arrive on their own schedule and are not replies from the user, even if one lands while you're waiting for the user to answer a question.${IRt()?` ${y}`:V()?` ${g}`:DS()?` ${_} ${NIt()?`To wait past your reply, have a background agent wait with foreground ${ke} commands, or tell the user what to check and when.`:"For anything longer, tell the user what to check and when."}`:""}

Pick by how many notifications you need:
${o}
${IRt()||DS()?`- **One per occurrence, while you work on this turn** ("show each ERROR line in the dev server's log while you try the change") \u2192 ${os} with an unbounded command (\`tail -f\`, \`inotifywait -m\`, \`while true\`).
- **One per occurrence, until a known end, while you work on this turn** ("show each test file's result as the suite you just started runs, stop when it ends") \u2192 ${os} with a command that emits lines and then exits.`:`- **One per occurrence, ${APe()?"until the monitor expires (re-arm to continue)":"indefinitely"}** ("tell me every time an ERROR line appears") \u2192 Monitor with an unbounded command (\`tail -f\`, \`inotifywait -m\`, \`while true\`).
- **One per occurrence, until a known end** ("emit each CI step result, stop when the run completes") \u2192 Monitor with a command that emits lines and then exits.`}

Your script's stdout is the event stream. Each line becomes a notification. Exit ends the watch.${e?` ${os} tells you when something happens; ${iC} is how you wait for it.`:""}

  # Each matching log line is an event
  tail -f /var/log/app.log | grep --line-buffered "ERROR"

  # Each file change is an event
  inotifywait -m -q --format '%e %f' /watched/dir

  # Poll GitHub for new PR comments and emit one line per new comment
  last=$(date -u +%Y-%m-%dT%H:%M:%SZ)
  while true; do
    now=$(date -u +%Y-%m-%dT%H:%M:%SZ)
    gh api "repos/owner/repo/issues/123/comments?since=$last" --jq '.[] | "\\(.user.login): \\(.body)"'
    last=$now; sleep 30
  done

  # Node script that emits events as they arrive (e.g. WebSocket listener)
  node watch-for-events.js

  # Per-occurrence with a natural end: emit each CI check as it lands, exit when the run completes
  prev=""
  while true; do
    s=$(gh pr checks 123 --json name,bucket)
    cur=$(jq -r '.[] | select(.bucket!="pending") | "\\(.name): \\(.bucket)"' <<<"$s" | sort)
    comm -13 <(echo "$prev") <(echo "$cur")
    prev=$cur
    jq -e 'all(.bucket!="pending")' <<<"$s" >/dev/null && break
    sleep 30
  done

**Don't use an unbounded command for a single notification.** \`tail -f\`, \`inotifywait -m\`, and \`while true\` never exit on their own, so the monitor stays armed until timeout even after the event has fired. For "tell me when X is ready," ${n}. Note that \`tail -f log | grep -m 1 ...\` does *not* fix this: if the log goes quiet after the match, \`tail\` never receives SIGPIPE and the pipeline hangs anyway.

**Script quality:**
- Every pipe stage must flush per line or matches sit in its buffer unseen: \`grep\` needs \`--line-buffered\`, \`awk\` needs \`fflush()\`. \`head\` cannot flush at all \u2014 \`| head -N\` delivers nothing until N matches accumulate, then ends the stream.
- In poll loops, handle transient failures (\`curl ... || true\`) \u2014 one failed request shouldn't kill the monitor.
- Poll intervals: 30s+ for remote APIs (rate limits), 0.5-1s for local checks.
- Write a specific \`description\` \u2014 it appears in every notification ("errors in deploy.log" not "watching logs").
- Only stdout is the event stream. Stderr goes to the output file (readable via Read) but does not trigger notifications \u2014 for a command you run directly (e.g. \`python train.py 2>&1 | grep --line-buffered ...\`), merge stderr with \`2>&1\` so its failures reach your filter. (No effect on \`tail -f\` of an existing log \u2014 that file only contains what its writer redirected.)

**Coverage \u2014 silence is not success.** When watching a job or process for an outcome, your filter must match every terminal state, not just the happy path. A monitor that greps only for the success marker stays silent through a crashloop, a hung process, or an unexpected exit \u2014 and silence looks identical to "still running." Before arming, ask: *if this process crashed right now, would my filter emit anything?* If not, widen it.

  # Wrong \u2014 silent on crash, hang, or any non-success exit
  tail -f run.log | grep --line-buffered "elapsed_steps="

  # Right \u2014 one alternation covering progress + the failure signatures you'd act on
  tail -f run.log | grep -E --line-buffered "elapsed_steps=|Traceback|Error|FAILED|assert|Killed|OOM"

For poll loops checking job state, emit on every terminal status (\`succeeded|failed|cancelled|timeout\`), not just success. If you cannot confidently enumerate the failure signatures, broaden the grep alternation rather than narrow it \u2014 some extra noise is better than missing a crashloop.

**Output volume**: Every stdout line is a conversation message, so the filter should be selective \u2014 but selective means "the lines you'd act on," not "only good news." Never pipe raw logs; filter to exactly the success and failure signals you care about. Monitors that produce too many events are automatically stopped; restart with a tighter filter if this happens.

Stdout lines within 200ms are batched into a single notification, so multiline output from a single event groups naturally.

The script runs in the same shell environment as Bash. Exit ends the watch (exit code is reported). ${b()} Use TaskStop to cancel early.`}var y=`In this session a monitor can be counted on only while you are working. After your reply it may stop at any time, often within a minute, and you are told so with the user's next message. To wait for one thing before you answer, run a foreground ${ke} command that exits when it happens; for anything longer, tell the user what to check and when.`,g="In this session a monitor goes on after your reply, but only a few can be started between the user's messages, and a restart of the server behind this session ends one with no notice until the user writes again.",_=`In this session a monitor can be counted on only while you are working: a few minutes after your reply it is likely stopped along with every other process left running here, and you may hear nothing more from it, not even that it stopped, until the user writes again. To wait for one thing before you answer, run a foreground ${ke} command that exits when it happens.`;function b(){if(IRt())return`Every monitor expires after \`timeout_ms\` (default ${Q6t(PRt)}, at most ${Q6t(FJe())}): it is killed and you get one notice with the event count. If it stops after your reply and before it expires, you learn only that it stopped, with the user's next message.`;if(DS())return`${APe()?`Every monitor expires after \`timeout_ms\` (default ${Q6t(PRt)}, at most ${Q6t(FJe())}): it is killed and you get one notice with the event count.`:"Timeout \u2192 killed."} Any monitor is also likely stopped a few minutes after your reply, and you may hear nothing of that until the user writes again.`;return APe()?`Every monitor expires after \`timeout_ms\` (default ${Q6t(PRt)}, at most ${Q6t(FJe())}): it is killed and you get one notice with the event count. Re-arm it if you still need the watch; for a long watch (PR monitoring, log tails) set \`timeout_ms\` to the maximum and re-arm on each expiry, and widen the filter if an expiry with no events was unexpected.`:"Timeout \u2192 killed. Set `persistent: true` for session-length watches (PR monitoring, log tails) \u2014 the monitor runs until you call TaskStop or the session ends."}var Kji=`
**ws source** \u2014 open a WebSocket and stream each incoming text frame as an event. No shell, no polling: the server pushes, you get notified.

  Monitor({
    ws: {url: 'wss://events.example.com/stream', protocols: ['v1']},
    description: 'deploy events',
  })

Each text frame becomes one notification (multiline frames stay as one event). Binary frames are reported as \`[binary frame, N bytes]\` rather than passed through. Socket close ends the watch with the close code surfaced; errors are surfaced before close. Same rate limiting as bash \u2014 a firehose will be suppressed and eventually stopped, so subscribe to a filtered feed where one exists.

Prefer this over \`command: 'websocat wss://\u2026'\` \u2014 it avoids the extra process and line-buffering pitfalls. Use bash when you need to transform or filter frames with shell tools before they become events.`;
export{iC,nmn,PCl,ICl,Kvr,MCl,HCl,DCl,LCl,qvr,NCl,FCl,$Cl,PRt,BAo,FJe,IRt,APe,Q6t,UCl,IAs,Z6t,Yvr,ive,BCl,WCl,zji,Vji,Kji};

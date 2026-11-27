# Claude.app — speech-to-speech voice chat REA

Read-only static analysis. App was not launched, no account traffic was captured.
All findings are from the installed renderer bundle; server behaviour is as the
client implements/expects it. Items marked *(inferred)* were not directly read.

## Source identity

- App: `/Applications/Claude.app`, `com.anthropic.claudefordesktop`, version **3.1623.0**,
  Team `Q6L2SF6YDW`, Electron.
- Voice code is **not** in `app.asar` and **not** native. It lives in the loose web bundle
  `Contents/Resources/ion-dist/` (211 MB, `assets/v1/` = 4,179 JS chunks, 162 MB) —
  the same ion-dist build as the landing-texture REA. Desktop and web share this code;
  the connect URL carries `client_platform=desktop_app|web_claude_ai`.
- Native layer checked and ruled out for voice: `Contents/Helpers/` contains only
  `app-cu-helper`, `chrome-native-host`, `claude-ssh-askpass`, `Claude iOS Sim.app`,
  `disclaimer`, `permission-fixer`. `strings app-cu-helper | grep -i speech` → no
  `SFSpeech`/`AVSpeech` symbols. `app.asar.unpacked/node_modules/@ant/` has
  `claude-native`/`claude-swift` bindings, but the voice path never calls them in the
  chunks examined. Voice = Web Audio / WebCodecs / WebRTC in the renderer + Anthropic servers.
- `Info.plist`: `NSMicrophoneUsageDescription` = "Claude needs your microphone for
  dictation and for content that you allow to use it.",
  `NSSpeechRecognitionUsageDescription` present, `NSAudioCaptureUsageDescription` present.
  Entitlement `com.apple.security.device.audio-input`. No `webkitSpeechRecognition` /
  `SpeechRecognition` use found in the voice chunks examined (not exhaustively proven
  across all 4,179 chunks).

## Evidence files in this folder

Local copies of the installed files, for reference only. Do not redistribute.

| File | Bytes | SHA-256 (first 16) | Role |
|---|---|---|---|
| `ccc68ce7f-CXrDn38U.js` | 370,119 | `602be1e193078ce5` | Voice mode core: `AudioRecorder`, `VoiceDeviceManager`, dictation WS client, voice WS client (`so`), `VoiceSession` (`us`), WebRTC peer (`Ur`/`Gr`), host-tools validation |
| `shared-15-B29lMgpV.js` | 76,666 | `15a49cbbca1b9c3a` | Chat-surface wiring: transport picker `Pr()`, GrowthBook gates, voice list, `q.start({...})` call |
| `cf66d5828-Co5pCYaR.js` | 60,169 | `8d5422b1ad5fddbc` | `AudioPlayer` + read-aloud (TTS-only) client |
| `ccea0620f-D7YqYeAU.js` | 25,270 | `c0ed42b7ad88c225` | `AudioPlayer` (second copy/chunk split) |
| `c6cf8f08a-N9ve30sd.js` | 69,821 | `2cb99b343ba7b819` | Frame-shell voice SDK (`withProducts({...}).dictation(...)`, products `voice-conversation` / `voice-dictation` / `voice-read-aloud`) |
| `audioSinkWorklet.js` | 9,277 | `f07c06f4cd830f8b` | Playback worklet, comments intact: `components/voice/audio/ringbuf.ts` + `audioSinkWorklet.ts` |

Also read in place (not copied): `frame-shell-dictate-C9D4b04p.js` (dictation entry for
embedded frames), `ion-dist/audio/voice/{onboarding,selection,sfx}/*.mp3` (voice previews
+ earcons), `shared-2-BpY8yCba.js` (voice error taxonomy / telemetry mappers).

Method: ranked all 4,179 chunks by distinctive tokens (`getUserMedia`,
`RTCPeerConnection`, `audioSinkWorklet`, `turn_end`, `barge`…). Winner by 3× was
`ccc68ce7f-CXrDn38U.js` (604 hits). Key claims re-verified with independent `grep`
counts directly on the installed files.

## Verdict up front

**It is not a native speech-to-speech model.** It is a classic cascaded pipeline,
orchestrated server-side, with the ordinary text chat in the middle:

```
mic ──(opus/PCM frames up)──▶ server VAD + endpointing + STT
    ──▶ transcript becomes a normal human chat message
    ──▶ regular Claude model turn (same SSE message/tool_use stream as text chat)
    ──▶ server TTS ──(PCM/opus audio down + per-word timings)──▶ speakers
```

Evidence for the cascade (all in `ccc68ce7f-CXrDn38U.js`, `VoiceSession.handleServerEvent`):

- User speech arrives as text events first: `transcription_start`, `transcript_interim {text}`,
  `user_input_end {speech_end_offset_ms}`, then `message_complete {data.sender:"human"}`
  commits a real conversation bubble (`commitHumanVoiceBubble`, `input_mode:"voice"`).
- The assistant turn is delivered as `message_sse` frames wrapping the *same* streaming
  events as text chat (`message_start`, `content_block_start` incl. `tool_use`,
  `content_block_delta {text}`), plus `background_message_sse`.
- Speech output is a separate, parallel track: `playback_start` / binary audio frames /
  `tts_word {text, pts_ms}` / `playback_end`. Text and audio can diverge — there is an
  `output_mode=text` (`text_reply_start`/`text_reply_end`, `voice_output_mode_changed`)
  where the reply is shown but not spoken, and on barge-in the client calls
  `truncateToSpokenContent(playedMs)` so the transcript only keeps words actually heard.
- No realtime/audio-token model API anywhere: the connect URL passes the *chat* `model`,
  `effort`, `thinking_mode` — voice is a transport wrapped around a normal conversation
  (`/organizations/{org}/chat_conversations/{conversation}` is in the URL path).

## Three surfaces, one audio stack

| Surface | Endpoint | Direction | Client classes |
|---|---|---|---|
| Voice chat (speech↔speech) | `/api/ws/voice/…` (below) | full duplex | `VoiceSession` (`us`), WS client `so`, `AudioRecorder` (`Bt`), `AudioPlayer` (`ut`) |
| Dictation (mic → text in composer) | `/api/ws/speech_to_text/voice_stream` | audio up, transcript down | `Dn` (DictationWebSocket), `DictationSession`, same `Bt` recorder |
| Read aloud (text → speech) | `/api/ws/text_to_speech/text_stream` | text up, audio down | `st` in `cf66d5828-Co5pCYaR.js`, same `AudioPlayer` |

## Voice chat: connection

URL built by `oo(config)` + `aa({transport, organizationUuid, conversationUuid})`:

```
{baseUrl}/api/ws/voice/organizations/{orgUuid}/chat_conversations/{convUuid}?…
{baseUrl}/api/ws/voice/webrtc/organizations/{orgUuid}/chat_conversations/{convUuid}?…   (WebRTC variant)
```

Query params (defaults from `oo()`): `input_encoding=opus`, `input_sample_rate=16000`,
`input_channels=1`, `output_format=pcm_16000`, `language=en`, `voice=buttery`,
`tts_speed` (clamped 0.70–1.20), `server_interrupt_enabled=true`, `client_aec=true`,
`client_platform=desktop_app`, `entry_source=chat_button`, `connect_reason=initial`,
`timezone`, plus optional `model`, `effort`, `thinking_mode`(+`thinking_explicit`),
`project_uuid`, `is_temporary`, `chat_memory_mode=disabled`, `greeting_variant`,
`always_allowed_tools_only`, `web_search_switch`, `display_language`,
`audio_input_device`, `audio_output_route`, `dev_overrides` (JSON),
`capabilities=` comma list (`mcp_apps`, `client_tools`, `thinking_status`,
`text_output`, `webrtc_media`).

Socket behaviour: `binaryType="arraybuffer"`; binary frame inbound = reply audio
(`onAudioData`), string frame = JSON control event. No subprotocol/auth ticket on the
voice socket (contrast dictation below) — auth rides the page session *(inferred: no
credential code in `so`)*. Keepalive `{type:"keep_alive"}` on an interval; server `pong`
frames are filtered from logging. Reconnect logic is elaborate: backoff-looking constant
`ho=[500,1000,2000,4000,8000,15000]`, `healthyConnectionMs` / `minEngagedConnectionMs`
guards so a redial that never carried audio doesn't loop forever, `connect_reason`
becomes `reconnect`/`first_dial_retry`. Close-code policy in `handleClose`: clean 1000 =
no reconnect; 4011 / 4529 (and 1001 on WebRTC) = retriable; a private set incl. 4008
handling = terminal ("reconnect_terminal_close").

Handshake: server sends `session_server_initialized` (carries `session_id`; WebRTC form
is `data:{session_id, protocol:"2.1", media:"webrtc"}`, validated by `ma()`/`ha()`).
Client then: `tools_register` (host tools, below), flushes pending `voice_select` /
`output_mode_select`, attaches media leg, starts clock sync, state → `listening`.

## Two media transports

Chosen per start by `Pr()` in `shared-15-B29lMgpV.js`:

```js
Nr() = typeof RTCPeerConnection !== "undefined" && !Dr && Date.now() >= Ar
Pr() = (Dr || Date.now() < Ar) ? {transport:"socket_audio", fellBackFromWebRtc:true}
     : {transport: Nr() && E("__gb__3570531266") ? "webrtc_media" : "socket_audio",
        fellBackFromWebRtc:false}
```

`E(...)` is the GrowthBook-style flag reader (`__gb__<id>` keys throughout). `Dr` is a
sticky "WebRTC unusable" latch (`Or()`), `Ar` a 10-minute cooldown (`kr=6e5`, `jr()`)
after a WebRTC failure — so a failed WebRTC session quietly degrades the user to
WebSocket audio. Default everywhere else is `na="socket_audio"`.

**`socket_audio` (default):** one WebSocket carries everything. Mic frames are raw
binary `ws.send(arrayBuffer)`; reply audio is binary frames the other way; JSON strings
are control. `VoiceSession` owns an `AudioRecorder` (up) and `AudioPlayer` (down).

**`webrtc_media` (flag-gated):** same WebSocket becomes signaling + control only.
Audio moves to an `RTCPeerConnection`:

- Created as `new RTCPeerConnection({iceServers: []})` — **no STUN/TURN**. One
  `addTransceiver(micTrack ?? "audio", {direction:"sendrecv"})`.
- Offer/answer are whole-SDP JSON frames on the WS: client → `{type:"media_offer",
  data:{sdp}}` (serializer `pa()`), server → `media_answer` (SDP extracted by `ga()`).
  There is no ICE-candidate message type — non-trickle; server candidates must be
  embedded in the answer SDP *(inferred)*. Client sends `{type:"media_lost",
  data:{cause, last_ice_state, last_dtls_state}}` and `{type:"close_stream"}` for the leg.
- Remote track plays through a plain `new Audio()` element (`srcObject`), `setSinkId`
  for output-device choice, element `muted` for playback mute. No `AudioPlayer`
  (`player=null` when `webrtc_media`); "how much was heard" comes from RTP stats:
  `playedMs = (totalSamplesReceived - silentConcealedSamples) * 1000 / clockRate`.
- `getStats()` sampled every 1 s (`Hr=1e3`): outbound packets, `media-source` levels +
  echo-return-loss, jitter, concealed samples, candidate-pair type. An uplink stall
  watchdog (`ca={stallNoticeMs:5e3, stallEndMs:15e3, gapMs:2e3, maxIntervalMs:2e3,
  slackMs:250}`) declares the mic uplink stalled/dead from packet counters.
- Media loss (`error` frame, `error_code:"media_unavailable"`) triggers redial of the
  whole session, up to `MEDIA_LOSS_REDIAL_LIMIT=4`.
- Feature asymmetries on WebRTC: host tools are **not** registered
  (`Ga.attach(..., {registerTools: transport !== "webrtc_media"})`), MCP apps off,
  dropped-utterance cleanup off, mic-silence prompt off; `thinking_status` capability
  is declared **only** on WebRTC (`zr() && P==="webrtc_media"`). Barge-in mode string
  becomes `"server_driven"` (vs `"local_cut"` / `"hold_until_verdict"` on socket).

## Microphone capture (shared by voice chat + dictation)

`AudioRecorder` (class `Bt`), defaults `Mt = {sampleRate:16000, channels:1, timeslice:40,
audioBitsPerSecond:24000, usePcm:false, preferredBackend:"webcodecs"}`.

- `getUserMedia` constraints: `{sampleRate:{ideal:48000}, channelCount, echoCancellation:true,
  noiseSuppression:true, autoGainControl:true, deviceId:{exact}}`, retry without
  `deviceId` on `OverconstrainedError`. Device bookkeeping in `VoiceDeviceManager`
  (enumerate, `devicechange`, mid-session switch with stream rebuild; logs a warning when
  the acquired device ≠ the UI-selected one). Mute = `track.enabled=false` (audio stops
  leaving the machine; the track stays live).
- Capture graph: `AudioContext` at 48 kHz (`Nt=48e3`) with fallback to the browser default
  rate if the mic won't connect at 48 kHz; `AnalyserNode` fftSize 2048 for level/speaking
  UI sampled every 100 ms.
- Three encode backends, picked by capability (`selectBackend()`):
  1. **WebCodecs** (preferred): `MediaStreamTrackProcessor` → `AudioData` frames →
     linear-interpolation resample to 16 kHz mono → `AudioEncoder`
     `{codec:"opus", bitrate:24000, opus:{application:"voip", signal:"voice",
     format:"opus", frameDuration:20000}}` (20 ms frames). Raw opus packets out.
  2. **MediaRecorder**: `audio/webm;codecs=opus` at 24 kbps, 40 ms timeslice, mono
     downmix via `GainNode(channelCount=1)` → `MediaStreamDestination`; a small WebM
     demuxer (class `At`, frame stripper `jt()`) extracts raw opus frames so the wire
     format matches backend 1.
  3. **PCM** (`usePcm:true`, used by the dictation path): deprecated `ScriptProcessorNode`
     → resample → Int16 LE (`linear16`). Buffer sized ≈4096 frames at target rate.
- Client tracks "capture deficit" (expected vs received mic frames, incl. track-mute
  events) and recent peak RMS; both feed telemetry and the silent-mic prompt.
- Platform quirk flags exist, e.g. `voice_web_disable_apm_m4_macos26` (disable browser
  audio processing on affected M4/macOS 26), `voice_web_mic_capture_rebuild`,
  `voice_web_no_mic_preconnect_bail`.

Important: while a voice session is live the client streams **all** mic audio (including
silence) to the server continuously — hands-free mode, `inputTrigger:"vad"` is a
*server* VAD. There is no client-side voice-activity gating of the uplink in the code read.

## Playback (socket transport)

`AudioPlayer` (class `ut` in main chunk; full copies in `cf66…`/`ccea…`):

- Wire format negotiated as URL `output_format`: default **`pcm_16000`** (Int16 →
  Float32, `pcmInt16ToFloat32`), or `opus` when `St() && E("voice_web_opus_output")`
  (decoded with WebCodecs `AudioDecoder`, sample rate forced to 48000). `St()` not traced.
- Two sinks: **worklet sink** (preferred when allowed): a `SharedArrayBuffer` ring buffer
  (`ringbuf.ts`: header slots RD/WR/UNDERRUNS/PLAYED, `Atomics` indices) drained by
  `audio-sink-processor` in `audioSinkWorklet.js`; requires `crossOriginIsolated`.
  Worklet protocol: main → `{type:"flush"|"turn_end"}`; worklet → `{type:"drained"}`
  (one-shot latch; underruns only counted for genuine mid-utterance dry gaps, not the
  natural end-of-turn drain — see comments in the file). Fallback **buffersource sink**:
  coalesces PCM chunks and schedules `AudioBufferSourceNode`s back-to-back.
- Prebuffering: playback can be held until `prebufferMs` of audio is queued
  (`releasePrebuffer()` called on `playback_end`), trading latency for smoothness.
- Completion is reported to the server only when audio has actually **drained through
  the speakers**: `signalPlaybackComplete()` → `{type:"playback_complete"}`, vs.
  `getPlayedDurationMs()` / `getRemainingDuration()` driving turn-end timers locally
  (`endTurnAfterDrain(remaining + 500ms)`).

## Wire protocol (voice chat)

Client → server (methods on WS client `so`, all JSON unless noted):

| Frame | Payload | Notes |
|---|---|---|
| *binary* | raw opus packet / PCM16 block | mic uplink, socket transport only (`sendAudio` no-ops on WebRTC) |
| `tools_register` | `{tools:[…]}` | sent right after `session_server_initialized` |
| `voice_select` | `{voice?, language?, speed?}` | mid-session voice/lang/speed change |
| `output_mode_select` | `{mode}` | `speech` \| `text` reply mode |
| `user_message` | `{text, files?, kind?, respond?}` | typed message / host observation injected into the call |
| `interrupt` | — | stop button / host interrupt (`sendControl`) |
| `manual_input_end` | — | push-to-talk style end of input (`signalInputEnd`) |
| `playback_complete` | — | reply audio fully drained locally |
| `keep_alive` | — | interval ping |
| `clock_sync_ping` | `{seq, t1}` | RTT/clock offset measurement |
| `client_metrics` | `{client_perceived_latency_ms?, latency_anchor?, buffer_underrun_count?, rtt_ms?, mic_capture_deficit_ms?}` | per-turn/session quality report |
| `client_abort_reason` | `{reason}` | e.g. `reconnect_redial_unengaged` |
| `attachment_flow_start` / `attachment_flow_end` | `{…}` | file-picker interlude during a call |
| `widget_context` | `{tool_states}` | MCP-app widget state sync |
| `media_offer` / `media_lost` / `close_stream` | SDP / loss cause | WebRTC signaling only |

Server → client (JSON; binary frames are reply audio). Dispatched in
`VoiceSession.handleServerEvent`:

| Event | Payload used client-side | Meaning |
|---|---|---|
| `session_server_initialized` | `session_id` (+ WebRTC `data{session_id, protocol, media}`) | session live |
| `transcription_start` | — | server VAD heard speech onset (also the barge-in trigger) |
| `transcript_interim` | `text` | partial STT of the user |
| `transcript_empty` | — | utterance heard but no words (dropped-utterance path) |
| `user_input_end` | `speech_end_offset_ms` | endpoint; offset is into the client's sent-audio timeline |
| `playback_start` | `server_vad_to_tts_start_ms` | TTS audio follows (binary frames or RTP) |
| `playback_end` | — | server sent all audio for the turn |
| `text_reply_start` / `text_reply_end` | `turn_complete?` | text-mode reply lifecycle |
| `voice_output_mode_changed` | `mode`, `source` | speech↔text switch (incl. server-initiated) |
| `message_sse` / `background_message_sse` | `event{type, data}` | the chat turn itself: `message_start`, `content_block_*`, tool_use, deltas |
| `message_complete` | `data{sender, message_uuid, parent_message_uuid, stop_reason, attachments, files}` | commits human + assistant bubbles |
| `tts_word` | `text`, `pts_ms` | karaoke word timing (presentation timestamp in reply audio) |
| `voice_audio_session_changed` | `new_voice`, `new_language`, `voice_preference`, `cleared_voice_preferences`, `scope` | voice/language changed server-side *(model- or settings-initiated; trigger not in client)* |
| `voice_audio_speed_changed` | `new_speed`, `scope` | TTS speed changed server-side |
| `voice_language_status` | *(handler not fully traced)* | language support status |
| `tool_approval_dismiss` | `tool_use_id` | approval resolved elsewhere; dismiss local card |
| `media_answer` | `data.sdp` | WebRTC answer |
| `thinking_status` | `{active:true}` shape (`_a()`) | model-thinking indicator (WebRTC capability) |
| `server_interrupt` / `playback_stop` | — | server cut the reply (barge-in verdict) |
| `server_duck` / `server_unduck` | — | server thinks user *might* be talking over (see below) |
| `clock_sync_pong`, `pong` | — | timing / keepalive replies |
| `error` | `data{type:"error_temporary"\|"error_fatal", error_code, display_message}` or `error{type, message}` | codes mapped by `Ho()`: `idle_timeout`, `rate_limited`, `overloaded`, `speech_error`, `transcript_error`, `voice_unavailable`, `out_of_credits`, `media_unavailable`, … Temporary errors keep the session in `listening`; fatal parks it in `error`. |

Client session states: `idle → connecting → listening ⇄ processing ⇄ speaking`
(+ `asText` variant of speaking, `error`). Server-generated greeting/goodbye turns
exist: `Lo()` special-cases message ids starting `goodbye_`; `greeting_variant` is a
connect param.

## Turn-taking and barge-in (the hard part, and where most code is)

Turn detection is server-side: VAD onset (`transcription_start`) and endpoint
(`user_input_end.speech_end_offset_ms`, resolved against a client-side
`sentAudioTimeline` so perceived latency can be measured from when the user actually
stopped talking — `latency_anchor:"speech_end_offset"|"arrival"`). After endpoint the
client waits a 1 s debounce before showing `processing`, absorbing STT restarts.

Barge-in has three modes (telemetry field `bargeInMode`):

1. **`local_cut`** (socket default): the instant `transcription_start` arrives while
   `speaking`, client stops the player, freezes karaoke, truncates the committed
   transcript to the played duration, and treats the turn as interrupted — before any
   server confirmation.
2. **`hold_until_verdict`** (socket, gated by `Gn()` = flag `__gb__699809448` not-off):
   client *holds* (ducks/withholds) reply audio after a possible cut and waits for the
   server's verdict: `server_interrupt`/`playback_stop` = confirmed (drop held audio),
   `server_unduck` = withdrawn (release held audio after a 200 ms grace, `wo=200`),
   `server_duck` = still deciding. Gate states: `hold` / `pass` / `released`
   (`cutAudioGate`, "post-cut window" bookkeeping). This exists so a cough or "mm-hm"
   doesn't kill the reply.
3. **`server_driven`** (WebRTC): RTP audio already in flight can't be recalled, so on
   `server_interrupt`/`playback_stop` the client just mutes the `<audio>` element
   (`muteServerCutTail()`) until the next `playback_start` (`endServerCutMute()`).

The stop button (`interrupt()`) always cuts locally first, then sends `{type:"interrupt"}`.
`server_interrupt_enabled` in the connect URL (default true) presumably toggles the
server's own interruption of TTS when it hears the user *(inferred from name + events)*.
Karaoke: `tts_word.pts_ms` timings are matched against played samples
(`karaokeFirstPtsMs`, per-leg offsets on WebRTC) to highlight spoken words; frozen at
the cut point on interrupt so highlighting never claims unheard words were spoken.

## Agents and tools inside the call

Voice chat is a full agent surface, not a dumb pipe:

- The model turn streams over `message_sse` exactly like text chat, including
  `content_block_start {type:"tool_use", name, input, approval_key}` and tool results.
  Tool approvals render as cards in the voice UI (`pendingToolApproval`,
  `tool_approval_dismiss`, earcon `audio/voice/sfx/tool_approval_needed.mp3`, flag
  `claudeai_voice_tool_approval_earcon`). Connect param `always_allowed_tools_only`
  can restrict the call to pre-approved tools.
- **Host tools**: a hosting surface (chat page, or an embedded host — `host` vs
  `clientTools` in `start()`, mutually exclusive) can register client-side tools via
  `tools_register`. Validation is strict (`La()`, `ja()`/`Aa()`/`Ma()`): tool namespace
  must be one lowercase word (`^[a-z][a-z0-9]*$`), names must be namespaced
  (`<ns>_…` / `<ns>-…`, 1–128 chars), `input_schema` may only use
  type/enum/const/required/properties/single-items/additionalProperties-boolean
  (value keywords like `minimum` are allowed but ignored), max 100 array items checked,
  and any tool with `effect !== "read"` is refused registration unless the host supplies
  a `confirm()` — i.e. **voice "act" tools require a confirmation UI by construction**.
  Host callbacks: `turnStarted()`, `interrupted("speech"|"button")`. Executions are
  cancelled with canned reasons ("the person interrupted", "the voice call ended", …)
  when a turn is cut. Not registered at all on the WebRTC transport (noted above).
- MCP apps can ride the call: `capabilities=mcp_apps`, `widget_context {tool_states}`,
  MCP-app messages injected via `user_message`, echoes de-duplicated client-side.
- Model/effort/thinking are connect-time params; changing model mid-call goes through a
  pending-restart path (`maybeApplyPendingModelRestart`) — the session is restarted
  rather than hot-swapped *(restart mechanics not fully traced)*.
- `VoiceSession` is a singleton service (`us`) deliberately decoupled from the chat
  route: `besideConversationUuid`, `agentPortMayFollow`, event-holding across route
  navigation (`isHoldingEvents`, held audio chunks flushed after navigation) — a call
  survives moving between pages/conversations.

## Voices

Five voice ids (`shared-15-B29lMgpV.js`, set `Ur`): `buttery` (default), `airy`,
`mellow`, `glassy`, `rounded`. Persisted in `localStorage`
(`claude-selected-voice`, `claude-voice-speed`); sent as `voice=` on connect and
changeable mid-call via `voice_select`. Static preview clips ship in the bundle:
`ion-dist/audio/voice/selection/{airy,buttery,glassy,mellow,rounded}.mp3` and
onboarding scripts under `audio/voice/onboarding/<voice>/{intro,pre_voice,
pre_recommendations,recommendations,final}.mp3` (folder name `round` vs id `rounded`).
Earcons: `audio/voice/sfx/{enter_voice_mode,exit_voice_mode,disconnected,
tool_approval_needed}.mp3`. Account settings carry `voice_language_code` /
`voice_preference`; the server can push changes with `voice_audio_session_changed` /
`voice_audio_speed_changed` (each with a `scope`).

## Dictation (STT only) — for contrast

`Dn` (DictationWebSocket) → `wss …/api/ws/speech_to_text/voice_stream`:

- Query: `encoding=opus|linear16`, `sample_rate=16000`, `channels=1`,
  `endpointing_ms=300`, `utterance_end_ms=1000`, `language`, optional
  `use_conversation_engine`, `language_pinned`, `forward_interims=typed`,
  `stt_provider`, `interactive`, `announce_provider`, `keepalive_ack`,
  `client_platform`, `conversation_uuid`. Quirk: `encoding` is `linear16` when
  `use_conversation_engine` is truthy, else `opus` — and the current `DictationSession`
  start path passes `useConversationEngine:true` with **`sttProvider:"deepgram-nova3"`**
  and creates its recorder with `usePcm:true` (16 kHz linear16). A "think aloud" mode
  forces `stt_provider:"nova3"` (+ optional `think_aloud_model`).
- Auth variant: an out-of-band **stream credential** `{url, ticket}` — URL params are
  replaced with just `encoding=linear16&sample_rate=16000&channels=1&language`, and the
  socket is opened with subprotocols `["claude.dictation.v1", "<ticket-prefix>"+ticket]`;
  failure to negotiate `claude.dictation.v1` is a hard error. (Voice chat has no
  equivalent in the code read.)
- Server events: `TranscriptInterim {data}`, `TranscriptText {data}`,
  `TranscriptEndpoint`, `TranscriptError {error_code, description}`, `error`,
  plus think-aloud `EchoStart/EchoDelta/EchoDone/EchoError` and `KeepAliveAck`.
  Audio captured before the socket opens is buffered (byte-capped) and flushed on open;
  redial logic retries only pre-open abnormal closes (1005/1006), with
  `connect_reason=redial` appended (`En()`). On stop it sends `CloseStream` and *drains*
  — waits for final transcripts before closing, with a timeout force-close.
- Embedded-frame dictation (`frame-shell-dictate-C9D4b04p.js` + `c6cf8f08a-N9ve30sd.js`)
  uses a small voice SDK: `withProducts({auth: cookies(), serverUrl:"wss://"+host,
  organizationId, codec, audioInput:{workletUrl:"/assets/v1/cb2b919a8-BamlKQVF.js"},
  dictation}).dictation({language, maxDuration: 3600000, settleAtPauses: true})`,
  products named `voice-conversation` / `voice-dictation` / `voice-read-aloud`.

STT vendor note: `deepgram-nova3` is named **only** on the dictation path. The voice-chat
connect URL carries no STT/TTS provider parameter, and no `elevenlabs` / `cartesia` /
`assemblyai` / `whisper` strings exist in the main chunk — voice-mode STT/TTS vendors
cannot be identified from this client. Do not assume dictation's provider is voice mode's.

## Read aloud (TTS only) — for contrast

`st` in `cf66d5828-Co5pCYaR.js` → `/api/ws/text_to_speech/text_stream?output_format=…&
voice=…&tts_speed=…(0.70–1.50)&language=…&organization_uuid=…`. Client splits text into
≤800-char sentence chunks (`ot()`, `at=800`; code blocks replaced by a spoken phrase),
sends `{type:"text_chunk", text}` × N then `{type:"close_stream"}`; binary audio comes
back into the same `AudioPlayer`. Control: `pause_playback`, `set_playback_speed`,
`keep_alive` every 4 s. Server: `SpeechComplete`, `SpeechError`, `SpeechStalled`,
`error`. 25 s dial timeout, redial only if zero audio frames arrived.

## Latency & telemetry plumbing

- `clock_sync_ping {seq, t1}` / `clock_sync_pong` from session init (clock offset so
  server timestamps can be compared to client playout).
- Per-turn: client computes perceived latency from `speech_end_offset_ms` (via
  `sentAudioTimeline`) to first rendered audio, combines with server-reported
  `server_vad_to_tts_start_ms` (`computeTtfaMs`, sanity-capped at 30 s), reports via
  `client_metrics` and product telemetry (`voice_session_started`,
  `voice_turn_completed` with outcome `completed|speak_interrupt|button_interrupt`,
  `voice_session_ended(_before_connect)`, error taxonomy in `shared-2-BpY8yCba.js`:
  `user_error|client_error|network|rate_limit_error|server_error`).
- Watchdogs everywhere: connect-stall staging (`socket_open → session_ready →
  microphone → media/recorder`), mic-audio watchdog, server-silence policy with redial
  (`sr()`, flag `__gb__2963367259`, socket transport only), playback watchdog,
  start-loop guard that suppresses repeated instantly-cancelled starts.

## Not verified / open questions

- No live handshake was performed: flag values (`__gb__3570531266` WebRTC gate etc.) for
  any real account, actual negotiated `output_format`, and the WebRTC SDP contents
  (codec prefs helper `qr(transceiver)` not traced) are unconfirmed.
- Server internals (VAD/STT/TTS models for voice chat, who authors `tts_word` `pts_ms`,
  what triggers server-pushed voice changes) are invisible from the client beyond the
  protocol above.
- Handlers only skimmed: `voice_language_status`, model-restart mechanics, `handleMessageSSE`
  tool-result publishing details, `St()` gate for opus output.
- `NSSpeechRecognitionUsageDescription` remains unexplained by the chunks read —
  possibly vestigial or for another surface; no on-device recognition path was found.

## Why it matters for Apex Deck (brief)

The reusable shape is boring in a good way: **one WebSocket, binary audio frames +
JSON control, and the existing chat SSE stream tunnelled inside it** — voice inherits
tools, approvals, and history for free because it *is* the chat. The parts worth
stealing: `playback_complete` acknowledged on actual speaker drain (not download),
`truncateToSpokenContent` semantics (history only contains what the user heard),
server duck/unduck verdicts instead of instant local cuts, `tools_register` refusing
"act" tools without a `confirm()`, and word-level `pts_ms` for karaoke. The part to
avoid copying blindly: continuous always-streaming mic uplink with purely server-side
VAD — a local VAD/PTT gate is friendlier for a local-first deck.

# Live checklist context probe — 2026-10-22

Tested checkout: `10d8951` plus the diagnostic harness on `test/live-checklist-context`. No production changes.

## Method

Real `CliParticipant` adapters, same participant reused for both turns, Access::Read, fresh empty working directories. The harness uses Deck’s `system_prompt` and replays the full chat text, including the first reply, in the second request. It does not inject the saved checklist, matching the current shared request path. No provider mocks, API proxies, or session resume flags. Local executable wrappers tee the actual stdin/stdout/stderr bytes without modifying them.

Turn 1 asks for four model-authored steps using the native checklist tool, first in progress, and a chat reply of only Ready. This keeps the step wording out of the replayed chat. Turn 2 requests step 1 completed and step 2 in progress with all original text unchanged; if unavailable, report that rather than fabricate replacements. Full prompts and all normalized progress events are in each provider JSON.

## Results

| Provider | Selected model | Turn 1 | Turn 2 | Conclusion |
|---|---|---|---|---|
| Codex | gpt-6.1-sol | Four-item Progress::Todo; Ready | Original checklist unavailable; no todo update | Context loss reproduced |
| Claude | haiku | Four TaskCreate, TaskUpdate #1; four-item list; Ready | TaskList returned `No tasks found`; no todo update | Context loss reproduced |
| Muse | CLI default | Four-item session/todoListChanged and Progress::Todo; Ready | Original checklist unavailable; no todo update | Context loss reproduced |
| Grok | grok-4.7-build-fast | HTTP 402: Grok Build usage balance exhausted | Not run because no checklist was created | Blocked; not live-verified |

All three successful first turns had exactly four items, first in_progress, others pending. None could preserve/update the original wording on turn 2 because the original list was unavailable; none invented a replacement. Claude’s claim that no earlier tool call had occurred is contradicted by its recorded first-turn calls.

Codex, Claude, and Muse need checklist context restored between turns. Grok remains a code-path inference only; this run cannot establish its behavior. This is one two-turn sequence per available provider in Read mode, not a test of every model or access mode. The pinned UI list is not shown to have been deleted: the failure is the bot’s next-turn access to its content.

## Evidence

- `codex.json`, `claude.json`, `muse.json`, `grok.json`: exact requests, replies, adapter progress, and errors.
- `*.stdin`, `*.stdout`, `*.stderr`, `*.args.json`: raw local CLI protocol captures.
- `run.log`: complete diagnostic run. The ignored harness returns successfully after recording provider errors; that exit status does not mean Grok worked.
- `setup.py` and `bin/`: wrappers used for capture.

## Original lists

### codex

1. Inventory SQLite schema quirks and map Postgres equivalents
2. Provision Postgres and translate migration definitions
3. Transfer records and reconcile counts, keys, and sequences
4. Switch application connections and verify rollback readiness

Turn 2 reply: The original checklist is unavailable in my current context, so I can’t update it while preserving the four step texts exactly.

### claude

1. Snapshot SQLite schema and export row counts
2. Translate SQLite DDL into Postgres migrations
3. Bulk-load data into Postgres and reconcile counts
4. Repoint application config and retire SQLite driver

Turn 2 reply: The checklist is empty, so the four original steps aren't available to preserve, and I can't mark step 2 in progress.

I don't have the original list in this conversation either. My earlier "Ready" reply came without a visible tool call, so no checklist was created. I won't invent replacement steps.

To continue, I need one of these:
- Re-run the creation request, and I'll create the four steps, mark step 1 in progress, then move on to step 2 once you confirm.
- Or give me the four step texts, and I'll recreate them exactly and mark step 2 in progress with step 1 completed.

### muse

1. Audit SQLite schema and export data with type mapping for Postgres compatibility
2. Provision Postgres instance and translate DDL including constraints and indexes
3. Bulk load transformed data and validate referential integrity checksums
4. Cut over application config and run post-migration verification tests

Turn 2 reply: The original checklist from the previous turn is unavailable in this session, so I can't update it without inventing replacement steps.

## Raw capture inventory (SHA-256)

- `claude-1792731260992963000.args.json`: `634cc3df669ac0463312ebe5c03562e2542ca45c3c02de041523f0aa8ca4092f`
- `claude-1792731260992963000.stderr`: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `claude-1792731260992963000.stdin`: `42263587b7f71805e8d854a880595bb95ac0b5ccbf5fa20a8f4151c28937aa36`
- `claude-1792731260992963000.stdout`: `5c8d1ab5da05416045236705b50a1dc393e4f5deb9a4fe9f90d0e683240bfb1d`
- `claude-1792731271785847000.args.json`: `634cc3df669ac0463312ebe5c03562e2542ca45c3c02de041523f0aa8ca4092f`
- `claude-1792731271785847000.stderr`: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `claude-1792731271785847000.stdin`: `09253210a0d745c57c35f2e7b128404977bba513529f04a7936552dec3d2d998`
- `claude-1792731271785847000.stdout`: `f56f556d90f9ac7d3f91ed0eb18f36259b1bcc9bf1bd385f0694fddda6b6ae51`
- `claude.json`: `9600823b775044b46cb27604c8eca9e6ccc8822e865db67b50367d078b4def1f`
- `codex-1792731241079083000.args.json`: `894bdb37b324b0b16a5623c3c933c2231a24b8e25425f0dc3d396b91a3488f37`
- `codex-1792731241079083000.stderr`: `3725ddf3ca693ff9de1a01317f82c4d75938363ce078ee81312c7d4dfd8782ca`
- `codex-1792731241079083000.stdin`: `0ec6eb5e038879c95b3558e08b04906b2e2b300ee2b612ca3d07f03e6b79b635`
- `codex-1792731241079083000.stdout`: `1d392d9ea59146d003a607327b96cedbbd01025d12384ec87794c705f3d095b1`
- `codex-1792731242408142000.args.json`: `dcaf888fcf752b6bd8162003d0117c75689767246bda45b46f524eed57570464`
- `codex-1792731242408142000.stderr`: `fd6cb5e4dc5f2e069ba9a6a4209ca95eb0aaa17a1fd9b040b3474c2f81f84df9`
- `codex-1792731242408142000.stdin`: `21f4797e4426f12bc3b2527fd103ff0d1c1582253990bafdb2d0a18c7069de80`
- `codex-1792731242408142000.stdout`: `e6feae5b5787fabbe6854e5b34af84d748f0da6868d82e4ad5c28c9468638395`
- `codex-1792731243886261000.args.json`: `dcaf888fcf752b6bd8162003d0117c75689767246bda45b46f524eed57570464`
- `codex-1792731243886261000.stderr`: `c0732aa168dd605fe872c176f68b8947ecb6af60cd85e08e0bf7661f280339d7`
- `codex-1792731243886261000.stdin`: `1b7e9c0046d8c97f7615698c558595553fd9d7b5324229bffeac24544784e409`
- `codex-1792731243886261000.stdout`: `831a0be23215ce2417c55c406d465b71d1307e6e072d533028bd82c954433a15`
- `codex-1792731253599583000.args.json`: `894bdb37b324b0b16a5623c3c933c2231a24b8e25425f0dc3d396b91a3488f37`
- `codex-1792731253599583000.stderr`: `b9eb0e8c67bf7461d2cb6c3445d0eae4efd4eebf95516c91fb70b998008c66ff`
- `codex-1792731253599583000.stdin`: `1d51f83ace8696e89fccc546c5e30af0aefb6cf400b6e7d51c8d5a454faa9d8e`
- `codex-1792731253599583000.stdout`: `6cf393435b77f9edcdcd6d03fa5adaeee8f58f92ca4b6f52e17ed52c33f5865f`
- `codex-1792731254982855000.args.json`: `dcaf888fcf752b6bd8162003d0117c75689767246bda45b46f524eed57570464`
- `codex-1792731254982855000.stderr`: `ac5713f718e634ca704225597901e24bc7f50d8fe09bc76910b1f2bd419bcdc6`
- `codex-1792731254982855000.stdin`: `a10d4925c18dbffb547ec019d07cfc9215d699269a517f79dc4697fb4a169a8f`
- `codex-1792731254982855000.stdout`: `31a34df780181d71a65fbb35a6934ba5e2fb4bfe0ae454ec513ab3e7980dd7ed`
- `codex-1792731256428229000.args.json`: `dcaf888fcf752b6bd8162003d0117c75689767246bda45b46f524eed57570464`
- `codex-1792731256428229000.stderr`: `24dd5277ffc211582e3c54f0615e1301f6f8e69f3ed6db818aeed4555799db96`
- `codex-1792731256428229000.stdin`: `965c79786097974450af78f891177ca0636b899453d5ba109a2d9c67ad35d9c4`
- `codex-1792731256428229000.stdout`: `bd5b3c0c6b023980b3c8fa72b110240d6c4dc145c216a23ac1bd1d95f2b603b6`
- `codex.json`: `0b92d2bbcc9dd032ef609e3e6119b3da8a4dcc99054f06a91e7700c63a74f669`
- `grok-1792731311159577000.args.json`: `ba6e0ada69d5c92e1bc122ac25bc65964575af4ed3abe59e6968afb7ef519dfb`
- `grok-1792731311159577000.stderr`: `948b81c84a8ac30244458938d10ad06aa05446679c89bc48e720306e33f1289c`
- `grok-1792731311159577000.stdin`: `6fd5d2407072e1a10f8b19f81ecabfbc340cf1440f6963d344f8d624aaeef56c`
- `grok-1792731311159577000.stdout`: `446daf78e58e628740d44f5827161e540424ed2e77d66e1022a2a1847618f11c`
- `grok.json`: `c2af91217cf24f7e311a57e074413349540017d87daa5f1cf866745c228f85eb`
- `muse-1792731283232124000.args.json`: `0a38b7ab07080bee172ffdbd3512ed2528d643a9c90c8ba5a0cae73ec7ea5008`
- `muse-1792731283232124000.stderr`: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `muse-1792731283232124000.stdin`: `365a88e9d978a1d616c461dfe6af8e35c45c513073c7c3f59eca4918c0bde2b1`
- `muse-1792731283232124000.stdout`: `35b78b901b639b472a04ef4b7c07549c9f3a21a72b0fe677decd0ef9b6395f21`
- `muse-1792731302029181000.args.json`: `0a38b7ab07080bee172ffdbd3512ed2528d643a9c90c8ba5a0cae73ec7ea5008`
- `muse-1792731302029181000.stderr`: `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`
- `muse-1792731302029181000.stdin`: `fc0cfcdee11b99bd74d23be97d5e5120a0b04bd0d2b08252232bee13cc0fbdce`
- `muse-1792731302029181000.stdout`: `412b7d667d6065268cec169dff41670e78745b4691cc965dce26f5583752c32d`
- `muse.json`: `38fb5f44740fc40d768477622b62ca241ab616c3d9920c34be32c46a470f8438`
- `run.log`: `bfbe53a38cfd1405e38af1bc7188652c3e6db33d0e889d354fbaa5fe88ce11d6`

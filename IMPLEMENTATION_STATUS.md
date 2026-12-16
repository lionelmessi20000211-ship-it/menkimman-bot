
Stage 15: isolated in-memory sandbox simulation; not production engine integration.

Stage 16: clean shutdown snapshots and timer recovery for group and Mini App. Abrupt crash recovery and transactional reward reconciliation remain incomplete.

Stage 17: owner-only balance delta transaction history, last 10000 entries retained; not atomic purchase/reward reconciliation or freeze.

Stage 18: four-language selector and static interface translation; dynamic messages, roles, bot and admin text remain untranslated. Local device persistence only.

Stage 19: periodic five-second crash checkpoints, restored only when durable statistics digest matches. Fail closed on mismatch; not full transactional crash recovery.

Stage 20: owner purchase/bonus pause and Mini App room closure, maintenance checks on mode selection. Game rewards remain enabled; not full economic freeze or transactional safety.

Stage 21: single-save purchases and subscription/daily bonuses, rollback on save failure, subscription recheck after awaits. Game reward reconciliation and repeat consumable request idempotency remain incomplete.

Stage 22: durable per-match reward receipts; atomic player settlement. Live integration and legacy recovery not verified.

## Stage 23
Owner-only game reward freeze, durable pending diamonds and explicit bulk release after unfreeze. Trophies continue normally. Separate from purchase/bonus freeze. Receipts retain originally credited amount; historical game messages are not updated after release. 48 unit tests passed; Python compilation passed. Live Telegram not tested.

## Stage 24
Recovery snapshots now fsync the parent directory, validate graceful snapshots against statistics, select the newest readable snapshot and persist a replacement before consuming the graceful file. Legacy graceful snapshots without a digest are rejected. Statistics mismatch still prevents recovery; this is not a unified transactional game database. 50 unit tests passed; no live Telegram restart test.

## Stage 25
Foreground room polling remains 2.5s; home polling 5s; hidden polling 15s, immediate refresh on visibility return. API responses no-store. Streaming SHA-256 uses 64 KiB chunks. 52 unit tests pass; Python and JS syntax pass. No live load or Telegram browser tests.

## Stage 26
Isolated sandbox adds 40-second turn and 20-second vote timers, virtual yes/no votes, timeout simulation and owner UI controls. 54 unit tests pass; Python and JS syntax pass. Simulation is not production game engine; timers advance on requests only. No live Telegram tests.

## Stage 27
Owner dashboard organizes existing controls into collapsible economy, rooms, reports, safety, announcements, feedback, events, audit, diagnostics, backups and sandbox sections. Existing role editor remains accessible. Notification center links to dashboard. Repeated report/diagnostic/backup/sandbox openings replace prior output. Existing server authorization unchanged; no new admin APIs. 54 existing unit tests pass; JS and Python syntax checked. Browser/live Telegram tests and missing admin features remain outstanding.

Stage 28: 17 dynamic UI strings localized in four languages; server messages and remaining templates not translated.

Stage 29: authenticated account language GET/POST, validation and rollback; Mini App sync on opening and selection. Bot message translations and live browser tests remain pending.

## Stage 30
Private Telegram /start, /help, subscription warning and main menu labels localized using account preference. Group messages and other commands unchanged. 59 unit tests passed; live Telegram not tested.

## Stage 31
Private Telegram profile, shop, bonus and ranking panels and shop/bonus keyboards localized using 37 labels. Group defaults remain Uzbek. Purchase/bonus callback alerts and custom title values remain unchanged. No live Telegram test. 61 unit tests.

## Stage 32
Localized 14 purchase and bonus callback notices in four languages. 62 unit tests passed. Group messages retain Uzbek; live Telegram not tested.

## Stage 33
Four private Telegram game messages localized per recipient: join, role distribution, role change, guess prompt. Role data and group messages unchanged. 63 unit tests passed; live Telegram not tested.

## Stage 34
Nine recipient-specific game alerts localized; group broadcasts and end-game summary unchanged.

## Stage 35
Seven personal voting alerts and two Mini App role-result labels localized in four languages. Group broadcasts remain Uzbek. No live Telegram test.

## Stage 36
Recovery refuses unreadable or nonfinite-timestamp snapshots rather than replaying an older snapshot. Startup stops on recovery failure so the periodic worker cannot overwrite evidence. Manual recovery remains necessary after a statistics mismatch.

Stage 37: owner control now supports validated event scheduling and polls/daily_tasks flags, with two unit tests. Existing event rewards/design builder remains incomplete.

Stage 38: optional event description and one cosmetic souvenir per participant per active event; 71 unit tests. No diamond rewards or event music/design changes.

Stage 39: optional one-time event diamond rewards (0–100), escrow during reward freeze. Event music and design remain pending.

Stage 40: event theme accents and optional existing music packs; player opt-out; latest active event per setting. Live Telegram untested.

Stage 41: bounded 10-second eligibility cache for read-only state polling only; create/join checks remain live. Heap-based top-ten ranking. No live load benchmark.

## Stage 42
Sandbox: manual start (minimum two), lobby removal, cancellation and manual refresh. Two regression tests. Simulation remains isolated; live Telegram integration not tested.

Stage 43: isolated sandbox chat-style preview reuses existing chat CSS; virtual winner/cancellation messages and concurrent request guard. Not full production gameplay integration.

Stage 44: coalesced concurrent read-only eligibility checks per key; cancelled callers do not cancel shared checks; failed checks can be retried. Two regression tests. No live load or Telegram testing. Sandbox integration and remaining owner features unchanged.

Stage 45: audio cache uses LRU ordering; failed evicted requests cannot delete newer entries. Music and effects have separate request sequences, music fetches are coalesced, important effects take priority over navigation/timer sounds, and delayed playback is revalidated against current settings and visibility. 85 existing Python tests and JS syntax checked; browser audio behavior not tested. Remaining owner features, full sandbox integration, and end-to-end Telegram tests are not complete.

Stage 46: owner sandbox supports custom chat and question text, max 300 characters; ordinary chat does not advance the turn. Two regression tests. Still an isolated simulation, not full production integration. 87 tests passed; Python and JS syntax checked.

Stage 47: owner dashboard poll creation, aggregate results, early poll and event closure; two regression tests. Live Telegram untested.

Stage 48: persistent bilateral public-profile blocking, unblock UI, 200-entry limit and two regression tests. Blocking does not prevent group chat, invitations or matchmaking. 91 unit tests, Python compilation and JS syntax passed. Full sandbox integration and live Telegram tests remain outstanding.

## Release candidate
Referral registration now respects bilateral blocking. 92 unit tests, Python compilation and inline JavaScript syntax checks passed. This is a release candidate, not a complete implementation of every approved feature. Full sandbox/production integration, complete owner controls, privacy across group chat and matchmaking, complete translations, transactional crash recovery, and live Telegram/device/load tests remain outstanding.

# Statistics restore (manual)
Stop menkimman.service. Preserve current stats.json separately. Choose a validated file in private_backups, copy it to stats.json with the original service account ownership and permissions, then restart and inspect logs. Never restore while the bot is running. Keep off-server encrypted backups separately; local snapshots do not protect against disk loss. Snapshots do not contain active rooms. Retention: 30 snapshots, at most one per hour. The first backup is created by the periodic worker when stats.json exists.

Stage 23: pending_rewards and premium.reward_freeze are stored in stats.json. Preserve them together with reward_receipts. Unfreeze and explicitly release from owner control. Restoring older stats can discard newer pending rewards.

Stage 24: graceful and periodic snapshots both require a matching statistics digest. Old graceful snapshots without a digest cannot be automatically restored. Finish active games before upgrading. A mismatch still fails closed; do not manually bypass the digest check.

Stage 36: startup stops on invalid or mismatched recovery snapshots. Stop the service, preserve both private_game_state.json and private_game_checkpoint.json plus stats.json, inspect logs, and only after reviewing unsettled games move the invalid snapshots outside the service directory to intentionally start without active games. Never bypass the digest check.

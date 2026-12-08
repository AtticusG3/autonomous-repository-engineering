# Durable execution state and recovery

Store state at the configured durable location outside the working tree (or in a git-ignored path), not only in conversation memory. Restrict access if it contains private issue details. Confirm in the final-diff check before opening or updating a change request that no execution-state file is staged or committed (prefer `scripts/check_state_not_staged.py <state-path> --base <target-ref>` when the host can run it). Use `templates/execution-state.md` as the schema.

After each lifecycle transition, persist item ID, state, owner/claim evidence, worktree and branch, base/head SHA, acceptance criteria, commands/results, reviewer context and SHA, findings/remediation count, CI evidence, change request (PR/MR), merge, verification, and blockers. Record timestamps and the source of each external status.

On resume, first read state and repository instructions, then reconcile every external fact with live systems. Compare current branch/change-request SHA, worktree changes, tracker ownership/status, review approvals, CI results, protection, and merge status. Stale or conflicting facts are invalidated, not assumed. Resume at the earliest gate whose evidence is absent or stale. Never repeat a merge blindly.

Bound tool/network retries and review/remediation rounds using the configured maximums. After a limit, preserve diagnostics and stop the affected item. Context loss does not reset limits. Do not claim complete when some items are blocked, deferred, excluded, or unknown.

# Durable execution state and recovery

Store state at the configured durable location, not only in conversation memory. Restrict access if it contains private issue details. Use `templates/execution-state.md` as the schema.

After each lifecycle transition, persist item ID, state, owner/claim evidence, worktree and branch, base/head SHA, acceptance criteria, commands/results, reviewer context and SHA, findings/remediation count, CI evidence, PR, merge, verification, and blockers. Record timestamps and the source of each external status.

On resume, first read state and repository instructions, then reconcile every external fact with live systems. Compare current branch/PR SHA, worktree changes, tracker ownership/status, review approvals, CI results, protection, and merge status. Stale or conflicting facts are invalidated, not assumed. Resume at the earliest gate whose evidence is absent or stale. Never repeat a merge blindly.

Bound tool/network retries and review/remediation rounds using the configured maximums. After a limit, preserve diagnostics and stop the affected item. Context loss does not reset limits. Do not claim complete when some items are blocked, deferred, excluded, or unknown.

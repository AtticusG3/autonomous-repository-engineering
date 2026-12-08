# Execution state

Updated at (UTC):
Repository and tracker snapshot references:
Configured goal/batch boundary:
Counts: discovered / completed / deferred / blocked / excluded / still open / unknown

## Item record (repeat per item)

- Source ID and URL:
- Lifecycle state:
- Claim owner and claim evidence:
- Dependency status and selection rationale:
- Acceptance criteria and clarified decisions:
- Worktree path, branch, base ref/SHA, current head SHA:
- Changed paths:
- Test commands, exact results, and CI run/check IDs tied to SHA:
- Independent reviewer identity/context and reviewed SHA:
- Security reviewer/context and reviewed SHA (if required):
- Findings by severity, remediation rounds, unresolved risks:
- Change request (PR/MR) URL and target ref:
- Merge commit/ref and timestamp:
- Post-merge checks and tracker completion evidence:
- Blockers, retries consumed, next safe action:

## Recovery

Before resuming, reconcile each field that can change externally. Invalidate stale SHA-bound evidence. Never infer merge completion from local state alone.

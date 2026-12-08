# Merge policy

Before merge, verify together against the current exact head SHA:

- The PR targets the discovered protected integration branch and follows the repository's merge convention.
- Required independent approval is valid for this SHA and not stale or dismissed.
- Security review is present when configured or required by change risk.
- No unresolved Critical or High findings remain.
- Every mandatory CI/check result is successful for this SHA. Pending, skipped unexpectedly, missing, stale, or infrastructure-ambiguous checks are not success.
- Required human approvals and repository protection are satisfied. Do not weaken or bypass them.
- The PR diff and acceptance criteria match the reviewed version; no concurrent changes invalidated evidence.

Use the host's normal merge operation with an expected-head-SHA precondition where supported. If the head moves, stop, refresh evidence, and repeat affected gates. If protection state cannot be observed or enforced, do not merge. If merge is unavailable, leave a reviewable PR and report the blocker.

After merge, confirm the resulting commit/ref and required post-merge checks. Run configured health checks and verify tracker completion. A merge API response alone is not post-merge verification.

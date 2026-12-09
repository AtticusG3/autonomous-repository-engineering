# Merge policy

Before merge, verify together against the current exact head SHA:

- The change request (PR/MR) targets the discovered protected integration branch and follows the repository's merge convention.
- Required independent approval is valid for this SHA and not stale or dismissed.
- Security review is present when configured or required by change risk.
- No unresolved Critical or High findings remain.
- Every mandatory CI/check result is successful for this SHA, per [autonomy](autonomy.md): if any CI gate exists, every one is mandatory and must succeed on the exact SHA (pending, skipped unexpectedly, missing, stale, or infrastructure-ambiguous checks are not success, and a configured CI whose runner never reports is blocked, not absent); only when discovery proves no CI exists does the full discovered local suite passing on the exact SHA in a clean worktree (including new tests) plus independent review satisfy the gate.
- Required human/maintainer approvals and repository protection are satisfied. Even when posting is configured, an approval posted by the agent, its subagents, or any account it controls never satisfies a required human/maintainer approval gate. Do not weaken or bypass protection.
- The change request diff and acceptance criteria match the reviewed version; no concurrent changes invalidated evidence, and no execution-state file is staged, committed, or present in branch history. When the host can run Python scripts, prefer `scripts/check_clean_worktree.py`, `scripts/check_state_not_staged.py <state-path> --base <target-ref>`, and `scripts/check_head_matches.py` (note: `check_head_matches.py` without `--remote` is a local sanity check only; the authoritative check is the host's live head plus the expected-head-SHA merge precondition).

Use the host's normal merge operation (or merge queue/train where configured) with an expected-head-SHA precondition where supported. For merge queues/trains or squash/rebase merges, the reviewed head SHA gates entry to the merge or queue, while the landed integration commit's checks serve as post-merge evidence; a queue ejection or conflict resets to TEST (and REVIEW if code changed). If the head moves before merge, stop, refresh evidence, and repeat affected gates. If protection state cannot be observed or enforced, do not merge. If merge is unavailable, leave a reviewable change request and report the blocker.

After merge, confirm the landed commit/ref and required post-merge checks. Run configured health checks and verify tracker completion. Use non-closing tracker references (or reopen if auto-closed at merge) when post-merge verification is a completion criterion. A merge API response alone is not post-merge verification.

If post-merge verification fails, halt the batch immediately, record full failure evidence, and do not start new items from a broken integration branch. Propose (do not perform unless separately and explicitly authorized) a revert change request through the same review and CI gates.

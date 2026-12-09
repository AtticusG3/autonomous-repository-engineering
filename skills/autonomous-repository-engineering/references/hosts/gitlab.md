# GitLab host reference

Load this reference **only** after discovery confirms the repository is hosted on GitLab. Authenticate REST calls with `GITLAB_TOKEN` from the environment (`PRIVATE-TOKEN: $GITLAB_TOKEN`); never print, log, persist, or commit the token. `glab` is optional — use the REST equivalents below via `curl` or Python stdlib when `glab` is absent.

## Required checks and exact-SHA status

- Inspect the merge request's exact head SHA (`diff_refs.head_sha` or `sha`) and pipeline status:
  - `glab mr view <mr>` — REST equivalent: `GET /api/v4/projects/:id/merge_requests/:mr_iid`
  - `GET /api/v4/projects/:id/repository/commits/:sha/statuses` and `GET /api/v4/projects/:id/merge_requests/:mr_iid/pipelines`
- Confirm the latest pipeline for the exact candidate SHA (or merged-result pipeline if configured) has status `success`. Pending, canceled, skipped, or failed required jobs are not success.

## SHA-bound approvals and stale-approval dismissal

- Inspect approval state via `GET /projects/:id/merge_requests/:mr_iid/approvals` (verify exact fields in GitLab's Merge Request Approvals API docs for your GitLab edition/tier).
- Require "Reset approvals on push" (`reset_approvals_on_push`, or the equivalent approval rule) to be enabled. Because GitLab's MR approvals API lists approvers without binding each approval to a commit SHA, if `reset_approvals_on_push` is disabled, treat approval freshness as **unverifiable** and stop before merge (approval timestamps versus push events are supporting evidence only, not a reliable gate).
- Approvals posted by the agent, its subagents, or any account it controls never satisfy required human/maintainer approval gates.

## Merge trains and squash/rebase behavior

- When **Merge Trains** are enabled, the reviewed head SHA gates adding the MR to the train.
- For merge trains, squash merges, or rebase/fast-forward merges, the landed commit SHA on the target branch may differ from the MR head SHA. Verify post-merge checks on the landed target-branch commit.
- If the MR is dropped from the merge train, reset to `TEST` (and `REVIEW` if code changed).

## Auto-close keywords and how to avoid them

- GitLab auto-closes issues on merge when the MR description or commit messages contain closing patterns such as `Closes #123`, `Fixes #123`, or `Resolves #123` (configurable per project).
- When post-merge verification is a completion criterion, use non-closing references (for example, `Relates to #123`), or reopen the issue if it auto-closed before verification completes.
- If the issue tracker is separate from the code host (for example, Jira or Linear), apply the tracker's own closing and claim rules from discovery.

## Expected-head-SHA merge preconditions

- Pass `sha=<expected_head_sha>` to `PUT /projects/:id/merge_requests/:mr_iid/merge` (or the equivalent `glab` flag; verify in the host's docs) so GitLab rejects the merge with HTTP 409 if the MR head moved.

## Branch protection visibility

- Inspect protected branch rules via `GET /projects/:id/protected_branches` (requires appropriate project permissions; verify in GitLab's Protected Branches API docs).
- If protection or approval rules cannot be observed due to insufficient permissions, do not merge; stop and report the visibility limitation.

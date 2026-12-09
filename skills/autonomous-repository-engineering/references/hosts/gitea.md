# Gitea host reference

Load this reference **only** after discovery confirms the repository is hosted on Gitea (or Forgejo). Authenticate REST calls with `GITEA_TOKEN` (or `FORGEJO_TOKEN`) from the environment (`Authorization: token $GITEA_TOKEN`); never print, log, persist, or commit the token. `tea` is optional — use the REST endpoints below via `curl` or Python stdlib when `tea` is absent.

## Required checks and exact-SHA status

- Inspect combined commit statuses for the exact candidate head SHA:
  - `GET /api/v1/repos/{owner}/{repo}/commits/{ref}/status` (pass the exact head SHA as `{ref}`)
- Verify every required status context from branch protection is present and `success`. Pending, error, failure, or missing contexts are not success.

## SHA-bound approvals and stale-approval dismissal

- Inspect PR reviews via `GET /api/v1/repos/{owner}/{repo}/pulls/{index}/reviews`.
- Each review includes `commit_id` and `stale` (verify exact fields in your Gitea version's Swagger/API docs). Treat any review with `stale: true` or a `commit_id` that does not match the current head SHA as invalid.
- Approvals posted by the agent, its subagents, or any account it controls never satisfy required human/maintainer approval gates.

## Merge queues and squash/rebase behavior

- Gitea supports merge, rebase, rebase-merge, and squash merge styles (`Do` parameter in the merge API; verify supported styles and any merge-queue plugins in your instance's docs).
- For squash or rebase merges, the landed commit SHA on the target branch differs from the PR head SHA. Verify post-merge checks on the landed target-branch commit.

## Auto-close keywords and how to avoid them

- Gitea auto-closes referenced issues on merge when PR bodies or commit messages contain keywords such as `Closes #123`, `Fixes #123`, or `Resolves #123`.
- When post-merge verification is a completion criterion, use non-closing references (for example, `Relates to #123`), or reopen the issue if it auto-closed before verification completes.
- If the issue tracker is separate from the code host (for example, Jira or Linear), apply the tracker's own closing and claim rules from discovery.

## Expected-head-SHA merge preconditions

- Pass `head_commit_id` in `POST /api/v1/repos/{owner}/{repo}/pulls/{index}/merge` (verify support in your Gitea version's API docs) so the merge fails if the PR head moved. If the instance does not support `head_commit_id`, re-read the PR head immediately before merge and stop if it changed.

## Branch protection visibility

- Inspect branch protection via `GET /api/v1/repos/{owner}/{repo}/branch_protections/{name}`.
- Reading branch protections may require elevated repository permissions; if unavailable, do not assume protection is absent — stop before merge and report.

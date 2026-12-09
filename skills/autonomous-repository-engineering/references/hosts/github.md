# GitHub host reference

Load this reference **only** after discovery confirms the repository is hosted on GitHub. Authenticate REST calls with `GITHUB_TOKEN` (or `GH_TOKEN`) from the environment (`Authorization: Bearer $GITHUB_TOKEN`); never print, log, persist, or commit the token. `gh` is optional — use the REST equivalents below via `curl` or Python stdlib when `gh` is absent.

## Required checks and exact-SHA status

- Read check runs and commit statuses for the exact head SHA:
  - `gh pr checks <pr>` (verify the PR's current `headRefOid` matches the reviewed SHA) — REST equivalent: `GET https://api.github.com/repos/{owner}/{repo}/pulls/{pull_number}` (inspect `head.sha`)
  - `gh api repos/{owner}/{repo}/commits/<sha>/check-runs` — REST: `GET https://api.github.com/repos/{owner}/{repo}/commits/{sha}/check-runs`
  - `gh api repos/{owner}/{repo}/commits/<sha>/status` — REST: `GET https://api.github.com/repos/{owner}/{repo}/commits/{sha}/status`
- Compare against required status check contexts from branch protection or repository rulesets. Pending, skipped unexpectedly, missing, or stale checks are not success.

## SHA-bound approvals and stale-approval dismissal

- Inspect reviews via `gh pr view <pr> --json reviews,headRefOid` or `gh api repos/{owner}/{repo}/pulls/<pr>/reviews` — REST: `GET https://api.github.com/repos/{owner}/{repo}/pulls/{pull_number}/reviews`.
- Each review includes a `commit_id`. Treat any approval whose `commit_id` does not match the current `headRefOid` as stale, even if the repository has not enabled "Dismiss stale pull request approvals when new commits are pushed".
- Approvals posted by the agent, its subagents, or any account it controls never satisfy required human/maintainer approval gates.

## Merge queues and squash/rebase behavior

- When a merge queue is enabled on the target branch, the reviewed head SHA gates **entry** to the queue (`gh pr merge <pr> --auto` or queue API; verify exact flags in GitHub CLI docs).
- For merge queues, squash merges, or rebase merges, the landed commit SHA on the target branch differs from the PR head SHA. Verify post-merge checks on the landed target-branch commit.
- If the PR is ejected from the merge queue or fails queue checks, reset to `TEST` (and `REVIEW` if code changed).

## Auto-close keywords and how to avoid them

- GitHub auto-closes linked issues on merge when the PR body or commit messages contain keywords such as `Closes #123`, `Fixes #123`, or `Resolves #123`.
- When post-merge verification is a completion criterion, use non-closing references (for example, `Relates to #123` or `Tracks #123`) in the PR description and commits, or reopen the issue if it auto-closed before verification completes.
- If the issue tracker is separate from the code host (for example, Jira or Linear), apply the tracker's own closing and claim rules from discovery.

## Expected-head-SHA merge preconditions

- Use `--match-head-commit <sha>` with `gh pr merge` — REST equivalent: `PUT https://api.github.com/repos/{owner}/{repo}/pulls/{pull_number}/merge` with JSON body `{"sha": "<expected_head_sha>"}` so GitHub rejects the merge if the branch head moved.

## Branch protection visibility

- Inspect branch protection or rulesets via:
  - `gh api repos/{owner}/{repo}/branches/{branch}/protection` — REST: `GET https://api.github.com/repos/{owner}/{repo}/branches/{branch}/protection`
  - `gh api repos/{owner}/{repo}/rules/branches/{branch}` — REST: `GET https://api.github.com/repos/{owner}/{repo}/rules/branches/{branch}`
- Reading branch protection may require repository admin or specific read permissions; if the API returns 403/404 and protection state cannot be confirmed, do not assume protection is absent — stop before merge and report.

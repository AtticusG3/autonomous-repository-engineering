# Unattended and multi-repository autonomy

This reference defines the operating rules for long-running, unattended backlog execution across one or more repositories while preserving every safety gate. Where a rule here and another rule disagree, the stricter rule wins.

## 1. CI gates depend on the repository

During discovery, check for CI gates across all three signals and record the evidence either way:

- Required status contexts in branch protection or repository rulesets.
- CI configuration that runs on change requests (`.github/workflows`, `.gitea/workflows`, `.forgejo/workflows`, `.gitlab-ci.yml`, `.woodpecker.yml`, `.drone.yml`, `Jenkinsfile`).
- Any commit status or check run reported on the candidate head SHA.

Rules:

- **When any CI gate exists:** every discovered CI gate is mandatory and must succeed on the exact candidate head SHA. Pending, missing, skipped, or ambiguous results are not success. A configured CI whose runner never reports counts as **blocked**, not absent.
- **Only when discovery proves no CI exists:** the test gate is the full discovered local test suite passing on the exact candidate head SHA in a clean worktree and including the item's new tests, plus independent review. If the repository has no existing test command, the new tests added for the item must exist and pass.
- **Never edit or disable CI configuration** to make checks green.

## 2. Self-merge when every gate is green

When every merge-policy gate is green for the exact candidate head SHA, merge the change request yourself using the expected-head-SHA precondition. Do not wait for a human, bot, or outside process unless repository protection requires one.

- A required human/maintainer approval cannot be satisfied by the agent, its subagents, or any account it controls: stop that item, record the blocker, and continue with other eligible items.
- Branch protection must still be observable before merge. A readable "no protection" response counts as observed; an authorization failure (such as HTTP 403) does not — stop before merge and report.

## 3. Bounded CI wait

Configure `Maximum wait for a pending CI run before the item is blocked` in `templates/project-config.md` (default: 60 minutes per run; never unlimited).

When a pending CI run exceeds the configured wait limit, mark the item **blocked** with the run/check evidence and continue with other eligible items.

## 4. No external tooling required

Only `git`, a shell, and the host REST API (via `curl` or Python stdlib `urllib.request`) are required. Host CLIs (`gh`, `glab`, `tea`), the bundled Python scripts, and optional adapter agents are conveniences; when any is missing, fall back to plain `git` or REST API calls and record the fallback.

- Read API tokens from the environment (`GITEA_TOKEN`, `FORGEJO_TOKEN`, `GITHUB_TOKEN` / `GH_TOKEN`, `GITLAB_TOKEN`). Never print, log, persist in state files, or commit any token.
- If no token is available in the environment, perform discovery and local work only, then stop before the first tracker or remote write and report.

## 5. Fresh-context review in Claude Code

In Claude Code, dispatch the independent reviewer as a **new** `Agent` subagent (either general-purpose or the bundled read-only adapter agents). Never use `fork`, which inherits the implementer's conversation context. Dispatch a separate new subagent for the adversarial security review variant.

## 6. Claiming items

To claim an eligible item:

1. Assign the item to the token's own user account.
2. Post a short claim comment recording the start of work.
3. Re-read the item immediately to confirm no other assignee appeared concurrently.
4. Skip items already assigned to someone else.

## 7. Long runs and durable state

- Default durable state path: `~/.local/state/autonomous-repository-engineering/<host>/<owner>/<repo>/state.md`, with file mode `600` (owner read/write only).
- Retry and remediation limits are tracked **per item** and survive restarts or context compaction.
- A blocked item never stops the batch; record its evidence and continue with other eligible items. Only a **post-merge verification failure** halts the batch.

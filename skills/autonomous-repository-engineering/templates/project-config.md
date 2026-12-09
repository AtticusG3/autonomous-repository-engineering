# Project operating configuration

Complete and persist before execution. Values marked **required** must be discovered with evidence or clarified with the user. `unknown` is not a safe default.

## Required

- Repository identity and canonical working directory:
- Tracker type, project/query scope, and access:
- User-authorized goal and batch/stop boundary:
- Completion and post-merge verification criteria:
- Required CI checks and how their exact-commit status is established (or recorded evidence that the repository has no CI gates):
- Independent reviewer capability and how fresh context is ensured:
- Security-review conditions and required human approvals:
- Safe claim/coordination and isolated-worktree strategy:
- Durable execution-state location (outside the working tree or git-ignored) and access controls:
- Required branch protection and merge policy evidence:

## Discover or clarify

- Integration branch/ref:
- Tracker status, labels, priorities, dependencies, and exclusions:
- Build, test, lint, security, and health commands:
- Change request (PR/MR) conventions, changelog policy, and merge method/queue:
- Infrastructure failure diagnosis and escalation path:

## Optional, bounded

- Maximum batch size:
- Maximum remediation rounds (default: 2; never unlimited):
- Maximum transient retry count (default: 2; never unlimited):
- Maximum wait for a pending CI run before the item is blocked (default: 60 minutes per run; never unlimited):
- Advisory checks and reporting cadence:
- User-approved project-specific exclusions:

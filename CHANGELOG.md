# Changelog

## 2.0.0 - 2026-12-09

### Breaking changes
- **Standard skill directory layout:** Moved `SKILL.md`, `references/`, and `templates/` into `skills/autonomous-repository-engineering/`. Update manual install commands to copy the single `skills/autonomous-repository-engineering` folder.

### Added
- `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` manifests for Claude Code plugin/marketplace installation, auto-discovering the skill and wiring the optional read-only reviewer subagents (`agents` list of `.md` paths).
- Compact, security-audited agent-assisted install prompt leading `README.md`, with manual POSIX/PowerShell/plugin steps collapsed.
- Host-neutral `references/reviewer-brief.md` (with adversarial security variant) and optional read-only Claude Code subagent adapters under `adapters/claude-code/agents/` (`independent-reviewer`, `security-reviewer`, `ci-diagnoser`).
- On-demand host references under `references/hosts/` (`github.md`, `gitlab.md`, `gitea.md`) loaded only after host discovery, including separate-tracker guidance and GitLab's `reset_approvals_on_push` stop-if-disabled rule.
- `references/failure-diagnosis.md` for classifying code, environment, and infrastructure failures and bounding retries.
- Deterministic Python 3.10+ git check scripts under `skills/autonomous-repository-engineering/scripts/` (`check_state_not_staged.py` with required `--base` branch-history, `.gitignore`, and `.git/` checks; `check_head_matches.py` with full-SHA validation and `--remote` fetch; `check_clean_worktree.py` with NUL-delimited porcelain parsing, UTF-8 handling, and JSON-on-crash) with temporary-repo unit tests in `tests/test_scripts.py`.
- GitHub Actions CI workflow (`.github/workflows/validate.yml`) running unit tests on `main` pushes and pull requests across Ubuntu and Windows (Python 3.10 and 3.12), with actions pinned to full commit SHAs.

### Changed
- Closed F2 approval wording gap unconditionally across `SKILL.md`, `references/independent-review.md`, and `references/merge-policy.md`: even when posting is configured, agent/subagent approvals never satisfy required human/maintainer approval gates.
- Updated `references/discovery.md` to explicitly name repository instruction files (`AGENTS.md`, `CLAUDE.md`, `.cursor/rules/`, `.github/copilot-instructions.md`, `CONTRIBUTING.md`) as non-overriding guidance.
- Clarified in `README.md` and this changelog that `tests/fixtures/` are scenario specifications documenting intended behavior (correcting the earlier `1.0.0` "validation fixtures" phrasing without altering the released `1.0.0` entry).

## 1.1.0 - 2026-12-09

- Add explicit post-merge verification failure path (halt batch, record evidence, propose revert through normal gates).
- Prohibit agent- or subagent-posted approvals from satisfying required human/maintainer approval gates.
- Document merge queue/train and squash/rebase SHA semantics and non-closing tracker references for post-merge verification.
- Require durable execution state to live outside the working tree (or git-ignored) and stay out of commits.
- Neutralize change-request (PR/MR) wording and standardize completion count categories across skill, references, and templates.
- Scope policy lint tests to owning files, fix frontmatter name length check, and document fixtures as scenario specifications.
- Expand install instructions with Claude Code paths, PowerShell commands, and Windows `core.longpaths=true` guidance.

## 1.0.0 - 2026-12-09

- Initial portable backlog engineering lifecycle, security policy, durable state, and validation fixtures.

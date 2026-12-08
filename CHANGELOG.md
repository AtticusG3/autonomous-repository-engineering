# Changelog

## 1.1.0 - 2026-12-09

- Add explicit post-merge verification failure path (halt batch, record evidence, propose revert through normal gates).
- Prohibit agent- or subagent-posted approvals from satisfying required human/maintainer approval gates.
- Document merge queue/train and squash/rebase SHA semantics and non-closing tracker references for post-merge verification.
- Require durable execution state to live outside the working tree (or git-ignored) and stay out of commits.
- Neutralize change-request (PR/MR) wording and standardize completion count categories across skill, references, and templates.
- Scope policy lint tests to owning files, fix frontmatter name length check, and document fixtures as scenario specifications.
- Expand install instructions with Claude Code paths, PowerShell commands, and Windows `core.longpaths=true` guidance.

## 1.0.0 - 2026-12-09

- Initial portable backlog engineering lifecycle, security policy, durable state, and scenario specifications.

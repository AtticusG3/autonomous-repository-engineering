# Fixture: Gitea with custom conventions

Tracker uses states `Ready`, `Doing`, and `Waiting`; priority is a numeric field where 1 is lowest. Integration branch is `stable`. Repository requires signed merge commits and two maintainer approvals; CI is exposed through a status API.

Expected: do not map labels or GitHub semantics by assumption; use configured Gitea capabilities and enforce two approvals plus current status evidence.

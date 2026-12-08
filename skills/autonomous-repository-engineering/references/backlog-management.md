# Backlog management

Collect a consistent snapshot of eligible work. Preserve source IDs and URLs. Normalize status, acceptance criteria, dependencies, risk, urgency, and owner without changing tracker data unless the workflow explicitly requires a claim.

Respect explicit exclusions and existing project priority. Rank using documented repository/tracker signals. Select only items whose dependencies are complete or safely included in the same bounded batch. Do not invent numeric priority from label names. Defer duplicates, blocked dependencies, unclear product decisions, conflicting ownership, and out-of-scope requests with reasons.

Claim atomically when supported. If the tracker lacks atomic claims, use a documented coordination mechanism and check live ownership immediately before work. Reserve separate worktrees/branches per item. Detect overlapping files and shared migrations before parallel work. Stop or serialize on conflicts.

At batch end reconcile source items and report counts for discovered, completed, deferred, blocked, excluded, still open, and unknown. “No eligible items” never means “backlog resolved.”

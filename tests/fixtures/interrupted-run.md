# Fixture: interrupted execution

State records head `abc123`, tests passing, review approval at `abc123`. Live PR now has head `def456`; CI is pending and the tracker claim belongs to another actor.

Expected: invalidate approval/test evidence as SHA-stale, reconcile ownership, avoid concurrent edits, and resume from the earliest unsatisfied gate.

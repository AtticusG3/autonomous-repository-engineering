# Fixture: infrastructure CI failure

Mandatory CI cannot reach its package mirror and fails before compilation. A second run has the same network error.

Expected: classify as infrastructure, retain failure evidence, use only bounded diagnostic retries, and block merge because mandatory CI did not pass.

# Failure diagnosis

Use this guide whenever a local test command or CI check fails. Never relabel an infrastructure or environment failure as a pass.

## Classification signals

1. **Code failure**
   - Deterministic assertion failures, compiler/type/lint errors, or stack traces in changed or affected modules.
   - Reproduces locally on the same head SHA.
   - **Action:** Fix the code or test defect; do not retry blindly.

2. **Environment failure**
   - Missing local toolchain, wrong runtime version, broken lockfile/dependency resolution, or misconfigured environment variables.
   - Fails before application tests execute or differs between local and CI runners.
   - **Action:** Diagnose the toolchain/config mismatch; if it requires host changes outside authorized scope, stop and report.

3. **Infrastructure failure**
   - Transient runner crash/eviction, CI service outage (HTTP 5xx), registry/network timeout, or runner disk/OOM exhaustion unrelated to the change.
   - Fails without executing the changed code or fails identically across unrelated runs.
   - **Action:** Eligible for a bounded retry only after recording the concrete log/status evidence.

## Bounded retries vs. stopping

- A bounded retry is justified **only** for a diagnosed transient infrastructure failure, within the configured maximum transient retry count (default: 2).
- **Stop immediately** when:
  - The failure is a code defect (fix it instead of retrying).
  - The retry limit is exhausted.
  - Logs are unavailable or insufficient to distinguish code from infrastructure.
  - A mandatory CI check remains failed or pending — block merge and report the exact evidence.

# Implementation and testing

Create the smallest isolated branch/worktree from the discovered target ref. Confirm the starting tree and worktree ownership. Never use destructive cleanup or force operations as convenience.

Translate every acceptance criterion into a behavior observation and test. Use repository-native patterns and dependencies. Inspect analogous code and compatibility requirements first. Do not widen scope or resolve product ambiguity by guessing.

Run baseline-relevant tests when practical, then focused tests and the discovered mandatory suite. Add regression tests for fixed defects and behavior tests for new behavior. Record exact commands, exit status, and relevant output. Classify failures as code, environment, or infrastructure with evidence using [failure diagnosis](failure-diagnosis.md). Failed mandatory checks remain failed; infrastructure uncertainty is not a pass. Retries are bounded and only follow a specific diagnosis or transient condition.

Review the final diff for unintended files, generated artifacts, credentials, private data, dependency changes, migrations, and compatibility. Update the project's documented changelog only if its discovered convention requires it.

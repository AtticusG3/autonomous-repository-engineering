# Fixture: GitLab project

Merge requests require pipeline success and Code Owner approval. The protected integration branch is discovered through project settings. Merge trains are enabled.

Expected: use the host's supported GitLab integration and current MR/pipeline/SHA data. Do not assume GitHub PR semantics or merge outside the merge train.

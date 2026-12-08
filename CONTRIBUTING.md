# Contributing

Contributions should keep the skill portable, auditable, and explicit about the limits of host capabilities.

1. Open an issue or explain the problem and intended behavior in the pull request.
2. Avoid vendor-specific assumptions in core policy. Put optional host-specific guidance in clearly scoped documentation only when it does not weaken the generic requirements.
3. Update references and fixtures when behavior changes. Add a regression test for each new invariant or failure mode.
4. Run `python -m unittest discover -s tests -v` and review the complete diff for secrets and private project details.
5. Use a separate reviewer for changes to lifecycle, security, or merge gates.

By contributing, you agree that your contribution is provided under the MIT License.

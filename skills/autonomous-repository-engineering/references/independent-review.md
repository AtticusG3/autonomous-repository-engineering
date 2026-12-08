# Independent review

The reviewer must use a fresh context with no implementation conversation or hidden rationale. Provide the acceptance criteria, repository guidance, full diff, test evidence, and exact candidate head SHA. Ask for defects, regressions, missing tests, scope mismatches, and severity-ranked findings with file/line evidence.

The implementer cannot count self-review or a second pass in the same context as independent review. Approvals produced by the agent, its subagents, or any account it controls never count toward required human or maintainer approvals; record independent review as evidence rather than posting a platform approval unless the user explicitly configures otherwise. If no separate reviewer capability exists, stop before merge and disclose the limitation.

Bind every review result to the reviewed SHA. Any subsequent commit or changed head invalidates approval; request a fresh review of the new SHA. Remediation is bounded by the configured maximum. Critical and High findings must be resolved and verified; any unresolved Critical or High finding blocks merge. Lower-severity accepted risks require explicit policy authorization and documentation.

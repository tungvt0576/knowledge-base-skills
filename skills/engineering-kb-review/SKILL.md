---
name: engineering-kb-review
description: Review an as-is Java or Spring Boot Detailed Design against a pinned repository commit, database metadata and tests. Use to check claim evidence, detect omitted behavior and report differences between BA, source, schema and runtime.
---

# Engineering KB Review

Confirm the feature scope and source commit from `feature.json`. Compare release and environment only when those identities are evidenced. A branch name alone is insufficient to identify a deployment.

## Build the inventory first

Read the scoped source at the pinned commit. Where the toolkit is available, start from `python kb.py scan` and open relevant locations with `git show <sha>:<path>`. Follow the wiring and both successful and failed paths. Record externally visible outcomes and changes to data, transaction boundaries, state and integration effects. Treat scanner matches as leads. Capture test outcomes separately from test source and record which runtime environment produced an observation.

## Check both directions

1. Compare the independent inventory with `dd.md`. Flag missing entry points, branches, errors and side effects in scope.
2. Run `python kb.py gate --repo <source-repo> --feature <feature-dir>` when the feature manifest is present. Check each critical claim against the cited source or artifact, including profile or schema assumptions. Verify that the evidence supports the actual wording.
3. Record disagreements with BA, other commits or observed runtime, with the sources and an owner for confirmation. Mark unknowns explicitly.

For Spring, confirm proxy entry and transaction configuration before claiming rollback. Check handler advice before equating a thrown exception with a returned error. Follow JPA naming or explicit SQL and confirm the physical schema through metadata. An event publish call on its own establishes only that the call exists on that path. Check the test or trace for the specific delivery outcome being described.

Return severity, claim or omitted behavior, source locator, impact, suggested correction and owner where confirmation is needed. Use `templates/review.md` when present. Mark a wrong critical business rule, misleading baseline, invented technical reference or omitted critical data effect as blocking. State which scenarios could be checked and which remain unknown.

---
name: swiftedmind-review
description: Review a SwiftedMind code change or diff for regressions and concrete maintenance costs. Use for standalone code reviews. Defer to a requested review workflow when it provides its own brief.
---

# Review a change

Review only the requested comparison. Use the project's product and architecture decisions as contracts. Trace a concrete trigger to changed code, a failing check or a violated contract. Give simplicity equal weight with correctness when extra state, duplication, concurrency or abstraction imposes a material cost. A test that restates the implementation provides no regression evidence.

Lead with findings ordered by severity. Include location, trigger, evidence, impact and the smallest safe fix in each.

- P0 covers catastrophic failure, security compromise or data loss.
- P1 covers likely functional regressions, broken contracts or serious reliability issues.
- P2 covers high-confidence maintainability, performance or testability problems with material future cost.

Omit P3, style-only, pre-existing, speculative and duplicate findings. If none qualify, say “No material findings”. Report meaningful uncertainty and missing verification separately. A review alone leaves the checkout unchanged.

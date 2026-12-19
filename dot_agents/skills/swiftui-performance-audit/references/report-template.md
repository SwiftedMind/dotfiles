# Performance findings

Lead with what the user experiences and the strongest supported conclusion. Keep code-only hypotheses separate from recorded causes. Include only relevant sections.

- **Reproduction** — action, fixture, hardware, OS, Xcode, revision, isolation, optimization and repetitions.
- **Timing** — label the metric, units, sample count, spread and measurement method. Compare matching runs. Show individual results when there are few. Separate unprofiled results from diagnostic runs.
- **Evidence** — link the local trace, run, selected range and small graph excerpt. State whether SwiftUI updates, causal links and symbols were present. Give the observed path from change to view, cost and frequency in context. Correlate with samples or hitches.
- **Interpretation** — distinguish required work from a suspected excess. Explain any missing link, mixed interactions, changed thermal state or capture overhead that limits the conclusion.
- **Outcome** — describe the fix and validation if authorized. Otherwise suggest one experiment that would distinguish the leading explanations. Flag real touch or feel checks.

Keep captures, symbol files, device identifiers, paths and raw backtraces local. Redact examples before sharing. Omit empty tables and invented thresholds.

---
name: swiftui-performance-audit
description: Diagnose SwiftUI hitches, slow rendering, frequent updates and CPU spikes with Instruments, xctrace, Cause & Effect graphs and repeatable measurements on Apple platforms.
---

# SwiftUI performance audit

Start with the interaction the person experiences. Connect a measurable cost to a specific update, then follow its cause. A large view hierarchy or a busy graph alone is weak evidence.

## Establish a baseline

- Follow the checkout and [SwiftedMind Apple](../swiftedmind-apple/SKILL.md) for builds, isolated identities, device control and cleanup. Respect read-only requests. Look for an existing replay, fixture, signpost or trace before adding instrumentation or asking for a recording.
- Define one action and one outcome. Record the device, OS, Xcode, revision, build flags, data size, warm or cold state and how the action was triggered. Prefer an optimized inspection build with symbols. Keep test credentials and storage isolated.
- Repeat on the same hardware **without Instruments** for timing. Keep actual frame presentation, display callback gaps, time inside a handler and touch latency separate. Never infer gesture feel from a scripted replay.
- Read the relevant state writes, view inputs and rendering path. Use [code review prompts](references/code-smells.md) for hypotheses. If a trace is unavailable, state what remains unmeasured.

## Investigate

Follow the [recording and analysis guide](references/profiling-intake.md). Run the bundled helper with Python 3 from this skill's directory. It only reads recordings and writes requested reports. Use the same developer directory for recording and analysis.

1. For a SwiftUI interaction, record the shortest meaningful window with the SwiftUI template. For memory growth use Allocations or a memory graph. For GPU or presentation problems use Animation Hitches or a relevant graphics instrument. For a blocked thread inspect Hangs and thread states.
2. Check the target, run, interaction and data coverage. A successful export and a SwiftUI track can both coexist with zero updates. In that case retain usable samples, report the gap and correct the capture before making claims about dependencies.
3. Rank expensive individual updates and frequent short ones separately. Correlate with Time Profiler and hitches in the same interval. Inspect the specific update's incoming changes and downstream views with the Cause & Effect Graph when supported. Confirm the interpretation against the source. Keep graph exports bounded.
4. Explain what work is necessary for the interaction, what appears avoidable and how much it costs. Show a short observed path when useful. Treat missing edges and abbreviated property labels cautiously.
5. For an authorized fix, change one cause at a time. Repeat the same trace and separate unprofiled measurements. Check the interaction still works, including visual feedback and the final state. A reduction in updates alone does not establish a speedup.

Recordings often take several gigabytes. Save them in a temporary folder under `/tmp`, and keep only the exports, reports and screenshots with the project. Delete your recordings once the fix is verified and the report is written. If Dennis asks to keep one, give its location and size.

Report the [evidence and remaining gaps](references/report-template.md). Avoid blanket rewrites, speculative caching and pass/fail gates based on raw graph differences.

## Further reading

- [SwiftUI in Instruments](references/optimizing-swiftui-performance-instruments.md)
- [View updates and hitches](references/understanding-improving-swiftui-performance.md)
- [Demystify SwiftUI performance](references/demystify-swiftui-performance-wwdc23.md)
- [Understanding hangs](references/understanding-hangs-in-your-app.md)
- Check the installed CLI help and current Apple documentation when Xcode capabilities change.

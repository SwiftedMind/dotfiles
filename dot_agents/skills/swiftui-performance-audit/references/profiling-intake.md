# Recording and interpreting a SwiftUI interaction

Run examples from the shared skill directory. Substitute paths, process IDs and ranges from the current session. Keep raw recordings and exports in a new private folder outside shipped resources. They can contain app data, file paths and backtraces.

## Before recording

1. Check `xcode-select -p`, any shell `DEVELOPER_DIR` override, `xcodebuild -version`, `xcrun --find xctrace` and `python3 scripts/swiftui_trace.py`. Xcode supplies Instruments. A standalone Command Line Tools receipt does not identify the active Xcode.
2. Check `xcrun xctrace list devices` and the target's state. Use project instructions and the shared Apple skill. Prefer a local, disposable fixture with a fixed seed and the same orientation, data volume, thermal conditions and visible content. Check whether the app is already running before launching a replacement.
3. Build the isolated target with symbols. Keep its configuration and signing. Prefer optimization when supported and record any overrides. A Debug inspection build with optimizations can still have debug-only behavior. Do a timing pass without Instruments and confirm the replay actually finished.
4. Choose the shortest capture that includes the triggering event. Prefer named Points of Interest intervals around existing replay steps. Use static signpost names, unique IDs and non-sensitive step labels with balanced begin and end markers. Keep metadata private unless it is known-safe.

## Capture

Use the active T3 device rules for simulators. The following launch example is for an authorized physical device with the inspection app already installed. On macOS use the exact built app path. Pass app arguments after the bundle ID or executable. Use a fresh path for each run.

```sh
xcrun xctrace record --device "$DEVICE" --template SwiftUI --time-limit "$LIMIT" \
  --output "$TRACE" --launch -- "$BUNDLE_ID" "$@"
```

Prefer a profiler launch for complete SwiftUI evidence. When an existing process must stay running, try `--attach "$PID"` in place of the launch clause, then verify event coverage. An attach can miss setup or lack SwiftUI events. Avoid all-process capture. Check `xcrun xctrace record --template SwiftUI --show-recording-options` before using optional layout tracing. Extra probes can perturb the interaction.

Wait for the recorder to exit successfully. Finalization can take minutes after the time limit. A trace bundle can exist while the template is still missing. Keep stderr separate from JSON, review recording warnings and check the app's own output for completion. If a probe ends during a step, do not treat that step as complete.

## Choose a window

```sh
xcrun xctrace list runs --input "$TRACE"
xcrun xctrace toc "$TRACE" --run "$RUN"
python3 scripts/swiftui_trace.py "$TRACE" --run "$RUN" --regions
```

Confirm the target, recording mode, duration, termination and run. Use the actual track names and focus destinations from the table of contents. A listed schema only advertises a capability. Inspect the returned rows before drawing conclusions. For repeated labels, check the process, occurrence and time. Include preceding state changes or trailing asynchronous work with an explicit range when needed.

## Find a cause with Xcode 27.3 or later

Use a fresh output directory for each command. The helper uses standard Python and the selected Xcode, with no network or third-party packages. Its default pass exports long updates and the graph outline. Add `--summary` for all updates grouped by process, module and view. This can take considerably longer. If there are no long updates, the helper checks for update work in the hierarchy or summary. A nonzero exit indicates missing evidence or a tool error. Inspect any partial data and warnings before retrying.

```sh
python3 scripts/swiftui_trace.py "$TRACE" --run "$RUN" --region "$REGION" --out "$REPORT" --summary
python3 scripts/swiftui_trace.py "$TRACE" --run "$RUN" --region "$REGION" --cpu --out "$PROFILE"
python3 scripts/swiftui_trace.py "$TRACE" --run "$RUN" --region "$REGION" --view "$VIEW_NAME" --out "$VIEWS"
python3 scripts/swiftui_trace.py "$TRACE" --run "$RUN" --region "$REGION" --focus "$ROW" --out "$FOCUSED"
python3 scripts/swiftui_trace.py "$TRACE" --run "$RUN" --region "$REGION" --seed "$NODE" --depth 1 --out "$SEEDED"
```

- Choose one path. For a slow event use the **row ID** from `long-updates.json` with `--focus`. For frequent short updates, find the relevant view or state in `nodes.json` and use its **graph ID** with `--seed`. IDs from the two lists are distinct. A region ID selects time only. Keep the same trace, run, detail, filters and time bounds. Replace `--region "$REGION"` with `--start 3s --duration 500ms` for an explicit interval. Omit `--run` for a single run.
- Read `graph.json` for direction, labels, properties and backtraces. Match `outgoing[].to` to node IDs. Bounded exports may reference neighbors outside the JSON selection. The Markdown diagram can include extra boundary nodes. Count only the intended edges in JSON. Start at depth 1 and widen one step as needed. Avoid whole-graph exports on large recordings.
- For a suspected view, use `--view` with a name fragment to query All Updates without processing every view. Check the exact process, module, view and description in `views.json` before comparing. Report body counts from the corresponding body rows. Graph edge labels can differ substantially from update counts. A view that never appears in Long Updates can still do frequent work.
- The reported duration is time across updates. It is not a frame time. Never sum parent and child totals, overlapping downstream costs or edge labels for simultaneous changes. Rank by total work, frequency and worst event separately. Check which process and module own the rows. A graph may show just one property per edge. A view body update does not imply a rendered frame.
- For a suspected feedback loop, follow both directions through framework nodes. For an unexpected state write, resolve its backtrace and check the corresponding source. A property and a view appearing in the same graph do not establish a causal path.
- If the output is empty, check launch versus attach, OS and tool support, the correct process, run, interaction, marker completeness and range. Widen the time range to include the first change. Check recording warnings and retry a short launch if allowed. Empty data is inconclusive. An empty Long Updates list alone can be perfectly valid.

## Cross-check and drill down

Run `--cpu` independently on the same interval, even when SwiftUI data is missing. In the exported call tree follow `parentIndex` up from a heavy sample to find its thread and caller. A costly symbol lookup under `SwiftUITracingSupport` or `AGGraphAddTraceEvent` can be recording overhead. Confirm with a separate run without Instruments. The helper flags the largest matching branch when those symbols are visible. Its weight is inclusive and may overlap other samples. Absence of the warning does not prove a clean measurement.

Use the same run and exact bounds printed by the helper. Check `xcrun xctrace help show` and the trace's `toc` before using a detail on a different Xcode.

```sh
xcrun xctrace show "$TRACE" --run "$RUN" --time-start "$START" --duration "$DURATION" \
  --track 'Time Profiler' --calltree Profile --top-functions --format json
xcrun xctrace show "$TRACE" --run "$RUN" --time-start "$START" --duration "$DURATION" \
  --track Hitches --list 'All Hitches' --format json
```

Use CPU samples to locate expensive work on the relevant thread. Inspect actual hitch classifications and durations. Do not equate every row with a dropped frame. For source attribution, drop `--top-functions`, inspect the call tree with `--include-source-info`, then use `--source` with a call tree node. Use `--overview` to discover available dimensions, filters and focus destinations. For a more detailed graph use the exact full graph name in `toc`.

If frames show only app offsets, match binary and dSYM UUIDs using `xcrun dwarfdump --uuid`. Symbolicate to a new path and reselect the interval and nodes there.

```sh
xcrun xctrace symbolicate --input "$TRACE" --output "$SYMBOLICATED" --dsym "$DSYM"
```

On older Xcode use supported text summaries, the Instruments UI or `xcrun xctrace export --input "$TRACE" --toc` and targeted XPath queries for populated tables. Keep useful evidence even without graph export. Avoid parsing an entire trace into memory.

For repeat checks, keep the same build settings, device, state, action and data. Compare semantic view names, counts per action, durations and a matching unprofiled outcome. Repeat after changing a cause because another property can trigger the same view. Keep unstable IDs and raw diagram differences out of CI gates.

Apple documents [graph export](https://developer.apple.com/documentation/xcode-release-notes/xcode-27_3-release-notes), [SwiftUI update analysis](https://developer.apple.com/documentation/xcode/understanding-and-improving-swiftui-performance) and [the SwiftUI instrument](https://developer.apple.com/videos/play/wwdc2025/306/).

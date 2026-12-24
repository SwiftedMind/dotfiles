---
name: swiftedmind-apple
description: Build, test, profile or inspect SwiftedMind Apple apps with MobileBuildMCP and T3 device controls. Use for Apple validation and simulator work, including cleanup.
---

# Apple validation in T3 Code

Use the project's scheme, isolation rules and validation scope. Check the connected MobileBuildMCP tools and session defaults against `.mobilebuildmcp/config.yaml` before building. Use session-only overrides for the chosen profile or destination. Older plugin references to XcodeBuildMCP mean MobileBuildMCP (`mobilebuildmcp`, `MOBILEBUILDMCP_*`). MCP `env` and `testRunnerEnv` take arrays of `{ "key": "NAME", "value": "value" }`, project YAML uses mappings, and `xcode_ide_call_tool.arguments` takes a JSON-encoded string.

Use MobileBuildMCP for builds, tests, debugging and installation. Follow the active T3 device instructions for simulator interaction. Open the selected device in the Device panel, use its bound command for launches, deep links, input, settings and recording, and inspect with the panel screenshot tool. A script that drives the simulator also needs to follow this route unless Dennis explicitly requests a different one. On Mac, attach Computer Use to the exact built app path. Check changed UI visually and with accessibility evidence. Stop only the app processes you started unless asked to leave them running.

For SwiftUI profiling, use the shared [performance audit](../swiftui-performance-audit/SKILL.md). Prefer the project's isolated replay on physical hardware. Use the active Xcode's `xcrun xctrace` for Instruments recordings and analysis. Distinguish a profiler launch from attaching to an existing process. Respect the project's app identity and the device controls above.

Simulators are shared. Record which are already booted. Choose a free device on the newest compatible installed runtime, preferring a stopped one if ownership is unclear. If the default is busy or missing, use a suitable alternative for this session. Never take over another session. Keep IDs and OS versions out of shared defaults. Only create simulators or download older runtimes when asked.

A running simulator can lose touch or keyboard input. If input fails with `no usable touchscreen HID service` or `no usable keyboard HID service`, check the screen and retry once. If it fails again, restart that simulator so the check still gets done, even if you didn't boot it. Close your own device session, shut the simulator down, boot it and reopen it. If another session, test or recording is using it, leave it running and use a different free simulator. If the error survives one restart, switch simulators and mention it in your report. Report the check as unverified only when no suitable simulator works.

A simulator can also stop accepting tests. Most runs finish within two minutes, but Xcode waits about six before it reports `The test runner hung before establishing connection`. Run simulator tests through the CLI with a time limit, such as `timeout -k 10 180 mobilebuildmcp simulator test …`. Allow more for a cold build or a long suite. If the limit or that error ends a run whose build finished but whose tests never started, restart the simulator as above or switch to a free one, then run the tests again. Repeating them on the same simulator without a restart usually hangs again. Don't use the app on a simulator while its tests run, because that makes them fail.

The `dev.simslim.watch` LaunchAgent applies `~/.config/simslim/dev.json` and disables many background services. If a system feature fails, run `simslim doctor <udid> --requires <feature>` first. Restore the required services with `simslim enable <udid> <category>` using the active environment's device rules.

Keep simulators running throughout iteration. At task end, even without a commit, close your own automation sessions first. Shut down only simulators you booted, excluding those still in use elsewhere or requested to stay running. Verify they stay off. Preserve other sessions and previously running simulators, including any you restarted.

Keep release signing, distribution and external changes within the authorized scope. Report checks blocked by missing tools or hardware. Reserve timing, gesture feel, keyboard and haptic confirmation for Dennis’s physical device.

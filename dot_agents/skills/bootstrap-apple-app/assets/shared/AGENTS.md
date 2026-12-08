# __APP_NAME__

__APP_SUMMARY__

## Project structure

- `project.yml` is the source of truth for the Xcode project, signing, and build settings. `__APP_MODULE__.xcodeproj` is generated and not committed; only its `Package.resolved` and, once Xcode Cloud is set up, its `xcodecloud/manifest.json` are. Run `xcodegen generate` before the first build in a fresh checkout, after pulling or switching branches, and after changing `project.yml`; never hand-edit the generated project. Xcode Cloud generates it in `ci_scripts/ci_post_clone.sh`.
- `__APP_MODULE__/Shared` and `__APP_MODULE__/Platforms/__PLATFORM_NAME__` are synchronized source roots for the app and `__APP_MODULE__Previews`; `__APP_MODULE__Tests/` is the Swift Testing root. New files under those roots are included automatically, so do not edit target membership or regenerate only because a file was added.
- `SwiftUIPreviewPerformanceGuide.md` documents the preview architecture and its validation. Read it before changing preview target membership, app lifecycle, startup services, build scripts, resources, or dependencies used by previewable code.
- Keep `__APP_NAME__ Previews` library-only so Xcode hosts Canvas previews in `XCPreviewAgent`. Never add the app to that scheme or turn the preview target into an application. New shared files enter both synchronized targets automatically. Keep entry points and lifecycle composition in the excluded platform `App` folder; add other narrow preview exclusions for app entry points, app delegates, top-level scene or menu-bar shells, updater or telemetry startup, production plists, entitlements, and other app-only code or resources. Link dependencies imported by shared code to both targets.
- Preserve distinct app names and bundle IDs for Debug, VisualInspection, and Release. Reserve the canonical production identity for Distribution packaging.
- Swift toolchain: `.swift-version` is `6.2`; the deployment target is __PLATFORM_NAME__ __MINIMUM_OS__.
- Keep platform SDK, deployment, and device-family settings on targets. Reuse `Shared` when adding a platform later; introduce extra targets or modules only when requested.
- Start shallow: organize product code by feature, add platform clients around real OS integrations, and create shared design-system or dependency-container layers only when more than one concrete use requires them.

## Code review rules

- Tautological tests considered harmful.
- Review only the stated comparison and treat the product and architecture constraints above as contracts. Report only material issues introduced by the change, supported by a concrete trigger and code, test, or contract evidence. Omit speculative, pre-existing, duplicate, and style-only comments.
- Treat correctness and simplicity as co-equal review priorities. A correct change is still a material finding when it adds needless abstraction, state, indirection, duplicated domain knowledge, caching, batching, or concurrency.
- Use `P0` for catastrophic failure, security compromise, or data loss; `P1` for likely functional regressions, broken contracts, or serious reliability issues; and `P2` for high-confidence maintainability, performance, or testability problems with material future cost. Omit `P3`. Each finding must give the location, trigger and evidence, impact, and smallest safe fix. Put uncertainty in residual risk, state validation gaps, and say `No material findings` when none survive verification.

## Tooling and validation

- Use the relevant focused skill when work touches SwiftUI, concurrency, tests, windows/AppKit, telemetry, signing, packaging, or build performance.
- Use MobileBuildMCP exclusively for Apple-platform builds, tests, runs, launches, debugging, and app lifecycle operations. Confirm session defaults before the first operation and use the configured Visual Inspection scheme. Do not invoke `xcodebuild` directly, add a manual build/run shell script, or wire a shell-based Run action. This project rule takes precedence over shell-first or Run-script guidance in other skills, including Build macOS Apps. If the required MCP tools are unavailable, report that limitation and leave dependent validation pending; do not fall back to CLI commands.
- For routine validation, use the Visual Inspection scheme and run focused tests when changed behavior has coverage or meaningful regression risk. Keep Distribution packaging and notarization separate from routine development validation.
- For macOS UI changes, inspect the running app with Computer Use using the exact app path returned by MobileBuildMCP. For iOS, resolve and install the simulator build with MobileBuildMCP and inspect it using its screenshot and accessibility tools. Capture screenshot and accessibility evidence; build success alone is not runtime proof.
- An iOS app uses its root scene on Simulator; check iPhone and iPad when both are supported. A macOS windowed app's main window is the initial stable inspection surface. A menu-bar app exposes its content in a Visual Inspection-only normal window. Add and maintain a debug-only inspection dashboard when the app grows several otherwise hard-to-reach surfaces or states.
- Keep previews self-contained and offline. Use temporary persistence and inert dependency overrides when those systems are added.
- A preview-framework build is not Canvas proof. For preview changes, select the `__APP_NAME__ Previews` scheme in Xcode, render a trivial and a representative preview, and confirm Canvas diagnostics name the framework and `XCPreviewAgent`, not the product app.
- If the current tools cannot control Xcode Canvas or inspect the running app, report those checks as unverified rather than inferring them from command-line builds.
- Stop the exact app process launched for validation unless the user asks to leave it running.
- After Swift changes, format changed files with `swiftformat --config ".swiftformat"`, review the focused diff, and run `git diff --check`.

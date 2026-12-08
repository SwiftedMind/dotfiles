# __APP_NAME__

__APP_SUMMARY__

## Requirements

- __PLATFORM_NAME__ __MINIMUM_OS__ or newer
- Swift 6.2 or newer toolchain
- XcodeGen 2.45 or newer

## Generate the project

`project.yml` is the source of truth. The Xcode project is generated from it and isn't committed, so run this in a
fresh checkout and again after pulling changes:

```bash
xcodegen generate
```

Xcode Cloud runs the same command in `ci_scripts/ci_post_clone.sh`.

Open `__APP_MODULE__.xcodeproj` and use the `__APP_NAME__ Visual Inspection` scheme for routine development and UI validation.

## Build, test, and run

Use MobileBuildMCP exclusively with the defaults in `.mobilebuildmcp/config.yaml`. Confirm session defaults before the first build, test, or launch. For iOS, list available simulators and select one matching the device family before validation. Simulator builds do not verify physical-device provisioning. Use the Visual Inspection scheme for app validation and the Previews scheme for framework builds.

Do not add a manual build/run shell script or a shell-based Run action. If the required MCP tools are unavailable, report the limitation without a CLI fallback.

## Fast SwiftUI previews

Select the `__APP_NAME__ Previews` scheme before opening or resuming the Canvas. It builds only `__APP_MODULE__Previews.framework`, allowing Xcode's `XCPreviewAgent` to host the generated `MainView` preview without launching the product app.

Read [SwiftUIPreviewPerformanceGuide.md](SwiftUIPreviewPerformanceGuide.md) before changing preview target membership, lifecycle code, startup services, resources, build scripts, or shared dependencies. The guide explains how to keep the preview path fast and how to verify that Canvas is actually using the library host.

## Structure

- `__APP_MODULE__/Platforms/__PLATFORM_NAME__/App` contains the SwiftUI app entry point.
- `__APP_MODULE__/Shared/Features` groups product code by capability.
- `__APP_MODULE__/Shared/Resources` contains localizable strings and future app resources.
- `__APP_MODULE__Tests` contains focused Swift Testing suites.
- `project.yml` owns targets, build configurations, schemes, identities, and signing settings.

Shared features and resources can be reused by another platform later. Add its app shell under `Platforms/<platform>` and the required targets in `project.yml` when that work is requested; no extra platform targets or modules are generated now.

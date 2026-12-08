# Fast and Reliable SwiftUI Previews

This project starts with a library-only preview scheme. The setup is adapted from the architecture that fixed HyperSwitcher's slow and unreliable macOS previews, but it is deliberately smaller and ready before the app has production services or platform integrations.

## The working setup

A SwiftUI preview needs an executable process in which to run. With an app scheme active, Xcode can launch the product app:

```text
Canvas
  -> launch __APP_NAME__.app
  -> create the App and any app delegate
  -> initialize app-level dependencies
  -> load the requested preview
```

This project provides a second route:

```text
Canvas
  -> launch XCPreviewAgent
  -> load __APP_MODULE__Previews.framework
  -> create the requested preview
```

The framework compiles the same previewable Swift files as the app, but excludes the `@main` entry point. It is not linked into the product and does not ship as a public framework. Its only job is to give Xcode a small, launch-free library host for Canvas previews. Verify the host in Canvas on the selected platform; a framework build alone does not establish this behavior.

The source of truth is `project.yml`:

- `__APP_MODULE__` is the product application target.
- `__APP_MODULE__Previews` is a framework target.
- `__APP_NAME__ Previews` builds only that framework.
- The framework has a generated minimal Info.plist, `DEFINES_MODULE = YES`, `SKIP_INSTALL = YES`, and the `DEBUG PREVIEW_LIBRARY` compilation conditions.
- `MainView.swift` belongs to both targets and contains a working `#Preview`.
- `Platforms/__PLATFORM_NAME__/App/__APP_MODULE__App.swift` belongs only to the app target.

## Daily use

1. Open `__APP_MODULE__.xcodeproj`.
2. Select the `__APP_NAME__ Previews` scheme.
3. Select a compatible destination (a matching Simulator for iOS), open a file containing a `#Preview`, and resume the Canvas.
4. Use `__APP_NAME__ Visual Inspection` when building, running, testing, or inspecting the real app.

The active scheme is the actual host switch. Merely having a preview framework in the project does nothing while an app scheme remains active.

Do not add the app target to the Previews scheme. Do not give the preview target an application product type or an `@main` entry point. A dedicated preview app still launches an executable and gives up the main benefit of this setup.

## Maintain the source boundary

The app and preview framework use explicit XcodeGen synchronized source roots: `__APP_MODULE__/Shared` and `__APP_MODULE__/Platforms/__PLATFORM_NAME__`. Both targets discover new shared files automatically. The platform `App` folder belongs only to the product. A future platform folder needs its own target membership; it will not leak into these targets.

That creates three maintenance cases:

1. A new shared file needs no target-membership edit.
2. App entry points and lifecycle composition belong in the excluded platform `App` folder. Other app-only files need a narrow exclusion under `__APP_MODULE__Previews.sources` in `project.yml`.
3. A new import used by shared code may require adding the same package or framework product to both targets.

Exclude code and resources that exist only to start or package the product, including:

- the `@main` app type;
- `AppDelegate` or `SceneDelegate`;
- top-level scene and menu-bar construction;
- updater, analytics, telemetry, login-item, and permission startup;
- production Info.plists and entitlements;
- helper-tool embedding and distribution code;
- app-only scripts and generated startup artifacts.

Keep SwiftUI views, their models and view models, reusable service abstractions, preview fixtures, and required resources available to the framework. Prefer a small dependency boundary, but use explicit exclusions instead of disabling synchronized membership for one app-only file.

After changing target sources, exclusions, dependencies, settings, or schemes, run:

```bash
xcodegen generate
```

Adding an ordinary file under an existing synchronized root does not by itself require regeneration.

Important: do not link `__APP_MODULE__Previews.framework` into the app. Shared source membership means the app and preview framework are alternative ways to compile the same files. If the UI later moves into a real reusable module, move those files into that module exclusively and make the app depend on it instead.

## Keep preview execution inert

Removing the product executable from the host path does not make production dependencies safe. Any code created by the requested preview still runs inside `XCPreviewAgent`.

Preview fixtures should be deterministic, fast, isolated from user state, and synchronous when possible. They must not unexpectedly:

- make network or analytics requests;
- open production databases or synchronize cloud data;
- write to the Keychain or shared `UserDefaults.standard`;
- prompt for Accessibility, input monitoring, files, contacts, or other permissions;
- install global keyboard or event taps;
- change login items;
- discover applications or crawl the user's file system;
- check for software updates;
- start unrelated timers or polling loops.

Use inert clients and temporary storage. When a preview needs `UserDefaults`, give it a unique suite and clear the domain after use. When several views share dependencies, construct one small preview environment and inject the same typed services that production views read. Do not make views reach into a preview-only service locator.

Split fixture construction from sample data as the preview catalog grows. Small factories make safety properties visible and prevent one preview from initializing unrelated examples.

## Detect preview execution only when needed

The generated starter app has no expensive startup work, so it does not need a runtime environment abstraction yet. Add one when real app lifecycle or process-wide services arrive:

```swift
import Foundation

enum RuntimeEnvironment {
  static var isRunningForPreviews: Bool {
    #if PREVIEW_LIBRARY
    true
    #else
    ProcessInfo.processInfo.environment["XCODE_RUNNING_FOR_PREVIEWS"] == "1"
    #endif
  }
}
```

Use `PREVIEW_LIBRARY` for deterministic code compiled into the preview target. Keep Apple's runtime environment check as a fallback for the occasional Canvas session opened with an app scheme.

Guard construction, not only later `start()` calls:

```swift
let container = RuntimeEnvironment.isRunningForPreviews
  ? nil
  : AppContainer.makeLive()
```

Then make preview-time app scenes minimal and return early from app-delegate lifecycle methods before they touch process-wide singletons. This fallback is useful, but it does not replace the library-only scheme.

Modern Xcode previews share normal Debug build products. Do not use `ENABLE_PREVIEWS` as the preview-runtime signal. Keep build scripts incremental, declare stable inputs and outputs, avoid rewriting Swift source on every build, and leave app-only scripts out of the preview framework and scheme.

## What this improves

The library-only route avoids:

- launching the product executable;
- running `@main`, app-delegate, menu-bar, or scene startup;
- constructing a production dependency graph before the preview appears;
- app-specific entitlements, activation policy, plist behavior, and signing paths;
- app-only helpers, packaging steps, and build scripts absent from the scheme.

It can also reduce compilation when the framework's source and dependency graph is smaller than the app's.

It does not automatically fix slow type checking, a framework that still compiles the entire product graph, unsafe fixtures, missing environment values, asynchronous services that never complete, crashes inside `XCPreviewAgent`, or Xcode regressions. Measure cold compilation and warm Canvas refreshes separately.

## Validation

A successful command-line build is necessary but does not prove which host the Xcode Canvas selected.

For a new project or a preview-architecture change:

1. Regenerate the project from `project.yml`.
2. Build the `__APP_NAME__ Previews` scheme.
3. Confirm its build action contains only `__APP_MODULE__Previews.framework`.
4. Build the `__APP_NAME__ Visual Inspection` scheme and run focused tests.
5. Select `__APP_NAME__ Previews` in Xcode.
6. Render a trivial preview such as the generated `MainView` preview.
7. Render a representative interactive preview.
8. Open Canvas diagnostics and confirm the active scheme and framework buildable.
9. Confirm the host path names `XCPreviewAgent`, not a `__APP_NAME__.app` product.
10. Make one literal edit and one structural Swift edit, observing refresh and rebuild separately.
11. Confirm preview interaction does not alter real app settings or start production effects.
12. Launch the product app and verify its normal behavior still works.

Use MobileBuildMCP exclusively for builds, tests, launch, debugging, and app lifecycle work. Confirm the repository defaults before the first operation and use the exact app path returned by MobileBuildMCP. Do not invoke `xcodebuild` directly or add a manual build/run script, even when another skill recommends one. If required MCP tools are unavailable, report the limitation without a CLI fallback. Use actual Xcode Canvas diagnostics for host verification, and report Canvas as unverified when the current tools cannot inspect it.

## Failure guide

### The timeout names the app

The wrong scheme is active, the Previews scheme includes the app, or the source file is not a member of the framework. Select `__APP_NAME__ Previews`, inspect its build action, then verify synchronized membership and exclusions in `project.yml`.

### `no such module` under the preview scheme

Shared source imports a dependency that is missing from the framework. Add the real compile-time package, target, or framework dependency to the preview target, then override its runtime clients with inert preview values.

### Duplicate Info.plist output

The framework generates a plist while a production plist is also copied from the synchronized source root. Exclude the production plist and keep `GENERATE_INFOPLIST_FILE = YES` with an empty `INFOPLIST_FILE` on the framework.

### A new file breaks the preview framework

Automatic membership is working. Add a required dependency if the file is shared; add one preview exclusion if it is app-only; or move it to the correct source root if it was misplaced.

### The framework builds but Canvas fails

Check Canvas diagnostics. Confirm the selected scheme and buildable, inspect any `XCPreviewAgent` crash, and reduce the fixture until the failing dependency is identified.

### The first preview is still slow

Compare the first build after a clean, the first preview after opening the project, a warm literal edit, and a warm structural edit. If warm refreshes are good but cold builds are not, reduce module and dependency-graph size instead of adding more launch guards.

## When an app host is genuinely required

Some previews need app-only capabilities such as entitlements, URL schemes, document types, extensions, protected resources, or the product's real scene type. For those exceptional cases, create a tiny preview host app that depends on previewable UI in a library. Do not compile a second copy of the whole product into that host, and keep the library-only scheme as the default for ordinary previews.

## Primary references

- [Build programmatic UI with Xcode Previews — WWDC23](https://developer.apple.com/videos/play/wwdc2023/10252/?time=1550)
- [Xcode 16 Release Notes — Previews](https://developer.apple.com/documentation/xcode-release-notes/xcode-16-release-notes)
- [Apple Developer Tools engineer on modern preview builds](https://developer.apple.com/forums/thread/761439)
- [Structure your app for SwiftUI previews — WWDC20](https://developer.apple.com/videos/play/wwdc2020/10149/)
- [Previews in Xcode](https://developer.apple.com/documentation/swiftui/previews-in-xcode)
- [Managing files and folders in your Xcode project](https://developer.apple.com/documentation/xcode/managing-files-and-folders-in-your-xcode-project)
- [XcodeGen Project Spec — Target Source](https://github.com/yonaskolb/XcodeGen/blob/master/Docs/ProjectSpec.md#target-source)

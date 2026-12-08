# Architecture growth guide

Start with the generated `Platforms/<platform>/App` and `Shared/Features/Main` folders. Add a seam only when actual behavior needs it.

## Source ownership

- Keep product behavior together under `Shared/Features/<Capability>`: views, feature state, policies, and small runtime helpers.
- Put AppKit, UIKit, and operating-system integrations under `Platforms/<platform>/<Integration>`. Keep reusable behavior in `Shared`; add another platform target only when requested.
- Add `DesignSystem` only after two or more features share a real visual primitive or token.
- Put cross-feature value types in `Models` only when no feature clearly owns them.
- Keep utilities narrow. Prefer naming the domain or platform role over creating a generic `Helpers` folder.

## Process-lifetime services

Add `Platforms/<platform>/App/AppContainer.swift` when the app has multiple long-lived, effectful services or meaningful startup/shutdown ordering. The container should:

- be owned once for the process lifetime;
- be `@MainActor` when it coordinates UI and platform services;
- accept collaborators through initializers;
- expose explicit, idempotent `start()` and `stop()` methods;
- provide inert preview/test collaborators;
- avoid becoming a service locator used directly by feature views.

If views need several shared observable services, add a small immutable `AppEnvironment` composition value at the scene root and inject the individual typed services. Views should read only the services they use.

## Platform lifecycle

Use a SwiftUI `App` entry point until SwiftUI cannot express a requirement. Keep lifecycle composition in the platform `App` folder, which is excluded from previews. On iOS, add `UIApplicationDelegateAdaptor` only for a concrete UIKit lifecycle requirement. On macOS, add `NSApplicationDelegateAdaptor` only for concrete lifecycle gaps such as URL delivery, reopen behavior, termination coordination, or menu mutation.

Keep AppKit bridges purpose-specific. A window coordinator may open, identify, focus, or restore windows; it should not also own feature state. Use `NSViewRepresentable` only when SwiftUI does not expose the needed `NSWindow` relationship.

## External effects

Represent each OS or network effect with a narrow client or service. Provide live behavior and inert preview/test behavior. Do not add a dependency framework merely to standardize one closure.

Keep durable state behind a store or repository once the app has real persistence. Expose intent-level mutations, make writes atomic, and keep migrations proportional to released schemas. Pre-release schemas may break freely when the repository contract allows it.

## Visual inspection

An iOS app starts with its root scene on Simulator; check both device families when it supports iPhone and iPad. On macOS, the main window is enough for the first windowed screen. For menu-bar apps, the generated Visual Inspection-only window exposes the popover content as a normal window.

Add a debug-only inspection dashboard only after the app has several otherwise hard-to-reach surfaces or states. Its actions should open real UI, use stable accessibility labels, and avoid production side effects. Keep it aligned whenever an inspectable surface materially changes.

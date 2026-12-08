---
name: bootstrap-apple-app
description: Bootstrap a new native iOS or macOS SwiftUI app repository with XcodeGen. Use when creating a new Apple app project for either platform.
---

# Bootstrap an Apple app

Create a small project that builds immediately and has clear seams for growth. Generate one platform initially. Keep shared features and resources separate from platform entry points so another platform can be added later without introducing extra targets, packages, or abstractions now.

## Establish the project contract

Before writing files, determine:

- app display name;
- destination directory;
- canonical bundle identifier, or permission to use `dev.swiftedmind.<normalized-name>`;
- one-sentence product summary;
- initial platform: `macos` or `ios`;
- for macOS: windowed or menu-bar app;
- for iOS: iPhone, iPad, or both (default: both);
- minimum OS version if the defaults (macOS `15.0`, iOS `18.0`) are unsuitable;
- whether the destination is empty or an existing repository that contains non-app assets;
- whether to initialize a Git repository.

Do not guess a development team or signing identity. If the destination already contains an app scaffold, stop and handle it as an ordinary architecture/change task. A repository that contains only planning documents, design assets, or repository instructions can still use this bootstrap through the staging workflow below.

Read [references/project-contract.md](references/project-contract.md) before creating the scaffold. Read [references/architecture.md](references/architecture.md) only when the request includes lifecycle services, persistence, platform integrations, custom windows, or other architecture beyond the generated baseline.

## Create the scaffold

Run the bundled generator:

```bash
python3 <skill-directory>/scripts/bootstrap_apple_app.py \
  --name "Example App" \
  --output "/absolute/path/to/ExampleApp" \
  --bundle-id "dev.swiftedmind.example-app" \
  --summary "Example App does one concrete thing." \
  --platform ios \
  --devices universal
```

For macOS, use `--platform macos` and optionally `--kind menu-bar` (default: `window`). For iOS, `--devices` accepts `iphone`, `ipad`, or `universal`. Use `--minimum-os` to override the selected platform's default. Platform-incompatible options are rejected. Add `--git-init` only when repository initialization is requested. The script generates the `.xcodeproj` with XcodeGen by default. Use `--no-generate` when XcodeGen is unavailable, the user explicitly wants source files only, or the scaffold must be staged before merging into an existing repository.

### Add the scaffold to an existing repository

The generator deliberately refuses a non-empty output directory. Do not add an overwrite flag or temporarily move the repository's files. Generate into a temporary directory with `--no-generate`, then review the staged tree against the destination before copying anything.

- Leave the destination's `.git` directory and existing assets untouched.
- Copy files and directories that do not collide.
- Merge the generated ignore patterns into an existing `.gitignore` without replacing its rules. If the repository already tracks a generated `.xcodeproj`, untrack it with `git rm --cached` except `Package.resolved` and `xcshareddata/xcodecloud/`.
- Adapt the generated project-specific guidance into an existing `AGENTS.md`. Preserve existing user and repository instructions, remove duplicate rules, and keep narrower instructions authoritative.
- Treat every other collision as a reason to stop and inspect. Do not replace a file merely because it resembles the template.
- Run `xcodegen generate` from the destination after the reviewed merge. Do not copy a staged `.xcodeproj` into the repository.
- Do not initialize Git when the destination is already a repository.

After generation:

- inspect every substituted identity and path;
- verify `.codex/environments/environment.toml` runs the generated Derived Data cleanup script and that the script names the generated `.xcodeproj` module;
- keep only shared settings at project scope; SDK, deployment, device family, and platform-specific settings belong to their targets;
- keep `project.yml` authoritative and treat the `.xcodeproj` as generated output that stays out of Git, except its `Package.resolved` and Xcode Cloud's `xcodecloud/` folder;
- keep the generated Previews scheme library-only and use it as the active Xcode scheme for Canvas work;
- use the generated `SwiftUIPreviewPerformanceGuide.md` when adding app lifecycle files, production services, build scripts, resources, or dependencies that could enter the preview graph;
- add dependencies, entitlements, permissions, persistence, an app delegate, or a service container only when required by the product;
- keep credentials, analytics tokens, updater keys, notarization settings, and release hosting out of the initial scaffold;
- do not commit unless the user asks.

## Validate the result

Use MobileBuildMCP exclusively for Apple-platform builds, tests, runs, launches, debugging, and app lifecycle operations. Confirm session defaults before the first operation and use the configured Visual Inspection scheme. Do not invoke `xcodebuild` directly, add a manual build/run shell script, or wire a shell-based Run action. This requirement takes precedence over shell-first or Run-script guidance in other skills, including Build macOS Apps. If the required MCP tools are unavailable, report that limitation and leave dependent validation pending; do not fall back to CLI commands.

Validate in this order:

1. Run `xcodegen generate` and, in a Git repository, confirm `git status` lists nothing inside the `.xcodeproj`: the generated `.gitignore` keeps it out except `Package.resolved`.
2. Confirm the selected project and configuration in MobileBuildMCP. For iOS, discover and select an available simulator matching the requested device family; do not assume a simulator name or persist its machine-specific UDID. Build the Visual Inspection scheme with the `VisualInspection` configuration.
3. Run the generated Swift Testing target through the same scheme and configuration. An empty suite is intentional until real domain behavior exists; do not add a tautological sample test.
4. Build the launch-free Previews scheme and confirm its build action contains only the preview framework.
5. Select the Previews scheme in Xcode, render the generated `MainView` preview, and confirm Canvas diagnostics use the framework with `XCPreviewAgent`, not the product app. A framework build through MobileBuildMCP is necessary but is not Canvas proof.
6. Use MobileBuildMCP to resolve the exact Visual Inspection app. On macOS, launch that app path. On iOS, boot the selected simulator if needed, install that simulator build and launch its Visual Inspection bundle ID on the selected simulator. Inspect its running UI with screenshot and accessibility evidence; for a universal iOS app, check both iPhone and iPad layouts.
7. Use MobileBuildMCP to stop only the process launched for validation.
8. Run SwiftFormat on generated Swift files, review the focused diff, and run `git diff --check` when the target is a Git worktree.

If the current tools cannot control Xcode Canvas or inspect the running app, report those checks as unverified rather than inferring them from a successful build. Report project generation, build, tests, previews, runtime UI, signing, and Git initialization as separate outcomes. Simulator validation does not verify device provisioning or distribution signing. A successful build is not runtime proof.

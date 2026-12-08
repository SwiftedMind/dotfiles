#!/usr/bin/env python3

"""Create a native iOS or macOS SwiftUI project from the bundled template."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
ASSETS_ROOT = SKILL_ROOT / "assets"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create a dependency-free native iOS or macOS app scaffold.",
    )
    parser.add_argument("--name", required=True, help="User-facing app name.")
    parser.add_argument("--output", help="Destination directory. Defaults to ./<ModuleName>.")
    parser.add_argument("--module-name", help="Swift module and source-folder name.")
    parser.add_argument("--bundle-id", help="Canonical bundle identifier.")
    parser.add_argument("--summary", help="One-sentence product summary for README.md and AGENTS.md.")
    parser.add_argument("--platform", choices=("macos", "ios"), required=True)
    parser.add_argument("--kind", choices=("window", "menu-bar"), help="macOS only; defaults to window.")
    parser.add_argument("--devices", choices=("iphone", "ipad", "universal"), help="iOS only; defaults to universal.")
    parser.add_argument("--minimum-os", help="Defaults to macOS 15.0 or iOS 18.0.")
    parser.add_argument("--author", default="Dennis Müller")
    parser.add_argument("--team-id", help="Optional Apple development team identifier.")
    parser.add_argument("--git-init", action="store_true", help="Initialize a Git repository without committing.")
    parser.add_argument("--no-generate", action="store_true", help="Do not invoke XcodeGen.")
    return parser.parse_args()


def normalized_module_name(name: str) -> str:
    words = re.findall(r"[A-Za-z0-9]+", name)
    if not words:
        raise ValueError("the app name must contain at least one letter or number")

    module = "".join(
        word if any(character.isupper() for character in word[1:]) else word[:1].upper() + word[1:]
        for word in words
    )
    if module[0].isdigit():
        module = f"App{module}"
    return module


def validate_inputs(args: argparse.Namespace) -> tuple[str, str, str, Path]:
    name = args.name.strip()
    if not name or any(character in name for character in ('"', "\\", "\n", "\r")):
        raise ValueError("the app name must be a single line without quotes or backslashes")

    module = args.module_name.strip() if args.module_name else normalized_module_name(name)
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9]*", module):
        raise ValueError("the module name must be a valid Swift identifier using letters and numbers")

    bundle_id = args.bundle_id or f"dev.swiftedmind.{module.lower()}"
    components = bundle_id.split(".")
    if len(components) < 2 or any(not re.fullmatch(r"[A-Za-z0-9-]+", component) for component in components):
        raise ValueError(
            "the bundle identifier must contain at least two non-empty letter, number, or hyphen components"
        )

    if args.platform == "ios" and args.kind is not None:
        raise ValueError("--kind applies only to macOS apps")
    if args.platform == "macos" and args.devices is not None:
        raise ValueError("--devices applies only to iOS apps")
    args.minimum_os = args.minimum_os or ("15.0" if args.platform == "macos" else "18.0")
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){1,2}", args.minimum_os):
        raise ValueError("the minimum OS version must look like 18.0 or 18.0.1")

    if args.team_id and not re.fullmatch(r"[A-Za-z0-9]+", args.team_id):
        raise ValueError("the team identifier must contain only letters and numbers")

    output = Path(args.output).expanduser() if args.output else Path.cwd() / module
    output = output.resolve()
    if output.exists() and not output.is_dir():
        raise ValueError(f"the destination exists and is not a directory: {output}")
    if output.exists() and any(output.iterdir()):
        raise ValueError(f"refusing to overwrite non-empty directory: {output}")

    return name, module, bundle_id, output


def app_scenes(platform: str, kind: str | None) -> str:
    if platform == "ios":
        return """    WindowGroup {
      MainView()
    }"""

    if kind == "menu-bar":
        return """    #if VISUAL_INSPECTION
    WindowGroup(\"Visual Inspection\") {
      MainView()
        .frame(minWidth: 320, minHeight: 240)
    }
    .defaultSize(width: 480, height: 320)
    .defaultLaunchBehavior(.automatic)
    .restorationBehavior(.disabled)
    #endif

    MenuBarExtra(\"__APP_NAME__\", systemImage: \"app\") {
      MainView()
        .frame(minWidth: 320, minHeight: 240)
    }
    .menuBarExtraStyle(.window)"""

    return """    WindowGroup {
      MainView()
        .frame(minWidth: 320, minHeight: 240)
    }
    .defaultSize(width: 900, height: 600)"""


def replacements(args: argparse.Namespace, name: str, module: str, bundle_id: str) -> dict[str, str]:
    platform_name = "macOS" if args.platform == "macos" else "iOS"
    summary = args.summary.strip() if args.summary else f"{name} is a native {platform_name} app."
    if any(character in summary for character in ('"', "\\", "\n", "\r")):
        raise ValueError("the product summary must be a single line without quotes or backslashes")

    author = args.author.strip()
    if not author or any(character in author for character in ('"', "\\", "\n", "\r")):
        raise ValueError("the author must be a single line without quotes or backslashes")

    team_line = f"    DEVELOPMENT_TEAM: {args.team_id}" if args.team_id else ""
    background_app = "YES" if args.kind == "menu-bar" else "NO"

    return {
        "__APP_NAME__": name,
        "__APP_MODULE__": module,
        "__APP_BUNDLE_ID__": bundle_id,
        "__APP_SUMMARY__": summary,
        "__APP_SCENES__": app_scenes(args.platform, args.kind).replace("__APP_NAME__", name),
        "__APP_BACKGROUND_DEBUG__": background_app,
        "__APP_BACKGROUND_RELEASE__": background_app,
        "__APP_BACKGROUND_DISTRIBUTION__": background_app,
        "__AUTHOR__": author,
        "__DEVELOPMENT_TEAM_LINE__": team_line,
        "__MINIMUM_OS__": args.minimum_os,
        "__PLATFORM_NAME__": platform_name,
        "__DEVICE_FAMILY__": {"iphone": "1", "ipad": "2", "universal": "1,2"}[args.devices or "universal"],
    }


def substitute_tree(output: Path, values: dict[str, str]) -> None:
    for path in (candidate for candidate in output.rglob("*") if candidate.is_file()):
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as error:
            raise ValueError(f"template file is not UTF-8 text: {path}") from error

        for token, value in values.items():
            content = content.replace(token, value)
        path.write_text(content, encoding="utf-8")

    for path in sorted(output.rglob("*"), key=lambda item: len(item.parts), reverse=True):
        updated_name = path.name
        for token, value in values.items():
            updated_name = updated_name.replace(token, value)
        if updated_name != path.name:
            path.rename(path.with_name(updated_name))


def run(command: list[str], working_directory: Path) -> None:
    subprocess.run(command, cwd=working_directory, check=True)


def main() -> int:
    args = parse_args()
    try:
        name, module, bundle_id, output = validate_inputs(args)
        values = replacements(args, name, module, bundle_id)

        templates = [ASSETS_ROOT / "shared", ASSETS_ROOT / args.platform]
        for template in templates:
            if not template.is_dir():
                raise ValueError(f"template directory is missing: {template}")
        if not args.no_generate and not shutil.which("xcodegen"):
            raise ValueError("XcodeGen is not installed; install it or use --no-generate")

        output.mkdir(parents=True, exist_ok=True)
        for template in templates:
            shutil.copytree(template, output, dirs_exist_ok=True)
        substitute_tree(output, values)

        if not args.no_generate:
            run(["xcodegen", "generate", "--spec", str(output / "project.yml")], output)

        if args.git_init:
            run(["git", "init", "-b", "main"], output)

        print(f"Created {name} at {output}")
        print(f"Project source of truth: {output / 'project.yml'}")
        if args.no_generate:
            print("Xcode project generation was skipped.")
        else:
            print(f"Generated Xcode project: {output / f'{module}.xcodeproj'}")
        return 0
    except (OSError, subprocess.CalledProcessError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())

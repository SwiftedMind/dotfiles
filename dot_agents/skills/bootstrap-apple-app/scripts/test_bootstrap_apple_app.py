"""Exercise generator safety and platform selection without requiring Xcode."""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

GENERATOR = Path(__file__).with_name("bootstrap_apple_app.py")


class BootstrapTests(unittest.TestCase):
    def run_generator(self, output, *arguments):
        return subprocess.run(
            [sys.executable, str(GENERATOR), "--name", "Sample App", "--output", str(output),
             "--no-generate", *arguments], capture_output=True, text=True,
        )

    def test_rejects_platform_mismatch_before_writing(self):
        for arguments in (("--platform", "ios", "--kind", "menu-bar"),
                          ("--platform", "macos", "--devices", "ipad")):
            with self.subTest(arguments=arguments), tempfile.TemporaryDirectory() as temporary:
                output = Path(temporary) / "app"
                result = self.run_generator(output, *arguments)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(output.exists())

    def test_preserves_existing_repository_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            marker = output / "AGENTS.md"
            marker.write_text("Existing project instructions\n")
            result = self.run_generator(output, "--platform", "ios")
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(marker.read_text(), "Existing project instructions\n")
            self.assertEqual(list(output.iterdir()), [marker])

    def test_generates_each_supported_starting_point(self):
        variants = (("macos", "--kind", "window"), ("macos", "--kind", "menu-bar"),
                    ("ios", "--devices", "iphone"), ("ios", "--devices", "ipad"),
                    ("ios", "--devices", "universal"))
        for platform, option, value in variants:
            with self.subTest(platform=platform, value=value), tempfile.TemporaryDirectory() as temporary:
                output = Path(temporary) / "app"
                result = self.run_generator(output, "--platform", platform, option, value)
                self.assertEqual(result.returncode, 0, result.stderr)
                for path in output.rglob("*"):
                    if path.is_file():
                        self.assertNotRegex(path.read_text(), r"__[A-Z][A-Z_]+__", str(path))
                platform_name = "macOS" if platform == "macos" else "iOS"
                roots = output / "SampleApp/Platforms"
                self.assertEqual([p.name for p in roots.iterdir()], [platform_name])
                self.assertTrue((roots / platform_name / "App/SampleAppApp.swift").is_file())
                self.assertTrue((output / "SampleApp/Shared/Features/Main/MainView.swift").is_file())
                self.assertFalse((output / ".git").exists())
                self.assertFalse((output / "SampleApp.xcodeproj").exists())

    def test_git_initialization_does_not_commit(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "app"
            result = self.run_generator(output, "--platform", "ios", "--git-init")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((output / ".git").is_dir())
            head = subprocess.run(["git", "rev-parse", "--verify", "HEAD"], cwd=output, capture_output=True)
            self.assertNotEqual(head.returncode, 0)

    def test_git_ignores_generated_project_except_pins_and_xcode_cloud(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary) / "app"
            result = self.run_generator(output, "--platform", "ios", "--git-init")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(os.access(output / "ci_scripts/ci_post_clone.sh", os.X_OK))
            project = output / "SampleApp.xcodeproj"
            kept = ["project.xcworkspace/xcshareddata/swiftpm/Package.resolved",
                    "xcshareddata/xcodecloud/manifest.json"]
            ignored = ["project.pbxproj", "project.xcworkspace/contents.xcworkspacedata",
                       "xcshareddata/xcschemes/SampleApp.xcscheme", "xcuserdata/me.xcuserdatad/x.plist"]
            for relative in kept + ignored:
                (project / relative).parent.mkdir(parents=True, exist_ok=True)
                (project / relative).write_text("x")
            status = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=output,
                                    capture_output=True, text=True, check=True).stdout
            listed = {line[3:] for line in status.splitlines() if line[3:].startswith("SampleApp.xcodeproj/")}
            self.assertEqual(listed, {f"SampleApp.xcodeproj/{relative}" for relative in kept})


if __name__ == "__main__":
    unittest.main()

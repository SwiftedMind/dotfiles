#!/bin/sh
# Xcode Cloud runs this right after cloning. The Xcode project isn't committed, so generate it from project.yml.
set -eu

brew install xcodegen
cd "$CI_PRIMARY_REPOSITORY_PATH"
xcodegen generate

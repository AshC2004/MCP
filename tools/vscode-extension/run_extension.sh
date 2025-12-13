#!/usr/bin/env bash
# Helper to open VS Code Extension Development Host for local testing
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")" && pwd -P)"
echo "Open VS Code Extension Development Host for: $ROOT_DIR"

# Try to launch VS Code in extension development mode. This requires 'code' CLI to be installed.
code --extensionDevelopmentPath="$ROOT_DIR"

echo "If the 'code' command is not found, install it from the Command Palette: 'Shell Command: Install 'code' command in PATH'"

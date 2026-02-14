#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

xcodegen generate --spec "$ROOT_DIR/project.yml"
echo "Generated: $ROOT_DIR/MosaicMacApp.xcodeproj"

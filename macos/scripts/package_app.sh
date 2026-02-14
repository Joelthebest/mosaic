#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROJECT_PATH="$ROOT_DIR/MosaicMacApp.xcodeproj"
SCHEME="MosaicMacApp"
DERIVED_DATA_PATH="$ROOT_DIR/.build/xcode-derived"
DIST_PATH="$ROOT_DIR/dist"
APP_NAME="MosaicMacApp.app"

if [ ! -d "$PROJECT_PATH" ]; then
  "$ROOT_DIR/scripts/generate_xcodeproj.sh"
fi

xcodebuild \
  -project "$PROJECT_PATH" \
  -scheme "$SCHEME" \
  -configuration Release \
  -derivedDataPath "$DERIVED_DATA_PATH" \
  CODE_SIGNING_ALLOWED=NO \
  CODE_SIGNING_REQUIRED=NO \
  build >/tmp/mosaic_xcodebuild.log

APP_SOURCE="$DERIVED_DATA_PATH/Build/Products/Release/$APP_NAME"
if [ ! -d "$APP_SOURCE" ]; then
  echo "Build succeeded but app bundle was not found at $APP_SOURCE" >&2
  echo "Check logs: /tmp/mosaic_xcodebuild.log" >&2
  exit 1
fi

mkdir -p "$DIST_PATH"
rm -rf "$DIST_PATH/$APP_NAME"
cp -R "$APP_SOURCE" "$DIST_PATH/$APP_NAME"

echo "Packaged app: $DIST_PATH/$APP_NAME"
echo "Build log: /tmp/mosaic_xcodebuild.log"

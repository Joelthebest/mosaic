# Mosaic macOS App (SwiftUI)

Native macOS client that links to:

- Frontend (`Next.js`) via embedded WebView.
- Backend (`FastAPI`) via direct API calls (`/healthz`, `/v1/inventory/items`).

## Run

```bash
cd /Users/joeldaniel/Downloads/MosaicSAAS/macos
MOSAIC_FRONTEND_URL=http://localhost:3000 \
MOSAIC_BACKEND_URL=http://127.0.0.1:8000 \
MOSAIC_TENANT_ID=068b6911-1eb2-42bb-9abd-be0db8dfa92b \
swift run MosaicMacApp
```

## Build

```bash
cd /Users/joeldaniel/Downloads/MosaicSAAS/macos
swift build
```

## Generate Xcode Project

```bash
cd /Users/joeldaniel/Downloads/MosaicSAAS/macos
./scripts/generate_xcodeproj.sh
```

Opens at:

- `/Users/joeldaniel/Downloads/MosaicSAAS/macos/MosaicMacApp.xcodeproj`

## Package .app Bundle

```bash
cd /Users/joeldaniel/Downloads/MosaicSAAS/macos
./scripts/package_app.sh
```

Output:

- `/Users/joeldaniel/Downloads/MosaicSAAS/macos/dist/MosaicMacApp.app`

## Notes

- You can edit frontend URL, backend URL, and tenant ID directly in the app header.
- The app includes a `Reload Frontend` control and `Refresh Backend` control.
